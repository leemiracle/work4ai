# Page: IREE Overview

# IREE Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/setup.yml](.github/workflows/setup.yml)
- [.gitignore](.gitignore)
- [AUTHORS](AUTHORS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [README.md](README.md)
- [build_tools/cmake/iree_tablegen_doc.cmake](build_tools/cmake/iree_tablegen_doc.cmake)
- [build_tools/cmake/iree_tablegen_library.cmake](build_tools/cmake/iree_tablegen_library.cmake)
- [build_tools/cmake/setup_ccache.sh](build_tools/cmake/setup_ccache.sh)
- [build_tools/github_actions/configure_ci.py](build_tools/github_actions/configure_ci.py)
- [build_tools/github_actions/configure_ci_test.py](build_tools/github_actions/configure_ci_test.py)
- [docs/website/docs/community/index.md](docs/website/docs/community/index.md)
- [docs/website/docs/developers/building/cmake-with-ccache.md](docs/website/docs/developers/building/cmake-with-ccache.md)
- [docs/website/docs/developers/building/emscripten.md](docs/website/docs/developers/building/emscripten.md)
- [docs/website/docs/developers/debugging/android-with-lldb.md](docs/website/docs/developers/debugging/android-with-lldb.md)
- [docs/website/docs/developers/debugging/model-development.md](docs/website/docs/developers/debugging/model-development.md)
- [docs/website/docs/developers/design-docs/vm.md](docs/website/docs/developers/design-docs/vm.md)
- [docs/website/docs/developers/general/contributing.md](docs/website/docs/developers/general/contributing.md)
- [docs/website/docs/developers/general/github-actions.md](docs/website/docs/developers/general/github-actions.md)
- [docs/website/docs/developers/general/release-management.md](docs/website/docs/developers/general/release-management.md)
- [docs/website/docs/developers/general/testing-guide.md](docs/website/docs/developers/general/testing-guide.md)
- [docs/website/docs/developers/update-sdxl-golden-outputs.md](docs/website/docs/developers/update-sdxl-golden-outputs.md)
- [docs/website/docs/guides/deployment-configurations/bare-metal.md](docs/website/docs/guides/deployment-configurations/bare-metal.md)
- [docs/website/docs/guides/deployment-configurations/cpu.md](docs/website/docs/guides/deployment-configurations/cpu.md)
- [docs/website/docs/guides/deployment-configurations/gpu-cuda.md](docs/website/docs/guides/deployment-configurations/gpu-cuda.md)
- [docs/website/docs/guides/deployment-configurations/gpu-rocm.md](docs/website/docs/guides/deployment-configurations/gpu-rocm.md)
- [docs/website/docs/guides/deployment-configurations/gpu-vulkan.md](docs/website/docs/guides/deployment-configurations/gpu-vulkan.md)
- [docs/website/docs/guides/deployment-configurations/index.md](docs/website/docs/guides/deployment-configurations/index.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-compiler-from-release.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-compiler-from-release.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-import-onnx-mobilenet.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-import-onnx-mobilenet.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-device-dump-amd.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-device-dump-amd.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-device-list-amd.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-device-list-amd.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-device-list-nvidia.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-device-list-nvidia.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-driver-list.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-driver-list.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-runtime-from-release.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-runtime-from-release.md)
- [docs/website/docs/guides/index.md](docs/website/docs/guides/index.md)
- [docs/website/docs/guides/ml-frameworks/index.md](docs/website/docs/guides/ml-frameworks/index.md)
- [docs/website/docs/guides/ml-frameworks/jax.md](docs/website/docs/guides/ml-frameworks/jax.md)
- [docs/website/docs/guides/ml-frameworks/onnx.md](docs/website/docs/guides/ml-frameworks/onnx.md)
- [docs/website/docs/guides/ml-frameworks/pytorch.md](docs/website/docs/guides/ml-frameworks/pytorch.md)
- [docs/website/docs/guides/ml-frameworks/tensorflow.md](docs/website/docs/guides/ml-frameworks/tensorflow.md)
- [docs/website/docs/guides/ml-frameworks/tflite.md](docs/website/docs/guides/ml-frameworks/tflite.md)
- [docs/website/docs/index.md](docs/website/docs/index.md)
- [docs/website/docs/reference/bindings/c-api.md](docs/website/docs/reference/bindings/c-api.md)
- [docs/website/docs/reference/bindings/index.md](docs/website/docs/reference/bindings/index.md)
- [docs/website/docs/reference/bindings/python.md](docs/website/docs/reference/bindings/python.md)
- [docs/website/docs/reference/glossary.md](docs/website/docs/reference/glossary.md)
- [docs/website/docs/reference/index.md](docs/website/docs/reference/index.md)
- [docs/website/docs/reference/mlir-dialects/.gitignore](docs/website/docs/reference/mlir-dialects/.gitignore)
- [docs/website/docs/reference/mlir-dialects/index.md](docs/website/docs/reference/mlir-dialects/index.md)
- [docs/website/generate_extra_files.sh](docs/website/generate_extra_files.sh)
- [docs/website/mkdocs.yml](docs/website/mkdocs.yml)
- [docs/website/postprocess_dialect_docs.py](docs/website/postprocess_dialect_docs.py)

</details>



This page introduces IREE as an end-to-end machine learning compiler and runtime, describes its high-level architecture from input frontends through the intermediate representation (IR) pipeline to backends and runtime execution, and summarizes its key capabilities and design goals [README.md:5-9](), [docs/website/docs/index.md:8-12](). 

For information about repository layout and organization, see [Repository Structure and Organization](#1.1). For details regarding the project's licensing terms, contribution requirements, and legal framework, see [Licensing and Legal Framework](#1.2).

---

## What is IREE

IREE (**I**ntermediate **R**epresentation **E**xecution **E**nvironment, pronounced "eerie") is an [MLIR](https://mlir.llvm.org/)-based, end-to-end compiler and runtime that lowers machine learning models to a unified intermediate representation [README.md:5-9](), [docs/website/docs/index.md:8-12](). It is designed to scale up to meet datacenter requirements and down to satisfy the constraints of mobile and edge devices [README.md:5-9](), [docs/website/docs/index.md:8-12]().

IREE is a sandbox-stage project of the LF AI & Data Foundation [docs/website/docs/index.md:183-185]().

Key capabilities and design goals include:
* **Ahead-of-time compilation**: Scheduling and execution logic are compiled together to optimize end-to-end performance [docs/website/docs/index.md:18-24]().
* **Multi-target support**: First-class support for CPUs, GPUs, and specialized hardware accelerators [docs/website/docs/index.md:34-40]().
* **Low overhead and small footprint**: Designed for pipelined execution with runtime binary sizes as low as 30KB on embedded systems [docs/website/docs/index.md:42-54]().

Sources: [README.md:5-9](), [docs/website/docs/index.md:8-62](), [docs/website/docs/index.md:183-185]()

---

## High-Level Architecture

IREE adopts a holistic compilation approach where the intermediate representation contains both **scheduling** logic (communicating data dependencies, concurrency, and async scheduling) and **execution** logic (dense computation kernels targeted to specific hardware/APIs) [README.md:102-103]().

### Compilation and Execution Flow

```mermaid
graph TD
  subgraph Frontends["Natural Language / Framework Space"]
    JAX["JAX"]
    PT["PyTorch"]
    TF["TensorFlow / TFLite"]
    ONNX["ONNX"]
  end

  subgraph Compiler["IREE Compiler (Code Space)"]
    direction TB
    Flow["Flow Dialect\n(Partitioning & Dispatch)"]
    Stream["Stream Dialect\n(Async Scheduling)"]
    HAL_IR["HAL Dialect\n(Device Abstraction)"]
    Codegen["Codegen Backends\n(LLVMCPU, LLVMGPU, SPIR-V)"]
  end

  subgraph Runtime["IREE Runtime (Code Space)"]
    VM["VM Execution Engine\n(iree_vm_module_t)"]
    HAL_Drv["HAL Drivers\n(iree_hal_device_t)"]
  end

  JAX --> Flow
  PT --> Flow
  TF --> Flow
  ONNX --> Flow
  
  Flow --> Stream
  Stream --> HAL_IR
  HAL_IR --> Codegen
  Codegen --> VM
  VM --> HAL_Drv
```

Sources: [README.md:102-103](), [docs/website/docs/index.md:102-110](), [docs/website/docs/guides/ml-frameworks/index.md:6-24]()

---

## Compilation Pipeline

The compiler transforms input programs through several internal MLIR dialects, lowering abstraction levels progressively:

| Stage | Dialect / Component | Purpose |
|---|---|---|
| **Partitioning** | `Flow` | Models execution data flow and identifies dispatch regions [docs/website/docs/reference/mlir-dialects/index.md:24-24](). |
| **Scheduling** | `Stream` | Models execution partitioning, concurrency, and async scheduling [docs/website/docs/reference/mlir-dialects/index.md:35-35](). |
| **Hardware Abstraction** | `HAL` | Represents operations against the IREE Hardware Abstraction Layer [docs/website/docs/reference/mlir-dialects/index.md:25-25](). |
| **Code Generation** | `Codegen` | Generates device-specific binary artifacts (LLVM IR, SPIR-V, PTX, HSACO) [docs/website/docs/reference/mlir-dialects/index.md:29-32](). |
| **Virtual Machine** | `VM` | Encodes program scheduling and control logic into a portable bytecode format [docs/website/docs/reference/mlir-dialects/index.md:38-38](). |

Sources: [docs/website/docs/reference/mlir-dialects/index.md:20-40]()

---

## Compiler Target Backends

Compiler backends generate executable code for specific hardware APIs and architectures, invoked via tools like `iree-compile` [docs/website/docs/guides/deployment-configurations/index.md:29-38]().

| Target Backend | Description | Compatible HAL Devices |
|---|---|---|
| `llvm-cpu` | CPU code generation via LLVM | `local-sync`, `local-task` |
| `vmvx` | Portable interpreter with microkernels | `local-sync`, `local-task` |
| `vulkan-spirv` | SPIR-V for Vulkan compute | `vulkan` |
| `rocm` | HSACO for AMD HIP / ROCm | `hip` |
| `cuda` | PTX for NVIDIA CUDA | `cuda` |
| `metal-spirv` | MSL for Apple Metal | `metal` |

Sources: [docs/website/docs/guides/deployment-configurations/index.md:40-49](), [CMakeLists.txt:466-491]()

---

## Runtime and HAL Drivers

The runtime uses **HAL Drivers** (`iree_hal_driver_t`) to enumerate and initialize **HAL Devices** (`iree_hal_device_t`), which interface with physical hardware accelerators and execution engines [docs/website/docs/guides/deployment-configurations/index.md:78-84]().

### Runtime Architecture and Code Entities

```mermaid
graph LR
  subgraph API["Runtime Entry Points"]
    C_API["C API\n(iree/compiler/API/)"]
    Py_API["Python Bindings\n(runtime/bindings/python/)"]
  end

  subgraph Core["Execution Core"]
    Interpreter["VM Interpreter\n(iree_vm_bytecode_module_t)"]
    HAL_Core["HAL Core Interface\n(iree_hal_device_t)"]
  end

  subgraph Drivers["Hardware Drivers"]
    LocalTask["local-task\n(iree_task_executor_t)"]
    AMDGPU["amdgpu\n(runtime/src/iree/hal/drivers/amdgpu/)"]
    CUDA_Drv["cuda\n(runtime/src/iree/hal/drivers/cuda/)"]
    Vulkan_Drv["vulkan\n(runtime/src/iree/hal/drivers/vulkan/)"]
  end

  C_API --> Interpreter
  Py_API --> Interpreter
  Interpreter --> HAL_Core
  HAL_Core --> LocalTask
  HAL_Core --> AMDGPU
  HAL_Core --> CUDA_Drv
  HAL_Core --> Vulkan_Drv
```

Sources: [docs/website/docs/guides/deployment-configurations/index.md:86-96](), [samples/simple_embedding/CMakeLists.txt:16-35](), [runtime/src/iree/hal/drivers/init.c:1-20]()

---

## 1.1. Repository Structure and Organization

The IREE codebase is organized into top-level directories that separate compiler infrastructure, runtime modules, build configurations, testing suites, and sample integrations. Major directories include `compiler/`, `runtime/`, `build_tools/`, `tests/`, `samples/`, and `integrations/`. The build infrastructure provides dual support for CMake and Bazel, utilizing automated conversion scripts to keep target definitions synchronized.

For detailed information on directory layouts, component organization, and build system integration, see [Repository Structure and Organization](#1.1).

Sources: [docs/website/docs/index.md:8-12](), [README.md:5-9]()

---

## 1.2. Licensing and Legal Framework

IREE is open-source software licensed under the Apache 2.0 license with LLVM Exceptions, balancing permissive use with patent and exception protections. Contributions to the project require adherence to the Developer Certificate of Origin (DCO), a code of conduct managed under LF Projects, and compliance with the Linux Foundation trademark policy regarding the IREE name and logo.

For full legal terms, license clauses, and contribution guidelines, see [Licensing and Legal Framework](#1.2).

Sources: [README.md:100-103](), [docs/website/docs/developers/general/contributing.md:21-40]()

---

# Page: Repository Structure and Organization

# Repository Structure and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazel_to_cmake.cfg.py](.bazel_to_cmake.cfg.py)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [build_tools/bazel/build_defs.oss.bzl](build_tools/bazel/build_defs.oss.bzl)
- [build_tools/bazel/iree_bitcode_library.bzl](build_tools/bazel/iree_bitcode_library.bzl)
- [build_tools/bazel/iree_cc_fuzz.bzl](build_tools/bazel/iree_cc_fuzz.bzl)
- [build_tools/bazel/workspace.bzl](build_tools/bazel/workspace.bzl)
- [build_tools/bazel_to_cmake/bazel_to_cmake.py](build_tools/bazel_to_cmake/bazel_to_cmake.py)
- [build_tools/bazel_to_cmake/bazel_to_cmake_converter.py](build_tools/bazel_to_cmake/bazel_to_cmake_converter.py)
- [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py](build_tools/bazel_to_cmake/bazel_to_cmake_targets.py)
- [build_tools/cmake/iree_bitcode_library.cmake](build_tools/cmake/iree_bitcode_library.cmake)
- [build_tools/cmake/iree_cc_fuzz.cmake](build_tools/cmake/iree_cc_fuzz.cmake)
- [build_tools/scripts/git/runtime_submodules.txt](build_tools/scripts/git/runtime_submodules.txt)
- [docs/website/docs/developers/debugging/fuzzing.md](docs/website/docs/developers/debugging/fuzzing.md)
- [experimental/README.md](experimental/README.md)
- [runtime/src/iree/builtins/device/CMakeLists.txt](runtime/src/iree/builtins/device/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/BUILD.bazel](runtime/src/iree/builtins/ukernel/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/CMakeLists.txt](runtime/src/iree/builtins/ukernel/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/BUILD.bazel](runtime/src/iree/builtins/ukernel/arch/arm_64/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/arm_64/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/BUILD.bazel](runtime/src/iree/builtins/ukernel/arch/x86_64/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/x86_64/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/common_x86_64.h](runtime/src/iree/builtins/ukernel/arch/x86_64/common_x86_64.h)
- [runtime/src/iree/hal/drivers/BUILD.bazel](runtime/src/iree/hal/drivers/BUILD.bazel)
- [runtime/src/iree/hal/drivers/CMakeLists.txt](runtime/src/iree/hal/drivers/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/amdgpu/cts/CMakeLists.txt](runtime/src/iree/hal/drivers/amdgpu/cts/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/cuda/cts/CMakeLists.txt](runtime/src/iree/hal/drivers/cuda/cts/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/cuda/registration/BUILD.bazel](runtime/src/iree/hal/drivers/cuda/registration/BUILD.bazel)
- [runtime/src/iree/hal/drivers/cuda/registration/CMakeLists.txt](runtime/src/iree/hal/drivers/cuda/registration/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/init.c](runtime/src/iree/hal/drivers/init.c)
- [runtime/src/iree/hal/drivers/local_sync/cts/CMakeLists.txt](runtime/src/iree/hal/drivers/local_sync/cts/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/local_task/cts/CMakeLists.txt](runtime/src/iree/hal/drivers/local_task/cts/CMakeLists.txt)
- [runtime/src/iree/schemas/BUILD.bazel](runtime/src/iree/schemas/BUILD.bazel)
- [runtime/src/iree/schemas/CMakeLists.txt](runtime/src/iree/schemas/CMakeLists.txt)
- [samples/simple_embedding/BUILD.bazel](samples/simple_embedding/BUILD.bazel)
- [samples/simple_embedding/CMakeLists.txt](samples/simple_embedding/CMakeLists.txt)
- [samples/static_library/CMakeLists.txt](samples/static_library/CMakeLists.txt)
- [tools/build_config_template.txt.in](tools/build_config_template.txt.in)

</details>



This document describes the overall structure and organization of the IREE repository, covering the dual build system architecture, major directory layouts (`compiler/`, `runtime/`, `build_tools/`, `tests/`, `samples/`, `integrations/`), component organization, and third-party dependency management. For information about specific compilation workflows, see [Build System and Infrastructure](#2). For testing infrastructure details, see [Runtime and HAL](#5).

## Repository Layout Overview

IREE is organized as a monorepo with clear separation between major subsystems and a dual build system supporting both CMake and Bazel. The repository follows a structured layout with dedicated directories for compiler components, runtime systems, testing infrastructure, integration layers, and build tools.

### Top-Level Directory Structure

```mermaid
graph TD
    Root["IREE Repository Root"]
    
    subgraph "Core Systems"
        Compiler["compiler/"]
        Runtime["runtime/"]
        Tools["tools/"]
    end
    
    subgraph "Build & Infrastructure"
        BuildTools["build_tools/"]
        ThirdParty["third_party/"]
        Tests["tests/"]
    end
    
    subgraph "Integrations & Samples"
        Integrations["integrations/"]
        Samples["samples/"]
        Experimental["experimental/"]
        Docs["docs/"]
    end
    
    subgraph "Configuration Files"
        CMakeFile["CMakeLists.txt"]
        BazelFile["BUILD.bazel"]
        BazelRC[".bazelrc"]
        GitMods[".gitmodules"]
    end
    
    Root --> Compiler
    Root --> Runtime
    Root --> Tools
    Root --> BuildTools
    Root --> ThirdParty
    Root --> Tests
    Root --> Integrations
    Root --> Samples
    Root --> Experimental
    Root --> Docs
    Root --> CMakeFile
    Root --> BazelFile
    Root --> BazelRC
    Root --> GitMods
```

**Sources:** [CMakeLists.txt:1-15](), [.gitmodules:1-39](), [.github/CODEOWNERS:14-53]()

### Major Subdirectories and Responsibilities

*   `compiler/`: Contains the MLIR-based compiler infrastructure, including input frontends (`compiler/plugins/input/`) [/.github/CODEOWNERS:46](), target backends (`compiler/plugins/target/`) [/.github/CODEOWNERS:47](), codegen pipelines (`compiler/src/iree/compiler/Codegen/`) [/.github/CODEOWNERS:50](), custom dialects (`compiler/src/iree/compiler/Dialect/`) [/.github/CODEOWNERS:60-64](), and optimization passes [/.github/CODEOWNERS:66-70]().
*   `runtime/`: Contains the C-based core runtime, including the Hardware Abstraction Layer (`runtime/src/iree/hal/`), VM execution engine (`runtime/src/iree/vm/`), base utilities (`runtime/src/iree/base/`), built-in microkernels (`runtime/src/iree/builtins/ukernel/`) [/.github/CODEOWNERS:80](), and language bindings (`runtime/bindings/`) [/.github/CODEOWNERS:23-24]().
*   `build_tools/`: Scripts, CI configurations, container definitions, and build system integration scripts (such as `bazel_to_cmake/`) [/.github/CODEOWNERS:32-35]().
*   `tests/`: Comprehensive end-to-end tests, compliance test suites (CTS), and external integration test suites [/.github/CODEOWNERS:42]().
*   `samples/`: Documentation-by-example projects showing how to embed IREE, write custom modules, and deploy models across platforms.
*   `integrations/`: Framework adapters such as PJRT for JAX/XLA and TensorFlow/TFLite import pipelines.
*   `tools/`: Command-line tools like `iree-compile`, `iree-run-module`, and `iree-benchmark-module` [/.github/CODEOWNERS:39]().
*   `third_party/`: Pinned external dependencies managed as Git submodules [/.github/CODEOWNERS:14-21]().

**Sources:** [.github/CODEOWNERS:14-85](), [.gitmodules:1-39]()

## Build System Architecture

IREE employs a dual build system architecture supporting both CMake (primary for many users and downstream integrations) and Bazel (used for internal development and CI) with automated conversion between the two systems via `bazel_to_cmake`.

### Dual Build System Integration

The relationship between CMake and Bazel is maintained through automatic conversion scripts and workspace helper configurations.

```mermaid
graph TD
    subgraph "Build Configuration"
        CMakeMain["CMakeLists.txt"]
        BazelMain["BUILD.bazel"]
        WorkspaceBzl["build_tools/bazel/workspace.bzl"]
    end
    
    subgraph "Conversion Layer"
        BazelToCMakeScript["build_tools/bazel_to_cmake/bazel_to_cmake.py"]
        TargetConverterCls["TargetConverter class\nbuild_tools/bazel_to_cmake/bazel_to_cmake_targets.py"]
        ConverterCls["BuildFileFunctions class\nbuild_tools/bazel_to_cmake/bazel_to_cmake_converter.py"]
    end
    
    subgraph "Generated CMake System"
        GeneratedCMake["CMakeLists.txt files\n(Autogenerated from BUILD.bazel)"]
        CMakeMacros["iree_cc_library\niree_cc_binary\niree_bitcode_library"]
    end
    
    BazelMain --> BazelToCMakeScript
    BazelToCMakeScript --> TargetConverterCls
    BazelToCMakeScript --> ConverterCls
    TargetConverterCls --> GeneratedCMake
    ConverterCls --> GeneratedCMake
    CMakeMain --> CMakeMacros
    WorkspaceBzl --> BazelMain
```

**Sources:** [CMakeLists.txt:1-40](), [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:11-30](), [build_tools/bazel_to_cmake/bazel_to_cmake_converter.py:117-135](), [build_tools/bazel/workspace.bzl:1-10]()

### CMake Configuration Options

The root `CMakeLists.txt` exposes various global options controlling compilation behaviors, tracing, sanitizers, and hardware targets [CMakeLists.txt:47-90]():
*   `IREE_ENABLE_RUNTIME_TRACING`: Enables instrumented runtime tracing (e.g., via Tracy) [CMakeLists.txt:47-47]().
*   `IREE_BUILD_COMPILER`: Controls whether the IREE compiler components are built [CMakeLists.txt:80-80]().
*   `IREE_BUILD_PYTHON_BINDINGS`: Builds Python bindings for runtime and compiler [CMakeLists.txt:86-86]().
*   `IREE_BUILD_BUNDLED_LLVM`: Builds the bundled `llvm-project` submodule rather than using a pre-installed LLVM instance [CMakeLists.txt:88-88]().

**Sources:** [CMakeLists.txt:47-130]()

## Third-Party Dependency Management

IREE manages external dependencies through Git submodules located under `third_party/` [.gitmodules:1-39]() and specialized Bazel workspace repository rules defined in `build_tools/bazel/workspace.bzl` [build_tools/bazel/workspace.bzl:1-10]().

### Submodule Organization

```mermaid
graph TB
    subgraph "third_party/"
        LLVMProject["llvm-project\n(Compiler/MLIR foundation)"]
        StableHLO["stablehlo\n(StableHLO dialect & passes)"]
        TorchMLIR["torch-mlir\n(PyTorch frontend integration)"]
        Tracy["tracy\n(Performance profiling)"]
        FlatCC["flatcc\n(FlatBuffers serialization)"]
        GTest["googletest\n(Unit testing framework)"]
        VulkanHeaders["vulkan_headers\n(Vulkan graphics/compute API)"]
    end
```

**Sources:** [.gitmodules:1-39](), [.github/CODEOWNERS:14-22]()

### Workspace Rules and External Configuration

Repository dependencies like Torch-MLIR and CUDA toolkits are dynamically configured via workspace repository rules in `build_tools/bazel/workspace.bzl`:
*   `torch_mlir_auto_configure`: Inspects environment variables (such as `IREE_INPUT_TORCH`) and executes configuration overlay scripts from `third_party/torch-mlir` [build_tools/bazel/workspace.bzl:71-134]().
*   `cuda_auto_configure`: Probes the environment for CUDA toolkit paths (`IREE_CUDA_TOOLKIT_ROOT`) to configure `iree_cuda` repository targets [build_tools/bazel/workspace.bzl:24-69]().

**Sources:** [build_tools/bazel/workspace.bzl:1-150]()

---

# Page: Licensing and Legal Framework

# Licensing and Legal Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/setup.yml](.github/workflows/setup.yml)
- [.gitignore](.gitignore)
- [AUTHORS](AUTHORS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [README.md](README.md)
- [build_tools/cmake/iree_tablegen_doc.cmake](build_tools/cmake/iree_tablegen_doc.cmake)
- [build_tools/cmake/iree_tablegen_library.cmake](build_tools/cmake/iree_tablegen_library.cmake)
- [build_tools/github_actions/configure_ci.py](build_tools/github_actions/configure_ci.py)
- [build_tools/github_actions/configure_ci_test.py](build_tools/github_actions/configure_ci_test.py)
- [docs/website/docs/developers/general/contributing.md](docs/website/docs/developers/general/contributing.md)
- [docs/website/docs/developers/general/github-actions.md](docs/website/docs/developers/general/github-actions.md)
- [docs/website/docs/developers/general/release-management.md](docs/website/docs/developers/general/release-management.md)
- [docs/website/docs/guides/deployment-configurations/index.md](docs/website/docs/guides/deployment-configurations/index.md)
- [docs/website/docs/guides/index.md](docs/website/docs/guides/index.md)
- [docs/website/docs/guides/ml-frameworks/index.md](docs/website/docs/guides/ml-frameworks/index.md)
- [docs/website/docs/index.md](docs/website/docs/index.md)
- [docs/website/docs/reference/bindings/index.md](docs/website/docs/reference/bindings/index.md)
- [docs/website/docs/reference/glossary.md](docs/website/docs/reference/glossary.md)
- [docs/website/docs/reference/index.md](docs/website/docs/reference/index.md)
- [docs/website/docs/reference/mlir-dialects/.gitignore](docs/website/docs/reference/mlir-dialects/.gitignore)
- [docs/website/docs/reference/mlir-dialects/index.md](docs/website/docs/reference/mlir-dialects/index.md)
- [docs/website/generate_extra_files.sh](docs/website/generate_extra_files.sh)
- [docs/website/mkdocs.yml](docs/website/mkdocs.yml)
- [docs/website/postprocess_dialect_docs.py](docs/website/postprocess_dialect_docs.py)

</details>



This document covers IREE's licensing terms, legal compliance requirements, and intellectual property policies. It outlines the Apache License 2.0 with LLVM exceptions that governs IREE's source code, trademark policies for IREE-related artwork, governance structures under the LF AI & Data Foundation, and legal compliance guidelines for contributors and users.

## License Overview

IREE is distributed under the Apache License 2.0 with LLVM exceptions. This licensing framework provides broad permissions for use, modification, and redistribution while maintaining compatibility with the LLVM ecosystem and enabling integration with GPL-licensed software.

### License Structure and Identifiers

Every source file in the repository carries a standard header block identifying the license. For example, in [`build_tools/github_actions/configure_ci.py:3-7]() and [.github/workflows/setup.yml:1-5]():

```python
# Copyright 2022 The IREE Authors
#
# Licensed under the Apache License v2.0 with LLVM Exceptions.
# See https://llvm.org/LICENSE.txt for license information.
# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
```

The SPDX identifier `Apache-2.0 WITH LLVM-exception` appears throughout the codebase as the machine-readable shorthand for the combined license [build_tools/github_actions/configure_ci.py:3-7](), [.github/workflows/setup.yml:1-5]().

**Diagram — License Structure and Source Header Mapping:**

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    LICENSEfile["LICENSE file"]
    AL2["Apache License 2.0"]
    LLVMEXC["LLVM Exceptions"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    PythonHeader["build_tools/github_actions/configure_ci.py\n(SPDX Header lines 3-7)"]
    WorkflowHeader[".github/workflows/setup.yml\n(SPDX Header lines 1-5)"]
    MarkdownNotice["README.md\n(License Section lines 100-104)"]
    end

    LICENSEfile --> AL2
    LICENSEfile --> LLVMEXC

    AL2 --> PythonHeader
    LLVMEXC --> WorkflowHeader
    AL2 --> MarkdownNotice
```

Sources: [build_tools/github_actions/configure_ci.py:3-7](), [.github/workflows/setup.yml:1-5](), [README.md:100-103]()

## LLVM Exceptions

The LLVM exceptions provide additional flexibility beyond the standard Apache 2.0 license, specifically addressing compilation scenarios and GPL compatibility.

### Object Form Embedding Exception

This exception addresses the scenario where IREE compiler components or runtime libraries are embedded into compiled software.

* **Trigger condition:** Portions of IREE are embedded into an object form as a result of compiling source code [README.md:5-9]().
* **Effect:** Requirements to include a full copy of the license text or mark modified files are waived for those embedded portions in the resulting object form. Downstream binary distributions (such as edge deployment runtimes) do not need to reproduce the entire license text in binary-only distribution packages.

### GPL Compatibility Exception

This exception enables IREE to be combined or linked with GPLv2-licensed software. If a legal review determines that certain Apache 2.0 clauses conflict with GPLv2 conditions, those specific clauses are waived to ensure downstream compatibility.

Sources: [README.md:5-9](), [README.md:100-103]()

## Contribution Framework and Governance

### Developer Certificate of Origin (DCO)

IREE requires all contributors to certify that they have the right to submit the code they are contributing. This is enforced via the Developer Certificate of Origin (DCO) [docs/website/docs/developers/general/contributing.md:37-41]().

* **Sign-off requirement:** Contributors must add a `Signed-off-by` git trailer to all commit messages [docs/website/docs/developers/general/contributing.md:118-129]().
* **Cryptographic signing:** Organization members are encouraged to sign commits using GPG or SSH keys as an alternative to explicit sign-off text [docs/website/docs/developers/general/contributing.md:72-117]().
* **DCO GitHub App:** An automated check verifies that all commits in a Pull Request are either cryptographically signed or include the sign-off trailer [docs/website/docs/developers/general/contributing.md:65-71]().

### Project Governance and Technical Steering Committee

IREE is a sandbox-stage project of the **LF AI & Data Foundation** [README.md:22-23](), [docs/website/docs/developers/general/contributing.md:26-27](). Technical oversight is maintained by the Technical Steering Committee (TSC) as established in the [IREE Technical Charter](https://github.com/lfai/foundation/blob/main/technical%20project%20charters/IREE%20Technical%20Charter%20Final%205-14-2024.docx.pdf) [docs/website/docs/developers/general/contributing.md:26-30](). Voting members and operational procedures are documented in [`CONTRIBUTING.md`]() and [`MAINTAINERS.md`]() [docs/website/docs/developers/general/contributing.md:31-35](), [CONTRIBUTING.md:17-38]().

**Diagram — Contribution Verification to Code Inclusion:**

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    DCOPolicy["Developer Certificate of Origin Policy\n(contributing.md)"]
    TSCGovernance["Technical Steering Committee\n(CONTRIBUTING.md)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    GitHubActionSetup[".github/workflows/setup.yml\n(Workflow Call & Concurrency)"]
    ConfigureCIScript["build_tools/github_actions/configure_ci.py\n(PR Trailer Parsing & CI Control)"]
    ConfigureCITest["build_tools/github_actions/configure_ci_test.py\n(Unit Tests for CI Trailers)"]
    end

    DCOPolicy --> GitHubActionSetup
    TSCGovernance --> ConfigureCIScript
    ConfigureCIScript --> ConfigureCITest
```

Sources: [README.md:22-23](), [docs/website/docs/developers/general/contributing.md:26-71](), [docs/website/docs/developers/general/contributing.md:118-129](), [CONTRIBUTING.md:17-38](), [build_tools/github_actions/configure_ci.py:58-75](), [build_tools/github_actions/configure_ci_test.py:16-51]()

## Trademark and Logo Usage

IREE-related logos, branding assets, and project artwork are explicitly excluded from the source code license and are governed instead by the **Linux Foundation Trademark Policy** [docs/website/mkdocs.yml:85-88]().

* **Project Affiliation:** IREE joined the LF AI & Data Foundation as a sandbox project in May 2024 [README.md:22-23]().
* **Logo Display:** Project icons and logos are maintained within documentation and web assets under trademark governance rules [docs/website/mkdocs.yml:9-10](), [docs/website/mkdocs.yml:85-88]().
* **Website Footer:** Copyright and trademark notices are explicitly maintained in documentation configuration files [docs/website/mkdocs.yml:85-88]().

**Diagram — Intellectual Property Scope Separation:**

```mermaid
graph TB
    Project["IREE Project Intellectual Property"]

    Project --> SourceCode["Source Code and Scripts"]
    Project --> Branding["Logos and Trademarks"]

    SourceCode --> ApacheLLVM["Apache-2.0 WITH LLVM-exception\nCovered files: .py, .cpp, .h, .yml"]
    Branding --> LFPolicy["Linux Foundation Trademark Policy\nCovered entities: .svg icons, wordmarks, artwork"]
```

Sources: [README.md:22-23](), [docs/website/mkdocs.yml:9-10](), [docs/website/mkdocs.yml:85-88]()

## Compliance in Releases and Packaging

Releases and package distributions enforce versioning and legal metadata compliance through automated CI pipelines and packaging workflows.

| Artifact Category | Package Identifier | Governance / Policy Source |
|-------------------|--------------------|----------------------------|
| Compiler Package | `iree-base-compiler` | CalVer schema and Apache-2.0 [README.md:36](), [docs/website/docs/developers/general/release-management.md:63]() |
| Runtime Package | `iree-base-runtime` | CalVer schema and Apache-2.0 [README.md:37](), [docs/website/docs/developers/general/release-management.md:64]() |
| Documentation site | `docs/website/` | LF AI & Data Foundation copyright notices [docs/website/mkdocs.yml:85-88]() |

Sources: [README.md:36-37](), [docs/website/mkdocs.yml:85-88](), [docs/website/docs/developers/general/release-management.md:63-64]()

---

# Page: Build System and Infrastructure

# Build System and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazel_to_cmake.cfg.py](.bazel_to_cmake.cfg.py)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [build_tools/bazel/build_defs.oss.bzl](build_tools/bazel/build_defs.oss.bzl)
- [build_tools/bazel/cc_binary_benchmark.bzl](build_tools/bazel/cc_binary_benchmark.bzl)
- [build_tools/bazel/iree.bazelrc](build_tools/bazel/iree.bazelrc)
- [build_tools/bazel/iree_bitcode_library.bzl](build_tools/bazel/iree_bitcode_library.bzl)
- [build_tools/bazel/iree_bytecode_module.bzl](build_tools/bazel/iree_bytecode_module.bzl)
- [build_tools/bazel/iree_c_module.bzl](build_tools/bazel/iree_c_module.bzl)
- [build_tools/bazel/iree_cc_fuzz.bzl](build_tools/bazel/iree_cc_fuzz.bzl)
- [build_tools/bazel/iree_check_test.bzl](build_tools/bazel/iree_check_test.bzl)
- [build_tools/bazel/workspace.bzl](build_tools/bazel/workspace.bzl)
- [build_tools/bazel_to_cmake/bazel_to_cmake.py](build_tools/bazel_to_cmake/bazel_to_cmake.py)
- [build_tools/bazel_to_cmake/bazel_to_cmake_converter.py](build_tools/bazel_to_cmake/bazel_to_cmake_converter.py)
- [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py](build_tools/bazel_to_cmake/bazel_to_cmake_targets.py)
- [build_tools/bin/iree-bazel-cquery](build_tools/bin/iree-bazel-cquery)
- [build_tools/cmake/iree_bitcode_library.cmake](build_tools/cmake/iree_bitcode_library.cmake)
- [build_tools/cmake/iree_bytecode_module.cmake](build_tools/cmake/iree_bytecode_module.cmake)
- [build_tools/cmake/iree_c_module.cmake](build_tools/cmake/iree_c_module.cmake)
- [build_tools/cmake/iree_cc_binary.cmake](build_tools/cmake/iree_cc_binary.cmake)
- [build_tools/cmake/iree_cc_binary_benchmark.cmake](build_tools/cmake/iree_cc_binary_benchmark.cmake)
- [build_tools/cmake/iree_cc_fuzz.cmake](build_tools/cmake/iree_cc_fuzz.cmake)
- [build_tools/cmake/iree_cc_library.cmake](build_tools/cmake/iree_cc_library.cmake)
- [build_tools/cmake/iree_cc_test.cmake](build_tools/cmake/iree_cc_test.cmake)
- [build_tools/cmake/iree_check_test.cmake](build_tools/cmake/iree_check_test.cmake)
- [build_tools/cmake/iree_copts.cmake](build_tools/cmake/iree_copts.cmake)
- [build_tools/cmake/iree_e2e_generated_runner_test.cmake](build_tools/cmake/iree_e2e_generated_runner_test.cmake)
- [build_tools/cmake/iree_hal_cts_test_suite.cmake](build_tools/cmake/iree_hal_cts_test_suite.cmake)
- [build_tools/cmake/iree_lit_test.cmake](build_tools/cmake/iree_lit_test.cmake)
- [build_tools/cmake/iree_macros.cmake](build_tools/cmake/iree_macros.cmake)
- [build_tools/cmake/iree_native_test.cmake](build_tools/cmake/iree_native_test.cmake)
- [build_tools/cmake/iree_python.cmake](build_tools/cmake/iree_python.cmake)
- [build_tools/cmake/iree_static_linker_test.cmake](build_tools/cmake/iree_static_linker_test.cmake)
- [build_tools/cmake/iree_wasm_library.cmake](build_tools/cmake/iree_wasm_library.cmake)
- [build_tools/scripts/git/runtime_submodules.txt](build_tools/scripts/git/runtime_submodules.txt)
- [compiler/src/CMakeLists.txt](compiler/src/CMakeLists.txt)
- [compiler/src/iree/compiler/CMakeLists.txt](compiler/src/iree/compiler/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Utils/SliceUtils.cpp](compiler/src/iree/compiler/Codegen/Utils/SliceUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/SliceUtils.h](compiler/src/iree/compiler/Codegen/Utils/SliceUtils.h)
- [docs/website/docs/developers/debugging/fuzzing.md](docs/website/docs/developers/debugging/fuzzing.md)
- [runtime/src/CMakeLists.txt](runtime/src/CMakeLists.txt)
- [runtime/src/iree/CMakeLists.txt](runtime/src/iree/CMakeLists.txt)
- [runtime/src/iree/builtins/device/CMakeLists.txt](runtime/src/iree/builtins/device/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/BUILD.bazel](runtime/src/iree/builtins/ukernel/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/CMakeLists.txt](runtime/src/iree/builtins/ukernel/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/BUILD.bazel](runtime/src/iree/builtins/ukernel/arch/arm_64/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/arm_64/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/BUILD.bazel](runtime/src/iree/builtins/ukernel/arch/x86_64/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/x86_64/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/common_x86_64.h](runtime/src/iree/builtins/ukernel/arch/x86_64/common_x86_64.h)
- [runtime/src/iree/schemas/BUILD.bazel](runtime/src/iree/schemas/BUILD.bazel)
- [runtime/src/iree/schemas/CMakeLists.txt](runtime/src/iree/schemas/CMakeLists.txt)

</details>



This page provides a high-level overview of IREE's build system infrastructure, covering its dual CMake and Bazel build architectures, dependency management strategies, and configuration options. 

IREE employs a dual build system approach: **CMake** serves as the primary build system for local development, packaging, and distribution, while **Bazel** is used for continuous integration (CI) workflows and hermetic builds.

- For detailed coverage of root CMake options, build macros (`iree_cc_library`, `iree_cc_binary`, `iree_cc_test`, `iree_lit_test`), global compilation flags, and the Bazel-to-CMake translation engine, see [CMake and Bazel Build Configuration](#2.1).
- For details on third-party Git submodules (`llvm-project`, `stablehlo`, `torch-mlir`), branch pinning, version tracking files, and Bazel workspace configurations, see [LLVM Dependencies and Submodule Management](#2.2).

## Dual Build System Architecture

The IREE build infrastructure is designed to maintain parity between CMake and Bazel. Bazel BUILD files serve as the source of truth for target definitions and dependencies, while an automated translation script (`bazel_to_cmake.py`) generates and maintains CMakeLists.txt integration or mirrors configurations via `TargetConverter` [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:11-15]().

```mermaid
graph TD
    subgraph "Source Definitions"
        BF["BUILD.bazel Files"]
        RC["iree.bazelrc"]
    end
    
    subgraph "Build Systems"
        BAZEL["Bazel Build System"]
        CMAKE["CMake Build System<br/>CMakeLists.txt"]
    end
    
    subgraph "Translation & Compatibility"
        B2C["bazel_to_cmake.py"]
        TGT["bazel_to_cmake_targets.py<br/>TargetConverter"]
    end
    
    BF --> BAZEL
    BF --> B2C
    RC --> BAZEL
    B2C --> TGT
    TGT --> CMAKE
    
    style BF fill:none
    style RC fill:none
    style BAZEL fill:none
    style CMAKE fill:none
    style B2C fill:none
    style TGT fill:none
```

**Sources:** [build_tools/bazel/iree.bazelrc:1-60](), [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:11-50]()

## CMake Build Infrastructure

CMake is the primary build system for developers building IREE locally, embedding IREE into other projects, or producing Python wheels and distribution packages.

### Configuration Options and Macros

The root `CMakeLists.txt` defines global configurations for compiler standards (`CMAKE_CXX_STANDARD 17`), target architectures, and optional subsystem inclusions such as compiler building, unit tests, and runtime tracing [CMakeLists.txt:22-86](). Project-wide compilation options are standardized in `build_tools/cmake/iree_copts.cmake`, which applies visibility controls, warning flags, and platform-specific definitions across all targets [build_tools/cmake/iree_copts.cmake:1-82]().

Custom CMake macros enforce structure and consistency across libraries and tests:
- `iree_cc_library` and `iree_cc_binary` manage library compilation and binary output.
- `iree_cc_test` and `iree_lit_test` handle unit and integration testing execution.

For detailed configuration parameters (HAL drivers, compiler backends, sanitizers, and plugins) and macro internals, see [CMake and Bazel Build Configuration](#2.1).

**Sources:** [CMakeLists.txt:22-110](), [build_tools/cmake/iree_copts.cmake:1-82]()

## Bazel Build Infrastructure

Bazel is utilized extensively within IREE's GitHub Actions CI pipeline to ensure hermetic builds and leverage robust remote caching capabilities.

### Bazel Configuration and Bzlmod

Bazel builds are configured via `.bazelrc`, which establishes default compiler modes (`build --compilation_mode=opt`), warning diagnostics (`build:generic_clang --copt=-Wall`), and flag aliases mapping user-facing options to internal build settings (e.g., `iree_drivers`, `iree_compiler_plugins`) [build_tools/bazel/iree.bazelrc:20-55](). Bzlmod is enabled to manage external dependencies such as LLVM and MLIR cleanly [build_tools/bazel/iree.bazelrc:13]().

For further details on workspace definitions and target mapping rules, see [CMake and Bazel Build Configuration](#2.1) and [LLVM Dependencies and Submodule Management](#2.2).

**Sources:** [build_tools/bazel/iree.bazelrc:1-60]()

## Dependency Management and Submodules

IREE integrates tightly with the LLVM project and various MLIR dialects (such as StableHLO and Torch-MLIR) via Git submodules. 

```mermaid
graph TD
    subgraph "IREE Repository Root"
        ROOT["IREE Core Source Code"]
        SUBMODULES[".gitmodules"]
    end
    
    subgraph "Third-Party Submodules"
        LLVM["third_party/llvm-project"]
        STABLEHLO["third_party/stablehlo"]
        TORCH["third_party/torch-mlir"]
        TRACY["third_party/tracy"]
    end
    
    ROOT --> SUBMODULES
    SUBMODULES --> LLVM
    SUBMODULES --> STABLEHLO
    SUBMODULES --> TORCH
    SUBMODULES --> TRACY
    
    style ROOT fill:none
    style SUBMODULES fill:none
    style LLVM fill:none
    style STABLEHLO fill:none
    style TORCH fill:none
    style TRACY fill:none
```

For complete documentation on pinning strategies, version tracking files (`SUBMODULE_VERSIONS.txt`), automated submodule update workflows, and Bazel `workspace.bzl` configurations, see [LLVM Dependencies and Submodule Management](#2.2).

**Sources:** [.gitmodules:1-39]()

---

# Page: CMake and Bazel Build Configuration

# CMake and Bazel Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazel_to_cmake.cfg.py](.bazel_to_cmake.cfg.py)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [build_tools/bazel/build_defs.oss.bzl](build_tools/bazel/build_defs.oss.bzl)
- [build_tools/bazel/cc_binary_benchmark.bzl](build_tools/bazel/cc_binary_benchmark.bzl)
- [build_tools/bazel/iree.bazelrc](build_tools/bazel/iree.bazelrc)
- [build_tools/bazel/iree_bitcode_library.bzl](build_tools/bazel/iree_bitcode_library.bzl)
- [build_tools/bazel/iree_bytecode_module.bzl](build_tools/bazel/iree_bytecode_module.bzl)
- [build_tools/bazel/iree_c_module.bzl](build_tools/bazel/iree_c_module.bzl)
- [build_tools/bazel/iree_cc_fuzz.bzl](build_tools/bazel/iree_cc_fuzz.bzl)
- [build_tools/bazel/iree_check_test.bzl](build_tools/bazel/iree_check_test.bzl)
- [build_tools/bazel/workspace.bzl](build_tools/bazel/workspace.bzl)
- [build_tools/bazel_to_cmake/bazel_to_cmake.py](build_tools/bazel_to_cmake/bazel_to_cmake.py)
- [build_tools/bazel_to_cmake/bazel_to_cmake_converter.py](build_tools/bazel_to_cmake/bazel_to_cmake_converter.py)
- [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py](build_tools/bazel_to_cmake/bazel_to_cmake_targets.py)
- [build_tools/bin/iree-bazel-cquery](build_tools/bin/iree-bazel-cquery)
- [build_tools/cmake/build_all.sh](build_tools/cmake/build_all.sh)
- [build_tools/cmake/build_and_test_asan.sh](build_tools/cmake/build_and_test_asan.sh)
- [build_tools/cmake/build_and_test_tsan.sh](build_tools/cmake/build_and_test_tsan.sh)
- [build_tools/cmake/build_android.sh](build_tools/cmake/build_android.sh)
- [build_tools/cmake/build_riscv.sh](build_tools/cmake/build_riscv.sh)
- [build_tools/cmake/build_runtime_emscripten.sh](build_tools/cmake/build_runtime_emscripten.sh)
- [build_tools/cmake/ctest_all.sh](build_tools/cmake/ctest_all.sh)
- [build_tools/cmake/iree_bitcode_library.cmake](build_tools/cmake/iree_bitcode_library.cmake)
- [build_tools/cmake/iree_bytecode_module.cmake](build_tools/cmake/iree_bytecode_module.cmake)
- [build_tools/cmake/iree_c_module.cmake](build_tools/cmake/iree_c_module.cmake)
- [build_tools/cmake/iree_cc_binary.cmake](build_tools/cmake/iree_cc_binary.cmake)
- [build_tools/cmake/iree_cc_binary_benchmark.cmake](build_tools/cmake/iree_cc_binary_benchmark.cmake)
- [build_tools/cmake/iree_cc_fuzz.cmake](build_tools/cmake/iree_cc_fuzz.cmake)
- [build_tools/cmake/iree_cc_library.cmake](build_tools/cmake/iree_cc_library.cmake)
- [build_tools/cmake/iree_cc_test.cmake](build_tools/cmake/iree_cc_test.cmake)
- [build_tools/cmake/iree_check_test.cmake](build_tools/cmake/iree_check_test.cmake)
- [build_tools/cmake/iree_copts.cmake](build_tools/cmake/iree_copts.cmake)
- [build_tools/cmake/iree_e2e_generated_runner_test.cmake](build_tools/cmake/iree_e2e_generated_runner_test.cmake)
- [build_tools/cmake/iree_hal_cts_test_suite.cmake](build_tools/cmake/iree_hal_cts_test_suite.cmake)
- [build_tools/cmake/iree_lit_test.cmake](build_tools/cmake/iree_lit_test.cmake)
- [build_tools/cmake/iree_macros.cmake](build_tools/cmake/iree_macros.cmake)
- [build_tools/cmake/iree_native_test.cmake](build_tools/cmake/iree_native_test.cmake)
- [build_tools/cmake/iree_python.cmake](build_tools/cmake/iree_python.cmake)
- [build_tools/cmake/iree_static_linker_test.cmake](build_tools/cmake/iree_static_linker_test.cmake)
- [build_tools/cmake/iree_wasm_library.cmake](build_tools/cmake/iree_wasm_library.cmake)
- [build_tools/cmake/run_riscv_test.sh](build_tools/cmake/run_riscv_test.sh)
- [build_tools/cmake/test_riscv.sh](build_tools/cmake/test_riscv.sh)
- [build_tools/riscv/riscv_bootstrap.sh](build_tools/riscv/riscv_bootstrap.sh)
- [build_tools/scripts/git/runtime_submodules.txt](build_tools/scripts/git/runtime_submodules.txt)
- [compiler/src/CMakeLists.txt](compiler/src/CMakeLists.txt)
- [compiler/src/iree/compiler/CMakeLists.txt](compiler/src/iree/compiler/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Utils/SliceUtils.cpp](compiler/src/iree/compiler/Codegen/Utils/SliceUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/SliceUtils.h](compiler/src/iree/compiler/Codegen/Utils/SliceUtils.h)
- [docs/website/docs/building-from-source/android.md](docs/website/docs/building-from-source/android.md)
- [docs/website/docs/building-from-source/getting-started.md](docs/website/docs/building-from-source/getting-started.md)
- [docs/website/docs/building-from-source/ios.md](docs/website/docs/building-from-source/ios.md)
- [docs/website/docs/building-from-source/riscv.md](docs/website/docs/building-from-source/riscv.md)
- [docs/website/docs/developers/building/cmake-options.md](docs/website/docs/developers/building/cmake-options.md)
- [docs/website/docs/developers/debugging/fuzzing.md](docs/website/docs/developers/debugging/fuzzing.md)
- [runtime/src/CMakeLists.txt](runtime/src/CMakeLists.txt)
- [runtime/src/iree/CMakeLists.txt](runtime/src/iree/CMakeLists.txt)
- [runtime/src/iree/builtins/device/CMakeLists.txt](runtime/src/iree/builtins/device/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/BUILD.bazel](runtime/src/iree/builtins/ukernel/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/CMakeLists.txt](runtime/src/iree/builtins/ukernel/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/BUILD.bazel](runtime/src/iree/builtins/ukernel/arch/arm_64/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/arm_64/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/BUILD.bazel](runtime/src/iree/builtins/ukernel/arch/x86_64/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/x86_64/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/common_x86_64.h](runtime/src/iree/builtins/ukernel/arch/x86_64/common_x86_64.h)
- [runtime/src/iree/schemas/BUILD.bazel](runtime/src/iree/schemas/BUILD.bazel)
- [runtime/src/iree/schemas/CMakeLists.txt](runtime/src/iree/schemas/CMakeLists.txt)
- [tests/riscv32/smoke.sh](tests/riscv32/smoke.sh)

</details>



## Purpose and Scope

This document details IREE's dual build system configuration that supports both CMake and Bazel. It covers the root `CMakeLists.txt` options (including HAL drivers, compiler backends, input dialects, tracing providers, sanitizers, and plugin paths), core build macros (`iree_cc_library`, `iree_cc_binary`, `iree_cc_test`, `iree_lit_test`), global compiler flags in `iree_copts.cmake`, and the target mapping infrastructure (`bazel_to_cmake_targets.py`) used to synchronize the two systems.

## Dual Build System Architecture

IREE maintains parallel build support through CMake (primary development system) and Bazel (used for CI and hermetic builds). The systems share configuration through automated conversion and synchronized compiler options.

### Build System Overview

```mermaid
graph TB
    subgraph "Build Configuration Sources"
        CMAKE_ROOT["CMakeLists.txt<br/>Main CMake Config"]
        BAZEL_RC["build_tools/bazel/iree.bazelrc<br/>Bazel Options"]
        COPTS["build_tools/cmake/iree_copts.cmake<br/>Compiler Options"]
    end
    
    subgraph "Configuration Processing"
        CMAKE_MACROS["build_tools/cmake/iree_macros.cmake<br/>CMake Utilities"]
        B2C_CONVERTER["build_tools/bazel_to_cmake/bazel_to_cmake_targets.py<br/>TargetConverter"]
    end
    
    subgraph "Build Outputs"
        CMAKE_BUILD["CMake Build<br/>Native Development"]
        BAZEL_BUILD["Bazel Build<br/>CI & Hermetic Builds"]
    end
    
    CMAKE_ROOT --> CMAKE_MACROS
    COPTS --> CMAKE_MACROS
    BAZEL_RC --> B2C_CONVERTER
    CMAKE_MACROS --> CMAKE_BUILD
    B2C_CONVERTER --> CMAKE_BUILD
    BAZEL_RC --> BAZEL_BUILD
    
    CMAKE_ROOT -.-> BAZEL_RC
    note1["Synchronized<br/>Compiler Flags"]
    COPTS -.-> note1
    BAZEL_RC -.-> note1
```

Sources: [CMakeLists.txt:1-150](), [build_tools/bazel/iree.bazelrc:1-160](), [build_tools/cmake/iree_copts.cmake:1-150]()

## CMake Configuration System

### Root Configuration Options

The main configuration is controlled through the root `CMakeLists.txt` using `option()` and `set()` commands. These options determine which components, drivers, backends, input dialects, and sanitizers are built.

| Option | Default | Description |
|--------|---------|-------------|
| `IREE_BUILD_COMPILER` | `ON` | Builds the IREE compiler stack. [CMakeLists.txt:80-80]() |
| `IREE_BUILD_TESTS` | `ON` | Builds IREE unit tests. [CMakeLists.txt:81-81]() |
| `IREE_ENABLE_RUNTIME_TRACING` | `OFF` | Enables instrumented runtime tracing. [CMakeLists.txt:47-47]() |
| `IREE_ENABLE_COMPILER_TRACING` | `OFF` | Enables instrumented compiler tracing. [CMakeLists.txt:48-48]() |
| `IREE_TRACING_PROVIDER` | `tracy` | Chooses built-in tracing implementation (e.g., `tracy`). [CMakeLists.txt:57-57]() |
| `IREE_HAL_DRIVER_*` | Varies | Enables specific HAL drivers (`CUDA`, `HIP`, `LOCAL_SYNC`, `LOCAL_TASK`, `VULKAN`, etc.). [CMakeLists.txt:190-210]() |
| `IREE_TARGET_BACKEND_*` | Varies | Enables compiler backends (`LLVM_CPU`, `ROCM`, `CUDA`, `VULKAN_SPIRV`, `VMVX`, etc.). [CMakeLists.txt:220-250]() |
| `IREE_INPUT_*` | Varies | Enables input dialects (`STABLEHLO`, `TOSA`, `TORCH`). [CMakeLists.txt:260-275]() |
| `IREE_ENABLE_ASAN` | `OFF` | Enables AddressSanitizer instrumentation. [build_tools/cmake/build_and_test_asan.sh:36-36]() |

### Core Build Macros

IREE provides several CMake macros in `build_tools/cmake/` to standardize target creation and ensure parity with Bazel.

#### iree_cc_library
Defines a C++ library. It handles include directories, compiler options, and creates both a namespaced alias (e.g., `iree::base`) and a standard target name.
*   **Implementation:** [build_tools/cmake/iree_cc_library.cmake:1-50]()
*   **Data Flow:** Takes `SRCS`, `HDRS`, and `DEPS`. Dependencies are transformed from Bazel-style labels to CMake targets.

#### iree_cc_binary
Defines an executable. It ensures proper linking of IREE's default options and handling of platform-specific requirements.
*   **Implementation:** [build_tools/cmake/iree_cc_binary.cmake:1-40]()

#### iree_cc_test and iree_lit_test
*   `iree_cc_test`: Creates a GoogleTest-based C++ test target. [build_tools/cmake/iree_cc_test.cmake:1-50]()
*   `iree_lit_test`: Integrates MLIR-style LLVM Integrated Tester (LIT) tests into the CMake/CTest runner. [build_tools/cmake/iree_lit_test.cmake:1-50]()

### Global Compiler Flags (`iree_copts.cmake`)

Global C/C++ options are defined in `build_tools/cmake/iree_copts.cmake`. These are added to *every* IREE target via the core macros.

*   **RTTI and Exceptions:** IREE defaults to `-fno-rtti` and `-fno-exceptions` to match LLVM's default configuration. [build_tools/cmake/iree_copts.cmake:86-89]()
*   **Visibility:** Symbols are hidden by default using `-fvisibility=hidden` when `IREE_VISIBILITY_HIDDEN` is enabled. [build_tools/cmake/iree_copts.cmake:76-81]()
*   **MSVC Specifics:** Defines `WIN32_LEAN_AND_MEAN` and `NOMINMAX` to avoid header conflicts. [build_tools/cmake/iree_copts.cmake:97-104]()

Sources: [build_tools/cmake/iree_copts.cmake:64-150](), [build_tools/cmake/iree_cc_library.cmake:1-100](), [build_tools/cmake/iree_cc_binary.cmake:1-50]()

## Bazel Configuration System

Bazel settings are primarily stored in `build_tools/bazel/iree.bazelrc`.

*   **Standard Compliance:** Requires C++17. [build_tools/bazel/iree.bazelrc:79-79]()
*   **Warning Levels:** Sets `-Wall` and disables specific high-noise warnings like `-Wno-unused-parameter`. [build_tools/bazel/iree.bazelrc:131-144]()
*   **Build Settings Aliases:** Provides aliases for common flags like `iree_drivers` and `iree_compiler_plugins`. [build_tools/bazel/iree.bazelrc:50-52]()

Sources: [build_tools/bazel/iree.bazelrc:1-160]()

## Bazel to CMake Target Mapping

To maintain parity, IREE uses a script (`bazel_to_cmake.py`) and a mapping database (`bazel_to_cmake_targets.py`) to generate `CMakeLists.txt` files from `BUILD.bazel` files.

### Target Mapping Logic

The `TargetConverter` class in `bazel_to_cmake_targets.py` defines how Bazel labels map to CMake targets.

```mermaid
graph LR
    subgraph "Bazel Labels"
        B_CORE["@iree_core//compiler/src/..."]
        B_LLVM["@llvm-project//mlir:IR"]
        B_STABLE["@stablehlo//:stablehlo_ops"]
    end
    
    subgraph "TargetConverter Mapping"
        MAP_CORE["Strip '@iree_core//' -> 'iree::'"]
        MAP_LLVM["Explicit map to 'MLIRIR'"]
        MAP_STABLE["Explicit map to 'StablehloOps'"]
    end
    
    subgraph "CMake Targets"
        C_CORE["iree::compiler::src::..."]
        C_LLVM["MLIRIR"]
        C_STABLE["StablehloOps"]
    end
    
    B_CORE --> MAP_CORE --> C_CORE
    B_LLVM --> MAP_LLVM --> C_LLVM
    B_STABLE --> MAP_STABLE --> C_STABLE
```

*   **Explicit Mappings:** Handles external projects like LLVM, MLIR, and StableHLO where naming conventions differ significantly between the two systems. [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:27-112]()
*   **Dependency Injection:** Some Bazel dependencies (like `//build_tools:dl`) are mapped to CMake variables (like `${CMAKE_DL_LIBS}`). [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:22-22]()

Sources: [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:11-150](), [build_tools/bazel_to_cmake/bazel_to_cmake_converter.py:25-56]()

## Testing Infrastructure Configuration

IREE uses specialized macros for end-to-end testing, particularly for Matrix Multiplication (Matmul) which requires extensive parameterization.

### iree_check_test
Automates the process of compiling an MLIR source to a `.vmfb` module and running it through `iree-check-module`.
*   **Backend Validation:** Checks if the requested `TARGET_BACKEND` and `DRIVER` are enabled in the current build configuration before defining the test. [build_tools/cmake/iree_check_test.cmake:96-108]()
*   **Label Filtering:** Supports excluding tests based on architecture (e.g., `noriscv`, `noaarch64`) or sanitizers (e.g., `noasan`). [build_tools/cmake/iree_check_test.cmake:7-19]()

### Matmul Test Generation
Matmul tests are often autogenerated to cover various shapes and data types.
*   **Generator:** `generate_e2e_matmul_tests.py` produces the test configurations. [tests/e2e/matmul/generate_e2e_matmul_tests.py:1-50]()
*   **Test Shapes:** Defines `SMALL`, `LARGE`, and `DEFAULT` shape sets to balance coverage and build time. [tests/e2e/matmul/generate_e2e_matmul_tests.py:31-83]()

Sources: [build_tools/cmake/iree_check_test.cmake:45-170](), [tests/e2e/matmul/CMakeLists.txt:13-39](), [tests/e2e/matmul/generate_e2e_matmul_tests.py:19-103]()

---

# Page: LLVM Dependencies and Submodule Management

# LLVM Dependencies and Submodule Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazel_to_cmake.cfg.py](.bazel_to_cmake.cfg.py)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [build_tools/bazel/build_defs.oss.bzl](build_tools/bazel/build_defs.oss.bzl)
- [build_tools/bazel/iree_bitcode_library.bzl](build_tools/bazel/iree_bitcode_library.bzl)
- [build_tools/bazel/iree_cc_fuzz.bzl](build_tools/bazel/iree_cc_fuzz.bzl)
- [build_tools/bazel/workspace.bzl](build_tools/bazel/workspace.bzl)
- [build_tools/bazel_to_cmake/bazel_to_cmake.py](build_tools/bazel_to_cmake/bazel_to_cmake.py)
- [build_tools/bazel_to_cmake/bazel_to_cmake_converter.py](build_tools/bazel_to_cmake/bazel_to_cmake_converter.py)
- [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py](build_tools/bazel_to_cmake/bazel_to_cmake_targets.py)
- [build_tools/cmake/iree_bitcode_library.cmake](build_tools/cmake/iree_bitcode_library.cmake)
- [build_tools/cmake/iree_cc_fuzz.cmake](build_tools/cmake/iree_cc_fuzz.cmake)
- [build_tools/scripts/git/runtime_submodules.txt](build_tools/scripts/git/runtime_submodules.txt)
- [compiler/bindings/c/iree/compiler/dialects/iree_codegen.h](compiler/bindings/c/iree/compiler/dialects/iree_codegen.h)
- [compiler/bindings/c/iree/compiler/dialects/iree_gpu.h](compiler/bindings/c/iree/compiler/dialects/iree_gpu.h)
- [compiler/bindings/python/IREECompilerDialectsModule.cpp](compiler/bindings/python/IREECompilerDialectsModule.cpp)
- [compiler/bindings/python/test/api/tuner_api_test.py](compiler/bindings/python/test/api/tuner_api_test.py)
- [compiler/bindings/python/test/ir/dialects_test.py](compiler/bindings/python/test/ir/dialects_test.py)
- [compiler/plugins/input/StableHLO/Conversion/ConvertCollectives.cpp](compiler/plugins/input/StableHLO/Conversion/ConvertCollectives.cpp)
- [compiler/plugins/input/StableHLO/Conversion/LegalizeControlFlow.cpp](compiler/plugins/input/StableHLO/Conversion/LegalizeControlFlow.cpp)
- [compiler/plugins/input/StableHLO/Conversion/LegalizeShapeComputations.cpp](compiler/plugins/input/StableHLO/Conversion/LegalizeShapeComputations.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Passes.h](compiler/plugins/input/StableHLO/Conversion/Passes.h)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/BUILD.bazel](compiler/plugins/input/StableHLO/Conversion/Preprocessing/BUILD.bazel)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/CMakeLists.txt](compiler/plugins/input/StableHLO/Conversion/Preprocessing/CMakeLists.txt)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/DotGeneralToDot.cpp](compiler/plugins/input/StableHLO/Conversion/Preprocessing/DotGeneralToDot.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/GatherToTorchIndexSelect.cpp](compiler/plugins/input/StableHLO/Conversion/Preprocessing/GatherToTorchIndexSelect.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/StableHLOToStableHLO.cpp](compiler/plugins/input/StableHLO/Conversion/Preprocessing/StableHLOToStableHLO.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/UnfuseBatchNorm.cpp](compiler/plugins/input/StableHLO/Conversion/Preprocessing/UnfuseBatchNorm.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/test/stablehlo_to_stablehlo.mlir](compiler/plugins/input/StableHLO/Conversion/Preprocessing/test/stablehlo_to_stablehlo.mlir)
- [compiler/plugins/input/StableHLO/Conversion/StableHLOToIREEInputDialects.cpp](compiler/plugins/input/StableHLO/Conversion/StableHLOToIREEInputDialects.cpp)
- [compiler/plugins/input/StableHLO/Conversion/StableHLOToLinalgExt.cpp](compiler/plugins/input/StableHLO/Conversion/StableHLOToLinalgExt.cpp)
- [compiler/plugins/input/StableHLO/Conversion/test/stablehlo_to_linalg_ext.mlir](compiler/plugins/input/StableHLO/Conversion/test/stablehlo_to_linalg_ext.mlir)
- [compiler/plugins/input/TOSA/InputConversion/Converti48Toi64.cpp](compiler/plugins/input/TOSA/InputConversion/Converti48Toi64.cpp)
- [compiler/plugins/input/TOSA/InputConversion/StripSignedness.cpp](compiler/plugins/input/TOSA/InputConversion/StripSignedness.cpp)
- [compiler/plugins/input/TOSA/InputConversion/TosaToLinalgExt.cpp](compiler/plugins/input/TOSA/InputConversion/TosaToLinalgExt.cpp)
- [compiler/plugins/input/TOSA/PluginRegistration.cpp](compiler/plugins/input/TOSA/PluginRegistration.cpp)
- [compiler/plugins/input/Torch/CMakeLists.txt](compiler/plugins/input/Torch/CMakeLists.txt)
- [compiler/plugins/input/Torch/InputConversion/BindSymbolicShapes.cpp](compiler/plugins/input/Torch/InputConversion/BindSymbolicShapes.cpp)
- [compiler/plugins/input/Torch/InputConversion/ConvertTorchUnstructuredToLinalgExt.cpp](compiler/plugins/input/Torch/InputConversion/ConvertTorchUnstructuredToLinalgExt.cpp)
- [compiler/plugins/input/Torch/InputConversion/test/bind_symbolic_shapes.mlir](compiler/plugins/input/Torch/InputConversion/test/bind_symbolic_shapes.mlir)
- [compiler/plugins/input/Torch/InputConversion/test/unstructured_linalg_ext.mlir](compiler/plugins/input/Torch/InputConversion/test/unstructured_linalg_ext.mlir)
- [compiler/plugins/input/Torch/torch-mlir-dialects/CMakeLists.txt](compiler/plugins/input/Torch/torch-mlir-dialects/CMakeLists.txt)
- [compiler/plugins/input/Torch/torch-mlir/CMakeLists.txt](compiler/plugins/input/Torch/torch-mlir/CMakeLists.txt)
- [compiler/src/iree/compiler/API/Internal/BUILD.bazel](compiler/src/iree/compiler/API/Internal/BUILD.bazel)
- [compiler/src/iree/compiler/API/Internal/CMakeLists.txt](compiler/src/iree/compiler/API/Internal/CMakeLists.txt)
- [compiler/src/iree/compiler/API/Internal/CompilerDriver.cpp](compiler/src/iree/compiler/API/Internal/CompilerDriver.cpp)
- [compiler/src/iree/compiler/API/Internal/IREECodegenDialectCAPI.cpp](compiler/src/iree/compiler/API/Internal/IREECodegenDialectCAPI.cpp)
- [compiler/src/iree/compiler/API/Internal/IREEGPUDialectCAPI.cpp](compiler/src/iree/compiler/API/Internal/IREEGPUDialectCAPI.cpp)
- [compiler/src/iree/compiler/API/Internal/IREEOptToolEntryPoint.cpp](compiler/src/iree/compiler/API/Internal/IREEOptToolEntryPoint.cpp)
- [compiler/src/iree/compiler/API/api_exports.c](compiler/src/iree/compiler/API/api_exports.c)
- [compiler/src/iree/compiler/API/api_exports.def](compiler/src/iree/compiler/API/api_exports.def)
- [compiler/src/iree/compiler/API/api_exports.ld](compiler/src/iree/compiler/API/api_exports.ld)
- [compiler/src/iree/compiler/API/api_exports.macos.lst](compiler/src/iree/compiler/API/api_exports.macos.lst)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_split_reduction_tests.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_split_reduction_tests.mlir)
- [compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.cpp](compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.h](compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.h)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/RewriteFft.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/RewriteFft.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/integer_divisibility.mlir](compiler/src/iree/compiler/Dialect/Util/Transforms/test/integer_divisibility.mlir)
- [docs/website/docs/developers/debugging/fuzzing.md](docs/website/docs/developers/debugging/fuzzing.md)
- [runtime/src/iree/builtins/device/CMakeLists.txt](runtime/src/iree/builtins/device/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/BUILD.bazel](runtime/src/iree/builtins/ukernel/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/CMakeLists.txt](runtime/src/iree/builtins/ukernel/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/BUILD.bazel](runtime/src/iree/builtins/ukernel/arch/arm_64/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/arm_64/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/BUILD.bazel](runtime/src/iree/builtins/ukernel/arch/x86_64/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/x86_64/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/common_x86_64.h](runtime/src/iree/builtins/ukernel/arch/x86_64/common_x86_64.h)
- [runtime/src/iree/schemas/BUILD.bazel](runtime/src/iree/schemas/BUILD.bazel)
- [runtime/src/iree/schemas/CMakeLists.txt](runtime/src/iree/schemas/CMakeLists.txt)

</details>



This document details how IREE manages its third-party LLVM-related dependencies and submodules, how LLVM branches and commits are pinned, and the integration with both CMake and Bazel build systems. It explains the submodule inventory, the update workflow (`update_llvm_dependent_submodules`), and how Bazel dependency configurations correspond to CMake target mappings.

---

## Overview

IREE tightly integrates LLVM and related MLIR ecosystem projects as essential compiler infrastructure. These dependencies are vendored as Git submodules under `third_party/` rather than relying on system installations, which ensures consistency and reproducibility. The LLVM fork used (`iree-org/llvm-project`) allows staging patches and targeted updates.

The bundled LLVM build is enabled by default via the CMake flag `IREE_BUILD_BUNDLED_LLVM` (default ON), which triggers compilation of the vendored LLVM code alongside the IREE compiler. When disabled, IREE attempts to use an installed LLVM instead.

The key LLVM-related vendor submodules tracked by IREE are:

- `third_party/llvm-project` (fork of LLVM + MLIR)
- `third_party/stablehlo` (StableHLO dialects and passes)
- `third_party/torch-mlir` (Torch ML IR integration)
- `third_party/hip-build-deps` and `third_party/hsa-runtime-headers` (ROCm-related dependencies)

Corresponding submodules are pinned to specific commits in the `.gitmodules` file for deterministic builds.

---

## LLVM/MLIR Dependency Role in IREE

IREE's compiler stack heavily relies on LLVM and MLIR for frontends, lowering passes, and backend code generation. The submodules provide core operations, dialects, passes, and codegen infrastructure.

```mermaid
graph TB
    subgraph "IREE Compiler"
        FLOW_STREAM_HAL["Flow, Stream, HAL dialects"]
        CODEGEN_CPU_GPU["LLVMCPUCodegen / LLVMGPUCodegen backends"]
        COMPILE_BIN["iree-compile binary"]
    end

    subgraph "third_party/llvm-project"
        MLIR_CORE["MLIR dialect and passes"]
        LLVM_IR["LLVM IR and codegen backends"]
        LINALG_DIALECTS["Linalg, Tensor, Arith, Vector Dialects"]
    end

    subgraph "third_party/stablehlo"
        STABLEHLO_OPS["StableHLO Ops, ChloOps, VhloOps"]
    end

    subgraph "third_party/torch-mlir"
        TORCH_MLIR["Torch-MLIR input dialects"]
    end

    FLOW_STREAM_HAL --> MLIR_CORE
    CODEGEN_CPU_GPU --> LLVM_IR
    COMPILE_BIN --> CODEGEN_CPU_GPU
    STABLEHLO_OPS --> FLOW_STREAM_HAL
    TORCH_MLIR --> FLOW_STREAM_HAL
    MLIR_CORE --> LINALG_DIALECTS
    LINALG_DIALECTS --> LLVM_IR
```

Sources: [.gitmodules:4-6](), [.gitmodules:29-33](), [CMakeLists.txt:86]()  

---

## Git Submodules and Version Pinning

IREE defines its third-party dependencies extensively in `.gitmodules`. Each submodule entry specifies a local path and a pinned commit hash to maintain consistent dependency versions.

### Key Submodules

| Submodule Path              | Repository                   | Purpose                                    | .gitmodules Lines |
|----------------------------|------------------------------|--------------------------------------------|-------------------|
| `third_party/llvm-project` | `iree-org/llvm-project`       | Core LLVM and MLIR compiler infrastructure | 4-6               |
| `third_party/stablehlo`    | `iree-org/stablehlo`          | StableHLO dialect and passes                | 28-30             |
| `third_party/torch-mlir`   | `iree-org/torch-mlir`         | Torch MLIR dialects and conversions         | 31-33             |
| `third_party/hip-build-deps` | `iree-org/hip-build-deps`   | ROCm/HIP build dependencies                 | 34-36             |
| `third_party/hsa-runtime-headers` | `iree-org/hsa-runtime-headers` | HSA headers for ROCm                | 37-39             |
| `third_party/googletest`   | `google/googletest`           | Unit testing framework                      | 1-3               |
| `third_party/benchmark`    | `google/benchmark`            | Microbenchmark framework                    | 10-12             |
| `third_party/vulkan_headers` | `KhronosGroup/Vulkan-Headers` | Vulkan API headers                         | 7-9               |
| `third_party/spirv_cross`  | `KhronosGroup/SPIRV-Cross`   | SPIR-V cross compilation tools              | 19-21             |
| `third_party/flatcc`       | `dvidelabs/flatcc`            | FlatBuffers C compiler                       | 16-18             |
| `third_party/tracy`        | `wolfpld/tracy`               | Runtime profiling/tracing                   | 13-15             |
| `third_party/musl`         | `powderluv/musl`              | musl libc for bare-metal                     | 25-27             |
| `third_party/webgpu-headers` | `webgpu-native/webgpu-headers` | WebGPU headers                            | 22-24             |

---

### Runtime vs Full Build Submodules

IREE supports a runtime-only build that skips compiler parts and uses a limited set of submodules. The list of runtime-only submodules is defined in `build_tools/scripts/git/runtime_submodules.txt`.

```mermaid
graph LR
    subgraph "Runtime Submodules (runtime_submodules.txt)"
        RT1["third_party/benchmark"]
        RT2["third_party/flatcc"]
        RT3["third_party/googletest"]
        RT4["third_party/tracy"]
        RT5["third_party/vulkan_headers"]
        RT6["third_party/spirv_cross"]
        RT7["third_party/hip-build-deps"]
        RT8["third_party/hsa-runtime-headers"]
        RT9["third_party/musl"]
        RT10["third_party/webgpu-headers"]
    end

    subgraph "Compiler-Only Submodules (not in runtime list)"
        COMP1["third_party/llvm-project (forked)"]
        COMP2["third_party/stablehlo (forked)"]
        COMP3["third_party/torch-mlir (forked)"]
    end

    FullBuild["Full compiler + runtime build"] --> RuntimeOnly["Runtime-only build"]
    RuntimeOnly --> RT1 & RT2 & RT3 & RT4 & RT5 & RT6 & RT7 & RT8 & RT9 & RT10
    FullBuild --> COMP1 & COMP2 & COMP3
```

This allows cloning and building only the runtime subset for deployment or cross-compilation use cases.

Sources: [.gitmodules:1-39](), [build_tools/scripts/git/runtime_submodules.txt:1-10]()

---

## Update Workflow: `update_llvm_dependent_submodules`

IREE provides the `update_llvm_dependent_submodules` script to assist updating pinned LLVM-related submodules consistently when advancing LLVM or related dependencies.

- The workflow updates `third_party/llvm-project`, `third_party/stablehlo`, and `third_party/torch-mlir` to tested revision(s).
- It writes the corresponding pinned SHAs to `SUBMODULE_VERSIONS.txt` to maintain consistent tracking.
- This process aligns with the goal to avoid breakage by batching updates to the LLVM ecosystem dependencies.

`SUBMODULE_VERSIONS.txt` holds pinned commit hashes for these submodules, used by other update machinery and build system integrations.

---

## Bazel Dependency Configuration

In Bazel, dependencies on these submodules are configured in `build_tools/bazel/workspace.bzl`.

### Key Functions & Rules

- **`configure_iree_submodule_deps`** (lines 150-192): Defines `local_repository` rules for submodules that have no complex configuration, enabling Bazel to locate them on disk as part of the IREE repo. This is used for the LLVM submodules and others [build_tools/bazel/workspace.bzl:150-192]().

- **`torch_mlir_auto_configure`** (lines 71-134): A repository rule that provides conditional injection of the Torch-MLIR submodule depending on the environment variable `IREE_INPUT_TORCH`. It runs an overlay script to configure the complex workspace layout needed for Torch-MLIR [build_tools/bazel/workspace.bzl:71-134]().

- **`cuda_auto_configure`** (lines 24-69): Configures CUDA/toolkit dependencies by probing for CUDA installation paths and creating workspace symlinks to CUDA headers and `libdevice.bc` [build_tools/bazel/workspace.bzl:24-69]().

These functions configure the Bazel workspace to reference submodules correctly regardless of conditional enablement.

---

## Bazel to CMake Target Mapping

Because IREE supports dual build systems (Bazel and CMake), it maintains explicit mappings of Bazel targets to CMake targets in `build_tools/bazel_to_cmake/bazel_to_cmake_targets.py`.

### Overview

- Maps base LLVM and MLIR targets (e.g., `@llvm-project//mlir:GPUDialect`) to CMake targets such as `MLIRGPUDialect` [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:60-81]().
- Groups LLVM backend codegen targets (e.g., `@llvm-project//llvm:AArch64CodeGen`) under a collective macro `IREELLVMCPUTargetDeps` for flexible usage in CMake [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:31-42]().
- Maps StableHLO targets (e.g., `@stablehlo//:stablehlo_ops`) to their CMake equivalent libraries like `StablehloOps` [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:93-104]().
- Handles Torch-MLIR targets and packages into CMake-style names with the prefix `iree::compiler::plugins::input::Torch` [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:117-136]().

This mapping is crucial for the CMake build scripts to resolve and link the complex third-party dependencies correctly, respecting platform and configuration variations.

---

### Data Flow Diagram: Dependency Configuration Between Bazel and CMake

```mermaid
graph TD
    subgraph "Bazel Environment"
        B_WS["workspace.bzl"]
        B_AUTO["torch_mlir_auto_configure"]
        B_SUB["configure_iree_submodule_deps"]
    end

    subgraph "Bazel to CMake Mapping"
        MAP["bazel_to_cmake_targets.py"]
    end

    subgraph "CMake Environment"
        C_MAIN["CMakeLists.txt"]
        C_OPT["IREE_BUILD_BUNDLED_LLVM"]
    end

    B_WS --> B_AUTO
    B_WS --> B_SUB
    B_SUB --> MAP
    MAP --> C_MAIN
    C_MAIN --> C_OPT
```

This data flow shows how workspace rules configure Bazel dependencies, which are translated by the mapping script to inform the CMake build system, which in turn handles compilation options like `IREE_BUILD_BUNDLED_LLVM`.

Sources: [build_tools/bazel/workspace.bzl:24-69](), [build_tools/bazel/workspace.bzl:71-134](), [build_tools/bazel/workspace.bzl:150-192](), [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:10-136](), [CMakeLists.txt:86]()

---

## LLVM Backend Usage in IREE Codegen

IREE compiler backends utilize the LLVM submodule interfaces and dialects during lowering and code generation.

### LLVM CPU Backend

- Converts MLIR executable functions into LLVM functions with an ABI matching IREE's HAL.
- Uses `ConvertHALEntryPointFuncOp` pass which assumes the MLIR functions are `() -> ()` and performs argument lowering using `HALDispatchABI` [compiler/src/iree/compiler/Codegen/LLVMCPU/ConvertToLLVM.cpp:87-111]().
- Manages DWARF debug info for emitted LLVM IR with `ExecutableLibraryDI`, referencing headers in `runtime/src/iree/hal/local/executable_library.h` [compiler/src/iree/compiler/Codegen/LLVMCPU/DispatchABI.cpp:75-122]().

### LLVM GPU Backend (NVVM and ROCDL)

- The NVVM backend transforms GPU device operations to NVVM intrinsics and maps memory spaces, e.g., `gpu::AddressSpace::Workgroup` mapped to `NVVM::NVVMMemorySpace::Shared` [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToNVVM.cpp:70-100]().
- The ROCDL backend lowers to AMD GPU-specific LLVM dialect constructs and uses different barrier instructions depending on the GPU chipset:
  - For newer architectures (e.g., gfx90a), uses the `rocdl.s.barrier` intrinsic.
  - For older GPUs (e.g., gfx908), uses inline assembly `s_barrier` [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToROCDL.cpp:61-93]().
- Shared memory allocations with static size are replaced by dynamic allocations via the `__dynamic_shared_memory__` external symbol and appropriate offset computations [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.cpp:33-58]().

These passes heavily rely on LLVM and MLIR backend dialects provided by the cloned submodules.

---

## Summary Table: Files for Key Concepts

| Topic                    | Key Files / Ranges                                          |
|--------------------------|------------------------------------------------------------|
| Submodule definition     | `.gitmodules:1-40`                                         |
| Runtime submodules list  | `build_tools/scripts/git/runtime_submodules.txt:1-10`      |
| Bazel workspace deps     | `build_tools/bazel/workspace.bzl:24-69`, `71-134`, `150-192` |
| Bazel to CMake mapping   | `build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:10-136` |
| Bundled LLVM build config| `CMakeLists.txt:80-90`                                     |
| LLVM CPU lowering pass   | `compiler/src/iree/compiler/Codegen/LLVMCPU/ConvertToLLVM.cpp:87-111` |
| GPU NVVM lowering        | `compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToNVVM.cpp:70-100` |
| GPU ROCDL lowering       | `compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToROCDL.cpp:61-93` |
| Shared memory lowering   | `compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.cpp:33-58` |

---

# Summary

IREE manages LLVM and related MLIR dependencies through carefully pinned Git submodules hosted primarily in the `iree-org` GitHub organization to enable patching and testing prior to upstream merges. Bundled LLVM usage is controlled by a CMake option.

A dedicated update workflow maintains consistent commit SHAs across LLVM, StableHLO, and Torch-MLIR submodules. The Bazel build environment configures submodules dynamically, especially for complex dependencies like Torch-MLIR and CUDA, with workspace rules and overlay scripts. The Bazel to CMake converter manages integration with the parallel CMake build infrastructure, mapping Bazel targets to CMake targets.

Compiler backends leverage these submodules during codegen, lowering custom dialects to LLVM IR and vendor-specific dialects (NVVM, ROCDL) with passes that depend directly on these third-party sources.

---

# References and Sources

- `.gitmodules:1-40`  
- `build_tools/scripts/git/runtime_submodules.txt:1-10`  
- `build_tools/bazel/workspace.bzl:24-69`  
- `build_tools/bazel/workspace.bzl:71-134`  
- `build_tools/bazel/workspace.bzl:150-192`  
- `build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:10-136`  
- `CMakeLists.txt:80-90`  
- `compiler/src/iree/compiler/Codegen/LLVMCPU/ConvertToLLVM.cpp:87-111`  
- `compiler/src/iree/compiler/Codegen/LLVMCPU/DispatchABI.cpp:75-122`  
- `compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToNVVM.cpp:70-100`  
- `compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToROCDL.cpp:61-93`  
- `compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.cpp:33-58`

---

# Page: Compiler Code Generation

# Compiler Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/BUILD.bazel](compiler/src/iree/compiler/Codegen/Common/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Common/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Common/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Common/Passes.h](compiler/src/iree/compiler/Codegen/Common/Passes.h)
- [compiler/src/iree/compiler/Codegen/Common/Passes.td](compiler/src/iree/compiler/Codegen/Common/Passes.td)
- [compiler/src/iree/compiler/Codegen/Common/PatchFuncOps.cpp](compiler/src/iree/compiler/Codegen/Common/PatchFuncOps.cpp)
- [compiler/src/iree/compiler/Codegen/Common/test/BUILD.bazel](compiler/src/iree/compiler/Codegen/Common/test/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Common/test/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Common/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Common/test/patch_func_ops.mlir](compiler/src/iree/compiler/Codegen/Common/test/patch_func_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/patch_func_ops_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/patch_func_ops_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.h](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.h)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.td](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.td)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenDialect.td](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenDialect.td)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenInterfaces.td](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenInterfaces.td)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenLibraryManager.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenLibraryManager.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenOps.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenOps.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenOps.td](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenOps.td)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/invalid.mlir](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/invalid.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/roundtrip.mlir](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/roundtrip.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/invalid.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/invalid.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.cpp)
- [compiler/src/iree/compiler/Codegen/Passes.h](compiler/src/iree/compiler/Codegen/Passes.h)
- [compiler/src/iree/compiler/Codegen/SPIRV/Passes.cpp](compiler/src/iree/compiler/Codegen/SPIRV/Passes.cpp)

</details>



This document covers IREE's compiler code generation system, which transforms high-level MLIR operations into optimized target-specific code for CPU, GPU, and other hardware platforms. The code generation system implements multiple backend-specific pipelines with hardware-aware optimizations, tiling strategies, and vectorization techniques.

## Architecture Overview

IREE's code generation system is organized around multiple backend-specific pipelines that share common infrastructure while providing specialized optimizations for different target architectures. The primary entry point for determining if a function is a dispatch kernel is `isEntryPoint` [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:92-94]().

### Code Generation Backend Architecture

```mermaid
graph TB
    subgraph "Input IR"
        MLIR["MLIR Input<br/>Flow/Stream/LinalgExt"]
    end
    
    subgraph "Backend Selection"
        CONFIG["Target Configuration<br/>HAL::ExecutableTargetAttr"]
        STRATEGY["Strategy Selection<br/>DispatchLoweringPassPipeline"]
    end
    
    subgraph "CPU Backend"
        LLVMCPU["LLVMCPULowerExecutableTargetPass"]
        CPUPIPELINE["CPU Pass Pipeline<br/>KernelDispatch<br/>Tiling & Vectorization"]
        CPUOUTPUT["CPU LLVM IR"]
    end
    
    subgraph "GPU Backend"
        LLVMGPU["LLVMGPULowerExecutableTargetPass"]
        GPUPIPELINE["GPU Pass Pipeline<br/>TileAndFuse<br/>VectorDistribute"]
        GPUOUTPUT["CUDA/ROCm LLVM IR"]
    end
    
    subgraph "SPIRV Backend"
        SPIRV["SPIRV Pass Pipeline"]
        SPIRVOUTPUT["SPIR-V Code"]
    end
    
    MLIR --> CONFIG
    CONFIG --> STRATEGY
    STRATEGY --> LLVMCPU
    STRATEGY --> LLVMGPU  
    STRATEGY --> SPIRV
    
    LLVMCPU --> CPUPIPELINE
    LLVMGPU --> GPUPIPELINE
    
    CPUPIPELINE --> CPUOUTPUT
    GPUPIPELINE --> CPUOUTPUT
    SPIRV --> SPIRVOUTPUT
    
    style LLVMCPU fill:none
    style LLVMGPU fill:none
    style SPIRV fill:none
```

Sources: [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:177-191](), [compiler/src/iree/compiler/Codegen/Common/Passes.h:38-50](), [compiler/src/iree/compiler/Codegen/Common/Passes.td:124-127]()

### Pass Pipeline System

The code generation system is built around configurable pass pipelines that apply backend-specific transformations. Each backend implements specialized pipelines for different operation types and optimization strategies.

```mermaid
graph LR
    subgraph "Common Infrastructure"
        PASSUTILS["PassUtils<br/>Configuration Tracking"]
        BUFFERIZATION["Bufferization<br/>IREEComprehensiveBufferize"]
        VECTORIZATION["GenericVectorizationPass"]
    end
    
    subgraph "CPU Pipelines" 
        CPUMULTI["Multi-Tiling Expert"]
        CPUCONV["Conv Tile Decompose"] 
        CPUMMT4D["Mmt4d Tiling"]
        CPUDATA["Data Tiling"]
    end
    
    subgraph "GPU Pipelines"
        GPUTILEFUSE["Tile And Fuse"]
        GPUVECDIST["Vector Distribute"]
        GPUVECTORIZE["Vectorization"]
        GPUTRANSPOSE["Transpose"]
    end
    
    PASSUTILS --> CPUMULTI
    PASSUTILS --> GPUTILEFUSE
    BUFFERIZATION --> CPUMULTI
    BUFFERIZATION --> GPUTILEFUSE
    VECTORIZATION --> CPUCONV
    VECTORIZATION --> GPUVECTORIZE
    
    style PASSUTILS fill:none
    style BUFFERIZATION fill:none
    style VECTORIZATION fill:none
```

Sources: [compiler/src/iree/compiler/Codegen/Common/Passes.h:57-61](), [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:168-172](), [compiler/src/iree/compiler/Codegen/Common/Passes.td:53-61]()

## Core Infrastructure

### Lowering Configuration and Attributes
IREE uses a specific attribute system to drive code generation. The `LoweringConfigAttr` defines tiling and vectorization parameters [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:41-42](). Workgroup mapping is handled via the `WorkgroupMappingAttr`, which maps distributed loops to `hal.workgroup.id` values [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.td:29-31]().

Sources: [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.td:29-85]()

### Common Pass Library
Many optimizations are shared across backends:
*   **Vectorization**: `GenericVectorizationPass` infers vector sizes from IR or configurations [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:38-40]().
*   **Bufferization**: `IREEComprehensiveBufferizePass` handles the transition from tensors to memrefs [compiler/src/iree/compiler/Codegen/Common/Passes.h:89-92]().
*   **Arithmetic Emulation**: `ConvertUnsupportedFloatArithPass` emulates types like fp8 on hardware that lacks native support [compiler/src/iree/compiler/Codegen/Common/Passes.td:131-134]().
*   **Type Emulation**: `EmulateNarrowTypePass` handles narrow integer types [compiler/src/iree/compiler/Codegen/Common/Passes.td:191-193]().

For details, see [Code Generation Utilities and Infrastructure](#3.5).

Sources: [compiler/src/iree/compiler/Codegen/Common/Passes.td:16-160](), [compiler/src/iree/compiler/Codegen/Common/Passes.h:37-62]()

## Backend Specifics

### LLVM CPU Backend
The CPU backend targets various architectures (x86, ARM, RISC-V) using `LLVMCPULowerExecutableTargetPass`. It employs heuristics for multi-level tiling and supports architecture-specific features like AVX-512 or SVE [compiler/src/iree/compiler/Codegen/Utils/Utils.h:101-106]().

For details, see [LLVM CPU Backend](#3.2).

Sources: [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUPasses.h:1-30]()

### LLVM GPU Backend
The GPU backend focuses on mapping work to threads and subgroups. It includes logic for `NVVM` (CUDA) and `ROCDL` (ROCm) targets. Key passes include `LLVMGPUVectorDistribute` and shared memory management [compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.h:1-40]().

For details, see [LLVM GPU Backend](#3.1).

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.cpp:1-40]()

### GPU Target Configuration and MMA
Optimization for Matrix-Multiply-Accumulate (MMA) instructions is central to GPU performance. This involves `MMAAttr` and `VirtualMMAAttr` to describe hardware intrinsics [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:1-50]().

For details, see [GPU Target Configuration and MMA Optimization](#3.3).

Sources: [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:1-80]()

## Transform Dialect Extensions
IREE extends the MLIR Transform Dialect to allow scriptable code generation. Extensions include `ApplyIREELinalgElementwiseGreedyFusionPatternsOp` and GPU-specific mapping operations [compiler/src/iree/compiler/Codegen/Common/Passes.h:34-36]().

For details, see [Transform Dialect Extensions](#3.4).

Sources: [compiler/src/iree/compiler/Codegen/Common/Passes.h:32-36]()

## Common GPU Optimization Passes
A library of shared GPU optimizations provides tiling and distribution (e.g., `TileAndDistributeToWorkgroupsUsingForallOpPass`), memory management, and pipelining [compiler/src/iree/compiler/Codegen/Common/Passes.td:1-40]().

For details, see [Common GPU Optimization Passes](#3.6).

Sources: [compiler/src/iree/compiler/Codegen/Common/Passes.td:1-1271]()

## Code Generation Utilities
The system relies on a set of utilities for querying target information, such as `isLLVMCPUBackend`, `isROCMBackend`, and `isGPUBackend` [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:177-193](). It also provides logic for identifying entry points [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:63-64]().

Sources: [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:1-200]()

---

# Page: LLVM GPU Backend

# LLVM GPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/BUILD.bazel](compiler/src/iree/compiler/Codegen/Common/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Common/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Common/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Common/FissionTransferOpsInControlFlow.cpp](compiler/src/iree/compiler/Codegen/Common/FissionTransferOpsInControlFlow.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_reorder_workgroups_static.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_reorder_workgroups_static.mlir)
- [compiler/src/iree/compiler/Codegen/Common/Passes.h](compiler/src/iree/compiler/Codegen/Common/Passes.h)
- [compiler/src/iree/compiler/Codegen/Common/Passes.td](compiler/src/iree/compiler/Codegen/Common/Passes.td)
- [compiler/src/iree/compiler/Codegen/Common/test/BUILD.bazel](compiler/src/iree/compiler/Codegen/Common/test/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Common/test/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Common/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Common/test/fission_transfer_ops_control_flow.mlir](compiler/src/iree/compiler/Codegen/Common/test/fission_transfer_ops_control_flow.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/lower_inner_tiled.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/lower_inner_tiled.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/ConvertToLLVM.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/ConvertToLLVM.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/DispatchABI.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/DispatchABI.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/apply_scale_lowering.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/apply_scale_lowering.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/convert_to_llvm.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/convert_to_llvm.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/hal_interface_bindings.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/hal_interface_bindings.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/BUILD.bazel](compiler/src/iree/compiler/Codegen/LLVMGPU/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/CMakeLists.txt](compiler/src/iree/compiler/Codegen/LLVMGPU/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToNVVM.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToNVVM.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToROCDL.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToROCDL.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPULegalizeNDVectors.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPULegalizeNDVectors.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPULowerExecutableTarget.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPULowerExecutableTarget.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorFlattening.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorFlattening.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorLowering.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorLowering.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorMultiReductionLowering.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorMultiReductionLowering.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.h](compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.h)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.td](compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.td)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/ROCDLPasses.h](compiler/src/iree/compiler/Codegen/LLVMGPU/ROCDLPasses.h)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/ROCDLPasses.td](compiler/src/iree/compiler/Codegen/LLVMGPU/ROCDLPasses.td)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/ROCDLPrefetching.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/ROCDLPrefetching.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/Utils/BUILD.bazel](compiler/src/iree/compiler/Codegen/LLVMGPU/Utils/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/Utils/CMakeLists.txt](compiler/src/iree/compiler/Codegen/LLVMGPU/Utils/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/Utils/ROCDLPrefetchSharedMemoryCopy.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/Utils/ROCDLPrefetchSharedMemoryCopy.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/BUILD.bazel](compiler/src/iree/compiler/Codegen/LLVMGPU/test/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/CMakeLists.txt](compiler/src/iree/compiler/Codegen/LLVMGPU/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/BUILD.bazel](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/CMakeLists.txt](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_gfx1100.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_gfx1100.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_gfx942.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_gfx942.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_gfx950.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_gfx950.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_reduction_gfx942.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_reduction_gfx942.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/convert_to_nvvm.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/convert_to_nvvm.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/convert_to_rocdl.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/convert_to_rocdl.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/distribute_to_thread.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/distribute_to_thread.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/legalize_nd_vectors.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/legalize_nd_vectors.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/nvvm_pipeline_test.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/nvvm_pipeline_test.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/prefetch_shared_memory.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/prefetch_shared_memory.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/rocdl_pipeline_test.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/rocdl_pipeline_test.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/vector_lowering.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/vector_lowering.mlir)
- [compiler/src/iree/compiler/Codegen/Passes.h](compiler/src/iree/compiler/Codegen/Passes.h)
- [compiler/src/iree/compiler/Codegen/SPIRV/Passes.cpp](compiler/src/iree/compiler/Codegen/SPIRV/Passes.cpp)
- [docs/website/docs/developers/integrating-llvm.md](docs/website/docs/developers/integrating-llvm.md)

</details>



The LLVM GPU Backend is IREE's code generation subsystem responsible for compiling high-level tensor operations into optimized GPU code targeting NVIDIA (CUDA/NVVM) and AMD (ROCm/ROCDL) hardware. It coordinates target-specific lowering, pass pipeline orchestration, shared memory management, and instruction optimization.

For CPU code generation, see [LLVM CPU Backend](#3.2). For SPIR-V targets, see the SPIRV backend documentation.

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.cpp:1-25](), [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPULowerExecutableTarget.cpp:1-50]()

## Architecture Overview and Dispatch Logic

The backend operates via a multi-stage compilation pipeline managed by `LLVMGPULowerExecutableTargetPass`, which inspects the `TranslationInfoAttr` attached to executable target functions (produced during the configuration phase by `LLVMGPUSelectLoweringStrategyPass`) and invokes the corresponding target pass pipeline.

```mermaid
graph TB
    subgraph "compiler/src/iree/compiler/Codegen/LLVMGPU/"
        SEL["LLVMGPUSelectLoweringStrategy.cpp"]
        LOWER["LLVMGPULowerExecutableTarget.cpp<br/>LLVMGPULowerExecutableTargetPass"]
        PASSES["Passes.cpp<br/>Pass Pipelines"]
        NVVM["ConvertToNVVM.cpp"]
        ROCDL["ConvertToROCDL.cpp"]
    end

    SEL -->|TranslationInfoAttr| LOWER
    LOWER -->|Dispatch Logic| PASSES
    PASSES -->|NVVM Target| NVVM
    PASSES -->|ROCDL Target| ROCDL
```

The pass manager configures pipelines differently depending on whether the target is NVIDIA NVVM or AMD ROCDL, handling target-specific attributes, memory spaces, and hardware instructions.

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPULowerExecutableTarget.cpp:44-118](), [compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.cpp:59-122]()

## Pipeline System

The backend provides several pass pipelines defined in `Passes.cpp` and selected via the `DispatchLoweringPassPipeline` enumeration. 

| Pipeline Name | Function | Description |
|---|---|---|
| `LLVMGPUDefault` | `addGPUDefaultPassPipeline` | Microkernel path for standard operations. |
| `LLVMGPUBaseLowering` | `addGPUBaseLoweringPassPipeline` | Minimal lowering without aggressive tiling. |
| `LLVMGPUVectorDistribute` | `addGPUVectorDistributePassPipeline` | Vector layout analysis and lane distribution for tensor cores. |
| `LLVMGPUTileAndFuse` | `addGPUTileAndFusePassPipeline` | Greedy tile-and-fuse pipeline for convolutions and matmuls. |

```mermaid
graph LR
    subgraph "Pass Pipeline Selection"
        D1["addGPUDefaultPassPipeline"]
        D2["addGPUBaseLoweringPassPipeline"]
        D3["addGPUVectorDistributePassPipeline"]
        D4["addGPUTileAndFusePassPipeline"]
    end

    D3 -->|ROCDL / NVVM| VEC["Vector Distribution"]
    D4 -->|ROCDL / NVVM| TILE["Tile and Fuse"]
```

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.cpp:432-641](), [compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.cpp:749-900]()

## GPU Kernel Configuration and Scheduling Heuristics

The configuration phase selects optimal lowering strategies, tile sizes, workgroup configurations, and MMA schedules using heuristics. 

For details on configuration utils (`setMatmulVectorDistributionConfig`, `setIGEMMConvolutionLoweringConfig`, `setTileAndFuseLoweringConfig`), schedule deduction (`deduceMMASchedule`, `GPUMMASchedule`), and workgroup distribution passes, see [GPU Kernel Configuration and Scheduling Heuristics](#3.1.1).

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/KernelConfig.cpp:1-80](), [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUConstraintGenerator.cpp:1-50]()

## GPU Vector Distribution and Layout Analysis

Vector distribution maps multidimensional vectors onto SIMD lanes using layout attributes. The `VectorLayoutAnalysis` pass propagates layout information across operations, and `LLVMGPUVectorDistribute` handles hardware-specific distribution patterns.

For details on the two-phase layout propagation, `NestedLayoutAttr`, distribution patterns (`DistributeTransferRead/Write`, `DistributeBroadcast`, `DistributeMultiReduction`), and the `LLVMGPUVectorDistribute` and `LLVMGPUConfigureTensorLayouts` passes, see [GPU Vector Distribution and Layout Analysis](#3.1.2).

Sources: [compiler/src/iree/compiler/Codegen/Common/VectorLayoutAnalysis.cpp:1-50](), [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorDistribute.cpp:1-50]()

## Target-Specific Lowering and Optimizations

The backend finishes code generation by converting high-level GPU constructs into target-specific LLVM dialects (`nvvm` or `rocdl`).

### NVVM (CUDA) Lowering

`ConvertToNVVMPass` converts `gpu.*` and `nvgpu.*` operations into NVVM intrinsics and LLVM IR for NVIDIA GPUs [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToNVVM.cpp:15-40]().

### ROCDL (ROCm) Lowering and Optimizations

For AMD ROCm targets, `ConvertToROCDLPass` is accompanied by specialized optimization passes in `ConvertToROCDL.cpp` and related files:
- **Shared Memory Prefetching**: `ROCDLPrefetchSharedMemoryPass` and helper utilities overlap global-to-shared memory async/stream copies with computation in `scf.for` loops [compiler/src/iree/compiler/Codegen/LLVMGPU/ROCDLPrefetching.cpp:17-49]().
- **Buffer Instruction Optimization**: `ROCDLBufferInstructionsOptimizationPass` and `ROCDLConfigureBufferInstructionsPass` streamline AMD buffer fat-pointer instructions and simplify masks using divisibility analysis [compiler/src/iree/compiler/Codegen/LLVMGPU/ROCDLBufferInstructionsOptimization.cpp:1-60]().

```mermaid
graph TB
    subgraph "compiler/src/iree/compiler/Codegen/LLVMGPU/"
        CONF["ROCDLConfigureBufferInstructionsPass"]
        BUFOPT["ROCDLBufferInstructionsOptimizationPass"]
        PREFETCH["ROCDLPrefetchSharedMemoryPass"]
        CONVERT["ConvertToROCDLPass"]
    end

    CONF --> BUFOPT --> PREFETCH --> CONVERT
```

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToROCDL.cpp:46-97](), [compiler/src/iree/compiler/Codegen/LLVMGPU/ROCDLPrefetching.cpp:17-49](), [compiler/src/iree/compiler/Codegen/LLVMGPU/ROCDLBufferInstructionsOptimization.cpp:1-60]()

---

# Page: GPU Kernel Configuration and Scheduling Heuristics

# GPU Kernel Configuration and Scheduling Heuristics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.h](compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.h)
- [compiler/src/iree/compiler/Codegen/Common/TileAndFuseUtils.cpp](compiler/src/iree/compiler/Codegen/Common/TileAndFuseUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Common/TileAndFuseUtils.h](compiler/src/iree/compiler/Codegen/Common/TileAndFuseUtils.h)
- [compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingForall.cpp](compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingForall.cpp)
- [compiler/src/iree/compiler/Codegen/Common/test/tile_and_distribute_workgroups_using_forall.mlir](compiler/src/iree/compiler/Codegen/Common/test/tile_and_distribute_workgroups_using_forall.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ReductionConfigUtils.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ReductionConfigUtils.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUTileAndFuseProducerConsumer.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUTileAndFuseProducerConsumer.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/tile_and_fuse_producer_consumer_anchoring_non_root_op.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/tile_and_fuse_producer_consumer_anchoring_non_root_op.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/tile_and_fuse_producer_consumer_anchoring_root_op.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/tile_and_fuse_producer_consumer_anchoring_root_op.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/KernelConfig.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/KernelConfig.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/Verifiers.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/Verifiers.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_igemm_tile_and_fuse.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_igemm_tile_and_fuse.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_tile_and_fuse.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_tile_and_fuse.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_tile_and_fuse_gfx950.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_tile_and_fuse_gfx950.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_vector_distribute_reduction_gfx942.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_vector_distribute_reduction_gfx942.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_igemm_tile_and_fuse.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_igemm_tile_and_fuse.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_tile_and_fuse.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_tile_and_fuse.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/config_matmul.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/config_matmul.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/config_matvec.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/config_matvec.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/config_root_op_attribute.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/config_root_op_attribute.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/conv_pipeline_test_cuda.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/conv_pipeline_test_cuda.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/horizontal_fusion_pipeline.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/horizontal_fusion_pipeline.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/reduction_pipeline_cuda.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/reduction_pipeline_cuda.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/reduction_pipeline_rocm.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/reduction_pipeline_rocm.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/reduction_pipeline_softmax_rocm.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/reduction_pipeline_softmax_rocm.mlir)
- [compiler/src/iree/compiler/Codegen/Utils/GPUUtils.cpp](compiler/src/iree/compiler/Codegen/Utils/GPUUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/GPUUtils.h](compiler/src/iree/compiler/Codegen/Utils/GPUUtils.h)

</details>



## Purpose and Scope

This page documents heuristics used in IREE’s LLVMGPU backend to select GPU lowering strategies and configure kernel scheduling parameters. It covers the pipeline-specific heuristics functions for configuring matrix multiplication (matmul), implicit GEMM (IGEMM) convolution lowering, and generic tile-and-fuse lowering found in `ConfigUtils.cpp`, the MMA schedule deduction and representation in `GPUHeuristics.h/cpp`, and the tiling-distribution pass for workgroups based on `scf.forall` ops.

The main goals of these heuristics are to produce an efficient GPU kernel configuration that respects hardware constraints such as workgroup size, shared memory capacity, and MMA intrinsic capabilities, while optimizing for data reuse and parallelism.

The configuration produces two key pieces of IR metadata:
- A `IREE::GPU::LoweringConfigAttr` attached to the tiled operation, encapsulating tile sizes, reduction tiles, subgroup configuration, promotion info, etc.
- A `IREE::Codegen::TranslationInfoAttr` attached to the dispatch entry function, specifying the GPU pipeline to run (`TileAndFuse`, `VectorDistribute`, etc.) along with workgroup and subgroup sizes.

---

## System Overview and Configuration Pipeline

The LLVMGPU kernel configuration is implemented via an operation dispatch pass (`LLVMGPUSelectLoweringStrategyPass`), which inspects the operation type and selects a heuristic path for configuration.

### Pipeline Selection Logic

```mermaid
flowchart TD
    A["LLVMGPUSelectLoweringStrategyPass"] --> B{"Operation type?"}
    B -->|"matmul / generic contraction"| C{"TileAndFuse matmul flag\n(clGPUUseTileAndFuseMatmul)"}
    B -->|"convolution"| D{"IGEMM convolution flag\n(clLLVMGPUUseIgemm)"}
    B -->|"attention"| E["setAttentionIntrinsicBasedVectorDistributionConfig"]
    B -->|"inner_tiled / DataTiledMMA"| F["setDataTiledMmaInnerTiledLoweringConfig\n(ConfigUtils.cpp)"]
    B -->|"elementwise / reduction"| G["setTileAndFuseLoweringConfig\n(ConfigUtils.cpp)"]

    C -->|"true"| H["setTileAndFuseLoweringConfig\n(ConfigUtils.cpp)"]
    C -->|"false"| I["setMatmulVectorDistributionConfig\n(KernelConfig.cpp)"]

    D -->|"true"| J["setIGEMMConvolutionLoweringConfig\n(ConfigUtils.cpp)"]
    D -->|"false"| K["setConvolutionVectorDistributionConfig\n(KernelConfig.cpp)"]

    H --> L["LLVMGPUTileAndFuse pipeline"]
    I --> M["LLVMGPUVectorDistribute pipeline"]
    J --> L
    K --> M
    E --> M
    F --> L
    G --> L
```

This selection is influenced by command-line flags such as:
- `iree-codegen-llvmgpu-use-tile-and-fuse-matmul`
- `iree-codegen-llvmgpu-use-igemm`
- `iree-codegen-llvmgpu-use-vector-distribution`

These flags enable toggling between TileAndFuse and VectorDistribute pipelines for matmul and convolution.

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/KernelConfig.cpp:55-122](), [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.cpp:59-136]()

---

## Command-Line Flags Affecting Configuration

| Flag | Default | Description |
|-------|----------|-------------|
| `iree-codegen-llvmgpu-use-tile-and-fuse-matmul` | `true` | Route matmul ops to the TileAndFuse pipeline. |
| `iree-codegen-llvmgpu-use-tile-and-fuse-convolution` | `true` | Enable tile-and-fuse pipeline for convolutions. |
| `iree-codegen-llvmgpu-use-igemm` | `true` | Use IGEMM lowering for convolutions. |
| `iree-codegen-llvmgpu-igemm-pad-convolution` | `true` | Enable padding for convolutions in IGEMM path. |
| `iree-codegen-llvmgpu-use-vector-distribution` | `true` | Enable vector distribution pipeline. |
| `iree-codegen-llvmgpu-use-reduction-vector-distribution` | `true` | Enable vector distribution for reduction ops. |
| `iree-codegen-llvmgpu-matmul-c-matrix-threshold` | `512*512` | Threshold between small vs. large matmul for MMA scheduling. |
| `iree-llvmgpu-prefetch-num-stages` | `nullopt` | Number of pipelining stages for shared memory prefetching. |
| `iree-llvmgpu-use-direct-load` | `true` | Use global load DMA for direct load operations. |

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/KernelConfig.cpp:56-156]()

---

## Core Data Structures for MMA Scheduling

The GPU MMA scheduling logic is built around several key types:

```mermaid
classDiagram
    class GPUMatmulShapeType {
        +SmallVector mSizes
        +SmallVector nSizes
        +SmallVector kSizes
        +SmallVector batchSizes
        +Type aType
        +Type bType
        +Type cType
        +Type aScaleType
        +Type bScaleType
        +std::optional<GemmSizeKind> gemmSize
        +int64_t numHorizontallyFusedOps
    }

    class GPUIntrinsicType {
        +IREE::Codegen::InnerTileDescAttrInterface mmaKind
    }

    class GPUMMAHeuristicSeeds {
        +int64_t bestSubgroupCountPerWorkgroup
        +int64_t bestMNTileCountPerSubgroup
        +int64_t bestKTileCountPerSubgroup
        +std::optional<double> minUtilizationThreshold
        +std::optional<int64_t> boostMNTileCountPerSubgroup
    }

    class GPUMMASchedule {
        +IREE::Codegen::InnerTileDescAttrInterface mmaKind
        +SmallVector mSizes
        +SmallVector nSizes
        +SmallVector kSizes
        +SmallVector batchSizes
        +SmallVector mTileSizes
        +SmallVector nTileSizes
        +SmallVector kTileSizes
        +SmallVector mSubgroupCounts
        +SmallVector nSubgroupCounts
        +SmallVector workgroupBatchSizes
        +getTotalMSize()
        +getTotalNSize()
        +getTotalKSize()
        +getTotalMTileSize()
        +getTotalNTileSize()
        +getTotalWorkgroupBatchSize()
    }

    GPUMMASchedule --> GPUMatmulShapeType : extends
    GPUIntrinsicType --|> GPUMatmulShapeType
```

### Explanation of Key Fields in `GPUMMASchedule`

- **mmaKind**: The MMA intrinsic type used (e.g., MFMA, WMMA).
- **mSizes, nSizes, kSizes**: Sizes of a single MMA intrinsic along M/N/K.
- **mTileSizes, nTileSizes, kTileSizes**: Unrolling factors for intrinsic sizes per subgroup.
- **mSubgroupCounts, nSubgroupCounts**: Number of subgroups in the M/N dimensions.
- **workgroupBatchSizes**: Batch tiling at the workgroup level, used when M/N dimensions are small but need padding to intrinsic sizes.

The total tile size in the M dimension, for example, is computed as:
```
totalMSize = product(mSizes) * product(mTileSizes) * product(mSubgroupCounts)
```

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.h:33-153]()

---

## MMA Schedule Deduction Algorithm: `deduceMMASchedule`

This function heuristically selects an MMA schedule based on the matrix shape, intrinsic candidate types, tuning seeds, hardware limits, and memory constraints.

### High-Level Steps

```mermaid
flowchart TD
    A["deduceMMASchedule(problem, intrinsics, seeds, ...)"] --> B["For each candidate MMA intrinsic"]
    B --> C["Check compatibility with problem shape and types"]
    C -->|"fail"| B
    C -->|"ok"| D["Pick best K tiling sizes given current intrinsic"]
    D --> E["Enumerate M/N tiling counts starting from seeds"]
    E --> F["Construct candidate GPUMMASchedule"]
    F --> G["Validate schedule compatibility and constraints"]
    G -->|"invalid"| E
    G -->|"valid"| H["Check shared memory budget fitting"]
    H -->|"fits"| I["Return viable MMA schedule"]
    H -->|"does not fit"| B
```

This process conveys an intelligent search over the tile sizes to maximize hardware usage, avoid shared memory exhaustion, and obtain a good match to the MMA intrinsic capabilities.

### Shared Memory Usage Calculation

Shared memory usage accounts for operands (LHS, RHS), scale operands for scaled MMA, and the result buffer (if promotion of C is enabled). It also accounts for multi-buffering when direct load DMA and prefetching stages are enabled.

```cpp
int64_t lhsSharedMemoryUsed =
    tileM * tileK * lhsBitwidth; // bits
int64_t rhsSharedMemoryUsed =
    numRhs * tileN * tileK * rhsBitwidth; // bits
int64_t aScaleSharedMemoryUsed =
    tileM * tileKo * lhsScaleBitwidth;
int64_t bScaleSharedMemoryUsed =
    numRhs * tileN * tileKo * rhsScaleBitwidth;

int64_t totalBits =
    lhsSharedMemoryUsed + rhsSharedMemoryUsed + aScaleSharedMemoryUsed + bScaleSharedMemoryUsed;

if (useDirectLoad && prefetchNumStages > 0) {
    totalBits *= prefetchNumStages; // Multi-buffering
}

int64_t totalBytes = totalBits / 8;
```

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.cpp:73-106](), [compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.cpp:119-143]()

---

## Key Heuristic Functions in `ConfigUtils.cpp`

### `setMatmulVectorDistributionConfig`

Called when vector distribution pipeline is chosen for matmul lowering instead of tile-and-fuse. Sets up workgroup size, subgroup size, and distribution patterns to enable vectorized loads and partial computations over all threads.

### `setIGEMMConvolutionLoweringConfig`

Selects the tile sizes and workgroup counts for convolutions lowered via IGEMM. It may pad convolutions and reorder loops to better fit MMA intrinsic layouts.

### `setTileAndFuseLoweringConfig`

Used for tile-and-fuse pipeline operations including convolutions, elementwise ops, reductions, and contracted ops (matmul). This function performs an arithmetic intensity analysis to classify the GEMM size (small, medium, large), then retrieves heuristic seeds accordingly, and attempts to deduce valid MMA schedules fitting shared memory.

```cpp
enum class GemmSizeKind {
  SmallGemm,
  MediumGemm,
  LargeGemm,
  VeryLargeGemm
};

GemmSizeKind classifyGemmBasedOnIntensity(double arithmeticIntensity) {
  if (arithmeticIntensity < smallCutoff) return SmallGemm;
  if (arithmeticIntensity < mediumCutoff) return MediumGemm;
  return LargeGemm;
}

GPUMMAHeuristicSeeds getGemmHeuristicSeeds(GemmSizeKind kind) {
  switch(kind) {
    case SmallGemm: return {2, 2, 4};
    case MediumGemm: return {4, 8, 4};
    case LargeGemm: return {4, 16, 2};
  }
}
```

This classification is dynamically computed based on target peak performance, memory bandwidth, and GEMM shape.

---

## Tile And Distribute to Workgroups Using `scf.forall` Pass

Configuration heuristics lead to tile sizes and distributions encoded in lowering config attributes, which are then used by the pass `TileAndDistributeToWorkgroupsUsingForallOpPass` to convert loops to GPU workgroups.

### Pass Overview (`TileAndDistributeToWorkgroupsUsingForallOpPass`)

- Identifies the tiled "root" operation with a workgroup tiling level in dispatch.
- Retrieves tiling sizes and interchange patterns from the operation's `lowering_config`.
- Applies tiling and distribution using `scf.forall` ops for parallelization across GPU workgroups.
- Ensures loops with unit trip counts or non-partitionable loops are not distributed unnecessarily.
- Supports an optional workgroup dimension transpose to reorder mapping.

### Logical Flow

```mermaid
graph TD
  A[Run on dispatch region] --> B[Find tiling info from last compute op]
  B --> C{Found tiling configuration?}
  C -->|No| D[Early exit]
  C -->|Yes| E[Get tile sizes and interchange order]
  E --> F[Set zero tile sizes on non-partitionable loops]
  F --> G[Set zero tile sizes on full tiles to avoid single trip loops]
  G --> H[Compute mapping attribute for distributed dimensions]
  H --> I[Apply scf.tileAndDistribute to generate tiled loops]
  I --> J[Set scf.forall parallel loops with GPU workgroup mappings]
  J --> K[Pass completes]
```

This pass bridges the lowering config to concrete GPU parallel loops in MLIR IR.

Sources: [compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingForall.cpp:30-140](), [compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingForall.cpp:171-174]()

---

## Detailed Data Flow from Operation to Kernel Execution

```mermaid
flowchart TD
subgraph "GPU Kernel Configuration"
    A1[Input Operation: matmul, conv, elementwise, etc.]
    A2["LLVMGPUSelectLoweringStrategyPass"]
    A3[Choose pipeline & config function]

    A4[Config Functions (ConfigUtils.cpp)]
    B1[setMatmulVectorDistributionConfig]
    B2[setIGEMMConvolutionLoweringConfig]
    B3[setTileAndFuseLoweringConfig]
    B4[setDataTiledMmaInnerTiledLoweringConfig]

    A5[Heuristic Functions (GPUHeuristics.cpp)]
    C1[deduceMMASchedule]
    C2[GPUMMASchedule]

    A6["LoweringConfigAttr + TranslationInfoAttr"]
end

subgraph "GPU Kernel Scheduling & Lowering"
    K1[TileAndDistributeToWorkgroupsUsingForallOpPass]
    K2["scf.forall loops with GPU ids"]
    K3[Workgroup & Subgroup Sizes & Vectorization]
end

A1 --> A2 --> A3
A3 --> A4 --> B1
A3 --> A4 --> B2
A3 --> A4 --> B3
A3 --> A4 --> B4

B3 --> A5 --> C1
C1 --> C2
C2 --> A6

A6 --> K1 --> K2 --> K3
```

This diagram emphasizes how operation inspection, heuristic scheduling, and configuration attribute emission feed into the tiling and distribution passes that produce the final GPU kernel IR.

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/KernelConfig.cpp:50-134](), [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.cpp:59-136](), [compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.cpp:20-160](), [compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingForall.cpp:30-140]()

---

## Summary

| Concept | Description | Typical Source Location |
|---------|-------------|-------------------------|
| Pipeline selection | Dispatches on op type and flags to route to lowering pipeline (TileAndFuse, VectorDistribute, IGEMM) | `KernelConfig.cpp` |
| Matmul scheduling heuristics | Classify GEMM problem by arithmetic intensity and select MMA tiling factors and subgroup counts | `ConfigUtils.cpp`, `GPUHeuristics.cpp` |
| IGEMM lowering | Configures implicit GEMM convolution lowering with optimized padding and tiling | `ConfigUtils.cpp` |
| Tile-and-fuse lowering | For elementwise ops, reductions and contractions enabling shared memory promotion | `ConfigUtils.cpp` |
| MMA schedule representation | Encapsulates tile sizes, subgroup counts, and MMA intrinsic kind | `GPUHeuristics.h` |
| Workgroup tiling and distribution | Tile and distribute loops into `scf.forall` ops mapped to GPU dimensions | `TileDispatchUsingForall.cpp` |

This cohesive set of heuristics and passes ensures efficient GPU kernel configurations tailored to both operation semantics and hardware capabilities.

---

## References and Sources

- `compiler/src/iree/compiler/Codegen/LLVMGPU/KernelConfig.cpp:1-162`  
- `compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.cpp:1-157`  
- `compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.cpp:1-160`  
- `compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.h:1-153`  
- `compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingForall.cpp:1-174`  
- `compiler/src/iree/compiler/Codegen/Utils/GPUUtils.cpp:50-157`

---

# Page: GPU Vector Distribution and Layout Analysis

# GPU Vector Distribution and Layout Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUDistributionPatterns.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUDistributionPatterns.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutDistributionPatterns.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutDistributionPatterns.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutUtils.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutUtils.h](compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutUtils.h)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUPatterns.h](compiler/src/iree/compiler/Codegen/Common/GPU/GPUPatterns.h)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUPromoteMatmulOperands.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUPromoteMatmulOperands.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorAlloc.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorAlloc.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.h](compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.h)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution_mask.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution_mask.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution_multi_reduce.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution_multi_reduce.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution_step.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_nested_layout_vector_distribution_step.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_promote_matmul_operands.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_promote_matmul_operands.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_vector_alloc.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_vector_alloc.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_vector_distribution.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_vector_distribution.mlir)
- [compiler/src/iree/compiler/Codegen/Common/VectorLayoutAnalysis.cpp](compiler/src/iree/compiler/Codegen/Common/VectorLayoutAnalysis.cpp)
- [compiler/src/iree/compiler/Codegen/Common/test/vector_layout_analysis.mlir](compiler/src/iree/compiler/Codegen/Common/test/vector_layout_analysis.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/DerivedConfigUtils.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/DerivedConfigUtils.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/PromotionImpls.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/PromotionImpls.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtAttrs.cpp](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtAttrs.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtAttrs.td](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtAttrs.td)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtInterfaces.td](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtInterfaces.td)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUConfigureTensorLayouts.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUConfigureTensorLayouts.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorDistribute.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorDistribute.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_im2col_dma_gfx950.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_im2col_dma_gfx950.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/configure_tensor_layout.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/configure_tensor_layout.mlir)
- [tests/e2e/rocm_specific/im2col_dma_conv.mlir](tests/e2e/rocm_specific/im2col_dma_conv.mlir)

</details>



This page documents the vector layout annotation and distribution pipeline used by IREE's LLVMGPU backend to lower vector operations from a SIMD (Single Instruction, Multiple Data) representation to a SIMT (Single Instruction, Multiple Threads) representation. It explains the core `NestedLayoutAttr` structure, the `VectorLayoutAnalysis` two-phase propagation algorithm, the main vector distribution patterns (`DistributeTransferRead`, `DistributeTransferWrite`, `DistributeBroadcast`, `DistributeMultiReduction`), and the LLVMGPU-specific passes (`LLVMGPUConfigureTensorLayouts` and `LLVMGPUVectorDistribute`) that orchestrate this lowering.

For related concepts, see:

- GPU kernel scheduling heuristics producing tiling parameters: [3.1.1]()
- MMA intrinsic attributes affecting layout selection: [3.3]()
- VectorExt dialect operations used here: [3.5]().

---

## NestedLayoutAttr Structure

`NestedLayoutAttr` is the primary attribute defining the vector layout for GPU vector distribution. It models how each vector dimension is tiled across a five-level GPU thread hierarchy.

The attribute is detailed in [VectorExtAttrs.td:16-200]() and implemented extensively in [VectorExtAttrs.cpp:30-159]().

### Hierarchy Levels and Meaning

For a vector of rank `R`, each dimension is partitioned into:

| Level     | Attribute Field   | Description                                                    |
|-----------|-------------------|----------------------------------------------------------------|
| Subgroup  | `subgroup_tile`   | Number of subgroups dividing this dimension                    |
| Batch     | `batch_tile`      | Batch unrolling count within each subgroup                     |
| Outer     | `outer_tile`      | Outer unrolling count per thread                               |
| Thread    | `thread_tile`     | Number of threads partitioning this dimension within subgroup  |
| Element   | `element_tile`    | Contiguous elements per thread (innermost tile)               |

Additionally, distribution strides control dimension mapping:

| Stride Field      | Meaning                                                                                   |
|-------------------|-------------------------------------------------------------------------------------------|
| `subgroup_strides`| Virtual subgroup ID calculation steps, `(subgroup_id / stride[i]) % tile[i]` (0 disables) |
| `thread_strides`  | Virtual thread ID calculation steps, `(thread_id / stride[i]) % tile[i]` (0 disables)     |

Strides of zero indicate replication over that dimension, i.e., no distribution along that axis.

### Distributed Shape

The *distributed shape* represents the per-thread vector fragment containing the tiled elements after distribution. This shape concatenates every layout level for each dimension:

```
[subgroup_tile[0..R-1], batch_tile[0..R-1], outer_tile[0..R-1], thread_tile[0..R-1], element_tile[0..R-1]]
```

This shape corresponds to the SIMD vector fragment a single GPU thread owns.

### Example Layout

```mlir
#layout_col_major = #iree_vector_ext.nested_layout<
  subgroup_tile = [1, 1],
  batch_tile    = [1, 2],
  outer_tile    = [1, 1],
  thread_tile   = [4, 8],
  element_tile  = [4, 1],
  subgroup_strides = [1, 1],
  thread_strides   = [8, 1]
>
```

For a `vector<16x16xf16>`, this layout describes a per-thread fragment of `vector<4x1xf16>`, distributed with batches and thread partitions as specified.

**NestedLayoutAttr tiling hierarchy:**

```mermaid
graph TD
  V["vector<M x N>"]
  V --> SG["subgroup_tile[M, N]\n(subgroup partitioning)"]
  SG --> B["batch_tile[M, N]\n(unrolled per subgroup)"]
  B --> O["outer_tile[M, N]\n(unrolled per thread)"]
  O --> T["thread_tile[M, N]\n(thread partitioning within subgroup)"]
  T --> E["element_tile[M, N]\n(contiguous elements per thread)"]
```

Sources: [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtAttrs.td:16-200](), [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtAttrs.cpp:30-159]()

---

## VectorLayoutAnalysis Two-Phase Propagation

The `VectorLayoutAnalysis` pass performs a two-phase approach to infer and assign vector layouts on MLIR values.

The entry point is `propagateVectorLayoutInfo` in [VectorLayoutAnalysis.cpp:503-520](), which drives the analysis integrated into the IR traversal.

### Phase 1: Forward Propagation with Multi-Candidate Tracking

- Seeds layouts from `ToLayoutOp` anchors in the IR (`LayoutAnalysis::seed`) [VectorLayoutAnalysis.cpp:138-143]()
- Propagates through users of values, tracking up to `kMaxCandidatesPerValue=4` possible layout candidates per value [VectorLayoutAnalysis.cpp:35,110-126]()
- Propagation adapts to operation semantics:
  - `scf::ForOp` and `scf::YieldOp` propagate layouts to loop arguments and results [VectorLayoutAnalysis.cpp:175-190]()
  - Elementwise ops propagate the layout forward to all results
  - `vector::MultiDimReductionOp` projects layouts using reduction masks
  - `vector::TransposeOp` permutes layouts per the transpose indices
  - `vector::ContractionOp` combines layouts from LHS and RHS inputs
  - `vector::ShapeCastOp` reshapes layout accordingly
- The aim is to find all reasonable layouts that could apply to each value without mutating the IR.

### Resolve

After forward propagation, each value's layout candidates are resolved by picking the first candidate ("first-wins") [VectorLayoutAnalysis.cpp:337-347](), preparing for applying a concrete layout.

### Phase 2: Backward Fixup with IR Mutation

- Operates in reverse program order, assigning missing operand layouts and inserting conversion ops or cloning "cheap" vector ops as needed [VectorLayoutAnalysis.cpp:365-416]()
- Computes operand layouts from resolved result and operand layouts:
  - `TransferReadOp`, `TransferWriteOp` get mask layouts derived from vector layouts
  - Elementwise ops operands share the layout of their first result
  - Broadcast operands get projected layouts
  - `scf::ForOp` walks recursively to fix yield and init args layouts
- When layout conflicts occur, cheap ops (e.g. `vector::StepOp`, `vector::CreateMaskOp`) are cloned at the use site; others have `ToLayoutOp` conversions inserted.

**VectorLayoutAnalysis phase flow:**

```mermaid
flowchart LR
  A["ToLayoutOp anchors\n(IR walk)"]
  B["LayoutAnalysis::seed"]
  C["LayoutAnalysis::runForward\n(propagateOneForward per value)"]
  D["LayoutAnalysis::resolve\n(first candidate wins)"]
  E["LayoutAnalysis::fixupRegion\n(reverse walk, IR mutation)"]
  F["layouts MapVector\n(output)"]

  A --> B --> C --> D --> E --> F
```

Sources: [compiler/src/iree/compiler/Codegen/Common/VectorLayoutAnalysis.cpp:1-546]()

---

## Distribution Infrastructure

### VectorLayoutInterface and NestedLayoutAttr

`VectorLayoutInterface` ([VectorExtInterfaces.td:12-80]()) is an MLIR attribute interface implemented by `NestedLayoutAttr`. It provides methods like:

| Method           | Description                                      |
|------------------|------------------------------------------------|
| `isValidLayout`  | Validates layout against a shaped type          |
| `permute`       | Returns layout permuted by given indices         |
| `project`       | Projects layout by dropping selected dims        |
| `apply`         | Applies an affine map on the layout              |
| `reshape`       | Produces layout with a new shape                  |
| `getDistributedShape` | Returns the per-thread fragment shape         |

### DistributionSignature and Pattern Base Class

- `DistributionSignature` is a map `DenseMap<TypedValue<VectorType>, VectorLayoutInterface>` associating vector SSA values with layouts [GPUVectorDistribution.h:26-27]().
- `DistributionPattern` serves as the base distribution rewrite pattern class [GPUVectorDistribution.h:29-62](), providing utility methods:
  - `getDistributed`: Converts SIMD representation to distributed SIMT form, peeking through `ToSIMDOp` or inserting `ToSIMTOp`.
  - `replaceOpWithDistributedValues`: Replaces op with SIMT result wrapped with `ToSIMDOp`.
  - `getOpSignature`: Retrieves the stored `DistributionSignature` on an op.

There are two primary pattern templates:

| Pattern Type               | Description                                      |
|----------------------------|------------------------------------------------|
| `OpDistributionPattern<Op>` | Distributes a specific op type                   |
| `OpTraitDistributionPattern<Trait>` | Distributes all ops supporting a trait (e.g., Elementwise) |

**Class diagram for distribution infrastructure:**

```mermaid
classDiagram
  class VectorLayoutInterface {
    <<AttrInterface>>
    +isValidLayout(shape, loc)
    +permute(permutation)
    +project(droppedDims)
    +apply(map)
    +reshape(newShape)
    +getDistributedShape()
  }
  class NestedLayoutAttr {
    +subgroup_tile[]
    +batch_tile[]
    +outer_tile[]
    +thread_tile[]
    +element_tile[]
    +subgroup_strides[]
    +thread_strides[]
  }
  class DistributionPattern {
    +getDistributed(rewriter, value, layout)
    +replaceOpWithDistributedValues(rewriter, op, values)
    +getOpSignature(op)
  }
  class OpDistributionPattern~SourceOp~ {
    +matchAndRewrite(op, signature, rewriter)*
  }
  class DistributionSignature {
    <<DenseMap>>
    VectorValue -> VectorLayoutInterface
  }

  VectorLayoutInterface <|.. NestedLayoutAttr
  DistributionPattern <|-- OpDistributionPattern
  OpDistributionPattern --> DistributionSignature
```

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.h:1-32](), [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.cpp:1-192](), [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtInterfaces.td:12-80]()

---

## Distribution Patterns

### Generic Vector Distribution Patterns

Populated within the LLVMGPU backend via `populateGPUDistributionPatterns` defined in [LLVMGPUVectorDistribute.cpp:35]().

Common patterns include:

| Pattern Name       | Target Op           | Behavior                                                                                 | Source Lines        |
|--------------------|---------------------|------------------------------------------------------------------------------------------|---------------------|
| `DistributeConstants` | `arith::ConstantOp` | Distributes splat constants to the per-thread fragment shape                            | [GPUDistributionPatterns.cpp:27-57]() |
| `DistributePoison` | `ub::PoisonOp`       | Creates distributed poison operations matching fragment shape                           | [GPUDistributionPatterns.cpp:59-82]() |
| `DistributeElementwise` | Ops with elementwise trait | Distributes operands and replaces op with distributed variant                          | [GPUDistributionPatterns.cpp:84-127]() |
| `DistributeScfFor` | `scf::ForOp`         | Distributes loop init args and body, wrapping block args with `ToSIMDOp`                | [GPUDistributionPatterns.cpp:160-205]() |

### Nested Layout Distribution Patterns

Populated via `populateNestedLayoutDistributionPatterns` [LLVMGPUVectorDistribute.cpp:36-37](), these patterns require `NestedLayoutAttr` and target memory accesses and reductions.

Significant nested layout patterns:

#### DistributeTransferRead

- Computes thread indices from linearized thread ID by invoking `vectorLayout.computeThreadIds`.
- Iterates over `(batch, outer)` tiles (`StaticTileOffsetRange`), producing each memory tile's offset.
- For each tile, linearizes offsets with `affine::AffineLinearizeIndexOp`.
- Performs `vector::TransferReadOp` with `element_tile` shape and inserts into distributed accumulator with `vector::InsertStridedSliceOp`.

#### DistributeTransferWrite

- If layout strides indicate potential write duplication (stride 0), computes a mask for unique thread writing.
- Wraps writes in an `scf::IfOp` based on thread ID checks preventing duplicates.
- Otherwise, emits distributed writes like transfer reads, iterating over tiles.

#### DistributeMultiReduction

- First performs thread-local reduction on distributed dimensions using `vector::MultiDimReductionOp`.
- Uses `gpu::SubgroupReduceOp` for cross-thread reduction based on cluster info.
- Lastly reduces with accumulator operand.

**Distribution of transfer read with nested layout:**

```mermaid
flowchart TD
  TR["vector.transfer_read\n(SIMD, full shape)"]
  TS["NestedLayoutAttr\n(vectorLayout)"]
  WI["vectorLayout.computeThreadIds\n-> warpIndices, threadIndices"]
  LOOP["StaticTileOffsetRange\n(batch x outer tiles)"]
  IDX["getDistributedTransferOffsetsFromNestedLayout\n-> AffineLinearizeIndexOp"]
  INNER["vector.transfer_read\n(element_tile shape)"]
  INS["vector.insert_strided_slice\ninto distributed accumulator"]
  OUT["distributed vector\n(distShape)"]

  TR --> TS
  TS --> WI
  WI --> LOOP
  LOOP --> IDX
  IDX --> INNER
  INNER --> INS
  INS --> OUT
```

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutDistributionPatterns.cpp:1-150](), [compiler/src/iree/compiler/Codegen/Common/GPU/GPUDistributionPatterns.cpp:1-250]()

---

## LLVMGPUConfigureTensorLayouts Pass

**File:** [LLVMGPUConfigureTensorLayouts.cpp]()

**Pass:** `LLVMGPUConfigureTensorLayoutsPass` (CLI: `iree-llvmgpu-configure-tensor-layouts`)

This pass analyzes `linalg.generic` contraction and `iree_linalg_ext.scan` ops to insert `ToLayoutOp` anchors wrapping their operands and results, introducing initial layout annotations.

### Layout Computation for Contraction Ops

Implemented primarily in `getContractionLayout` ([LLVMGPUConfigureTensorLayouts.cpp:169-246]()):

- Reads `LoweringConfigAttr` and extracts `MmaInterfaceAttr` describing the MMA intrinsic (e.g., `MFMA_F32_32x32x8_F16`).
- Calls `distributeTilingSizes` to compute subgroup counts and strides from the `subgroup_basis` present in lowering config ([LLVMGPUConfigureTensorLayouts.cpp:125-156]()).
- Calculates batch counts from iteration space not covered by subgroup tiling.
- Uses `NestedLayoutAttr::apply` with the operand's indexing map to project layout onto operand coordinate space.

### Anchor Insertion

Wraps operands and results with `ToLayoutOp` to seed layout propagation for the next pass.

### Example

For a matrix multiplication op:

```mlir
// #nested_acc layout example used as an accumulator layout anchor
#nested_acc = #iree_vector_ext.nested_layout<
  subgroup_tile = [1, 1], batch_tile = [3, 2],
  outer_tile = [4, 1], thread_tile = [2, 32],
  element_tile = [4, 1],
  subgroup_strides = [0, 0], thread_strides = [32, 1]>
```

**Data flow diagram for layout configuration:**

```mermaid
flowchart LR
  LC["LoweringConfigAttr\n(mma_kind, subgroup_basis)"]
  MMA["MmaInterfaceAttr\n(MNK shape)"]
  DTS["distributeTilingSizes\n-> subgroupCounts, subgroupStrides"]
  NLA["NestedLayoutAttr\nper operand (LHS/RHS/ACC)"]
  ANCHOR["ToLayoutOp anchors\n(inserted into IR)"]

  LC --> MMA
  LC --> DTS
  MMA --> NLA
  DTS --> NLA
  NLA --> ANCHOR
```

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUConfigureTensorLayouts.cpp:1-500](), [compiler/src/iree/compiler/Codegen/LLVMGPU/test/configure_tensor_layout.mlir:1-100]()

---

## LLVMGPUVectorDistribute Pass

**File:** [LLVMGPUVectorDistribute.cpp]()

**Pass:** `LLVMGPUVectorDistributePass` (CLI: `iree-llvmgpu-vector-distribute`)

This pass takes IR annotated by `ToLayoutOp` anchors (from the prior pass) and lowers all vector operations from full SIMD vectors into distributed SIMT forms adhering to the layout.

### Pipeline Steps

1. **Pre-distribution normalizations**: Applies canonicalization patterns simplifying vector operations before distribution [LLVMGPUVectorDistribute.cpp:58-62]().

2. **Thread ID Linearization**: Queries or extracts the GPU workgroup size and constructs a linearized thread identifier:

```cpp
linearThreadId = affine.linearize_index([threadId.z, threadId.y, threadId.x],
                                       workgroupSize) // disjoint = true
```

3. **Options Construction**: Instantiates `ContractionVectorLayoutOptions` which populates the GPU and nested layout distribution patterns [LLVMGPUVectorDistribute.cpp:31-38]():

```cpp
ContractionVectorLayoutOptions options(rootOp, linearThreadIdVal, subgroupSize, workgroupSize);
```

4. **Distribution Invocation**: Calls `distributeVectorOps` with the gathered patterns and options to apply distribution throughout the function [LLVMGPUVectorDistribute.cpp:129-132]().

The distribution phase includes:

- Running `propagateVectorLayoutInfo` to determine layouts per SSA value.
- Annotating each op with a distribution signature.
- Applying vector distribution rewrite patterns greedily, replacing vector ops with their distributed SIMT variants.

### Pass pipeline diagram:

```mermaid
flowchart TD
  IR["IR with ToLayoutOp anchors\n(from LLVMGPUConfigureTensorLayouts)"]
  PRENORM["preVectorDistributionNormalizations\n(Canonicalization)"]
  LINID["affine.linearize_index\n-> linearThreadIdVal"]
  OPTS["ContractionVectorLayoutOptions\n(populateGPUDistributionPatterns\n+ populateNestedLayoutPatterns)"]
  ANALYSIS["propagateVectorLayoutInfo\n-> layouts MapVector"]
  SIG["setOpSignature\n(__vector_layout_fetcher_storage attr)"]
  DISTRIB["distributeVectorOps\n(GreedyPatternRewrite)"]
  OUT["SIMT IR\n(distributed vector.transfer_read/write,\narith ops, gpu.subgroup_reduce)"]

  IR --> PRENORM --> LINID --> OPTS --> ANALYSIS --> SIG --> DISTRIB --> OUT
```

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorDistribute.cpp:1-136](), [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.cpp:128-190]()

---

## Full Pipeline Overview

The two LLVMGPU codegen passes and supporting infrastructure coordinate to transform vector operations with the following sequence:

```mermaid
sequenceDiagram
  participant Config as "LLVMGPUConfigureTensorLayouts"
  participant IR as "IR (MLIR)"
  participant Analysis as "VectorLayoutAnalysis"
  participant Distribute as "LLVMGPUVectorDistribute"
  participant Patterns as "DistributionPatterns"

  Config->>IR: Insert ToLayoutOp anchors on contraction operands/results
  Distribute->>IR: Pre-normalize (Canonicalization)
  Distribute->>Analysis: Forward propagate layouts (seed from ToLayoutOp)
  Analysis->>Analysis: Resolve layouts (first candidate wins)
  Analysis->>IR: Backward fixup (insert ToLayoutOp, clone cheap ops)
  Distribute->>IR: Attach distribution signatures
  Distribute->>Patterns: Apply distribution rewrite patterns (TransferRead, TransferWrite, Elementwise, etc.)
  Patterns->>IR: Replace SIMD ops with SIMT ops (ToSIMTOp/ToSIMDOp boundaries)
```

### Key IR Boundary Operations

| Operation                    | Role                                                |
|------------------------------|-----------------------------------------------------|
| `iree_vector_ext.to_layout`  | Layout anchor; seeds the vector layout analysis     |
| `iree_vector_ext.to_simt`    | Converts full SIMD vector to distributed SIMT form  |
| `iree_vector_ext.to_simd`    | Converts distributed SIMT fragment back to SIMD     |

After lowering and distribution, pairs of `to_simt` / `to_simd` ops are canonicalized away, leaving pure SIMT vector arithmetic [GPUVectorDistribution.cpp:158-164]().

Sources:  
- [compiler/src/iree/compiler/Codegen/Common/VectorLayoutAnalysis.cpp:1-546]()  
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUVectorDistribution.cpp:1-192]()  
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUDistributionPatterns.cpp:1-250]()  
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUNestedLayoutDistributionPatterns.cpp:1-150]()  
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUConfigureTensorLayouts.cpp:1-500]()  
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorDistribute.cpp:1-136]()  
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_vector_distribution.mlir:13-26]()  
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/configure_tensor_layout.mlir:1-100]()

---

# Page: LLVM CPU Backend

# LLVM CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/lower_inner_tiled.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/lower_inner_tiled.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/BUILD.bazel](compiler/src/iree/compiler/Codegen/LLVMCPU/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/CMakeLists.txt](compiler/src/iree/compiler/Codegen/LLVMCPU/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/ConvertToLLVM.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/ConvertToLLVM.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/DispatchABI.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/DispatchABI.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPU2DScalableTo1DScalable.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPU2DScalableTo1DScalable.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUPeel.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUPeel.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUSelectLoweringStrategy.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUSelectLoweringStrategy.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUSplitReduction.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUSplitReduction.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUTile.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUTile.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.h](compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.h)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.td](compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.td)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/Utils.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/Utils.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/Utils.h](compiler/src/iree/compiler/Codegen/LLVMCPU/Utils.h)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/BUILD.bazel](compiler/src/iree/compiler/Codegen/LLVMCPU/test/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/CMakeLists.txt](compiler/src/iree/compiler/Codegen/LLVMCPU/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/apply_scale_lowering.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/apply_scale_lowering.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/convert_to_llvm.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/convert_to_llvm.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/hal_interface_bindings.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/hal_interface_bindings.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/illegal_configuration.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/illegal_configuration.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/peel.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/peel.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_tests.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_tests.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/scalable_tile_and_vectorize_matmul.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/scalable_tile_and_vectorize_matmul.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_aarch64_lowering_strategy.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_aarch64_lowering_strategy.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_aarch64_sme_lowering_strategy.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_aarch64_sme_lowering_strategy.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_aarch64_ssve_lowering_strategy.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_aarch64_ssve_lowering_strategy.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_aarch64_sve_lowering_strategy.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_aarch64_sve_lowering_strategy.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_aarch64_sve_lowering_strategy_peeling.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_aarch64_sve_lowering_strategy_peeling.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_riscv_lowering_strategy.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_riscv_lowering_strategy.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_riscv_v_lowering_strategy.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_riscv_v_lowering_strategy.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/split_reduction.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/split_reduction.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/tile.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/tile.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/vectorize_with_masking_and_hoist.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/vectorize_with_masking_and_hoist.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/verify_linalg_transform_legality.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/verify_linalg_transform_legality.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToNVVM.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToNVVM.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToROCDL.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToROCDL.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_gfx1100.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_gfx1100.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_gfx942.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_gfx942.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_gfx950.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_gfx950.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_reduction_gfx942.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_vector_distribute_reduction_gfx942.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/convert_to_nvvm.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/convert_to_nvvm.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/convert_to_rocdl.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/convert_to_rocdl.mlir)
- [docs/website/docs/developers/integrating-llvm.md](docs/website/docs/developers/integrating-llvm.md)

</details>



This page documents the LLVM CPU codegen backend (`LLVMCPU`): how it selects lowering strategies, which pass pipelines it defines, how tile sizes are chosen per architecture (x86_64 AVX-512, AArch64 SVE and SME, RISC-V), and how vector pre-processing strategies and IR lowering to the LLVM dialect are orchestrated. For GPU backends, see [3.1 LLVM GPU Backend](). For the common codegen infrastructure shared across targets, see [3.5 Code Generation Utilities and Infrastructure]().

All source files referenced here reside under `compiler/src/iree/compiler/Codegen/LLVMCPU/`.

---

## Compilation Phases

The CPU backend operates in two separate phases, each driven by a distinct top-level pipeline function defined in [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp]():

1. **Configuration phase**: Analyzes the IR and annotates each function and operation with a selected pipeline and tile sizes via `lowering_config` and `translation_info` attributes. Entry point: `buildLLVMCPUCodegenConfigurationPassPipeline` [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.h:143-144]().
2. **Codegen phase**: Reads the annotations and executes the corresponding pass pipeline to lower to LLVM dialect. Entry point: `buildLLVMCPUCodegenPassPipeline` [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.h:149-151]().

This split allows the codegen configuration step to run without materializing any lowerings, supporting tuning workflows where configuration decisions can be inspected or overridden before codegen executes.

**Overall LLVM CPU compilation flow**

```mermaid
flowchart TD
    A["hal.executable.variant (Linalg/LinalgExt IR)"]
    B["buildLLVMCPUCodegenConfigurationPassPipeline\nPasses.cpp"]
    C["addCommonTargetExecutablePreprocessingPasses"]
    D["createMaterializeTuningSpecsPass\ncreateMaterializeUserConfigsPass"]
    E["LLVMCPUSelectLoweringStrategyPass\nKernelDispatch.cpp"]
    F["IR annotated with iree_cpu.lowering_config\nand iree_codegen.translation_info"]
    G["buildLLVMCPUCodegenPassPipeline\nPasses.cpp"]
    H["LLVMCPULowerExecutableTargetPass\nLLVMCPULowerExecutableTarget.cpp"]
    I["addLowerToLLVMPasses\nPasses.cpp"]
    J["LLVM dialect IR"]

    A --> B
    B --> C --> D --> E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```
Sources: [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp](), [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:108-171]()

---

## Configuration Phase

`buildLLVMCPUCodegenConfigurationPassPipeline` runs a sequence of preprocessing and strategy selection passes at the `ModuleOp` scope.

| Step | Pass |
|---|---|
| 1 | `addCommonTargetExecutablePreprocessingPasses` (shared codegen utilities) |
| 2 | `createMaterializeTuningSpecsPass` (user-provided tuning specs) |
| 3 | `createMaterializeUserConfigsPass` |
| 4 | `createMaterializeDeviceEncodingPass` |
| 5 | `createCPUPropagateDataLayoutPass` |
| 6 | `createRematerializeParallelOpsPass` |
| 7 | `createExpandF16OpToF32Pass` |
| 8 | `createConvertAccGEMMToGEMMPass` |
| 9 | `createEraseHALDescriptorTypeFromMemRefPass` |
| 10 | `LLVMCPUSelectLoweringStrategyPass` ← **strategy selection** |

`LLVMCPUSelectLoweringStrategyPass` is defined in `Passes.td` as a `ModuleOp` pass that calls into [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp]() to annotate each function entry point with a `translation_info` attribute specifying which pipeline to run, and each compute op with a `lowering_config` attribute containing per-level tile sizes.

Sources: [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp](), [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp]()

---

## KernelDispatch: Strategy and Tile Size Selection

[compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp]() is responsible for choosing:
- Which pipeline (`DispatchLoweringPassPipeline`) to assign to a dispatch function.
- What tile sizes to assign at each tiling level in `IREE::CPU::LoweringConfigAttr`.

### Tiling Levels

`IREE::CPU::TilingLevel` corresponds to named fields in `#iree_cpu.lowering_config`. Not all pipelines use all levels:

| Level name | Attribute key | Purpose |
|---|---|---|
| `DistributionTiles` | `distribution` | Work distribution to workgroups/threads |
| `CacheParallelTiles` | `cache_parallel` | L2 cache–sized tiles for parallel dims |
| `CacheReductionTiles` | `cache_reduction` | L2 cache–sized tiles for reduction dims |
| `VectorCommonParallelTiles` | `vector_common_parallel` | Native vector size tiles for parallel dims |
| `VectorReductionTiles` | `vector_reduction` | Native vector size tiles for reduction dims |
| `VectorInnerParallelTiles` | `vector_inner_parallel` | Inner parallel dims not in root op |

Example lowering configs from test cases:

```mlir
// AArch64 matmul
#iree_cpu.lowering_config<
  distribution = [64, 64, 0],
  cache_parallel = [64, 64, 0],
  vector_common_parallel = [8, 8, 0],
  vector_reduction = [0, 0, 4]>

// x86_64 AVX-512 matvec
#iree_cpu.lowering_config<
  distribution = [32, 0],
  vector_common_parallel = [16, 0],
  vector_reduction = [0, 16]>
```
Sources: [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir:23-28](), [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:72-78]()

### Distribution Tile Size Heuristics

Distribution tile sizes are computed by querying partitionable loops via `PartitionableLoopsInterface` [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:17]().

The default distribution tile size fallback is controlled by `clDefaultDistTileSize` (default `64`), and for data-tiled matmuls by `clMatmulTileBytes` (default `256 * 1024` bytes) [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:91-112](). RISC-V targets also support an aggressive distribution mode via `clEnableRiscvAggressiveDist` [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:138-145]().

Sources: [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:17-145]()

---

## Vector Pre-Processing Strategy

Before vectorization, loops may need to be made divisible by the vector length. `VectorPreProcStrategy` [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:147-153]() handles this via distinct strategies:

| Value | Meaning |
|---|---|
| `Peeling` | Peel a remainder loop so the main loop is a multiple of vector length |
| `Masking` | Round tile sizes up to nearest power-of-two; mask out-of-bounds lanes |
| `None` | No pre-processing |

**Architecture defaults for `VectorPreProcStrategy`**

```mermaid
flowchart TD
    A["getVectorPreProcStrategy(linalgOp)"]
    B{"user override?"}
    C["return clPProcStrategy"]
    D{"isConvolution?"}
    E["return None"]
    F{"hasPureBufferSemantics?"}
    G["return None"]
    H{"mayHaveUndefinedBehaviorInMasking?"}
    I["return Peeling"]
    J{"isX86?"}
    K{"isElementwiseOrReduction?"}
    L["return Masking"]
    M{"hasAVX512f?"}
    N["return Masking"]
    O{"clDisableVectorPeeling?"}
    P["return Peeling"]
    Q["return None"]

    A --> B
    B -- "yes" --> C
    B -- "no" --> D
    D -- "yes" --> E
    D -- "no" --> F
    F -- "yes" --> G
    F -- "no" --> H
    H -- "yes" --> I
    H -- "no" --> J
    J -- "yes" --> K
    K -- "yes" --> L
    K -- "no" --> M
    M -- "yes" --> N
    M -- "no" --> O
    O -- "yes" --> Q
    O -- "no" --> P
```
Sources: [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp]()

---

## Codegen Phase: Pipeline Dispatch

`LLVMCPULowerExecutableTargetPass` [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:44-66]() reads `translation_info` from the function op, populates `LLVMCPUPipelineOptions`, and dispatches to the matching pipeline builder.

### `LLVMCPUPipelineOptions`

This struct (`[compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.h:78-90]()`) controls target-specific behaviors across all compilation pipelines:

| Field | Type | Description |
|---|---|---|
| `cpuOpts` | `CPUCodegenOptions` | Distribution, reassociated FP, ukernel flags |
| `decomposePackUnPackOps` | `bool` | Whether to decompose pack/unpack to loops [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:142-144]() |
| `useConfiguredVectorSizes` | `bool` | False on x86/RISC-V (use native sizes) [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:139-141]() |
| `enablePeeling` | `bool` | Driven by loop peeling attributes |
| `enableVectorMasking` | `bool` | True on x86, RISC-V, AArch64+SVE/SME [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:145-148]() |
| `enableAArch64SME` | `bool` | True on AArch64 + SME feature [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:167-168]() |
| `enableAArch64I8mm` | `bool` | True on AArch64 + I8mm feature [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:169-170]() |
| `lowerToAVX2` | `bool` | True if `+avx2` present [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:144]() |

Sources: [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.h:78-90](), [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:123-171]()

### Pipeline Dispatch Table

```mermaid
flowchart LR
    A["LLVMCPULowerExecutableTargetPass\nrunOnOperation()"]
    B["getTranslationInfo(funcOp)"]
    C["pipeline = translationInfo.getDispatchLoweringPassPipeline()"]

    P1["CPUDefault\n→ addCPUDefaultPassPipeline"]
    P2["CPUBufferOpsTileAndVectorize\n→ addCPUBufferOpsTileAndVectorizePipeline"]
    P3["CPUDoubleTilingExpert\n→ addMultiTilingExpertPassPipeline"]
    P4["CPUConvTileAndDecomposeExpert\n→ addConvTileAndDecomposeExpertPassPipeline"]
    P5["Mmt4dTilingExpert\n→ addMmt4dTilingExpertPassPipeline"]
    P6["CPUDataTiling\n→ addCPUDataTilingPipeline"]
    P7["CPULinalgExtTileAndVectorize\n→ addCPULinalgExtTileAndVectorizePipeline"]

    A --> B --> C
    C --> P1
    C --> P2
    C --> P3
    C --> P4
    C --> P5
    C --> P6
    C --> P7
```
Sources: [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp]()

---

## Pass Pipelines

### `addMultiTilingExpertPassPipeline` (CPUDoubleTilingExpert)

Used for general contraction ops (matmul, matvec, etc.). This is the most frequently selected pipeline.

**Multi-tiling expert pipeline structure**

```mermaid
flowchart TD
    subgraph "Distribution"
        D["addTileAndDistributePasses"]
    end
    subgraph "Multi-level tiling loop"
        T1["CacheParallelTiles / VectorCommonParallelTiles\n→ LLVMCPUTileAndFuseProducerConsumerPass"]
        T2["CacheReductionTiles\n→ LLVMCPUTileRootAndFuseInputOperandsPass"]
        T3["VectorReductionTiles\n→ LLVMCPUSplitReductionPass\n+ LLVMCPUTileRootAndFuseInputOperandsPass\n+ LLVMCPUTilePass"]
    end
    subgraph "Inner parallel tiling"
        T4["LLVMCPUTileLastOpAndFuseProducerConsumerPass\n(VectorInnerParallelTiles)"]
    end
    subgraph "Pre-vectorization"
        PV1["ForallToForPass"]
        PV2["LLVMCPUPeelPass (if enablePeeling)"]
        PV3["LLVMCPU2DScalableTo1DScalablePass (if SME)"]
        PV4["LLVMCPUTileToVectorSizePass"]
    end
    subgraph "Vectorization"
        V["createGenericVectorizationPass"]
    end
    subgraph "Lowering"
        L["buildLLVMCPUVectorLoweringPipeline"]
    end

    D --> T1 --> T2 --> T3 --> T4 --> PV1 --> PV2 --> PV3 --> PV4 --> V --> L
```
Sources: [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp:71-271]()

### `addConvTileAndDecomposeExpertPassPipeline` (CPUConvTileAndDecomposeExpert)

For 2D convolutions. Tiles parallel dimensions, then tiles and decomposes the convolution reduction via `createDecomposeConvolutionToLowerDimOpsPass`. [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp:273-327]()

### `addMmt4dTilingExpertPassPipeline` (Mmt4dTilingExpert)

For `linalg.mmt4d`. Integrates micro-kernel support via `createCPUPrepareUkernelsPass` and `createCPULowerToUKernelsPass`. [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp:329-381]()

### `addCPUDataTilingPipeline` (CPUDataTiling)

For data-tiling flows using `linalg.pack`/`linalg.unpack`. Tiles at `VectorCommonParallelTiles`, optionally decomposes pack/unpack operations to loops, and vectorizes. [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp:383-422]()

---

## Vector Lowering Sub-Pipeline

`buildLLVMCPUVectorLoweringPipeline` (`[compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp:92-133]`) executes at the tail of most codegen pipelines:

| Pass | Purpose |
|---|---|
| `createDropVectorUnitDimsPass` [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp:95]() | Remove size-1 vector dimensions |
| `createHoistInnerTiledAccReshapesPass` [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp:102]() | Wrap reshape ops around inner_tiled regions |
| `createLLVMCPUVirtualVectorLoweringPass` [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp:103-105]() | Lower virtual vector ops to target-sized ops |
| `createVectorTransferLoweringPass` [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp:118-119]() | Lower `vector.transfer_read/write` |
| `createLLVMCPUVectorTransposeLoweringPass` [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp:120-122]() | Optionally lower transposes to target shuffles |
| `createLLVMCPUVectorShapeCastLoweringPass` [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp:132]() | Lower `vector.shape_cast` |

Sources: [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp:92-133]()

---

## Architecture-Specific Heuristics

### x86_64

- **AVX-512**: `native_vector_size = 64` bytes (16 × `f32`), masking preferred [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir:10]().
- **AVX2**: `lowerToAVX2 = true` enables AVX2 transpose lowering [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:144]().
- `useConfiguredVectorSizes = false` ensures vector sizes are derived directly from target features [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:139-141]().

### AArch64 SVE and SME

- **SVE**: `enableVectorMasking = true`. Scalable vector tile dimensions are utilized [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:145-148]().
- **SME**: `enableAArch64SME = true` triggers SME conversion and streaming-mode passes [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:167-168]().
- **I8MM**: `enableAArch64I8mm = true` enables I8MM instruction support in virtual vector lowering [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:169-170]().

### RISC-V

- `useConfiguredVectorSizes = false` [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:139-141]().
- `enableVectorMasking = true` [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp:145-148]().
- Aggressive distribution mode enabled via `--iree-llvmcpu-riscv-aggressive-distribution` [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:138-145]().

Sources: [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPULowerExecutableTarget.cpp](), [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp]()

---

## Key Command-Line Flags

| Flag | Default | Effect |
|---|---|---|
| `--iree-llvmcpu-number-of-threads` | 8 | Thread count for distribution heuristics [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:85-89]() |
| `--iree-llvmcpu-distribution-size` | 64 | Default distribution tile size [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:91-94]() |
| `--iree-llvmcpu-matmul-tile-bytes` | 262144 | Target tile bytes for data-tiled matmuls [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:96-112]() |
| `--iree-llvmcpu-disable-vector-peeling` | false | Force disable peeling strategy [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:125-130]() |
| `--iree-llvmcpu-disable-arm-sme-tiling` | false | Disable SME tiling when feature flag is present [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:132-136]() |

Sources: [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:85-136]()

---

# Page: GPU Target Configuration and MMA Optimization

# GPU Target Configuration and MMA Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/plugins/target/ROCM/test/target_device_features.mlir](compiler/plugins/target/ROCM/test/target_device_features.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUConvertToCoalescedDMA.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUConvertToCoalescedDMA.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_convert_to_coalesced_dma.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_convert_to_coalesced_dma.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/UKernelOps.td](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/UKernelOps.td)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/lowering_config_attr.mlir](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/lowering_config_attr.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/ukernel_ops.mlir](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/ukernel_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/GPUTileSwizzleUtils.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/GPUTileSwizzleUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/GPUTileSwizzleUtils.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/GPUTileSwizzleUtils.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUDialect.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUDialect.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUInterfaces.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUInterfaces.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/bufferize_coalesced_gather_dma.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/bufferize_coalesced_gather_dma.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_attrs.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_attrs.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_inner_tiled_ops.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_inner_tiled_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_ops.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/IREEGPUExtensions.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/IREEGPUExtensions.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/IREEGPUExtensionsOps.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/IREEGPUExtensionsOps.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/convert_to_multi_mma.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/convert_to_multi_mma.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/distribute_inner_tiled.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/distribute_inner_tiled.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/drop_inner_tiled_unit_dims.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/drop_inner_tiled_unit_dims.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/transform_fuse_forall.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/transform_fuse_forall.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/transform_lower_barrier_region.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/transform_lower_barrier_region.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/unroll_multi_mma.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/TransformExtensions/test/unroll_multi_mma.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/BufferizationInterfaces.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/BufferizationInterfaces.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/Passes.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/Passes.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/Transforms.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/Transforms.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/Transforms.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/Transforms.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/test/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/test/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/test/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/test/distribute_inner_tiled_to_lanes.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/test/distribute_inner_tiled_to_lanes.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/ROCDLLoadToTransposeLoad.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/ROCDLLoadToTransposeLoad.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/rocdl_global_transpose_load.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/rocdl_global_transpose_load.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/rocdl_load_to_transpose_load.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/rocdl_load_to_transpose_load.mlir)
- [tests/e2e/matmul/BUILD.bazel](tests/e2e/matmul/BUILD.bazel)
- [tests/e2e/matmul/CMakeLists.txt](tests/e2e/matmul/CMakeLists.txt)
- [tests/e2e/matmul/compilation_info.py](tests/e2e/matmul/compilation_info.py)
- [tests/e2e/matmul/generate_e2e_batch_matmul_tests.py](tests/e2e/matmul/generate_e2e_batch_matmul_tests.py)
- [tests/e2e/matmul/generate_e2e_matmul_tests.py](tests/e2e/matmul/generate_e2e_matmul_tests.py)

</details>



This document covers IREE's GPU target configuration system and Matrix Multiply-Accumulate (MMA) optimization strategies. The system manages hardware-specific details via the `KnownTargets` database and uses specialized MLIR attributes (`IREEGPUAttrs`) to drive the optimization of matrix operations.

## Overview

The GPU target configuration system in IREE automatically determines optimal lowering strategies for GPU operations. It bridges the gap between high-level Linalg operations and hardware-specific MMA intrinsics by analyzing target hardware capabilities, operation shapes, and performance characteristics.

```mermaid
graph TB
    subgraph "Target Hardware Database"
        KT["KnownTargets.cpp"]
        WGP["WgpDetails"]
        CHIP["ChipDetails"]
    end
    
    subgraph "IR Attributes (IREEGPUAttrs)"
        MMA["MMAAttr"]
        VMMA["VirtualMMAAttr"]
        DTMMA["DataTiledMMAAttr"]
        TC["TargetAttr / TargetWgpAttr"]
    end
    
    subgraph "Logic & Optimization"
        LAYOUT["MMASingleSubgroupLayout"]
        SWIZZLE["GPUTileSwizzleUtils"]
        TRANS["Transforms.cpp"]
    end
    
    KT -->|Populates| TC
    TC -->|Contains| MMA
    MMA -->|Used by| LAYOUT
    LAYOUT -->|Informs| SWIZZLE
    SWIZZLE -->|Drives| TRANS
```

Sources: `[compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp:40-86]()`, `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h:24-82]()`

## Hardware Target Database

IREE maintains a database of known GPU targets to avoid re-calculating hardware limits during every compilation. This is implemented using POD (Plain Old Data) structures that are converted into MLIR attributes.

### Target Details Structs
*   **`WgpDetails`**: Defines features at the Workgroup Processor level (Compute Unit for AMD, Streaming Multiprocessor for NVIDIA). It includes supported bitwidths, subgroup sizes, and a list of available `MMAIntrinsic` ops. `[compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp:40-62]()`
*   **`ChipDetails`**: Defines chip-level limits such as total WGP count and peak memory bandwidth. `[compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp:65-80]()`

### Supported Architectures
The database contains specific configurations for:
*   **AMD**: `gfx942` (MI300X), `gfx1100` (Navi 31), `gfx1200`, etc. `[compiler/plugins/target/ROCM/test/target_device_features.mlir:68-76]()`
*   **NVIDIA**: `sm_80` (Ampere), `sm_90` (Hopper).

Sources: `[compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp:40-80]()`

## IREEGPU Attributes

IREE uses custom attributes in the `iree_gpu` dialect to represent MMA capabilities and lowering configurations.

### MMA Intrinsic Enums
The `MMAIntrinsic` and `ScaledMMAIntrinsic` enums provide a unified way to refer to hardware instructions across vendors. The naming convention follows: `<kind>_<elem-type-C>_<M>x<N>x<K>_<elem-type-A>`. `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td:115-160]()`

| Attribute | Purpose |
|-----------|---------|
| `MMAAttr` | Wraps a concrete hardware MMA intrinsic (e.g., `MFMA_F32_16x16x16_F16`). `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:240-255]()` |
| `VirtualMMAAttr` | Represents a "virtual" MMA op that might be decomposed into multiple physical intrinsics. `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:274-290]()` |
| `ScaledMMAAttr` | Represents scaled MMA operations with quantization scales. `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:120-130]()` |
| `DataTiledMMAAttr` | Configures MMA for cases where data is already tiled in memory to match hardware fragments. `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:344-365]()` |
| `LoweringConfigAttr` | A dictionary-based attribute driving the GPU compilation pipeline (tiling, pipeline type). `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:24-51]()` |

Sources: `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:24-365]()`, `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td:115-160]()`

## MMA Layout and Swizzling

Optimizing matrix operations requires precise mapping of data to threads and registers.

### MMASingleSubgroupLayout
The `MMASingleSubgroupLayout` struct describes the layout of one operand for a subgroup-level MMA operation. It defines how a 1D vector in a thread maps to semantical dimensions (M, N, K). `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h:24-82]()`

Key fields include:
*   **`outer`**: Arrangement of element tiles in the vector operand.
*   **`thread`**: Grid of threads that share the work.
*   **`element`**: Contiguous elements stored in the intrinsic's vector.
*   **`tstrides`**: Strides for thread-id delinearization.

### GPUTileSwizzleUtils
The `GPUTileSwizzleUtils` provides utilities to manipulate `TileSwizzle` attributes. This is used to interleave layouts and handle transposed operands (RHS/RHS scales) by mutating the permutation of the swizzle. `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/GPUTileSwizzleUtils.cpp:38-54]()`

```mermaid
graph LR
    subgraph "Layout Mapping"
        VEC["1D Vector Index"]
        TID["Thread ID"]
        SEM["Semantic Dims (M, N, K)"]
    end
    
    subgraph "Swizzle Logic"
        PERM["Permutation"]
        EXP["ExpandShape"]
        INT["Interleave"]
    end

    VEC -->|MMASingleSubgroupLayout| SEM
    TID -->|MMASingleSubgroupLayout| SEM
    SEM -->|GPUTileSwizzleUtils| PERM
    PERM -->|Drives| EXP
```

Sources: `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h:107-135]()`, `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/GPUTileSwizzleUtils.cpp:57-147]()`

## Optimization Transforms

### Forall Fusion
The `fuseForallIntoConsumer` function implements a critical optimization where producer `scf.forall` loops are fused into consumer loops. This often involves creating shared memory allocations using `#gpu.address_space<workgroup>` to pass data between fused stages. `[compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/Transforms.cpp:143-174]()`

### Barrier Region Optimization
The `IREEGPU_BarrierRegionOp` represents synchronization of workers over a region of code. This is used when combining the bodies of parallel loops that share a mapping type (e.g., mapping to the same GPU threads). `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.td:27-94]()`

Sources: `[compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/Transforms.cpp:99-141]()`, `[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.td:120-136]()`

---

# Page: Transform Dialect Extensions

# Transform Dialect Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUPipelining.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUPipelining.cpp)
- [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/BUILD.bazel](compiler/src/iree/compiler/Codegen/Common/TransformExtensions/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensions.cpp](compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensions.cpp)
- [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensions.h](compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensions.h)
- [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensionsOps.td](compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensionsOps.td)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUTensorCoreVectorization.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUTensorCoreVectorization.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorToGPU.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUVectorToGPU.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/BUILD.bazel](compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/CMakeLists.txt](compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensions.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensions.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensions.h](compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensions.h)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensionsOps.td](compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensionsOps.td)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/Utils/LLVMGPUUtils.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/Utils/LLVMGPUUtils.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/Utils/LLVMGPUUtils.h](compiler/src/iree/compiler/Codegen/LLVMGPU/Utils/LLVMGPUUtils.h)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/create_async_groups.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/create_async_groups.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/linalg_transform.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/linalg_transform.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/tensorcore_vectorization.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/tensorcore_vectorization.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_bufferize.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_bufferize.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_codegen_bufferize_spec.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_codegen_bufferize_spec.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_codegen_foreach_to_gpu_spec.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_codegen_foreach_to_gpu_spec.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_codegen_vector_distribution_spec.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_codegen_vector_distribution_spec.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_codegen_vector_warp_execute_on_lane_0_spec.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_codegen_vector_warp_execute_on_lane_0_spec.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_vector_distribution.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_vector_distribution.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_vector_to_nvgpu_mma.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_dialect_vector_to_nvgpu_mma.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_gpu_pipelining.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_gpu_pipelining.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_vector_to_mma.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/transform_vector_to_mma.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/transpose_pipeline_test.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/transpose_pipeline_test.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/vector_to_gpu.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/vector_to_gpu.mlir)

</details>



Transform Dialect Extensions provide IREE-specific operations for the MLIR Transform Dialect, enabling sophisticated code generation transformations that are aware of IREE's compilation pipeline, hardware targets, and optimization strategies. These extensions complement the upstream MLIR transform dialect with operations tailored to IREE's code generation needs.

For information about the broader code generation pipeline, see [Compiler Code Generation](#3). For details about specific GPU optimization passes, see [Common GPU Optimization Passes](#3.6).

## Architecture Overview

IREE's transform dialect extensions are organized into common extensions that apply across all backends and specialized extensions for the LLVMGPU target. Both are implemented as subclasses of `transform::TransformDialectExtension` and register their operations via TableGen-generated `.inc` files.

**Extension Class and File Organization**

```mermaid
graph TD
    subgraph "CommonExtensions.cpp"
        CommonReg["registerTransformDialectCommonExtension()"]
        CommonExt["CommonExtensions : TransformDialectExtension"]
    end
    subgraph "LLVMGPUExtensions.cpp"
        GPUReg["registerTransformDialectLLVMGPUExtension()"]
        GPUExt["LLVMGPUExtensions : TransformDialectExtension"]
    end
    subgraph "CommonExtensionsOps.td"
        COp1["ApplyIREELinalgElementwiseGreedyFusionPatternsOp"]
        COp2["ApplyUnrollVectorsGpuMmaSyncPatternsOp"]
        COp3["ApplyFoldFillIntoPadPatternsOp"]
        COp4["ApplyHoistForallFromForPatternsOp"]
    end
    subgraph "LLVMGPUExtensionsOps.td"
        GOp1["MapNestedForallToGpuThreadsOp"]
        GOp2["VectorToWarpExecuteOnLane0Op"]
    end
    CommonReg --> CommonExt
    GPUReg --> GPUExt
    CommonExt -->|"registers"| COp1
    CommonExt -->|"registers"| COp2
    CommonExt -->|"registers"| COp3
    CommonExt -->|"registers"| COp4
    GPUExt -->|"registers"| GOp1
    GPUExt -->|"registers"| GOp2
```

Sources: [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensions.cpp:75-86](), [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensions.cpp:57-72](), [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensionsOps.td:20-174](), [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensionsOps.td:16-114]()

## Common Extensions (`CommonExtensions`)

The `CommonExtensions` class provides transformation operations that are applicable across all IREE backends. These operations focus on fundamental transformations like pattern application, bufferization, and workgroup management.

### Pattern Application Operations

Common extensions include pattern application operations that implement `PatternDescriptorOpInterface` and are invoked via `transform.apply_patterns`. Each op's `populatePatterns()` method inserts rewrite patterns into a `RewritePatternSet`.

| Operation | Assembly Name | Purpose |
|-----------|--------------|---------|
| `ApplyIREELinalgElementwiseGreedyFusionPatternsOp` | `apply_patterns.iree.linalg_elementwise_greedy_fusion` | Fuses `linalg.generic` elementwise ops; uses `setFusedOpOperandLimit<3>` to limit fused operand count [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensions.cpp:106-127]() |
| `ApplyUnrollVectorsGpuMmaSyncPatternsOp` | `apply_patterns.iree.unroll_vectors_gpu_mma_sync` | Unrolls `vector.contract` to MMA-native sizes via `getMmaNativeVectorSize()` and `gpuMmaUnrollOrder()` [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensions.cpp:144-166]() |
| `ApplyBubbleCollapsePatternsOp` | `apply_patterns.iree.bubble_collapse` | Folds an expanding `tensor.expand_shape` with its producer generic op [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensionsOps.td:20-32]() |
| `ApplyBubbleExpandPatternsOp` | `apply_patterns.iree.bubble_expand` | Folds reshape operations with producers/consumers by expanding generic op loop dimensionality [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensionsOps.td:34-46]() |
| `ApplyFoldFillIntoPadPatternsOp` | `apply_patterns.iree.fold_fill_into_pad` | Folds `tensor.pad(cst, tensor.extract*(linalg.fill(cst)))` into `linalg.fill` when constants match [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensions.cpp:129-133]() |
| `ApplyHoistForallFromForPatternsOp` | `apply_patterns.iree.hoist_forall_from_for` | Hoists perfectly nested `scf.forall` from parent `scf.for` when the slice is loop-invariant [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensions.cpp:138-142]() |
| `ApplyPrepareVectorToMMAPatternsOp` | `apply_patterns.iree.prepare_vector_to_mma` | Transforms vector ops into canonical form for Matrix Multiply Accumulate operations [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensionsOps.td:149-163]() |

**Pattern Application Pipeline Flow**

```mermaid
graph LR
    InputIR["Input IR"]
    subgraph "Common Pattern Application Sequence"
        Fusion["ApplyIREELinalgElementwiseGreedyFusionPatternsOp\npopulateElementwiseOpsFusionPatterns()"]
        Pad["ApplyFoldFillIntoPadPatternsOp\npopulateFoldFillIntoPadPattern()"]
        Hoist["ApplyHoistForallFromForPatternsOp\npopulateForallLoopHoistingPattern()"]
        Unroll["ApplyUnrollVectorsGpuMmaSyncPatternsOp\npopulateVectorUnrollPatterns()"]
    end
    TransformedIR["Transformed IR"]
    InputIR --> Fusion --> Pad --> Hoist --> Unroll --> TransformedIR
```

Sources: [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensionsOps.td:20-174](), [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensions.cpp:123-166]()

## LLVMGPU Extensions (`LLVMGPUExtensions`)

The `LLVMGPUExtensions` class provides GPU-specific transformation operations that handle vector distribution, MMA conversion, and GPU thread mapping.

### Vector Distribution and Thread Mapping

- **`MapNestedForallToGpuThreadsOp`**: Targets `hal.executable_variant` to rewrite all `scf.forall` to distributed `gpu.thread_id` and updates `TranslationInfoAttr` [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensionsOps.td:16-89](). It sets the pass pipeline to `NoPipeline` to indicate the transform dialect is handling the lowering [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensions.cpp:99-105]().
- **`VectorToWarpExecuteOnLane0Op`**: Given an `scf.if` predicated by `threadIdx.x == 0`, rewrites its body to `vector.warp_execute_on_lane_0` running on a single warp [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensionsOps.td:116-136](). It replaces uses of the lane ID operand via `replaceAllUsesOfLaneWithin` [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensions.cpp:154-158]().

**MapNestedForallToGpuThreadsOp Execution Flow**

```mermaid
graph TD
    TargetOp["hal.executable_variant FuncOp target"]
    MapImpl["mlir::transform::gpu::mapNestedForallToThreadsImpl()"]
    TranslInfo["IREE::Codegen::TranslationInfoAttr\nNoPipelineAttr"]
    ThreadId["gpu.thread_id ops"]
    TargetOp --> MapImpl --> ThreadId
    MapImpl --> TranslInfo
    TranslInfo -->|"setTranslationInfo()"| FuncOp["Updated FunctionOpInterface"]
```

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensions.cpp:82-126](), [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensionsOps.td:16-114]()

## Integration with the TransformDialectInterpreterPass

Transform dialect extensions are invoked via standard MLIR transform interpreter mechanisms. The `TransformDialectInterpreterPass` locates a named sequence (conventionally `@__transform_main`) and executes the operations sequentially over the payload IR. IREE backends use these extensions to implement customizable target code-generation pipelines where heuristics and lowering strategies are scripted directly using transform dialect operations rather than hardcoded C++ pass sequences.

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/TransformExtensions/LLVMGPUExtensions.cpp:82-126](), [compiler/src/iree/compiler/Codegen/Common/TransformExtensions/CommonExtensions.cpp:75-86]()

---

# Page: Code Generation Utilities and Infrastructure

# Code Generation Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/BlockDynamicDimensions.cpp](compiler/src/iree/compiler/Codegen/Common/BlockDynamicDimensions.cpp)
- [compiler/src/iree/compiler/Codegen/Common/ConvolutionToIGEMM.cpp](compiler/src/iree/compiler/Codegen/Common/ConvolutionToIGEMM.cpp)
- [compiler/src/iree/compiler/Codegen/Common/FoldTensorSubsetIntoVectorTransferOps.cpp](compiler/src/iree/compiler/Codegen/Common/FoldTensorSubsetIntoVectorTransferOps.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp](compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp)
- [compiler/src/iree/compiler/Codegen/Common/OptimizeTensorInsertExtractSlices.cpp](compiler/src/iree/compiler/Codegen/Common/OptimizeTensorInsertExtractSlices.cpp)
- [compiler/src/iree/compiler/Codegen/Common/PropagateReshapesByExpansion.cpp](compiler/src/iree/compiler/Codegen/Common/PropagateReshapesByExpansion.cpp)
- [compiler/src/iree/compiler/Codegen/Common/ReshapePatterns.cpp](compiler/src/iree/compiler/Codegen/Common/ReshapePatterns.cpp)
- [compiler/src/iree/compiler/Codegen/Common/TensorDynamicDimAnalysis.cpp](compiler/src/iree/compiler/Codegen/Common/TensorDynamicDimAnalysis.cpp)
- [compiler/src/iree/compiler/Codegen/Common/test/block_dynamic_dims.mlir](compiler/src/iree/compiler/Codegen/Common/test/block_dynamic_dims.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/bufferize_copy_only_dispatches.mlir](compiler/src/iree/compiler/Codegen/Common/test/bufferize_copy_only_dispatches.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/canonicalize_interface_load_store.mlir](compiler/src/iree/compiler/Codegen/Common/test/canonicalize_interface_load_store.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/convolution_to_igemm.mlir](compiler/src/iree/compiler/Codegen/Common/test/convolution_to_igemm.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/fold_bitcast_into_load_from_buffer.mlir](compiler/src/iree/compiler/Codegen/Common/test/fold_bitcast_into_load_from_buffer.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/fold_reshape_into_interface_tensor.mlir](compiler/src/iree/compiler/Codegen/Common/test/fold_reshape_into_interface_tensor.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/generic_vectorization_masked_inferred.mlir](compiler/src/iree/compiler/Codegen/Common/test/generic_vectorization_masked_inferred.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/iree_comprehensive_bufferize.mlir](compiler/src/iree/compiler/Codegen/Common/test/iree_comprehensive_bufferize.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_conv_aarch64.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_conv_aarch64.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_conv_x86_64.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_conv_x86_64.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/optimize_tensor_insert_extract_slices.mlir](compiler/src/iree/compiler/Codegen/Common/test/optimize_tensor_insert_extract_slices.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/propagate_reshapes_by_expansion.mlir](compiler/src/iree/compiler/Codegen/Common/test/propagate_reshapes_by_expansion.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenTypes.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenTypes.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenTypes.h](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenTypes.h)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/Utils.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/Utils.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/Utils.h](compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/Utils.h)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/unittests/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/unittests/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/unittests/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/unittests/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/unittests/UtilsTest.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/unittests/UtilsTest.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUInterfaces.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUInterfaces.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUInterfaces.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUInterfaces.h)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtBase.td](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtBase.td)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtDialect.cpp](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtDialect.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtDialect.h](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtDialect.h)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtInterfaces.h](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtInterfaces.h)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtOpInterfaces.td](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtOpInterfaces.td)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtOps.cpp](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtOps.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtOps.h](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtOps.h)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtOps.td](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtOps.td)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/test/canonicalize.mlir](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/test/canonicalize.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/test/invalid.mlir](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/test/invalid.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/test/roundtrip.mlir](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/test/roundtrip.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/Transforms/BufferizationInterfaces.cpp](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/Transforms/BufferizationInterfaces.cpp)
- [compiler/src/iree/compiler/Codegen/Interfaces/BUILD.bazel](compiler/src/iree/compiler/Codegen/Interfaces/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Interfaces/BufferizationInterfaces.cpp](compiler/src/iree/compiler/Codegen/Interfaces/BufferizationInterfaces.cpp)
- [compiler/src/iree/compiler/Codegen/Interfaces/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Interfaces/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Interfaces/Interfaces.cpp](compiler/src/iree/compiler/Codegen/Interfaces/Interfaces.cpp)
- [compiler/src/iree/compiler/Codegen/Interfaces/PartitionableLoopsInterface.cpp](compiler/src/iree/compiler/Codegen/Interfaces/PartitionableLoopsInterface.cpp)
- [compiler/src/iree/compiler/Codegen/Interfaces/VectorizableOpInterface.cpp](compiler/src/iree/compiler/Codegen/Interfaces/VectorizableOpInterface.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/winograd_pipeline_test.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/winograd_pipeline_test.mlir)
- [compiler/src/iree/compiler/Codegen/Transforms/BUILD.bazel](compiler/src/iree/compiler/Codegen/Transforms/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Transforms/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Transforms/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Transforms/Transforms.cpp](compiler/src/iree/compiler/Codegen/Transforms/Transforms.cpp)
- [compiler/src/iree/compiler/Codegen/Transforms/Transforms.h](compiler/src/iree/compiler/Codegen/Transforms/Transforms.h)
- [compiler/src/iree/compiler/Codegen/Utils/BUILD.bazel](compiler/src/iree/compiler/Codegen/Utils/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Utils/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Utils/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Utils/CPUUtils.cpp](compiler/src/iree/compiler/Codegen/Utils/CPUUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/CPUUtils.h](compiler/src/iree/compiler/Codegen/Utils/CPUUtils.h)
- [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp](compiler/src/iree/compiler/Codegen/Utils/Utils.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/Utils.h](compiler/src/iree/compiler/Codegen/Utils/Utils.h)
- [compiler/src/iree/compiler/Codegen/Utils/VectorOpUtils.cpp](compiler/src/iree/compiler/Codegen/Utils/VectorOpUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/VectorOpUtils.h](compiler/src/iree/compiler/Codegen/Utils/VectorOpUtils.h)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/convert_to_online_attention.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/convert_to_online_attention.mlir)
- [tests/e2e/linalg/BUILD.bazel](tests/e2e/linalg/BUILD.bazel)
- [tests/e2e/linalg/CMakeLists.txt](tests/e2e/linalg/CMakeLists.txt)
- [tests/e2e/linalg/narrow_n_matmuls.mlir](tests/e2e/linalg/narrow_n_matmuls.mlir)
- [tests/e2e/linalg_ext_ops/BUILD.bazel](tests/e2e/linalg_ext_ops/BUILD.bazel)
- [tests/e2e/linalg_ext_ops/CMakeLists.txt](tests/e2e/linalg_ext_ops/CMakeLists.txt)
- [tests/e2e/linalg_ext_ops/attention.mlir](tests/e2e/linalg_ext_ops/attention.mlir)
- [tests/e2e/regression/BUILD.bazel](tests/e2e/regression/BUILD.bazel)
- [tests/e2e/regression/CMakeLists.txt](tests/e2e/regression/CMakeLists.txt)
- [tests/e2e/regression/dynamic_gather_attention.mlir](tests/e2e/regression/dynamic_gather_attention.mlir)
- [tests/e2e/stablehlo_ops/BUILD.bazel](tests/e2e/stablehlo_ops/BUILD.bazel)
- [tests/e2e/stablehlo_ops/CMakeLists.txt](tests/e2e/stablehlo_ops/CMakeLists.txt)
- [tests/e2e/tosa_ops/BUILD.bazel](tests/e2e/tosa_ops/BUILD.bazel)
- [tests/e2e/tosa_ops/CMakeLists.txt](tests/e2e/tosa_ops/CMakeLists.txt)
- [tests/transform_dialect/cpu/matmul_library_call.mlir](tests/transform_dialect/cpu/matmul_library_call.mlir)

</details>



This page documents IREE's shared code generation utilities and infrastructure that provide common functionality across all backend code generation pipelines. These utilities handle entry point management, target configuration, loop analysis, memory management, reshape propagation, dynamic dimension blocking, and various transformations that are reused by CPU, GPU, and other backend implementations.

## Core Utility Components

The code generation utilities are organized into several key components that provide essential infrastructure for all backends:

```mermaid
graph TB
    subgraph "Core Utilities"
        Utils["Utils.cpp/Utils.h"]
        Transforms["Transforms.cpp/Transforms.h"]
        GPUUtils["GPUUtils.cpp/GPUUtils.h"]
    end
    
    subgraph "Specialized Components"
        Vectorization["GenericVectorization.cpp"]
        TranslationInfo["ReconcileTranslationInfo.cpp"]
        Bufferization["IREEComprehensiveBufferize.cpp"]
    end
    
    subgraph "Backend Integration"
        LLVMCPU["LLVM CPU Backend"]
        LLVMGPU["LLVM GPU Backend"]
        SPIRV["SPIRV Backend"]
    end
    
    Utils --> LLVMCPU
    Utils --> LLVMGPU
    Utils --> SPIRV
    
    Transforms --> LLVMCPU
    Transforms --> LLVMGPU
    Transforms --> SPIRV
    
    Vectorization --> LLVMCPU
    Vectorization --> LLVMGPU
    
    Bufferization --> LLVMCPU
    Bufferization --> LLVMGPU
```

Sources: [compiler/src/iree/compiler/Codegen/Utils/Utils.h:1-128](), [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:1-170]()

## Entry Point Management

Entry point management provides utilities for identifying and working with kernel dispatch entry points in executable variants:

```mermaid
graph LR
    subgraph "Entry Point Functions"
        isEntryPoint["isEntryPoint"]
        getEntryPoint["getEntryPoint"]
        getDispatchConfig["getDispatchConfigOp"]
    end
    
    subgraph "HAL Operations"
        FuncOp["mlir::FunctionOpInterface"]
        ExportOp["IREE::HAL::ExecutableExportOp"]
        VariantOp["IREE::HAL::ExecutableVariantOp"]
        DispatchConfig["IREE::Codegen::DispatchConfigOp"]
    end
    
    FuncOp --> isEntryPoint
    FuncOp --> getEntryPoint
    FuncOp --> getDispatchConfig
    getEntryPoint --> ExportOp
    ExportOp --> VariantOp
    getDispatchConfig --> DispatchConfig
```

The `isEntryPoint()` function checks if a given function is a public kernel dispatch entry point by verifying it has an associated `IREE::HAL::ExecutableExportOp` [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:94-96](). The `getEntryPoint()` function retrieves the export operation for a given function, enabling access to workgroup size and other dispatch configuration [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:65-78]().

Sources: [compiler/src/iree/compiler/Codegen/Utils/Utils.h:42-52](), [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:59-96]()

## Target Configuration Infrastructure

Target configuration management handles hardware-specific settings and capabilities through a unified interface using `DictionaryAttr` [compiler/src/iree/compiler/Codegen/Utils/Utils.h:66-73]().

| Function | Purpose | Source |
| --- | --- | --- |
| `getConfigCpuFeatures` | Retrieves target CPU features string | [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:123-129]() |
| `getConfigDataLayout` | Retrieves target data layout specification | [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:136-142]() |
| `getConfigTargetInfo` | Returns `TargetInfoAttrInterface` for the target | [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:149-153]() |
| `getTargetTriple` | Returns the LLVM `llvm::Triple` associated with the target | [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:174-180]() |
| `isGPUBackend` | Returns true for ROCm, CUDA, Vulkan, Metal, or WebGPU | [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:98-102]() |

Sources: [compiler/src/iree/compiler/Codegen/Utils/Utils.h:54-90](), [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:96-199]()

## Vectorization and VectorExt Dialect

IREE provides `GenericVectorizationPass` [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:31-32]() and a specialized `VectorExt` dialect to handle complex vector operations.

### Vector Size Inference
The function `getVectorSizes` determines optimal vector sizes by checking:
1. **Lowering Config**: Attributes on the operation itself [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:42-47]().
2. **Materialized Attributes**: `kVectorTileSizesAttrName` on the operation [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:88-90]().
3. **IR Inference**: `inferSizesFromIR` calculates sizes based on tensor shapes and tiled loops [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:96-144]().

### VectorExt Operations
The `VectorExt` dialect provides operations for advanced vector patterns:
* **TransferGatherOp**: Specialized gather for vector distribution.
* **ArgCompareOp**: Vectorized comparison for reduction-like operations [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:133-138]().
* **ToLayoutOp / ToSIMDOp**: Utilities for vector layout transformations.

Sources: [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:38-150](), [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/IR/VectorExtOps.td:1-50]()

## IREEComprehensiveBufferizePass

IREE uses a specialized version of One-Shot Bufferization, implemented in `IREEComprehensiveBufferizePass` [compiler/src/iree/compiler/Codegen/Common/Passes.h:1-160](). This pass converts tensor-based IR into memref-based IR at dispatch boundaries.

### Bufferization Data Flow
```mermaid
graph TD
    subgraph "TensorIR"
        LoadOp["iree_tensor_ext.dispatch.tensor.load"]
        StoreOp["iree_tensor_ext.dispatch.tensor.store"]
        EmptyOp["tensor.empty"]
    end

    subgraph "AnalysisState"
        OneShot["OneShotAnalysisState"]
        Aliasing["AliasingValueList"]
    end

    subgraph "MemRefIR"
        SubView["memref.subview"]
        Alloc["memref.alloc"]
        Copy["linalg.copy"]
    end

    LoadOp --> OneShot
    StoreOp --> OneShot
    OneShot --> Aliasing
    Aliasing --> SubView
    EmptyOp --> Alloc
```

The pass implements `BufferizableOpInterface` for IREE-specific operations like `DispatchTensorLoadOp` [compiler/src/iree/compiler/Codegen/Interfaces/BufferizationInterfaces.cpp:57-84]() and `DispatchTensorStoreOp` [compiler/src/iree/compiler/Codegen/Interfaces/BufferizationInterfaces.cpp:119-141]().

Sources: [compiler/src/iree/compiler/Codegen/Common/IREEComprehensiveBufferize.cpp:1-120](), [compiler/src/iree/compiler/Codegen/Interfaces/BufferizationInterfaces.cpp:50-160]()

## Loop Analysis and Distribution

The `PartitionableLoopsInterface` allows backends to identify which loops of an operation can be safely partitioned and distributed across workgroups [compiler/src/iree/compiler/Codegen/Interfaces/PartitionableLoopsInterface.cpp:1-50]().

### Key Functions
* **`getPartitionableLoops`**: Queries an operation for loops that can be parallelized and distributed.
* **`getTiledAndDistributedLoopInfo`**: Extracts loop tiling and distribution parameters.
* **`inferSizesFromIR`**: Deduces loop bounds and tiling factors by traversing the IR slice [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:95-106]().

Sources: [compiler/src/iree/compiler/Codegen/Interfaces/PartitionableLoopsInterface.cpp:1-100](), [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:864-942]()

## Reshape and Dynamic-Dimension Passes

IREE includes dedicated passes for handling tensor reshapes and dynamic dimensions during code generation:
* **`BlockDynamicDimensionsPass`**: Analyzes and blocks dynamic dimensions to optimize memory layouts and vectorization boundaries [compiler/src/iree/compiler/Codegen/Common/BlockDynamicDimensions.cpp:1-50]().
* **`PropagateReshapesByExpansionPass`**: Pushes reshape operations through generic operations and slices to expose fusion and vectorization opportunities [compiler/src/iree/compiler/Codegen/Common/PropagateReshapesByExpansion.cpp:1-50]().
* **Reshape Patterns**: Utilities in `ReshapePatterns.cpp` simplify, fold, or eliminate redundant tensor reshapes.

Sources: [compiler/src/iree/compiler/Codegen/Common/BlockDynamicDimensions.cpp:1-80](), [compiler/src/iree/compiler/Codegen/Common/PropagateReshapesByExpansion.cpp:1-80]()

## Allocation Hoisting

To reduce runtime overhead and memory fragmentation, IREE provides `HoistStaticallyBoundAllocationsPass` [compiler/src/iree/compiler/Codegen/Transforms/Transforms.cpp:126-147]().

* **Mechanism**: The pass identifies `memref.alloc` or `memref.alloca` operations with constant sizes or bounded dynamic sizes [compiler/src/iree/compiler/Codegen/Transforms/Transforms.cpp:126-135]().
* **Implementation**: `hoistOneStaticallyBoundAllocation` creates a new allocation in the function's entry block and replaces the original use [compiler/src/iree/compiler/Codegen/Transforms/Transforms.cpp:136-147]().
* **Scalability Support**: It uses `ScalableValueBoundsConstraintSet` to handle scalable vectors (e.g., ARM SVE) [compiler/src/iree/compiler/Codegen/Transforms/Transforms.cpp:160-165]().

Sources: [compiler/src/iree/compiler/Codegen/Transforms/Transforms.cpp:127-185](), [compiler/src/iree/compiler/Codegen/Common/Passes.td:583-586]()

---

# Page: Common GPU Optimization Passes

# Common GPU Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/BufferizeDispatchTensorLoadStore.cpp](compiler/src/iree/compiler/Codegen/Common/BufferizeDispatchTensorLoadStore.cpp)
- [compiler/src/iree/compiler/Codegen/Common/CombineLayoutTransformation.cpp](compiler/src/iree/compiler/Codegen/Common/CombineLayoutTransformation.cpp)
- [compiler/src/iree/compiler/Codegen/Common/CombineLayoutTransformation.h](compiler/src/iree/compiler/Codegen/Common/CombineLayoutTransformation.h)
- [compiler/src/iree/compiler/Codegen/Common/DecomposePackUnPackOps.cpp](compiler/src/iree/compiler/Codegen/Common/DecomposePackUnPackOps.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/BUILD.bazel](compiler/src/iree/compiler/Codegen/Common/GPU/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Common/GPU/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Common/GPU/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUApplyTilingLevel.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUApplyTilingLevel.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUCombineLayoutTransformation.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUCombineLayoutTransformation.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUFuseAndHoistParallelLoops.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUFuseAndHoistParallelLoops.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUPackToIntrinsics.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUPackToIntrinsics.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUTensorAlloc.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUTensorAlloc.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUTensorTile.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUTensorTile.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUTensorTileToSerialLoops.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUTensorTileToSerialLoops.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.h](compiler/src/iree/compiler/Codegen/Common/GPU/Passes.h)
- [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td](compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td)
- [compiler/src/iree/compiler/Codegen/Common/GPU/WorkgroupReordering.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/WorkgroupReordering.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/BUILD.bazel](compiler/src/iree/compiler/Codegen/Common/GPU/test/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Common/GPU/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_apply_tiling_level.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_apply_tiling_level.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_combine_layout_transformation.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_combine_layout_transformation.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_fuse_and_hoist_forall.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_fuse_and_hoist_forall.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_greedily_distribute_to_threads.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_greedily_distribute_to_threads.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_pack_to_intrinsics.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_pack_to_intrinsics.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_reorder_workgroups.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_reorder_workgroups.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_tensor_alloc.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_tensor_alloc.mlir)
- [compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingInterface.cpp](compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingInterface.cpp)
- [compiler/src/iree/compiler/Codegen/Common/Transforms.cpp](compiler/src/iree/compiler/Codegen/Common/Transforms.cpp)
- [compiler/src/iree/compiler/Codegen/Common/Transforms.h](compiler/src/iree/compiler/Codegen/Common/Transforms.h)
- [compiler/src/iree/compiler/Codegen/Common/test/add_fmfs.mlir](compiler/src/iree/compiler/Codegen/Common/test/add_fmfs.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/bufferize_dispatch_tensor_load_store.mlir](compiler/src/iree/compiler/Codegen/Common/test/bufferize_dispatch_tensor_load_store.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/combine_result_layout_transformation.mlir](compiler/src/iree/compiler/Codegen/Common/test/combine_result_layout_transformation.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/combine_source_layout_transformation.mlir](compiler/src/iree/compiler/Codegen/Common/test/combine_source_layout_transformation.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/decompose_boundary_pack_unpack_ops.mlir](compiler/src/iree/compiler/Codegen/Common/test/decompose_boundary_pack_unpack_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/decompose_pack_unpack_ops.mlir](compiler/src/iree/compiler/Codegen/Common/test/decompose_pack_unpack_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/generic_vectorization_fold_cast.mlir](compiler/src/iree/compiler/Codegen/Common/test/generic_vectorization_fold_cast.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/generic_vectorization_map_store.mlir](compiler/src/iree/compiler/Codegen/Common/test/generic_vectorization_map_store.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/generic_vectorization_masked_configured.mlir](compiler/src/iree/compiler/Codegen/Common/test/generic_vectorization_masked_configured.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/generic_vectorization_unmasked.mlir](compiler/src/iree/compiler/Codegen/Common/test/generic_vectorization_unmasked.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUTileAndDistribute.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUTileAndDistribute.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/gpu_pipeline_relayout_ops.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/gpu_pipeline_relayout_ops.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndDistribute.cpp](compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndDistribute.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndPromote.cpp](compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndPromote.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndVectorizeToCooperativeOps.cpp](compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndVectorizeToCooperativeOps.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/config_amd_matmul_cooperative_ops.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/config_amd_matmul_cooperative_ops.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/config_nvidia_matmul_cooperative_ops.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/config_nvidia_matmul_cooperative_ops.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_matmul_cooperative_ops.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_matmul_cooperative_ops.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_distribute.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_distribute.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_distribute_scatter.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_distribute_scatter.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_distribute_sort.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_distribute_sort.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_promote_cooperative_matrix.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_promote_cooperative_matrix.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_promote_matmul.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_promote_matmul.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_vectorize_to_cooperative_ops.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_vectorize_to_cooperative_ops.mlir)

</details>



This document covers the shared optimization passes used across IREE's GPU compilation backends (`LLVMGPU`, `SPIRV`, etc.). These passes implement GPU-specific transformations that are common to all GPU targets, including tile-based distribution, shared memory management, pipelining, layout transformation combining, and workgroup reordering.

## Overview

The Common GPU pass library is implemented under `compiler/src/iree/compiler/Codegen/Common/GPU/` and is registered as part of the shared compiler pass infrastructure [compiler/src/iree/compiler/Codegen/Common/GPU/BUILD.bazel:56-102](). It bridges abstract tensor/Linalg operations to hardware-specific GPU abstractions such as `gpu.thread`, `gpu.block`, and shared memory allocations.

```mermaid
graph TB
    subgraph "CommonGPUPasses"
        TILING["Tiling & Distribution<br/>GPUApplyTilingLevelPass<br/>GPUDistributeForallPass"]
        MEMORY["Memory Management<br/>GPUTensorAllocPass<br/>GPUReduceBankConflictsPass<br/>GPUReuseSharedMemoryAllocsPass"]
        FUSION["Fusion & Transform<br/>GPUCombineLayoutTransformationPass<br/>GPUFuseAndHoistParallelLoopsPass"]
        HARDWARE["Hardware Optimization<br/>GPUPipeliningPass<br/>GPUPackToIntrinsicsPass"]
        UTILS["Utilities & Verification<br/>GPUCheckResourceUsagePass<br/>WorkgroupReorderingPass"]
    end
    
    subgraph "Input IR"
        LINALG["Linalg / Tensor Ops"]
    end
    
    subgraph "Output IR"
        GPU_IR["Distributed GPU IR<br/>scf.forall / gpu.thread"]
        SHARED_MEM["Shared Memory Buffers"]
        VECTOR_IR["Vectorized / Intrinsic Ops"]
    end
    
    LINALG --> TILING
    LINALG --> MEMORY
    LINALG --> FUSION
    
    TILING --> GPU_IR
    MEMORY --> SHARED_MEM
    FUSION --> GPU_IR
    HARDWARE --> VECTOR_IR
    UTILS --> GPU_IR
```

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:1-150](), [compiler/src/iree/compiler/Codegen/Common/GPU/BUILD.bazel:56-102]()

## Tiling and Distribution Passes

These passes handle the core GPU optimization of dividing work across threads, subgroups (warps), and workgroups. The `GPUApplyTilingLevelPass` acts as the primary driver for applying specific tiling configurations stored in `lowering_config` attributes [compiler/src/iree/compiler/Codegen/Common/GPU/GPUApplyTilingLevel.cpp:46-61]().

| Pass Name | CLI / Interface | Purpose |
|-----------|-----------------|---------|
| `GPUApplyTilingLevelPass` | `iree-codegen-gpu-apply-tiling-level` | Applies tiling at a specified level (`thread`, `subgroup`, `reduction`, etc.) [compiler/src/iree/compiler/Codegen/Common/GPU/GPUApplyTilingLevel.cpp:63-74]() |
| `GPUDistributeForallPass` | `iree-codegen-gpu-distribute-forall` | Distributes `scf.forall` loops using IREE GPU mappings [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:109-118]() |
| `GPUDistributeScfForPass` | `iree-codegen-gpu-distribute-scf-for` | Distributes tiled loop nests to invocations using block dimensions [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:138-147]() |

The multi-level tiling and distribution hierarchy maps directly to hardware execution units:

```mermaid
graph LR
    WG["Workgroup Level<br/>TilingLevel::Workgroup"] --> SG["Subgroup Level<br/>TilingLevel::Subgroup"]
    SG --> TH["Thread Level<br/>TilingLevel::Thread"] 
    TH --> RD["Reduction Level<br/>TilingLevel::Reduction"]
    
    WG --> M1["gpu.block mapping"]
    SG --> M2["gpu.warp mapping"]
    TH --> M3["gpu.thread mapping"]
    RD --> M4["Serial loops / Unroll"]
```

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/GPUApplyTilingLevel.cpp:46-74](), [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:109-147]()

## Memory Management Passes

Shared memory management is crucial for high-performance GPU execution. The memory passes allocate, pad, buffer, and reuse shared memory to minimize bank conflicts and latency.

| Pass Name | CLI / Interface | Key Mechanisms |
|-----------|-----------------|----------------|
| `GPUTensorAllocPass` | `iree-codegen-gpu-tensor-alloc` | Promotes tensor operands to shared memory buffers [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:289-295]() |
| `GPUReduceBankConflictsPass` | `iree-codegen-gpu-reduce-bank-conflicts` | Inserts padding into `memref.alloc` to prevent shared memory bank conflicts [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:270-274]() |
| `GPUReuseSharedMemoryAllocsPass` | `iree-codegen-gpu-reuse-shared-memory-allocs` | Merges non-overlapping shared memory allocations [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:297-301]() |
| `GPUMultiBufferingPass` | `iree-codegen-gpu-multi-buffering` | Allocates multiple buffers for software pipelining [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:254-258]() |

Data flows through the memory allocation and optimization pipeline as follows:

```mermaid
graph TB
    ALLOC["GPUTensorAllocPass<br/>Identify Shared Memory Requirements"] --> CREATE["GPUVectorAllocPass<br/>Emit Shared Memory Allocs"]
    CREATE --> CONFLICTS["GPUReduceBankConflictsPass<br/>Apply Padding to MemRefs"]
    CONFLICTS --> REUSE["GPUReuseSharedMemoryAllocsPass<br/>Merge Liveness Intervals"]
    REUSE --> MULTIBUF["GPUMultiBufferingPass<br/>Create Double/Triple Buffers"]
```

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:254-301]()

## Layout Transformation Combining and Fusion Passes

To handle complex layouts, transpositions, padding, and reshapes efficiently, IREE implements layout combination passes that fold metadata transformations directly into memory access operations.

The `GPUCombineLayoutTransformationPass` starts from `iree_codegen.store_to_buffer` operations and iteratively merges producer layout transformations (`linalg.transpose`, `tensor.collapse_shape`, `tensor.expand_shape`) into a single `iree_linalg_ext.map_store` operation [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:33-51](). For padding operations, thread distribution is performed during combination so padding values are written directly to the target buffer.

| Pass Name | CLI / Interface | Description |
|-----------|-----------------|-------------|
| `GPUCombineLayoutTransformationPass` | `iree-codegen-gpu-combine-layout-transformation` | Combines index and layout transformations into `map_store` [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:33-51]() |
| `GPUFuseAndHoistParallelLoopsPass` | `iree-codegen-gpu-fuse-and-hoist-parallel-loops` | Greedily fuses and hoists parallel loops for better locality [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:172-180]() |
| `GPUGeneralizeNamedOpsPass` | `iree-codegen-gpu-generalize-named-ops` | Lowers named Linalg operations into generic counterparts with explicit indexing maps [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:182-186]() |

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:33-51](), [compiler/src/iree/compiler/Codegen/Common/CombineLayoutTransformation.cpp:45-77]()

## Pipelining and Hardware Optimization Passes

Software pipelining and hardware-specific lowering optimize instruction throughput and hide memory latency.

| Pass Name | CLI / Interface | Target / Purpose |
|-----------|-----------------|------------------|
| `GPUPipeliningPass` | `iree-codegen-gpu-pipelining` | Implements software pipelining for asynchronous copy loops [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:250-254]() |
| `GPUPackToIntrinsicsPass` | `iree-codegen-gpu-pack-to-intrinsics` | Lowers pack/unpack sequences to hardware instructions |
| `VectorReductionToGPUPass` | `iree-codegen-gpu-vector-reduction-to-gpu` | Transforms vector reductions into subgroup warp shuffle primitives [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:418-422]() |

The `GPUPipeliningPass` utilizes scheduling strategies to order global memory loads and shared memory stores across loop stages, supporting asynchronous copy operations on NVIDIA and AMD hardware architectures [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:250-254]().

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:250-278](), [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:418-422]()

## Workgroup Reordering and Utility Passes

Supporting infrastructure passes validate resource constraints, verify valid thread distribution, and optimize cache locality.

| Pass Name | CLI / Interface | Purpose |
|-----------|-----------------|---------|
| `GPUCheckResourceUsagePass` | `iree-codegen-gpu-check-resource-usage` | Validates shared memory and register limits against hardware constraints [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:27-31]() |
| `GPUVerifyDistributionPass` | `iree-codegen-gpu-verify-distribution` | Asserts that all loops and vectors are correctly distributed to threads [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:410-416]() |
| `WorkgroupReorderingPass` | `iree-codegen-gpu-reorder-workgroups` | Reorders workgroup launch IDs to improve L2 cache hit rates [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:400-408]() |

```mermaid
graph LR
    WG_IDS["Original Workgroup IDs<br/>(blockIdx.x, blockIdx.y)"] --> REORDER["WorkgroupReorderingPass<br/>Apply Reordering Strategy<br/>(e.g., Transpose / Morton)"]
    REORDER --> CACHE["Optimized L2 Cache Access<br/>Improved Memory Locality"]
```

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:27-31](), [compiler/src/iree/compiler/Codegen/Common/GPU/Passes.td:400-416]()

---

# Page: MLIR Dialects and Intermediate Representation

# MLIR Dialects and Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOpFolders.cpp](compiler/src/iree/compiler/Dialect/Flow/IR/FlowOpFolders.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp](compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td](compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td)
- [compiler/src/iree/compiler/Dialect/Flow/IR/test/tensor_folding.mlir](compiler/src/iree/compiler/Dialect/Flow/IR/test/tensor_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Flow/IR/test/tensor_ops.mlir](compiler/src/iree/compiler/Dialect/Flow/IR/test/tensor_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning.cpp](compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning.h](compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning.h)
- [compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning/ReferencePartitioning.cpp](compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning/ReferencePartitioning.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Analysis/ResourceUsage.h](compiler/src/iree/compiler/Dialect/Stream/Analysis/ResourceUsage.h)
- [compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/Patterns.cpp](compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/Patterns.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/test/tensor_ops.mlir](compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/test/tensor_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOpFolders.cpp](compiler/src/iree/compiler/Dialect/Stream/IR/StreamOpFolders.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp](compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td](compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamTypes.td](compiler/src/iree/compiler/Dialect/Stream/IR/StreamTypes.td)
- [compiler/src/iree/compiler/Dialect/Stream/IR/test/async_folding.mlir](compiler/src/iree/compiler/Dialect/Stream/IR/test/async_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/IR/test/async_ops.mlir](compiler/src/iree/compiler/Dialect/Stream/IR/test/async_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/IR/test/tensor_folding.mlir](compiler/src/iree/compiler/Dialect/Stream/IR/test/tensor_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/IR/test/timepoint_folding.mlir](compiler/src/iree/compiler/Dialect/Stream/IR/test/timepoint_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/BUILD.bazel](compiler/src/iree/compiler/Dialect/Stream/Transforms/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Stream/Transforms/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/Passes.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/Passes.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/Passes.td](compiler/src/iree/compiler/Dialect/Stream/Transforms/Passes.td)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleAllocation.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleAllocation.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleExecution.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleExecution.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/BUILD.bazel](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/BUILD.bazel](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/schedule_allocation.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/schedule_allocation.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/schedule_execution.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/schedule_execution.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/BUILD.bazel](compiler/src/iree/compiler/Dialect/Util/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Util/IR/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Util/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilAttrs.cpp](compiler/src/iree/compiler/Dialect/Util/IR/UtilAttrs.cpp)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilAttrs.td](compiler/src/iree/compiler/Dialect/Util/IR/UtilAttrs.td)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilInterfaces.td](compiler/src/iree/compiler/Dialect/Util/IR/UtilInterfaces.td)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilOpFolders.cpp](compiler/src/iree/compiler/Dialect/Util/IR/UtilOpFolders.cpp)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.cpp](compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.cpp)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.h](compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.h)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.td](compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.td)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilTypes.cpp](compiler/src/iree/compiler/Dialect/Util/IR/UtilTypes.cpp)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilTypes.h](compiler/src/iree/compiler/Dialect/Util/IR/UtilTypes.h)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/BUILD.bazel](compiler/src/iree/compiler/Dialect/Util/IR/test/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Util/IR/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/alignment_folding.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/alignment_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/assume_folding.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/assume_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/assume_ops.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/assume_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/attributes.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/attributes.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/buffer_folding.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/buffer_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/buffer_ops.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/buffer_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/op_verification.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/op_verification.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/StandardToVM/test/structural_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/StandardToVM/test/structural_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/BUILD.bazel](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/CMakeLists.txt](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/ConvertBufferOps.cpp](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/ConvertBufferOps.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/ConvertStructuralOps.cpp](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/ConvertStructuralOps.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/Patterns.cpp](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/Patterns.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/BUILD.bazel](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/CMakeLists.txt](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/buffer_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/buffer_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/structural_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/structural_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/test/constant_encoding.mlir](compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/test/constant_encoding.mlir)
- [compiler/src/iree/compiler/Dialect/VMVX/Transforms/test/materialize_constants.mlir](compiler/src/iree/compiler/Dialect/VMVX/Transforms/test/materialize_constants.mlir)

</details>



This document provides an overview of IREE's custom MLIR dialects that serve as intermediate representations throughout the compilation pipeline. These dialects provide abstractions for dispatching computations, managing resources, orchestrating asynchronous execution, and handling tensor layouts.

For detailed documentation on transformation passes, see [Flow Dialect Transformations](#4.1). For operation details and conversion patterns, see [Flow and Stream IR Operations](#4.2). For fusion heuristics and dispatch region formation, see [Dispatch Region Formation](#4.3). For extension operations and input frontends, see [LinalgExt Dialect Extensions](#4.4). For tensor layouts and encoding hints, see [Encoding Dialect and Tensor Layout](#4.5).

Sources: [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:10-24](), [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:10-23]()

## Overview and Architecture

IREE extends MLIR with several custom dialects that progressively lower high-level computations to hardware-specific execution models. The primary dialects form a layered abstraction where each dialect handles specific aspects of the compilation process, moving from high-level tensor operations down to buffer-level hardware abstractions.

### Dialect Hierarchy

The compilation pipeline moves IR through several distinct dialects. Each dialect handles a different level of abstraction in the lowering process.

**Staged Lowering: Dialect → Dialect**

```mermaid
graph TB
    subgraph "Input (Upstream Dialects)"
        Linalg["\"Linalg\n(linalg.generic, linalg.matmul)\""]
        StableHLO["\"StableHLO / Torch / TOSA\n(frontend ops)\""]
    end

    subgraph "IREE Dispatch Formation"
        LinalgExt["\"LinalgExt\niree_linalg_ext.*\""]
        Flow["\"Flow\nflow.dispatch.region\nflow.dispatch.workgroups\nflow.executable\""]
    end

    subgraph "IREE Resource Management"
        TensorExt["\"TensorExt\niree_tensor_ext.dispatch.tensor\""]
        Stream["\"Stream\nstream.async.execute\nstream.resource.*\nstream.timepoint\""]
    end

    subgraph "IREE Hardware Interface"
        HAL["\"HAL\nhal.device\nhal.buffer\nhal.fence\nhal.command_buffer\""]
    end

    subgraph "VM / Runtime"
        VM["\"VM Dialect\nvm.call, vm.func\""]
    end

    StableHLO --> LinalgExt
    Linalg --> LinalgExt
    LinalgExt --> Flow
    TensorExt --> Flow
    Flow --> Stream
    Stream --> HAL
    HAL --> VM
```

Sources: [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:10-24](), [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:10-23](), [compiler/src/iree/compiler/Dialect/HAL/IR/HALBase.td:30-36]()

## Flow Dialect

The Flow dialect (`compiler/src/iree/compiler/Dialect/Flow/IR/`) represents the core computational model of IREE, focusing on dispatch regions, executables, and workgroup-based execution. It serves as the primary abstraction for fusion and dispatch formation before hardware targets are bound.

For details on transformation pass pipelines such as `buildFlowTransformPassPipeline`, see [Flow Dialect Transformations](#4.1). For individual Flow operations and conversion patterns to the Stream dialect, see [Flow and Stream IR Operations](#4.2). For region formation, `FormDispatchRegionsPass`, and fusion heuristics, see [Dispatch Region Formation](#4.3).

**Flow Dialect Op Map**

| Op | TableGen name | Role |
|----|--------------|------|
| `flow.dispatch.region` | `FLOW_DispatchRegionOp` | Lightweight fusion container with implicit capture [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:36-56]() |
| `flow.dispatch.workgroups` | `FLOW_DispatchWorkgroupsOp` | Isolated-from-above grid dispatch [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:76-88]() |
| `flow.executable` | `FLOW_ExecutableOp` | Compiled code container |
| `flow.executable.export` | `FLOW_ExecutableExportOp` | Entry point + workgroup count region |
| `flow.dispatch.workgroup.id` | `FLOW_DispatchWorkgroupIDOp` | Per-workgroup grid coordinate |
| `flow.dispatch.workgroup.count` | `FLOW_DispatchWorkgroupCountOp` | Total grid size |
| `flow.tensor.empty` | `FLOW_TensorEmptyOp` | Uninitialized tensor placeholder [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOpFolders.cpp:101-102]() |

Sources: [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:36-161](), [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOpFolders.cpp:101-102]()

## Stream Dialect

The Stream dialect (`compiler/src/iree/compiler/Dialect/Stream/IR/`) manages asynchronous execution, resource lifetimes, and timeline synchronization. It receives `flow.*` ops and converts them into resource-aware execution structures [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:29-35]().

For detailed operation semantics, resource usage analysis, and the Flow-to-Stream conversion patterns, see [Flow and Stream IR Operations](#4.2).

**Stream Resource Op Map**

| Op | TableGen name | Purpose |
|----|--------------|---------|
| `stream.resource.alloc` | `Stream_ResourceAllocOp` | Persistent (long-lived) allocation [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:87-110]() |
| `stream.resource.alloca` | `Stream_ResourceAllocaOp` | Transient allocation with timeline output [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:146-166]() |

Sources: [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:80-188](), [compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleAllocation.cpp:42-72]()

## HAL Dialect

The HAL dialect (`compiler/src/iree/compiler/Dialect/HAL/IR/`) is the Hardware Abstraction Layer. It provides device-agnostic types and operations that map directly onto runtime execution drivers and command buffers [compiler/src/iree/compiler/Dialect/HAL/IR/HALBase.td:30-36]().

For details on HAL types, operations, and Stream-to-HAL conversion patterns, see [Flow and Stream IR Operations](#4.2).

Sources: [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td:98-202]()

## LinalgExt and Encoding Dialects

### LinalgExt Dialect
Extends MLIR's Linalg infrastructure with complex operations like `scatter`, `gather`, `sort`, `fft`, `scan`, `topk`, and attention variants. These operations implement `TilingInterface` to enable dispatch region formation. For details, see [LinalgExt Dialect Extensions](#4.4).

### Encoding Dialect and Tensor Layout
The Encoding dialect manages tensor layout transformations and data-tiling hints. It integrates with GPU and CPU encoding models and external models to materialize layouts during compilation. For details, see [Encoding Dialect and Tensor Layout](#4.5).

### Util Dialect
Provides common infrastructure shared across all IREE dialects, such as `Util_TiedOpInterface` for in-place operations and `Util_SizeAwareOp` for sizing [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.cpp:75-86](), [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.td:100-101]().

Sources: [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.td:57-85](), [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.cpp:33-61]()

---

# Page: Flow Dialect Transformations

# Flow Dialect Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/plugins/target/LLVMCPU/test/materialize_homogeneous_encodings.mlir](compiler/plugins/target/LLVMCPU/test/materialize_homogeneous_encodings.mlir)
- [compiler/plugins/target/VulkanSPIRV/test/materialize_homogeneous_encodings.mlir](compiler/plugins/target/VulkanSPIRV/test/materialize_homogeneous_encodings.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_into_nop.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_into_nop.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/gpu_pipeline_data_tiling.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/gpu_pipeline_data_tiling.mlir)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingBase.td](compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingBase.td)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingOps.cpp](compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingOps.cpp)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingOps.h](compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingOps.h)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingOps.td](compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingOps.td)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/AnnotateDispatches.cpp](compiler/src/iree/compiler/Dialect/Flow/Transforms/AnnotateDispatches.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/BUILD.bazel](compiler/src/iree/compiler/Dialect/Flow/Transforms/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Flow/Transforms/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/DumpDispatchGraph.cpp](compiler/src/iree/compiler/Dialect/Flow/Transforms/DumpDispatchGraph.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/InjectDispatchTracing.cpp](compiler/src/iree/compiler/Dialect/Flow/Transforms/InjectDispatchTracing.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.cpp](compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.h](compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.h)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.td](compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.td)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/test/BUILD.bazel](compiler/src/iree/compiler/Dialect/Flow/Transforms/test/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/test/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Flow/Transforms/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/test/annotate_dispatches.mlir](compiler/src/iree/compiler/Dialect/Flow/Transforms/test/annotate_dispatches.mlir)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/test/inject_dispatch_tracing.mlir](compiler/src/iree/compiler/Dialect/Flow/Transforms/test/inject_dispatch_tracing.mlir)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/test/pipeline_tests.mlir](compiler/src/iree/compiler/Dialect/Flow/Transforms/test/pipeline_tests.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/EncodeTensors.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/EncodeTensors.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/encode_host_tensors.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/encode_host_tensors.mlir)

</details>



## Purpose and Scope

The Flow dialect transformation system is responsible for converting and optimizing IREE's Flow dialect IR to prepare it for code generation. This system takes tensor-level operations expressed in the Flow dialect and transforms them through a series of passes that outline dispatch regions, optimize memory usage, and prepare the IR for lowering to hardware-specific code generation backends.

This documentation covers the transformation pipeline, `FunctionLikeNest`, the fixed-point iteration sub-pipeline, and individual passes that operate on Flow dialect IR. For information about the Flow dialect operations themselves, see [Flow and Stream IR Operations](#4.2). For details about dispatch region formation strategies, see [Dispatch Region Formation](#4.3).

Sources: `[compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.cpp:1-124]()`, `[compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.h:1-42]()`

## Transformation Pipeline Overview (`buildFlowTransformPassPipeline`)

The Flow transformation pipeline is coordinated by `buildFlowTransformPassPipeline`, which is registered under the `iree-flow-transformation-pipeline` pass pipeline string. It ensures that input verification, initialization validation, tensor initialization, dispatch outlining, deduplication, and tracing are executed in the correct dependency order.

The diagram below bridges natural language descriptions to code entity space, mapping high-level pipeline stages to their concrete pass classes and function builders in the codebase.

```mermaid
flowchart TD
    PipelineEntry["buildFlowTransformPassPipeline"] --> VerifyInput["VerifyInputLegalityPass\n(VerifyInputLegalityPass)"]
    VerifyInput --> VerifyInit["VerifyInitializationOrderPass\n(IREE::Util::createVerifyInitializationOrderPass)"]
    VerifyInit --> AttrCG["AttributeCallGraphPass\n(IREE::Util::createAttributeCallGraphPass)"]
    AttrCG --> FuncNestPrep["FunctionLikeNest\n(MultiOpNest)"]
    FuncNestPrep --> InitEmpty["InitializeEmptyTensorsPass\n(IREE::Flow::createInitializeEmptyTensorsPass)"]
    InitEmpty --> OutlineExt["OutlineDispatchExternsPass\n(IREE::Flow::createOutlineDispatchExternsPass)"]
    OutlineExt --> OutlineReg["OutlineDispatchRegionsPass\n(IREE::Flow::createOutlineDispatchRegionsPass)"]
    OutlineReg --> AnnotateDisp["AnnotateDispatchesPass\n(IREE::Flow::createAnnotateDispatchesPass)"]
    AnnotateDisp --> Deduplicate["DeduplicateExecutablesPass\n(IREE::Flow::createDeduplicateExecutablesPass)"]
    Deduplicate --> FixedPoint["FixedPointIteratorPass\n(IREE::Util::createFixedPointIteratorPass)"]
    FixedPoint --> GraphDump["DumpDispatchGraphPass\n(IREE::Flow::createDumpDispatchGraphPass)"]
```

Sources: `[compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.cpp:123-265]()`

## FunctionLikeNest and Utility Infrastructure

Several passes in the Flow transformation pipeline operate on all function-like operations rather than strictly on `ModuleOp`. To facilitate this, IREE defines `FunctionLikeNest` as a type alias over `MultiOpNest`:

```cpp
using FunctionLikeNest =
    MultiOpNest<func::FuncOp, IREE::Util::InitializerOp, IREE::Util::FuncOp>;
```

This abstraction ensures that function-scoped passes apply uniformly across standard functions (`func::FuncOp`), module initializers (`IREE::Util::InitializerOp`), and utility functions (`IREE::Util::FuncOp`).

The diagram below maps the `FunctionLikeNest` structure to the compiler classes that implement it:

```mermaid
flowchart LR
    MultiOpNest["MultiOpNest<OpTypes...>"] --> FuncOp["func::FuncOp"]
    MultiOpNest --> InitOp["IREE::Util::InitializerOp"]
    MultiOpNest --> UtilFuncOp["IREE::Util::FuncOp"]
    FunctionLikeNest["FunctionLikeNest"] --> MultiOpNest
```

Sources: `[compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.cpp:83-88]()`

## Key Individual Passes

The Flow transform library defines numerous specialized passes declared in `Passes.td` and implemented across various translation files.

### InitializeEmptyTensorsPass

- **Pass Name:** `iree-flow-initialize-empty-tensors`
- **Class / Factory:** `IREE::Flow::createInitializeEmptyTensorsPass`
- **Description:** Converts `tensor.empty()` operations into either uninitialized `flow.tensor.empty` allocations or zero-filled allocations based on options (such as `--iree-flow-zero-fill-empty-tensors`) [compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.cpp:66-70]().

Sources: `[compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.td:111-127]()`, `[compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.cpp:138-140]()`

### OutlineDispatchRegionsPass & OutlineDispatchExternsPass

- **Pass Names:** `iree-flow-outline-dispatch-regions`, `iree-flow-outline-dispatch-externs`
- **Class / Factory:** `IREE::Flow::createOutlineDispatchRegionsPass`, `IREE::Flow::createOutlineDispatchExternsPass`
- **Description:** Outlines inline `flow.dispatch.region` and external dispatch operations into standalone `flow.executable` module-level constructs containing target entry points and functions [compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.cpp:147-148]().

Sources: `[compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.cpp:147-148]()`, `[compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.td:179-191]()`

### DeduplicateExecutablesPass

- **Pass Name:** `iree-flow-deduplicate-executables`
- **Class / Factory:** `IREE::Flow::createDeduplicateExecutablesPass`
- **Description:** Scans all `flow.executable` operations in the module, identifies structurally identical executables, and deduplicates them to reduce compiled binary size [compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.td:66-69]().

Sources: `[compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.td:66-69]()`

### InjectDispatchTracingPass

- **Pass Name:** `iree-flow-inject-dispatch-tracing`
- **Class / Interface Pass:** `IREE::Flow::InjectDispatchTracingPass` (operating on `mlir::FunctionOpInterface`)
- **Description:** Injects runtime tracing markers around tensor inputs and outputs of dispatch operations when enabled via command-line options like `--iree-flow-trace-dispatch-tensors` [compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.td:129-132]().

Sources: `[compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.td:129-132]`, `[compiler/src/iree/compiler/Dialect/Flow/Transforms/InjectDispatchTracing.cpp:1-50]()`

### DumpDispatchGraphPass

- **Pass Name:** `iree-flow-dump-dispatch-graph-pass`
- **Class / Factory:** `IREE::Flow::createDumpDispatchGraphPass`
- **Description:** Dumps a Graphviz (`.dot`) visualization of dispatch relationships and dataflow within the compiled program [compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.td:71-79]().

Sources: `[compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.td:71-95]`, `[compiler/src/iree/compiler/Dialect/Flow/Transforms/DumpDispatchGraph.cpp:1-55]()`

## Fixed-Point Iterator Sub-Pipeline & Cleanup

After tracing and initial outlining, the pipeline executes an interprocedural optimization (IPO) sub-pipeline wrapped in a fixed-point iterator (`IREE::Util::createFixedPointIteratorPass`) [compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.cpp:221-239](). 

The fixed-point loop repeatedly invokes constant outlining (`OutlineConstantsPass`) and `addCleanupPatterns` until the IR stabilizes (no further modifications occur).

```mermaid
flowchart TD
    Start["EnteringFixedPointLoop"] --> OutlineConst["OutlineConstantsPass\n(iree-flow-outline-constants)"]
    OutlineConst --> CleanupPat["addCleanupPatterns"]
    subgraph CleanupPat["addCleanupPatterns FunctionLikeNest"]
        OptArith["OptimizeIntArithmeticPass"] --> Canon["CanonicalizePass"]
        Canon --> CSE["CSEPass"]
        CSE --> SimpGlob["SimplifyGlobalAccessesPass"]
        SimpGlob --> ApplyPat["ApplyPatternsPass"]
    end
    CleanupPat --> FoldGlob["FoldGlobalsPass\n(IREE::Util::createFoldGlobalsPass)"]
    FoldGlob --> FuseGlob["FuseGlobalsPass\n(IREE::Util::createFuseGlobalsPass)"]
    FuseGlob --> IPO["IPOPass\n(IREE::Util::createIPOPass)"]
    IPO --> CheckConv{"Has IR Changed?"}
    CheckConv -- Yes --> OutlineConst
    CheckConv -- No --> FixedPointDone["FixedPointIterationComplete"]
```

Sources: `[compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.cpp:93-117]`, `[compiler/src/iree/compiler/Dialect/Flow/Transforms/Passes.cpp:221-239]()`

---

# Page: Flow and Stream IR Operations

# Flow and Stream IR Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/BufferizationAnalysis.cpp](compiler/src/iree/compiler/Codegen/Common/BufferizationAnalysis.cpp)
- [compiler/src/iree/compiler/Codegen/Common/BufferizationAnalysis.h](compiler/src/iree/compiler/Codegen/Common/BufferizationAnalysis.h)
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOpFolders.cpp](compiler/src/iree/compiler/Dialect/Flow/IR/FlowOpFolders.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp](compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td](compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td)
- [compiler/src/iree/compiler/Dialect/Flow/IR/test/tensor_folding.mlir](compiler/src/iree/compiler/Dialect/Flow/IR/test/tensor_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Flow/IR/test/tensor_ops.mlir](compiler/src/iree/compiler/Dialect/Flow/IR/test/tensor_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Analysis/BindingLayout.cpp](compiler/src/iree/compiler/Dialect/HAL/Analysis/BindingLayout.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/Analysis/BindingLayout.h](compiler/src/iree/compiler/Dialect/HAL/Analysis/BindingLayout.h)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/ConvertAllocatorOps.cpp](compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/ConvertAllocatorOps.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/ConvertBufferOps.cpp](compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/ConvertBufferOps.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/test/allocator_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/test/allocator_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/StandardToHAL/ConvertShapeOps.cpp](compiler/src/iree/compiler/Dialect/HAL/Conversion/StandardToHAL/ConvertShapeOps.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/StandardToHAL/test/shape_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/Conversion/StandardToHAL/test/shape_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/StreamToHAL/Patterns.cpp](compiler/src/iree/compiler/Dialect/HAL/Conversion/StreamToHAL/Patterns.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/StreamToHAL/test/cmd_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/Conversion/StreamToHAL/test/cmd_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/StreamToHAL/test/resource_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/Conversion/StreamToHAL/test/resource_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/StreamToHAL/test/timepoint_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/Conversion/StreamToHAL/test/timepoint_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/StreamToHAL/test/transfer_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/Conversion/StreamToHAL/test/transfer_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/UtilToHAL/test/global_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/Conversion/UtilToHAL/test/global_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/IR/BUILD.bazel](compiler/src/iree/compiler/Dialect/HAL/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/HAL/IR/CMakeLists.txt](compiler/src/iree/compiler/Dialect/HAL/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALBase.td](compiler/src/iree/compiler/Dialect/HAL/IR/HALBase.td)
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALDialect.cpp](compiler/src/iree/compiler/Dialect/HAL/IR/HALDialect.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALOpFolders.cpp](compiler/src/iree/compiler/Dialect/HAL/IR/HALOpFolders.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.cpp](compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td](compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td)
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALTypes.cpp](compiler/src/iree/compiler/Dialect/HAL/IR/HALTypes.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALTypes.h](compiler/src/iree/compiler/Dialect/HAL/IR/HALTypes.h)
- [compiler/src/iree/compiler/Dialect/HAL/IR/test/allocator_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/IR/test/allocator_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/IR/test/device_folding.mlir](compiler/src/iree/compiler/Dialect/HAL/IR/test/device_folding.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/IR/test/fence_folding.mlir](compiler/src/iree/compiler/Dialect/HAL/IR/test/fence_folding.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/IR/test/fence_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/IR/test/fence_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/IR/test/tensor_folding.mlir](compiler/src/iree/compiler/Dialect/HAL/IR/test/tensor_folding.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/DumpExecutableBenchmarks.cpp](compiler/src/iree/compiler/Dialect/HAL/Transforms/DumpExecutableBenchmarks.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/MaterializeInterfaces.cpp](compiler/src/iree/compiler/Dialect/HAL/Transforms/MaterializeInterfaces.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/test/convert_to_hal.mlir](compiler/src/iree/compiler/Dialect/HAL/Transforms/test/convert_to_hal.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/test/dump_executable_benchmarks.mlir](compiler/src/iree/compiler/Dialect/HAL/Transforms/test/dump_executable_benchmarks.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/test/dump_executable_sources.mlir](compiler/src/iree/compiler/Dialect/HAL/Transforms/test/dump_executable_sources.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/test/materialize_interfaces.mlir](compiler/src/iree/compiler/Dialect/HAL/Transforms/test/materialize_interfaces.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning.cpp](compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning.h](compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning.h)
- [compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning/ReferencePartitioning.cpp](compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning/ReferencePartitioning.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Analysis/ResourceUsage.cpp](compiler/src/iree/compiler/Dialect/Stream/Analysis/ResourceUsage.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Analysis/ResourceUsage.h](compiler/src/iree/compiler/Dialect/Stream/Analysis/ResourceUsage.h)
- [compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/Patterns.cpp](compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/Patterns.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/test/tensor_ops.mlir](compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/test/tensor_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Conversion/HALToStream/test/BUILD.bazel](compiler/src/iree/compiler/Dialect/Stream/Conversion/HALToStream/test/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Stream/Conversion/HALToStream/test/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Stream/Conversion/HALToStream/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Stream/Conversion/HALToStream/test/import_dims.mlir](compiler/src/iree/compiler/Dialect/Stream/Conversion/HALToStream/test/import_dims.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Conversion/StandardToStream/Patterns.cpp](compiler/src/iree/compiler/Dialect/Stream/Conversion/StandardToStream/Patterns.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Conversion/UtilToStream/Patterns.cpp](compiler/src/iree/compiler/Dialect/Stream/Conversion/UtilToStream/Patterns.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamInterfaces.td](compiler/src/iree/compiler/Dialect/Stream/IR/StreamInterfaces.td)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOpFolders.cpp](compiler/src/iree/compiler/Dialect/Stream/IR/StreamOpFolders.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp](compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td](compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamTypes.cpp](compiler/src/iree/compiler/Dialect/Stream/IR/StreamTypes.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamTypes.h](compiler/src/iree/compiler/Dialect/Stream/IR/StreamTypes.h)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamTypes.td](compiler/src/iree/compiler/Dialect/Stream/IR/StreamTypes.td)
- [compiler/src/iree/compiler/Dialect/Stream/IR/test/async_folding.mlir](compiler/src/iree/compiler/Dialect/Stream/IR/test/async_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/IR/test/async_ops.mlir](compiler/src/iree/compiler/Dialect/Stream/IR/test/async_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/IR/test/tensor_folding.mlir](compiler/src/iree/compiler/Dialect/Stream/IR/test/tensor_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/IR/test/timepoint_folding.mlir](compiler/src/iree/compiler/Dialect/Stream/IR/test/timepoint_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/AutomaticReferenceCounting.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/AutomaticReferenceCounting.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/BUILD.bazel](compiler/src/iree/compiler/Dialect/Stream/Transforms/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Stream/Transforms/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/ElideAsyncCopies.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/ElideAsyncCopies.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/Passes.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/Passes.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/Passes.td](compiler/src/iree/compiler/Dialect/Stream/Transforms/Passes.td)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/PropagateTimepoints.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/PropagateTimepoints.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/RefineUsage.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/RefineUsage.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleAllocation.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleAllocation.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleExecution.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleExecution.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/BUILD.bazel](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/automatic_reference_counting_scf.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/automatic_reference_counting_scf.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/BUILD.bazel](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/async_copies.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/async_copies.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/elide_async_copies.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/elide_async_copies.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/elide_async_copies_scf.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/elide_async_copies_scf.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/elide_async_copies_tensor_import_consume.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/elide_async_copies_tensor_import_consume.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/elide_materialized_copies.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/elide_materialized_copies.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/propagate_timepoints_scf.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/propagate_timepoints_scf.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/refine_usage.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/refine_usage.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/schedule_allocation.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/schedule_allocation.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/schedule_execution.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/schedule_execution.mlir)
- [compiler/src/iree/compiler/Dialect/Util/Analysis/Attributes/Range.cpp](compiler/src/iree/compiler/Dialect/Util/Analysis/Attributes/Range.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Analysis/GlobalTable.cpp](compiler/src/iree/compiler/Dialect/Util/Analysis/GlobalTable.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Analysis/GlobalTable.h](compiler/src/iree/compiler/Dialect/Util/Analysis/GlobalTable.h)
- [compiler/src/iree/compiler/Dialect/Util/Conversion/ConversionPatterns.h](compiler/src/iree/compiler/Dialect/Util/Conversion/ConversionPatterns.h)
- [compiler/src/iree/compiler/Dialect/Util/IR/ClosureOpUtils.cpp](compiler/src/iree/compiler/Dialect/Util/IR/ClosureOpUtils.cpp)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilDialect.cpp](compiler/src/iree/compiler/Dialect/Util/IR/UtilDialect.cpp)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/comparison_folding.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/comparison_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/global_folding.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/global_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/structural_folding.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/structural_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/FoldGlobals.cpp](compiler/src/iree/compiler/Dialect/Util/Transforms/FoldGlobals.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/FuseGlobals.cpp](compiler/src/iree/compiler/Dialect/Util/Transforms/FuseGlobals.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/IPO.cpp](compiler/src/iree/compiler/Dialect/Util/Transforms/IPO.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/ImportResources.cpp](compiler/src/iree/compiler/Dialect/Util/Transforms/ImportResources.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/Patterns.cpp](compiler/src/iree/compiler/Dialect/Util/Transforms/Patterns.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/PropagateSubranges.cpp](compiler/src/iree/compiler/Dialect/Util/Transforms/PropagateSubranges.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/SimplifyGlobalAccesses.cpp](compiler/src/iree/compiler/Dialect/Util/Transforms/SimplifyGlobalAccesses.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/fold_globals.mlir](compiler/src/iree/compiler/Dialect/Util/Transforms/test/fold_globals.mlir)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/fuse_globals.mlir](compiler/src/iree/compiler/Dialect/Util/Transforms/test/fuse_globals.mlir)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/ipo.mlir](compiler/src/iree/compiler/Dialect/Util/Transforms/test/ipo.mlir)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/simplify_global_accesses.mlir](compiler/src/iree/compiler/Dialect/Util/Transforms/test/simplify_global_accesses.mlir)
- [compiler/src/iree/compiler/ExternalInterfaces/StreamExternalModels.cpp](compiler/src/iree/compiler/ExternalInterfaces/StreamExternalModels.cpp)
- [tests/e2e/regression/stream_reference_counting_aliased_loop_results.mlir](tests/e2e/regression/stream_reference_counting_aliased_loop_results.mlir)

</details>



This document covers the intermediate representation (IR) operations defined in IREE's Flow and Stream dialects. The Flow dialect provides high-level tensor operations and dispatch abstractions, while the Stream dialect provides lower-level resource management and asynchronous execution primitives. Together, these dialects form the core abstraction layers for IREE's compilation pipeline between high-level ML operations and hardware-specific code generation.

For information about dispatch region formation and fusion strategies, see [Dispatch Region Formation](#4.3). For details on Flow dialect transformations, see [Flow Dialect Transformations](#4.1).

## Flow Dialect Operations

The Flow dialect operates at a higher abstraction level, focusing on tensor operations and dispatch region management. It provides operations for grouping computations, managing workgroup execution, and handling tensor data flow.

### Dispatch Region Operations

**Flow Dispatch Operation Hierarchy**

```mermaid
graph TD
    DR["FLOW_DispatchRegionOp\n(flow.dispatch.region)"]
    DW["FLOW_DispatchWorkgroupsOp\n(flow.dispatch.workgroups)"]
    ID["FLOW_DispatchWorkgroupIDOp\n(flow.dispatch.workgroup.id)"]
    CNT["FLOW_DispatchWorkgroupCountOp\n(flow.dispatch.workgroup.count)"]
    SZ["FLOW_DispatchWorkgroupSizeOp\n(flow.dispatch.workgroup.size)"]
    TS["FLOW_DispatchTieShapeOp\n(flow.dispatch.tie_shape)"]

    DR -->|"lowered to"| DW
    DW -->|"used inside body"| ID
    DW -->|"used inside body"| CNT
    DW -->|"used inside body"| SZ
    DW -->|"used inside body"| TS
```

`FLOW_DispatchRegionOp` (`flow.dispatch.region`) is a container operation representing a group of fused computations within a region. It implicitly captures values from parent regions and holds two regions: the main body of computation and a `workgroup_count` region which computes the number of workgroups to dispatch at runtime. This op is later lowered into `flow.dispatch.workgroups` for explicit execution [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:36-74]().

`FLOW_DispatchWorkgroupsOp` (`flow.dispatch.workgroups`) represents a full 3D grid dispatch of workgroups across X, Y, and Z dimensions. It is marked `IsolatedFromAbove`, enforcing explicit operand passing and isolation from surrounding operations. Its block arguments carry `!iree_tensor_ext.dispatch.tensor` types annotated with `readonly` or `writeonly` to specify tensor access modes. Results can be tied to arguments using the `tied_operands` attribute for in-place computation. The workload operands are passed separately and used inside the `workgroup_count` region to compute the grid size dynamically [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:76-235]().

The intrinsic `flow.dispatch.workgroup.id`, `.count`, and `.size` ops allow the dispatched code to query its current workgroup ID and workgroup grid layout at runtime, enabling portable dispatch kernels adaptable to different target device parameters [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:109-114]().

Example `flow.dispatch.workgroups` op usage:

```mlir
%r = flow.dispatch.workgroups[%c5, %c5](%0, %1)
    : (tensor<5x5xf32>, tensor<5xf32>) -> tensor<5x5xf32> =
          (%arg0: !iree_tensor_ext.dispatch.tensor<readonly:tensor<5x5xf32>>,
           %arg1: !iree_tensor_ext.dispatch.tensor<readonly:tensor<5xf32>>,
           %arg2: !iree_tensor_ext.dispatch.tensor<writeonly:tensor<5x5xf32>>) {
  ...
}
```

### Executable Operations

The Flow dialect defines `flow.executable` operations which contain one or more `flow.executable.export` ops. Each `export` defines an entry point to the executable with an optional `workgroup_count` region that specifies how to compute workgroup counts from workload parameters. The export op references internal functions representing entry points [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:429-520]().

### Flow Tensor Operations

Flow operations manipulate standard MLIR tensor types and provide high-level tensor constructs:

| Operation                 | Description                               |
|---------------------------|-------------------------------------------|
| `flow.tensor.constant`        | Static tensor constant                    |
| `flow.tensor.dynamic_constant`| Constant with opaque dynamic shape preventing folding |
| `flow.tensor.reshape`         | Reshape tensor without copying data     |
| `flow.tensor.bitcast`         | Bitcast to a different element type     |
| `flow.tensor.splat`           | Broadcast scalar to tensor               |
| `flow.tensor.empty`           | Uninitialized tensor allocation          |
| `flow.tensor.alloca`          | Stack-like transient tensor allocation   |
| `flow.tensor.load`            | Load scalar element from tensor          |
| `flow.tensor.store`           | Store scalar element into tensor         |

These operations handle tensor data flow and shape management at a high level suitable for optimization and fusion passes within the Flow dialect [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:688-1012]().

Sources:  
[compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:36-74]()  
[compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:76-235]()  
[compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:429-520]()  
[compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:688-1012]()  

## Stream Dialect Operations

The Stream dialect operates closer to the hardware level, focusing on explicit resource management, asynchronous command recording, timeline synchronization, and memory aliasing. Stream ops work with opaque resource types containing explicit lifetime semantics instead of tensor types, giving fine control over allocations, usage, and deallocation.

### Resource Management Operations

**Stream Resource Operation Classes Overview**

```mermaid
graph TD
    subgraph "Persistent Resources"
        RA["Stream_ResourceAllocOp\n(stream.resource.alloc)"]
    end
    subgraph "Transient Resources"
        RAL["Stream_ResourceAllocaOp\n(stream.resource.alloca)"]
        RD["Stream_ResourceDeallocaOp\n(stream.resource.dealloca)"]
    end
    subgraph "Ownership Tracking"
        RR["Stream_ResourceRetainOp\n(stream.resource.retain)"]
        RREL["Stream_ResourceReleaseOp\n(stream.resource.release)"]
        RIT["Stream_ResourceIsTerminalOp\n(stream.resource.is_terminal)"]
    end
    subgraph "Accessors"
        RS["Stream_ResourceSizeOp\n(stream.resource.size)"]
        RSV["Stream_ResourceSubviewOp\n(stream.resource.subview)"]
        RTM["Stream_ResourceTryMapOp\n(stream.resource.try_map)"]
    end
    subgraph "Batch Allocation"
        RP["Stream_ResourcePackOp\n(stream.resource.pack)"]
        RC["Stream_ResourceConstantsOp\n(stream.resource.constants)"]
    end

    RA --> RS
    RAL --> RD
    RAL --> RS
```

- `Stream_ResourceAllocOp` (`stream.resource.alloc`) allocates persistent resources with undefined contents. Multiple allocations within the same op imply a shared lifetime allowing runtime backend fusion into slab allocations for performance and memory efficiency [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:93-109]().
  
- `Stream_ResourceAllocaOp` (`stream.resource.alloca`) allocates transient resources local to a single execution that become valid after an optional `await_timepoint`. They return both the allocated resource and a timepoint signaling allocation completion. An additional `indeterminate_lifetime` flag can be set if lifetime analysis cannot guarantee deallocation scheduling [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:153-177]().
  
- `Stream_ResourcePackOp` (`stream.resource.pack`) performs greedy bin-packing of multiple variable-sized resource slices with defined lifetime intervals `[lifetimeStart, lifetimeEnd)`. These slices are packed into a single slab resource, allowing slices with disjoint lifetimes to alias the same physical storage, thus optimizing memory [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:510-621]().

- `Stream_ResourceConstantsOp` (`stream.resource.constants`) encapsulates batch upload or map operations of constant data into resources. On unified-memory devices, this is a no-copy operation; otherwise, it schedules an asynchronous upload stream. The op returns one resource per constant and an aggregate timepoint [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:623-683]().

- `Stream_ResourceSubviewOp` (`stream.resource.subview`) creates an alias for a subrange of a resource's byte storage. This op purely describes metadata and implements `ViewLikeOpInterface` and `Util_SubrangeOp` for subview canonicalization [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:459-466]().

### Asynchronous Execution and Timeline Operations

```mermaid
graph LR
    AE["AsyncExecuteOp\n(stream.async.execute)"]
    AC["AsyncConcurrentOp\n(stream.async.concurrent)"]
    AD["AsyncDispatchOp\n(stream.async.dispatch)"]
    TJ["TimepointJoinOp\n(stream.timepoint.join)"]
    TA["TimepointAwaitOp\n(stream.timepoint.await)"]
    TI["TimepointImmediateOp\n(stream.timepoint.immediate)"]
    TP["!stream.timepoint"]

    AE -->|"produces"| TP
    AC -->|"produces"| TP
    AD -->|"used inside AE"| TP
    TP --> TJ
    TP --> TA
    TI -->|"immediately resolved"| TP
```

- `AsyncExecuteOp` (`stream.async.execute`) is the primary container for asynchronous stream operations executing sequentially in a command buffer. It executes a body of Stream ops, captures external values explicitly via a `with` clause and operands mapping, and accepts an optional `await_timepoint` to wait on. The op returns a timepoint resolved upon completion of enclosed operations [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:1153-1168]().
  
- `AsyncConcurrentOp` (`stream.async.concurrent`) wraps a set of operations safe to execute concurrently while nested inside an `AsyncExecuteOp` [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:1225-1239]().
  
- `AsyncDispatchOp` (`stream.async.dispatch`) corresponds to a dispatch of an executable entry point (kernel) with resource operands specifying the byte slices over which the kernel operates. It references the executable export symbol, supplies workload parameters, and carries resource operands with offset and length annotations for alias analysis [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:1255-1266]().
  
- Timeline synchronizations use:
  - `TimepointJoinOp` (`stream.timepoint.join`) to merge multiple timepoints into one.
  - `TimepointAwaitOp` (`stream.timepoint.await`) to block host-side execution until resource availability.
  - `TimepointImmediateOp` (`stream.timepoint.immediate`) for instantly resolved timepoints.
  
All these ops manipulate `!stream.timepoint` types for fine-grained asynchronous execution scheduling and synchronization [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:1300-1367]().

### Parameter I/O Operations

The Stream dialect supports batch load and store of persistent named parameters:

| Operation                     | Description                                      |
|-------------------------------|------------------------------------------------|
| `stream.parameter.load`         | Batch async load of resources from parameter store |
| `stream.parameter.read`         | Read resource from a specific parameter         |
| `stream.parameter.write`        | Async write to a named parameter                 |
| `stream.parameter.gather`       | Scatter-gather load from multiple parameters     |
| `stream.parameter.scatter`      | Scatter-gather write to multiple parameters      |

These operations facilitate interaction with persistent module parameters using asynchronous I/O and batched resource handling [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:747-1055](), [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp:184-216]().

Sources:  
[compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:88-819]()  
[compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:510-621]()  
[compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:623-683]()  
[compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:1050-1370]()  
[compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp:39-167]()

## Flow to Stream Lowering

The Flow-to-Stream conversion pass (`iree-stream-conversion`) rewrites all Flow dialect ops to corresponding Stream dialect ops. This lowering replaces tensor-typed SSA values with pairs of `(stream.resource, index)` representing the underlying resource and its size, enabling fine-grained resource and lifetime tracking.

**Flow-to-Stream Conversion Pattern Mapping**

```mermaid
graph LR
    subgraph "flow dialect (tensor types)"
        FC["flow.tensor.constant\nTensorConstantOp"]
        FDC["flow.tensor.dynamic_constant\nTensorDynamicConstantOp"]
        FDW["flow.dispatch.workgroups\nDispatchWorkgroupsOp"]
        FR["flow.tensor.reshape\nTensorReshapeOp"]
        FS["flow.tensor.splat\nTensorSplatOp"]
        FF["flow.tensor.fill\nTensorFillOp"]
        FE["flow.tensor.empty\nTensorEmptyOp"]
        FT["flow.tensor.trace\nTensorTraceOp"]
    end

    subgraph "stream dialect (resource types)"
        SC["stream.tensor.constant\n+ stream.async.transfer"]
        SD["stream.async.dispatch\nAsyncDispatchOp"]
        SCL["stream.async.clone\nAsyncCloneOp"]
        SS["stream.async.splat\nAsyncSplatOp"]
        SFL["stream.async.fill\nAsyncFillOp"]
        SAL["stream.async.alloca\nAsyncAllocaOp"]
        ST["stream.tensor.trace\nTensorTraceOp"]
    end

    FC -->|"ConvertTensorConstantOp"| SC
    FDC -->|"ConvertTensorDynamicConstantOp"| SC
    FDW -->|"ConvertDispatchWorkgroupsOp"| SD
    FR -->|"ConvertTensorReshapeOp"| SCL
    FS -->|"ConvertTensorSplatOp"| SS
    FF -->|"ConvertTensorFillOp"| SFL
    FE -->|"ConvertTensorEmptyOp"| SAL
    FT -->|"ConvertTensorTraceOp"| ST
```

For example, `flow.tensor.constant` is lowered by:
1. Creating a `stream.tensor.constant` operation with `constant` lifetime resource.
2. Querying its storage size with `stream.resource.size`.
3. Promoting to `unknown` lifetime with `stream.async.transfer` for execution use.

Each conversion is implemented as a `ConversionPattern` in the Stream dialect conversion folder [compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/Patterns.cpp]().

Sources:  
[compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/Patterns.cpp:28-77]()  
[compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/Patterns.cpp:79-160]()  
[compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/Patterns.cpp:246-281]()  

## HAL Dialect Types and Operations

The Hardware Abstraction Layer (HAL) dialect underlies Stream and provides device-facing types, operations, and resource management suited to hardware backends.

### HAL Dialect Types

The HAL dialect registers several opaque reference types used to represent abstraction of device resources [compiler/src/iree/compiler/Dialect/HAL/IR/HALTypes.cpp:104-108]():

| Type                 | Purpose                          |
|----------------------|---------------------------------|
| `!hal.allocator`      | Device memory allocator          |
| `!hal.buffer`         | Device memory buffer             |
| `!hal.buffer_view`    | Buffer with shape/dtype metadata |
| `!hal.channel`        | Collective communication channel |
| `!hal.command_buffer` | Recorded command stream          |
| `!hal.device`         | Physical or logical device handle|
| `!hal.event`          | Intra-queue synchronization event|
| `!hal.executable`     | Compiled kernel executable       |
| `!hal.fence`          | Cross-queue/host-device fence    |
| `!hal.file`           | File handle for DMA sources      |
| `!hal.semaphore`      | Binary or timeline semaphore     |

### HAL Pseudo-Ops for ABI Interoperation

The HAL dialect contains pseudo-operations to bridge tensor SSA values with buffer-level ABI abstractions:

```mermaid
graph LR
    BV["!hal.buffer_view"]
    T["tensor"]
    B["!hal.buffer"]

    TI["HAL_TensorImportOp\n(hal.tensor.import)"]
    TE["HAL_TensorExportOp\n(hal.tensor.export)"]
    TA["HAL_TensorAliasOp\n(hal.tensor.alias)"]
    TB["HAL_TensorBarrierOp\n(hal.tensor.barrier)"]
    TT["HAL_TensorTransientsOp\n(hal.tensor.transients)"]

    BV -->|"import"| TI --> T
    T -->|"export"| TE --> BV
    B -->|"alias hint"| TA
    T --> TB -->|"signal fence"| B
    T --> TT -->|"annotate transient storage"| T
```

- `HAL_TensorImportOp` (`hal.tensor.import`) converts a `!hal.buffer` or `!hal.buffer_view` into an SSA tensor. It supports an optional `wait_fence` to delay availability and a `consume` flag to transfer ownership atomically. The `target_encoding` attribute allows specifying an alternate internal representation for ABI wrestling [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td:98-178]().
  
- `HAL_TensorExportOp` (`hal.tensor.export`) is the inverse that converts SSA tensor values back into `!hal.buffer_view` handles to return ABI artifacts. These ops fold mutually if no type mismatches occur [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td:189-308](), [compiler/src/iree/compiler/Dialect/HAL/IR/HALOpFolders.cpp:50-70]().
  
- `HAL_TensorAliasOp` (`hal.tensor.alias`) provides a hint that the tensor's backing buffer should alias an existing `!hal.buffer`, enabling buffer reuse and optimizations [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td:260-284]().
  
- `HAL_TensorBarrierOp` (`hal.tensor.barrier`) signals a `!hal.fence` when a set of tensors become available, enabling synchronization [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td:300-318]().
  
- `HAL_TensorTransientsOp` (`hal.tensor.transients`) annotates tensors such that transient allocations should be suballocated from a provided `!hal.buffer` resource [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td:350-370]().

### HAL External Dispatch

The `HAL_DispatchExternOp` (`hal.dispatch.extern`) represents a dispatch of an externally authored kernel that is not generated by IREE. It contains a list of object references representing multiple kernel target variants and a `workgroup_count` region that specifies grid sizing [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td:410-570]().

Sources:  
[compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td:1-570]()  
[compiler/src/iree/compiler/Dialect/HAL/IR/HALOpFolders.cpp:1-120]()  

## Key Operation Traits and Interfaces

Both Flow and Stream dialects define significant traits and interfaces implemented by operations:

| Interface/Trait                      | Purpose                                          | Key Operations                             |
|------------------------------------|-------------------------------------------------|--------------------------------------------|
| `Stream_StreamableOpInterface`      | Marks operations as stream schedulable          | `stream.async.dispatch`, `stream.async.splat`, `stream.async.fill` |
| `Stream_AffinityOpInterface`        | Operations annotated with execution affinity    | Most async ops                             |
| `Stream_TimelineOpInterface`        | Operations participating in timeline execution  | `stream.async.execute`, `stream.timepoint.join`                    |
| `Util_TiedOpInterface`              | Operations with tied operand and result pairs   | `flow.dispatch.workgroups`, `stream.async.dispatch`               |
| `Util_SizeAwareOp`                  | Operations aware of their value/resource sizes  | Resource allocation and view ops          |
| `Util_ClosureOpInterface`           | Closure operations capturing external values    | `flow.dispatch.workgroups`                |

The `Stream_TimelineOpInterface` requires implementors to provide methods such as `getAwaitTimepoints()` and `getResultTimepoint()` to model asynchronous dependencies and completion signaling [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp:1100-1224](), [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp:40-74]().

Sources:  
[compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp:39-68]()  
[compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp:46-74]()  

## Resource Types and Lifetime Management

Stream dialect values are parameterized by an explicit lifetime template parameter, modeling their ownership and allocation semantics:

```mermaid
graph TD
    StreamResource["!stream.resource<lifetime>"]
    ConstantLifetime["constant\nImmutable, long-lived"]
    VariableLifetime["variable\nMutable, long-lived"]
    TransientLifetime["transient\nShort-lived, local"]
    ExternalLifetime["external\nExternally managed"]
    StagingLifetime["staging\nHost-accessible"]

    StreamResource --> ConstantLifetime
    StreamResource --> VariableLifetime
    StreamResource --> TransientLifetime  
    StreamResource --> ExternalLifetime
    StreamResource --> StagingLifetime

    ConstantLifetime --> ResourceOps["Resource Operations"]
    VariableLifetime --> ResourceOps
    TransientLifetime --> ResourceOps
```

- **Constant** lifetime resources are immutable and live for the entire program duration.
- **Variable** lifetime resources are mutable but long-lived.
- **Transient** lifetime describes short-lived resources local to an execution.
- **External** lifetime resources are managed by external systems outside the compiler.
- **Staging** lifetime is used for host-accessible staging buffers.

The compiler leverages these lifetime annotations for backend memory allocation strategies, optimization (e.g., suballocation and aliasing), and lifetime tracking in analyses and transforms [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:88-146](), [compiler/src/iree/compiler/Dialect/Stream/IR/StreamTypes.td:25-38]().

---

This document establishes the foundational operation sets and conversion patterns in IREE's Flow and Stream dialects as well as the HAL dialect types and interfaces, serving as a technical reference for how computation dispatch, resource management, and asynchronous execution are modeled in the IR pipeline.

Sources:  
- compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:36-74, 76-235, 237-352, 429-520, 688-1012  
- compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:88-819, 510-621, 623-683, 747-1055, 1050-1370  
- compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp:39-167  
- compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/Patterns.cpp:28-77, 79-160, 246-281  
- compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td:1-570  
- compiler/src/iree/compiler/Dialect/HAL/IR/HALOpFolders.cpp:1-120  
- compiler/src/iree/compiler/Dialect/HAL/IR/HALTypes.cpp:104-108  
- compiler/src/iree/compiler/Dialect/Stream/IR/StreamTypes.td:25-38  
- compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp:1100-1224  
- compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp:40-74

---

# Page: Dispatch Region Formation

# Dispatch Region Formation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/StripCompilationInfo.cpp](compiler/src/iree/compiler/Codegen/Common/StripCompilationInfo.cpp)
- [compiler/src/iree/compiler/Codegen/Common/test/strip_compilation_info.mlir](compiler/src/iree/compiler/Codegen/Common/test/strip_compilation_info.mlir)
- [compiler/src/iree/compiler/Dialect/Flow/TransformExtensions/FlowExtensions.cpp](compiler/src/iree/compiler/Dialect/Flow/TransformExtensions/FlowExtensions.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/TransformExtensions/FlowExtensions.h](compiler/src/iree/compiler/Dialect/Flow/TransformExtensions/FlowExtensions.h)
- [compiler/src/iree/compiler/Dialect/Flow/TransformExtensions/FlowExtensionsOps.td](compiler/src/iree/compiler/Dialect/Flow/TransformExtensions/FlowExtensionsOps.td)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/FormDispatchRegions.cpp](compiler/src/iree/compiler/Dialect/Flow/Transforms/FormDispatchRegions.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/RegionOpUtils.cpp](compiler/src/iree/compiler/Dialect/Flow/Transforms/RegionOpUtils.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/RegionOpUtils.h](compiler/src/iree/compiler/Dialect/Flow/Transforms/RegionOpUtils.h)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtInterfaces.td](compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtInterfaces.td)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/unittests/BUILD.bazel](compiler/src/iree/compiler/Dialect/LinalgExt/IR/unittests/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/unittests/CMakeLists.txt](compiler/src/iree/compiler/Dialect/LinalgExt/IR/unittests/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/unittests/LinalgExtOpsTest.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/IR/unittests/LinalgExtOpsTest.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/LoopMappingUtils.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/LoopMappingUtils.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/LoopMappingUtils.h](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/LoopMappingUtils.h)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/TransposeFusion.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/TransposeFusion.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Utils/IndexingUtils.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Utils/IndexingUtils.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Utils/IndexingUtils.h](compiler/src/iree/compiler/Dialect/LinalgExt/Utils/IndexingUtils.h)
- [compiler/src/iree/compiler/DispatchCreation/BUILD.bazel](compiler/src/iree/compiler/DispatchCreation/BUILD.bazel)
- [compiler/src/iree/compiler/DispatchCreation/BubbleUpExpandShapes.cpp](compiler/src/iree/compiler/DispatchCreation/BubbleUpExpandShapes.cpp)
- [compiler/src/iree/compiler/DispatchCreation/CMakeLists.txt](compiler/src/iree/compiler/DispatchCreation/CMakeLists.txt)
- [compiler/src/iree/compiler/DispatchCreation/CloneProducersIntoDispatchRegions.cpp](compiler/src/iree/compiler/DispatchCreation/CloneProducersIntoDispatchRegions.cpp)
- [compiler/src/iree/compiler/DispatchCreation/CollapseDimensions.cpp](compiler/src/iree/compiler/DispatchCreation/CollapseDimensions.cpp)
- [compiler/src/iree/compiler/DispatchCreation/ConvertTensorToFlow.cpp](compiler/src/iree/compiler/DispatchCreation/ConvertTensorToFlow.cpp)
- [compiler/src/iree/compiler/DispatchCreation/ElementwiseOpFusion.cpp](compiler/src/iree/compiler/DispatchCreation/ElementwiseOpFusion.cpp)
- [compiler/src/iree/compiler/DispatchCreation/FormDispatchRegions.cpp](compiler/src/iree/compiler/DispatchCreation/FormDispatchRegions.cpp)
- [compiler/src/iree/compiler/DispatchCreation/FormScalarDispatches.cpp](compiler/src/iree/compiler/DispatchCreation/FormScalarDispatches.cpp)
- [compiler/src/iree/compiler/DispatchCreation/FormSplitReductionDispatches.cpp](compiler/src/iree/compiler/DispatchCreation/FormSplitReductionDispatches.cpp)
- [compiler/src/iree/compiler/DispatchCreation/FuseHorizontalContractions.cpp](compiler/src/iree/compiler/DispatchCreation/FuseHorizontalContractions.cpp)
- [compiler/src/iree/compiler/DispatchCreation/FuseMultiUseElementwiseProducer.cpp](compiler/src/iree/compiler/DispatchCreation/FuseMultiUseElementwiseProducer.cpp)
- [compiler/src/iree/compiler/DispatchCreation/FusionUtils.cpp](compiler/src/iree/compiler/DispatchCreation/FusionUtils.cpp)
- [compiler/src/iree/compiler/DispatchCreation/FusionUtils.h](compiler/src/iree/compiler/DispatchCreation/FusionUtils.h)
- [compiler/src/iree/compiler/DispatchCreation/Passes.cpp](compiler/src/iree/compiler/DispatchCreation/Passes.cpp)
- [compiler/src/iree/compiler/DispatchCreation/Passes.h](compiler/src/iree/compiler/DispatchCreation/Passes.h)
- [compiler/src/iree/compiler/DispatchCreation/Passes.td](compiler/src/iree/compiler/DispatchCreation/Passes.td)
- [compiler/src/iree/compiler/DispatchCreation/SetSplitReductionSizes.cpp](compiler/src/iree/compiler/DispatchCreation/SetSplitReductionSizes.cpp)
- [compiler/src/iree/compiler/DispatchCreation/SinkReshapes.cpp](compiler/src/iree/compiler/DispatchCreation/SinkReshapes.cpp)
- [compiler/src/iree/compiler/DispatchCreation/TensorPadToTensorInsertSlice.cpp](compiler/src/iree/compiler/DispatchCreation/TensorPadToTensorInsertSlice.cpp)
- [compiler/src/iree/compiler/DispatchCreation/TransposeGenericOps.cpp](compiler/src/iree/compiler/DispatchCreation/TransposeGenericOps.cpp)
- [compiler/src/iree/compiler/DispatchCreation/test/BUILD.bazel](compiler/src/iree/compiler/DispatchCreation/test/BUILD.bazel)
- [compiler/src/iree/compiler/DispatchCreation/test/CMakeLists.txt](compiler/src/iree/compiler/DispatchCreation/test/CMakeLists.txt)
- [compiler/src/iree/compiler/DispatchCreation/test/bubble_up_expand_shapes.mlir](compiler/src/iree/compiler/DispatchCreation/test/bubble_up_expand_shapes.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/bubble_up_extract_slice.mlir](compiler/src/iree/compiler/DispatchCreation/test/bubble_up_extract_slice.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/clone_producers_into_dispatch_regions.mlir](compiler/src/iree/compiler/DispatchCreation/test/clone_producers_into_dispatch_regions.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/collapse_dimensions.mlir](compiler/src/iree/compiler/DispatchCreation/test/collapse_dimensions.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/dispatch_linalg_ext_fusion.mlir](compiler/src/iree/compiler/DispatchCreation/test/dispatch_linalg_ext_fusion.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/dispatch_linalg_on_tensors.mlir](compiler/src/iree/compiler/DispatchCreation/test/dispatch_linalg_on_tensors.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/dispatch_linalg_on_tensors_default.mlir](compiler/src/iree/compiler/DispatchCreation/test/dispatch_linalg_on_tensors_default.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/dispatch_linalg_on_tensors_fusion_with_transpose.mlir](compiler/src/iree/compiler/DispatchCreation/test/dispatch_linalg_on_tensors_fusion_with_transpose.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/elementwise_op_fusion.mlir](compiler/src/iree/compiler/DispatchCreation/test/elementwise_op_fusion.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/form_dispatch_regions.mlir](compiler/src/iree/compiler/DispatchCreation/test/form_dispatch_regions.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/form_split_reduction_dispatches.mlir](compiler/src/iree/compiler/DispatchCreation/test/form_split_reduction_dispatches.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/fuse_horizontal_contractions.mlir](compiler/src/iree/compiler/DispatchCreation/test/fuse_horizontal_contractions.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/fuse_multiuse_elementwise_producer.mlir](compiler/src/iree/compiler/DispatchCreation/test/fuse_multiuse_elementwise_producer.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/materialize_default_workgroup_count_region.mlir](compiler/src/iree/compiler/DispatchCreation/test/materialize_default_workgroup_count_region.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/pipeline_tests.mlir](compiler/src/iree/compiler/DispatchCreation/test/pipeline_tests.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/pipeline_tests_aggressive.mlir](compiler/src/iree/compiler/DispatchCreation/test/pipeline_tests_aggressive.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/pipeline_tests_split_reduction.mlir](compiler/src/iree/compiler/DispatchCreation/test/pipeline_tests_split_reduction.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/set_split_reduction_sizes_conv.mlir](compiler/src/iree/compiler/DispatchCreation/test/set_split_reduction_sizes_conv.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/set_split_reduction_sizes_gemm.mlir](compiler/src/iree/compiler/DispatchCreation/test/set_split_reduction_sizes_gemm.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/set_split_reduction_sizes_low_parallelism.mlir](compiler/src/iree/compiler/DispatchCreation/test/set_split_reduction_sizes_low_parallelism.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/set_split_reduction_sizes_outer_reduction.mlir](compiler/src/iree/compiler/DispatchCreation/test/set_split_reduction_sizes_outer_reduction.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/sink_reshapes.mlir](compiler/src/iree/compiler/DispatchCreation/test/sink_reshapes.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/tensor_pad_to_tensor_insert_slice.mlir](compiler/src/iree/compiler/DispatchCreation/test/tensor_pad_to_tensor_insert_slice.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/transpose_generic_ops.mlir](compiler/src/iree/compiler/DispatchCreation/test/transpose_generic_ops.mlir)
- [tests/e2e/regression/xla_reverse_after_slice.mlir](tests/e2e/regression/xla_reverse_after_slice.mlir)
- [tests/e2e/stablehlo_ops/reverse.mlir](tests/e2e/stablehlo_ops/reverse.mlir)

</details>



## Purpose and Scope

Dispatch region formation is a critical phase in IREE's compilation pipeline that groups computationally intensive operations into *dispatch regions* for execution on target devices. This process identifies root operations (typically compute-heavy ops like matrix multiplies), fuses compatible operations with these roots, and encapsulates the resulting computation graphs into `flow.dispatch.region` operations.

This document details the implementation and algorithms behind the `FormDispatchRegionsPass`, the related fusion mechanisms using `FusionGroup` and `FusionTracker`, utility functions in `RegionOpUtils`, dimension collapsing and reshape propagation techniques, and fusion heuristics used for fusion aggressiveness control.

## Overview

The dispatch region formation pass consolidates and organizes operations into dispatch regions by:

- Identifying *root* operations that serve as fusion anchors.
- Creating *fusion groups* and progressively fusing producers and consumers of the root operations guided by affine mapping of loops.
- Managing complex data dependencies and reshaping to simplify iteration spaces (e.g., collapsing dimensions).
- Wrapping fused operations into `flow.dispatch.region` ops.
- Cloning supporting operations where fusion is not viable but cloning is beneficial.

### High-Level Process Flow

```mermaid
graph TD
    Input["Input: MLIR Operations (Linalg/LinalgExt, etc.)"]
    IdentifyRoots["Identify Root Operations (isRootLikeOp)"]
    CreateFusionGroups["Initialize Fusion Groups (FusionGroup)"]
    FuseProducers["Fuse Producer Operations (Producer Fusion)"]
    FuseConsumers["Fuse Consumer Operations (Consumer Fusion)"]
    HandleMultiUse["Handle Multi-Use Producers (optional)"]
    FormRegions["Form flow.dispatch.region Ops"]
    CloneSupportOps["Clone Supporting Ops into Regions"]
    Output["Output: IR with flow.dispatch.region Operations"]
    
    Input --> IdentifyRoots
    IdentifyRoots --> CreateFusionGroups
    CreateFusionGroups --> FuseProducers
    FuseProducers --> FuseConsumers
    FuseConsumers --> HandleMultiUse
    HandleMultiUse --> FormRegions
    FormRegions --> CloneSupportOps
    CloneSupportOps --> Output
```

Sources:  
[compiler/src/iree/compiler/DispatchCreation/FormDispatchRegions.cpp:1094](),  
[compiler/src/iree/compiler/DispatchCreation/FormDispatchRegions.cpp:778-820]()

## Key Data Structures

### FusionGroup

The core data structure for managing fusion sets is `FusionGroup`. Each fusion group maintains:

- A *root* operation that anchors the group.
- A mapping from each fused operation to an `AffineMap` that describes how its iteration space dimensions map onto the root operation's outer parallel loops.

The affine maps use `0` to indicate dimensions not mapped to the root's parallel loops, allowing flexible partial fusion.

```mermaid
classDiagram
    class FusionGroup {
        - Operation* rootOp
        - MapVector~Operation* to AffineMap~ loopMaps
        + FusionGroup(Operation* op)
        + SmallVector~Operation*~ getFusedOperations()
        + Operation* getRoot()
        + FailureOr~AffineMap~ getRootParallelLoopToOpMap(Operation* op)
        + bool isFusable(Operation* op)
        + bool contains(Operation* op)
        + void insert(Operation* op)
        + bool hasTransitiveDependencyOnFusionGroup(Operation* consumerOp, DominanceInfo const &)
    }
```

- `getRootParallelLoopToOpMap(op)` retrieves the affine mapping from the root's loops to `op`'s iteration space.
- Fusion eligibility (`isFusable`) checks constraints like non-interference in operand values.
- `hasTransitiveDependencyOnFusionGroup` verifies that `consumerOp` transitively depends on fusion group members, ensuring correctness of fusion slices.

Sources: [compiler/src/iree/compiler/DispatchCreation/FormDispatchRegions.cpp:79-142]()

### FusionTracker

`FusionTracker` maintains all fusion groups within a function passed through the dispatch region formation pipeline. It provides:

- Creation of new fusion groups.
- Retrieval and update of fusion groups for operations.
- Queries to check if an operation is a root or fused op.

```mermaid
classDiagram
    class FusionTracker {
        - SmallVector~unique_ptr~FusionGroup~~ fusionGroups
        - DenseMap~Operation* to FusionGroup*~ opToGroup
        + FusionGroup& createFusionGroup(MLIRContext* ctx, Operation* op)
        + FusionGroup& getFusionGroup(Operation* op)
        + void appendToFusionGroup(Operation* op, FusionGroup& group)
        + bool isFusedOp(Operation* op)
        + bool isRootOp(Operation* op)
    }
    
    FusionTracker --> "*" FusionGroup : manages
```

Sources: [compiler/src/iree/compiler/DispatchCreation/FormDispatchRegions.cpp:277-316]()

## Core Algorithms and Heuristics

### Root Operation Identification

Root operations anchor dispatch regions and fusion. The function `isRootLikeOp` selects suitable roots based on operation properties:

- `linalg.LinalgOp` that are named or generic with reduction iterators (excluding trivial ops like `linalg.fill`).
- Operations implementing MLIR's `TilingInterface` (except special cases like `GatherOp` or tensor padding).
- Certain ops like `linalg.UnPackOp` always considered roots.
- Excludes quantization ops which are better handled by cloning.

The goal is to pick operations with meaningful parallel iteration spaces that serve as natural fusion targets.

Sources: [compiler/src/iree/compiler/DispatchCreation/FormDispatchRegions.cpp:367-390]()

### Fusion Strategy

Fusion proceeds in stages:

#### Producer Fusion

Operations producing data consumed by roots are candidates for fusion if they meet heuristics, including:

- Tensor transformations (e.g., `tensor.pad`) fused with pack/unpack ops.
- LinalgExt interface ops supporting fusion.
- Attention ops are typically *not* fused aggressively with producers to avoid register pressure.
- Encoding operations have specialized fusion rules.

#### Consumer Fusion

Consumers of root operations can also be fused if:

- They are elementwise with compatible iteration spaces.
- They involve operations like `tensor.insert_slice` with fills.
- Matrix multiply ops have restricted fusion to avoid backend complexity.

Fusion correctness requires affine map compatibility and no conflicting data dependencies.

```mermaid
graph LR
    Root["Root Operation"]
    
    subgraph "Producer Fusion"
        P1["Producer 1"]
        P2["Producer 2"]
        P3["Producer 3"]
    end
    
    subgraph "Consumer Fusion"
        C1["Consumer 1"]
        C2["Consumer 2"]
    end
    
    P1 --> Root
    P2 --> Root
    P3 --> Root
    Root --> C1
    Root --> C2
    
    Root -.-> DispatchRegion["flow.dispatch.region"]
    P1 -.-> DispatchRegion
    P2 -.-> DispatchRegion
    P3 -.-> DispatchRegion
    C1 -.-> DispatchRegion
    C2 -.-> DispatchRegion
```

Sources:  
[compiler/src/iree/compiler/DispatchCreation/FormDispatchRegions.cpp:739-774](),  
[compiler/src/iree/compiler/DispatchCreation/FormDispatchRegions.cpp:620-667]()

### Multi-Use Elementwise Fusion

Unlike traditional fusion which prefers single-use producers, IREE optionally enables fusing elementwise producers that have multiple uses. This is controlled by the `clFuseMultiUseProducers` flag:

- Beneficial when recomputing a cheap producer inside multiple dispatches is better than storing/loading its values.
- Careful checks prevent fusion when producers are expensive or resource-heavy.

Sources:  
[compiler/src/iree/compiler/DispatchCreation/FormDispatchRegions.cpp:1010-1040](),  
[compiler/src/iree/compiler/DispatchCreation/FormDispatchRegions.cpp:25-30]()

## Region Formation Utilities (`RegionOpUtils`)

This utility collection provides functions to create, modify, and extend dispatch regions:

| Function | Description |
|----------|-------------|
| `wrapOpInDispatchRegion` | Wraps a single operation inside a new `flow.dispatch.region`, cloning operands and inserting region arguments. |
| `clonePrecedingOpIntoDispatchRegion` | Clones a producer operation (outside the region) directly into the dispatch region to avoid operand passing overhead. |
| `movePrecedingOpsIntoDispatchRegion` | Moves a sequence of producer operations that feed the dispatch region's operands inside it, updating relevant values. |
| `moveFollowingOpIntoDispatchRegion` | Moves a consumer operation after the dispatch region inside the region body, extending the region results to include it. |

Workload and dynamic shapes are handled by reifying dynamic dimensions via `reifyDynamicResultDims` and related interfaces. If shapes are static, dimension queries get simplified to constants during canonicalization. For dynamic cases:

- When shapes can be reified, IR is generated inside the dispatch to dynamically determine sizes.
- When opaque, `tensor.dim` ops are inserted at the dispatch region boundary as operands.
  
This allows dispatch regions to handle dynamic-shaped tensor arguments safely and efficiently.

Sources:  
[compiler/src/iree/compiler/Dialect/Flow/Transforms/RegionOpUtils.cpp:592-621](),  
[compiler/src/iree/compiler/Dialect/Flow/Transforms/RegionOpUtils.cpp:200-240](),  
[compiler/src/iree/compiler/Dialect/Flow/Transforms/RegionOpUtils.cpp:77-108]()

## Dimension Collapsing Pass

The `CollapseDimensionsPass` aims to merge contiguous parallel iteration loops to reduce iteration dimensionality, simplifying subsequent tiling and fusion. It operates on Linalg and LinalgExt ops under the following key techniques:

- Identifies sequences of iteration dimensions across operand indexing maps that appear contiguously.
- Only collapses loops where all parallel or all reduction dimensions align accordingly and do not mix parallel/reduction types.
- Applies reassociation maps to *collapse* dimensions in tensors and corresponding extract_slice ops.
  
This collapsing improves efficiency and enables better fusion since smaller-rank operations are easier to handle.

Sources: [compiler/src/iree/compiler/DispatchCreation/CollapseDimensions.cpp:110-160]()

## Reshape Propagation and Bubble-Up of Expand Shapes

To maximize fusion opportunities, reshapes (e.g., `tensor.expand_shape`, `tensor.collapse_shape`) are propagated ("bubbled-up" or "sunk-down") across the program regions.

- This enables elementwise computations to be expressed in higher-dimensional spaces, increasing parallelism exposure.
- Mechanisms swap certain reshape operations with generic ops or fills to maintain correctness.
- Barriers (`compute_barrier.start/end`) are used to limit reshape propagation when necessary.

Sources: [compiler/src/iree/compiler/DispatchCreation/BubbleUpExpandShapes.cpp:40-140]()

## Fusion Heuristics and Configuration

User-tunable heuristics control the fusion strategies to balance between aggressive fusion and compilation cost. Key flags include:

| Flag | Purpose | Default |
|-------|---------|---------|
| `aggressiveFusion` | Enable more aggressive producer/consumer fusion patterns | false |
| `fuseMultiUseProducers` | Allow fusion of elementwise producers with multiple uses (recomputations) | true |
| `fusePadWithConsumers` | Fuse `tensor.pad` ops into Linalg consumers | false |

These are exposed as pass options for the `FormDispatchRegionsPass` and control the depth of fusion explored.

Sources: [compiler/src/iree/compiler/DispatchCreation/FormDispatchRegions.cpp:25-40]()

## Operation Cloning in Dispatch Regions

Not all operations are fused. Some are cloned into dispatch regions because:

- They are simple or cheap operations (e.g., arithmetic ops, small constants).
- They define shape or metadata needed inside the dispatch.
- Cloning avoids complex fusion or preserves correctness without increasing dispatch complexity.

The function `isClonableIntoDispatchOp` checks:

- Supported dialects: `arith`, `affine`, `tensor`, `linalg`, `util`.
- Size threshold on constants for inlining (default 256 bytes).
- Special allowance of tensor.empty and simple ops.

```mermaid
graph TD
    Op["Operation"]
    DialectCheck{{"Dialect Check"}}
    ConstantCheck{{"Constant Size Check"}}
    SpecialCases{{"Special Cases"}}
    
    Op --> DialectCheck
    DialectCheck -->|"Supported Dialect"| ConstantCheck
    DialectCheck -->|"Unsupported"| Reject["Don't Clone"]
    
    ConstantCheck -->|"Small Constants"| Clone["Clone into dispatch"]
    ConstantCheck -->|"Large Constants"| Reject
    ConstantCheck -->|"Non-constant"| SpecialCases
    
    SpecialCases -->|"tensor.empty, arith ops"| Clone
    SpecialCases -->|"Complex or Unknown ops"| Reject
```

Sources: [compiler/src/iree/compiler/Dialect/Flow/Transforms/RegionOpUtils.cpp:849-917]()

## Integration with Transform Dialect and Other Passes

- The *Flow* transform dialect extensions provide ops such as `RegionToWorkgroupsOp` which converts `flow.dispatch.region` ops to `flow.dispatch.workgroups`.
- The `ForallToFlowDispatchWorkgroupsOp` provides direct lowering from `scf.forall` loops to flow dispatch ops, which can bypass heuristic fusion when explicit control is needed.

Other preprocessing passes improve fusion:

- `FuseHorizontalContractionsPass`: combines multiple matmul ops sharing LHS operands into a single multi-result op to reduce memory traffic.
- `FormSplitReductionDispatchesPass`: splits large reductions into partial and final reductions to optimize GPU throughput.
- Reshape propagation and folding passes for handling `expand_shape` and `collapse_shape` ops.

Sources:  
[compiler/src/iree/compiler/Dialect/Flow/TransformExtensions/FlowExtensions.cpp:20-90](),  
[compiler/src/iree/compiler/DispatchCreation/Passes.td:145-171](),  
[compiler/src/iree/compiler/DispatchCreation/FormSplitReductionDispatches.cpp:200-220]()

---

This detailed understanding of dispatch region formation in IREE enables optimization of computation graphs by carefully fusing and arranging operations for execution efficiency on diverse hardware backends.

# Summary Diagram: Natural Language to Code Entities

```mermaid
graph TD
    NL_Fusion["Fusion Process (Natural Language)"]
    NL_DispatchRegion["Dispatch Region Formation"]
    NL_Heuristics["Fusion Heuristics & Configuration"]

    CE_FusionGroup["FusionGroup (class)"]
    CE_FusionTracker["FusionTracker (class)"]
    CE_FormDispatchPass["FormDispatchRegionsPass (pass)"]
    CE_RegionOpUtils["RegionOpUtils (functions)"]
    CE_CollapseDimsPass["CollapseDimensionsPass"]

    NL_Fusion --> CE_FusionGroup
    NL_Fusion --> CE_FusionTracker
    NL_DispatchRegion --> CE_FormDispatchPass
    NL_DispatchRegion --> CE_RegionOpUtils
    NL_DispatchRegion --> CE_CollapseDimsPass
    NL_Heuristics --> CE_FormDispatchPass

    CE_FormDispatchPass --> CE_FusionGroup
    CE_FormDispatchPass --> CE_FusionTracker
    CE_FormDispatchPass --> CE_RegionOpUtils

    NL_Fusion -- "guides fusion decisions" --> NL_Heuristics
```

# Summary Diagram: Data Flow & Function Relationships in Dispatch Region Formation

```mermaid
graph TD
    RootOp["Root Operation (Op)"]
    FusionGroupNode["FusionGroup"]
    FusionTrackerNode["FusionTracker"]

    isRootLikeOp["isRootLikeOp()"]
    isFusableProducer["isFusableWithProducer()"]
    isFusableConsumer["isFusableWithConsumer()"]

    wrapOp["wrapOpInDispatchRegion()"]
    cloneOp["clonePrecedingOpIntoDispatchRegion()"]
    movePreOps["movePrecedingOpsIntoDispatchRegion()"]
    moveFollowOps["moveFollowingOpIntoDispatchRegion()"]
    reifyDims["reifyDynamicResultDims()"]

    FormDispatchRegionsPass["FormDispatchRegionsPass"]

    RootOp -- identified by --> isRootLikeOp
    RootOp -- fused with producers --> isFusableProducer
    RootOp -- fused with consumers --> isFusableConsumer
    FormDispatchRegionsPass -- manages --> FusionTrackerNode
    FusionTrackerNode -- manages --> FusionGroupNode
    FusionGroupNode -- contains --> RootOp
    FusionGroupNode -- maintains --> AffineMaps
    FormDispatchRegionsPass -- calls --> wrapOp
    FormDispatchRegionsPass -- calls --> cloneOp
    FormDispatchRegionsPass -- calls --> movePreOps
    FormDispatchRegionsPass -- calls --> moveFollowOps
    FormDispatchRegionsPass -- calls --> reifyDims
```

---

## References

- FusionGroup and FusionTracker: [FormDispatchRegions.cpp:79-142, 277-316]()
- FormDispatchRegionsPass heuristics: [FormDispatchRegions.cpp:495-774]()
- RegionOperation utilities and dynamic shape handling: [RegionOpUtils.cpp:44-185, 592-621]()
- Collapse dimensions pass: [CollapseDimensions.cpp:50-140]()
- Preprocessing and fusion passes: [Passes.cpp:25-145](), [Passes.td:145-171]()

The combination of these components enables efficient dispatch region formation, fusion, and subsequent lowering in the IREE compiler backend.

---

# Page: LinalgExt Dialect Extensions

# LinalgExt Dialect Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/plugins/input/Torch/InputConversion/ConvertTMTensorToLinalgExt.cpp](compiler/plugins/input/Torch/InputConversion/ConvertTMTensorToLinalgExt.cpp)
- [compiler/plugins/input/Torch/InputConversion/test/attention.mlir](compiler/plugins/input/Torch/InputConversion/test/attention.mlir)
- [compiler/plugins/target/ROCM/test/config_ukernel_argmax_gfx942.mlir](compiler/plugins/target/ROCM/test/config_ukernel_argmax_gfx942.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_apply_derived_thread_config.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_apply_derived_thread_config.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/DerivedConfigUtils.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/DerivedConfigUtils.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/AggregatedOpInterfaceImpl.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/IR/AggregatedOpInterfaceImpl.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/BUILD.bazel](compiler/src/iree/compiler/Dialect/LinalgExt/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/CMakeLists.txt](compiler/src/iree/compiler/Dialect/LinalgExt/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtBase.td](compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtBase.td)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtDialect.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtDialect.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.h](compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.h)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td](compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtPureOps.td](compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtPureOps.td)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/TilingInterfaceImpl.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/IR/TilingInterfaceImpl.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/test/canonicalize.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/IR/test/canonicalize.mlir)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/test/decompose_aggregate_op.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/IR/test/decompose_aggregate_op.mlir)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/test/invalid.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/IR/test/invalid.mlir)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/test/roundtrip.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/IR/test/roundtrip.mlir)
- [compiler/src/iree/compiler/Dialect/LinalgExt/TransformExtensions/LinalgExtExtensionsOps.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/TransformExtensions/LinalgExtExtensionsOps.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/TransformExtensions/LinalgExtExtensionsOps.td](compiler/src/iree/compiler/Dialect/LinalgExt/TransformExtensions/LinalgExtExtensionsOps.td)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/BUILD.bazel](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/CMakeLists.txt](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/ConvertConv2DToWinograd.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/ConvertConv2DToWinograd.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/ConvertConvToIm2ColOp.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/ConvertConvToIm2ColOp.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/DecomposeAttention.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/DecomposeAttention.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/DecomposeIm2col.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/DecomposeIm2col.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/FoldUnitExtentDims.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/FoldUnitExtentDims.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/Passes.h](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/Passes.h)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/Passes.td](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/Passes.td)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/ReshapeFusion.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/ReshapeFusion.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/SplitReduction.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/SplitReduction.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/TileAttention.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/TileAttention.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/Transforms.h](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/Transforms.h)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/BUILD.bazel](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/CMakeLists.txt](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/conv2d_to_winograd.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/conv2d_to_winograd.mlir)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/conv_to_im2col.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/conv_to_im2col.mlir)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/convert_to_loops.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/convert_to_loops.mlir)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/decompose_im2col.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/decompose_im2col.mlir)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/decompose_quantization.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/decompose_quantization.mlir)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/fold_unit_dims.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/fold_unit_dims.mlir)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/reshape_fusion.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/reshape_fusion.mlir)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/tiling.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/tiling.mlir)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Utils/BUILD.bazel](compiler/src/iree/compiler/Dialect/LinalgExt/Utils/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Utils/CMakeLists.txt](compiler/src/iree/compiler/Dialect/LinalgExt/Utils/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Utils/MatchUtils.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Utils/MatchUtils.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Utils/MatchUtils.h](compiler/src/iree/compiler/Dialect/LinalgExt/Utils/MatchUtils.h)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Utils/Utils.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Utils/Utils.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Utils/Utils.h](compiler/src/iree/compiler/Dialect/LinalgExt/Utils/Utils.h)
- [compiler/src/iree/compiler/DispatchCreation/FoldUnitExtentDims.cpp](compiler/src/iree/compiler/DispatchCreation/FoldUnitExtentDims.cpp)
- [compiler/src/iree/compiler/DispatchCreation/SplitReduction.cpp](compiler/src/iree/compiler/DispatchCreation/SplitReduction.cpp)
- [compiler/src/iree/compiler/DispatchCreation/test/fold_unit_dims.mlir](compiler/src/iree/compiler/DispatchCreation/test/fold_unit_dims.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/split_reduction.mlir](compiler/src/iree/compiler/DispatchCreation/test/split_reduction.mlir)
- [tests/e2e/linalg_ext_ops/scatter.mlir](tests/e2e/linalg_ext_ops/scatter.mlir)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_cpu_llvm_sync_O0.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_cpu_llvm_sync_O0.json)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_cpu_llvm_sync_O2.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_cpu_llvm_sync_O2.json)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_cuda_O0.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_cuda_O0.json)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_hip_rdna3_O0.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_hip_rdna3_O0.json)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_hip_rdna3_O3.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_hip_rdna3_O3.json)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_hip_rdna4_O3.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_hip_rdna4_O3.json)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_vulkan_rdna3_O0.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_vulkan_rdna3_O0.json)

</details>



This document details the IREE LinalgExt dialect, which extends MLIR's core Linalg dialect by integrating specialized operations for complex machine learning computational patterns. The LinalgExt dialect enables expression of operations that are challenging to represent efficiently in standard Linalg or require specialized lowering strategies specific to IREE's compilation pipeline.

## Purpose and Scope

The LinalgExt dialect extends IREE's compiler IR by:

- **Introducing new operation classes** such as Scatter, Gather, Sort, FFT, Scan, TopK, and Attention variants.
- **Providing rich TilingInterface implementations** to enable advanced tiling and fusion during lowering.
- **Incorporating specialized transformation passes** such as Winograd convolution conversion, split reduction, reshape fusion, and folding unit-extent dimensions.
- **Serving as a semantic target for input dialect conversions** from StableHLO, Torch's TMTensor ops, and TOSA.

This page surveys the core LinalgExt operations, their tiling support, transformation passes, and input conversions, emphasizing data flow and implementation insights.

---

## 1. Core LinalgExt Operations

The dialect supports a variety of operations targeting data movement, reduction, and structured computations. All operations implement core MLIR interfaces — including `TilingInterface`, `DestinationStyleOpInterface`, `LinalgExtInterface`, and memory effects interfaces for proper integration in IREE's pipeline.

### 1.1 Data Movement Operations

#### Scatter and Gather

These ops extend Linalg for batched and sliced updates and reads using indices with optional masks.

```mermaid
graph TD
  IREELinalgExtScatterOp["IREELinalgExt_ScatterOp"]
  IREELinalgExtGatherOp["IREELinalgExt_GatherOp"] 
  
  IREELinalgExtScatterOp --> |"operands"| UpdatesTensor["updates (M-D tensor)"]
  IREELinalgExtScatterOp --> |"operands"| IndicesTensor["indices (N-D tensor)"]
  IREELinalgExtScatterOp --> |"operands"| MaskTensor["optional mask tensor"]
  IREELinalgExtScatterOp --> |"outputs"| OriginalTensor["original tensor (destination)"]
  
  IREELinalgExtGatherOp --> |"operands"| SourceTensor["source tensor (M-D)"]
  IREELinalgExtGatherOp --> |"operands"| IndicesTensor
  IREELinalgExtGatherOp --> |"outputs"| OutputTensor["output tensor"]

  IREELinalgExtScatterOp --> |"attribute"| DimensionMap["dimension_map attribute"]
  IREELinalgExtScatterOp --> |"attribute"| UniqueIndices["unique_indices attribute"]

  IREELinalgExtGatherOp --> |"attribute"| DimensionMap
```

- **Scatter (`IREELinalgExt_ScatterOp`)** takes `updates`, `indices`, an optional `mask`, and a destination `original` tensor to update slices inside `original`. The `dimension_map` attribute specifies how scatter indices correspond to dimensions in the original tensor. If `unique_indices` is false, scatter batch loops are marked reduction loops. Detailed verification and iteration domain utilities ensure shape correctness and semantics akin to TensorFlow's `tf.tensor_scatter_nd_update`. [compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td:47-115](), [compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.cpp:50-161]()

- **Gather (`IREELinalgExt_GatherOp`)** extracts batched slices from a source tensor according to indices, producing an output tensor. It implements similar attributes and behaviors inversely compared to scatter. [compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.cpp:168-185]()

#### Scatter Detailed Data Flow (Simplified):

- `updates` tensor contains slices to be scattered.
- `indices` tensor computes the offsets in `original`.
- If present, `mask` allows selective updates.
- The region defines how to combine updates with original values.

---

### 1.2 Computational and Reduction Operations

These include sorting, prefix scans, FFTs, and top-k selection.

```mermaid
graph TD
  SortOp["IREELinalgExt_SortOp"]
  TopkOp["IREELinalgExt_TopkOp"]
  ScanOp["IREELinalgExt_ScanOp"]
  FftOp["IREELinalgExt_FftOp"]
  
  SortOp --> |"custom comparator"| ComparatorRegion["Comparator Region"]
  SortOp --> |"dimension attribute"| SortDim["Dimension to sort"]
  
  TopkOp --> |"reduce dimension"| KSelection["Select top K elements"]
  TopkOp --> |"outputs"| ValuesAndIndices["Values + Indices tensors"]
  
  ScanOp --> |"dimension attribute"| ScanDim["Dimension"]
  ScanOp --> |"prefix/suffix"| ScanType["Inclusive/Exclusive"]
  
  FftOp --> |"operates on"| InnermostDim["Innermost dimension (power of 2 size)"]
  FftOp --> |"algorithm"| IterativeRadix2["Iterative Radix-2 FFT"]
```

- **Sort (`IREELinalgExt_SortOp`)** sorts along a given dimension using a supplied binary comparison region. Input and output tensors must have compatible shapes. [compiler/src/iree/compiler/Dialect/LinalgExt/IR/test/roundtrip.mlir:3-12]()

- **Topk (`IREELinalgExt_TopkOp`)** partially sorts a dimension, outputting the k largest values and corresponding indices. Reduction-aware splitting allows parallelism during lowering. [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/Passes.td:39-46]()

- **Scan (`IREELinalgExt_ScanOp`)** computes prefix or suffix scans of tensors, fundamental for cumulative operations.

- **FFT (`IREELinalgExt_FftOp`)** computes a 1D Fast Fourier Transform on the innermost dimension, implemented with an iterative radix-2 butterfly algorithm. [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/Passes.td:44-46]()

---

### 1.3 Attention Mechanisms

```mermaid
graph TD
  AttentionOp["IREELinalgExt_AttentionOp"]
  OnlineAttentionOp["IREELinalgExt_OnlineAttentionOp"]
  
  AttentionOp --> |"decompose into"| QKMatmul["Q @ K.T * scale"]
  AttentionOp --> |"decompose into"| Softmax["Softmax"]
  AttentionOp --> |"decompose into"| PVMatmul["P @ V"]
  
  OnlineAttentionOp --> |"track"| RunningMax["running_max (float)"]
  OnlineAttentionOp --> |"track"| RunningSum["running_sum (float)"]
  OnlineAttentionOp --> |"tiling support"| TiledSoftmax["Tile along softmax dimension"]
```

- **Attention (`IREELinalgExt_AttentionOp`)** implements scaled dot-product attention, leveraging the `AggregatedOpInterface` to decompose into standard Linalg ops for `QK^T`, softmax, and `PV` multiplications. This enables optimized lowering for common deep learning attention patterns. [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/Passes.td:115-118](), [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/DecomposeAttention.cpp:1-50]()

- **Online Attention (`IREELinalgExt_OnlineAttentionOp`)** variant maintains running max and sum values for the softmax reduction dimension, enabling tiled and incremental computation for performance. [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/Passes.td:126-129]()

---

## 2. TilingInterface Implementations

All LinalgExt ops implement MLIR's `TilingInterface` to support structured tiling and loop nest formation suitable for backend code generation. This integration enables IREE's intermediate representation to express tiled variants for performance and memory optimization.

### 2.1 Example: ScatterOp Tiling

- `ScatterOp::getLoopIteratorTypes()` returns a vector indicating parallel or reduction loops. If `unique_indices` is false, batch loops corresponding to indices are reductions; otherwise, they are parallel. [compiler/src/iree/compiler/Dialect/LinalgExt/IR/TilingInterfaceImpl.cpp:121-131]()

- `ScatterOp::getIterationDomain()` produces loop bounds from the shape of the `updates` tensor. [compiler/src/iree/compiler/Dialect/LinalgExt/IR/TilingInterfaceImpl.cpp:133-143]()

- `getTiledImplementation()` slices operand tensors (`updates`, `indices`, and `original`) according to provided tile offsets and sizes, forming a tiled operation instance. It handles optional masks by slicing correspondingly. [compiler/src/iree/compiler/Dialect/LinalgExt/IR/TilingInterfaceImpl.cpp:145-161]()

- Utility function `getScaledSizeAndOffset` clamps offsets and sizes scaled by given factors; used for complex image transform operations like Winograd kernels. [compiler/src/iree/compiler/Dialect/LinalgExt/IR/TilingInterfaceImpl.cpp:33-51]()

### 2.2 Tiling Workflow Mermaid Diagram

```mermaid
graph TD
  UserOp["LinalgExt Op"]
  Interface["TilingInterface Implementation"]
  TileSizes["Tile Sizes & Offsets"]
  SlicedOperands["Sliced Operands (updates, indices, ... )"]
  TiledOp["Tiled LinalgExt Operation"]

  UserOp --> Interface
  Interface --> TileSizes
  TileSizes --> SlicedOperands
  SlicedOperands --> TiledOp
```

The interface enables a generic elevator for tiling that uses static/dynamic shape handling and generates tiled loop bodies with appropriate operand slices.

---

## 3. Transformation Passes

The LinalgExt dialect is accompanied by multiple transformation passes enabling optimization and lowering to standard Linalg and loop ops.

| Pass Name                          | Purpose                                                                                      | Location                                  |
|----------------------------------|----------------------------------------------------------------------------------------------|-------------------------------------------|
| `iree-linalg-ext-to-loops`       | Converts LinalgExt ops into loops & standard Linalg ops for general lowering.                 | [Passes.td:12-15]()                       |
| `iree-linalg-ext-decompose-im2col` | Decomposes im2col ops into extract_slice + copy + insert_slice loop nests.                     | [Passes.td:65-73](), [decompose_im2col.mlir:7-16]() |
| `iree-linalg-ext-convert-conv2d-to-winograd` | Converts conv2D ops into Winograd domain ops for optimized convolution.                        | [Passes.td:103-113]()                     |
| `iree-linalg-ext-topk-split-reduction` | Parallelizes TopK using a reduction split (map-reduce style).                                | [Passes.td:39-51]()                       |
| `iree-linalg-ext-fold-unit-extent-dims` | Folds unit-extent dimensions with reshape or slice fusion for dimension simplification.     | [Passes.td:131-142]()                     |

### 3.1 Im2col Decomposition Example

The `DecomposeIm2colPass` transforms the specialized `im2col` operation (used in conv lowering) into nested structured loops involving `tensor.extract_slice` and `linalg.copy`. This replaces high-level semantics with explicit data movement and ensures compatibility with backend codegen.

```mermaid
graph LR
  InputTensor["Input Tensor (e.g. NCHW or NHWC)"]
  Im2colOp["iree_linalg_ext.im2col"]
  CoordMapping["Affine Delinearize Indexing"]
  InputSlice["Extract Slice (window)"]
  OutputTensor["Output Col Tensor (Batch x M x K)"]
  
  InputTensor --> Im2colOp
  Im2colOp --> CoordMapping
  CoordMapping --> InputSlice
  InputSlice --> OutputTensor
  InputSlice --> |"linalg.copy"| OutputTensor
```

This lowers the im2col operation to explicit slicing and copying, facilitating further lowering steps.

---

## 4. Input Dialect Conversions to LinalgExt

### 4.1 Torch TMTensor

The frontend conversion from Torch's `tm_tensor.attention` and `tm_tensor.scatter` maps these operations to LinalgExt's attention and scatter ops, leveraging their rich tiling and lowering infrastructure.

- Implemented in `ConvertTMTensorToLinalgExt.cpp`, which pattern matches Torch TMTensor ops and generates equivalent LinalgExt ops. [compiler/plugins/input/Torch/InputConversion/ConvertTMTensorToLinalgExt.cpp:1-50]()

### 4.2 StableHLO

StableHLO's scatter and gather ops are lowered to LinalgExt's `IREELinalgExt_ScatterOp` and `IREELinalgExt_GatherOp` respectively, providing compatibility and unified lowering that can leverage IREE's tiling and optimization framework.

### 4.3 TOSA

TOSA dialect operations that require advanced data movement or reduction semantics are canonically mapped to LinalgExt ops, allowing IREE to reuse the compiled lowering and transformations for these operations.

---

## Summary of Important Source References

| Topic                           | Source Files                                        |
|--------------------------------|----------------------------------------------------|
| ScatterOp and GatherOp          | `LinalgExtOps.td:47-115`, `LinalgExtOps.cpp:50-185` |
| Scatter Tiling Implementation  | `TilingInterfaceImpl.cpp:121-161`                  |
| Core Op Verification and Utils | `LinalgExtOps.cpp:1-176`                            |
| Transform Passes               | `Transforms/Passes.td`, `Transforms/DecomposeIm2col.cpp` |
| Attention Decomposition         | `Transforms/Passes.td:115-129`, `DecomposeAttention.cpp` |
| Torch Input Conversion          | `ConvertTMTensorToLinalgExt.cpp`                    |

---

This completes the documentation of the IREE LinalgExt dialect operations, their tiling interface implementations, key transformation passes, and the input conversion system supporting various frontends.

Sources:  
[compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td:47-115](),  
[compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.cpp:50-185](),  
[compiler/src/iree/compiler/Dialect/LinalgExt/IR/TilingInterfaceImpl.cpp:121-161](),  
[compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/Passes.td:12-142](),  
[compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/decompose_im2col.mlir:7-16](),  
[compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/DecomposeAttention.cpp:1-50](),  
[compiler/plugins/input/Torch/InputConversion/ConvertTMTensorToLinalgExt.cpp:1-50]()

---

# Page: Encoding Dialect and Tensor Layout

# Encoding Dialect and Tensor Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/EncodingUtils.cpp](compiler/src/iree/compiler/Codegen/Common/EncodingUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Common/EncodingUtils.h](compiler/src/iree/compiler/Codegen/Common/EncodingUtils.h)
- [compiler/src/iree/compiler/Codegen/Common/MaterializeEncoding.cpp](compiler/src/iree/compiler/Codegen/Common/MaterializeEncoding.cpp)
- [compiler/src/iree/compiler/Codegen/Common/MaterializeEncodingIntoNop.cpp](compiler/src/iree/compiler/Codegen/Common/MaterializeEncodingIntoNop.cpp)
- [compiler/src/iree/compiler/Codegen/Common/MaterializeEncodingPatterns.cpp](compiler/src/iree/compiler/Codegen/Common/MaterializeEncodingPatterns.cpp)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_into_padding.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_into_padding.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_riscv_inner_tiled.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_riscv_inner_tiled.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_x86_64.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_x86_64.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/IREECPUAttrs.cpp](compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/IREECPUAttrs.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/IREECPUAttrs.td](compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/IREECPUAttrs.td)
- [compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/IREECPUDialect.cpp](compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/IREECPUDialect.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/IREECPUEnums.td](compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/IREECPUEnums.td)
- [compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/IREECPUTypes.h](compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/IREECPUTypes.h)
- [compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/test/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/test/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/test/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/test/invalid.mlir](compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/test/invalid.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/test/iree_cpu_inner_tiled_ops.mlir](compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/test/iree_cpu_inner_tiled_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/test/lower_inner_tiled.mlir](compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/test/lower_inner_tiled.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/test/roundtrip.mlir](compiler/src/iree/compiler/Codegen/Dialect/CPU/IR/test/roundtrip.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/MMAUtils.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/MMAUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/MMAUtils.h](compiler/src/iree/compiler/Codegen/Dialect/Codegen/Utils/MMAUtils.h)
- [compiler/src/iree/compiler/Codegen/ExternalInterfaces/BUILD.bazel](compiler/src/iree/compiler/Codegen/ExternalInterfaces/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/ExternalInterfaces/CMakeLists.txt](compiler/src/iree/compiler/Codegen/ExternalInterfaces/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/ExternalInterfaces/CPUEncodingExternalModels.cpp](compiler/src/iree/compiler/Codegen/ExternalInterfaces/CPUEncodingExternalModels.cpp)
- [compiler/src/iree/compiler/Codegen/ExternalInterfaces/CodegenExternalModels.cpp](compiler/src/iree/compiler/Codegen/ExternalInterfaces/CodegenExternalModels.cpp)
- [compiler/src/iree/compiler/Codegen/ExternalInterfaces/CodegenExternalModels.h](compiler/src/iree/compiler/Codegen/ExternalInterfaces/CodegenExternalModels.h)
- [compiler/src/iree/compiler/Codegen/ExternalInterfaces/GPUEncodingExternalModels.cpp](compiler/src/iree/compiler/Codegen/ExternalInterfaces/GPUEncodingExternalModels.cpp)
- [compiler/src/iree/compiler/Codegen/ExternalInterfaces/Interfaces.cpp](compiler/src/iree/compiler/Codegen/ExternalInterfaces/Interfaces.cpp)
- [compiler/src/iree/compiler/Codegen/ExternalInterfaces/Utils.cpp](compiler/src/iree/compiler/Codegen/ExternalInterfaces/Utils.cpp)
- [compiler/src/iree/compiler/Codegen/ExternalInterfaces/Utils.h](compiler/src/iree/compiler/Codegen/ExternalInterfaces/Utils.h)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/BUILD.bazel](compiler/src/iree/compiler/Dialect/Encoding/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Encoding/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingAttrs.cpp](compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingAttrs.cpp)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingAttrs.td](compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingAttrs.td)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingDialect.cpp](compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingDialect.cpp)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingInterfaces.td](compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingInterfaces.td)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingTypes.cpp](compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingTypes.cpp)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingTypes.h](compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingTypes.h)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/test/invalid.mlir](compiler/src/iree/compiler/Dialect/Encoding/IR/test/invalid.mlir)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/test/roundtrip.mlir](compiler/src/iree/compiler/Dialect/Encoding/IR/test/roundtrip.mlir)
- [compiler/src/iree/compiler/Dialect/Encoding/IR/unittests/EncodingAttrTest.cpp](compiler/src/iree/compiler/Dialect/Encoding/IR/unittests/EncodingAttrTest.cpp)
- [compiler/src/iree/compiler/Dialect/Encoding/Utils/BUILD.bazel](compiler/src/iree/compiler/Dialect/Encoding/Utils/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Encoding/Utils/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Encoding/Utils/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Encoding/Utils/Utils.cpp](compiler/src/iree/compiler/Dialect/Encoding/Utils/Utils.cpp)
- [compiler/src/iree/compiler/Dialect/Encoding/Utils/Utils.h](compiler/src/iree/compiler/Dialect/Encoding/Utils/Utils.h)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/SpecializeEncodings.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/SpecializeEncodings.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/encode_host_tensors_encoding.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/encode_host_tensors_encoding.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/specialize_encodings.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/specialize_encodings.mlir)
- [compiler/src/iree/compiler/DispatchCreation/AnnotateDataTilingHints.cpp](compiler/src/iree/compiler/DispatchCreation/AnnotateDataTilingHints.cpp)
- [compiler/src/iree/compiler/DispatchCreation/FuseEncodingOpsIntoDispatchRegions.cpp](compiler/src/iree/compiler/DispatchCreation/FuseEncodingOpsIntoDispatchRegions.cpp)
- [compiler/src/iree/compiler/DispatchCreation/HoistEncodingOps.cpp](compiler/src/iree/compiler/DispatchCreation/HoistEncodingOps.cpp)
- [compiler/src/iree/compiler/DispatchCreation/PropagateEncodings.cpp](compiler/src/iree/compiler/DispatchCreation/PropagateEncodings.cpp)
- [compiler/src/iree/compiler/DispatchCreation/SetEncoding.cpp](compiler/src/iree/compiler/DispatchCreation/SetEncoding.cpp)
- [compiler/src/iree/compiler/DispatchCreation/test/annotate_data_tiling_hints.mlir](compiler/src/iree/compiler/DispatchCreation/test/annotate_data_tiling_hints.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/fuse_encoding_ops_into_dispatch_regions.mlir](compiler/src/iree/compiler/DispatchCreation/test/fuse_encoding_ops_into_dispatch_regions.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/hoist_encoding_ops.mlir](compiler/src/iree/compiler/DispatchCreation/test/hoist_encoding_ops.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/propagate_encodings.mlir](compiler/src/iree/compiler/DispatchCreation/test/propagate_encodings.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/set_encoding.mlir](compiler/src/iree/compiler/DispatchCreation/test/set_encoding.mlir)
- [compiler/src/iree/compiler/DispatchCreation/test/set_encoding_padding.mlir](compiler/src/iree/compiler/DispatchCreation/test/set_encoding_padding.mlir)
- [compiler/src/iree/compiler/ExternalInterfaces/EncodingExternalModels.cpp](compiler/src/iree/compiler/ExternalInterfaces/EncodingExternalModels.cpp)

</details>



The **Encoding Dialect** in IREE serves as an abstraction to represent and propagate data-tiling and tensor layout hints across the compiler pipeline, deferring lower-level physical layout transformations until target-specific code generation. This mechanism facilitates efficient handling of tensor data layouts tailored to hardware features such as CPU vector lengths or GPU matrix multiplication intrinsics.

## Overview and Data Flow

Encoding annotations originate at dispatch region formation and traverse through multiple compiler stages before culminating in concrete layout transformations at code generation.

1. **Hinting**: High-level operations (e.g., `linalg.matmul`, convolution) are analyzed and annotated with tile size/layout hints.
2. **Insertion**: The `SetEncodingPass` injects `iree_encoding.set_encoding` and `iree_encoding.unset_encoding` operations to capture data layout semantics in the IR [DispatchCreation/SetEncoding.cpp:76-123]().
3. **Specialization**: The `SpecializeEncodingsPass` refines these abstract encodings into finalized device-specific layouts based on the target backend (CPU/GPU) using external layout models [Stream/Transforms/SpecializeEncodings.cpp:67-93]().
4. **Materialization**: The Codegen stage lowers encoding attributes into concrete `linalg.pack` and `linalg.unpack` operations by the `MaterializeDeviceEncodingPass` [Codegen/Common/MaterializeEncodingPatterns.cpp:41-107]().

### Encoding Propagation Flow: Natural Language To Code Entities
```mermaid
graph TD
  subgraph "Dispatch Creation (Flow/Stream)"
    SetEncodingPass["SetEncodingPass\n(DispatchCreation/SetEncoding.cpp)"]
    InsertEncodingOps["> Inserts iree_encoding.set_encoding / unset_encoding ops"]
    PropagateEncodings["PropagateEncodings pass\n(DispatchCreation/PropagateEncodings.cpp)"]
  end

  subgraph "Stream Dialect Transformation"
    SpecializePass["SpecializeEncodingsPass\n(Stream/Transforms/SpecializeEncodings.cpp)"]
    LayoutResolverInterface["LayoutResolverAttr Interface\n(EncodingDialect)"]
    CPUExternalModels["CPUEncodingExternalModels\n(ExternalInterfaces/CPUEncodingExternalModels.cpp)"]
    GPUExternalModels["GPUEncodingExternalModels\n(ExternalInterfaces/GPUEncodingExternalModels.cpp)"]
    SerializeLayouts["Serialization to iree_encoding.layout attribute"]
  end

  subgraph "Codegen / HAL"
    MaterializePass["MaterializeDeviceEncodingPass\n(Codegen/Common/MaterializeEncodingPatterns.cpp)"]
    TypeConverter["MaterializeEncodingTypeConverter"]
    PackUnpackOps["linalg.pack / linalg.unpack ops"]
  end

  SetEncodingPass --> InsertEncodingOps
  PropagateEncodings --> InsertEncodingOps

  InsertEncodingOps -.-> SpecializePass
  SpecializePass --> LayoutResolverInterface
  LayoutResolverInterface --> CPUExternalModels
  LayoutResolverInterface --> GPUExternalModels
  SpecializePass --> SerializeLayouts

  SerializeLayouts -.-> MaterializePass
  MaterializePass --> TypeConverter
  TypeConverter --> PackUnpackOps
```
Sources: [DispatchCreation/SetEncoding.cpp](), [Stream/Transforms/SpecializeEncodings.cpp](), [Codegen/Common/MaterializeEncodingPatterns.cpp]()

---

## The Encoding Dialect

The `iree_encoding` dialect defines key attributes and operations that attach encoding metadata to tensor types, enabling layout transformations to be described symbolically and serialized.

### Key Attributes

- **`EncodingAttr`**: Identifies the operand index in the operation, the operation type (e.g., `matmul`, `conv`), the involved operand element types, and optionally the original element type before any bitpacking. It also binds the user indexing affine maps and iteration sizes that describe the logical to physical dimension remappings [Dialect/Encoding/IR/EncodingAttrs.td:114-177]().
  
- **`LayoutAttr`**: A container attribute referring to one or more serialized layouts. It ensures that all layouts implement the `SerializableAttr` interface. This array-based structure allows devices to represent multiple layouts or fallback strategies [Dialect/Encoding/IR/EncodingAttrs.td:50-81]().
  
- **`SerializableAttr`**: An interface for attributes that can be serialized to a flattened, backend-interpret-able format. Examples include `LayoutAttr` and `PackedStorageAttr` [Dialect/Encoding/IR/EncodingAttrs.td:50-108]().

### Key Operations

- **`SetEncodingOp`**: Converts a tensor from its canonical layout to one annotated with encoding metadata. This operation wraps the original tensor with a new type that holds the encoding attribute [DispatchCreation/SetEncoding.cpp:38-44]().
  
- **`UnsetEncodingOp`**: Converts an encoded tensor back to its standard layout form, typically at the outputs of dispatch regions [DispatchCreation/SetEncoding.cpp:46-59]().
  
These ops allow the compiler to maintain layout information explicitly in the IR for subsequent passes to act upon.

Sources: [Dialect/Encoding/IR/EncodingAttrs.td](), [DispatchCreation/SetEncoding.cpp]()

---

## Target-Specific Encoding External Models

Encoding external models provide hardware-specific implementations of the `LayoutResolverAttr` and related interfaces. These models enable the specialization of abstract encodings into concrete tilings and layout transformations.

### CPU Encoding Model

Implemented in `CPUEncodingExternalModels.cpp`, the CPU external models resolve layouts for LLVM-CPU and VMVX targets.

Key points:

- **Narrow-N to Narrow-M Transposition**: To simplify microkernel reuse and reduce the number of distinct kernel variants, "narrow" matrix dimensions (`N`) are often transposed to the `M` dimension. This leverages the symmetry in `linalg.mmt4d` lowering, which transposes RHS implicitly [Codegen/ExternalInterfaces/CPUEncodingExternalModels.cpp:16-38]().
  
- **Scalable Vector Extensions**: For AArch64 SVE and RISC-V V extension, vector lengths are queried from the target CPU features, and scalable tiling flags are set. This allows tile sizes to adapt to runtime-determined vector register widths [Codegen/ExternalInterfaces/CPUEncodingExternalModels.cpp:75-171]().

- **Tile Sizes and Layout Resolution**: Tile sizes at different levels (distribution, cache, vector, etc.) are extracted from lowering configurations stored in the target triple and CPU features [Codegen/ExternalInterfaces/CPUEncodingExternalModels.cpp:90-170]().

### GPU Encoding Model

Implemented in `GPUEncodingExternalModels.cpp`, the GPU external models implement layout resolution for HIP/ROCm, CUDA, and similar GPUs.

Key points:

- **Intrinsic MMA Attribute Selection**: The model chooses a suitable MMA intrinsic (`MMAAttr` or `ScaledMMAAttr`) from the target's Wavefront Group (Wgp) attributes based on operand element types. This implies selecting the right intrinsic that matches the matrix multiply semantics for the hardware [Codegen/ExternalInterfaces/GPUEncodingExternalModels.cpp:67-108]().

- **Data-Tiled MMA Layouts**: Advanced GPU kernels may use data tiling informed by the hardware resource constraints, such as VGPR space bits and maximum load instruction bits. The resolver computes unrolling factors for M, N, and K dimensions accordingly [Codegen/ExternalInterfaces/GPUEncodingExternalModels.cpp:110-180]().

- **Intrinsic and Layout Fallbacks**: If no suitable intrinsic or MMA layout can be found, the model falls back to identity layouts preserving the original encoding.

### SpecializeEncodings Pass and External Models

The `SpecializeEncodingsPass` queries these external models through the `LayoutResolverAttr` interface to convert abstract encoding attributes into concrete, serialized layouts for downstream codegen specialization.

### Specialization and Layout Resolution: Natural Language to Code Space
```mermaid
graph LR
  SpecializePass["SpecializeEncodingsPass\n(Stream/Transforms/SpecializeEncodings.cpp)"]

  CPUImpl["CPUEncodingExternalModels.cpp\nKey funcs:\n- getEncodingInfoFromConfig\n- transposeInPlace"]
  GPUImpl["GPUEncodingExternalModels.cpp\nKey funcs:\n- chooseIntrinsicMMAAttr\n- chooseDataTiledMMAAttr"]

  SpecializePass --> CPUImpl
  SpecializePass --> GPUImpl
```
Sources: [Codegen/ExternalInterfaces/CPUEncodingExternalModels.cpp](), [Codegen/ExternalInterfaces/GPUEncodingExternalModels.cpp](), [Stream/Transforms/SpecializeEncodings.cpp]()

---

## Materializing Encoding into Layout Transformations

At code generation time, `MaterializeDeviceEncodingPass` concretizes encoding attributes into physical layout transformations in the IR by lowering operations with encoded tensor types into standard operations plus layout-affecting intrinsics such as `linalg.pack` and `linalg.unpack`.

### MaterializeEncodingTypeConverter

`MaterializeEncodingTypeConverter` converts `RankedTensorType`s with encoding attributes into types with their concrete materialized layouts by interrogating the `LayoutMaterializerAttr`.

Main responsibilities:

- Retrieve **MaterializeEncodingInfo** for the tensor type, which includes:
  - **Inner Tile Positions and Sizes**: Positions of inner tiled dimensions and their sizes.
  - **Outer Dimension Permutations**: How outer dimensions are permuted physically.

- Compute packed and swizzled shape dimensions, supporting dynamic dimensions of DispatchTensorTypes [Codegen/Common/EncodingUtils.cpp:20-104]().

- Calculate offsets, sizes, and strides with respect to these layouts for tensor slices [Codegen/Common/EncodingUtils.cpp:90-104]().

### Conversion Patterns: From Encoding Ops to Pack/Unpack

The main lowering patterns supported:

- **`lowerSetEncodingOpToPackOp`**: Lowers `iree_encoding.set_encoding` to a `linalg.pack` operation that rearranges the source tensor into tiled layout, padded as necessary [Codegen/Common/MaterializeEncodingPatterns.cpp:41-75]().

- **`lowerUnsetEncodingToUnpackOp`**: Lowers `iree_encoding.unset_encoding` to a `linalg.unpack` operation, reconstructing the physical to logical layout mapping [Codegen/Common/MaterializeEncodingPatterns.cpp:77-107]().

- **`lowerOpWithEncoding`**: Converts tensor operations like `tensor.empty` with encoding into matching operations with the physical tiled shape [Codegen/Common/MaterializeEncodingPatterns.cpp:109-142]().

These patterns ensure that all layout transformations are explicit in the IR and can be optimized downstream.

Sources: [Codegen/Common/EncodingUtils.cpp](), [Codegen/Common/MaterializeEncodingPatterns.cpp]()

---

## Propagation of Data-Tiling Hints

Data-tiling hints encoded in Tensor layouts propagate through the compiler pipeline by a series of transformations and passes that maximize fusion and locality before final codegen lowering.

### Key Passes in Hint Propagation

| Pass Name                     | Role                                                                                                | Source File                          |
|-------------------------------|---------------------------------------------------------------------------------------------------|------------------------------------|
| `AnnotateDataTilingHints`      | Annotates `linalg` operations (e.g., matmul, conv) with initial tiling and layout hints.          | `DispatchCreation/AnnotateDataTilingHints.cpp`        |
| `PropagateEncodings`           | Moves `set_encoding` ops through elementwise computations to enable maximal fusion of tiled ops. | `DispatchCreation/PropagateEncodings.cpp`             |
| `FuseEncodingOpsIntoDispatchRegions` | Ensures layout transformations (`pack`/`unpack`) are fused into the dispatch regions with computation. | `DispatchCreation/FuseEncodingOpsIntoDispatchRegions.cpp` |
| `HoistEncodingOps`             | Hoists `set_encoding` operations outside loops when layout is constant to maximize reuse.         | `DispatchCreation/HoistEncodingOps.cpp`                |

### Storage Size Calculation and Padding

The `LayoutAttr` interface implements a crucial method to calculate the physical storage size in bytes:

- `LayoutAttr::calculateStorageSizeInBytes` computes the size needed for the tiled layout considering inner tile sizes and outer dimension permutations.

- For sub-byte types (e.g., i4), `PackedStorageAttr` calculates the packed storage size by accounting for packing multiple elements per byte [Dialect/Encoding/IR/EncodingAttrs.cpp:110-125](), [Dialect/Encoding/IR/EncodingAttrs.cpp:157-187]().

This is utilized during memory allocation phases such as the `stream.tensor.sizeof` operation to ensure correct buffer sizes for tiled and padded layouts.

Sources: [Dialect/Encoding/IR/EncodingAttrs.cpp](), [DispatchCreation/SetEncoding.cpp]()

---

# Summary

The Encoding dialect and its associated infrastructure form a critical substrate in IREE's data layout management:

- It abstracts logical data layout hints without immediate physical representation.

- External models specialize these hints per hardware backend considering CPU vector lengths or GPU matrix intrinsics.

- Materialization patterns convert these abstract hints into explicit IR transformations through packing/unpacking tensors.

- Propagation passes ensure maximal fusion and locality preserving efficient runtime execution.

This design enables IREE to generate performant code across diverse hardware platforms while maintaining a clean, extensible IR-level abstraction for data tiling and layout.

# References to Source Code

| Topic                                  | Source Location                                                     |
|---------------------------------------|-------------------------------------------------------------------|
| Encoding dialect attributes            | Dialect/Encoding/IR/EncodingAttrs.td:30-177                        |
| Encoding set/unset ops                 | DispatchCreation/SetEncoding.cpp:38-59                             |
| CPU Encoding External Models           | Codegen/ExternalInterfaces/CPUEncodingExternalModels.cpp:1-171    |
| GPU Encoding External Models           | Codegen/ExternalInterfaces/GPUEncodingExternalModels.cpp:1-180    |
| SpecializeEncodings Pass               | Stream/Transforms/SpecializeEncodings.cpp:34-93                    |
| MaterializeEncodingUtilities / Patterns| Codegen/Common/EncodingUtils.cpp:20-104, MaterializeEncodingPatterns.cpp:41-142 |
| EncodingAttrs storage size calculation | Dialect/Encoding/IR/EncodingAttrs.cpp:110-187                     |

# End of Section 4.5

---

# Page: Runtime and HAL

# Runtime and HAL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.h](compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.h)
- [compiler/src/iree/compiler/Dialect/Encoding/Utils/ElementPackingUtils.cpp](compiler/src/iree/compiler/Dialect/Encoding/Utils/ElementPackingUtils.cpp)
- [compiler/src/iree/compiler/Dialect/Encoding/Utils/ElementPackingUtils.h](compiler/src/iree/compiler/Dialect/Encoding/Utils/ElementPackingUtils.h)
- [runtime/src/iree/base/allocator.c](runtime/src/iree/base/allocator.c)
- [runtime/src/iree/base/allocator.h](runtime/src/iree/base/allocator.h)
- [runtime/src/iree/base/assert.h](runtime/src/iree/base/assert.h)
- [runtime/src/iree/base/string_view.c](runtime/src/iree/base/string_view.c)
- [runtime/src/iree/base/string_view.h](runtime/src/iree/base/string_view.h)
- [runtime/src/iree/base/string_view_test.cc](runtime/src/iree/base/string_view_test.cc)
- [runtime/src/iree/base/time.h](runtime/src/iree/base/time.h)
- [runtime/src/iree/hal/buffer_view.c](runtime/src/iree/hal/buffer_view.c)
- [runtime/src/iree/hal/buffer_view.h](runtime/src/iree/hal/buffer_view.h)
- [runtime/src/iree/hal/buffer_view_util.c](runtime/src/iree/hal/buffer_view_util.c)
- [runtime/src/iree/hal/buffer_view_util.h](runtime/src/iree/hal/buffer_view_util.h)
- [runtime/src/iree/hal/command_buffer.c](runtime/src/iree/hal/command_buffer.c)
- [runtime/src/iree/hal/command_buffer.h](runtime/src/iree/hal/command_buffer.h)
- [runtime/src/iree/hal/command_buffer_validation.c](runtime/src/iree/hal/command_buffer_validation.c)
- [runtime/src/iree/hal/command_buffer_validation.h](runtime/src/iree/hal/command_buffer_validation.h)
- [runtime/src/iree/hal/drivers/cuda/graph_command_buffer.c](runtime/src/iree/hal/drivers/cuda/graph_command_buffer.c)
- [runtime/src/iree/hal/drivers/cuda/stream_command_buffer.c](runtime/src/iree/hal/drivers/cuda/stream_command_buffer.c)
- [runtime/src/iree/hal/drivers/hip/graph_command_buffer.c](runtime/src/iree/hal/drivers/hip/graph_command_buffer.c)
- [runtime/src/iree/hal/drivers/hip/native_executable.c](runtime/src/iree/hal/drivers/hip/native_executable.c)
- [runtime/src/iree/hal/drivers/hip/native_executable.h](runtime/src/iree/hal/drivers/hip/native_executable.h)
- [runtime/src/iree/hal/drivers/hip/stream_command_buffer.c](runtime/src/iree/hal/drivers/hip/stream_command_buffer.c)
- [runtime/src/iree/hal/drivers/metal/direct_command_buffer.m](runtime/src/iree/hal/drivers/metal/direct_command_buffer.m)
- [runtime/src/iree/hal/local/inline_command_buffer.c](runtime/src/iree/hal/local/inline_command_buffer.c)
- [runtime/src/iree/hal/string_util.c](runtime/src/iree/hal/string_util.c)
- [runtime/src/iree/hal/string_util_test.cc](runtime/src/iree/hal/string_util_test.cc)
- [runtime/src/iree/hal/utils/deferred_command_buffer.c](runtime/src/iree/hal/utils/deferred_command_buffer.c)
- [runtime/src/iree/schemas/hip_executable_def.fbs](runtime/src/iree/schemas/hip_executable_def.fbs)
- [runtime/src/iree/tokenizer/regex/internal/lexer.c](runtime/src/iree/tokenizer/regex/internal/lexer.c)
- [tests/e2e/linalg_ext_ops/attention_i1_mask.mlir](tests/e2e/linalg_ext_ops/attention_i1_mask.mlir)
- [tests/e2e/subbyte_types/BUILD.bazel](tests/e2e/subbyte_types/BUILD.bazel)
- [tests/e2e/subbyte_types/CMakeLists.txt](tests/e2e/subbyte_types/CMakeLists.txt)
- [tests/e2e/subbyte_types/subbyte_types.mlir](tests/e2e/subbyte_types/subbyte_types.mlir)
- [tools/test/iree-run-module-inputs.mlir](tools/test/iree-run-module-inputs.mlir)
- [tools/testing/e2e/iree-e2e-matmul-test.cc](tools/testing/e2e/iree-e2e-matmul-test.cc)
- [tools/testing/e2e/test_utils.c](tools/testing/e2e/test_utils.c)
- [tools/testing/e2e/test_utils.h](tools/testing/e2e/test_utils.h)

</details>



The IREE runtime system is a modular infrastructure designed to execute compiled machine learning models efficiently across diverse hardware platforms. At its core is the **Hardware Abstraction Layer (HAL)**, which standardizes interfaces for device interaction such as memory management, command recording and submission, and synchronization mechanisms. Complementing the HAL is the **VM Execution Engine**, a lightweight virtual machine responsible for orchestrating program control flow, executing bytecode modules, and bridging to the HAL and other runtime components. The runtime also provides specialized **drivers** for various hardware backends, **utility libraries**, and bindings for seamless integration with C and Python environments.

## Hardware Abstraction Layer (HAL)

The HAL provides a unified API surface for interacting with heterogeneous hardware, abstracting underlying device and driver details while exposing core hardware concepts.

### Core HAL Entities

| Entity | Code Symbol | Role |
| ------ | ----------- | ---- |
| **Device** | `iree_hal_device_t` | Represents a logical hardware device instance, such as a GPU or CPU device [runtime/src/iree/hal/device.h:26-26](). |
| **Command Buffer** | `iree_hal_command_buffer_t` | Encapsulates recorded commands (memory transfers, dispatches, pipelines) that can be submitted asynchronously for execution [runtime/src/iree/hal/command_buffer.h:26-26](). |
| **Allocator** | `iree_hal_allocator_t` | Manages device-visible memory allocation, including buffer creation and properties control [runtime/src/iree/hal/allocator.h:20-20](). |
| **Semaphore** | `iree_hal_semaphore_t` | Timeline semaphores for host-device synchronization and inter-queue coordination [runtime/src/iree/hal/semaphore.h:21-21](). |

The HAL exposes interfaces allowing drivers to implement these entities while maintaining a consistent API to the rest of the runtime.

### HAL Driver Architecture

IREE's HAL supports multiple drivers that implement the HAL interface virtual tables, enabling seamless hardware support without affecting upper layers. The `iree_hal_device_vtable_t` interface specifies functions for device creation, command buffer management, synchronization primitives, and resource allocation [runtime/src/iree/hal/device.h:350-350]().

Supported HAL drivers include:

- **GPU Drivers:** Providing backends targeting NVIDIA GPUs (CUDA), AMD GPUs (HIP/ROCm), Vulkan-compatible devices, and Apple Metal.
- **Local Drivers:** Execution on CPUs with drivers such as `local-sync` that run work synchronously on the calling thread [runtime/src/iree/hal/drivers/local_sync/sync_device.c:33-80](), and `local-task` which leverages a multi-threaded task system for parallel CPU execution [runtime/src/iree/hal/drivers/local_task/task_device.c:33-93]().

Device creation interfaces abstract all hardware-specific setup and expose consistent device handles to upper layers. Each driver provides its implementations of command buffers (e.g., deferred or immediate execution models), allocators, and synchronization objects.

For detailed HAL driver architecture, including the interface `iree_hal_device_t`, driver registration, and implementations for CUDA, HIP, Vulkan, Metal, and local CPU drivers, see the child page [HAL Device Drivers](#5.1).

---

## AMDGPU HAL Driver

The AMDGPU HAL driver in IREE is a native, low-level driver tailored for AMD GPUs. It bypasses higher-level abstractions to reduce overhead by directly interacting with hardware-specific command buffers and synchronization.

Key features include:

- **Physical and Logical Device Abstractions:** Managing multiple devices and contexts explicitly.
- **AQL Command Buffer Encoding:** Encoding commands into AMD's Architected Queuing Language packets for submission.
- **Host Queue Dispatch & PM4 Command Buffers:** Leveraging AMD's command queue mechanisms and PM4 packet streams.
- **Custom Memory Allocator & Semaphores:** Managing device memory tailored for the AMDGPU platform.
- **Device-Side Binary Infrastructure:** Support for device-resident executable binaries specific to AMDGPU.

Refer to the child page [AMDGPU HAL Driver](#5.2) for comprehensive details on its abstractions, command encoding, and device management.

---

## VM Execution Engine

The IREE VM is a compact, efficient virtual machine designed for executing compiled bytecode modules produced by the IREE compiler. It manages control flow, supports multiple module formats, and integrates closely with the HAL.

### VM Architecture Overview

- **Bytecode Module Format:** Modules compiled from MLIR and other formats are converted into a compact bytecode format that the VM interprets.
- **Interpreter Loop:** The core execution is handled by an interpreter loop defined in `dispatch.c`, managing context, stacks, and instruction dispatch.
- **Module Management:** Supports native modules (e.g., HAL module for device access) and bytecode modules.
- **HAL Module Bindings:** The VM exposes a dedicated HAL module that translates VM calls into HAL C API invocations, enabling device interaction from bytecode.
- **Static Deployment Support:** Includes an EmitC path for static linking without dynamic loaders.

For an in-depth explanation of the VM bytecode format, interpreter mechanics, and module system, consult the child page [VM Execution Engine](#5.3).

---

## Python and C Runtime Bindings

IREE offers comprehensive runtime bindings for both C and Python to facilitate integration and interoperability.

- **C API:** The foundational interface used for embedding IREE runtime into other applications and languages.
- **Python Bindings:** Provide idiomatic Python wrappers over the HAL and VM interfaces via `hal.cc`, `vm.cc`, and the `iree.runtime` package, enabling easy model loading, device management, and invocation with array interoperability (e.g., NumPy).
- **Benchmark and Testing Helpers:** Utilities included for performance benchmarking and validation.
- **Compiler Python Bindings:** Allow interaction with the compiler frontends and backend APIs.

Detailed usage patterns, APIs, and examples are documented in the child page [Python and C Runtime Bindings](#5.4).

---

## Microkernels (UKernels)

Microkernels, or ukernels, are finely tuned, architecture-specific implementations of primitive operations critical to ML workloads, such as matrix multiplication and data packing/unpacking.

- **Tiling and Optimizations:** `mmt4d` implements tiled matrix multiplication optimized for different platforms.
- **Architecture Specific Implementations:** Including x86 AVX-512, AVX2, AArch64 dot-product, SME, i8mm, and RISC-V variants.
- **CPU Feature Detection:** Mechanisms to select optimal kernels based on runtime CPU features.
- **Stable ABI:** Exposes functionality via `exported_bits.h` to allow static linking and cross-module usage.
- **GPU Builtins:** Some GPU backend codegen paths emit calls to specialized ukernels for performance.

For full coverage of the ukernel library details and platform specialization, see the child page [Microkernels (UKernels)](#5.5).

---

## System Integration: Mapping Concepts to Code

### Runtime Execution Flow Diagram

The diagram below illustrates how high-level program execution is mapped down through the IREE VM and HAL layers to device execution.

```mermaid
graph TD
  subgraph "VM Execution Engine (VM Space)"
    VMInvoker["iree_vm_invoker_t"]
    BytecodeModule["iree_vm_module_t\n(Bytecode Module)"]
    HALModule["iree_hal_module_t"]
  end

  subgraph "HAL (Hardware Abstraction Layer)"
    Device["iree_hal_device_t"]
    CommandBuffer["iree_hal_command_buffer_t"]
    Queue["iree_hal_queue_t"]
  end

  subgraph "Hardware"
    Hardware["GPU / CPU Hardware"]
  end

  VMInvoker -->|calls| BytecodeModule
  BytecodeModule -->|imports| HALModule
  HALModule -->|dispatches to| Device
  Device -->|records commands to| CommandBuffer
  CommandBuffer -->|submits| Queue
  Queue -->|native API calls| Hardware

  style VMInvoker stroke-dasharray: 5 5
  style Hardware stroke-width: 4px
```

This flow shows the key runtime objects and their interactions during program execution. The VM interpreter invokes bytecode modules which interface with the HAL module. The HAL module translates VM calls into device-specific commands, which are recorded in command buffers and eventually submitted to hardware queues for execution.

**Sources:** [runtime/src/iree/hal/device.h](), [runtime/src/iree/hal/command_buffer.h](), [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td]().

---

### HAL Driver Interface Implementation

The figure below outlines how concrete HAL drivers implement the generic `iree_hal_device_t` interface, exemplified here by CUDA and HIP drivers.

```mermaid
classDiagram
    class iree_hal_device_t {
        <<Interface>>
        +vtable: iree_hal_device_vtable_t
    }

    class iree_hal_cuda_device_t {
        +cu_context: CUcontext
        +cu_device: CUdevice
        +dispatch_cu_stream: CUstream
        +cuda_symbols: iree_hal_cuda_dynamic_symbols_t
    }

    class iree_hal_hip_device_t {
        +hip_symbols: iree_hal_hip_dynamic_symbols_t
        +device_allocator: iree_hal_allocator_t
    }

    iree_hal_device_t <|-- iree_hal_cuda_device_t : implements
    iree_hal_device_t <|-- iree_hal_hip_device_t : implements
```

This demonstrates a polymorphic design where each HAL device driver provides concrete implementations of device operations, memory management, and command submission via a virtual table. The CUDA and HIP drivers integrate tightly with their respective vendor APIs while exposing uniform HAL device handles.

**Sources:** [runtime/src/iree/hal/drivers/cuda/cuda_device.c:42-110](), [runtime/src/iree/hal/drivers/hip/hip_device.c:55-116]().

---

## Summary

This page provides a high-level overview of the IREE runtime and HAL subsystem, which form the foundation for hardware-agnostic execution of compiled ML models. The HAL offers a unified abstraction over device capabilities implemented by various drivers, the VM execution engine interprets compiled bytecode and dispatches work, and runtime bindings enable easy integration in applications. For the technical deep dives into each component and driver implementation, see the corresponding child pages:

- [HAL Device Drivers](#5.1)
- [AMDGPU HAL Driver](#5.2)
- [VM Execution Engine](#5.3)
- [Python and C Runtime Bindings](#5.4)
- [Microkernels (UKernels)](#5.5)

**Sources:**  
[runtime/src/iree/hal/command_buffer.h](), [runtime/src/iree/hal/command_buffer.c](), [runtime/src/iree/hal/command_buffer_validation.c](), [runtime/src/iree/hal/drivers/hip/native_executable.c](), [runtime/src/iree/hal/drivers/cuda/stream_command_buffer.c](), [runtime/src/iree/hal/drivers/cuda/graph_command_buffer.c](), [runtime/src/iree/hal/drivers/hip/stream_command_buffer.c](), [runtime/src/iree/hal/drivers/metal/direct_command_buffer.m](), [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td](), [runtime/src/iree/hal/device.h]()

---

# Page: HAL Device Drivers

# HAL Device Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/sanitizer/lsan_suppressions_vulkan.txt](build_tools/sanitizer/lsan_suppressions_vulkan.txt)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.h](compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.h)
- [docs/website/docs/developers/vulkan-environment-setup.md](docs/website/docs/developers/vulkan-environment-setup.md)
- [runtime/src/iree/hal/allocator.c](runtime/src/iree/hal/allocator.c)
- [runtime/src/iree/hal/allocator.h](runtime/src/iree/hal/allocator.h)
- [runtime/src/iree/hal/allocator_heap.c](runtime/src/iree/hal/allocator_heap.c)
- [runtime/src/iree/hal/buffer.c](runtime/src/iree/hal/buffer.c)
- [runtime/src/iree/hal/buffer.h](runtime/src/iree/hal/buffer.h)
- [runtime/src/iree/hal/command_buffer.c](runtime/src/iree/hal/command_buffer.c)
- [runtime/src/iree/hal/command_buffer.h](runtime/src/iree/hal/command_buffer.h)
- [runtime/src/iree/hal/command_buffer_validation.c](runtime/src/iree/hal/command_buffer_validation.c)
- [runtime/src/iree/hal/command_buffer_validation.h](runtime/src/iree/hal/command_buffer_validation.h)
- [runtime/src/iree/hal/cts/buffer/allocator_test.cc](runtime/src/iree/hal/cts/buffer/allocator_test.cc)
- [runtime/src/iree/hal/device.c](runtime/src/iree/hal/device.c)
- [runtime/src/iree/hal/device.h](runtime/src/iree/hal/device.h)
- [runtime/src/iree/hal/drivers/cuda/BUILD.bazel](runtime/src/iree/hal/drivers/cuda/BUILD.bazel)
- [runtime/src/iree/hal/drivers/cuda/CMakeLists.txt](runtime/src/iree/hal/drivers/cuda/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/cuda/api.h](runtime/src/iree/hal/drivers/cuda/api.h)
- [runtime/src/iree/hal/drivers/cuda/cuda_allocator.c](runtime/src/iree/hal/drivers/cuda/cuda_allocator.c)
- [runtime/src/iree/hal/drivers/cuda/cuda_allocator.h](runtime/src/iree/hal/drivers/cuda/cuda_allocator.h)
- [runtime/src/iree/hal/drivers/cuda/cuda_buffer.c](runtime/src/iree/hal/drivers/cuda/cuda_buffer.c)
- [runtime/src/iree/hal/drivers/cuda/cuda_buffer.h](runtime/src/iree/hal/drivers/cuda/cuda_buffer.h)
- [runtime/src/iree/hal/drivers/cuda/cuda_device.c](runtime/src/iree/hal/drivers/cuda/cuda_device.c)
- [runtime/src/iree/hal/drivers/cuda/cuda_driver.c](runtime/src/iree/hal/drivers/cuda/cuda_driver.c)
- [runtime/src/iree/hal/drivers/cuda/cuda_headers.h](runtime/src/iree/hal/drivers/cuda/cuda_headers.h)
- [runtime/src/iree/hal/drivers/cuda/dynamic_symbols_test.cc](runtime/src/iree/hal/drivers/cuda/dynamic_symbols_test.cc)
- [runtime/src/iree/hal/drivers/cuda/event_semaphore.c](runtime/src/iree/hal/drivers/cuda/event_semaphore.c)
- [runtime/src/iree/hal/drivers/cuda/event_semaphore.h](runtime/src/iree/hal/drivers/cuda/event_semaphore.h)
- [runtime/src/iree/hal/drivers/cuda/graph_command_buffer.c](runtime/src/iree/hal/drivers/cuda/graph_command_buffer.c)
- [runtime/src/iree/hal/drivers/cuda/memory_pools.c](runtime/src/iree/hal/drivers/cuda/memory_pools.c)
- [runtime/src/iree/hal/drivers/cuda/memory_pools.h](runtime/src/iree/hal/drivers/cuda/memory_pools.h)
- [runtime/src/iree/hal/drivers/cuda/nccl_channel.c](runtime/src/iree/hal/drivers/cuda/nccl_channel.c)
- [runtime/src/iree/hal/drivers/cuda/nccl_channel.h](runtime/src/iree/hal/drivers/cuda/nccl_channel.h)
- [runtime/src/iree/hal/drivers/cuda/registration/driver_module.c](runtime/src/iree/hal/drivers/cuda/registration/driver_module.c)
- [runtime/src/iree/hal/drivers/cuda/stream_command_buffer.c](runtime/src/iree/hal/drivers/cuda/stream_command_buffer.c)
- [runtime/src/iree/hal/drivers/hip/BUILD.bazel](runtime/src/iree/hal/drivers/hip/BUILD.bazel)
- [runtime/src/iree/hal/drivers/hip/CMakeLists.txt](runtime/src/iree/hal/drivers/hip/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/hip/dynamic_symbol_tables.h](runtime/src/iree/hal/drivers/hip/dynamic_symbol_tables.h)
- [runtime/src/iree/hal/drivers/hip/event_pool.c](runtime/src/iree/hal/drivers/hip/event_pool.c)
- [runtime/src/iree/hal/drivers/hip/event_pool.h](runtime/src/iree/hal/drivers/hip/event_pool.h)
- [runtime/src/iree/hal/drivers/hip/event_semaphore.c](runtime/src/iree/hal/drivers/hip/event_semaphore.c)
- [runtime/src/iree/hal/drivers/hip/event_semaphore.h](runtime/src/iree/hal/drivers/hip/event_semaphore.h)
- [runtime/src/iree/hal/drivers/hip/graph_command_buffer.c](runtime/src/iree/hal/drivers/hip/graph_command_buffer.c)
- [runtime/src/iree/hal/drivers/hip/graph_command_buffer_test.cc](runtime/src/iree/hal/drivers/hip/graph_command_buffer_test.cc)
- [runtime/src/iree/hal/drivers/hip/hip_allocator.c](runtime/src/iree/hal/drivers/hip/hip_allocator.c)
- [runtime/src/iree/hal/drivers/hip/hip_allocator.h](runtime/src/iree/hal/drivers/hip/hip_allocator.h)
- [runtime/src/iree/hal/drivers/hip/hip_allocator_test.cc](runtime/src/iree/hal/drivers/hip/hip_allocator_test.cc)
- [runtime/src/iree/hal/drivers/hip/hip_buffer.c](runtime/src/iree/hal/drivers/hip/hip_buffer.c)
- [runtime/src/iree/hal/drivers/hip/hip_buffer.h](runtime/src/iree/hal/drivers/hip/hip_buffer.h)
- [runtime/src/iree/hal/drivers/hip/hip_device.c](runtime/src/iree/hal/drivers/hip/hip_device.c)
- [runtime/src/iree/hal/drivers/hip/memory_pools.c](runtime/src/iree/hal/drivers/hip/memory_pools.c)
- [runtime/src/iree/hal/drivers/hip/memory_pools.h](runtime/src/iree/hal/drivers/hip/memory_pools.h)
- [runtime/src/iree/hal/drivers/hip/native_executable.c](runtime/src/iree/hal/drivers/hip/native_executable.c)
- [runtime/src/iree/hal/drivers/hip/native_executable.h](runtime/src/iree/hal/drivers/hip/native_executable.h)
- [runtime/src/iree/hal/drivers/hip/stream_command_buffer.c](runtime/src/iree/hal/drivers/hip/stream_command_buffer.c)
- [runtime/src/iree/hal/drivers/local_sync/sync_device.c](runtime/src/iree/hal/drivers/local_sync/sync_device.c)
- [runtime/src/iree/hal/drivers/local_task/task_device.c](runtime/src/iree/hal/drivers/local_task/task_device.c)
- [runtime/src/iree/hal/drivers/metal/direct_command_buffer.m](runtime/src/iree/hal/drivers/metal/direct_command_buffer.m)
- [runtime/src/iree/hal/drivers/metal/metal_device.m](runtime/src/iree/hal/drivers/metal/metal_device.m)
- [runtime/src/iree/hal/drivers/null/api.h](runtime/src/iree/hal/drivers/null/api.h)
- [runtime/src/iree/hal/drivers/null/device.c](runtime/src/iree/hal/drivers/null/device.c)
- [runtime/src/iree/hal/drivers/null/driver.c](runtime/src/iree/hal/drivers/null/driver.c)
- [runtime/src/iree/hal/drivers/vulkan/BUILD.bazel](runtime/src/iree/hal/drivers/vulkan/BUILD.bazel)
- [runtime/src/iree/hal/drivers/vulkan/CMakeLists.txt](runtime/src/iree/hal/drivers/vulkan/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/vulkan/allocator.c](runtime/src/iree/hal/drivers/vulkan/allocator.c)
- [runtime/src/iree/hal/drivers/vulkan/allocator.h](runtime/src/iree/hal/drivers/vulkan/allocator.h)
- [runtime/src/iree/hal/drivers/vulkan/api.c](runtime/src/iree/hal/drivers/vulkan/api.c)
- [runtime/src/iree/hal/drivers/vulkan/api.h](runtime/src/iree/hal/drivers/vulkan/api.h)
- [runtime/src/iree/hal/drivers/vulkan/api_test.cc](runtime/src/iree/hal/drivers/vulkan/api_test.cc)
- [runtime/src/iree/hal/drivers/vulkan/buffer.c](runtime/src/iree/hal/drivers/vulkan/buffer.c)
- [runtime/src/iree/hal/drivers/vulkan/buffer.h](runtime/src/iree/hal/drivers/vulkan/buffer.h)
- [runtime/src/iree/hal/drivers/vulkan/command_buffer.c](runtime/src/iree/hal/drivers/vulkan/command_buffer.c)
- [runtime/src/iree/hal/drivers/vulkan/command_buffer.h](runtime/src/iree/hal/drivers/vulkan/command_buffer.h)
- [runtime/src/iree/hal/drivers/vulkan/cts/BUILD.bazel](runtime/src/iree/hal/drivers/vulkan/cts/BUILD.bazel)
- [runtime/src/iree/hal/drivers/vulkan/cts/CMakeLists.txt](runtime/src/iree/hal/drivers/vulkan/cts/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/vulkan/cts/allocator_guardrail_test.cc](runtime/src/iree/hal/drivers/vulkan/cts/allocator_guardrail_test.cc)
- [runtime/src/iree/hal/drivers/vulkan/cts/backends.cc](runtime/src/iree/hal/drivers/vulkan/cts/backends.cc)
- [runtime/src/iree/hal/drivers/vulkan/cts/bda_backends.cc](runtime/src/iree/hal/drivers/vulkan/cts/bda_backends.cc)
- [runtime/src/iree/hal/drivers/vulkan/cts/bda_dispatch_validation_test.cc](runtime/src/iree/hal/drivers/vulkan/cts/bda_dispatch_validation_test.cc)
- [runtime/src/iree/hal/drivers/vulkan/cts/bda_raw_spirv_test.cc](runtime/src/iree/hal/drivers/vulkan/cts/bda_raw_spirv_test.cc)
- [runtime/src/iree/hal/drivers/vulkan/cts/profiling_test.cc](runtime/src/iree/hal/drivers/vulkan/cts/profiling_test.cc)
- [runtime/src/iree/hal/drivers/vulkan/cts/queue_descriptor_cache_test.cc](runtime/src/iree/hal/drivers/vulkan/cts/queue_descriptor_cache_test.cc)
- [runtime/src/iree/hal/drivers/vulkan/device_options.c](runtime/src/iree/hal/drivers/vulkan/device_options.c)
- [runtime/src/iree/hal/drivers/vulkan/device_options.h](runtime/src/iree/hal/drivers/vulkan/device_options.h)
- [runtime/src/iree/hal/drivers/vulkan/device_options_test.cc](runtime/src/iree/hal/drivers/vulkan/device_options_test.cc)
- [runtime/src/iree/hal/drivers/vulkan/device_plan.c](runtime/src/iree/hal/drivers/vulkan/device_plan.c)
- [runtime/src/iree/hal/drivers/vulkan/device_plan.h](runtime/src/iree/hal/drivers/vulkan/device_plan.h)
- [runtime/src/iree/hal/drivers/vulkan/device_plan_test.cc](runtime/src/iree/hal/drivers/vulkan/device_plan_test.cc)
- [runtime/src/iree/hal/drivers/vulkan/driver.c](runtime/src/iree/hal/drivers/vulkan/driver.c)
- [runtime/src/iree/hal/drivers/vulkan/executable.c](runtime/src/iree/hal/drivers/vulkan/executable.c)
- [runtime/src/iree/hal/drivers/vulkan/executable.h](runtime/src/iree/hal/drivers/vulkan/executable.h)
- [runtime/src/iree/hal/drivers/vulkan/executable_cache.c](runtime/src/iree/hal/drivers/vulkan/executable_cache.c)
- [runtime/src/iree/hal/drivers/vulkan/executable_cache.h](runtime/src/iree/hal/drivers/vulkan/executable_cache.h)
- [runtime/src/iree/hal/drivers/vulkan/logical_device.c](runtime/src/iree/hal/drivers/vulkan/logical_device.c)
- [runtime/src/iree/hal/drivers/vulkan/physical_device.c](runtime/src/iree/hal/drivers/vulkan/physical_device.c)
- [runtime/src/iree/hal/drivers/vulkan/physical_device.h](runtime/src/iree/hal/drivers/vulkan/physical_device.h)
- [runtime/src/iree/hal/drivers/vulkan/queue.c](runtime/src/iree/hal/drivers/vulkan/queue.c)
- [runtime/src/iree/hal/drivers/vulkan/queue.h](runtime/src/iree/hal/drivers/vulkan/queue.h)
- [runtime/src/iree/hal/drivers/vulkan/registration/driver_module.c](runtime/src/iree/hal/drivers/vulkan/registration/driver_module.c)
- [runtime/src/iree/hal/drivers/vulkan/slab_provider.c](runtime/src/iree/hal/drivers/vulkan/slab_provider.c)
- [runtime/src/iree/hal/drivers/vulkan/slab_provider.h](runtime/src/iree/hal/drivers/vulkan/slab_provider.h)
- [runtime/src/iree/hal/drivers/vulkan/sparse_buffer.c](runtime/src/iree/hal/drivers/vulkan/sparse_buffer.c)
- [runtime/src/iree/hal/drivers/vulkan/sparse_buffer.h](runtime/src/iree/hal/drivers/vulkan/sparse_buffer.h)
- [runtime/src/iree/hal/drivers/vulkan/spirv.c](runtime/src/iree/hal/drivers/vulkan/spirv.c)
- [runtime/src/iree/hal/drivers/vulkan/spirv.h](runtime/src/iree/hal/drivers/vulkan/spirv.h)
- [runtime/src/iree/hal/drivers/vulkan/spirv_test.cc](runtime/src/iree/hal/drivers/vulkan/spirv_test.cc)
- [runtime/src/iree/hal/drivers/vulkan/util/BUILD.bazel](runtime/src/iree/hal/drivers/vulkan/util/BUILD.bazel)
- [runtime/src/iree/hal/drivers/vulkan/util/CMakeLists.txt](runtime/src/iree/hal/drivers/vulkan/util/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/vulkan/util/libvulkan.c](runtime/src/iree/hal/drivers/vulkan/util/libvulkan.c)
- [runtime/src/iree/hal/drivers/vulkan/util/libvulkan.h](runtime/src/iree/hal/drivers/vulkan/util/libvulkan.h)
- [runtime/src/iree/hal/drivers/vulkan/util/libvulkan_tables.h](runtime/src/iree/hal/drivers/vulkan/util/libvulkan_tables.h)
- [runtime/src/iree/hal/local/inline_command_buffer.c](runtime/src/iree/hal/local/inline_command_buffer.c)
- [runtime/src/iree/hal/utils/BUILD.bazel](runtime/src/iree/hal/utils/BUILD.bazel)
- [runtime/src/iree/hal/utils/CMakeLists.txt](runtime/src/iree/hal/utils/CMakeLists.txt)
- [runtime/src/iree/hal/utils/deferred_command_buffer.c](runtime/src/iree/hal/utils/deferred_command_buffer.c)
- [runtime/src/iree/hal/utils/deferred_work_queue.c](runtime/src/iree/hal/utils/deferred_work_queue.c)
- [runtime/src/iree/hal/utils/deferred_work_queue.h](runtime/src/iree/hal/utils/deferred_work_queue.h)
- [runtime/src/iree/schemas/hip_executable_def.fbs](runtime/src/iree/schemas/hip_executable_def.fbs)
- [runtime/src/iree/schemas/vulkan_executable_def.fbs](runtime/src/iree/schemas/vulkan_executable_def.fbs)
- [tests/e2e/stablehlo_ops/dot_general.mlir](tests/e2e/stablehlo_ops/dot_general.mlir)
- [tools/test/iree-run-module-multi.mlir](tools/test/iree-run-module-multi.mlir)

</details>



The IREE Hardware Abstraction Layer (HAL) provides a uniform, extensible interface for interacting with a wide variety of hardware backends. HAL abstracts low-level device concepts such as memory management, command buffer recording, queue submission, synchronization primitives, and executables—enabling portable runtime execution across GPUs, CPUs, and other accelerators.

This page documents the HAL driver architecture centered on the core `iree_hal_device_t` interface, the registration and lifecycle of drivers, and the details of the concrete device driver implementations shipped with IREE. It also covers crucial runtime operations like device creation, command buffer submission, semaphores, and allocators.

---

## HAL Driver Architecture

The HAL driver architecture is designed around abstract interfaces capturing core concepts:

- **Device** (`iree_hal_device_t`): Logical device representing a hardware accelerator. It exposes methods for resource creation and work submission.
- **Allocator** (`iree_hal_allocator_t`): Memory allocator isolating device-visible memory management.
- **Command Buffer** (`iree_hal_command_buffer_t`): Buffer recording commands (dispatches, copies) to execute on the device.
- **Queue and Submission**: Queues schedule command buffers for execution and synchronize via semaphores.

### `iree_hal_device_t` Interface

The central abstraction for HAL drivers is the `iree_hal_device_t` struct, defined in `runtime/src/iree/hal/device.h`. This struct forms the handle for device access and includes a vtable (function pointer table) enabling polymorphic behavior per driver.

Key interface methods include:

- `device->create_command_buffer(...)`: Creates command buffers to record work.
- `device->query_statistics()`: Retrieve device-specific statistics.
- `device->allocator()`: Returns the root memory allocator for the device.
- `device->queue_submit(...)`: Submits command buffers to hardware queues wrapped in HAL semaphores for synchronization.
- `device->create_semaphore(...)`: Creates synchronization semaphores usable across command buffers and host-device boundaries.

The device instance owns global device state such as:

- Device identifier string.
- Memory allocator instance.
- Device parameters and options.
- Support for features and capabilities.

The device interface also abstracts temporal ordering and causal synchronization for commands via epochs and fences.

### Driver Registration and Initialization

HAL drivers are registered in a central registry, enabling runtime enumeration and creation. The driver loader mechanism supports static registration (at compile time) and dynamic plugins (if enabled).  

Each driver provides:

- A factory function to create an `iree_hal_device_t` instance for a given physical or logical device.
- Registration details exposing the driver name and device enumeration logic.

This modular driver registration supports backend querying and fallback, helping decouple compile-time dependencies.

---

### Natural Language to Code Entity Mapping: Device and Driver Structure

```mermaid
graph LR
    subgraph "High-Level Components"
        LogicalDevice["Logical Device (concept)"]
        MemoryManager["Memory Allocation"]
        WorkSubmission["Command Submission"]
        Synchronization["Semaphore / Fence Synchronization"]
    end

    subgraph "Core HAL Interfaces"
        Device["iree_hal_device_t"]
        Allocator["iree_hal_allocator_t"]
        CommandBuffer["iree_hal_command_buffer_t"]
        Semaphore["iree_hal_semaphore_t"]
    end

    subgraph "Driver Implementations"
        VulkanDevice["iree_hal_vulkan_logical_device_t"]
        CudaDevice["iree_hal_cuda_device_t"]
        HipDevice["iree_hal_hip_device_t"]
        LocalSyncDevice["iree_hal_local_sync_device_t"]
        LocalTaskDevice["iree_hal_local_task_device_t"]
    end

    LogicalDevice --> Device
    MemoryManager --> Allocator
    WorkSubmission --> CommandBuffer
    Synchronization --> Semaphore

    Device --> Allocator
    Device --> CommandBuffer
    Device --> Semaphore

    Device --> VulkanDevice
    Device --> CudaDevice
    Device --> HipDevice
    Device --> LocalSyncDevice
    Device --> LocalTaskDevice
```

This mapping shows how the abstract device interface and its subordinate components associate with concrete driver implementations in the codebase.

Sources: [runtime/src/iree/hal/device.h:22-72](), [runtime/src/iree/hal/drivers/hip/hip_device.c:55-116](), [runtime/src/iree/hal/drivers/cuda/cuda_device.c:42-110](), [runtime/src/iree/hal/drivers/vulkan/logical_device.c:55-185](), [runtime/src/iree/hal/drivers/local_sync/sync_device.c:22-30](), [runtime/src/iree/hal/drivers/local_task/task_device.c:33-93]().

---

## Concrete Driver Implementations

IREE supports several backends embedded as HAL drivers. These implement `iree_hal_device_t` and related interfaces tailored to the backend's native APIs.

### HIP (ROCm) Driver

- Wraps the HIP runtime API for AMD GPUs.
- Manages device context, streams, memory pools, and command buffers.
- Supports two main command buffer types:
  - Stream-based command buffers that immediately dispatch kernels on HIP streams.
  - Graph-based command buffers for capturing and replaying dependency graphs.
- Usage of asynchronous proactor pools for host notifications and completion handling.
- Implements device allocators with optional memory pooling for efficiency.
- Supports synchronization via HIP events and semaphores.

Key internal struct: `iree_hal_hip_device_t` encapsulating dynamic symbols, device properties, allocator, and async machinery.  
Key files: `runtime/src/iree/hal/drivers/hip/hip_device.c` [55-116](), [123-168]().

### CUDA Driver

- Wraps the NVIDIA CUDA API.
- Manages CUcontext, CUstream, allocator, and event pools.
- Uses deferred work queues for submission to maintain FIFO ordering and synchronization.
- Supports device memory pools and tracking.
- Command buffers translate to CUDA stream kernel launches or CUDA graphs.
- Implements a tracing context to integrate stream tracing.

Key internal struct: `iree_hal_cuda_device_t`.  
Key files: `runtime/src/iree/hal/drivers/cuda/cuda_device.c` [42-110]().

### Vulkan Driver

- Translates HAL operations to Vulkan command buffers and queues.
- Manages logical device, Vulkan queues, command pools, and descriptor pools.
- Implements detailed handling of Vulkan synchronization primitives such as semaphores and fences.
- Supports features like timeline semaphores, buffer device addresses (BDA), and built-in compute pipelines.
- Includes native replay infrastructure for Vulkan command recording and submission.
- Provides allocator and executable cache implementations.
- Queue lanes and roles (compute/transfer/sparse binding) are tracked for effective submission.

Key internal struct: `iree_hal_vulkan_logical_device_t`.  
Key files: `runtime/src/iree/hal/drivers/vulkan/logical_device.c` [55-185](), `runtime/src/iree/hal/drivers/vulkan/queue.c` [1-182](), `runtime/src/iree/hal/drivers/vulkan/command_buffer.c` [1-190]().

### Metal Driver (Apple Platforms)

- Maps `iree_hal_device_t` commands to Metal's `MTLDevice` and `MTLCommandQueue`.
- Supports command buffer recording and submission through Metal APIs.
- Bridging between Metal and the IREE HAL memory and synchronization models.
- Source files not included in this excerpt, but key reference at `runtime/src/iree/hal/drivers/metal/metal_device.m`.

### Local Backends (CPU)

- **local-sync**: Executes commands on the host thread synchronously. Uses inline command buffers with no deferred dispatch.  
- **local-task**: Uses a task-based thread pool to run commands asynchronously with buffered command blocks for scheduling.

These backends provide CPU execution paths for workloads without GPU or accelerator dependency.  
Key files: `runtime/src/iree/hal/drivers/local_sync/sync_device.c`, `runtime/src/iree/hal/drivers/local_task/task_device.c`.

---

### Natural Language to Code Entity Mapping: Driver-Device-Command Flow (Vulkan as example)

```mermaid
graph TD
    Concept_Device["Logical Device"]
    Struct_LogicalDevice["iree_hal_vulkan_logical_device_t"]
    Concept_Queue["Command Queue"]
    Struct_Queue["iree_hal_vulkan_queue_t"]
    Concept_CommandBuffer["Command Buffer"]
    Struct_CommandBuffer["iree_hal_vulkan_command_buffer_t"]
    Func_Submit["queue_submit()"]
    Func_Record["command_buffer_record()"]
    Func_Execute["vulkan_queue_execute()"]

    Concept_Device --> Struct_LogicalDevice
    Concept_Queue --> Struct_Queue
    Concept_CommandBuffer --> Struct_CommandBuffer

    Struct_LogicalDevice --> Struct_Queue
    Struct_Queue --> Struct_CommandBuffer

    Struct_CommandBuffer --> Func_Record
    Struct_Queue --> Func_Execute
    Struct_LogicalDevice --> Func_Submit
    Func_Submit --> Func_Execute
```

This shows how the high-level concepts of logical device, queue, and command buffer connect to their concrete Vulkan structs and how submission/recording operations map to functions implemented in the driver.

Sources: [runtime/src/iree/hal/drivers/vulkan/queue.h:83-184](), [runtime/src/iree/hal/drivers/vulkan/command_buffer.c:135-178](), [runtime/src/iree/hal/drivers/vulkan/logical_device.c:55-185]().

---

## Device Creation and Driver Registration

Backend devices are created by invoking their respective driver factories. Registration is centralized to allow runtime enumeration of available drivers.

Example references:

- Drivers expose their creation functions returning an `iree_hal_device_t*` interface.
- The Vulkan driver creates `iree_hal_vulkan_logical_device_t` devices, setting up Vulkan instances and physical/logical devices with capability queries.
- CUDA and HIP devices create contexts and streams and initialize device allocators.

Registration involves associating supported driver names (such as "vulkan", "cuda", "hip") with factory routines.

---

## Command Buffer Submission and Synchronization

IREE uses a deferred submission model:

1. Applications build commands into command buffers.
2. Command buffers are submitted to device queues.
3. Submissions specify wait and signal semaphores for synchronization.
4. Device drivers translate HAL semaphores into native primitives (`VkSemaphore`, `CUevent`, `hipEvent_t`).
5. Command buffers are executed asynchronously on hardware queues.

This approach allows for efficient batching, pipelining, and synchronization across devices and queues.

### Example Submission Data Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Device as HAL Device
    participant Queue as Device Queue
    participant NativeAPI as Native Hardware API (CUDA/HIP/Vulkan)

    App->>Device: iree_hal_device_queue_execute(wait_semaphores, signal_semaphores, command_buffers)
    Device->>Queue: Enqueue Submission with wait_sem and cmds
    Queue->>NativeAPI: Wait for native events (mapped from wait_semaphores)
    Queue->>NativeAPI: Execute Commands (kernel dispatch, copies)
    Queue->>NativeAPI: Signal native events (for signal_semaphores)
    NativeAPI-->>Queue: Notify Completion
    Queue-->>Device: Submission Completed
    Device-->>App: Signal signal_semaphores on completion
```

This encapsulates the entire lifecycle from API call to hardware dispatch and eventual synchronization signalling.

Sources: [runtime/src/iree/hal/device.c:136-158](), [runtime/src/iree/hal/utils/deferred_work_queue.c:41-109](), [runtime/src/iree/hal/drivers/cuda/cuda_device.c:95-99](), [runtime/src/iree/hal/drivers/hip/hip_device.c:143-156]().

---

## Semaphores and Synchronization

HAL defines a unified semaphore interface to coordinate command execution order and resource dependencies across devices and queues.

- **Host-Signaled Semaphores**: Signaled by the host to trigger device work.
- **Device-Produced Semaphores**: Signaled by the device when work is complete.
- **Binary and Timeline Semaphores**: Drivers may expose timeline semaphores for fine-grained synchronization.

Concrete drivers implement them using their native mechanisms:

- Vulkan uses `VkSemaphore` and timeline semaphores if supported.
- CUDA/HIP use `CUevent` or HIP events mapped to HAL semaphores.
- Local backends use condition variables or host-side signaling primitives.

These are created, waited on, and signaled via the device interface.

---

## Allocators and Memory Management

HAL exposes memory allocators abstracting device-visible memory for buffers.

### Key Features

- Drivers implement `iree_hal_allocator_t` with allocations backed by device, host, or shared heaps.
- Memory pools are used to reduce overhead and fragmentation for frequent allocations.
- Memory properties distinguish device-local, host-visible, coherent, cached, or tiled allocations.

### Examples

- The HIP and CUDA drivers optionally use memory pools to cache and reuse allocations efficiently [runtime/src/iree/hal/drivers/hip/hip_allocator.c:48-75](), [runtime/src/iree/hal/drivers/cuda/cuda_allocator.c:71-84]().
- Vulkan allocator integrates with Vulkan device memory objects with careful management of heaps and sparse bindings [runtime/src/iree/hal/drivers/vulkan/allocator.c].

---

# Summary Table of Driver Implementations and Key Files

| Backend       | Primary Struct                 | Key Files                                                                 | Key Features                          |
|---------------|-------------------------------|---------------------------------------------------------------------------|-------------------------------------|
| HIP (ROCm)    | `iree_hal_hip_device_t`       | `runtime/src/iree/hal/drivers/hip/hip_device.c`                          | Stream and graph command buffers; memory pools; HIP events/streams |
| CUDA          | `iree_hal_cuda_device_t`      | `runtime/src/iree/hal/drivers/cuda/cuda_device.c`                        | Deferred work queue; CUDA graphs; event pools; memory pools         |
| Vulkan        | `iree_hal_vulkan_logical_device_t` | `runtime/src/iree/hal/drivers/vulkan/logical_device.c`, `queue.c`, `command_buffer.c` | Vulkan queues, command buffers, synchronization; BDA and pipelines |
| Metal         | `iree_hal_metal_device_t` (assumed) | `runtime/src/iree/hal/drivers/metal/metal_device.m`                      | Metal command queues and buffers                                    |
| Local Sync    | `iree_hal_local_sync_device_t`| `runtime/src/iree/hal/drivers/local_sync/sync_device.c`                  | Immediate synchronous dispatch                                     |
| Local Task    | `iree_hal_local_task_device_t`| `runtime/src/iree/hal/drivers/local_task/task_device.c`                  | Task-based thread pool dispatch                                   |

---

This detailed overview of IREE’s HAL device drivers provides insight into how the layered HAL abstractions map to native driver implementations, enabling the portable execution of compute workloads.

Sources:  
- [runtime/src/iree/hal/device.h:22-72](),  
- [runtime/src/iree/hal/device.c:22-158](),  
- [runtime/src/iree/hal/drivers/hip/hip_device.c:55-168](),  
- [runtime/src/iree/hal/drivers/cuda/cuda_device.c:42-161](),  
- [runtime/src/iree/hal/drivers/vulkan/logical_device.c:55-185](),  
- [runtime/src/iree/hal/drivers/vulkan/queue.c:1-182](),  
- [runtime/src/iree/hal/drivers/vulkan/command_buffer.c:1-190](),  
- [runtime/src/iree/hal/drivers/local_sync/sync_device.c:22-30](),  
- [runtime/src/iree/hal/drivers/local_task/task_device.c:33-93](),  
- [runtime/src/iree/hal/utils/deferred_work_queue.c:41-109]()

---

# Page: AMDGPU HAL Driver

# AMDGPU HAL Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/src/iree/hal/cts/queue/queue_dispatch_test.cc](runtime/src/iree/hal/cts/queue/queue_dispatch_test.cc)
- [runtime/src/iree/hal/drivers/amdgpu/BUILD.bazel](runtime/src/iree/hal/drivers/amdgpu/BUILD.bazel)
- [runtime/src/iree/hal/drivers/amdgpu/CMakeLists.txt](runtime/src/iree/hal/drivers/amdgpu/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/amdgpu/abi/command_buffer.h](runtime/src/iree/hal/drivers/amdgpu/abi/command_buffer.h)
- [runtime/src/iree/hal/drivers/amdgpu/allocator.c](runtime/src/iree/hal/drivers/amdgpu/allocator.c)
- [runtime/src/iree/hal/drivers/amdgpu/allocator.h](runtime/src/iree/hal/drivers/amdgpu/allocator.h)
- [runtime/src/iree/hal/drivers/amdgpu/allocator_test.cc](runtime/src/iree/hal/drivers/amdgpu/allocator_test.cc)
- [runtime/src/iree/hal/drivers/amdgpu/api.h](runtime/src/iree/hal/drivers/amdgpu/api.h)
- [runtime/src/iree/hal/drivers/amdgpu/aql_block_processor.c](runtime/src/iree/hal/drivers/amdgpu/aql_block_processor.c)
- [runtime/src/iree/hal/drivers/amdgpu/aql_block_processor.h](runtime/src/iree/hal/drivers/amdgpu/aql_block_processor.h)
- [runtime/src/iree/hal/drivers/amdgpu/aql_block_processor_profile.c](runtime/src/iree/hal/drivers/amdgpu/aql_block_processor_profile.c)
- [runtime/src/iree/hal/drivers/amdgpu/aql_block_processor_profile.h](runtime/src/iree/hal/drivers/amdgpu/aql_block_processor_profile.h)
- [runtime/src/iree/hal/drivers/amdgpu/aql_block_processor_test.cc](runtime/src/iree/hal/drivers/amdgpu/aql_block_processor_test.cc)
- [runtime/src/iree/hal/drivers/amdgpu/aql_block_processor_timestamp.c](runtime/src/iree/hal/drivers/amdgpu/aql_block_processor_timestamp.c)
- [runtime/src/iree/hal/drivers/amdgpu/aql_block_processor_timestamp.h](runtime/src/iree/hal/drivers/amdgpu/aql_block_processor_timestamp.h)
- [runtime/src/iree/hal/drivers/amdgpu/aql_block_processor_timestamp_test.cc](runtime/src/iree/hal/drivers/amdgpu/aql_block_processor_timestamp_test.cc)
- [runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer.c](runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer.c)
- [runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer.h](runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer.h)
- [runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer_test.cc](runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer_test.cc)
- [runtime/src/iree/hal/drivers/amdgpu/aql_prepublished_kernarg_storage.h](runtime/src/iree/hal/drivers/amdgpu/aql_prepublished_kernarg_storage.h)
- [runtime/src/iree/hal/drivers/amdgpu/aql_program_builder.c](runtime/src/iree/hal/drivers/amdgpu/aql_program_builder.c)
- [runtime/src/iree/hal/drivers/amdgpu/aql_program_builder.h](runtime/src/iree/hal/drivers/amdgpu/aql_program_builder.h)
- [runtime/src/iree/hal/drivers/amdgpu/aql_program_builder_test.cc](runtime/src/iree/hal/drivers/amdgpu/aql_program_builder_test.cc)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue.c](runtime/src/iree/hal/drivers/amdgpu/host_queue.c)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue.h](runtime/src/iree/hal/drivers/amdgpu/host_queue.h)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_blit.c](runtime/src/iree/hal/drivers/amdgpu/host_queue_blit.c)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer.c](runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer.c)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer.h](runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer.h)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_block.c](runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_block.c)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_block.h](runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_block.h)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_profile.c](runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_profile.c)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_profile.h](runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_profile.h)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_replay.c](runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_replay.c)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_replay.h](runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_replay.h)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_scratch.h](runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_scratch.h)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_test.cc](runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer_test.cc)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_dispatch.c](runtime/src/iree/hal/drivers/amdgpu/host_queue_dispatch.c)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_file.c](runtime/src/iree/hal/drivers/amdgpu/host_queue_file.c)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_pending.h](runtime/src/iree/hal/drivers/amdgpu/host_queue_pending.h)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_staging.c](runtime/src/iree/hal/drivers/amdgpu/host_queue_staging.c)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_submission.c](runtime/src/iree/hal/drivers/amdgpu/host_queue_submission.c)
- [runtime/src/iree/hal/drivers/amdgpu/host_queue_submission.h](runtime/src/iree/hal/drivers/amdgpu/host_queue_submission.h)
- [runtime/src/iree/hal/drivers/amdgpu/logical_device.c](runtime/src/iree/hal/drivers/amdgpu/logical_device.c)
- [runtime/src/iree/hal/drivers/amdgpu/physical_device.c](runtime/src/iree/hal/drivers/amdgpu/physical_device.c)
- [runtime/src/iree/hal/drivers/amdgpu/physical_device.h](runtime/src/iree/hal/drivers/amdgpu/physical_device.h)
- [runtime/src/iree/hal/drivers/amdgpu/physical_device_capabilities.c](runtime/src/iree/hal/drivers/amdgpu/physical_device_capabilities.c)
- [runtime/src/iree/hal/drivers/amdgpu/physical_device_capabilities.h](runtime/src/iree/hal/drivers/amdgpu/physical_device_capabilities.h)
- [runtime/src/iree/hal/drivers/amdgpu/physical_device_capabilities_test.cc](runtime/src/iree/hal/drivers/amdgpu/physical_device_capabilities_test.cc)
- [runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer.c](runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer.c)
- [runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer.h](runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer.h)
- [runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer_benchmark.cc](runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer_benchmark.cc)
- [runtime/src/iree/hal/drivers/amdgpu/registration/driver_module.c](runtime/src/iree/hal/drivers/amdgpu/registration/driver_module.c)
- [runtime/src/iree/hal/drivers/amdgpu/semaphore.h](runtime/src/iree/hal/drivers/amdgpu/semaphore.h)
- [runtime/src/iree/hal/drivers/amdgpu/system.c](runtime/src/iree/hal/drivers/amdgpu/system.c)
- [runtime/src/iree/hal/drivers/amdgpu/system.h](runtime/src/iree/hal/drivers/amdgpu/system.h)
- [runtime/src/iree/hal/drivers/amdgpu/util/BUILD.bazel](runtime/src/iree/hal/drivers/amdgpu/util/BUILD.bazel)
- [runtime/src/iree/hal/drivers/amdgpu/util/CMakeLists.txt](runtime/src/iree/hal/drivers/amdgpu/util/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/amdgpu/util/device_library.c](runtime/src/iree/hal/drivers/amdgpu/util/device_library.c)
- [runtime/src/iree/hal/drivers/amdgpu/util/device_library_target.c](runtime/src/iree/hal/drivers/amdgpu/util/device_library_target.c)
- [runtime/src/iree/hal/drivers/amdgpu/util/device_library_target.h](runtime/src/iree/hal/drivers/amdgpu/util/device_library_target.h)
- [runtime/src/iree/hal/drivers/amdgpu/util/device_library_target_test.cc](runtime/src/iree/hal/drivers/amdgpu/util/device_library_target_test.cc)
- [runtime/src/iree/hal/drivers/amdgpu/util/queue_benchmark.cc](runtime/src/iree/hal/drivers/amdgpu/util/queue_benchmark.cc)
- [runtime/src/iree/hal/topology.h](runtime/src/iree/hal/topology.h)

</details>



The AMDGPU HAL driver provides a native, high-performance runtime implementation for AMD GPUs. It interacts directly with the Heterogeneous System Architecture (HSA) user-mode runtime and Kernel Fusion Driver (KFD), bypassing heavier runtimes like ROCm/HIP where possible. The driver handles physical and logical device abstraction, command buffer encoding via AQL and PM4 packets, host queue dispatch, memory allocation, synchronization via semaphores, and device-side executable/binary infrastructure.

---

## Architecture Overview

The AMDGPU HAL driver consists of multiple layers and components working together to interface with AMD GPU hardware efficiently:

- **Physical Device (`iree_hal_amdgpu_physical_device_t`)**  
  Represents a single GPU agent discovered through the HSA runtime. It owns hardware resources such as memory pools, queues, and device capabilities. Physical devices handle the interaction with the GPU's low-level execution environment [runtime/src/iree/hal/drivers/amdgpu/physical_device.h:8-159]() and [runtime/src/iree/hal/drivers/amdgpu/physical_device.c:7-173]().

- **Logical Device (`iree_hal_amdgpu_logical_device_t`)**  
  Represents the logical abstraction exposed to applications, potentially aggregating multiple physical devices. It provides allocator interfaces, command buffer creation, and queue management [runtime/src/iree/hal/drivers/amdgpu/logical_device.c:40-80]() and [runtime/src/iree/hal/drivers/amdgpu/logical_device.c:81-144]().

- **Host Queue (`iree_hal_amdgpu_host_queue_t`)**  
  Manages asynchronous command submission, synchronization, and completion events. The host queue abstracts the AMDGPU AQL ring submission mechanism and integrates GPU completion signals with the IREE runtime's asynchronous execution framework [runtime/src/iree/hal/drivers/amdgpu/host_queue.h:143-180]() and [runtime/src/iree/hal/drivers/amdgpu/host_queue.c:7-160]().

---

### Device and Queue Entity Diagram

```mermaid
graph TD
  A[Application HAL] --> B[Logical Device (iree_hal_amdgpu_logical_device_t)]
  B --> C[Physical Device(s) (iree_hal_amdgpu_physical_device_t)]
  C --> D[Host Queue(s) (iree_hal_amdgpu_host_queue_t)]
  D --> E[HSA AQL Ring & Kernarg Rings]
  E --> F[GPU Hardware (Command Processor)]

  style B fill:#f9f,stroke:#333,stroke-width:1px
  style C fill:#bbf,stroke:#333,stroke-width:1px
  style D fill:#bfb,stroke:#333,stroke-width:1px
  style E fill:#fee,stroke:#333,stroke-width:1px
  style F fill:#fff,stroke:#333,stroke-width:1px
```

**Mapping IREE HAL entities to AMDGPU driver classes:**

| HAL Concept              | AMDGPU Implementation                          | Description                                                |
|-------------------------|-----------------------------------------------|------------------------------------------------------------|
| `iree_hal_device_t`        | `iree_hal_amdgpu_logical_device_t`             | Top-level device handle aggregating physical GPUs          |
| `iree_hal_queue_t`         | `iree_hal_amdgpu_host_queue_t`                  | Manages GPU queue submission, notifications, and waits     |
| `iree_hal_allocator_t`     | Internal allocator in logical & physical devices | Manages device and host-visible memory via HSA and TLSF    |
| `iree_hal_command_buffer_t`| `iree_hal_amdgpu_aql_command_buffer_t` / `pm4_command_buffer_t` | Encodes dispatch commands into AQL or PM4 packets           |
| `iree_hal_semaphore_t`     | `iree_hal_amdgpu_semaphore_t`                    | Synchronization between host and device timeline semantics |

Sources: [runtime/src/iree/hal/drivers/amdgpu/logical_device.c:40-80](), [runtime/src/iree/hal/drivers/amdgpu/physical_device.h:7-152](), [runtime/src/iree/hal/drivers/amdgpu/host_queue.h:143-180]()

---

## Command Buffer Implementation

IREE’s AMDGPU driver supports two command buffer modes, selected by configuration:

### 1. AQL Command Buffers (`iree_hal_amdgpu_aql_command_buffer_t`)

- This command buffer encodes commands into HSA Architecturally Queued Language (AQL) packets, which are either dispatched or copied into the GPU's AQL ring buffer.
- Commands are recorded as a sequence of 'blocks' containing dispatches, copies, fill commands, and resource bindings [runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer.c:25-145]().
- Kernel arguments are stored in a "kernarg ring" or as prepublished storage to minimize host-to-device memory copies [runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer.c:70-87]().
- Finalized command buffers hold references to buffers and dispatch metadata, which are used to replay commands during submission [runtime/src/iree/hal/drivers/amdgpu/host_queue_command_buffer.c:20-160]().

### 2. PM4 Command Buffers (`iree_hal_amdgpu_pm4_command_buffer_t`)

- These buffers generate low-level PM4 packets consumed directly by the GPU's Command Processor (CP).
- Commands are stored in device-resident indirect buffers (IBs) and are submitted via `PACKET3_INDIRECT_BUFFER` packets in the AQL command stream [runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer.c:1-40]().

---

### Command Encoding and Submission Data Flow Diagram

```mermaid
graph TD
  HAL["HAL Command"] -->|Record| AQL_CB["AQL Command Buffer"]
  HAL -->|Record| PM4_CB["PM4 Command Buffer"]
  AQL_CB --> EMIT_AQL["AQL Emitter"]
  PM4_CB --> EMIT_PM4["PM4 Emitter"]
  EMIT_AQL --> HOST_QUEUE["Host Queue (iree_hal_amdgpu_host_queue_t)"]
  EMIT_PM4 --> HOST_QUEUE
  HOST_QUEUE --> HSA_QUEUE["HSA AQL Ring (hsa_queue_t)"]
  HSA_QUEUE --> GPU["GPU Command Processor (CP)"]
```

Sources: [runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer.c:125-170](), [runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer.c:1-40](), [runtime/src/iree/hal/drivers/amdgpu/host_queue.h:143-180]()

---

## Host Queue and Submission Model

The `iree_hal_amdgpu_host_queue_t` orchestrates submissions by:

- Holding references to the underlying HSA queue interface.
- Managing mutexes (`submission_mutex`) to serialize access to the hardware ring buffer.
- Resolving wait semaphores and enqueueing packets in order to enforce dependencies.
- Handling a notification ring that the GPU signals upon completion, which the host polls or waits on to reclaim resources [runtime/src/iree/hal/drivers/amdgpu/host_queue.h:130-150](), [runtime/src/iree/hal/drivers/amdgpu/host_queue.c:140-160]().

Completed work updates the host-visible epoch signal; the notification ring decodes these to signal and retire semaphores and reclaim GPU memory allocated to the submission.

---

### Host Queue Core Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant HostQueue as iree_hal_amdgpu_host_queue_t
    participant HSAQueue as HSA Queue (AQL Ring)
    participant GPU as GPU Command Processor (CP)

    App->>HostQueue: Submit Command Buffer
    HostQueue->>HostQueue: Lock submission_mutex
    HostQueue->>HSAQueue: Write AQL/PM4 packets
    HSAQueue->>GPU: Process packets
    GPU-->>HSAQueue: Signal completion (epoch)
    HSAQueue-->>HostQueue: Notify completed epoch
    HostQueue->>HostQueue: Drain completion notification
    HostQueue->>App: Signal semaphore waiters
    HostQueue->>HostQueue: Reclaim resources (kernarg, buffers)
```

Sources: [runtime/src/iree/hal/drivers/amdgpu/host_queue.c:110-160](), [runtime/src/iree/hal/drivers/amdgpu/host_queue_submission.c:1-100]()

---

## Memory Allocation and Management

The driver features a tiered memory allocator design balancing performance and memory fragmentation:

1. **HSA Memory Pools**:  
   Interface directly with HSA for device memory allocations backed by `hsa_amd_memory_pool_allocate` [runtime/src/iree/hal/drivers/amdgpu/allocator.c:1-50]().

2. **Slab Provider**:  
   Preallocates large memory slabs from device memory pools to reduce driver overhead during dynamic allocations [runtime/src/iree/hal/drivers/amdgpu/slab_provider.h:1-30]().

3. **TLSF (Two-Level Segregated Fit) Pool**:  
   Manages smaller device allocations efficiently, enabling suballocation and defragmentation [runtime/src/iree/hal/drivers/amdgpu/physical_device.c:28-67]().

4. **Block Pools**:  
   Fine-grained allocation for frequently used structures such as command buffers, kernargs, and device buffers. Multiple pools for small and large blocks optimize alignment and reduce fragmentation [runtime/src/iree/hal/drivers/amdgpu/physical_device.h:30-80]().

---

## Synchronization and Semaphores

The driver implements IREE HAL semaphores on top of HSA signals to synchronize GPU and host:

- Semaphores are backed by `hsa_signal_t` with timeline semantics.
- The notification ring tracks completion epochs that trigger semaphore advancement.
- Support for wait and signal operations is handled asynchronously with the AMDGPU event-driven runtime [runtime/src/iree/hal/drivers/amdgpu/semaphore.h:1-50]() and [runtime/src/iree/hal/drivers/amdgpu/host_queue.c:133-149]().

---

## Executable and Device-Side Binary Infrastructure

The driver manages device executables in the AMD-specific HSACO (HSA Code Object) format:

- `iree_hal_amdgpu_executable_t` encapsulates loaded HSACO binaries, parsing FlatBuffer `AMDGPUExecutableDef` metadata for kernel entry points and attributes [runtime/src/iree/hal/drivers/amdgpu/executable.c:1-100]().
- Executables provide kernel descriptors including scratch buffer sizes and dispatch parameters.
- The driver embeds and manages internal device-side binaries (e.g., for blit operations) referenced via a Table of Contents (TOC) [runtime/src/iree/hal/drivers/amdgpu/device/blit.h:1-30]().

---

### Executable to Dispatch Flow

```mermaid
graph TD
  HSACO_Binary["AMDGPU Executable (HSACO)"] --> ExecutableObj["iree_hal_amdgpu_executable_t"]
  ExecutableObj --> KernelDesc["Kernel Descriptor & Metadata"]
  KernelDesc --> DispatchCmds["Dispatch Commands"]
  DispatchCmds --> AQL_CB["AQL Command Buffer"]
  AQL_CB --> HostQueue["Host Queue"]
  HostQueue --> GPU["GPU Hardware"]
```

Sources: [runtime/src/iree/hal/drivers/amdgpu/executable.c:1-100](), [runtime/src/iree/hal/drivers/amdgpu/util/hsaco_metadata.h:1-50]()

---

# Summary

The AMDGPU HAL driver in IREE provides:

- Robust physical and logical device abstractions to represent multiple AMD GPUs and their resources.
- Flexible command buffer implementations supporting low-level AQL packet encoding and PM4 indirect buffers.
- A host queue system mediating asynchronous command dispatch and completion using HSA mechanisms.
- A sophisticated multi-layer memory allocator optimizing throughput and fragmentation.
- Semaphore and timeline synchronization leveraging HSA signals and notification rings.
- Dedicated support for device-side executable binaries and embedded kernels.

These components collectively enable IREE to efficiently harness AMD GPU hardware with minimal overhead and maximum control.

---

# References

- [`runtime/src/iree/hal/drivers/amdgpu/physical_device.c`](runtime/src/iree/hal/drivers/amdgpu/physical_device.c)  
- [`runtime/src/iree/hal/drivers/amdgpu/logical_device.c`](runtime/src/iree/hal/drivers/amdgpu/logical_device.c)  
- [`runtime/src/iree/hal/drivers/amdgpu/host_queue.h`](runtime/src/iree/hal/drivers/amdgpu/host_queue.h)  
- [`runtime/src/iree/hal/drivers/amdgpu/host_queue.c`](runtime/src/iree/hal/drivers/amdgpu/host_queue.c)  
- [`runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer.c`](runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer.c)  
- [`runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer.c`](runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer.c)  
- [`runtime/src/iree/hal/drivers/amdgpu/semaphore.h`](runtime/src/iree/hal/drivers/amdgpu/semaphore.h)  
- [`runtime/src/iree/hal/drivers/amdgpu/allocator.c`](runtime/src/iree/hal/drivers/amdgpu/allocator.c)  
- [`runtime/src/iree/hal/drivers/amdgpu/executable.c`](runtime/src/iree/hal/drivers/amdgpu/executable.c)  
- [`runtime/src/iree/hal/drivers/amdgpu/device/blit.h`](runtime/src/iree/hal/drivers/amdgpu/device/blit.h)  
- [`runtime/src/iree/hal/drivers/amdgpu/util/hsaco_metadata.h`](runtime/src/iree/hal/drivers/amdgpu/util/hsaco_metadata.h)

---

# Page: VM Execution Engine

# VM Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/test/flatten_memref_subspan.mlir](compiler/src/iree/compiler/Codegen/Common/test/flatten_memref_subspan.mlir)
- [compiler/src/iree/compiler/Codegen/VMVX/test/lower_linalg_microkernels.mlir](compiler/src/iree/compiler/Codegen/VMVX/test/lower_linalg_microkernels.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/ConvertCommandBufferOps.cpp](compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/ConvertCommandBufferOps.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/ConvertDeviceOps.cpp](compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/ConvertDeviceOps.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/test/command_buffer_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/test/command_buffer_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/test/device_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/Conversion/HALToVM/test/device_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/IR/test/command_buffer_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/IR/test/command_buffer_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/IR/test/device_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/IR/test/device_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/MaterializeResourceCaches.cpp](compiler/src/iree/compiler/Dialect/HAL/Transforms/MaterializeResourceCaches.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/MemoizeDeviceQueries.cpp](compiler/src/iree/compiler/Dialect/HAL/Transforms/MemoizeDeviceQueries.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/test/materialize_resource_caches.mlir](compiler/src/iree/compiler/Dialect/HAL/Transforms/test/materialize_resource_caches.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/test/memoize_device_queries.mlir](compiler/src/iree/compiler/Dialect/HAL/Transforms/test/memoize_device_queries.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/hal.imports.mlir](compiler/src/iree/compiler/Dialect/HAL/hal.imports.mlir)
- [compiler/src/iree/compiler/Dialect/Util/Conversion/MemRefToUtil/Patterns.cpp](compiler/src/iree/compiler/Dialect/Util/Conversion/MemRefToUtil/Patterns.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Conversion/MemRefToUtil/test/memref_ops.mlir](compiler/src/iree/compiler/Dialect/Util/Conversion/MemRefToUtil/test/memref_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/list_ops.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/list_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/MathToVM/Patterns.cpp](compiler/src/iree/compiler/Dialect/VM/Conversion/MathToVM/Patterns.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/MathToVM/test/arithmetic_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/MathToVM/test/arithmetic_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/ConvertGlobalOps.cpp](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/ConvertGlobalOps.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/ConvertListOps.cpp](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/ConvertListOps.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/global_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/global_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/ConvertVMToEmitC.cpp](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/ConvertVMToEmitC.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/ConvertVMToEmitC.h](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/ConvertVMToEmitC.h)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/EmitCBuilders.cpp](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/EmitCBuilders.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/EmitCBuilders.h](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/EmitCBuilders.h)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/EmitCTypeConverter.cpp](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/EmitCTypeConverter.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/EmitCTypeConverter.h](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/EmitCTypeConverter.h)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/VMAnalysis.h](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/VMAnalysis.h)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/buffer_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/buffer_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/buffer_ops_f32.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/buffer_ops_f32.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/buffer_ops_f64.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/buffer_ops_f64.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/buffer_ops_i64.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/buffer_ops_i64.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/const_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/const_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/control_flow_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/control_flow_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/global_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/global_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/global_ops_f32.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/global_ops_f32.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/global_ops_i64.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/global_ops_i64.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/list_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/list_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/list_ops_i64.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/list_ops_i64.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/type_conversion.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/type_conversion.mlir)
- [compiler/src/iree/compiler/Dialect/VM/IR/VMDialect.cpp](compiler/src/iree/compiler/Dialect/VM/IR/VMDialect.cpp)
- [compiler/src/iree/compiler/Dialect/VM/IR/VMOpFolders.cpp](compiler/src/iree/compiler/Dialect/VM/IR/VMOpFolders.cpp)
- [compiler/src/iree/compiler/Dialect/VM/IR/VMOpcodesCore.td](compiler/src/iree/compiler/Dialect/VM/IR/VMOpcodesCore.td)
- [compiler/src/iree/compiler/Dialect/VM/IR/VMOpcodesF32.td](compiler/src/iree/compiler/Dialect/VM/IR/VMOpcodesF32.td)
- [compiler/src/iree/compiler/Dialect/VM/IR/VMOpcodesF64.td](compiler/src/iree/compiler/Dialect/VM/IR/VMOpcodesF64.td)
- [compiler/src/iree/compiler/Dialect/VM/IR/VMOps.td](compiler/src/iree/compiler/Dialect/VM/IR/VMOps.td)
- [compiler/src/iree/compiler/Dialect/VM/IR/test/arithmetic_folding.mlir](compiler/src/iree/compiler/Dialect/VM/IR/test/arithmetic_folding.mlir)
- [compiler/src/iree/compiler/Dialect/VM/IR/test/arithmetic_ops.mlir](compiler/src/iree/compiler/Dialect/VM/IR/test/arithmetic_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/IR/test/comparison_folding.mlir](compiler/src/iree/compiler/Dialect/VM/IR/test/comparison_folding.mlir)
- [compiler/src/iree/compiler/Dialect/VM/IR/test/control_flow_folding.mlir](compiler/src/iree/compiler/Dialect/VM/IR/test/control_flow_folding.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/BytecodeEncoder.h](compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/BytecodeEncoder.h)
- [compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/BytecodeModuleTarget.cpp](compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/BytecodeModuleTarget.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/DebugDatabaseBuilder.cpp](compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/DebugDatabaseBuilder.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/DebugDatabaseBuilder.h](compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/DebugDatabaseBuilder.h)
- [compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/test/dependencies.mlir](compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/test/dependencies.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Target/C/CModuleTarget.cpp](compiler/src/iree/compiler/Dialect/VM/Target/C/CModuleTarget.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Target/C/test/constant_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Target/C/test/constant_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Target/C/test/dependencies.mlir](compiler/src/iree/compiler/Dialect/VM/Target/C/test/dependencies.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Transforms/DeduplicateRodata.cpp](compiler/src/iree/compiler/Dialect/VM/Transforms/DeduplicateRodata.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Transforms/DropEmptyModuleInitializers.cpp](compiler/src/iree/compiler/Dialect/VM/Transforms/DropEmptyModuleInitializers.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Transforms/GlobalInitialization.cpp](compiler/src/iree/compiler/Dialect/VM/Transforms/GlobalInitialization.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Transforms/HoistInlinedRodata.cpp](compiler/src/iree/compiler/Dialect/VM/Transforms/HoistInlinedRodata.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Transforms/OrdinalAllocation.cpp](compiler/src/iree/compiler/Dialect/VM/Transforms/OrdinalAllocation.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Transforms/test/global_initialization.mlir](compiler/src/iree/compiler/Dialect/VM/Transforms/test/global_initialization.mlir)
- [compiler/src/iree/compiler/Dialect/VMVX/Conversion/HALToVMVX/CMakeLists.txt](compiler/src/iree/compiler/Dialect/VMVX/Conversion/HALToVMVX/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/VMVX/Conversion/HALToVMVX/ConvertHALToVMVX.cpp](compiler/src/iree/compiler/Dialect/VMVX/Conversion/HALToVMVX/ConvertHALToVMVX.cpp)
- [compiler/src/iree/compiler/Dialect/VMVX/Conversion/HALToVMVX/test/interface_ops.mlir](compiler/src/iree/compiler/Dialect/VMVX/Conversion/HALToVMVX/test/interface_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VMVX/Conversion/VMVXToVM/ConvertVMVXToVM.cpp](compiler/src/iree/compiler/Dialect/VMVX/Conversion/VMVXToVM/ConvertVMVXToVM.cpp)
- [compiler/src/iree/compiler/Dialect/VMVX/Conversion/VMVXToVM/test/BUILD.bazel](compiler/src/iree/compiler/Dialect/VMVX/Conversion/VMVXToVM/test/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/VMVX/Conversion/VMVXToVM/test/CMakeLists.txt](compiler/src/iree/compiler/Dialect/VMVX/Conversion/VMVXToVM/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/VMVX/IR/VMVXOps.td](compiler/src/iree/compiler/Dialect/VMVX/IR/VMVXOps.td)
- [compiler/src/iree/compiler/Dialect/VMVX/vmvx.imports.mlir](compiler/src/iree/compiler/Dialect/VMVX/vmvx.imports.mlir)
- [compiler/src/iree/compiler/Utils/ConversionUtils.cpp](compiler/src/iree/compiler/Utils/ConversionUtils.cpp)
- [compiler/src/iree/compiler/Utils/ConversionUtils.h](compiler/src/iree/compiler/Utils/ConversionUtils.h)
- [runtime/bindings/python/buffer_interop.h](runtime/bindings/python/buffer_interop.h)
- [runtime/bindings/python/invoke.h](runtime/bindings/python/invoke.h)
- [runtime/bindings/python/py_module.cc](runtime/bindings/python/py_module.cc)
- [runtime/bindings/python/py_module.h](runtime/bindings/python/py_module.h)
- [runtime/bindings/python/tests/py_module_test.py](runtime/bindings/python/tests/py_module_test.py)
- [runtime/src/iree/base/internal/math.h](runtime/src/iree/base/internal/math.h)
- [runtime/src/iree/base/internal/math_test.cc](runtime/src/iree/base/internal/math_test.cc)
- [runtime/src/iree/hal/local/loaders/vmvx_module_loader.c](runtime/src/iree/hal/local/loaders/vmvx_module_loader.c)
- [runtime/src/iree/modules/hal/exports.inl](runtime/src/iree/modules/hal/exports.inl)
- [runtime/src/iree/modules/hal/module.c](runtime/src/iree/modules/hal/module.c)
- [runtime/src/iree/modules/vmvx/exports.inl](runtime/src/iree/modules/vmvx/exports.inl)
- [runtime/src/iree/modules/vmvx/module.c](runtime/src/iree/modules/vmvx/module.c)
- [runtime/src/iree/schemas/bytecode_module_def.fbs](runtime/src/iree/schemas/bytecode_module_def.fbs)
- [runtime/src/iree/vm/bytecode/disassembler.c](runtime/src/iree/vm/bytecode/disassembler.c)
- [runtime/src/iree/vm/bytecode/dispatch.c](runtime/src/iree/vm/bytecode/dispatch.c)
- [runtime/src/iree/vm/bytecode/dispatch_util.h](runtime/src/iree/vm/bytecode/dispatch_util.h)
- [runtime/src/iree/vm/bytecode/module.c](runtime/src/iree/vm/bytecode/module.c)
- [runtime/src/iree/vm/bytecode/module_impl.h](runtime/src/iree/vm/bytecode/module_impl.h)
- [runtime/src/iree/vm/bytecode/verifier.c](runtime/src/iree/vm/bytecode/verifier.c)
- [runtime/src/iree/vm/context.c](runtime/src/iree/vm/context.c)
- [runtime/src/iree/vm/context.h](runtime/src/iree/vm/context.h)
- [runtime/src/iree/vm/invocation.c](runtime/src/iree/vm/invocation.c)
- [runtime/src/iree/vm/invocation.h](runtime/src/iree/vm/invocation.h)
- [runtime/src/iree/vm/module.c](runtime/src/iree/vm/module.c)
- [runtime/src/iree/vm/module.h](runtime/src/iree/vm/module.h)
- [runtime/src/iree/vm/native_module.c](runtime/src/iree/vm/native_module.c)
- [runtime/src/iree/vm/native_module.h](runtime/src/iree/vm/native_module.h)
- [runtime/src/iree/vm/native_module_cc.h](runtime/src/iree/vm/native_module_cc.h)
- [runtime/src/iree/vm/ops.h](runtime/src/iree/vm/ops.h)
- [runtime/src/iree/vm/ops_emitc.h](runtime/src/iree/vm/ops_emitc.h)
- [runtime/src/iree/vm/shims.c](runtime/src/iree/vm/shims.c)
- [runtime/src/iree/vm/shims.h](runtime/src/iree/vm/shims.h)
- [runtime/src/iree/vm/shims_emitc.h](runtime/src/iree/vm/shims_emitc.h)
- [runtime/src/iree/vm/stack.c](runtime/src/iree/vm/stack.c)
- [runtime/src/iree/vm/stack.h](runtime/src/iree/vm/stack.h)

</details>



The IREE VM (Virtual Machine) is the cornerstone of IREE's runtime, providing a portable, low-level execution environment for ML workloads. It executes model logic represented as bytecode modules, orchestrating control flow, memory management, and calls to native modules such as hardware drivers via the HAL abstraction.

This document details the VM's bytecode format, the interpreter implementation in `dispatch.c`, the context and stack management, the native module interface pattern, HAL module bindings, the VMVX module for CPU microkernels, and the EmitC path enabling static deployment without requiring an interpreter.

---

## Bytecode Module Format

IREE VM programs are packaged as bytecode modules, implementing a compact, statically defined instruction set with metadata for low-level execution.

- **`IREE::VM::ModuleOp`** is the top-level container representing a VM module. It holds a symbol table, version info, and dependency lists [compiler/src/iree/compiler/Dialect/VM/IR/VMOps.td:33-82]().

- **`IREE::VM::FuncOp`** declares functions in the VM dialect. Functions contain blocks and VM operations, and carry metadata supporting register allocation and inlining policies. Each function possesses an ordinal for fast dispatch [compiler/src/iree/compiler/Dialect/VM/IR/VMOps.td:95-168]().

- **`IREE::VM::ImportOp` / `ExportOp`** declare functions imported from native modules or exported to the host, respectively. Imported functions act as bindings to external runtime components such as HAL or VMVX modules [compiler/src/iree/compiler/Dialect/VM/IR/VMOps.td:170-202]().

### VM Module Structure Diagram

```mermaid
graph TD
    VM_Module["IREE::VM::ModuleOp"]
    VM_Func["IREE::VM::FuncOp\n(functions)"]
    VM_Import["IREE::VM::ImportOp\n(imported functions)"]
    VM_Export["IREE::VM::ExportOp\n(exported functions)"]

    VM_Module --> VM_Func
    VM_Module --> VM_Import
    VM_Module --> VM_Export
```

Sources: [compiler/src/iree/compiler/Dialect/VM/IR/VMOps.td:33-202]()

---

## Interpreter Loop and Dispatch

The IREE VM interpreter is implemented as a register-based bytecode dispatcher primarily in `dispatch.c`. It manages a stack of call frames, each with separate primitive (i32/i64/f32/f64) and reference (`iree_vm_ref_t`) registers.

### Dispatch Loop

The interpreter operates in a cycle of:

1. Fetching the next instruction using the Program Counter (PC).
2. Decoding operands including primitive and reference registers.
3. Executing the opcode semantics.
4. Handling control flow instructions, which may remap registers between frames.

To handle branches, the interpreter performs conditional register remapping to resolve differences in register layouts between basic blocks.

Key functions:

- **`iree_vm_bytecode_dispatch_remap_branch_registers`** remaps registers from source to destination register sets during branching, carefully handling reference registers with retain/release semantics [runtime/src/iree/vm/bytecode/dispatch.c:42-59]().

- **`iree_vm_bytecode_dispatch_branch_to`** updates the PC and executes remapping as part of branch instructions [runtime/src/iree/vm/bytecode/dispatch.c:61-71]().

### Ref Register Lifetime and Cleanup

Reference registers track complex VM objects via `iree_vm_ref_t` with reference counting. The bytecode and compiler cooperate to move and discard references eagerly to minimize retained references.

On success, the interpreter expects all reference registers to be cleared. On failure or unwinding, **`iree_vm_bytecode_stack_frame_cleanup`** releases all remaining references to prevent leaks [runtime/src/iree/vm/bytecode/dispatch.c:121-160]().

### Interpreter Data Flow

```mermaid
graph TD
    subgraph Interpreter("Interpreter Loop (dispatch.c)")
        PC["Program Counter (PC)"]
        Fetch["Fetch Instruction"]
        Decode["Decode Registers (i32 + refs)"]
        Execute["Execute Instruction"]
        BranchCheck{"Is Branch?"}
        Remap["Remap Registers If Needed"]
        PC -- "Update" --> Fetch
        Execute -- "Update PC" --> BranchCheck
        BranchCheck -- "Yes" --> Remap
        Remap --> PC
        BranchCheck -- "No" --> PC
    end

    subgraph StackFrame("Call Stack Frame (iree_vm_stack_frame_t)")
        Storage["Frame Storage (iree_vm_bytecode_frame_storage_t)"]
        I32Regs["Primitive Registers (int32_t*)"]
        RefRegs["Reference Registers (iree_vm_ref_t*)"]
        Storage --> I32Regs
        Storage --> RefRegs
    end

    Execute -- Reads/Writes --> I32Regs
    Execute -- Retains/Releases --> RefRegs
    RefRegs --> RefCount["Reference Count Management"]
```

Sources: [runtime/src/iree/vm/bytecode/dispatch.c:42-160](), [runtime/src/iree/vm/stack.h]()

---

## Context and Stack Management

The VM maintains execution state and module instances through contexts and call stacks.

- **`iree_vm_context_t`** represents an isolated VM environment with loaded modules and shared state, managing concurrent execution and dispatch [runtime/src/iree/vm/context.c]().

- **`iree_vm_stack_t`** encapsulates the call stack, allocating frames (`iree_vm_stack_frame_t`) with storage for registers and local variables [runtime/src/iree/vm/stack.c]().

Frames store separate arrays for primitive registers and reference registers, enabling efficient interpretation and lifetime management.

---

## Native Module Interface

The VM supports calling native code modules implemented in C to perform platform-specific operations or interact with hardware.

- Native functions receive marshaled arguments via shims that translate generic VM registers to typed C arguments.

- The macro **`IREE_VM_ABI_DEFINE_SHIM`** defines these shim functions, implementing signature checks and argument unwrapping [runtime/src/iree/vm/shims.h:84-103]().

- **`iree_vm_native_module_t`** exposes the native module interface including its descriptor and function table [runtime/src/iree/vm/native_module.c]().

### Native Module Dispatch Flow

```mermaid
graph LR
    VM_Call["vm.call to native module"]
    ShimFunc["Native module shim function"]
    ImplFunc["Native implementation"]
    HostAPI["Host / HAL API"]

    VM_Call --> ShimFunc
    ShimFunc --> ImplFunc
    ImplFunc --> HostAPI
```

Sources: [runtime/src/iree/vm/native_module.c](), [runtime/src/iree/vm/shims.h:84-103]()

---

## HAL Module Bindings

The HAL module exposes IREE's Hardware Abstraction Layer functionality into the VM via a native module.

- VM-level HAL operations are declared in **`hal.imports.mlir`**, defining functions like `allocator.allocate`, `command_buffer.dispatch`, and tensor/buffer creation [compiler/src/iree/compiler/Dialect/HAL/hal.imports.mlir:39-138]().

- The native side is implemented in `runtime/src/iree/modules/hal/module.c`. This file implements the HAL module interface's lifecycle and functions translating VM calls to the HAL C API [runtime/src/iree/modules/hal/module.c:49-143]().

- The HAL module manages a device group and executable caches per device, encapsulated in `iree_hal_module_t` and `iree_hal_module_state_t`.

### VM to HAL Binding Diagram

```mermaid
graph LR
    VM["VM Bytecode"]
    VM_Call["vm.call @hal.allocator.allocate"]
    HAL_Shim["Shim: iree_vm_shim_allocator_allocate"]
    HAL_Impl["Implementation: iree_hal_module_allocator_allocate"]
    HAL_API["HAL C API: iree_hal_allocator_allocate_buffer"]

    VM --> VM_Call
    VM_Call --> HAL_Shim
    HAL_Shim --> HAL_Impl
    HAL_Impl --> HAL_API
```

Sources: [compiler/src/iree/compiler/Dialect/HAL/hal.imports.mlir:39-45](), [runtime/src/iree/modules/hal/module.c:49-143]()

---

## VMVX Module (CPU Microkernels)

VMVX is a VM native module providing a library of CPU microkernels implemented as native functions for efficiency when LLVM CPU codegen is unavailable or undesired.

- It primarily implements fixed-function operations like matrix multiplication, elementwise ops, and other common routines using the ukernel library [runtime/src/iree/modules/vmvx/module.c:19-24]().

- VMVX module state currently holds execution metadata such as a logical processor ID; future extensions could include external library state [runtime/src/iree/modules/vmvx/module.c:56-70]().

- VMVX operations are invoked through the same native module interface, receiving arguments marshaled from the VM [runtime/src/iree/modules/vmvx/module.c:76-100]().

---

## EmitC Path for Static Deployment

In deeply embedded or static environments lacking an interpreter or JIT, IREE can convert VM IR into pure C code via the EmitC dialect conversion. This enables fully static linking of IREE modules.

- The **ConvertVMToEmitC** pass translates VM functions (`IREE::VM::FuncOp`) into `emitc::FuncOp` C IR functions that can then be compiled by any C compiler [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/ConvertVMToEmitC.cpp:48-139]().

- Register states are mapped into C local variables: primitive registers become native ints, reference registers become `iree_vm_ref_t` structs with explicit refcount calls inserted.

- Local reference variables are zero-initialized and cached, ensuring consistency with VM resource semantics in a static C environment.

### VM to EmitC Translation Flow

```mermaid
graph TD
    VM_IR["VM Dialect IR (vm.func)"]
    ConvertPass["ConvertVMToEmitC Pass"]
    EmitC_IR["EmitC Dialect IR (emitc.func)"]
    C_Code["Generated C code"]

    VM_IR --> ConvertPass --> EmitC_IR --> C_Code

    subgraph RegisterMapping
        VM_PrimReg["VM Primitive Register (i32/i64)"] --> C_Var["C Local Variable (int32_t, int64_t)"]
        VM_RefReg["VM Ref Register (!vm.ref<?>)"] --> C_Struct["iree_vm_ref_t Struct"]
    end
```

Sources: [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/ConvertVMToEmitC.cpp:48-139](), [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/control_flow_ops.mlir:1-146]()

---

# Summary

The IREE VM execution engine integrates a compact bytecode format and an efficient interpreter loop with native module support to manage diverse hardware backends. It manages primitive and reference types with careful lifetime control, executes model logic on a register-based virtual stack machine, and offers a flexible native module interface for hardware abstraction and microkernels. The VMVX module implements CPU microkernels, and the EmitC path allows static compilation of VM modules to C when interpretation is infeasible or undesirable.

Together, these components make the IREE VM a powerful, flexible, and portable runtime backend for deploying ML models across CPUs and accelerators.

---

# References and Sources

- VM IR definitions: [compiler/src/iree/compiler/Dialect/VM/IR/VMOps.td:33-202]()
- Bytecode interpreter: [runtime/src/iree/vm/bytecode/dispatch.c:42-160]()
- VM stack and context management: [runtime/src/iree/vm/context.c](), [runtime/src/iree/vm/stack.c]()
- Native module framework: [runtime/src/iree/vm/native_module.c](), [runtime/src/iree/vm/shims.h:84-103]()
- HAL module bindings and implementation: [compiler/src/iree/compiler/Dialect/HAL/hal.imports.mlir:39-138](), [runtime/src/iree/modules/hal/module.c:49-143]()
- VMVX module: [runtime/src/iree/modules/vmvx/module.c:19-100]()
- VM to EmitC conversion: [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/ConvertVMToEmitC.cpp:48-139](), [compiler/src/iree/compiler/Dialect/VM/Conversion/VMToEmitC/test/control_flow_ops.mlir:1-146]()

---

# Page: Python and C Runtime Bindings

# Python and C Runtime Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/bazel/BUILD.bazel](build_tools/bazel/BUILD.bazel)
- [build_tools/bazel/abi_prefix.bzl](build_tools/bazel/abi_prefix.bzl)
- [build_tools/bazel/gen_rename_map.py](build_tools/bazel/gen_rename_map.py)
- [build_tools/bazel/gen_rename_map_test.py](build_tools/bazel/gen_rename_map_test.py)
- [build_tools/bazel/renamed_link.bzl](build_tools/bazel/renamed_link.bzl)
- [build_tools/cmake/iree_renamed_link.cmake](build_tools/cmake/iree_renamed_link.cmake)
- [compiler/CMakeLists.txt](compiler/CMakeLists.txt)
- [compiler/bindings/c/BUILD.bazel](compiler/bindings/c/BUILD.bazel)
- [compiler/bindings/c/iree/compiler/dialects/iree_codegen.h](compiler/bindings/c/iree/compiler/dialects/iree_codegen.h)
- [compiler/bindings/c/iree/compiler/dialects/iree_gpu.h](compiler/bindings/c/iree/compiler/dialects/iree_gpu.h)
- [compiler/bindings/python/CMakeLists.txt](compiler/bindings/python/CMakeLists.txt)
- [compiler/bindings/python/IREECompilerDialectsModule.cpp](compiler/bindings/python/IREECompilerDialectsModule.cpp)
- [compiler/bindings/python/test/CMakeLists.txt](compiler/bindings/python/test/CMakeLists.txt)
- [compiler/bindings/python/test/api/tuner_api_test.py](compiler/bindings/python/test/api/tuner_api_test.py)
- [compiler/bindings/python/test/ir/dialects_test.py](compiler/bindings/python/test/ir/dialects_test.py)
- [compiler/src/iree/compiler/API/BUILD.bazel](compiler/src/iree/compiler/API/BUILD.bazel)
- [compiler/src/iree/compiler/API/CMakeLists.txt](compiler/src/iree/compiler/API/CMakeLists.txt)
- [compiler/src/iree/compiler/API/Internal/BUILD.bazel](compiler/src/iree/compiler/API/Internal/BUILD.bazel)
- [compiler/src/iree/compiler/API/Internal/CMakeLists.txt](compiler/src/iree/compiler/API/Internal/CMakeLists.txt)
- [compiler/src/iree/compiler/API/Internal/CompilerDriver.cpp](compiler/src/iree/compiler/API/Internal/CompilerDriver.cpp)
- [compiler/src/iree/compiler/API/Internal/IREECodegenDialectCAPI.cpp](compiler/src/iree/compiler/API/Internal/IREECodegenDialectCAPI.cpp)
- [compiler/src/iree/compiler/API/Internal/IREEGPUDialectCAPI.cpp](compiler/src/iree/compiler/API/Internal/IREEGPUDialectCAPI.cpp)
- [compiler/src/iree/compiler/API/Internal/IREEOptToolEntryPoint.cpp](compiler/src/iree/compiler/API/Internal/IREEOptToolEntryPoint.cpp)
- [compiler/src/iree/compiler/API/api_exports.c](compiler/src/iree/compiler/API/api_exports.c)
- [compiler/src/iree/compiler/API/api_exports.def](compiler/src/iree/compiler/API/api_exports.def)
- [compiler/src/iree/compiler/API/api_exports.ld](compiler/src/iree/compiler/API/api_exports.ld)
- [compiler/src/iree/compiler/API/api_exports.macos.lst](compiler/src/iree/compiler/API/api_exports.macos.lst)
- [compiler/src/iree/compiler/API/generate_exports.py](compiler/src/iree/compiler/API/generate_exports.py)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_split_reduction_tests.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_split_reduction_tests.mlir)
- [compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.cpp](compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.h](compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.h)
- [integrations/tensorflow/python_projects/iree_tf/iree/tf/support/tf_test_utils_test.py](integrations/tensorflow/python_projects/iree_tf/iree/tf/support/tf_test_utils_test.py)
- [integrations/tensorflow/python_projects/iree_tf/iree/tf/support/tf_utils.py](integrations/tensorflow/python_projects/iree_tf/iree/tf/support/tf_utils.py)
- [lib/BUILD.bazel](lib/BUILD.bazel)
- [runtime/bindings/python/BUILD.bazel](runtime/bindings/python/BUILD.bazel)
- [runtime/bindings/python/CMakeLists.txt](runtime/bindings/python/CMakeLists.txt)
- [runtime/bindings/python/binding.h](runtime/bindings/python/binding.h)
- [runtime/bindings/python/hal.cc](runtime/bindings/python/hal.cc)
- [runtime/bindings/python/hal.h](runtime/bindings/python/hal.h)
- [runtime/bindings/python/initialize_module.cc](runtime/bindings/python/initialize_module.cc)
- [runtime/bindings/python/invoke.cc](runtime/bindings/python/invoke.cc)
- [runtime/bindings/python/io.cc](runtime/bindings/python/io.cc)
- [runtime/bindings/python/io.h](runtime/bindings/python/io.h)
- [runtime/bindings/python/iree/runtime/__init__.py](runtime/bindings/python/iree/runtime/__init__.py)
- [runtime/bindings/python/iree/runtime/_binding.pyi](runtime/bindings/python/iree/runtime/_binding.pyi)
- [runtime/bindings/python/iree/runtime/array_interop.py](runtime/bindings/python/iree/runtime/array_interop.py)
- [runtime/bindings/python/iree/runtime/benchmark.py](runtime/bindings/python/iree/runtime/benchmark.py)
- [runtime/bindings/python/iree/runtime/dtypes.py](runtime/bindings/python/iree/runtime/dtypes.py)
- [runtime/bindings/python/iree/runtime/function.py](runtime/bindings/python/iree/runtime/function.py)
- [runtime/bindings/python/iree/runtime/io.py](runtime/bindings/python/iree/runtime/io.py)
- [runtime/bindings/python/iree/runtime/system_api.py](runtime/bindings/python/iree/runtime/system_api.py)
- [runtime/bindings/python/iree/runtime/system_setup.py](runtime/bindings/python/iree/runtime/system_setup.py)
- [runtime/bindings/python/loop.cc](runtime/bindings/python/loop.cc)
- [runtime/bindings/python/numpy_interop.cc](runtime/bindings/python/numpy_interop.cc)
- [runtime/bindings/python/numpy_interop.h](runtime/bindings/python/numpy_interop.h)
- [runtime/bindings/python/tests/array_interop_test.py](runtime/bindings/python/tests/array_interop_test.py)
- [runtime/bindings/python/tests/benchmark_test.py](runtime/bindings/python/tests/benchmark_test.py)
- [runtime/bindings/python/tests/dtypes_test.py](runtime/bindings/python/tests/dtypes_test.py)
- [runtime/bindings/python/tests/function_test.py](runtime/bindings/python/tests/function_test.py)
- [runtime/bindings/python/tests/hal_test.py](runtime/bindings/python/tests/hal_test.py)
- [runtime/bindings/python/tests/io_runtime_test.py](runtime/bindings/python/tests/io_runtime_test.py)
- [runtime/bindings/python/tests/io_test.py](runtime/bindings/python/tests/io_test.py)
- [runtime/bindings/python/tests/system_api_test.py](runtime/bindings/python/tests/system_api_test.py)
- [runtime/bindings/python/tests/system_setup_test.py](runtime/bindings/python/tests/system_setup_test.py)
- [runtime/bindings/python/tests/testdata/generate_tensor_saved_with_iree_turbine.py](runtime/bindings/python/tests/testdata/generate_tensor_saved_with_iree_turbine.py)
- [runtime/bindings/python/tests/testdata/tensor_saved_with_iree_turbine.irpa](runtime/bindings/python/tests/testdata/tensor_saved_with_iree_turbine.irpa)
- [runtime/bindings/python/tests/vm_test.py](runtime/bindings/python/tests/vm_test.py)
- [runtime/bindings/python/tests/vm_types_test.py](runtime/bindings/python/tests/vm_types_test.py)
- [runtime/bindings/python/vm.cc](runtime/bindings/python/vm.cc)
- [runtime/bindings/python/vm.h](runtime/bindings/python/vm.h)
- [runtime/src/iree/hal/utils/allocators.c](runtime/src/iree/hal/utils/allocators.c)
- [runtime/src/iree/hal/utils/allocators.h](runtime/src/iree/hal/utils/allocators.h)

</details>



IREE offers comprehensive Python and C runtime bindings for seamless interaction with both its compiler and runtime components. The Python runtime bindings provide high-level abstractions exposing the Hardware Abstraction Layer (HAL) and Virtual Machine (VM) internals, facilitating ease of integration and usage from Python environments. The C API forms a stable foundational layer for embedding IREE capabilities into other languages or systems. In addition, the compiler exposes Python bindings for its MLIR dialects and compilation orchestration, allowing for programmatic control over compilation processes.

---

## 1. Runtime Python Bindings (`PyExtRt`)

The IREE runtime Python bindings are implemented using `nanobind` and are located under `runtime/bindings/python/`. These are compiled into a single monolithic extension module named `_runtime` (`_runtime.so` or `_runtime.pyd` on Windows) which exposes HAL, VM, and auxiliary runtime features [runtime/bindings/python/CMakeLists.txt:58-81]().

### 1.1. HAL Bindings (`hal.cc`)

The HAL bindings provide Python-friendly wrappers over the IREE low-level hardware abstraction layer, allowing control over devices, allocators, buffers, and queues.

**Key Classes and Features:**

- **`HalDevice`**: Wraps an `iree_hal_device_t` instance representing a device. It provides methods for command queue operations such as:
  - `queue_alloca` to allocate transient device-local buffers.
  - `queue_dealloca` to free transient buffers.
  - `queue_execute` to submit command buffers to the device queue.
  - `queue_copy` for buffer-to-buffer data copies.
  All queue operations support synchronization via wait and signal semaphores or fences [runtime/bindings/python/hal.cc:37-85]().

- **`HalAllocator`**: Wraps device allocators. It exposes:
  - `query_statistics()` returning allocator memory statistics like peak bytes and allocations, useful for diagnostics.
  - `formatted_statistics()` producing a textual summary of statistics.
  - `allocate_buffer_copy()` which creates a device buffer from a Python buffer (NumPy array or similar), with optional raw element type override to control type information. This allocates and copies host data into device memory [runtime/bindings/python/hal.cc:165-202]().

- **Buffer Interoperability**: HAL buffers support interop with Python buffers via RAII wrappers like `PyBufferReleaser` ensuring `PyBuffer_Release` is called correctly. This enables zero-copy or efficient conversions to/from NumPy arrays [runtime/bindings/python/hal.cc:99-109]().

- **Synchronization Primitives**: Semaphores and fences can be waited upon with optional timeout behavior controlled by nanoseconds timeout or deadline as supported by `NormalizeTimeout()` helper [runtime/bindings/python/hal.cc:146-157]().

These classes and methods provide the core interface for managing device resources and queue submission from Python.

### 1.2. VM Bindings (`vm.cc`)

The VM bindings expose the IREE virtual machine execution engine to Python:

- **`VmInstance`**: Represents the VM instance, managing global VM state.

- **`VmContext`**: Execution context for running modules. Controls lifetime and state isolation for executing VM modules.

- **`VmModule`**: Represents a loaded module (bytecode or native). The binding supports loading from memory or file, exposing functions for invocation [runtime/bindings/python/CMakeLists.txt:79-80]().

The VM bindings work in tandem with HAL to expose execution capabilities of compiled code to Python.

---

**Python-to-HAL Execution Flow Diagram**

```mermaid
sequenceDiagram
    participant Py as Python Script
    participant NB as nanobind (runtime/bindings/python/hal.cc)
    participant HAL as IREE HAL C API
    participant Driver as Hardware Device Driver

    Py->>NB: HalDevice.queue_execute(command_buffers, wait_semaphores, signal_semaphores)
    NB->>HAL: iree_hal_device_queue_execute(...)
    HAL->>Driver: Submit command buffers to device queue
    Driver-->>HAL: Signal semaphore completion
    HAL-->>NB: iree_status_t (success or error)
    NB-->>Py: Raise Python exception if error, else return
```

---

## 2. Compiler C API

IREE exposes its compiler functionality as a stable C API, primarily defined and implemented under `compiler/src/iree/compiler/API/`. This API allows external clients, including the Python compiler bindings, to programmatically create compiler sessions, configure invocations, run passes, and obtain compiled output.

### 2.1. Key API Functions

- **Session Management**: 
  - `ireeCompilerSessionCreate()` / `ireeCompilerSessionDestroy()` to create/destroy compiler sessions [compiler/src/iree/compiler/API/api_exports.c:105,106]().

- **Compiler Invocation**:
  - `ireeCompilerInvocationCreate()`, `ireeCompilerInvocationDestroy()` manage individual compilation invocations.
  - `ireeCompilerInvocationPipeline()` runs the full standard compiler pipeline on loaded source code [compiler/src/iree/compiler/API/api_exports.c:73-88]().

- **Output Handling**:
  - `ireeCompilerOutputOpenFile()`, `ireeCompilerOutputWrite()`, `ireeCompilerOutputKeep()`, `ireeCompilerOutputDestroy()` handle output artifacts such as bytecode modules [compiler/src/iree/compiler/API/api_exports.c:94-101]().

- **Plugin and Dialect Registration**:
  - `ireeCompilerRegisterDialects()` registers IREE dialects to MLIR contexts [compiler/src/iree/compiler/API/api_exports.c:101]().

### 2.2. Dialect-Specific C API

Specialized bindings exist for IREE MLIR dialects that expose their attributes, enums, and utilities, enabling detailed manipulation of compiler constructs via C and Python bindings.

- **IREE Codegen Dialect**
  - Functions like `ireeCodegenTranslationInfoAttrGet()` create translation info attributes that specify how dispatches are lowered [compiler/src/iree/compiler/API/api_exports.c:58-60]().

- **IREE GPU Dialect**
  - APIs like `ireeGPULoweringConfigAttrGet()` return GPU-specific lowering configuration attributes.
  - `ireeGPUMMAAttrGet()` exposes matrix multiply-accumulate metadata used for GPU optimization [compiler/src/iree/compiler/API/api_exports.c:118-130]().

These dialect APIs are consumed by the Python dialect extensions to implement idiomatic and type-safe interfaces in Python.

---

## 3. Compiler Python Bindings

The compiler Python bindings in `compiler/bindings/python/` extend the base MLIR Python infrastructure, adding IREE-specific dialect support and compiler orchestration utilities.

### 3.1. Dialect Registration and Extensions

IREE registers multiple dialects with Python bindings:

- `flow`, `hal`, `stream`, `vm`, `util`, `iree_codegen`, `iree_gpu`, `iree_tensor_ext`, and extensions like `preprocessing_transform` are registered as Python submodules, exposing their MLIR operation and attribute APIs [compiler/bindings/python/CMakeLists.txt:58-130]().

### 3.2. Implementation Details (`IREECompilerDialectsModule.cpp`)

This C++ source uses `nanobind` to bridge C API dialect functions to Python classes and methods. For example:

- `iree_codegen.TranslationInfoAttr` binds to the underlying translation info attribute C API with constructors to instantiate from parameters like pass pipeline, workgroup size, subgroup size, and configuration [compiler/bindings/python/IREECompilerDialectsModule.cpp:134-169]().

- Enums for GPU MMA intrinsics and pipeline options are exposed in submodules such as `iree_gpu`.

- Utility functions fetch executable variant ops and tuner root ops from MLIR modules, exposing them as Python lists of operations [compiler/bindings/python/IREECompilerDialectsModule.cpp:35-53]().

---

**Python Dialects to CAPI Code Entity Mapping**

```mermaid
graph TD
    subgraph "Python Dialects (Bindings)"
        Codegen["iree_codegen.TranslationInfoAttr"]
        GpuPipeline["iree_gpu.PipelineOptionsAttr"]
        MMAAttr["iree_gpu.MMAAttr"]
        VMVXPipeline["iree_codegen.VMVXPipelineAttr"]
    end
    subgraph "C API Functions"
        CIPGet["ireeCodegenTranslationInfoAttrGet"]
        GPUMMAGet["ireeGPUMMAAttrGet"]
        GPUPipelineGet["ireeGPUPipelineOptionsAttrGet"]
        VMVXGet["ireeCodegenVMVXPipelineAttrGet"]
    end

    Codegen --> CIPGet
    MMAAttr --> GPUMMAGet
    GpuPipeline --> GPUPipelineGet
    VMVXPipeline --> VMVXGet
```

---

## 4. Python Runtime Package Structure

The runtime Python package is assembled with multiple Python source files providing idiomatic high-level APIs:

- `iree/runtime/__init__.py` initializes the package.

- `_binding.py` provides a lightweight wrapper layer for the binary Python bindings [runtime/bindings/python/CMakeLists.txt:126-141]().

- `array_interop.py` implements array interoperability utilities for converting between IREE buffers and NumPy arrays efficiently [runtime/bindings/python/iree/runtime/array_interop.py]().

- `benchmark.py` is a helper module for driving and parsing benchmarking of IREE modules from Python. It wraps the `iree-benchmark-module` native tool, allowing parametric invocation and result parsing within Python scripts [runtime/bindings/python/iree/runtime/benchmark.py]().

- Additional modules include `function.py`, `io.py`, `dtypes.py`, and others offering abstractions over VM functions, module IO, data types, flags, and system/device configuration.

---

## 5. Benchmark Helpers (`iree/runtime/benchmark.py`)

The `benchmark.py` module exposes convenient functions to benchmark IREE modules or executables from Python. Features:

- **`benchmark_exe()`**: Returns the executable path for the bundled benchmark tool.

- **`benchmark_module()`**: Invokes the benchmark tool on a given IREE module or file path, optionally specifying the entry function and inputs.

- Supports input specification as strings or NumPy arrays, which are encoded according to IREE ABI types.

- Handles subprocess invocation with timeout and parses benchmark tool output into structured `BenchmarkResult` named tuples.

- Provides custom exceptions such as `BenchmarkToolError` and `BenchmarkTimeoutError` to report errors.

This module enables integration of performance testing directly inside Python environments [runtime/bindings/python/iree/runtime/benchmark.py:6-174]().

---

# Summary Diagram: Python and C Bindings Overview

```mermaid
graph TD
    subgraph "Python Runtime Bindings (runtime/bindings/python/)"
        HalCC["hal.cc\n(HalDevice, HalAllocator, HalBuffer)"]
        VmCC["vm.cc\n(VmInstance, VmContext, VmModule)"]
        ArrayInterop["array_interop.py\n(buffer <-> numpy conversion)"]
        BenchmarkPy["benchmark.py\n(benchmark tooling wrapper)"]
        BindingLib["_runtime (nanobind shared object)"]
    end

    subgraph "Compiler C API (compiler/src/iree/compiler/API/)"
        CompilerCAPI["Compiler stable C API\n(session, invocation, output)"]
        DialectCAPI["Dialect CAPI\n(iree_codegen, iree_gpu, ...)"]
    end

    subgraph "Compiler Python Bindings (compiler/bindings/python/)"
        DialectsCpp["IREECompilerDialectsModule.cpp\n(nanobind dialect proxies)"]
        DialectsPy["dialects/*.py\n(Python wrappers)"]
    end

    ### Connect subcomponents ###
    BindingLib --> HalCC
    BindingLib --> VmCC
    BindingLib --> ArrayInterop
    BindingLib --> BenchmarkPy

    CompilerCAPI --> DialectCAPI
    DialectCAPI --> DialectsCpp
    DialectsCpp --> DialectsPy
```

---

# References

- Runtime HAL bindings implementation [`runtime/bindings/python/hal.cc:1-202`]()
- Runtime build target and sources [`runtime/bindings/python/CMakeLists.txt:58-81, 126-141`]()
- Benchmark helpers [`runtime/bindings/python/iree/runtime/benchmark.py:1-175`]()
- Compiler C API exports [`compiler/src/iree/compiler/API/api_exports.c:1-152`]()
- Compiler dialect C API Python bindings [`compiler/bindings/python/IREECompilerDialectsModule.cpp:71-169`]()
- Compiler Python dialect registration [`compiler/bindings/python/CMakeLists.txt:58-130`]()
- Dialect Python wrapper testing [`compiler/bindings/python/test/ir/dialects_test.py:75-210`]()

---

This page fully documents the Python and C runtime bindings layer in IREE, covering their implementation, data flow, and key interfaces for both runtime usage and compiler integration.

---

# Page: Microkernels (UKernels)

# Microkernels (UKernels)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_riscv.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_encoding_riscv.mlir)
- [runtime/src/iree/base/internal/cpu.c](runtime/src/iree/base/internal/cpu.c)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_bf16.c](runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_bf16.c)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_dotprod.c](runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_dotprod.c)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_entry_point.c](runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_entry_point.c)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_fp16fml.c](runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_fp16fml.c)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_fullfp16.c](runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_fullfp16.c)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_i8mm.c](runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_i8mm.c)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_internal.h](runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_internal.h)
- [runtime/src/iree/builtins/ukernel/arch/riscv_64/BUILD.bazel](runtime/src/iree/builtins/ukernel/arch/riscv_64/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/arch/riscv_64/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/riscv_64/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/riscv_64/common_riscv_64.h](runtime/src/iree/builtins/ukernel/arch/riscv_64/common_riscv_64.h)
- [runtime/src/iree/builtins/ukernel/arch/riscv_64/config_riscv_64.h.in](runtime/src/iree/builtins/ukernel/arch/riscv_64/config_riscv_64.h.in)
- [runtime/src/iree/builtins/ukernel/arch/riscv_64/mmt4d_riscv_64_entry_point.c](runtime/src/iree/builtins/ukernel/arch/riscv_64/mmt4d_riscv_64_entry_point.c)
- [runtime/src/iree/builtins/ukernel/arch/riscv_64/mmt4d_riscv_64_tiles.inl](runtime/src/iree/builtins/ukernel/arch/riscv_64/mmt4d_riscv_64_tiles.inl)
- [runtime/src/iree/builtins/ukernel/arch/riscv_64/mmt4d_riscv_64_xsmtvdot.c](runtime/src/iree/builtins/ukernel/arch/riscv_64/mmt4d_riscv_64_xsmtvdot.c)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/mmt4d_x86_64_avx2_fma.c](runtime/src/iree/builtins/ukernel/arch/x86_64/mmt4d_x86_64_avx2_fma.c)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/mmt4d_x86_64_avx512_base.c](runtime/src/iree/builtins/ukernel/arch/x86_64/mmt4d_x86_64_avx512_base.c)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/mmt4d_x86_64_avx512_bf16.c](runtime/src/iree/builtins/ukernel/arch/x86_64/mmt4d_x86_64_avx512_bf16.c)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/mmt4d_x86_64_avx512_vnni.c](runtime/src/iree/builtins/ukernel/arch/x86_64/mmt4d_x86_64_avx512_vnni.c)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/mmt4d_x86_64_entry_point.c](runtime/src/iree/builtins/ukernel/arch/x86_64/mmt4d_x86_64_entry_point.c)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/mmt4d_x86_64_internal.h](runtime/src/iree/builtins/ukernel/arch/x86_64/mmt4d_x86_64_internal.h)
- [runtime/src/iree/builtins/ukernel/common.h](runtime/src/iree/builtins/ukernel/common.h)
- [runtime/src/iree/builtins/ukernel/exported_bits.h](runtime/src/iree/builtins/ukernel/exported_bits.h)
- [runtime/src/iree/builtins/ukernel/mmt4d.c](runtime/src/iree/builtins/ukernel/mmt4d.c)
- [runtime/src/iree/builtins/ukernel/mmt4d.h](runtime/src/iree/builtins/ukernel/mmt4d.h)
- [runtime/src/iree/builtins/ukernel/mmt4d_internal.h](runtime/src/iree/builtins/ukernel/mmt4d_internal.h)
- [runtime/src/iree/builtins/ukernel/pack.c](runtime/src/iree/builtins/ukernel/pack.c)
- [runtime/src/iree/builtins/ukernel/pack.h](runtime/src/iree/builtins/ukernel/pack.h)
- [runtime/src/iree/builtins/ukernel/pack_internal.h](runtime/src/iree/builtins/ukernel/pack_internal.h)
- [runtime/src/iree/builtins/ukernel/query_tile_sizes.h](runtime/src/iree/builtins/ukernel/query_tile_sizes.h)
- [runtime/src/iree/builtins/ukernel/tools/mmt4d_benchmark.c](runtime/src/iree/builtins/ukernel/tools/mmt4d_benchmark.c)
- [runtime/src/iree/builtins/ukernel/tools/mmt4d_test.c](runtime/src/iree/builtins/ukernel/tools/mmt4d_test.c)
- [runtime/src/iree/builtins/ukernel/unpack.c](runtime/src/iree/builtins/ukernel/unpack.c)
- [runtime/src/iree/builtins/ukernel/unpack.h](runtime/src/iree/builtins/ukernel/unpack.h)
- [runtime/src/iree/builtins/ukernel/unpack_internal.h](runtime/src/iree/builtins/ukernel/unpack_internal.h)
- [runtime/src/iree/schemas/cpu_feature_bits.inl](runtime/src/iree/schemas/cpu_feature_bits.inl)

</details>



Microkernels (UKernels) in IREE provide a library of highly optimized, architecture-specific implementations of critical low-level operations. These microkernels underpin high-performance CPU inference and compilation by providing tiled matrix multiplication (mmt4d), data packing/unpacking, CPU feature detection, and ABI compatibility layers.

The ukernel library primarily resides under:
```
runtime/src/iree/builtins/ukernel/
```
and supports multiple CPU architectures with dedicated implementations and runtime CPU feature detection.

---

## Purpose and Scope

This page documents the ukernel library's core components:

- The **mmt4d** tiled matrix multiply microkernel: the main compute primitive.
- The **pack/unpack** microkernels: convert between tensor layouts.
- Architecture-specific tile function implementations:
  - x86-64 with AVX-512, AVX2
  - AArch64 with dotprod, i8mm, SME
  - RISC-V with vector extensions
- CPU feature detection via `cpu_data` bits.
- The ABI defined in `exported_bits.h`.

This coverage aims to provide a full technical understanding of the implementation, data flow, and integration of microkernels in IREE.

---

## Library Architecture and Design

The UKernel library is minimalistic and C-based, built to be self-contained without depending on IREE's runtime or compiler headers, enabling versatile embedding. All microkernels follow a *tile-function* design where a generic outer loop nest operates on tiles, and a target-specific "tile function" performs the hot inner multiplication loop.

### Tile-Function Pattern

- The **outer loops** iterate over the tiles of the output matrix, prefetch data, and arrange pointers.
- The **tile function** performs multiplication/accumulation over a fixed-size block (tile) of the matrix.
  
This division reduces code duplication by sharing outer loops across implementations and isolates critical optimizations inside tile functions.

### Runtime Selection of Tile Functions

The mmt4d entry point (`iree_uk_mmt4d_p`) selects a tile function matching the CPU architecture and features derived from runtime CPU data, allowing leveraging SIMD extensions or specialized instructions.

---

## Data Flow and Components

```mermaid
graph TD
    subgraph "Compiler IR Space"
        A1["linalg.mmt4d"]
        A2["linalg.pack / linalg.unpack"]
        A1 -->|LowerToUKernels| B1["iree_codegen.ukernel.generic"]
        A2 -->|LowerToUKernels| B2["iree_codegen.ukernel.generic"]
    end

    subgraph "UKernel Runtime C"
        B1 --> C1["exported_bits.h (Flags / ABI)"]
        B2 --> C1
        C1 --> C2["iree_uk_mmt4d_p (Core Entry)"]

        C2 --> C3{"iree_uk_mmt4d_select_tile_func_arch()"}
        
        C3 -- "AVX-512 target" --> D1["x86_64 AVX-512 tile functions"]
        C3 -- "ARM i8mm/dotprod" --> D2["arm_64 i8mm & dotprod tile functions"]
        C3 -- "RISC-V vector" --> D3["riscv_64 vector tile functions"]

        D1 --> E1["Inner arithmetic loops (SIMD intrinsics)"]
        D2 --> E2["Inner arithmetic loops (NEON/SME instructions)"]
        D3 --> E3["Inner arithmetic loops (RVV intrinsics)"]
    end
```

- The compiler lowers high-level matrix multiply and pack/unpack ops into a generic ukernel interface.
- The exported_bits.h file defines the flags and types shared across compiler and runtime.
- The runtime entry `iree_uk_mmt4d_p` validates params, selects, and runs the tile function.
- Architecture-specific implementations provide optimized tile functions using SIMD intrinsics.

Sources:  
`runtime/src/iree/builtins/ukernel/mmt4d.c:7-142`,  
`runtime/src/iree/builtins/ukernel/exported_bits.h`,  
`compiler/src/iree/compiler/Codegen/Common/CPU/CPULowerToUKernels.cpp`,  
`runtime/src/iree/builtins/ukernel/arch/x86_64/mmt4d_x86_64_avx512_base.c:10-60`,  
`runtime/src/iree/builtins/ukernel/arch/arm_64/mmt4d_arm_64_entry_point.c:7-65`

---

## Matrix Multiplication Microkernel (mmt4d)

### Overview

The mmt4d microkernel provides tiled matrix multiplication of 4D tensors, where the outer two dimensions tile the matrix grid and the inner two dimensions define tile sizes M0xN0 to multiply:

- Matrices are tiled into shape `[M, N, M0, N0]`
- The inner multiplication loop traverses the K dimension split similarly as `[K, K0]`
- The operation computes:  
  ```
  Out[m, n, :, :] += sum_k (Lhs[m, k, :, :] * Rhs[n, k, :, :])
  ```
- Supports accumulation flags and skips intermediate rounding for numeric formats like FP16.

### Validation and Parameters

The microkernel validates critical constraints for correctness and alignment:

- Tile sizes M0, N0, and K0 must be within unsigned 16-bit ranges and power-of-two aligned.
- Element counts and strides must align byte-wise with element types.
- The output element type must be at least 8 bits (no sub-byte output).
  
This is enforced by `iree_uk_mmt4d_validate` [mmt4d.c:12-47].

### Generic Outer Loops

The function `iree_uk_mmt4d_using_tile_func()` executes outer loops on M and N and calls the tile function for each tile:

- Manages pointer arithmetic with strides adjusted for element size and bit widths.
- Includes software prefetching hints targeting L1 and L3 cache on ARM and x86_64 for improved performance.

The inner tile function then computes one tile's multiplication with the hot loop on K.

### Entry Point

`iree_uk_mmt4d_p()` is the public entry, performing param validation, early returns on trivial cases, tile function selection, and launching the tile kernel [mmt4d.c:116-142]:

```c
void iree_uk_mmt4d_p(const iree_uk_mmt4d_params_t* params) {
  iree_uk_mmt4d_validate(params);

  if (iree_uk_mmt4d_early(params)) return;

  iree_uk_mmt4d_tile_func_t tile_func =
      iree_uk_mmt4d_select_tile_func_arch(params);

  if (!tile_func) {
    if (params->flags & IREE_UK_FLAG_MMT4D_ALLOW_GENERIC_FALLBACK_TILE_FUNCTION) {
      tile_func = iree_uk_mmt4d_select_tile_func_generic(params);
    } else {
      // Fail here if no tile func was found.
      IREE_UK_ASSERT(0 && "no tile function found");
    }
  }

  iree_uk_mmt4d_using_tile_func(params, tile_func);
}
```

---

## Architecture-Specific Tiles

### x86-64 (AVX-512, VNNI, AVX2)

- Implementations use AVX-512 intrinsics like `_mm512_fmadd_ps` and `_mm512_dpwssd_epi32` for floating-point and int8 dot-product variants respectively.
- Tile sizes are often 16x16 or multiples thereof.
- Specialized tile functions for BF16, FP16, F32, and s8s8s32 multiply accumulate.
  
Example: AVX-512 VNNI s8s8s32 tile uses `_mm512_dpwssd_epi32` for 16x16x2 tiles [mmt4d_x86_64_avx512_vnni.c:11-45].

### ARM64 (Dotprod, I8MM, SME, FP16FML)

- ARM64 tiles leverage NEON and SVE instruction sets.
- Separate entry points select tile functions based on CPU features in `iree_uk_mmt4d_select_tile_func_arch` [mmt4d_arm_64_entry_point.c:7-68].
- Multiple tile flags exist for fp16 full precision, bfloat16, int8 matrix multiply (I8MM), and SME vector extensions.
- Tiles are typically 8x8x8 but vary by variant.

Example: The arm_64_i8mm tile kernel uses NEON vmmlaq instruction for int8 multiplication and accumulation [mmt4d_arm_64_i8mm.c:30-96].

### RISC-V (Vector Extensions)

- RISC-V variants provide tiled matrix multiplication exploiting the vector extension (RVV).
- Tile sizes are dynamic or statically configured via CPU feature encoding.
- Supported as an optional vector expansion backend with scalable vectorization capabilities.

---

## Pack and Unpack Microkernels

The **pack** and **unpack** microkernels perform data layout transformations between linear memory and the tiled layouts required by the mmt4d kernels.

- **Pack**: Converts 2D source data into tiled 4D data with padding and optional transposes, preparing the input to mmt4d.
- **Unpack**: Converts tiled 4D output back to standard 2D layouts.

The pack implementation uses a temporary padded buffer when needed for partial tiles and optimizes the copy for single-byte padding patterns [pack.c:6-150].

The compiler splits batch dimensions of pack/unpack to prepare unit tiles [CPUPrepareUkernels.cpp].

```mermaid
graph LR
    A["Source 2D data"] -->|pack| B["Tiled 4D layout"]
    B -->|mmt4d| C["Tiled 4D accumulator"]
    C -->|unpack| D["Standard 2D result"]
```

---

## CPU Feature Detection

CPU features are detected at runtime using an internal CPU data structure exposed as a bitfield array (`cpu_data`). This enables the selection of the best tile function on the current host.

- On ARM64, feature bits like dotprod, bf16, i8mm, and SME are detected via OS aux vectors or sysctl [cpu.c:20-175].
- On x86_64, CPUID is used for features like AVX512 variants, AMX, etc.
- These bits correspond to enums and macros that map to LLVM target attributes and are used both in compiler flag resolution and runtime CPU dispatch [cpu_feature_bits.inl].

---

## Exported ABI (`exported_bits.h`)

The mechanisms for interoperability between the compiler and microkernel runtime are defined in `exported_bits.h`, which declares:

- Flags specifying operation types (e.g., `IREE_UK_FLAG_MMT4D_TYPE_F32F32F32`).
- Control flags such as `IREE_UK_FLAG_MMT4D_ACCUMULATE`.
- Masks used for extracting or setting operation parameters.

This header is included by both compiler and runtime to ensure consistent bitfield interpretation.

---

## Summary Diagram: UKernel Library Components and Code Entities

```mermaid
graph TD
    subgraph UKernel Library
      MMT4D["mmt4d (runtime/src/iree/builtins/ukernel/mmt4d.c)"]
      PACK["pack (runtime/src/iree/builtins/ukernel/pack.c)"]
      UNPACK["unpack (runtime/src/iree/builtins/ukernel/unpack.c)"]
      EXPORT_BITS["exported_bits.h (runtime/src/iree/builtins/ukernel/exported_bits.h)"]
      CPU_DETECT["cpu.c (runtime/src/iree/base/internal/cpu.c)"]
    end

    subgraph Arch Specific Tiles
       X86_AVX512["x86_64 AVX-512 (arch/x86_64/mmt4d_x86_64_avx512_base.c)"]
       X86_VNNI["x86_64 AVX-512 VNNI (arch/x86_64/mmt4d_x86_64_avx512_vnni.c)"]
       ARM_I8MM["arm_64 i8mm (arch/arm_64/mmt4d_arm_64_i8mm.c)"]
       ARM_ENTRY["arm_64 entry point (arch/arm_64/mmt4d_arm_64_entry_point.c)"]
       RISCV["riscv_64 (runtime/src/iree/builtins/ukernel/arch/riscv_64/)"]
    end

    CPU_DETECT --> ARM_ENTRY
    ARM_ENTRY --> ARM_I8MM
    MMT4D --> X86_AVX512
    MMT4D --> X86_VNNI
    MMT4D --> ARM_ENTRY
    MMT4D --> RISCV
    MMT4D --> EXPORT_BITS
    PACK --> EXPORT_BITS
    UNPACK --> EXPORT_BITS
```

---

## References and Sources

- Core mmt4d microkernel implementation, selection, and validation: `runtime/src/iree/builtins/ukernel/mmt4d.c` [1-142]()
- Architecture-specific tile function examples:  
  - x86_64 AVX-512 base: `arch/x86_64/mmt4d_x86_64_avx512_base.c` [10-160]()  
  - x86_64 AVX-512 VNNI: `arch/x86_64/mmt4d_x86_64_avx512_vnni.c` [11-135]()  
  - ARM64 i8mm: `arch/arm_64/mmt4d_arm_64_i8mm.c` [30-174]()  
  - ARM64 tile function selection: `arch/arm_64/mmt4d_arm_64_entry_point.c` [7-68]()
- Pack/unpack kernels:  
  - `pack.c` [1-150]()  
  - `unpack.c` (not shown but similar)
- CPU feature detection: `runtime/src/iree/base/internal/cpu.c` [10-175]()
- CPU feature bit definitions: `runtime/src/iree/schemas/cpu_feature_bits.inl` [50-140]()
- Compiler lowering passes to ukernels (for context):  
  - `compiler/src/iree/compiler/Codegen/Common/CPU/CPULowerToUKernels.cpp`
- Benchmark and test harnesses for mmt4d:  
  - `tools/mmt4d_benchmark.c`  
  - `tools/mmt4d_test.c`

---

This comprehensive overview captures the detailed implementation and integration of the ukernel microkernel library in IREE, enabling efficient, portable CPU matrix multiplication and data management optimized per architecture.

---

# Page: Compiler Pipelines and Input Frontends

# Compiler Pipelines and Input Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/plugins/input/StableHLO/Conversion/ConvertCollectives.cpp](compiler/plugins/input/StableHLO/Conversion/ConvertCollectives.cpp)
- [compiler/plugins/input/StableHLO/Conversion/LegalizeControlFlow.cpp](compiler/plugins/input/StableHLO/Conversion/LegalizeControlFlow.cpp)
- [compiler/plugins/input/StableHLO/Conversion/LegalizeShapeComputations.cpp](compiler/plugins/input/StableHLO/Conversion/LegalizeShapeComputations.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Passes.h](compiler/plugins/input/StableHLO/Conversion/Passes.h)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/BUILD.bazel](compiler/plugins/input/StableHLO/Conversion/Preprocessing/BUILD.bazel)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/CMakeLists.txt](compiler/plugins/input/StableHLO/Conversion/Preprocessing/CMakeLists.txt)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/DotGeneralToDot.cpp](compiler/plugins/input/StableHLO/Conversion/Preprocessing/DotGeneralToDot.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/GatherToTorchIndexSelect.cpp](compiler/plugins/input/StableHLO/Conversion/Preprocessing/GatherToTorchIndexSelect.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/StableHLOToStableHLO.cpp](compiler/plugins/input/StableHLO/Conversion/Preprocessing/StableHLOToStableHLO.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/UnfuseBatchNorm.cpp](compiler/plugins/input/StableHLO/Conversion/Preprocessing/UnfuseBatchNorm.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/test/stablehlo_to_stablehlo.mlir](compiler/plugins/input/StableHLO/Conversion/Preprocessing/test/stablehlo_to_stablehlo.mlir)
- [compiler/plugins/input/StableHLO/Conversion/StableHLOToIREEInputDialects.cpp](compiler/plugins/input/StableHLO/Conversion/StableHLOToIREEInputDialects.cpp)
- [compiler/plugins/input/StableHLO/Conversion/StableHLOToLinalgExt.cpp](compiler/plugins/input/StableHLO/Conversion/StableHLOToLinalgExt.cpp)
- [compiler/plugins/input/StableHLO/Conversion/test/stablehlo_to_linalg_ext.mlir](compiler/plugins/input/StableHLO/Conversion/test/stablehlo_to_linalg_ext.mlir)
- [compiler/plugins/input/TOSA/InputConversion/Converti48Toi64.cpp](compiler/plugins/input/TOSA/InputConversion/Converti48Toi64.cpp)
- [compiler/plugins/input/TOSA/InputConversion/StripSignedness.cpp](compiler/plugins/input/TOSA/InputConversion/StripSignedness.cpp)
- [compiler/plugins/input/TOSA/InputConversion/TosaToLinalgExt.cpp](compiler/plugins/input/TOSA/InputConversion/TosaToLinalgExt.cpp)
- [compiler/plugins/input/TOSA/PluginRegistration.cpp](compiler/plugins/input/TOSA/PluginRegistration.cpp)
- [compiler/plugins/input/Torch/CMakeLists.txt](compiler/plugins/input/Torch/CMakeLists.txt)
- [compiler/plugins/input/Torch/InputConversion/BindSymbolicShapes.cpp](compiler/plugins/input/Torch/InputConversion/BindSymbolicShapes.cpp)
- [compiler/plugins/input/Torch/InputConversion/ConvertTorchUnstructuredToLinalgExt.cpp](compiler/plugins/input/Torch/InputConversion/ConvertTorchUnstructuredToLinalgExt.cpp)
- [compiler/plugins/input/Torch/InputConversion/test/bind_symbolic_shapes.mlir](compiler/plugins/input/Torch/InputConversion/test/bind_symbolic_shapes.mlir)
- [compiler/plugins/input/Torch/InputConversion/test/unstructured_linalg_ext.mlir](compiler/plugins/input/Torch/InputConversion/test/unstructured_linalg_ext.mlir)
- [compiler/plugins/input/Torch/torch-mlir-dialects/CMakeLists.txt](compiler/plugins/input/Torch/torch-mlir-dialects/CMakeLists.txt)
- [compiler/plugins/input/Torch/torch-mlir/CMakeLists.txt](compiler/plugins/input/Torch/torch-mlir/CMakeLists.txt)
- [compiler/plugins/iree_compiler_plugin.cmake](compiler/plugins/iree_compiler_plugin.cmake)
- [compiler/plugins/target/Local/BUILD.bazel](compiler/plugins/target/Local/BUILD.bazel)
- [compiler/plugins/target/Local/CMakeLists.txt](compiler/plugins/target/Local/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/RewriteFft.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/RewriteFft.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/integer_divisibility.mlir](compiler/src/iree/compiler/Dialect/Util/Transforms/test/integer_divisibility.mlir)
- [compiler/src/iree/compiler/Pipelines/BUILD.bazel](compiler/src/iree/compiler/Pipelines/BUILD.bazel)
- [compiler/src/iree/compiler/Pipelines/CMakeLists.txt](compiler/src/iree/compiler/Pipelines/CMakeLists.txt)
- [compiler/src/iree/compiler/Pipelines/Options.cpp](compiler/src/iree/compiler/Pipelines/Options.cpp)
- [compiler/src/iree/compiler/Pipelines/Options.h](compiler/src/iree/compiler/Pipelines/Options.h)
- [compiler/src/iree/compiler/Pipelines/Pipelines.cpp](compiler/src/iree/compiler/Pipelines/Pipelines.cpp)
- [compiler/src/iree/compiler/PluginAPI/Config/BUILD.bazel](compiler/src/iree/compiler/PluginAPI/Config/BUILD.bazel)
- [compiler/src/iree/compiler/Preprocessing/Common/BUILD.bazel](compiler/src/iree/compiler/Preprocessing/Common/BUILD.bazel)
- [compiler/src/iree/compiler/Preprocessing/Common/CMakeLists.txt](compiler/src/iree/compiler/Preprocessing/Common/CMakeLists.txt)
- [compiler/src/iree/compiler/Preprocessing/Common/MakeSingleDispatchForFunction.cpp](compiler/src/iree/compiler/Preprocessing/Common/MakeSingleDispatchForFunction.cpp)
- [compiler/src/iree/compiler/Preprocessing/Common/Passes.h](compiler/src/iree/compiler/Preprocessing/Common/Passes.h)
- [compiler/src/iree/compiler/Preprocessing/Common/Passes.td](compiler/src/iree/compiler/Preprocessing/Common/Passes.td)
- [compiler/src/iree/compiler/Preprocessing/Common/TransposeMatmul.cpp](compiler/src/iree/compiler/Preprocessing/Common/TransposeMatmul.cpp)
- [compiler/src/iree/compiler/Preprocessing/Common/test/BUILD.bazel](compiler/src/iree/compiler/Preprocessing/Common/test/BUILD.bazel)
- [compiler/src/iree/compiler/Preprocessing/Common/test/CMakeLists.txt](compiler/src/iree/compiler/Preprocessing/Common/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Preprocessing/Common/test/attr_based_pipeline.mlir](compiler/src/iree/compiler/Preprocessing/Common/test/attr_based_pipeline.mlir)
- [compiler/src/iree/compiler/Preprocessing/Common/test/transpose_matmul.mlir](compiler/src/iree/compiler/Preprocessing/Common/test/transpose_matmul.mlir)
- [compiler/src/iree/compiler/Preprocessing/Passes.cpp](compiler/src/iree/compiler/Preprocessing/Passes.cpp)
- [compiler/src/iree/compiler/Tools/BUILD.bazel](compiler/src/iree/compiler/Tools/BUILD.bazel)
- [compiler/src/iree/compiler/Tools/CMakeLists.txt](compiler/src/iree/compiler/Tools/CMakeLists.txt)
- [compiler/src/iree/compiler/Tools/init_compiler_modules.h](compiler/src/iree/compiler/Tools/init_compiler_modules.h)
- [compiler/src/iree/compiler/Tools/init_dialects.h](compiler/src/iree/compiler/Tools/init_dialects.h)
- [compiler/src/iree/compiler/Tools/init_iree_dialects.h](compiler/src/iree/compiler/Tools/init_iree_dialects.h)
- [compiler/src/iree/compiler/Tools/init_iree_passes.h](compiler/src/iree/compiler/Tools/init_iree_passes.h)
- [compiler/src/iree/compiler/Tools/init_llvmir_translations.h](compiler/src/iree/compiler/Tools/init_llvmir_translations.h)
- [compiler/src/iree/compiler/Tools/init_mlir_dialects.h](compiler/src/iree/compiler/Tools/init_mlir_dialects.h)
- [compiler/src/iree/compiler/Tools/init_mlir_passes.h](compiler/src/iree/compiler/Tools/init_mlir_passes.h)
- [compiler/src/iree/compiler/Tools/init_passes.h](compiler/src/iree/compiler/Tools/init_passes.h)

</details>



The IREE compiler is designed as a staged compilation pipeline that transforms high-level machine learning models, represented in various input dialects, into efficient, executable artifacts for a wide range of hardware backends. The pipeline spans input conversion, global optimizations, dispatch region formation, and lowering to the Hardware Abstraction Layer (HAL) dialect, which is then compiled to device-specific executables.

This page provides a high-level overview of this compiler pipeline flow and the key input frontends, connecting the beginning stages of model ingestion through to final executable emission. For detailed descriptions of each stage and their individual passes, please refer to the child pages listed below.

## High-Level Compilation Flow

The overall compilation flow is orchestrated primarily in the file `Pipelines.cpp`, which coordinates phases in sequence:

- **Input Frontends:** Conversion of input dialects like StableHLO, Torch (tm_tensor), and TOSA into IREE’s internal dialects.
- **ABI Wrapping:** Generation of runtime ABI wrappers around entry points.
- **Global Optimization:** Program-wide optimizations including constant expression hoisting and transpose propagation.
- **Dispatch Creation:** Partitioning optimized IR into dispatch regions representing kernels.
- **HAL Lowering and Executable Compilation:** Lowering dispatch regions to the HAL dialect and compiling HAL executables into hardware-specific binaries.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Input Source Dialects"
        SHLO["StableHLO"]
        TOSA["TOSA"]
        TORCH["Torch (tm_tensor)"]
    end

    subgraph "IREE Compiler Pipeline (compiler/src/iree/compiler/Pipelines/Pipelines.cpp)"
        InputConv["InputConversion::buildCommonInputConversionPassPipeline"]
        ABIWrap["IREE::ABI::buildTransformPassPipeline"]
        GlobalOpt["GlobalOptimization::buildGlobalOptimizationPassPipeline"]
        DispatchCreate["DispatchCreation::buildDispatchCreationPassPipeline"]
        HALLower["IREE::HAL::buildHALTransformPassPipeline"]
    end

    subgraph "Executable Artifacts"
        VMBytecode["VM Bytecode (.vmfb)"]
    end

    SHLO --> InputConv
    TOSA --> InputConv
    TORCH --> InputConv

    InputConv --> ABIWrap
    ABIWrap --> GlobalOpt
    GlobalOpt --> DispatchCreate
    DispatchCreate --> HALLower
    HALLower --> VMBytecode

    style InputConv stroke-dasharray: 5 5
    style GlobalOpt stroke-dasharray: 5 5
```

*Note:* Dashed edges indicate that the pass pipelines at these stages have configurable or optional paths.

**Sources:** [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:77-180]()

## Input Frontends and Legalization

IREE's input system supports multiple MLIR dialects as frontends. These frontends ingest models from popular ML frameworks and convert them to the internal IREE dialects for subsequent compiler processing.

- **Supported Dialects:** StableHLO, TOSA, and Torch input dialects (including `tm_tensor`) are supported either statically or via plugins.
- **InputDialectOptions:** This struct contains the command-line options and flags controlling which input dialect pipeline to activate. It supports `"none"`, `"auto"` (auto-detect), and plugin variants.
- **Type Demotion and Promotion:** Early passes can demote types such as `i64` to `i32`, `f64` to `f32`, or promote `f16`/`bf16` to `f32` before major optimization phases to improve compatibility and efficiency on targets.

Input conversion is primarily driven by calls such as `InputConversion::createAutoInputConversionPipelinePass` for auto-detect scenarios or plugin-specific extensions.

**Sources:** [compiler/src/iree/compiler/Pipelines/Options.cpp:73-127](), [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:92-142]()

## Global Optimization and Preprocessing

Before partitioning into dispatches, the compiler applies global optimization passes to simplify and optimize tensor computations across the entire module.

- **Preprocessing Passes:** Include various transforms such as padding for hardware intrinsics, convolution layout conversions, folding transpose operations, and converting certain ops into more efficient forms.
- **Optimization Pipeline:** Implements passes for constant expression hoisting (moving latent constants into globals), transpose propagation for efficient layout transformations, numeric precision reductions, aggressive simplifications, and fusion opportunities.
- **Materialize Homogeneous Encodings:** When targeting a single device, logical tensor encodings are converted into concrete physical layouts for hardware efficiency.

The preprocessing pipeline can be customized via options, supporting textual pipeline specifications, Transform dialect specs, or PDL pattern files.

For in-depth coverage, see the child page [Global Optimization and Preprocessing](#6.1).

**Sources:** [compiler/src/iree/compiler/Preprocessing/Passes.cpp:97-115](), [compiler/src/iree/compiler/Preprocessing/Common/Passes.td:11-175]()

## Dispatch Creation and Flow-to-Stream Lowering

Following global optimizations, IREE breaks down the model into dispatch regions:

- **Flow Dialect:** Represents dispatch regions as dataflow graphs with tensor transfer semantics.
- **Stream Dialect:** Extends Flow by introducing explicit asynchronous control and resource management, supporting overlapped execution and scheduling constraints.
- **Single Dispatch:** For simple or testing scenarios, entire functions can be wrapped into a single dispatch to simplify execution.

This stage is crucial for mapping the computation onto the runtime execution model and preparing it for device lowering.

**Sources:** [compiler/src/iree/compiler/Preprocessing/Common/Passes.td:111-112](), [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:140-172]()

## HAL Lowering and Executable Compilation

The final lowering stage converts the Stream IR into the Hardware Abstraction Layer (HAL) dialect, which abstracts over diverse hardware targets.

- **Materialize Interfaces:** Defines the ABI between generated dispatches and the runtime.
- **Target Backends:** Include specialized pipelines and plugins for GPU (e.g., ROCm, CUDA), CPU (LLVM CPU), and other accelerators.
- **Executable Generation:** Translates HAL executables into physical binaries like PTX (CUDA), SPIR-V (Vulkan), or LLVM object files, packaged into VM bytecode archives.

For detailed information, see the child page [HAL Executable Compilation and Target Plugins](#6.2).

**Sources:** [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:26-38]()

## Compiler CLI Tools

IREE ships with a set of command-line tools that implement or interact with the compiler pipeline:

- **`iree-compile`:** The primary tool driving the multiple pipeline phases from input to executable output.
- **`iree-opt`:** A utility to run individual or combined MLIR passes for testing and debugging.
- **Other Utilities:** Including module dumping, checking, benchmarking, and runtime wrappers.

The `iree-compile` tool links closely to the global pipeline options and the internal compilation driver.

For more details, see the child page [Compiler CLI Tools](#6.4).

### CLI to Pipeline Mapping Diagram

```mermaid
graph LR
    subgraph "CLI Layer"
        IREECompile["iree-compile"]
        GlobalOpts["GlobalPipelineOptions"]
    end

    subgraph "Driver and Option Binding"
        CompilerDriver["CompilerDriver.cpp"]
        OptionsBinder["OptionsBinder"]
    end

    subgraph "Pipeline Construction"
        PipelineMain["buildIREEPrecompileTransformPassPipeline"]
        GlobalOptimizationPipe["buildGlobalOptimizationPassPipeline"]
    end

    IREECompile --> CompilerDriver
    GlobalOpts --> OptionsBinder
    OptionsBinder --> CompilerDriver
    CompilerDriver --> PipelineMain
    PipelineMain --> GlobalOptimizationPipe
```

**Sources:** [compiler/src/iree/compiler/Pipelines/Options.cpp:22-56](), [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:77-87]()

---

This high-level overview should complement the detailed descriptions of individual compiler stages and passes. Refer to the following child pages for comprehensive insights:

- [Global Optimization and Preprocessing](#6.1)
- [HAL Executable Compilation and Target Plugins](#6.2)
- [SPIRV Backend](#6.3)
- [Compiler CLI Tools](#6.4)

**Sources Summary:**

- [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:7-180]()
- [compiler/src/iree/compiler/Pipelines/Options.cpp:7-150]()
- [compiler/src/iree/compiler/Pipelines/Options.h:7-171]()
- [compiler/src/iree/compiler/Preprocessing/Passes.cpp:6-115]()
- [compiler/src/iree/compiler/Preprocessing/Common/Passes.td:1-175]()
- [compiler/src/iree/compiler/Preprocessing/Common/Passes.cpp:18]()

---

# Page: Global Optimization and Preprocessing

# Global Optimization and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/plugins/input/Torch/InputConversion/FuncConversion.cpp](compiler/plugins/input/Torch/InputConversion/FuncConversion.cpp)
- [compiler/plugins/input/Torch/InputConversion/test/func_conversion.mlir](compiler/plugins/input/Torch/InputConversion/test/func_conversion.mlir)
- [compiler/src/iree/compiler/Bindings/Native/Transforms/ConvertStreamableOps.cpp](compiler/src/iree/compiler/Bindings/Native/Transforms/ConvertStreamableOps.cpp)
- [compiler/src/iree/compiler/Bindings/Native/Transforms/WrapEntryPoints.cpp](compiler/src/iree/compiler/Bindings/Native/Transforms/WrapEntryPoints.cpp)
- [compiler/src/iree/compiler/Bindings/Native/Transforms/test/wrap_entry_points.mlir](compiler/src/iree/compiler/Bindings/Native/Transforms/test/wrap_entry_points.mlir)
- [compiler/src/iree/compiler/Bindings/Native/Transforms/test/wrap_entry_points_coarse_fences.mlir](compiler/src/iree/compiler/Bindings/Native/Transforms/test/wrap_entry_points_coarse_fences.mlir)
- [compiler/src/iree/compiler/Bindings/TFLite/Transforms/WrapEntryPoints.cpp](compiler/src/iree/compiler/Bindings/TFLite/Transforms/WrapEntryPoints.cpp)
- [compiler/src/iree/compiler/ConstEval/BUILD.bazel](compiler/src/iree/compiler/ConstEval/BUILD.bazel)
- [compiler/src/iree/compiler/ConstEval/CMakeLists.txt](compiler/src/iree/compiler/ConstEval/CMakeLists.txt)
- [compiler/src/iree/compiler/ConstEval/JitGlobals.cpp](compiler/src/iree/compiler/ConstEval/JitGlobals.cpp)
- [compiler/src/iree/compiler/ConstEval/Passes.h](compiler/src/iree/compiler/ConstEval/Passes.h)
- [compiler/src/iree/compiler/ConstEval/Passes.td](compiler/src/iree/compiler/ConstEval/Passes.td)
- [compiler/src/iree/compiler/ConstEval/Runtime.cpp](compiler/src/iree/compiler/ConstEval/Runtime.cpp)
- [compiler/src/iree/compiler/ConstEval/Runtime.h](compiler/src/iree/compiler/ConstEval/Runtime.h)
- [compiler/src/iree/compiler/ConstEval/test/BUILD.bazel](compiler/src/iree/compiler/ConstEval/test/BUILD.bazel)
- [compiler/src/iree/compiler/ConstEval/test/CMakeLists.txt](compiler/src/iree/compiler/ConstEval/test/CMakeLists.txt)
- [compiler/src/iree/compiler/ConstEval/test/compile_regressions.mlir](compiler/src/iree/compiler/ConstEval/test/compile_regressions.mlir)
- [compiler/src/iree/compiler/ConstEval/test/failing.mlir](compiler/src/iree/compiler/ConstEval/test/failing.mlir)
- [compiler/src/iree/compiler/ConstEval/test/jit_globals.mlir](compiler/src/iree/compiler/ConstEval/test/jit_globals.mlir)
- [compiler/src/iree/compiler/ConstEval/test/scalar_values.mlir](compiler/src/iree/compiler/ConstEval/test/scalar_values.mlir)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/ExportBenchmarkFuncs.cpp](compiler/src/iree/compiler/Dialect/Flow/Transforms/ExportBenchmarkFuncs.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/InsertDispatchDebugTargets.cpp](compiler/src/iree/compiler/Dialect/Flow/Transforms/InsertDispatchDebugTargets.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/VerifyInputLegality.cpp](compiler/src/iree/compiler/Dialect/Flow/Transforms/VerifyInputLegality.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/test/export_benchmark_funcs.mlir](compiler/src/iree/compiler/Dialect/Flow/Transforms/test/export_benchmark_funcs.mlir)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/test/insert_dispatch_debug_targets.mlir](compiler/src/iree/compiler/Dialect/Flow/Transforms/test/insert_dispatch_debug_targets.mlir)
- [compiler/src/iree/compiler/Dialect/Flow/Transforms/test/verify_input_ir.mlir](compiler/src/iree/compiler/Dialect/Flow/Transforms/test/verify_input_ir.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.h](compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.h)
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALTraits.h](compiler/src/iree/compiler/Dialect/HAL/IR/HALTraits.h)
- [compiler/src/iree/compiler/Dialect/HAL/IR/test/tensor_ops.mlir](compiler/src/iree/compiler/Dialect/HAL/IR/test/tensor_ops.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/VerifyDevices.cpp](compiler/src/iree/compiler/Dialect/HAL/Transforms/VerifyDevices.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Conversion/HALToStream/Patterns.cpp](compiler/src/iree/compiler/Dialect/Stream/Conversion/HALToStream/Patterns.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Conversion/HALToStream/test/abi_ops.mlir](compiler/src/iree/compiler/Dialect/Stream/Conversion/HALToStream/test/abi_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/ConvertToStream.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/ConvertToStream.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/VerifyAffinities.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/VerifyAffinities.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/VerifyAsyncAccessRanges.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/VerifyAsyncAccessRanges.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/VerifyLowerings.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/VerifyLowerings.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/convert_to_stream.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/convert_to_stream.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/verify_input.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/verify_input.mlir)
- [compiler/src/iree/compiler/Dialect/Util/Analysis/Constant/ConstExpr.cpp](compiler/src/iree/compiler/Dialect/Util/Analysis/Constant/ConstExpr.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Analysis/Constant/ConstExpr.h](compiler/src/iree/compiler/Dialect/Util/Analysis/Constant/ConstExpr.h)
- [compiler/src/iree/compiler/Dialect/Util/Analysis/Constant/OpOracle.cpp](compiler/src/iree/compiler/Dialect/Util/Analysis/Constant/OpOracle.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Analysis/Constant/OpOracle.h](compiler/src/iree/compiler/Dialect/Util/Analysis/Constant/OpOracle.h)
- [compiler/src/iree/compiler/Dialect/Util/Analysis/Explorer.h](compiler/src/iree/compiler/Dialect/Util/Analysis/Explorer.h)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/BUILD.bazel](compiler/src/iree/compiler/Dialect/Util/Transforms/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Util/Transforms/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/HoistIntoGlobals.cpp](compiler/src/iree/compiler/Dialect/Util/Transforms/HoistIntoGlobals.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/OptimizeIntArithmetic.cpp](compiler/src/iree/compiler/Dialect/Util/Transforms/OptimizeIntArithmetic.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/Passes.h](compiler/src/iree/compiler/Dialect/Util/Transforms/Passes.h)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/Passes.td](compiler/src/iree/compiler/Dialect/Util/Transforms/Passes.td)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/TestIntegerDivisibilityAnalysis.cpp](compiler/src/iree/compiler/Dialect/Util/Transforms/TestIntegerDivisibilityAnalysis.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/VerifyStructuredControlFlow.cpp](compiler/src/iree/compiler/Dialect/Util/Transforms/VerifyStructuredControlFlow.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/BUILD.bazel](compiler/src/iree/compiler/Dialect/Util/Transforms/test/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Util/Transforms/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/hoist_into_globals.mlir](compiler/src/iree/compiler/Dialect/Util/Transforms/test/hoist_into_globals.mlir)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/hoist_into_globals_linalg.mlir](compiler/src/iree/compiler/Dialect/Util/Transforms/test/hoist_into_globals_linalg.mlir)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/optimize_int_arithmetic.mlir](compiler/src/iree/compiler/Dialect/Util/Transforms/test/optimize_int_arithmetic.mlir)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/optimize_int_arithmetic_narrowing.mlir](compiler/src/iree/compiler/Dialect/Util/Transforms/test/optimize_int_arithmetic_narrowing.mlir)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/test_integer_divisibility_analysis.mlir](compiler/src/iree/compiler/Dialect/Util/Transforms/test/test_integer_divisibility_analysis.mlir)
- [compiler/src/iree/compiler/DispatchCreation/MaterializeDefaultWorkgroupCountRegion.cpp](compiler/src/iree/compiler/DispatchCreation/MaterializeDefaultWorkgroupCountRegion.cpp)
- [compiler/src/iree/compiler/DispatchCreation/test/convert_region_to_workgroups.mlir](compiler/src/iree/compiler/DispatchCreation/test/convert_region_to_workgroups.mlir)
- [compiler/src/iree/compiler/ExternalInterfaces/BUILD.bazel](compiler/src/iree/compiler/ExternalInterfaces/BUILD.bazel)
- [compiler/src/iree/compiler/ExternalInterfaces/CMakeLists.txt](compiler/src/iree/compiler/ExternalInterfaces/CMakeLists.txt)
- [compiler/src/iree/compiler/ExternalInterfaces/Interfaces.cpp](compiler/src/iree/compiler/ExternalInterfaces/Interfaces.cpp)
- [compiler/src/iree/compiler/ExternalInterfaces/UtilExternalModels.cpp](compiler/src/iree/compiler/ExternalInterfaces/UtilExternalModels.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/BUILD.bazel](compiler/src/iree/compiler/GlobalOptimization/BUILD.bazel)
- [compiler/src/iree/compiler/GlobalOptimization/CMakeLists.txt](compiler/src/iree/compiler/GlobalOptimization/CMakeLists.txt)
- [compiler/src/iree/compiler/GlobalOptimization/ConvertStridedContractionToContraction.cpp](compiler/src/iree/compiler/GlobalOptimization/ConvertStridedContractionToContraction.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/DecomposeConcat.cpp](compiler/src/iree/compiler/GlobalOptimization/DecomposeConcat.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/DetachElementwiseFromNamedOps.cpp](compiler/src/iree/compiler/GlobalOptimization/DetachElementwiseFromNamedOps.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/ExpandTensorShapes.cpp](compiler/src/iree/compiler/GlobalOptimization/ExpandTensorShapes.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/FuseDequantizationMatmul.cpp](compiler/src/iree/compiler/GlobalOptimization/FuseDequantizationMatmul.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/InferNumericNarrowing.cpp](compiler/src/iree/compiler/GlobalOptimization/InferNumericNarrowing.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/Interfaces/BUILD.bazel](compiler/src/iree/compiler/GlobalOptimization/Interfaces/BUILD.bazel)
- [compiler/src/iree/compiler/GlobalOptimization/Interfaces/CMakeLists.txt](compiler/src/iree/compiler/GlobalOptimization/Interfaces/CMakeLists.txt)
- [compiler/src/iree/compiler/GlobalOptimization/Interfaces/HoistableTypeInterface.cpp](compiler/src/iree/compiler/GlobalOptimization/Interfaces/HoistableTypeInterface.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/Interfaces/Interfaces.cpp](compiler/src/iree/compiler/GlobalOptimization/Interfaces/Interfaces.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/MaterializeHomogeneousEncodings.cpp](compiler/src/iree/compiler/GlobalOptimization/MaterializeHomogeneousEncodings.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/OptimizeNumerics.cpp](compiler/src/iree/compiler/GlobalOptimization/OptimizeNumerics.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/Passes.cpp](compiler/src/iree/compiler/GlobalOptimization/Passes.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/Passes.h](compiler/src/iree/compiler/GlobalOptimization/Passes.h)
- [compiler/src/iree/compiler/GlobalOptimization/Passes.td](compiler/src/iree/compiler/GlobalOptimization/Passes.td)
- [compiler/src/iree/compiler/GlobalOptimization/PropagateLinalgTranspose.cpp](compiler/src/iree/compiler/GlobalOptimization/PropagateLinalgTranspose.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/QuantizedConvToConv.cpp](compiler/src/iree/compiler/GlobalOptimization/QuantizedConvToConv.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/QuantizedMatmulToMatmul.cpp](compiler/src/iree/compiler/GlobalOptimization/QuantizedMatmulToMatmul.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/RaiseSpecialOps.cpp](compiler/src/iree/compiler/GlobalOptimization/RaiseSpecialOps.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/RemoveZeroExtentTensors.cpp](compiler/src/iree/compiler/GlobalOptimization/RemoveZeroExtentTensors.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/Utils.cpp](compiler/src/iree/compiler/GlobalOptimization/Utils.cpp)
- [compiler/src/iree/compiler/GlobalOptimization/Utils.h](compiler/src/iree/compiler/GlobalOptimization/Utils.h)
- [compiler/src/iree/compiler/GlobalOptimization/test/BUILD.bazel](compiler/src/iree/compiler/GlobalOptimization/test/BUILD.bazel)
- [compiler/src/iree/compiler/GlobalOptimization/test/CMakeLists.txt](compiler/src/iree/compiler/GlobalOptimization/test/CMakeLists.txt)
- [compiler/src/iree/compiler/GlobalOptimization/test/detach_elementwise_from_named_ops.mlir](compiler/src/iree/compiler/GlobalOptimization/test/detach_elementwise_from_named_ops.mlir)
- [compiler/src/iree/compiler/GlobalOptimization/test/fuse_dequantization_matmul.mlir](compiler/src/iree/compiler/GlobalOptimization/test/fuse_dequantization_matmul.mlir)
- [compiler/src/iree/compiler/GlobalOptimization/test/hoist_into_globals.mlir](compiler/src/iree/compiler/GlobalOptimization/test/hoist_into_globals.mlir)
- [compiler/src/iree/compiler/GlobalOptimization/test/propagate_linalg_transpose.mlir](compiler/src/iree/compiler/GlobalOptimization/test/propagate_linalg_transpose.mlir)
- [compiler/src/iree/compiler/GlobalOptimization/test/raise_special_ops.mlir](compiler/src/iree/compiler/GlobalOptimization/test/raise_special_ops.mlir)
- [compiler/src/iree/compiler/GlobalOptimization/test/transpose_and_decompose_concat.mlir](compiler/src/iree/compiler/GlobalOptimization/test/transpose_and_decompose_concat.mlir)
- [compiler/src/iree/compiler/InputConversion/Common/IREEImportPublic.cpp](compiler/src/iree/compiler/InputConversion/Common/IREEImportPublic.cpp)
- [compiler/src/iree/compiler/InputConversion/Common/test/iree_import_public.mlir](compiler/src/iree/compiler/InputConversion/Common/test/iree_import_public.mlir)
- [compiler/src/iree/compiler/Pipelines/Options.cpp](compiler/src/iree/compiler/Pipelines/Options.cpp)
- [compiler/src/iree/compiler/Pipelines/Options.h](compiler/src/iree/compiler/Pipelines/Options.h)
- [compiler/src/iree/compiler/Pipelines/Pipelines.cpp](compiler/src/iree/compiler/Pipelines/Pipelines.cpp)
- [compiler/src/iree/compiler/Preprocessing/Common/BUILD.bazel](compiler/src/iree/compiler/Preprocessing/Common/BUILD.bazel)
- [compiler/src/iree/compiler/Preprocessing/Common/CMakeLists.txt](compiler/src/iree/compiler/Preprocessing/Common/CMakeLists.txt)
- [compiler/src/iree/compiler/Preprocessing/Common/MakeSingleDispatchForFunction.cpp](compiler/src/iree/compiler/Preprocessing/Common/MakeSingleDispatchForFunction.cpp)
- [compiler/src/iree/compiler/Preprocessing/Common/Passes.h](compiler/src/iree/compiler/Preprocessing/Common/Passes.h)
- [compiler/src/iree/compiler/Preprocessing/Common/Passes.td](compiler/src/iree/compiler/Preprocessing/Common/Passes.td)
- [compiler/src/iree/compiler/Preprocessing/Common/TransposeMatmul.cpp](compiler/src/iree/compiler/Preprocessing/Common/TransposeMatmul.cpp)
- [compiler/src/iree/compiler/Preprocessing/Common/test/BUILD.bazel](compiler/src/iree/compiler/Preprocessing/Common/test/BUILD.bazel)
- [compiler/src/iree/compiler/Preprocessing/Common/test/CMakeLists.txt](compiler/src/iree/compiler/Preprocessing/Common/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Preprocessing/Common/test/attr_based_pipeline.mlir](compiler/src/iree/compiler/Preprocessing/Common/test/attr_based_pipeline.mlir)
- [compiler/src/iree/compiler/Preprocessing/Common/test/transpose_matmul.mlir](compiler/src/iree/compiler/Preprocessing/Common/test/transpose_matmul.mlir)
- [compiler/src/iree/compiler/Preprocessing/Passes.cpp](compiler/src/iree/compiler/Preprocessing/Passes.cpp)
- [tools/test/compile_to_phase.mlir](tools/test/compile_to_phase.mlir)

</details>



The Global Optimization and Preprocessing phase within IREE's compiler pipeline is dedicated to high-level IR transformations that occur after the initial input dialect legalization but prior to dispatch region formation. The focus of this phase is to optimize the entire program globally through techniques such as encoding materialization, transpose propagation, constant expression hoisting, and just-in-time (JIT) compile-time constant evaluation. Additionally, preprocessing passes prepare the program IR to canonical forms or hardware-specific requirements for subsequent passes.

This page documents in detail the implementation, orchestration, and the set of passes involved in the Global Optimization and Preprocessing stage, including the ABI entry point wrapping and how the pipeline is orchestrated in `Pipelines.cpp`.

---

## Overview and Pipeline Orchestration

The global optimization and preprocessing passes fit within the compilation pipeline orchestrated by `iree/compiler/Pipelines/Pipelines.cpp`. The pipeline proceeds through phases:

- **Input Conversion:** Legalization from input dialects (e.g., StableHLO, Torch) producing IREE-standard IR.
- **Preprocessing:** Custom textual or transform-based preprocessing before main optimization.
- **ABI Wrapping:** Automatic generation of ABI-compatible entry point wrappers.
- **Global Optimization:** Program-wide transformations, constant evaluation, and preparation for dispatch creation.
- **Dispatch Creation:** Formation of dispatch regions and lowering to HAL executables.

The flow diagram below illustrates the passage of the MLIR module through these stages:

```mermaid
graph TD
    Input["Input IR (StableHLO/TOSA/etc.)"] --> Pre["Preprocessing Pipeline"]
    Pre --> ABI["ABI & Binding Generation"]
    ABI --> GlobalOpt["Global Optimization Pipeline"]
    GlobalOpt --> Dispatch["Dispatch Creation Pipeline"]

    subgraph Preprocessing ["Preprocessing (Preprocessing/Passes.cpp)"]
        P1["Custom Textual/Transform Pass Pipelines"]
        P2["PadToIntrinsics Pass"]
        P3["TransposeMatmul Pass"]
        P4["MakeSingleDispatchForFunction Pass"]
    end
    
    subgraph GlobalOptimization ["GlobalOptimization/Passes.cpp"]
        G1["MaterializeHomogeneousEncodings Pass"]
        G2["PropagateLinalgTranspose Pass"]
        G3["RaiseSpecialOps Pass"]
        G4["HoistIntoGlobals Pass"]
        G5["ConstEval JitGlobals Pass"]
    end

    Input -.-> P1
    P4 --> ABI
    ABI -.-> G1
    G5 --> Dispatch
```

This coordination is mainly controlled through the function `buildIREEPrecompileTransformPassPipeline` in `Pipelines.cpp`, which configures the passes based on global options and pipeline hooks [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:77-172]().

---

## Preprocessing Passes

Preprocessing is designed for early program transformations that simplify or canonicalize IR before core global optimizations.

### Custom Pass Pipeline

- Users can specify a textual pass pipeline for preprocessing via command-line strings.
- Alternatively, preprocessing recipes can be specified using transform dialect specs or PDL pattern files.
- The pipeline is built and inserted by `buildPreprocessingPassPipeline` [compiler/src/iree/compiler/Preprocessing/Passes.cpp:21-115](), which parses the options and extends passes via plugin hooks.

### Notable Preprocessing Passes

- **PadToIntrinsics:** Pads operations like matmuls/convs to hardware intrinsic multiples ensuring optimal alignment/dimensions (not fully detailed here, see related Pass sources).
- **TransposeMatmul:** Converts `linalg.matmul` into transposed variants matching backend requirements for operands.
- **MakeSingleDispatchForFunction:** Forces entire functions into single dispatch regions, useful for tiny kernels to avoid dispatch overhead.

These serve to smooth the IR before aggressive fusion, lowering, and placement of dispatches.

---

## Global Optimization Pipeline

The core global optimization pipeline is configured by the function `buildGlobalOptimizationPassPipeline` in `GlobalOptimization/Passes.cpp` [compiler/src/iree/compiler/GlobalOptimization/Passes.cpp:99-157](). It conducts extensive program-wide transformations combining multiple passes, including:

### 1. MaterializeHomogeneousEncodings Pass

- Converts logical tensor encoding attributes into physical device-specific encodings.
- Only performed if the target device is homogeneous (single type).
- Enables downstream passes to reason with concrete layouts for optimization.
- Pass constructed by `createMaterializeHomogeneousEncodingsPass`.
- Defined in `MaterializeHomogeneousEncodings.cpp` and exposed in passes.td [compiler/src/iree/compiler/GlobalOptimization/MaterializeHomogeneousEncodings.cpp:22-57](), [compiler/src/iree/compiler/GlobalOptimization/Passes.td:123-127]().

### 2. PropagateLinalgTranspose Pass

- Propagates `linalg.transpose` ops through a restricted set of operations (e.g., elementwise generics), pushing transposes closer to inputs or outputs.
- Improves fusion opportunities by merging transpose ops, reducing memory traffic.
- Controlled by flags such as `iree-global-opt-propagate-transposes`.
- Includes options for aggressive propagation through convolutions and special handling of attention ops.
- Main implementation is in `PropagateLinalgTranspose.cpp`.
- Constructed by `createPropagateLinalgTransposePass` [compiler/src/iree/compiler/GlobalOptimization/Passes.cpp:27-31](), [compiler/src/iree/compiler/GlobalOptimization/PropagateLinalgTranspose.cpp:1-169]().

### 3. RaiseSpecialOps Pass

- Legalizes or raises certain special ops for improved optimization compatibility (not detailed here but part of the global pipeline).

### 4. HoistIntoGlobals Pass

- Detects "constant expressions" which are pure computations over constants or other globals.
- Hoists these expressions into `util.global` operations scoped in `util.initializer` blocks.
- The hoisted globals avoid redundant computation at runtime and may form roots for constant evaluation.
- Controlled by `IREE::Util::createHoistIntoGlobalsPass` with hoisting size thresholds and dialect registration.
- Described in `HoistIntoGlobals.cpp` and triggered in the pipeline in `buildGlobalOptExprHoistingPassPipeline` [compiler/src/iree/compiler/GlobalOptimization/Passes.cpp:88-97](), [compiler/src/iree/compiler/Dialect/Util/Transforms/HoistIntoGlobals.cpp]().

### 5. ConstEval JitGlobals Pass

- Evaluates the hoisted global constant expressions at compile time using a JIT runtime.
- Extracts the IR of the constant initializer expressions into a standalone module.
- Compiles and runs the module via IREE's own runtime to compute concrete values.
- Replaces the original IR with the computed constants for better runtime performance.
- Defined and implemented in `ConstEval/JitGlobals.cpp` [compiler/src/iree/compiler/ConstEval/JitGlobals.cpp:30-92]().

### Supplementary Passes

- Folding of parameters import/export.
- Integer arithmetic simplifications (`createOptimizeIntArithmeticPass`).
- Quantized convolution and matmul conversions.
- Stripping debug ops.
- Expansion of tensor shapes into SSA values across the module to assist fusion.
- Erasing unused Linalg operands.
- Preparing IR to canonicalize elementwise to Linalg ops and remove unit dims.

---

## ABI Wrapping of Entry Points

After preprocessing and global optimization, but before dispatch creation, IREE generates ABI-compatible wrappers for exported functions to standardize calling conventions:

- Controlled in the "ABI" phase of the pipeline inside `Pipelines.cpp`.
- Uses `IREE::ABI::buildTransformPassPipeline()` to add passes that wrap entry points to comply with the IREE native ABI.
- If TFLite bindings support is enabled, it also adds TFLite ABI wrappers.
- Ensures consistent APIs across different runtimes and execution models.
- Entry wrapping is called when the `compileFrom` phase is before `IREEVMPipelinePhase::ABI` in the pipeline [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:148-170]().

---

## Code Entity Mapping Diagram

To bridge the natural language concepts described above to code entities in the repository:

```mermaid
classDiagram
    class GlobalOptimizationPipeline {
        +buildGlobalOptimizationPassPipeline()
        +buildGlobalOptExprHoistingPassPipeline()
    }
    class PreprocessingPipeline {
        +buildPreprocessingPassPipeline()
        +extendWithTextPipeline()
    }
    class ABIWrapper {
        +buildTransformPassPipeline() <<from IREE::ABI>>
        +buildTransformPassPipeline() <<from IREE::TFLite>>
    }
    class ConstEvalPipeline {
        +JitGlobalsPass()
        +createJitGlobalsPass()
    }
    class UtilDialect {
        +HoistIntoGlobalsPass()
    }

    GlobalOptimizationPipeline --> ConstEvalPipeline : invokes JitGlobalsPass
    GlobalOptimizationPipeline --> UtilDialect : triggers HoistIntoGlobalsPass
    PreprocessingPipeline --> GlobalOptimizationPipeline : provides preprocessed IR
    ABIWrapper --> GlobalOptimizationPipeline : follows ABI wrapping before global opt
    ABIWrapper ..> PreprocessingPipeline : after preprocessing passes
```

---

## Configuration and Options

The passes and pipelines described are configurable via compiler flags typically bound in `GlobalOptimizationOptions`, `PreprocessingOptions`, and others defined in `Pipelines/Options.h` and `Options.cpp`.

### Important Flags

| Flag                                   | Description                                                              | Location/Reference                                 |
|---------------------------------------|--------------------------------------------------------------------------|---------------------------------------------------|
| `iree-opt-const-expr-hoisting`        | Enables hoisting of constant expressions into immutable globals          | [Pipelines/Options.cpp:44-49]()                    |
| `iree-global-opt-propagate-transposes`| Enables transpose propagation pass                                       | [GlobalOptimization/Passes.cpp:27-31]()           |
| `iree-global-opt-enable-attention-v-transpose` | Enables transposition of 'v' operand of attention ops                   | [GlobalOptimization/Passes.cpp:32-35]()           |
| `iree-preprocessing-pass-pipeline`    | Specifies a custom preprocessing textual pass pipeline                   | [Pipelines/Options.cpp:148-152]()                   |
| `iree-consteval-jit-debug`             | Enables debug output during JIT evaluation of globals                    | [ConstEval/JitGlobals.cpp:41-47]()                 |

---

## Additional Notes

- The global optimization pipeline operates on the whole module aiming for global properties like shape canonicalization and fusion improvement.
- The hoisting pass for constant expressions is careful about balancing code size and hoisting to avoid too large global initializers.
- Transpose propagation pass supports configurable aggressive modes and nuanced handling through several command-line options.
- ABI wrapping is essential for entry point interface uniformity, and is modular to support multiple binding formats (native, TFLite, etc.).
- The pipeline architecture leverages MLIR's `OpPassManager` and layering of passes to produce incremental, composable transformations.

---

## Sources

- `compiler/src/iree/compiler/Pipelines/Pipelines.cpp:7-172`  
- `compiler/src/iree/compiler/GlobalOptimization/Passes.cpp:17-157`  
- `compiler/src/iree/compiler/GlobalOptimization/Passes.td:7-152`  
- `compiler/src/iree/compiler/GlobalOptimization/PropagateLinalgTranspose.cpp:1-169`  
- `compiler/src/iree/compiler/GlobalOptimization/MaterializeHomogeneousEncodings.cpp`  
- `compiler/src/iree/compiler/Dialect/Util/Transforms/HoistIntoGlobals.cpp`  
- `compiler/src/iree/compiler/ConstEval/JitGlobals.cpp:30-92`  
- `compiler/src/iree/compiler/Preprocessing/Passes.cpp:21-115`  
- `compiler/src/iree/compiler/Pipelines/Options.cpp:7-150`  
- `compiler/src/iree/compiler/Pipelines/Options.h:10-171`

---

# Page: HAL Executable Compilation and Target Plugins

# HAL Executable Compilation and Target Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/plugins/target/CUDA/BUILD.bazel](compiler/plugins/target/CUDA/BUILD.bazel)
- [compiler/plugins/target/CUDA/CMakeLists.txt](compiler/plugins/target/CUDA/CMakeLists.txt)
- [compiler/plugins/target/CUDA/CUDATarget.cpp](compiler/plugins/target/CUDA/CUDATarget.cpp)
- [compiler/plugins/target/LLVMCPU/BUILD.bazel](compiler/plugins/target/LLVMCPU/BUILD.bazel)
- [compiler/plugins/target/LLVMCPU/CMakeLists.txt](compiler/plugins/target/LLVMCPU/CMakeLists.txt)
- [compiler/plugins/target/LLVMCPU/LLVMCPUTarget.cpp](compiler/plugins/target/LLVMCPU/LLVMCPUTarget.cpp)
- [compiler/plugins/target/LLVMCPU/LLVMTargetOptions.cpp](compiler/plugins/target/LLVMCPU/LLVMTargetOptions.cpp)
- [compiler/plugins/target/LLVMCPU/LLVMTargetOptions.h](compiler/plugins/target/LLVMCPU/LLVMTargetOptions.h)
- [compiler/plugins/target/LLVMCPU/ResolveCPUAndCPUFeatures.cpp](compiler/plugins/target/LLVMCPU/ResolveCPUAndCPUFeatures.cpp)
- [compiler/plugins/target/LLVMCPU/ResolveCPUAndCPUFeatures.h](compiler/plugins/target/LLVMCPU/ResolveCPUAndCPUFeatures.h)
- [compiler/plugins/target/LLVMCPU/test/BUILD.bazel](compiler/plugins/target/LLVMCPU/test/BUILD.bazel)
- [compiler/plugins/target/LLVMCPU/test/CMakeLists.txt](compiler/plugins/target/LLVMCPU/test/CMakeLists.txt)
- [compiler/plugins/target/LLVMCPU/test/hal_target_device_attributes.mlir](compiler/plugins/target/LLVMCPU/test/hal_target_device_attributes.mlir)
- [compiler/plugins/target/LLVMCPU/test/vscale_range_validation.mlir](compiler/plugins/target/LLVMCPU/test/vscale_range_validation.mlir)
- [compiler/plugins/target/Local/LocalTarget.cpp](compiler/plugins/target/Local/LocalTarget.cpp)
- [compiler/plugins/target/MetalSPIRV/MetalSPIRVTarget.cpp](compiler/plugins/target/MetalSPIRV/MetalSPIRVTarget.cpp)
- [compiler/plugins/target/ROCM/BUILD.bazel](compiler/plugins/target/ROCM/BUILD.bazel)
- [compiler/plugins/target/ROCM/CMakeLists.txt](compiler/plugins/target/ROCM/CMakeLists.txt)
- [compiler/plugins/target/ROCM/ROCMTarget.cpp](compiler/plugins/target/ROCM/ROCMTarget.cpp)
- [compiler/plugins/target/ROCM/ROCMTargetUtils.cpp](compiler/plugins/target/ROCM/ROCMTargetUtils.cpp)
- [compiler/plugins/target/ROCM/ROCMTargetUtils.h](compiler/plugins/target/ROCM/ROCMTargetUtils.h)
- [compiler/plugins/target/ROCM/test/BUILD.bazel](compiler/plugins/target/ROCM/test/BUILD.bazel)
- [compiler/plugins/target/ROCM/test/CMakeLists.txt](compiler/plugins/target/ROCM/test/CMakeLists.txt)
- [compiler/plugins/target/ROCM/test/default_subgroup_size.mlir](compiler/plugins/target/ROCM/test/default_subgroup_size.mlir)
- [compiler/plugins/target/ROCM/test/module_target_triple.mlir](compiler/plugins/target/ROCM/test/module_target_triple.mlir)
- [compiler/plugins/target/ROCM/test/target_feature_serialization.mlir](compiler/plugins/target/ROCM/test/target_feature_serialization.mlir)
- [compiler/plugins/target/VMVX/VMVXTarget.cpp](compiler/plugins/target/VMVX/VMVXTarget.cpp)
- [compiler/plugins/target/VulkanSPIRV/VulkanSPIRVTarget.cpp](compiler/plugins/target/VulkanSPIRV/VulkanSPIRVTarget.cpp)
- [compiler/plugins/target/VulkanSPIRV/test/BUILD.bazel](compiler/plugins/target/VulkanSPIRV/test/BUILD.bazel)
- [compiler/plugins/target/VulkanSPIRV/test/CMakeLists.txt](compiler/plugins/target/VulkanSPIRV/test/CMakeLists.txt)
- [compiler/plugins/target/VulkanSPIRV/test/hal_target_device_attributes.mlir](compiler/plugins/target/VulkanSPIRV/test/hal_target_device_attributes.mlir)
- [compiler/plugins/target/VulkanSPIRV/test/target_device_features.mlir](compiler/plugins/target/VulkanSPIRV/test/target_device_features.mlir)
- [compiler/plugins/target/WebGPUSPIRV/CMakeLists.txt](compiler/plugins/target/WebGPUSPIRV/CMakeLists.txt)
- [compiler/plugins/target/WebGPUSPIRV/SPIRVToWGSL.cpp](compiler/plugins/target/WebGPUSPIRV/SPIRVToWGSL.cpp)
- [compiler/plugins/target/WebGPUSPIRV/WebGPUSPIRVTarget.cpp](compiler/plugins/target/WebGPUSPIRV/WebGPUSPIRVTarget.cpp)
- [compiler/plugins/target/WebGPUSPIRV/spirv-headers/CMakeLists.txt](compiler/plugins/target/WebGPUSPIRV/spirv-headers/CMakeLists.txt)
- [compiler/plugins/target/WebGPUSPIRV/spirv-tools/CMakeLists.txt](compiler/plugins/target/WebGPUSPIRV/spirv-tools/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALAttrs.cpp](compiler/src/iree/compiler/Dialect/HAL/IR/HALAttrs.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALAttrs.td](compiler/src/iree/compiler/Dialect/HAL/IR/HALAttrs.td)
- [compiler/src/iree/compiler/Dialect/HAL/IR/test/attributes.mlir](compiler/src/iree/compiler/Dialect/HAL/IR/test/attributes.mlir)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/BUILD.bazel](compiler/src/iree/compiler/Dialect/HAL/Transforms/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/CMakeLists.txt](compiler/src/iree/compiler/Dialect/HAL/Transforms/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/Passes.cpp](compiler/src/iree/compiler/Dialect/HAL/Transforms/Passes.cpp)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/Passes.h](compiler/src/iree/compiler/Dialect/HAL/Transforms/Passes.h)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/Passes.td](compiler/src/iree/compiler/Dialect/HAL/Transforms/Passes.td)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/test/BUILD.bazel](compiler/src/iree/compiler/Dialect/HAL/Transforms/test/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/HAL/Transforms/test/CMakeLists.txt](compiler/src/iree/compiler/Dialect/HAL/Transforms/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/HAL/Utils/BUILD.bazel](compiler/src/iree/compiler/Dialect/HAL/Utils/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/HAL/Utils/CMakeLists.txt](compiler/src/iree/compiler/Dialect/HAL/Utils/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/cuda/native_executable.c](runtime/src/iree/hal/drivers/cuda/native_executable.c)
- [runtime/src/iree/hal/drivers/cuda/native_executable.h](runtime/src/iree/hal/drivers/cuda/native_executable.h)
- [runtime/src/iree/schemas/cuda_executable_def.fbs](runtime/src/iree/schemas/cuda_executable_def.fbs)
- [runtime/src/iree/schemas/webgpu_executable_def.fbs](runtime/src/iree/schemas/webgpu_executable_def.fbs)

</details>



This page documents the IREE Hardware Abstraction Layer (HAL) executable compilation pipeline. This process transforms device-agnostic stream-level dispatch regions into device-specific binary artifacts (e.g., HSACO for ROCm, PTX/CUBIN for CUDA, or shared libraries for CPU). The compilation pipeline is extensible via a plugin architecture that enables different target backends to participate in code generation, linking, and serialization.

## HAL Executable Compilation Pipeline

The HAL executable compilation pipeline orchestrates the transition from a high-level IR representing dispatch regions and executable variants toward device-specific executable binaries. Its purpose is to take the MLIR `hal.executable` operations and produce fully lowered, linked, and serialized binaries usable by the runtime.

The pipeline is implemented primarily in `compiler/src/iree/compiler/Dialect/HAL/Transforms/Passes.cpp` and invokes backend-specific transformations through the target plugins.

### High-Level Data Flow

The compilation stages are as follows:

1. **MaterializeInterfaces**  
   This pass computes and assigns ABI-level details such as resource binding ordinals and push constant layouts for the executable variants. It constructs `hal.pipeline.layout` and `hal.executable.source` operations which encode interface metadata between host and device.  
   (Implemented in `MaterializeInterfacesPass` in [Passes.cpp:231-260]())

2. **Target-Specific HAL Executable Transforms**  
   The core lowering of executable IR into device assembly or machine-level IR, is delegated to target backends via their pass pipelines. This involves the translation of `hal.executable.variant` inner modules into binary or lower-level IR.  
   (Invoked by `TranslateExecutablesPass` in [Passes.cpp:254-268]())

3. **LinkExecutables**  
   After lowering, multiple executable variants or executables can be linked into fewer binaries. Linking reduces overhead and fosters better scheduling.  
   (Performed by `LinkExecutablesPass` in [Passes.cpp:269-278]())

4. **SerializeExecutables**  
   Finally, the binary blobs are serialized into `hal.executable.binary` ops. These binaries use FlatBuffer schemas specific to each backend target type.  
   (Implemented in `SerializeExecutablesPass` in [Passes.cpp:277-280]())

### Compilation Pass Pipeline Sequence

The pipeline is assembled using `buildHALExecutableTargetPassPipeline`, defining these transform passes:

| Pass Name                  | Role                                                                                      |
|----------------------------|-------------------------------------------------------------------------------------------|
| `MaterializeInterfacesPass`| Calculates binding ordinals and push constant layouts and creates pipeline layouts.       |
| `TranslateExecutablesPass` | Invokes backend-specific pass pipelines to lower high-level executable IR.                |
| `LinkExecutablesPass`      | Links separate executables to reduce dispatch/runtime overhead.                           |
| `SerializeExecutablesPass` | Emits final binary artifacts using FlatBuffer serialization for target-specific formats. |

**Sources:**  
* [compiler/src/iree/compiler/Dialect/HAL/Transforms/Passes.cpp:231-280]()

---

## Target Plugin Architecture

IREE’s architecture is designed to be extensible with backend-specific compilation targets implemented as plugins. Each plugin implements the common `TargetBackend` interface which encapsulates all target-specific behavior for executable compilation.

### Plugin Registration

Target plugins register themselves with the IREE compiler via CMake and internal registries. This registration enables the compiler to discover and invoke the correct backend transformations based on the requested device target.

For example, the ROCm target plugin registers using the macro `iree_compiler_register_plugin` in `compiler/plugins/target/ROCM/CMakeLists.txt`:

```cmake
iree_compiler_register_plugin(
  PLUGIN_ID hal_target_rocm
  TARGET ::ROCM
)
```

This makes the ROCm target known under the plugin ID `hal_target_rocm` and associates it with the internal `::ROCM` target backend namespace. Similar registrations exist for CUDA, LLVMCPU, VulkanSPIRV, VMVX, and MetalSPIRV targets.

**Sources:**  
* [compiler/plugins/target/ROCM/CMakeLists.txt:13-18]()

### The `TargetBackend` Interface

Each target plugin derives from the abstract base class `TargetBackend` which defines a set of essential methods:

- **`getLegacyDefaultDeviceID()`**: Returns a default device string ID for the backend.

- **`getDefaultExecutableTargets()`**: Produces a list of `ExecutableTargetAttr`s encoding the backend and configuration for executables.

- **`buildConfigurationPassPipeline()`**: Populates an MLIR pass manager with target-specific configuration passes for executable modules.

- **`buildTranslationPassPipeline()`**: Adds the core codegen passes to lower the IR into the target executable format.

- **`serializeExecutable()`**: Emits the final binary representation (often as FlatBuffer blobs) from the compiled IR for runtime consumption.

- **`getDependentDialects()`**: Registers MLIR dialects required by the backend.

These allow each target to supply its own compilation strategy, binary format, and linking behavior integrated into the overall HAL pipeline.

**Sources:**  
* [compiler/plugins/target/ROCM/ROCMTarget.cpp:149-460]()  
* [compiler/plugins/target/CUDA/CUDATarget.cpp:40-140]()  
* [compiler/plugins/target/LLVMCPU/LLVMCPUTarget.cpp:149-171]()  

---

## Concrete Target Backends

The IREE compiler ships several key HAL target backends as plugins. Each manages a codegen pipeline for a particular device or platform:

### ROCM Target (AMDGPU)

- **Purpose**: Targets AMD GPUs with the ROCm stack, generating HSACO binaries.
- **Device Bitcode Handling**: Links device-specific AMD GPU bitcode libraries (`ocml.bc`, `ockl.bc`) into modules for device library functionality.
- **Chipset Validation**: Detects and validates GPU architectures (e.g., `gfx942`) using MLIR AMDGPU utilities.
- **Pass Pipelines**: Constructs pass pipelines to lower GPU dialects to AMDGPU-compatible LLVM IR.
- **Serialization**: Wraps the final HSACO binary into either a `AMDGPUExecutableDef` or `HIPExecutableDef` FlatBuffer.  
- **Key Files**: [ROCMTarget.cpp](compiler/plugins/target/ROCM/ROCMTarget.cpp), [ROCMTargetUtils.cpp](compiler/plugins/target/ROCM/ROCMTargetUtils.cpp)

### CUDA Target (NVPTX)

- **Purpose**: Generates Nvidia GPU binaries using PTX. Supports direct embedding of PTX or assembling with `ptxas` to CUBIN.
- **`ptxas` Tool Support**: Implements logic to locate and invoke the `ptxas` compiler on the host, optionally with user-supplied parameters.
- **Libdevice Embedding**: Links the Nvidia libdevice bitcode to support math intrinsics and optimized device functions.
- **Serialization**: Encapsulates the compiled PTX or CUBIN binary within a `CUDAExecutableDef` FlatBuffer for loading.
- **Key Files**: [CUDATarget.cpp](compiler/plugins/target/CUDA/CUDATarget.cpp)  

### LLVMCPU Target

- **Purpose**: Produces executable libraries or object files targeting CPUs (x86_64, ARM AArch64, RISC-V, etc.).
- **Library Abstraction**: Generates a HAL-compatible library interface with entry points, including the `iree_hal_executable_library_query` function.
- **Builtins Linking**: Links in platform-specific builtins such as `Musl` or microkernel bitcode modules.
- **Debug Info Handling**: Supports embedding or appending debug information databases to enable debugging.
- **Static & Dynamic Output**: Can emit static libraries or dynamic shared libraries depending on configuration.
- **Key Files**: [LLVMCPUTarget.cpp](compiler/plugins/target/LLVMCPU/LLVMCPUTarget.cpp), [LLVMTargetOptions.cpp](compiler/plugins/target/LLVMCPU/LLVMTargetOptions.cpp)

### VulkanSPIRV Target

- Generates SPIR-V binaries for Vulkan backend.
- Configures target profiles and dispatch ABIs.
- Serializes SPIR-V modules with Vulkan-specific FlatBuffers.

### VMVX Target

- Lowers to VMVX bytecode suitable for the IREE VM runtime.
- Supports enabling microkernels for optimized CPU code.
- Serializes VM bytecode with embedded reflection metadata.

### MetalSPIRV Target

- Cross-compiles SPIR-V to Metal Shading Language (MSL).
- Optionally compiles MSL source to `.metallib` binaries for Apple platforms (macOS, iOS).
- Embeds compiled Metal libraries into executable FlatBuffers.

**Sources:**  
* [compiler/plugins/target/ROCM/ROCMTarget.cpp]()  
* [compiler/plugins/target/CUDA/CUDATarget.cpp]()  
* [compiler/plugins/target/LLVMCPU/LLVMCPUTarget.cpp]()  
* [compiler/plugins/target/VulkanSPIRV/VulkanSPIRVTarget.cpp]()  
* [compiler/plugins/target/VMVX/VMVXTarget.cpp]()  
* [compiler/plugins/target/MetalSPIRV/MetalSPIRVTarget.cpp]()  

---

## Data Flow: From Stream to HAL Binary

The diagram below summarizes how a dispatch region is processed by the HAL executable compilation pipeline and mapped into final device-specific binaries by the target plugins:

### Compilation Pipeline Architecture

```mermaid
graph TD
    subgraph "Stream Dialect"
        "Stream.CmdDispatch" --> "StreamToHALConversion"
    end

    subgraph "HAL Dialect (Host-side)"
        "StreamToHALConversion" --> "HAL.CommandBuffer.Dispatch"
        "HAL.CommandBuffer.Dispatch" --> "HAL.Executable"
    end

    subgraph "HAL Executable Pipeline"
        "HAL.Executable" --> "MaterializeInterfaces"
        "MaterializeInterfaces" --> "TranslateExecutables"
        "TranslateExecutables" --> "BackendCodegen"
        "BackendCodegen" --> "SerializeExecutables"
    end

    subgraph "Target Plugins (BackendCodegen)"
        "BackendCodegen" -- "ROCMTarget" --> "HSACO_Binary"
        "BackendCodegen" -- "CUDATarget" --> "PTX/CUBIN_Binary"
        "BackendCodegen" -- "LLVMCPUTarget" --> "Shared_Library/Object"
        "BackendCodegen" -- "VulkanSPIRVTarget" --> "SPIRV_Binary"
        "BackendCodegen" -- "VMVXTarget" --> "VM Bytecode"
        "BackendCodegen" -- "MetalSPIRVTarget" --> "Metal Library"
    end

    "SerializeExecutables" --> "hal.executable.binary"
```

**Sources:**  
* [compiler/src/iree/compiler/Dialect/HAL/Transforms/Passes.cpp:231-280]()  
* [compiler/src/iree/compiler/Dialect/HAL/Conversion/StreamToHAL/Patterns.cpp:42-118]()  

---

## Code Entity Mapping: Target Registration and Invocation

This diagram maps high-level target plugin IDs, CLI flag names, and the internal C++ classes responsible for compilation.

```mermaid
graph LR
    subgraph "Plugin Registration and Discovery"
        "hal_target_rocm"["hal_target_rocm Plugin ID"] --> "TargetRegistry"
        "hal_target_cuda"["hal_target_cuda Plugin ID"] --> "TargetRegistry"
        "hal_target_llvm_cpu"["hal_target_llvm_cpu Plugin ID"] --> "TargetRegistry"
        "hal_target_vulkan_spirv"["hal_target_vulkan_spirv Plugin ID"] --> "TargetRegistry"
        "hal_target_vmvx"["hal_target_vmvx Plugin ID"] --> "TargetRegistry"
        "hal_target_metal_spirv"["hal_target_metal_spirv Plugin ID"] --> "TargetRegistry"
    end

    subgraph "Target Registry"
        "TargetRegistry" --> "ROCMTargetBackend"["ROCMTargetBackend (ROCMTarget.cpp)"]
        "TargetRegistry" --> "CUDATargetBackend"["CUDATargetBackend (CUDATarget.cpp)"]
        "TargetRegistry" --> "LLVMCPUTargetBackend"["LLVMCPUTargetBackend (LLVMCPUTarget.cpp)"]
        "TargetRegistry" --> "VulkanSPIRVTargetBackend"["VulkanSPIRVTargetBackend (VulkanSPIRVTarget.cpp)"]
        "TargetRegistry" --> "VMVXTargetBackend"["VMVXTargetBackend (VMVXTarget.cpp)"]
        "TargetRegistry" --> "MetalSPIRVTargetBackend"["MetalSPIRVTargetBackend (MetalSPIRVTarget.cpp)"]
    end

    subgraph "Compilation Workflow"
        "ROCMTargetBackend" --> "buildConfigPassPipeline()"
        "CUDATargetBackend" --> "buildConfigPassPipeline()"
        "LLVMCPUTargetBackend" --> "buildConfigPassPipeline()"
        "VulkanSPIRVTargetBackend" --> "buildConfigPassPipeline()"
        "VMVXTargetBackend" --> "buildConfigPassPipeline()"
        "MetalSPIRVTargetBackend" --> "buildConfigPassPipeline()"

        "ROCMTargetBackend" --> "serializeExecutable()"
        "CUDATargetBackend" --> "serializeExecutable()"
        "LLVMCPUTargetBackend" --> "serializeExecutable()"
        "VulkanSPIRVTargetBackend" --> "serializeExecutable()"
        "VMVXTargetBackend" --> "serializeExecutable()"
        "MetalSPIRVTargetBackend" --> "serializeExecutable()"
    end
```

**Sources:**  
* [compiler/plugins/target/ROCM/ROCMTarget.cpp:144-180]()  
* [compiler/plugins/target/CUDA/CUDATarget.cpp:55-140]()  
* [compiler/plugins/target/LLVMCPU/LLVMCPUTarget.cpp:149-171]()  
* [compiler/plugins/target/VulkanSPIRV/VulkanSPIRVTarget.cpp:35-150]()  
* [compiler/plugins/target/VMVX/VMVXTarget.cpp:28-164]()  
* [compiler/plugins/target/MetalSPIRV/MetalSPIRVTarget.cpp:30-150]()  
* [compiler/plugins/target/ROCM/CMakeLists.txt:13-18]()  

---

## Key Implementation Details

### Interface Materialization

The `MaterializeInterfacesPass` analyzes the dispatch region parameters to determine the number and layout of resource bindings and push constants. It generates a `hal.pipeline.layout` resource layout that serves as the interface specification between the host driver and device kernels.

This stage ensures executable variants declare consistent and coherent bindings before lowering.

**Sources:**  
* [compiler/src/iree/compiler/Dialect/HAL/Transforms/MaterializeInterfaces.cpp]()

### Target Backend Pass Pipelines and Translation

Each target backend implements `buildConfigurationPassPipeline` and `buildTranslationPassPipeline` to insert specialized MLIR passes that lower from device-agnostic IR to target-specific kernels.

For example, ROCm lowers GPU dialects to AMDGPU LLVM IR, CUDA generates NVPTX or CUBIN binaries, LLVMCPU emits LLVM IR compiled for the host CPU, and VulkanSPIRV serializes SPIR-V modules.

### Serialization and FlatBuffer Encoding

The final step serializes executable variants into runtime-loadable formats using FlatBuffers defined in `iree/schemas/*_executable_def.fbs`.

Backend-specific builders produce the buffers:

- **ROCm**: `AMDGPUExecutableDef` or `HIPExecutableDef` schemas contain HSACO binaries.  
- **CUDA**: `CUDAExecutableDef` schemas wrap PTX or CUBIN binaries.  
- **LLVMCPU**: Embeds LLVM IR or compiled objects, potentially appending debug info.  
- **VulkanSPIRV**: Serializes binary SPIR-V modules with Vulkan-specific metadata.  
- **VMVX**: Serializes VM bytecode and reflection data.  
- **MetalSPIRV**: Embeds MSL source or compiled metallib binaries.

**Sources:**  
* [compiler/plugins/target/ROCM/ROCMTarget.cpp:430-470]()  
* [compiler/plugins/target/CUDA/CUDATarget.cpp:130-160]()  
* [compiler/plugins/target/LLVMCPU/LLVMCPUTarget.cpp:110-145]()  
* [compiler/plugins/target/VulkanSPIRV/VulkanSPIRVTarget.cpp:140-170]()  
* [compiler/plugins/target/VMVX/VMVXTarget.cpp:140-165]()  
* [compiler/plugins/target/MetalSPIRV/MetalSPIRVTarget.cpp:120-150]()  

---

# Summary

The IREE HAL executable compilation pipeline transforms dispatch regions into fully linked and serialized device-specific binary artifacts. The plugin architecture enables loading diverse hardware backend targets by registering `TargetBackend` implementations, allowing flexible and extensible support across GPU vendors (ROCm, CUDA, Vulkan), CPU architectures (LLVMCPU), and specialized runtime bytecode targets (VMVX, Metal).

This design balances modularity with LLVM/MLIR pass pipeline reuse and runtime ABI stability, ensuring that executable compilation remains scalable and maintainable as new targets and optimization passes emerge.

**Sources:**  
* Compiler HAL passes and pipeline: [compiler/src/iree/compiler/Dialect/HAL/Transforms/Passes.cpp]()  
* ROCM target backend: [compiler/plugins/target/ROCM/ROCMTarget.cpp](), [ROCMTargetUtils.cpp]()  
* CUDA target backend: [compiler/plugins/target/CUDA/CUDATarget.cpp]()  
* LLVMCPU target backend: [compiler/plugins/target/LLVMCPU/LLVMCPUTarget.cpp]()  
* VulkanSPIRV: [compiler/plugins/target/VulkanSPIRV/VulkanSPIRVTarget.cpp]()  
* VMVX target backend: [compiler/plugins/target/VMVX/VMVXTarget.cpp]()  
* MetalSPIRV: [compiler/plugins/target/MetalSPIRV/MetalSPIRVTarget.cpp]()  
* Plugin registration: [compiler/plugins/target/ROCM/CMakeLists.txt]()

---

# Page: SPIRV Backend

# SPIRV Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/BubbleUpOrdinalOps.cpp](compiler/src/iree/compiler/Codegen/Common/BubbleUpOrdinalOps.cpp)
- [compiler/src/iree/compiler/Codegen/Common/BufferizeCopyOnlyDispatches.cpp](compiler/src/iree/compiler/Codegen/Common/BufferizeCopyOnlyDispatches.cpp)
- [compiler/src/iree/compiler/Codegen/Common/CleanupBufferAllocView.cpp](compiler/src/iree/compiler/Codegen/Common/CleanupBufferAllocView.cpp)
- [compiler/src/iree/compiler/Codegen/Common/ConvertAccGEMMToGEMM.cpp](compiler/src/iree/compiler/Codegen/Common/ConvertAccGEMMToGEMM.cpp)
- [compiler/src/iree/compiler/Codegen/Common/ConvertUnsupportedFloatArith.cpp](compiler/src/iree/compiler/Codegen/Common/ConvertUnsupportedFloatArith.cpp)
- [compiler/src/iree/compiler/Codegen/Common/DecomposeAffineOps.cpp](compiler/src/iree/compiler/Codegen/Common/DecomposeAffineOps.cpp)
- [compiler/src/iree/compiler/Codegen/Common/DecomposePackUnPackOps.cpp](compiler/src/iree/compiler/Codegen/Common/DecomposePackUnPackOps.cpp)
- [compiler/src/iree/compiler/Codegen/Common/FlattenMemRefSubspan.cpp](compiler/src/iree/compiler/Codegen/Common/FlattenMemRefSubspan.cpp)
- [compiler/src/iree/compiler/Codegen/Common/FoldSplitReductionAndWorkgroupMappingLoops.cpp](compiler/src/iree/compiler/Codegen/Common/FoldSplitReductionAndWorkgroupMappingLoops.cpp)
- [compiler/src/iree/compiler/Codegen/Common/FoldTensorExtractOp.cpp](compiler/src/iree/compiler/Codegen/Common/FoldTensorExtractOp.cpp)
- [compiler/src/iree/compiler/Codegen/Common/ForOpCanonicalization.cpp](compiler/src/iree/compiler/Codegen/Common/ForOpCanonicalization.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUTensorAlloc.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUTensorAlloc.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUTensorTile.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUTensorTile.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUTensorTileToSerialLoops.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUTensorTileToSerialLoops.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/VectorReductionToGPU.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/VectorReductionToGPU.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_pipeline.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_pipeline.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_tensor_alloc.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_tensor_alloc.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/vector_reduction_to_gpu.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/vector_reduction_to_gpu.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/decompose_boundary_pack_unpack_ops.mlir](compiler/src/iree/compiler/Codegen/Common/test/decompose_boundary_pack_unpack_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/decompose_pack_unpack_ops.mlir](compiler/src/iree/compiler/Codegen/Common/test/decompose_pack_unpack_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/hoist_unrolled_vector_extract_insert_slice.mlir](compiler/src/iree/compiler/Codegen/Common/test/hoist_unrolled_vector_extract_insert_slice.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUTileAndDistribute.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPUTileAndDistribute.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/AMDConfig.cpp](compiler/src/iree/compiler/Codegen/SPIRV/AMDConfig.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/AdrenoConfig.cpp](compiler/src/iree/compiler/Codegen/SPIRV/AdrenoConfig.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/AppleConfig.cpp](compiler/src/iree/compiler/Codegen/SPIRV/AppleConfig.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/BUILD.bazel](compiler/src/iree/compiler/Codegen/SPIRV/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/SPIRV/CMakeLists.txt](compiler/src/iree/compiler/Codegen/SPIRV/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/SPIRV/ConvertToSPIRV.cpp](compiler/src/iree/compiler/Codegen/SPIRV/ConvertToSPIRV.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/KernelConfig.cpp](compiler/src/iree/compiler/Codegen/SPIRV/KernelConfig.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/KernelConfig.h](compiler/src/iree/compiler/Codegen/SPIRV/KernelConfig.h)
- [compiler/src/iree/compiler/Codegen/SPIRV/MaliConfig.cpp](compiler/src/iree/compiler/Codegen/SPIRV/MaliConfig.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/NVIDIAConfig.cpp](compiler/src/iree/compiler/Codegen/SPIRV/NVIDIAConfig.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/Passes.h](compiler/src/iree/compiler/Codegen/SPIRV/Passes.h)
- [compiler/src/iree/compiler/Codegen/SPIRV/Passes.td](compiler/src/iree/compiler/Codegen/SPIRV/Passes.td)
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVBreakDownLargeVector.cpp](compiler/src/iree/compiler/Codegen/SPIRV/SPIRVBreakDownLargeVector.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVEmulateI64.cpp](compiler/src/iree/compiler/Codegen/SPIRV/SPIRVEmulateI64.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVFinalVectorLowering.cpp](compiler/src/iree/compiler/Codegen/SPIRV/SPIRVFinalVectorLowering.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVInitialVectorLowering.cpp](compiler/src/iree/compiler/Codegen/SPIRV/SPIRVInitialVectorLowering.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVMaterializeExecutableConditions.cpp](compiler/src/iree/compiler/Codegen/SPIRV/SPIRVMaterializeExecutableConditions.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndDistribute.cpp](compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndDistribute.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndPromote.cpp](compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndPromote.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndVectorizeToCooperativeOps.cpp](compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndVectorizeToCooperativeOps.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVVectorizeLoadStore.cpp](compiler/src/iree/compiler/Codegen/SPIRV/SPIRVVectorizeLoadStore.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/Utils.cpp](compiler/src/iree/compiler/Codegen/SPIRV/Utils.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/Utils.h](compiler/src/iree/compiler/Codegen/SPIRV/Utils.h)
- [compiler/src/iree/compiler/Codegen/SPIRV/VideoCoreConfig.cpp](compiler/src/iree/compiler/Codegen/SPIRV/VideoCoreConfig.cpp)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/BUILD.bazel](compiler/src/iree/compiler/Codegen/SPIRV/test/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/CMakeLists.txt](compiler/src/iree/compiler/Codegen/SPIRV/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/break_down_large_vector.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/break_down_large_vector.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/config_amd_matmul_cooperative_ops.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/config_amd_matmul_cooperative_ops.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/config_broadcom_conv.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/config_broadcom_conv.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/config_broadcom_matmul.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/config_broadcom_matmul.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/config_nvidia_matmul_cooperative_ops.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/config_nvidia_matmul_cooperative_ops.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/convert_to_spirv.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/convert_to_spirv.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/emulate_i64.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/emulate_i64.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/initial_vector_lowering_index_type.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/initial_vector_lowering_index_type.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/lowering_matvec.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/lowering_matvec.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/lowering_reduction.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/lowering_reduction.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/materialize_executable_conditions.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/materialize_executable_conditions.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/physical_storage_buffer_addresses.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/physical_storage_buffer_addresses.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_matmul_cooperative_ops.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_matmul_cooperative_ops.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_matmul_promotion.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_matmul_promotion.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_matmul_vectorization.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_matmul_vectorization.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_matvec.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_matvec.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_reduction_subgroup.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_reduction_subgroup.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_sub_byte_dequant.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/pipeline_sub_byte_dequant.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_distribute.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_distribute.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_distribute_scatter.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_distribute_scatter.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_distribute_sort.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_distribute_sort.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_promote_cooperative_matrix.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_promote_cooperative_matrix.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_promote_matmul.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_promote_matmul.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_vectorize_batch_matmul.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_vectorize_batch_matmul.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_vectorize_conv.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_vectorize_conv.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_vectorize_matmul.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_vectorize_matmul.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_vectorize_pooling.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_vectorize_pooling.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_vectorize_to_cooperative_ops.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/tile_and_vectorize_to_cooperative_ops.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/vectorize_conv.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/vectorize_conv.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/vectorize_elementwise_ops.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/vectorize_elementwise_ops.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/vectorize_gather.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/vectorize_gather.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/vectorize_load_store.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/vectorize_load_store.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/vectorize_matmul.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/vectorize_matmul.mlir)
- [compiler/src/iree/compiler/Codegen/SPIRV/test/vectorize_reduction.mlir](compiler/src/iree/compiler/Codegen/SPIRV/test/vectorize_reduction.mlir)

</details>



The SPIRV backend in IREE is responsible for lowering HAL executables targeting GPU architectures into SPIR-V modules suitable for Vulkan and other GPU runtimes supporting SPIR-V. It orchestrates a sophisticated MLIR lowering pipeline that transforms high-level Linalg operations and tensor representations into efficient SPIR-V dialect operations. This backend supports multiple GPU hardware targets including NVIDIA, AMD, Mali, and Adreno through specialized kernel configurations and optimizations.

---

## Pipeline Orchestration

The core entry point of the SPIR-V backend is the `SPIRVLowerExecutableTargetPass` which is implemented in `SPIRVLowerExecutableTarget.cpp` [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVLowerExecutableTarget.cpp:46-70](). This pass performs lowering from Linalg on tensors down through bufferization, loop tiling and distribution to GPU threading, vectorization, and finally SPIR-V dialect conversion.

### Pass Pipelines

Several named pass pipelines built on top of MLIR transformations structure the lowering process for different use cases and optimizations:

- **SPIRVBaseVectorize**  
  A general purpose vectorization and tiling pipeline for SPIR-V that transforms scalar and tensor operations into vector-friendly representations before conversion to SPIR-V [compiler/src/iree/compiler/Codegen/SPIRV/Passes.cpp:333-335]().

- **SPIRVCooperativeMatrix**  
  Focused on workloads that can utilize the `SPV_KHR_cooperative_matrix` extension to leverage GPU cooperative matrix operations for faster matmul and related operations [compiler/src/iree/compiler/Codegen/SPIRV/Passes.cpp:394-396]().

- **SPIRVMatmulTensorCore**  
  Targeting NVIDIA hardware Tensor Cores, this pipeline generates code using cooperative matrix types in SPIR-V tailored for tensor core acceleration [compiler/src/iree/compiler/Codegen/SPIRV/Passes.cpp:430-432]().

### Lowering Flow Overview

The lowering is orchestrated by `SPIRVLowerExecutableTargetPass` which triggers a sequence of passes corresponding to logical compilation stages:

```mermaid
graph TD
    subgraph LogicalStages["Logical Lowering Stages"]
      TargetSelection["Lowering Strategy Selection"]
      WorkgroupDistribution["Workgroup Distribution"]
      Bufferization["Bufferization"]
      VectorUnroll["Vector Unroll"]
      SPIRVConversion["SPIR-V Dialect Conversion"]
    end

    subgraph CodeEntities["Code Entities"]
      SPIRVLower["SPIRVLowerExecutableTargetPass"]
      TileDistribute["createTileAndDistributeToWorkgroupsUsingForallOpPass"]
      BufferizePasses["addIREEComprehensiveBufferizePasses"]
      InitialVectorLowering["SPIRVInitialVectorLoweringPass"]
      ConvertToSPIRVPass["createConvertToSPIRVPass"]
    end

    SPIRVLower -->|orchestrates| TargetSelection
    SPIRVLower -->|calls| TileDistribute
    SPIRVLower -->|calls| BufferizePasses
    SPIRVLower -->|calls| InitialVectorLowering
    SPIRVLower -->|calls| ConvertToSPIRVPass

    TileDistribute --> WorkgroupDistribution
    BufferizePasses --> Bufferization
    InitialVectorLowering --> VectorUnroll
    ConvertToSPIRVPass --> SPIRVConversion
```

This design cleanly separates concerns, letting specialized passes handle tiling, bufferization, vectorization, and SPIR-V lowering.

Sources:  
[compiler/src/iree/compiler/Codegen/SPIRV/SPIRVLowerExecutableTarget.cpp:46-70](),  
[compiler/src/iree/compiler/Codegen/SPIRV/Passes.cpp:122-136, 333-335, 394-396, 430-432]()

---

## Kernel Configuration for Vulkan Targets (NVIDIA, AMD, Mali, Adreno)

Kernel configuration logic in the SPIRV backend adapts the tiling parameters, workgroup sizes, and specific pipeline strategies according to the GPU hardware target to maximize performance. This is encapsulated in the `KernelConfig` implementation family.

- The common kernel configuration utility code, including helpers for convolution tiling and fused operation analysis, lives in `KernelConfig.cpp` and its header [compiler/src/iree/compiler/Codegen/SPIRV/KernelConfig.cpp:1-174](), [compiler/src/iree/compiler/Codegen/SPIRV/KernelConfig.h:1-70]().

- Specific target configurations handle hardware nuances:
  - **NVIDIAConfig.cpp** adapts to Volta/Ampere GPU architectures, emphasizing cooperative matrix and vector size tuning [compiler/src/iree/compiler/Codegen/SPIRV/NVIDIAConfig.cpp:15-30]().

  - **AMDConfig.cpp** targets RDNA architectures with heuristics for subgroup sizes and occupancy balancing [compiler/src/iree/compiler/Codegen/SPIRV/AMDConfig.cpp:15-30]().

  - **MaliConfig.cpp** and **AdrenoConfig.cpp** optimize for mobile GPUs, focusing on efficient load/store vectorization and avoiding excessive shared memory usage [compiler/src/iree/compiler/Codegen/SPIRV/MaliConfig.cpp:15-30](), [compiler/src/iree/compiler/Codegen/SPIRV/AdrenoConfig.cpp:15-30]().

The configuration code evaluates workload characteristics (e.g., convolution dimensions, vector sizes) and selects good defaults or heuristics for generating efficient kernels.

Sources:  
[compiler/src/iree/compiler/Codegen/SPIRV/KernelConfig.cpp:1-174](),  
[compiler/src/iree/compiler/Codegen/SPIRV/NVIDIAConfig.cpp:15-30](),  
[compiler/src/iree/compiler/Codegen/SPIRV/AMDConfig.cpp:15-30](),  
[compiler/src/iree/compiler/Codegen/SPIRV/MaliConfig.cpp:15-30](),  
[compiler/src/iree/compiler/Codegen/SPIRV/AdrenoConfig.cpp:15-30](),  
[compiler/src/iree/compiler/Codegen/SPIRV/KernelConfig.h:1-70]()

---

## Key Optimization Passes

### SPIRVVectorizeLoadStore

The `SPIRVVectorizeLoadStore` pass vectorizes scalar load/store operations on memrefs at the interface layer into vector accesses to improve memory bandwidth and reduce instruction count.

- It scans all uses of a memref to ensure compatibility with vectorization — only allowing vector transfer ops or GPU collaborative matrix load/store ops, rejecting operations with masks or non-minor-identity permutation maps [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVVectorizeLoadStore.cpp:47-89]().
  
- It determines the maximum vector bit-width usable (up to 128 bits = 4 floats) aligned with memref strides and uses [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVVectorizeLoadStore.cpp:92-160]().
  
- Upon suitability, it rewrites scalar load/store to vectorized forms with proper alignment and type checks for compatibility [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVVectorizeLoadStore.cpp:165-185]().

This pass significantly enhances loads and stores on GPUs capable of vector instructions.

Sources:  
[compiler/src/iree/compiler/Codegen/SPIRV/SPIRVVectorizeLoadStore.cpp:1-185]()

---

### SPIRVTileAndPromote

This pass implements tiling and promotion patterns for Linalg ops to use workgroup (shared) memory efficiently:

- It first promotes the C matrix (accumulation) operands to shared memory when appropriate, enabling better reuse and reduced global memory bandwidth [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndPromote.cpp:123-147]().
  
- Then, it tiles reduction loops at the workgroup level and distributes parallel loops across invocations, improving parallelism and load balancing [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndPromote.cpp:46-53, 59-77]().
  
- The pass applies canonicalization and optimization patterns to ensure clean tiled loops for later vectorization and lowering [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndPromote.cpp:166-168]().

This pass is a core building block for producing efficient workgroup-aware kernels on GPU targets.

Sources:  
[compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndPromote.cpp:1-168]()

---

### SPIRVTileAndVectorizeToCooperativeOps

To leverage hardware cooperative matrix operations (e.g., NVIDIA Tensor Cores, AMD RDNA cooperative ops), this pass tiles and vectorizes Linalg operations into specialized SPIR-V cooperative matrix instructions:

- It sets cooperative matrix shape and types on entry points via IR attributes to guide lowering [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndVectorizeToCooperativeOps.cpp:67-97]().
  
- It deduces subgroup counts needed for distributing computations and tiles Linalg ops with subgroup granularity [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndVectorizeToCooperativeOps.cpp:103-126]().
  
- The pass tiles Linalg ops marked with workgroup distribution to subgroups, vectorizing them fully to cooperative matrix vector op patterns suitable for SPIR-V lowering [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndVectorizeToCooperativeOps.cpp:128-158]().

This pipeline enables highly optimized matmul and similar operations on hardware supporting the cooperative matrix extension.

### Cooperative Matrix Lowering Path Diagram

```mermaid
graph LR
    LinalgMatmul["linalg.matmul"]
    SubgroupTiling["SPIRVTileToCooperativeOpsPass"]
    Vectorization["SPIRVVectorizeToCooperativeOpsPass"]
    SPIRVCoopMatrixOps["SPIR-V Cooperative Matrix Ops"]

    LinalgMatmul --> SubgroupTiling
    SubgroupTiling --> Vectorization
    Vectorization --> SPIRVCoopMatrixOps
```

Sources:  
[compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndVectorizeToCooperativeOps.cpp:45-158]()

---

## ConvertToSPIRV Pass

The final lowering step in the pipeline is performed by the `ConvertToSPIRV` pass:

- This pass converts high-level standard dialect operations—such as Arith, Vector, MemRef, and GPU dialects—into the SPIR-V dialect, preparing the module for backend code emission [compiler/src/iree/compiler/Codegen/SPIRV/ConvertToSPIRV.cpp:1-135]().

- It ensures conformance with SPIR-V capabilities, extensions, and ABI details such as addressing modes, memory barriers, and compute shader layout.

---

## Summary of Data Flow in SPIR-V Backend

| Stage                          | Pass / Component                       | Role / Description                                          |
|-------------------------------|--------------------------------------|-------------------------------------------------------------|
| **Strategy Selection**         | `SPIRVLowerExecutableTargetPass`     | Chooses the pipeline strategy based on target and workload. |
| **Tiling & Distribution**      | `TileAndDistributeToWorkgroups` pass | Tiles loops and distributes to workgroups/invocations.      |
| **Bufferization**              | `addIREEComprehensiveBufferizePasses`| Converts tensors to buffers for GPU memory model.            |
| **Initial Vector Lowering**    | `SPIRVInitialVectorLoweringPass`     | Unrolls large vectors to 1-D vectors supported by SPIRV.     |
| **Load/Store Vectorization**  | `SPIRVVectorizeLoadStorePass`         | Vectorizes scalar memory loads and stores.                  |
| **Promotion to Shared Memory** | `SPIRVTileAndPromotePass`              | Allocates and promotes workgroup memory buffers for reuse.  |
| **Cooperative Ops Vectorize** | `SPIRVTileAndVectorizeToCooperativeOps` | Vectorizes into subgroup final cooperative matrix ops.      |
| **Final Lowering**             | `ConvertToSPIRVPass`                  | Converts to SPIR-V dialect operations.                       |

---

# End of SPIRV Backend

Sources:  
- [compiler/src/iree/compiler/Codegen/SPIRV/KernelConfig.cpp:1-174]()  
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVLowerExecutableTarget.cpp:46-70]()  
- [compiler/src/iree/compiler/Codegen/SPIRV/Passes.cpp:122-136,333-335,394-396,430-432]()  
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVVectorizeLoadStore.cpp:1-185]()  
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndPromote.cpp:1-168]()  
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVTileAndVectorizeToCooperativeOps.cpp:45-158]()  
- [compiler/src/iree/compiler/Codegen/SPIRV/ConvertToSPIRV.cpp:1-135]()  
- [compiler/src/iree/compiler/Codegen/SPIRV/NVIDIAConfig.cpp:15-30]()  
- [compiler/src/iree/compiler/Codegen/SPIRV/AMDConfig.cpp:15-30]()  
- [compiler/src/iree/compiler/Codegen/SPIRV/MaliConfig.cpp:15-30]()  
- [compiler/src/iree/compiler/Codegen/SPIRV/AdrenoConfig.cpp:15-30]()  
- [compiler/src/iree/compiler/Codegen/SPIRV/KernelConfig.h:1-70]()

---

# Page: Compiler CLI Tools

# Compiler CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/plugins/iree_compiler_plugin.cmake](compiler/plugins/iree_compiler_plugin.cmake)
- [compiler/plugins/target/Local/BUILD.bazel](compiler/plugins/target/Local/BUILD.bazel)
- [compiler/plugins/target/Local/CMakeLists.txt](compiler/plugins/target/Local/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Encoding/Utils/ElementPackingUtils.cpp](compiler/src/iree/compiler/Dialect/Encoding/Utils/ElementPackingUtils.cpp)
- [compiler/src/iree/compiler/Dialect/Encoding/Utils/ElementPackingUtils.h](compiler/src/iree/compiler/Dialect/Encoding/Utils/ElementPackingUtils.h)
- [compiler/src/iree/compiler/Pipelines/BUILD.bazel](compiler/src/iree/compiler/Pipelines/BUILD.bazel)
- [compiler/src/iree/compiler/Pipelines/CMakeLists.txt](compiler/src/iree/compiler/Pipelines/CMakeLists.txt)
- [compiler/src/iree/compiler/PluginAPI/Config/BUILD.bazel](compiler/src/iree/compiler/PluginAPI/Config/BUILD.bazel)
- [compiler/src/iree/compiler/Tools/BUILD.bazel](compiler/src/iree/compiler/Tools/BUILD.bazel)
- [compiler/src/iree/compiler/Tools/CMakeLists.txt](compiler/src/iree/compiler/Tools/CMakeLists.txt)
- [compiler/src/iree/compiler/Tools/init_compiler_modules.h](compiler/src/iree/compiler/Tools/init_compiler_modules.h)
- [compiler/src/iree/compiler/Tools/init_dialects.h](compiler/src/iree/compiler/Tools/init_dialects.h)
- [compiler/src/iree/compiler/Tools/init_iree_dialects.h](compiler/src/iree/compiler/Tools/init_iree_dialects.h)
- [compiler/src/iree/compiler/Tools/init_iree_passes.h](compiler/src/iree/compiler/Tools/init_iree_passes.h)
- [compiler/src/iree/compiler/Tools/init_llvmir_translations.h](compiler/src/iree/compiler/Tools/init_llvmir_translations.h)
- [compiler/src/iree/compiler/Tools/init_mlir_dialects.h](compiler/src/iree/compiler/Tools/init_mlir_dialects.h)
- [compiler/src/iree/compiler/Tools/init_mlir_passes.h](compiler/src/iree/compiler/Tools/init_mlir_passes.h)
- [compiler/src/iree/compiler/Tools/init_passes.h](compiler/src/iree/compiler/Tools/init_passes.h)
- [runtime/src/iree/base/allocator.c](runtime/src/iree/base/allocator.c)
- [runtime/src/iree/base/allocator.h](runtime/src/iree/base/allocator.h)
- [runtime/src/iree/base/assert.h](runtime/src/iree/base/assert.h)
- [runtime/src/iree/base/string_view.c](runtime/src/iree/base/string_view.c)
- [runtime/src/iree/base/string_view.h](runtime/src/iree/base/string_view.h)
- [runtime/src/iree/base/string_view_test.cc](runtime/src/iree/base/string_view_test.cc)
- [runtime/src/iree/base/time.h](runtime/src/iree/base/time.h)
- [runtime/src/iree/hal/buffer_view.c](runtime/src/iree/hal/buffer_view.c)
- [runtime/src/iree/hal/buffer_view.h](runtime/src/iree/hal/buffer_view.h)
- [runtime/src/iree/hal/buffer_view_util.c](runtime/src/iree/hal/buffer_view_util.c)
- [runtime/src/iree/hal/buffer_view_util.h](runtime/src/iree/hal/buffer_view_util.h)
- [runtime/src/iree/hal/string_util.c](runtime/src/iree/hal/string_util.c)
- [runtime/src/iree/hal/string_util_test.cc](runtime/src/iree/hal/string_util_test.cc)
- [runtime/src/iree/tokenizer/regex/internal/lexer.c](runtime/src/iree/tokenizer/regex/internal/lexer.c)
- [runtime/src/iree/tooling/BUILD.bazel](runtime/src/iree/tooling/BUILD.bazel)
- [runtime/src/iree/tooling/CMakeLists.txt](runtime/src/iree/tooling/CMakeLists.txt)
- [runtime/src/iree/tooling/context_util.c](runtime/src/iree/tooling/context_util.c)
- [runtime/src/iree/tooling/context_util.h](runtime/src/iree/tooling/context_util.h)
- [runtime/src/iree/tooling/process_results.c](runtime/src/iree/tooling/process_results.c)
- [runtime/src/iree/tooling/process_results.h](runtime/src/iree/tooling/process_results.h)
- [runtime/src/iree/tooling/run_module.c](runtime/src/iree/tooling/run_module.c)
- [tests/e2e/linalg_ext_ops/attention_i1_mask.mlir](tests/e2e/linalg_ext_ops/attention_i1_mask.mlir)
- [tests/e2e/subbyte_types/BUILD.bazel](tests/e2e/subbyte_types/BUILD.bazel)
- [tests/e2e/subbyte_types/CMakeLists.txt](tests/e2e/subbyte_types/CMakeLists.txt)
- [tests/e2e/subbyte_types/subbyte_types.mlir](tests/e2e/subbyte_types/subbyte_types.mlir)
- [tools/BUILD.bazel](tools/BUILD.bazel)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/iree-benchmark-module-main.cc](tools/iree-benchmark-module-main.cc)
- [tools/iree-check-module-main.cc](tools/iree-check-module-main.cc)
- [tools/iree-dump-module-main.c](tools/iree-dump-module-main.c)
- [tools/iree-run-mlir-main.cc](tools/iree-run-mlir-main.cc)
- [tools/test/BUILD.bazel](tools/test/BUILD.bazel)
- [tools/test/CMakeLists.txt](tools/test/CMakeLists.txt)
- [tools/test/iree-benchmark-module-outputs.mlir](tools/test/iree-benchmark-module-outputs.mlir)
- [tools/test/iree-run-module-inputs.mlir](tools/test/iree-run-module-inputs.mlir)
- [tools/testing/e2e/iree-e2e-matmul-test.cc](tools/testing/e2e/iree-e2e-matmul-test.cc)
- [tools/testing/e2e/test_utils.c](tools/testing/e2e/test_utils.c)
- [tools/testing/e2e/test_utils.h](tools/testing/e2e/test_utils.h)

</details>



IREE provides a suite of command-line interface (CLI) tools designed for compiling machine learning models, executing compiled modules, benchmarking performance, inspecting intermediate representations, and aiding development and debugging workflows. These tools act as bridges from high-level frontend dialects down through the compiler pipelines to executable modules running on target devices via the HAL (Hardware Abstraction Layer) [tools/CMakeLists.txt:11-12]().

---

## Compilation and Optimization Tools

### iree-compile

`iree-compile` is the primary compilation driver tool that transforms input MLIR source (from frontends such as StableHLO, Torch, or TOSA dialects) into a deployable IREE VM bytecode module (`.vmfb`).

- **Implementation**: The core logic resides in `CompilerDriver.cpp` within the compiler API internal layer. It manages the MLIR context creation, dialect registration, and configures and executes the pass pipelines for lowering, optimization, and code generation targeting IREE backends [compiler/src/iree/compiler/API/Internal/CompilerDriver.cpp:49-58,106-107]().
- **Initialization**: Essential for `iree-compile` is registering all relevant dialects including the IREE-specific dialects (Flow, HAL, Stream, VM), MLIR standard dialects, and LLVM translation interfaces. This is handled via headers like `init_passes_and_dialects.h` which aggregate dialect and pass registrations for the compilation environment [compiler/src/iree/compiler/Tools/init_passes_and_dialects:130-145]().
- **Key function**: `ireeCompilerRunMain` acts as the main entry for compilation execution in the embedding API [compiler/src/iree/compiler/API/Internal/CompilerDriver.cpp:57-58]().

### iree-opt

`iree-opt` is a specialized MLIR pass execution tool. It runs individual or pipelines of compiler passes over MLIR modules for inspecting and testing transformations applied during compilation. It includes all registered IREE dialects and passes, and is heavily used for compiler development workflows [tools/CMakeLists.txt:46](), [compiler/src/iree/compiler/Tools/init_passes_and_dialects:130-145]().

### iree-tblgen

`iree-tblgen` is a TableGen backend tool used during the build process to generate C++ support code (dialects, ops, passes) from declarative definitions. It integrates with LLVM MLIR’s TableGen infrastructure [tools/CMakeLists.txt:43]().

---

## Execution and Benchmarking Tools

### iree-run-module

`iree-run-module` loads a precompiled IREE VM bytecode module (`.vmfb`), instantiates the VM context with HAL device and modules, then invokes exported functions for execution.

- **Data flow**: Takes input values via `--input=` flags; uses the `function_io` utility to convert command line inputs into HAL buffers; executes the function; and prints or dumps outputs [runtime/src/iree/tooling/run_module.c:20-60]().
- **Device management**: Uses functions in `device_util.c` to resolve device URIs such as `cuda://0` and create appropriate HAL devices with correct drivers [runtime/src/iree/tooling/device_util.c:26-47]().

### iree-run-mlir

This utility is a combination of compilation and execution in a single tool, intended for rapid prototyping and used in LIT testing. It takes MLIR source or bytecode, compiles it in-memory using IREE’s in-process compiler API, and runs the result immediately.

- **Backend inference**: Can infer the required `--iree-hal-target-backends` based on the `--device` flag, simplifying user command line usage [tools/iree-run-mlir-main.cc:86-150]().
- **Functionality**: Supports running a single exported function or all if unspecified, taking input and output flags, and device specification. Provides a similar interface to sequential `iree-compile | iree-run-module` usage [tools/iree-run-mlir-main.cc:8-32, 127-157]().

### iree-benchmark-module

An integration-level benchmarking tool that measures the end-to-end latency of exported functions in IREE VM modules. It runs the specified (or all no-input) functions in loops, reporting CPU and wall clock times.

- **Implementation**: Wraps function calls inside Google Benchmark library loops, supporting options like `--batch_size` to match compiler batch repeat counts for minimizing host-side dispatch overhead [tools/iree-benchmark-module-main.cc:8-53, 63-87]().

### iree-check-module

A testing tool used mainly for regression and correctness tests. It loads a VM module and runs functions, verifying outputs against expected results using the `check` dialect operations embedded inside the module. It is integrated with GoogleTest and runs in test environments [tools/CMakeLists.txt:128-143]().

---

## Inspection and Utility Tools

### iree-dump-module

This tool inspects IREE VM bytecode artifacts (`.vmfb`) by parsing FlatBuffer layouts and printing a human-readable summary of functions, functions signatures, code sections, and module metadata. Useful for low-level debugging of compiled modules [tools/iree-dump-module-main.c:197-212]().

### iree-convert-parameters

A utility to convert between different parameter formats such as Safetensors, IRPA (IREE Parameter Assembly), and internal parameter representations. This facilitates inputs interoperability for running IREE modules [tools/CMakeLists.txt:130-146]().

---

## Tooling Infrastructure

The CLI tools share a common infrastructure set of libraries housed in `runtime/src/iree/tooling/` to standardize handling across compilation, execution, and benchmarking tools.

### Device and Context Utilities

- **device_util.c**: Provides abstractions for device enumeration, creation, and HAL driver registrations, managing device URIs and resolving them to concrete HAL device objects [runtime/src/iree/tooling/device_util.c:26-47]().
- **context_util.c**: Manages VM and HAL context creation, including loading required modules (HAL, parameters, etc.) and preparing the VM environment correctly [runtime/src/iree/tooling/context_util.c:10-60]().

### Function I/O and Results Processing

- Utilities handle parsing inputs and formatting outputs from command line flags to runtime buffers and back, including support for common formats like numpy and raw binary [runtime/src/iree/tooling/function_io.c and process_results.c].

---

## System Architecture Diagram

This diagram illustrates the core flow and interaction between the natural language CLI tools, the compiler internals, runtime components, and utility libraries.

```mermaid
graph TD
    subgraph "Compiler"
        CompilerDriver["CompilerDriver.cpp"]
        IreeCompile["iree-compile"]
        IreeOpt["iree-opt"]
        IreeTblgen["iree-tblgen"]
        
        IreeCompile --> CompilerDriver
        IreeOpt --> CompilerDriver
    end

    subgraph "Input Artifacts"
        MLIR["MLIR Source / Bytecode (.mlir, .mlirbc)"]
        VMFB["IREE VMFB Bytecode Module (.vmfb)"]
    end

    subgraph "Runtime"
        IreeRunModule["iree-run-module"]
        IreeRunMlir["iree-run-mlir"]
        IreeBenchmarkModule["iree-benchmark-module"]
        IreeCheckModule["iree-check-module"]
        IreeDumpModule["iree-dump-module"]

        DeviceUtil["device_util.c"]
        ContextUtil["context_util.c"]
        FunctionIO["function_io.c"]

        IreeRunModule --> DeviceUtil
        IreeRunModule --> ContextUtil
        IreeBenchmarkModule --> DeviceUtil
        IreeCheckModule --> DeviceUtil
        IreeDumpModule --> DeviceUtil
        IreeRunMlir --> CompilerDriver
        IreeRunMlir --> DeviceUtil
        IreeRunMlir --> ContextUtil

        DeviceUtil --> HALDevice["HAL Device (iree_hal_device_t)"]
        ContextUtil --> VMInstance["VM Instance and Context"]
        FunctionIO --> RuntimeBuffers["Runtime HAL Buffers"]
    end

    MLIR --> IreeCompile
    IreeCompile --> VMFB
    VMFB --> IreeRunModule
    VMFB --> IreeBenchmarkModule
    VMFB --> IreeCheckModule
    VMFB --> IreeDumpModule
    MLIR --> IreeOpt
    MLIR --> IreeRunMlir
```

---

## CLI Tool to Code Entity Mapping

Mapping the user-facing CLI tools to their respective implementation sources and supporting utility libraries:

```mermaid
classDiagram
    class CompileTools {
        +iree-compile : CompilerDriver.cpp
        +iree-opt : iree-opt-main.cc
        +iree-tblgen : iree-tblgen.cpp
    }
    class RuntimeTools {
        +iree-run-module : run_module.c
        +iree-benchmark-module : iree-benchmark-module-main.cc
        +iree-check-module : iree-check-module-main.cc
        +iree-run-mlir : iree-run-mlir-main.cc
        +iree-dump-module : iree-dump-module-main.c
        +iree-convert-parameters : iree-convert-parameters-main.c
    }
    class Utilities {
        +iree_hal_available_driver_registry() : device_util.c
        +iree_tooling_create_context_from_flags() : context_util.c
        +iree_tooling_append_async_outputs() : function_io.c
        +process_results : process_results.c
    }
    
    CompileTools ..> Utilities : uses
    RuntimeTools ..> Utilities : uses
```

---

## Summary Table of CLI Tools

| Tool Name               | Purpose                                      | Primary Source File                        |
|------------------------|----------------------------------------------|--------------------------------------------|
| `iree-compile`           | End-to-end MLIR to IREE VM bytecode compiler | `CompilerDriver.cpp`                       |
| `iree-opt`               | Runs MLIR passes/pipelines for optimization   | `iree-opt-main.cc`                         |
| `iree-tblgen`            | TableGen backend code generation tool         | `iree-tblgen.cpp`                          |
| `iree-run-module`        | Loads and runs precompiled VM bytecode modules| `run_module.c`                             |
| `iree-run-mlir`          | Compile MLIR and run inline (dev and testing) | `iree-run-mlir-main.cc`                    |
| `iree-benchmark-module`  | Run integration benchmarks on VM modules       | `iree-benchmark-module-main.cc`            |
| `iree-check-module`      | Run correctness tests and validation           | `iree-check-module-main.cc`                 |
| `iree-dump-module`       | Inspect compiled VM bytecode module structure  | `iree-dump-module-main.c`                   |
| `iree-convert-parameters`| Convert between parameter file formats         | `iree-convert-parameters-main.c`            |

---

**Sources**:  
[tools/CMakeLists.txt:11-52,42-52,89-128](),  
[compiler/src/iree/compiler/API/Internal/CompilerDriver.cpp:49-58,106-107](),  
[compiler/src/iree/compiler/Tools/init_passes_and_dialects:130-145](),  
[tools/iree-run-mlir-main.cc:8-32,86-150,127-157](),  
[tools/iree-benchmark-module-main.cc:8-53,63-87](),  
[runtime/src/iree/tooling/run_module.c:20-60](),  
[runtime/src/iree/tooling/device_util.c:26-47](),  
[tools/iree-dump-module-main.c:197-212]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_clang_tidy.yml](.github/workflows/build_clang_tidy.yml)
- [.github/workflows/build_package.yml](.github/workflows/build_package.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/clang_tidy.yml](.github/workflows/clang_tidy.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/oneshot_candidate_release.yml](.github/workflows/oneshot_candidate_release.yml)
- [.github/workflows/pkgci.yml](.github/workflows/pkgci.yml)
- [.github/workflows/pkgci_build_packages.yml](.github/workflows/pkgci_build_packages.yml)
- [.github/workflows/pkgci_test_amd_w7900.yml](.github/workflows/pkgci_test_amd_w7900.yml)
- [.github/workflows/pkgci_test_android.yml](.github/workflows/pkgci_test_android.yml)
- [.github/workflows/pkgci_test_nvidia_t4.yml](.github/workflows/pkgci_test_nvidia_t4.yml)
- [.github/workflows/pkgci_test_onnx.yml](.github/workflows/pkgci_test_onnx.yml)
- [.github/workflows/pkgci_test_pjrt.yml](.github/workflows/pkgci_test_pjrt.yml)
- [.github/workflows/pkgci_test_riscv64.yml](.github/workflows/pkgci_test_riscv64.yml)
- [.github/workflows/pkgci_test_sharktank.yml](.github/workflows/pkgci_test_sharktank.yml)
- [.github/workflows/pkgci_test_tensorflow.yml](.github/workflows/pkgci_test_tensorflow.yml)
- [.github/workflows/pkgci_test_torch.yml](.github/workflows/pkgci_test_torch.yml)
- [.github/workflows/pkgci_unit_test.yml](.github/workflows/pkgci_unit_test.yml)
- [.github/workflows/publish_website.yml](.github/workflows/publish_website.yml)
- [.github/workflows/samples.yml](.github/workflows/samples.yml)
- [.github/workflows/schedule_candidate_release.yml](.github/workflows/schedule_candidate_release.yml)
- [.github/workflows/validate_and_publish_release.yml](.github/workflows/validate_and_publish_release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [compiler/src/iree/compiler/Codegen/Common/test/bufferize_copy_only_dispatches.mlir](compiler/src/iree/compiler/Codegen/Common/test/bufferize_copy_only_dispatches.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/iree_comprehensive_bufferize.mlir](compiler/src/iree/compiler/Codegen/Common/test/iree_comprehensive_bufferize.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/Transforms/BufferizationInterfaces.cpp](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/Transforms/BufferizationInterfaces.cpp)
- [compiler/src/iree/compiler/Codegen/Interfaces/BufferizationInterfaces.cpp](compiler/src/iree/compiler/Codegen/Interfaces/BufferizationInterfaces.cpp)
- [compiler/src/iree/compiler/Codegen/Interfaces/PartitionableLoopsInterface.cpp](compiler/src/iree/compiler/Codegen/Interfaces/PartitionableLoopsInterface.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/convert_to_online_attention.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/convert_to_online_attention.mlir)
- [tests/e2e/linalg/BUILD.bazel](tests/e2e/linalg/BUILD.bazel)
- [tests/e2e/linalg/CMakeLists.txt](tests/e2e/linalg/CMakeLists.txt)
- [tests/e2e/linalg/narrow_n_matmuls.mlir](tests/e2e/linalg/narrow_n_matmuls.mlir)
- [tests/e2e/linalg_ext_ops/BUILD.bazel](tests/e2e/linalg_ext_ops/BUILD.bazel)
- [tests/e2e/linalg_ext_ops/CMakeLists.txt](tests/e2e/linalg_ext_ops/CMakeLists.txt)
- [tests/e2e/linalg_ext_ops/attention.mlir](tests/e2e/linalg_ext_ops/attention.mlir)
- [tests/e2e/regression/BUILD.bazel](tests/e2e/regression/BUILD.bazel)
- [tests/e2e/regression/CMakeLists.txt](tests/e2e/regression/CMakeLists.txt)
- [tests/e2e/stablehlo_ops/BUILD.bazel](tests/e2e/stablehlo_ops/BUILD.bazel)
- [tests/e2e/stablehlo_ops/CMakeLists.txt](tests/e2e/stablehlo_ops/CMakeLists.txt)
- [tests/e2e/tosa_ops/BUILD.bazel](tests/e2e/tosa_ops/BUILD.bazel)
- [tests/e2e/tosa_ops/CMakeLists.txt](tests/e2e/tosa_ops/CMakeLists.txt)
- [tests/transform_dialect/cpu/matmul_library_call.mlir](tests/transform_dialect/cpu/matmul_library_call.mlir)

</details>



This page provides an overview of IREE's multi-level testing strategy, covering C++ unit tests, LIT-based IR verification tests, end-to-end hardware execution tests, and the GitHub Actions CI system that orchestrates them. It introduces the various categories of tests, how they are registered, and how the CI system dynamically selects and runs appropriate jobs.

For CI workflow and automation details including job structure, Docker images, and runner types, see [CI/CD Workflows and Automation](#7.1). For detailed infrastructure on end-to-end tests and benchmarks, see [End-to-End Testing Infrastructure](#7.2). For the GPU matrix multiplication test generation system, see [GPU Matrix Multiplication Testing](#7.3). For package CI workflows and external framework testing, see [Package CI and External Framework Testing](#7.4).

---

## Testing Levels

IREE organizes tests into four distinct levels that collectively ensure compiler correctness, IR transformation validity, and backend correctness on hardware.

**Testing Level Overview**

```mermaid
graph TD
  A["Unit / C++ Tests\n(iree_cc_test, CTest)"] --> E["CTest runner\n(bash build_tools/cmake/ctest_all.sh)"]
  B["LIT / FileCheck Tests\n(iree_lit_test_suite)"] --> F["iree-opt, FileCheck\n(// RUN: directives)"]
  C["End-to-End Tests\n(iree_generated_e2e_runner_test)"] --> G["iree-compile + iree-run-module\non real or simulated hardware"]
  D["CI Integration\n(.github/workflows/ci.yml, pkgci.yml)"] --> H["GitHub Actions runners\n(self-hosted + GitHub-hosted)"]
  A & B & C --> D
```

Sources: [.github/workflows/ci.yml:1-177](), [tests/e2e/matmul/CMakeLists.txt:13-40](), [build_tools/cmake/ctest_all.sh:1-24]()

---

### Unit and C++ Tests

Unit tests written in C++ use the `iree_cc_test` macro for defining test targets. These are registered with CTest and run by the helper script `build_tools/cmake/ctest_all.sh` which aggregates all tests [build_tools/cmake/ctest_all.sh:1-16]().

In CI, the `runtime` job builds the runtime components (often disabling compiler backends) and runs these unit tests on multiple platforms including Ubuntu x86_64, Ubuntu ARM64, Windows 2022, and macOS 14 [.github/workflows/ci.yml:52-124](). The job configures platform-specific HAL drivers such as CUDA, HIP, Vulkan, or Metal with CMake flags (e.g., `-DIREE_HAL_DRIVER_CUDA=ON`) [.github/workflows/ci.yml:66-75]().

```bash
# Example CI step snippet executing unit tests
cmake --build ${BUILD_DIR} -- -k 0
bash ./build_tools/cmake/ctest_all.sh "${BUILD_DIR}"
```

Sources: [.github/workflows/ci.yml:52-124](), [build_tools/cmake/ctest_all.sh:1-24]()

---

### LIT / FileCheck Tests

IREE employs MLIR-style LIT tests to verify compiler IR transformations and dialect semantics without requiring runtime execution. These tests are generally located within `test/` directories of compiler components and validate passes using `iree-opt` and `FileCheck` against `// RUN:` directives in the test files.

Such test suites are registered using the `iree_lit_test_suite` macro in CMake build files, integrating them into the build system so they run automatically as part of CI workflows, for example in the `linux_x64_clang` job [.github/workflows/validate_and_publish_release.yml:94-96](). Selective disabling or exclusion of certain tests or platforms is controlled via label filtering macros, e.g., in `build_tools/cmake/iree_check_test.cmake` [build_tools/cmake/iree_check_test.cmake:7-45]().

Sources: [build_tools/cmake/iree_check_test.cmake:7-45](), [.github/workflows/validate_and_publish_release.yml:94-96]()

---

### End-to-End Tests

End-to-end (E2E) tests exercise the complete flow: compiling MLIR to an IREE executable for a target backend and running it to verify correctness. The tests typically compare outputs against reference implementations.

The main macro to register these tests is `iree_generated_e2e_runner_test`, which leverages Python generators to produce a matrix of tests varying by input shapes, data types, and target backends [tests/e2e/matmul/CMakeLists.txt:13-40]().

| Field                  | Purpose                                                       |
|------------------------|---------------------------------------------------------------|
| `GENERATOR`            | Python generator script that emits test MLIR (e.g., `generate_e2e_matmul_tests.py`) [tests/e2e/matmul/CMakeLists.txt:19]() |
| `GENERATOR_ARGS`       | Arguments for shaping the test MLIR (e.g., data types) [tests/e2e/matmul/CMakeLists.txt:21]() |
| `TEST_RUNNER`          | Binary that runs the compiled test (e.g., `iree-e2e-matmul-test`) [tests/e2e/matmul/CMakeLists.txt:24]() |
| `TARGET_BACKENDS`      | Set of compiler backends targeted (e.g., `llvm-cpu`) [tests/e2e/matmul/CMakeLists.txt:26]() |
| `DRIVERS`              | Runtime HAL drivers used (e.g., `local-task`) [tests/e2e/matmul/CMakeLists.txt:28]() |
| `COMPILER_FLAGS`       | Additional `iree-compile` flags for test variations [tests/e2e/matmul/CMakeLists.txt:29-34]() |
| `TARGET_CPU_FEATURES_VARIANTS` | Variants of CPU features to run under [tests/e2e/matmul/CMakeLists.txt:37-38]() |

Sources: [tests/e2e/matmul/CMakeLists.txt:13-40](), [tests/e2e/matmul/BUILD.bazel:10-26]()

---

### Example: Overview of End-to-End Matmul Test Generation

```mermaid
graph LR
  gen_script["generate_e2e_matmul_tests.py"] --> shapes["get_test_shapes()\n(SMALL, LARGE, CUSTOM)"]
  shapes --> gen_functions["generate_function()\n(Data Types, Accumulation)"]
  gen_functions --> cmake_reg["iree_generated_e2e_runner_test macro\n(CMake)"]
```

The test shapes include:
- `SMALL`: Variety of shapes with power-of-two and rectangular matrices like 1x1x1, 9x9x9 [tests/e2e/matmul/generate_e2e_matmul_tests.py:33-61]()
- `LARGE`: Large and unaligned dimensions ideal for stress-testing compilation and runtime [tests/e2e/matmul/generate_e2e_matmul_tests.py:62-83]()
- `CUSTOM_MNK`: User-defined dimensions supplied via CLI flags like `--mnk` for specialized coverage [tests/e2e/matmul/generate_e2e_matmul_tests.py:89-101]()

Sources: [tests/e2e/matmul/generate_e2e_matmul_tests.py:19-103](), [tests/e2e/matmul/BUILD.bazel:17-26]()

---

## Continuous Integration System (CI)

### Workflow Structure

The core CI workflow is `.github/workflows/ci.yml`, which defines multiple jobs running on various platforms. All jobs depend on a `setup` job responsible for environment preparation and dynamic job selection using `configure_ci.py` [`.github/workflows/ci.yml:45-176`](). This orchestration allows selecting which tests and builds to run depending on PR status, git trailers, and path filters.

```mermaid
graph TD
  setup["setup\n(build_tools/github_actions/configure_ci.py)"] --> runtime["runtime\n(ubuntu-24.04, ubuntu-24.04-arm,\nwindows-2022, macos-14)"]
  setup --> runtime_small["runtime_small\n(MinSizeRel Build)"]
  setup --> runtime_tracing["runtime_tracing\n(tracy & console builds)"]
  setup --> linux_x64_clang["linux_x64_clang\n(full build + tests)"]
  setup --> pkgci["PkgCI\n(pkgci.yml Testing workflow)"]
  
  runtime & runtime_small & runtime_tracing & linux_x64_clang --> ci_summary["ci_summary\n(aggregate status)"]
```

Sources: [.github/workflows/ci.yml:45-176](), [.github/workflows/pkgci.yml:29-31]()

---

### Dynamic Job Selection with `configure_ci.py`

The `setup` job runs `configure_ci.py` which analyzes the event type (pull request vs. push), PR labels, changed files, and git trailers to determine which CI jobs to enable.

**Simplified Job Selection Logic**

```mermaid
flowchart TD
  A["Event: Pull Request?"] -- No --> B["Run Postsubmit Jobs (e.g., full CI)"]
  A -- Yes --> C["Check Git Trailers"]
  C -- "skip-ci" --> D["Skip All CI Jobs"]
  C -- "ci-extra" --> E["Enable Additional Jobs Specified"]
  C -- "None" --> F["Check Path Filters (SKIP_PATH_PATTERNS)"]
  F -- Matches --> G["Skip CI"]
  F -- No Match --> H["Enable Default Presubmit Jobs (PRESUBMIT_TOUCH_ONLY_JOBS)"]
```

The system responds to these trailers in PR descriptions with the following effects:

| Trailer    | Effect                                                              |
|------------|---------------------------------------------------------------------|
| `skip-ci`  | Skip all CI jobs for the PR, short-circuiting job scheduling.      |
| `ci-skip`  | Skip specific jobs selectively (not full CI).                      |
| `ci-extra` | Add explicitly named jobs in addition to normal selection.         |
| `ci-exactly` | Run only the explicitly listed jobs, ignoring defaults.          |

This dynamic approach allows rapid testing iterations by running only what is needed and skipping heavy jobs when appropriate.

Sources: [build_tools/github_actions/configure_ci.py:8-35](), [build_tools/github_actions/configure_ci.py:57-81](), [build_tools/github_actions/configure_ci.py:142-199]()

---

## Package CI and External Framework Testing

IREE maintains a specialized package CI (`pkgci.yml`) that orchestrates hardware-specific tests and external framework validation after building release packages [.github/workflows/pkgci.yml:7-130]().

This workflow includes tests grouped as:

| Category        | Jobs / Workflows                                                |
|-----------------|----------------------------------------------------------------|
| **Hardware**    | Tests targeting AMD GPUs (W7900, R9700), Android devices, RISC-V boards, etc. [.github/workflows/pkgci.yml:49-92]() |
| **Frameworks**   | Regression and compatibility tests for ONNX, Torch, TensorFlow/PJRT integrations [.github/workflows/pkgci.yml:88-130]() |
| **Validation**  | Package sanity checks verifying the Python wheels for `iree-base-compiler` and `iree-base-runtime` [.github/workflows/validate_and_publish_release.yml:28-66]() |

This layered testing ensures that hardware targets and language frontends work as expected when integrated with IREE’s runtime and compiler.

Sources: [.github/workflows/pkgci.yml:49-130](), [.github/workflows/validate_and_publish_release.yml:28-66]()

---

# Diagrams Bridging Natural Language Concepts to Code Entities

### How Testing Types Map to Registration Macros and Files

```mermaid
graph TD
  UnitTests["Unit Tests\n(C++ code)"] -->|Defined by| IreeCC_Test["`iree_cc_test` Macro\n(build_tools/cmake/iree_cc_test.cmake)"]
  UnitTests -->|Registered in| CTest["CTest\n(CTestLists + ctest_all.sh)"]

  LITTests["LIT / FileCheck Tests\n(IR & Passthrough)"] -->|Defined by| IreeLitTestSuite["`iree_lit_test_suite` Macro\n(tests/e2e/regression/CMakeLists.txt, other test dirs)"]
  LITTests -->|Run by| IreeOpt["`iree-opt` CLI + `FileCheck`"]

  E2ETests["End-to-End Tests\n(IR -> executable -> runtime)"] -->|Defined by| IreeE2ERunnerTest["`iree_generated_e2e_runner_test` Macro\n(tests/e2e/matmul/CMakeLists.txt)"]
  E2ETests -->|Generated by| PythonGenerators["Python scripts\n(generate_e2e_matmul_tests.py, etc.)"]

  CI["Continuous Integration\n(GitHub Actions)"] -->|Configured by| CIYML[".github/workflows/ci.yml\n& pkgci.yml"]
  CI -->|Dynamic Selection| ConfigureCI["configure_ci.py\n(build_tools/github_actions/configure_ci.py)"]
  CI -->|Executes| RuntimeJobs["runtime, runtime_small, runtime_wasm, etc."]
  CI -->|Executes| PackageCIJobs["pkgci hardware and framework tests"]
```

Sources: [.github/workflows/ci.yml:1-177](), [tests/e2e/matmul/CMakeLists.txt:13-40](), [build_tools/github_actions/configure_ci.py:1-200](), [tests/e2e/matmul/generate_e2e_matmul_tests.py:10-103]()

---

### CI Job Selection Logic Linking Natural Language to Code

```mermaid
flowchart TD
  Event["GitHub Event\n(push, pull_request)"] -->|Handled by| SetupJob["Job: setup\n(runs configure_ci.py)"]
  SetupJob -->|Enables jobs| EnabledJobs["Enabled Jobs List"]
  EnabledJobs -->|Controls| RuntimeJobs["runtime, runtime_small, runtime_wasm"]
  EnabledJobs -->|Controls| LinuxClangJob["linux_x64_clang"]
  EnabledJobs -->|Controls| PkgCIJob["pkgci workflow"]
  EnabledJobs -->|Controls| OtherJobs["Other platform-specific jobs"]

  configure_ci_py["build_tools/github_actions/configure_ci.py"]
  SetupJob -.-> configure_ci_py
  configure_ci_py -.-> EnabledJobs

  # Job labels from git trailers
  GitTrailers["Git Trailers\n(skip-ci, ci-extra, ci-skip, ci-exactly)"] -.-> configure_ci_py
```

Sources: [.github/workflows/ci.yml:45-177](), [build_tools/github_actions/configure_ci.py:8-199]()

---

This overview should assist contributors and integrators in understanding how IREE ensures code quality with a layered testing strategy and automated workflows. For implementation and deeper technical details, please consult the child pages linked at the start of this document.

---

# Page: CI/CD Workflows and Automation

# CI/CD Workflows and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelversion](.bazelversion)
- [.github/workflows/build_clang_tidy.yml](.github/workflows/build_clang_tidy.yml)
- [.github/workflows/build_package.yml](.github/workflows/build_package.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/ci_linux_arm64_clang.yml](.github/workflows/ci_linux_arm64_clang.yml)
- [.github/workflows/ci_linux_x64_bazel.yml](.github/workflows/ci_linux_x64_bazel.yml)
- [.github/workflows/ci_linux_x64_clang.yml](.github/workflows/ci_linux_x64_clang.yml)
- [.github/workflows/ci_linux_x64_clang_asan.yml](.github/workflows/ci_linux_x64_clang_asan.yml)
- [.github/workflows/ci_linux_x64_clang_byollvm.yml](.github/workflows/ci_linux_x64_clang_byollvm.yml)
- [.github/workflows/ci_linux_x64_clang_debug.yml](.github/workflows/ci_linux_x64_clang_debug.yml)
- [.github/workflows/ci_linux_x64_clang_tsan.yml](.github/workflows/ci_linux_x64_clang_tsan.yml)
- [.github/workflows/ci_linux_x64_gcc.yml](.github/workflows/ci_linux_x64_gcc.yml)
- [.github/workflows/ci_macos_arm64_clang.yml](.github/workflows/ci_macos_arm64_clang.yml)
- [.github/workflows/ci_windows_x64_msvc.yml](.github/workflows/ci_windows_x64_msvc.yml)
- [.github/workflows/clang_tidy.yml](.github/workflows/clang_tidy.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/oneshot_candidate_release.yml](.github/workflows/oneshot_candidate_release.yml)
- [.github/workflows/pkgci.yml](.github/workflows/pkgci.yml)
- [.github/workflows/pkgci_build_packages.yml](.github/workflows/pkgci_build_packages.yml)
- [.github/workflows/pkgci_test_amd_w7900.yml](.github/workflows/pkgci_test_amd_w7900.yml)
- [.github/workflows/pkgci_test_android.yml](.github/workflows/pkgci_test_android.yml)
- [.github/workflows/pkgci_test_nvidia_t4.yml](.github/workflows/pkgci_test_nvidia_t4.yml)
- [.github/workflows/pkgci_test_onnx.yml](.github/workflows/pkgci_test_onnx.yml)
- [.github/workflows/pkgci_test_pjrt.yml](.github/workflows/pkgci_test_pjrt.yml)
- [.github/workflows/pkgci_test_riscv64.yml](.github/workflows/pkgci_test_riscv64.yml)
- [.github/workflows/pkgci_test_sharktank.yml](.github/workflows/pkgci_test_sharktank.yml)
- [.github/workflows/pkgci_test_tensorflow.yml](.github/workflows/pkgci_test_tensorflow.yml)
- [.github/workflows/pkgci_test_torch.yml](.github/workflows/pkgci_test_torch.yml)
- [.github/workflows/pkgci_unit_test.yml](.github/workflows/pkgci_unit_test.yml)
- [.github/workflows/publish_website.yml](.github/workflows/publish_website.yml)
- [.github/workflows/samples.yml](.github/workflows/samples.yml)
- [.github/workflows/schedule_candidate_release.yml](.github/workflows/schedule_candidate_release.yml)
- [.github/workflows/setup.yml](.github/workflows/setup.yml)
- [.github/workflows/validate_and_publish_release.yml](.github/workflows/validate_and_publish_release.yml)
- [.github/workflows/workflow_summary.yml](.github/workflows/workflow_summary.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AUTHORS](AUTHORS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [README.md](README.md)
- [build_tools/bazel/build_test_all.sh](build_tools/bazel/build_test_all.sh)
- [build_tools/cmake/iree_tablegen_doc.cmake](build_tools/cmake/iree_tablegen_doc.cmake)
- [build_tools/cmake/iree_tablegen_library.cmake](build_tools/cmake/iree_tablegen_library.cmake)
- [build_tools/cmake/test_rocm_targets_with_rocjitsu.sh](build_tools/cmake/test_rocm_targets_with_rocjitsu.sh)
- [build_tools/github_actions/configure_ci.py](build_tools/github_actions/configure_ci.py)
- [build_tools/github_actions/configure_ci_test.py](build_tools/github_actions/configure_ci_test.py)
- [docs/website/docs/developers/general/contributing.md](docs/website/docs/developers/general/contributing.md)
- [docs/website/docs/developers/general/github-actions.md](docs/website/docs/developers/general/github-actions.md)
- [docs/website/docs/developers/general/release-management.md](docs/website/docs/developers/general/release-management.md)
- [docs/website/docs/guides/deployment-configurations/index.md](docs/website/docs/guides/deployment-configurations/index.md)
- [docs/website/docs/guides/index.md](docs/website/docs/guides/index.md)
- [docs/website/docs/guides/ml-frameworks/index.md](docs/website/docs/guides/ml-frameworks/index.md)
- [docs/website/docs/index.md](docs/website/docs/index.md)
- [docs/website/docs/reference/bindings/index.md](docs/website/docs/reference/bindings/index.md)
- [docs/website/docs/reference/glossary.md](docs/website/docs/reference/glossary.md)
- [docs/website/docs/reference/index.md](docs/website/docs/reference/index.md)
- [docs/website/docs/reference/mlir-dialects/.gitignore](docs/website/docs/reference/mlir-dialects/.gitignore)
- [docs/website/docs/reference/mlir-dialects/index.md](docs/website/docs/reference/mlir-dialects/index.md)
- [docs/website/generate_extra_files.sh](docs/website/generate_extra_files.sh)
- [docs/website/mkdocs.yml](docs/website/mkdocs.yml)
- [docs/website/postprocess_dialect_docs.py](docs/website/postprocess_dialect_docs.py)
- [runtime/src/iree/base/api.h](runtime/src/iree/base/api.h)

</details>



This document covers IREE's continuous integration and continuous deployment (CI/CD) system implemented with GitHub Actions. It details the structure of the primary `ci.yml` workflow, platform-specific workflows, the dynamic job selection logic powered by `configure_ci.py`, git trailer controls for job filtering, usage of Docker images and runner types, and the distinction between presubmit and postsubmit jobs. This system ensures a robust, efficient, and customizable CI process accommodating multiple platforms, hardware backends, and testing requirements.

---

## System Architecture Overview

IREE's CI/CD is a layered system orchestrated primarily by the `.github/workflows/ci.yml` workflow, leveraging a bootstrap `setup.yml` step and a Python-based job selection helper `configure_ci.py` script to dynamically determine which jobs to run.

### Primary Workflow Orchestration

The main `ci.yml` workflow starts on GitHub events (push, pull_request, schedule, manual dispatch) and performs the following high-level steps:

- Executes a `setup` job (`setup.yml` reusable workflow) that performs configuration and outputs a JSON list of enabled jobs.
- Runs `configure_ci.py` to determine which jobs should be run based on PR metadata, commit messages, and affected paths.
- Dynamically dispatches jobs such as runtime builds across various platforms, full builds, and specialized workflows.
- Aggregates all job statuses into a final summary job (`ci_summary`).

```mermaid
graph TD
    PR["GitHub Event (pull_request/push/schedule)"] --> Setup["Setup Job (setup.yml)"]
    Setup --> ConfigureCI["configure_ci.py (dynamic job selection)"]
    ConfigureCI --> JobMatrix["Enabled Job Matrix"]

    JobMatrix --> Runtime["Runtime Build Jobs"]
    JobMatrix --> FullBuilds["Full Project Build Jobs"]
    JobMatrix --> Specialized["Specialized Workflows (runtime_small, runtime_tracing, etc.)"]

    Runtime --> Ubuntu["runtime :: ubuntu-24.04"]
    Runtime --> UbuntuArm["runtime :: ubuntu-24.04-arm"]
    Runtime --> Windows["runtime :: windows-2022"]
    Runtime --> MacOS["runtime :: macos-14"]

    FullBuilds --> LinuxBazel["linux_x64_bazel"]
    FullBuilds --> LinuxClang["linux_x64_clang"]
    FullBuilds --> LinuxAsan["linux_x64_clang_asan"]
    FullBuilds --> WindowsMSVC["windows_x64_msvc"]

    Specialized --> RuntimeSmall["runtime_small"]
    Specialized --> RuntimeTracing["runtime_tracing"]

    Runtime --> Summary["ci_summary (final aggregation)"]
    FullBuilds --> Summary
    Specialized --> Summary
```

Sources: [.github/workflows/ci.yml:29-272](), [build_tools/github_actions/configure_ci.py:1-213]()

---

## Workflow Structure and Per-Platform CI Jobs

### Main Workflow (`.github/workflows/ci.yml`)

- **Trigger Events**: `push` (on main branch), `pull_request`, `workflow_dispatch` (manual), and schedules.
- **Concurrency**: Cancel in-progress runs for same PR or commit to save resources.
- **Jobs Organization**:
  - `setup`: Configures environment and outputs enabled jobs.
  - `runtime`: Matrix-based runtime-only builds for various platforms, with HAL drivers tailored per OS.
  - `runtime_small`: Smaller builds focusing on minimal runtime tests.
  - Dedicated platform-specific full build workflows called via reusable workflow calls for:
    - Linux (Bazel, Clang, Clang ASAN builds)
    - Windows (MSVC)
    - macOS (Clang with Metal)

### Runtime Builds

Runtime jobs focus on building and testing just the runtime component (compiler disabled) across these platforms:

| Matrix Name        | Runner Label     | HAL Driver Options                      |
|--------------------|------------------|---------------------------------------|
| ubuntu-24.04       | `ubuntu-24.04`   | CUDA, HIP, Vulkan enabled              |
| ubuntu-24.04-arm   | `ubuntu-24.04-arm`| CUDA, HIP, Vulkan enabled              |
| windows-2022       | `windows-2022`   | CUDA, HIP, Vulkan enabled              |
| macos-14           | `macos-14`       | Metal enabled, Vulkan disabled         |

The runtime build compiles with CMake, using Ninja as the build system, and runs tests via a custom `ctest_all.sh` script.

### Full Project Builds

Full builds compile the entire IREE project (compiler + runtime). These are executed by calling specialized workflow files via `uses:` syntax allowing modular per-platform customizations:

- `linux_x64_bazel` calls `ci_linux_x64_bazel.yml`
- `linux_x64_clang` calls `ci_linux_x64_clang.yml`
- `linux_x64_clang_asan` calls `ci_linux_x64_clang_asan.yml`
- `windows_x64_msvc` calls `ci_windows_x64_msvc.yml`

This structure supports targeted environment setup, build options, and caches tailored per platform.

Sources: [.github/workflows/ci.yml:52-125](), [.github/workflows/ci.yml:215-248]()

---

## Dynamic Job Selection with `configure_ci.py`

A core innovation in IREE's CI/CD system is the use of the `configure_ci.py` Python script to dynamically select which jobs run on a given PR or push, optimizing resource consumption and speeding iteration.

### Input and Environment

`configure_ci.py` requires these environment variables:

- `GITHUB_REPOSITORY` (e.g., iree-org/iree)
- `GITHUB_WORKFLOW_REF` (full workflow ref for the event)
- `GITHUB_EVENT_NAME` (e.g., pull_request, push)
- `GITHUB_OUTPUT` (file path to emit output variables)
- For pull_request events: PR metadata like branch, title, body, labels.

### Job Selection Logic

```mermaid
graph TD
    Start["configure_ci.py main()"] --> EventCheck["Check GITHUB_EVENT_NAME"]

    EventCheck -->|pull_request| PRPathAnalysis["Analyze PR Data"]
    EventCheck -->|push| RunAllJobs["Enable All Jobs"]

    PRPathAnalysis --> GetTrailers["Extract Git Trailers"]
    PRPathAnalysis --> GetLabels["Collect PR Labels"]
    PRPathAnalysis --> GetChangedFiles["Get Modified File Paths"]

    GetTrailers --> TrailerFilter["Check for CI Control Trailers"]

    TrailerFilter -->|skip-ci| SkipAllJobs["Return No Jobs"]
    TrailerFilter -->|ci-exactly| ExactlyJobs["Run Only Specified Jobs"]
    TrailerFilter -->|ci-skip/ci-extra| ModifyDefaultJobs["Modify Default Job Set"]
    TrailerFilter --> DefaultLogic["Default Job Selection"]

    DefaultLogic -->|Path Analysis| EnableDefault["Enable Default Jobs or Skip"]
    EnableDefault --> CheckPresubmitTouchJobs["Add PRESUBMIT_TOUCH_ONLY_JOBS if paths matched"]

    ModifyDefaultJobs --> FinalJobs["Apply trailer-based job add/removal"]

    ExactlyJobs --> FinalJobs
    SkipAllJobs --> FinalJobs
```

#### Key Features

- **Git Trailers**: Special instructions in PR description parsed. Control which jobs to skip, run extra jobs, or run exactly specified jobs.
  - `skip-ci`: skip all CI jobs.
  - `ci-skip`: skip specific jobs.
  - `ci-extra`: add extra jobs.
  - `ci-exactly`: run exactly specified jobs.

- **Path-Based Filtering**: Skips heavy jobs when changes affect only certain paths, like docs or config files.

- **Presubmit and Postsubmit Jobs**: Differentiates jobs that should only run post-merge (e.g., expensive builds) versus those that should run on every PR.

### Skip Path Patterns

Paths that trigger skipping some jobs if only they are modified include:

- `docs/*`
- `third_party/mkdocs-material/*`
- `experimental/*`
- `.github/ISSUE_TEMPLATE/*`
- Various config and documentation file extensions (`*.md`, `*.rst`, `*.yaml`, `*.toml`, etc.)

### Postsubmit Only Jobs

Some jobs are marked as postsubmit-only by default (example: `linux_x64_clang_debug`). These jobs run only after commits merge, unless the PR specifically touches files that enable them.

### PRESUBMIT_TOUCH_ONLY_JOBS

Certain jobs only run on PRs that modify specific workflow files, indicated by patterns like:

- `"linux_arm64_clang"` for changes to `.github/workflows/ci_linux_arm64_clang.yml`
- `"windows_x64_msvc"` for changes matching `*win32*`, `*windows*`, or `*msvc*`

### LLVM Integration PR Detection

IREE detects PRs that integrate changes to the LLVM submodule and forces full CI runs unconditionally:

- Detects via PR title, branch name, or labels matching regexes like `integrate|bump.+llvm`.
- When detected, `configure_ci.py` enables all jobs regardless of other logic.

Sources: [build_tools/github_actions/configure_ci.py:8-213]()

---

## Git Trailer Controls and Usage

To customize CI behavior on a per-PR basis, IREE supports special git trailers in PR bodies parsed by `configure_ci.py`.

| Trailer Name  | Effect                                                | Example                    |
|---------------|-------------------------------------------------------|----------------------------|
| `skip-ci`     | Disable all CI jobs for the change                    | `skip-ci: documentation`   |
| `ci-skip`     | Disable specific jobs by name                          | `ci-skip: windows_x64_msvc`|
| `ci-extra`    | Add additional jobs beyond defaults                   | `ci-extra: runtime_tracing`|
| `ci-exactly`  | Run only explicitly listed jobs                        | `ci-exactly: runtime,linux_x64_bazel` |

These trailers are declared in PR description lines and enable fine-grained control over costly or optional CI jobs. Unknown trailer prefixes starting with reserved prefixes (e.g. `ci-`) cause errors to prevent silent mistakes.

Sources: [build_tools/github_actions/configure_ci.py:58-108]()

---

## Docker Images and Runner Types

### Runner Labels and Usage

IREE uses both GitHub-hosted runners and self-hosted runners with custom labels for platform and hardware affinity.

- **GitHub-hosted runners**: e.g., `ubuntu-24.04`, `windows-2022`, `macos-14`.
- **Self-hosted runners** (for GPUs and special hardware):
  - Labels include `self-hosted` (must be first in the `runs-on` list).
  - Additional qualifiers like `gpu`, `Linux`, `X64`, and hardware model codes (e.g., `gfx1100` for AMD GPUs).
  - Persistent cache runners to speed up expensive dependency installs.

### Docker Images for Builds and Tests

Several specialized Docker containers are used for builds and packaging, especially in release workflows:

- Manylinux-based images for Python wheel building:
  - `ghcr.io/iree-org/manylinux_x86_64@sha256:...` used in `build_package.yml`.
- Images are aligned with platform and Python version support.

Self-hosted runners primarily run bare-metal but coordinate with these containers for repeatable artifact builds when needed.

Sources: [.github/workflows/build_package.yml:170-179](), [.github/workflows/pkgci_test_onnx.yml:21-139](), [.github/workflows/pkgci.yml:49-134]()

---

## Presubmit versus Postsubmit Jobs

IREE CI differentiates between **presubmit** (run on PRs before merging) and **postsubmit** (run after merge) jobs.

| Category                | Description                                  | Example Jobs                             |
|-------------------------|----------------------------------------------|-----------------------------------------|
| Presubmit Jobs          | Run on PRs to catch failures early          | `runtime`, `linux_x64_clang`, `windows_x64_msvc` |
| Postsubmit Only Jobs    | Expensive or experimental, run after merge  | `linux_x64_clang_debug`                  |
| Presubmit Touch-Only Jobs | Run on PRs modifying specific files/workflows | `linux_arm64_clang` if `.github/workflows/ci_linux_arm64_clang.yml` changed |

The job selection logic in `configure_ci.py` enforces these policies by consulting the set of changed paths and job categories.

This flexible model balances thorough validation with efficient resource usage.

Sources: [build_tools/github_actions/configure_ci.py:119-199]()

---

## Summary of CI Data Flow and Key Components

```mermaid
graph TD
    GitEvent["GitHub Event (push, PR, schedule)"] --> ciYML[".github/workflows/ci.yml"]
    ciYML --> SetupJob["setup.yml (job configuration)"]
    SetupJob --> ConfigureCI["build_tools/github_actions/configure_ci.py"]
    ConfigureCI --> JobEnablement["Enabled Jobs JSON output"]
    JobEnablement --> RuntimeJobs["Runtime Test Matrix (ci.yml jobs)"]
    JobEnablement --> FullBuilds["Full Build Jobs (linux/windows workflows)"]
    JobEnablement --> SpecializedJobs["Specialized Workflows"]

    RuntimeJobs --> |runs-on & matrix| PlatformRunner["Runners (GitHub-hosted or self-hosted)"]
    FullBuilds --> PlatformRunner
    SpecializedJobs --> PlatformRunner

    PlatformRunner --> TestExecution["Build and Test Commands"]
    TestExecution --> JobResults["Test logs and status"]
    JobResults --> SummaryJob["ci_summary (aggregate report)"]
    SummaryJob --> GithubUI["GitHub Pull Request and Commit Status UI"]
```

- The main workflow triggers on relevant events.
- `setup.yml` prepares environment and outputs job enablement.
- `configure_ci.py` reads context, PR merge state, trailers, and paths to determine jobs.
- Jobs run on labeled runners optimized by platform and hardware.
- Final `ci_summary` collects job statuses for clear visibility.

Sources: [.github/workflows/ci.yml:1-271](), [build_tools/github_actions/configure_ci.py:1-213]()

---

# References

- `.github/workflows/ci.yml`
- `build_tools/github_actions/configure_ci.py`
- `.github/workflows/build_package.yml`
- `.github/workflows/pkgci.yml`
- `.github/workflows/schedule_candidate_release.yml`
- `.github/workflows/validate_and_publish_release.yml`

---

This detailed architecture and automation pipeline underpin IREE’s robust testing and release system, enabling rapid iteration and high code quality assurance across a diverse set of platforms and hardware targets.

---

# Page: End-to-End Testing Infrastructure

# End-to-End Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/BUILD.bazel](build_tools/BUILD.bazel)
- [build_tools/bazel/cc_binary_benchmark.bzl](build_tools/bazel/cc_binary_benchmark.bzl)
- [build_tools/bazel/iree.bazelrc](build_tools/bazel/iree.bazelrc)
- [build_tools/bazel/iree_bytecode_module.bzl](build_tools/bazel/iree_bytecode_module.bzl)
- [build_tools/bazel/iree_c_module.bzl](build_tools/bazel/iree_c_module.bzl)
- [build_tools/bazel/iree_check_test.bzl](build_tools/bazel/iree_check_test.bzl)
- [build_tools/bin/iree-bazel-cquery](build_tools/bin/iree-bazel-cquery)
- [build_tools/cmake/build_all.sh](build_tools/cmake/build_all.sh)
- [build_tools/cmake/build_and_test_asan.sh](build_tools/cmake/build_and_test_asan.sh)
- [build_tools/cmake/build_and_test_tsan.sh](build_tools/cmake/build_and_test_tsan.sh)
- [build_tools/cmake/build_android.sh](build_tools/cmake/build_android.sh)
- [build_tools/cmake/build_riscv.sh](build_tools/cmake/build_riscv.sh)
- [build_tools/cmake/build_runtime_emscripten.sh](build_tools/cmake/build_runtime_emscripten.sh)
- [build_tools/cmake/ctest_all.sh](build_tools/cmake/ctest_all.sh)
- [build_tools/cmake/iree_bytecode_module.cmake](build_tools/cmake/iree_bytecode_module.cmake)
- [build_tools/cmake/iree_c_module.cmake](build_tools/cmake/iree_c_module.cmake)
- [build_tools/cmake/iree_cc_binary.cmake](build_tools/cmake/iree_cc_binary.cmake)
- [build_tools/cmake/iree_cc_binary_benchmark.cmake](build_tools/cmake/iree_cc_binary_benchmark.cmake)
- [build_tools/cmake/iree_cc_library.cmake](build_tools/cmake/iree_cc_library.cmake)
- [build_tools/cmake/iree_cc_test.cmake](build_tools/cmake/iree_cc_test.cmake)
- [build_tools/cmake/iree_check_test.cmake](build_tools/cmake/iree_check_test.cmake)
- [build_tools/cmake/iree_copts.cmake](build_tools/cmake/iree_copts.cmake)
- [build_tools/cmake/iree_e2e_generated_runner_test.cmake](build_tools/cmake/iree_e2e_generated_runner_test.cmake)
- [build_tools/cmake/iree_hal_cts_test_suite.cmake](build_tools/cmake/iree_hal_cts_test_suite.cmake)
- [build_tools/cmake/iree_lit_test.cmake](build_tools/cmake/iree_lit_test.cmake)
- [build_tools/cmake/iree_macros.cmake](build_tools/cmake/iree_macros.cmake)
- [build_tools/cmake/iree_native_test.cmake](build_tools/cmake/iree_native_test.cmake)
- [build_tools/cmake/iree_python.cmake](build_tools/cmake/iree_python.cmake)
- [build_tools/cmake/iree_static_linker_test.cmake](build_tools/cmake/iree_static_linker_test.cmake)
- [build_tools/cmake/iree_wasm_library.cmake](build_tools/cmake/iree_wasm_library.cmake)
- [build_tools/cmake/run_riscv_test.sh](build_tools/cmake/run_riscv_test.sh)
- [build_tools/cmake/test_riscv.sh](build_tools/cmake/test_riscv.sh)
- [build_tools/github_actions/build_dist.py](build_tools/github_actions/build_dist.py)
- [build_tools/riscv/riscv_bootstrap.sh](build_tools/riscv/riscv_bootstrap.sh)
- [compiler/src/CMakeLists.txt](compiler/src/CMakeLists.txt)
- [compiler/src/iree/compiler/CMakeLists.txt](compiler/src/iree/compiler/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Common/test/bufferize_copy_only_dispatches.mlir](compiler/src/iree/compiler/Codegen/Common/test/bufferize_copy_only_dispatches.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/iree_comprehensive_bufferize.mlir](compiler/src/iree/compiler/Codegen/Common/test/iree_comprehensive_bufferize.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/Transforms/BufferizationInterfaces.cpp](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/Transforms/BufferizationInterfaces.cpp)
- [compiler/src/iree/compiler/Codegen/Interfaces/BufferizationInterfaces.cpp](compiler/src/iree/compiler/Codegen/Interfaces/BufferizationInterfaces.cpp)
- [compiler/src/iree/compiler/Codegen/Interfaces/PartitionableLoopsInterface.cpp](compiler/src/iree/compiler/Codegen/Interfaces/PartitionableLoopsInterface.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/SliceUtils.cpp](compiler/src/iree/compiler/Codegen/Utils/SliceUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/SliceUtils.h](compiler/src/iree/compiler/Codegen/Utils/SliceUtils.h)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/convert_to_online_attention.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/convert_to_online_attention.mlir)
- [docs/website/docs/building-from-source/android.md](docs/website/docs/building-from-source/android.md)
- [docs/website/docs/building-from-source/getting-started.md](docs/website/docs/building-from-source/getting-started.md)
- [docs/website/docs/building-from-source/ios.md](docs/website/docs/building-from-source/ios.md)
- [docs/website/docs/building-from-source/riscv.md](docs/website/docs/building-from-source/riscv.md)
- [docs/website/docs/developers/building/cmake-options.md](docs/website/docs/developers/building/cmake-options.md)
- [runtime/src/BUILD.bazel](runtime/src/BUILD.bazel)
- [runtime/src/CMakeLists.txt](runtime/src/CMakeLists.txt)
- [runtime/src/iree/CMakeLists.txt](runtime/src/iree/CMakeLists.txt)
- [runtime/src/iree/base/BUILD.bazel](runtime/src/iree/base/BUILD.bazel)
- [runtime/src/iree/base/CMakeLists.txt](runtime/src/iree/base/CMakeLists.txt)
- [runtime/src/iree/base/internal/BUILD.bazel](runtime/src/iree/base/internal/BUILD.bazel)
- [runtime/src/iree/base/internal/CMakeLists.txt](runtime/src/iree/base/internal/CMakeLists.txt)
- [runtime/src/iree/hal/BUILD.bazel](runtime/src/iree/hal/BUILD.bazel)
- [runtime/src/iree/hal/CMakeLists.txt](runtime/src/iree/hal/CMakeLists.txt)
- [runtime/src/iree/hal/api.h](runtime/src/iree/hal/api.h)
- [tests/e2e/linalg/BUILD.bazel](tests/e2e/linalg/BUILD.bazel)
- [tests/e2e/linalg/CMakeLists.txt](tests/e2e/linalg/CMakeLists.txt)
- [tests/e2e/linalg/narrow_n_matmuls.mlir](tests/e2e/linalg/narrow_n_matmuls.mlir)
- [tests/e2e/linalg_ext_ops/BUILD.bazel](tests/e2e/linalg_ext_ops/BUILD.bazel)
- [tests/e2e/linalg_ext_ops/CMakeLists.txt](tests/e2e/linalg_ext_ops/CMakeLists.txt)
- [tests/e2e/linalg_ext_ops/attention.mlir](tests/e2e/linalg_ext_ops/attention.mlir)
- [tests/e2e/regression/BUILD.bazel](tests/e2e/regression/BUILD.bazel)
- [tests/e2e/regression/CMakeLists.txt](tests/e2e/regression/CMakeLists.txt)
- [tests/e2e/stablehlo_ops/BUILD.bazel](tests/e2e/stablehlo_ops/BUILD.bazel)
- [tests/e2e/stablehlo_ops/CMakeLists.txt](tests/e2e/stablehlo_ops/CMakeLists.txt)
- [tests/e2e/tosa_ops/BUILD.bazel](tests/e2e/tosa_ops/BUILD.bazel)
- [tests/e2e/tosa_ops/CMakeLists.txt](tests/e2e/tosa_ops/CMakeLists.txt)
- [tests/riscv32/smoke.sh](tests/riscv32/smoke.sh)
- [tests/transform_dialect/cpu/matmul_library_call.mlir](tests/transform_dialect/cpu/matmul_library_call.mlir)

</details>



This document details the IREE end-to-end (E2E) testing infrastructure, designed to comprehensively validate the compilation and execution pipeline from MLIR input through bytecode generation to runtime execution. It covers key CMake macros (`iree_generated_e2e_runner_test`, `iree_lit_test_suite`, `iree_native_test`, and `iree_check_test`), the organization of E2E test suites under `tests/e2e`, benchmark infrastructure, and RISC-V cross-compilation testing using QEMU.

---

## 1. Core Testing Framework Architecture

IREE's E2E testing revolves around `iree-check-module`, a tool that compiles MLIR sources to bytecode and runs them on various runtime drivers. The tests use layered CMake macros and integrate with the CMake and Bazel build systems to cover diverse backend-driver combinations and hardware.

### 1.1 Test Macro Hierarchy

The main available test macros organize tests by input sources, backends, and execution modes:

```mermaid
graph LR
    subgraph "Core Test Macros"
        ICheck["iree_check_test"] -->|Single MLIR file, single backend/driver| ICheckSuite["iree_check_single_backend_test_suite"]
        ICheckSuite -->|Multiple MLIR files, single backend/driver| ICheckMulti["iree_check_test_suite"]
    end
    subgraph "Specialized Test Types"
        IGenMatmul["iree_generated_e2e_runner_test"] -->|Generator-driven matmul/conv tests| IGenMatmulExec["Execute generated tests"]
        ILit["iree_lit_test_suite"] -->|LLVM LIT style regression tests| ILitExec["Run with FileCheck and tools"]
        INative["iree_native_test"] -->|Native binary execution| INativeExec["Invoke binaries"]
    end
    subgraph "Supporting Functionality"
        IBytecode["iree_bytecode_module"] -->|Compile MLIR to bytecode (.vmfb)| ICompiler["iree-compile invocation"]
    end
```

This macro hierarchy clearly distinguishes:
- **Bytecode validation tests** (`iree_check_test` variants) focusing on correctness.
- **Generated runtime tests** for complex kernels (`iree_generated_e2e_runner_test`).
- **Regression style tests** using LLVM LIT.
- **Native binary execution tests**.
- **Compilation helpers** invoked by higher level macros.

**Sources:**  
[build_tools/cmake/iree_check_test.cmake:21-45](),  
[tests/e2e/matmul/CMakeLists.txt:13-39](),  
[tests/e2e/regression/CMakeLists.txt:13-34](),  
[build_tools/cmake/iree_bytecode_module.cmake:7-38]()

---

## 2. Bytecode Module Compilation and Validation

The E2E tests achieve thorough coverage by compiling MLIR files to IREE bytecode (`.vmfb` files) targeting multiple backend- and driver-configurations, then running these compiled modules.

### 2.1 Backend and Driver Matrix

Common tested target backends and runtime drivers include:

| Target Backend | Runtime Driver | Role / Use Case                       |
|----------------|----------------|-------------------------------------|
| llvm-cpu       | local-task     | Multithreaded CPU execution          |
| vmvx           | local-task     | Microkernel CPU backend               |
| vulkan-spirv   | vulkan         | GPU execution with Vulkan             |
| cuda           | cuda           | NVIDIA GPU execution                  |
| rocm           | hip            | AMD GPU execution                    |

These combinations cover CPU and various GPU platforms for broad validation.

### 2.2 Test Enabling and Filtering Logic

The `iree_check_test` macro verifies prerequisites before defining a test. The filtering employs:

- **Compiler availability**: Ensures compiler or host tools exist.
- **Input type support**: E.g., stablehlo, tosa, torch.
- **Backend availability**: Checks if the backend is enabled in the build.
- **Hardware driver support**: Verifies the driver is enabled.
- **Label-based filtering**: Excludes tests based on labels like `noriscv`, `nowasm`, and sanitizer filters.

```mermaid
graph TB
    subgraph "Compilation Preconditions"
        A["_BYTECODE_MODULE_BUILD_ENABLED"] --> B["Check compiler availability"]
        B --> C["Verify input dialect support"]
        C --> D["Verify target backend support"]
        D --> E["Check target-specific conditions"]
    end

    subgraph "Runtime Preconditions"
        F["_TEST_DISABLED"] --> G["Check driver availability"]
        G --> H["Label-based exclusion checks"]
        H --> I["Platform-specific exclusions"]
    end

    subgraph "Label Exclusions"
        J["iree_is_bytecode_module_test_excluded_by_labels()"] --> K["'noriscv' label on RISC-V arch"]
        J --> L["'nowasm' label on Emscripten builds"]
        J --> M["'noasan' with AddressSanitizer builds"]
        J --> N["'hostonly' filtered during cross-compiles"]
    end
```

**Sources:**  
[build_tools/cmake/iree_check_test.cmake:7-19](),  
[build_tools/cmake/iree_check_test.cmake:67-108](),  
[build_tools/cmake/iree_check_test.cmake:118-148]()

---

## 3. Matrix Multiplication E2E Testing

Matrix multiplication (matmul) tests are critical and use generated tests to cover diverse shapes, data types, and lowering configurations.

### 3.1 Matmul Test Generation and Execution Flow

`generate_e2e_matmul_tests.py` produces MLIR kernels and execution configurations, which are exercised by tests enabled via the `iree_generated_e2e_runner_test` macro.

```mermaid
graph TB
    subgraph "Natural Language Space"
      G[("TestShape (m,n,k,accumulate)")] --> GenFunc["generate_function()"]
      DT[("MatrixElemTypeId (f32, f16, i8, bf16, etc.)")] --> GenCall["generate_call()"]
      CL["CompilationInfoId (lowering strategies)"] --> GenCall

      GenCall --> RunArgs["Return iree-run-module flags"]
    end

    subgraph "Code Entity Space"
      GenFunc -.-> MLIRMatmulOp["mlir struct linalg.matmul op"]
      GenCall -.-> CmdArgs["Command-line args for iree-run-module"]
      iree_generated_e2e_runner_test -->|Calls| GenCall
      iree_generated_e2e_runner_test -->|Generates source| GeneratedMLIR["tests/e2e/matmul/*.mlir"]
      GeneratedMLIR -->|Compiled by| iree-compile
      CompiledVMFB -->|Run by| iree-e2e-matmul-test
    end
```

The generator defines test data by enumerating:
- Matrix shapes (m, n, k, accumulate flag)
- Element types (float32, int8, bf16, etc.)
- Compilation info (various lowering variants and flags)

The produce MLIR kernels are compiled and tested for each backend-driver combination, ensuring correctness for myriad parameter combinations.

### 3.2 CPU Feature Variants

Matmul tests can specify CPU feature variants to exercise architecture-specific optimizations:

| Variant Name      | Features String                        | Backend Flags / Notes                              |
|-------------------|-------------------------------------|---------------------------------------------------|
| arm_64:sme        | `+sve,+sme`                          | `--iree-llvmcpu-target-triple=aarch64...`         |
| x86_64:avx512vnni | `+avx512f,+avx512vnni,+avx512dq,...` | `--iree-llvmcpu-target-cpu=generic`                |
| generic           | Default                             | Standard lowering with no feature specific flags  |

This allows validation of specific LLVM CPU targets and respective optimized code paths.

**Sources:**  
[tests/e2e/matmul/generate_e2e_matmul_tests.py:107-154](),  
[tests/e2e/matmul/CMakeLists.txt:13-38](),  
[tests/e2e/matmul/BUILD.bazel:116-137]()

---

## 4. Specialized Testing Scenarios

### 4.1 LIT Regression Tests

The `iree_lit_test_suite` macro creates regression test suites integrated with LLVM's LIT framework. These tests typically run MLIR-based passes and verify IR transformations using `FileCheck` and related tooling.

They reside mainly in `tests/e2e/regression/` and cover compiler and runtime correctness.

**Sources:**  
[tests/e2e/regression/CMakeLists.txt:13-34](),  
[tests/e2e/regression/BUILD.bazel:29-53]()

### 4.2 RISC-V Cross-Compilation Testing with QEMU

IREE supports RISC-V target hardware via cross-compilation and QEMU emulation for CI and local testing.

- **Bootstrap Script**: `build_tools/riscv/riscv_bootstrap.sh` setups the RISC-V toolchain, environment, and dependencies for building.
- **Test Runner Script**: `build_tools/cmake/run_riscv_test.sh` launches tests on QEMU with proper arguments, simulating specific CPU features (`-cpu rv64,v=true`).
- **Smoke Tests**: Basic sanity checks under `tests/riscv32/smoke.sh` validate runtime and compiler on RISC-V.

This setup enables validation of RISC-V backend and runtime functionality within CI without real hardware.

**Sources:**  
[build_tools/cmake/run_riscv_test.sh:1-23](),  
[build_tools/riscv/riscv_bootstrap.sh:1-30](),  
[tests/riscv32/smoke.sh:1-20]()

---

## 5. Benchmark Infrastructure

Performance benchmarks are part of the E2E testing strategy.

- The `iree-benchmark-module` tool runs compiled modules with detailed timing and hardware counter collection.
- `run_benchmarks.sh` orchestrates benchmark runs on target hardware or CI environments.
- `export_benchmark_config.py` produces JSON configurations detailing benchmark suites, driver parameters, devices, and compiler flags to automate benchmarking workflows.

This infrastructure supports performance regression detection and hardware-specific profiling.

**Sources:**  
[build_tools/cmake/iree_check_test.cmake:159-165](),  
[tests/e2e/matmul/CMakeLists.txt:29-34]()

---

## 6. Summary of Core CMake Macros in Testing Infrastructure

| Macro Name                      | Purpose                                             | Implementation Summary                                     |
|--------------------------------|-----------------------------------------------------|------------------------------------------------------------|
| `iree_bytecode_module`          | Compiles MLIR source files to IREE bytecode modules | Wraps `iree-compile` and handles flags for backend selection [build_tools/cmake/iree_bytecode_module.cmake:130-144]() |
| `iree_check_test`               | End-to-end correctness testing: compile + run       | Runs `iree-check-module` with option to test compilation or execution [build_tools/cmake/iree_check_test.cmake:181-214]() |
| `iree_check_single_backend_test_suite` | Defines suites of `iree_check_test` on multiple MLIR files, single backend | Macro calls multiple `iree_check_test` on predefined MLIR sources |
| `iree_generated_e2e_runner_test` | Generates tests (e.g. matmul) and runs them          | Invokes Python test generators, compiling and running output tests |
| `iree_lit_test_suite`           | Runs LLVM LIT-style regression tests                 | Integrates with `FileCheck`, passes, and `iree-run-mlir`      |
| `iree_native_test`              | Runs compiled native executables                      | Executes native binaries with configured args and checks    |

These macros build the foundation of IREE's multi-backend test coverage.

**Sources:**  
[build_tools/cmake/iree_bytecode_module.cmake:7-38](),  
[build_tools/cmake/iree_check_test.cmake:45-56](),  
[build_tools/cmake/iree_c_module.cmake:28-45](),  
[build_tools/cmake/iree_native_test.cmake:21-40]()

---

# Appendix: E2E Testing Infrastructure Mermaid Diagram Bridging Concept to Code

```mermaid
graph LR
  NL["Natural Language Concepts"] -->|translate to| CMake["CMake macros"]
  CMake -->|generate| MLIR["MLIR source files"]
  MLIR -->|compile via| IreeCompile["`iree-compile` tool"]
  IreeCompile -->|output| Bytecode["Bytecode file (.vmfb)"]
  Bytecode -->|execute with| Runtime["IREE runtime drivers"]
  Runtime -->|validate| TestResult["Test pass/fail"]

  subgraph "Macros"
    ICheckTest["iree_check_test"]
    ICheckSuite["iree_check_single_backend_test_suite"]
    IGenE2E["iree_generated_e2e_runner_test"]
    ILitTest["iree_lit_test_suite"]
    INativeTest["iree_native_test"]
  end

  NL --> ICheckTest
  NL --> IGenE2E
  NL --> ILitTest
  NL --> INativeTest
  ICheckTest --> IreeCompile
  IGenE2E --> IreeCompile
  ILitTest --> Runtime
  INativeTest --> Runtime
```

---

# References

- CMake macros and details: `build_tools/cmake/iree_check_test.cmake`, `build_tools/cmake/iree_bytecode_module.cmake`, `build_tools/cmake/iree_native_test.cmake`, `build_tools/cmake/iree_lit_test.cmake`, `build_tools/cmake/iree_e2e_generated_runner_test.cmake`.
- Matmul tests and test generation: `tests/e2e/matmul/` directory including `generate_e2e_matmul_tests.py` and related `CMakeLists.txt`.
- RISC-V setup: `build_tools/riscv/riscv_bootstrap.sh`, `build_tools/cmake/run_riscv_test.sh`.
- Benchmarking: scripts such as `run_benchmarks.sh` and `export_benchmark_config.py`.

---

**Sources:**  
[build_tools/cmake/iree_check_test.cmake:7-19,45-56,67-108,118-148,159-165]()  
[tests/e2e/matmul/CMakeLists.txt:13-39,37-38,142-146]()  
[tests/e2e/matmul/generate_e2e_matmul_tests.py:107-154]()  
[tests/e2e/regression/CMakeLists.txt:13-34]()  
[tests/e2e/stablehlo_ops/CMakeLists.txt:18-315]()  
[tests/e2e/linalg/CMakeLists.txt:13-217]()  
[build_tools/cmake/iree_bytecode_module.cmake:7-38,130-144]()  
[build_tools/cmake/iree_lit_test.cmake]()  
[build_tools/cmake/iree_native_test.cmake:21-40]()  
[build_tools/cmake/iree_e2e_generated_runner_test.cmake]()  
[build_tools/cmake/run_riscv_test.sh:1-23]()  
[build_tools/riscv/riscv_bootstrap.sh:1-30]()  
[tests/riscv32/smoke.sh:1-20]()

---

# Page: GPU Matrix Multiplication Testing

# GPU Matrix Multiplication Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/plugins/target/ROCM/test/target_device_features.mlir](compiler/plugins/target/ROCM/test/target_device_features.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUConvertToCoalescedDMA.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUConvertToCoalescedDMA.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_convert_to_coalesced_dma.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_convert_to_coalesced_dma.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUDialect.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUDialect.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUInterfaces.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUInterfaces.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/bufferize_coalesced_gather_dma.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/bufferize_coalesced_gather_dma.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_attrs.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_attrs.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_ops.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/BufferizationInterfaces.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/BufferizationInterfaces.cpp)
- [tests/e2e/matmul/BUILD.bazel](tests/e2e/matmul/BUILD.bazel)
- [tests/e2e/matmul/CMakeLists.txt](tests/e2e/matmul/CMakeLists.txt)
- [tests/e2e/matmul/compilation_info.py](tests/e2e/matmul/compilation_info.py)
- [tests/e2e/matmul/generate_e2e_batch_matmul_tests.py](tests/e2e/matmul/generate_e2e_batch_matmul_tests.py)
- [tests/e2e/matmul/generate_e2e_matmul_tests.py](tests/e2e/matmul/generate_e2e_matmul_tests.py)

</details>



## Purpose and Scope

This document details IREE's end-to-end (e2e) matrix multiplication (matmul) testing infrastructure, focusing on GPU backend validation. It covers the test suite implemented by the Python script `generate_e2e_matmul_tests.py` along with its configuration of matrix shapes (`TestShape`), compilation strategies (`CompilationInfoId`), data type combinations, and how tests span backends such as CUDA, ROCm, and Vulkan. The aim is to ensure correctness and performance across a wide spectrum of matrix shapes, data types, and GPU hardware targets.

## Test Infrastructure Overview

IREE's matmul testing consists of three primary spaces:

1. **Test Generation Space**  
   Includes Python modules defining test shapes, compilation info, and MLIR code generation.

2. **Build System Space**  
   CMake and Bazel rules generate and build the tests into `.vmfb` modules.

3. **Execution Space**  
   The built tests are run with the `iree-e2e-matmul-test` binary on GPUs using respective HAL drivers.

```mermaid
graph TB
    subgraph "TestGenerationSpace"
        gen["generate_e2e_matmul_tests.py"]
        common["common.py (Shapes/Types)"]
        compinfo["compilation_info.py (CompilationInfoId variants)"]
        code["generate_code.py (MLIR Emitter)"]
    end
    
    subgraph "BuildSystemSpace"
        cmake["CMakeLists.txt (iree_generated_e2e_runner_test macro)"]
        bazel["BUILD.bazel (iree_generated_e2e_runner_test macro)"]
        vmfb["Compiled VMFB Modules"]
    end
    
    subgraph "ExecutionSpace"
        runner["iree-e2e-matmul-test (Runner)"]
        hal["HAL Drivers (CUDA, ROCm, Vulkan)"]
        gpu["GPU Hardware (gfx942, sm_80, etc.)"]
    end
    
    gen --> common
    gen --> compinfo
    gen --> code
    code --> cmake
    code --> bazel
    cmake & bazel --> vmfb
    vmfb --> runner
    runner --> hal
    hal --> gpu
```

Sources:  
[tests/e2e/matmul/generate_e2e_matmul_tests.py:1-26](),  
[tests/e2e/matmul/CMakeLists.txt:13-39](),  
[tests/e2e/matmul/BUILD.bazel:17-26]()

---

## Test Generation System

The test generator `generate_e2e_matmul_tests.py` coordinates the creation of complete MLIR functions and corresponding calls testing matmul operations for a variety of configurations.

### Key Configuration Entities

| Code Symbol | Description | Location |
|-|-|-|
|`TestShape`|Defines matrix multiplication shapes with fields `m`, `k`, `n`, and `accumulate` bool indicating if accumulator should be used.|[tests/e2e/matmul/generate_e2e_matmul_tests.py:34-61]()|
|`ShapesId`|Identifiers for shape collections: `DEFAULT`, `SMALL`, `LARGE`, `EASY_LARGE_STATIC`, `CUSTOM_MNK` (with custom args).|[tests/e2e/matmul/generate_e2e_matmul_tests.py:22-104]()|
|`CompilationInfoId`|Defines compilation strategy variants for lowering, including GPU-specific strategies like `LLVMGPUVectorDistributeMFMA`.|[tests/e2e/matmul/generate_e2e_matmul_tests.py:120-126]()|
|`MatrixElemTypeId`|Enumerates matrix element data types such as `f32`, `f16`, `bf16`, `i8`, `i32`.|[tests/e2e/matmul/generate_e2e_matmul_tests.py:108-110]()|

### Shape Selection Logic

- The function `get_test_shapes(shapes_id, accumulate=True)` returns a list of `TestShape` instances for the requested shape set.
- `SMALL` shapes include minimal and rectangular matrices, e.g., 1x1x1 with and without accumulation, powers of two, and special cases exercising corner conditions.
- `LARGE` shapes include large, unaligned rectangles designed to stress test compilations and runtime.
- `CUSTOM_MNK` allows dynamic shape setting via command-line.
- Accumulation options determine if tests include accumulator initialization.

### Test Function and Call Generation

For each combination of:

- `lhs_type`, `rhs_type`, `acc_type`, `mx_scale_type`
- `mx_block_size`
- `shapes_id`
- `transpose_rhs` flag
- `CompilationInfoId`
  
The generator produces:

- A set of MLIR matmul function definitions with correct lowering attributes.
- Corresponding test calls invoking these functions with appropriate runtime parameters.

Functions are deduplicated by name, while calls are accumulated to cover dynamic/static shapes with different runtime arguments.

Sources:  
[tests/e2e/matmul/generate_e2e_matmul_tests.py:22-147]()

---

## Target Backends and Drivers

The tests cover multiple target backends implemented via IREE's Hardware Abstraction Layer (HAL):

| Backend | Usage | Key Compilation Flags / Features | Typical Drivers |
|-|-|-|-|
|`llvm-cpu`|CPU reference baseline|`--iree-opt-data-tiling` (data-tiling), `--iree-llvmcpu-enable-ukernels=[all|none]`, scalable vectorization flags, CPU feature variants such as `arm_64:sme:+sme`|`local-task`|
|`rocm`|AMD GPU backend using HIP|`--iree-rocm-target=gfx942` (or other AMD chip), selection of GPU features, MMA instructions targeting|`hip`|
|`cuda`|NVIDIA GPU backend|CUDA specific MMA intrinsics, vector distribution strategies|`cuda`|
|`vulkan`|Vulkan backend for cross-vendor GPU support|SPIR-V lowering, vectorization extensions|`vulkan`|

### Compilation Flags Examples

- CPU tests distinguish microkernel use with `--iree-llvmcpu-enable-ukernels`
- Arm SME tests include feature-specific flags like `--iree-llvmcpu-target-triple=aarch64-unknown-unknown` and preprocessing pass pipelines for transpose and peel strategies.
- ROCm tests specify targets by chip, e.g., `gfx942` using `--iree-rocm-target`.
- CUDA tests use specific `CompilationInfoId` enumerations which tune MMA distribution strategies and optimizations.

These configurations ensure tests cover hardware-specific lowering and scheduling paths specialized for each backend's SIMD and MMA instruction set.

Sources:  
[tests/e2e/matmul/CMakeLists.txt:35-119](),  
[tests/e2e/matmul/BUILD.bazel:30-185]()

---

## Test Execution and Validation

### Test Registration and Running

- The CMake and Bazel build infrastructure use the macro `iree_generated_e2e_runner_test` to define and register tests.
- Each test specifies:
  - `NAME`
  - `TEST_TYPE` (`matmul`)
  - `GENERATOR` (`generate_e2e_matmul_tests.py`)
  - `GENERATOR_ARGS` (data types, compilation info, etc.)
  - `TEST_RUNNER` (`iree_tools_testing_e2e_iree-e2e-matmul-test`)
  - `TARGET_BACKENDS` (e.g., `llvm-cpu`, `rocm`, `cuda`)
  - `DRIVERS` (e.g., `local-task`, `hip`, `cuda`)
  - `COMPILER_FLAGS` (backend and target specific flags)
  - `LABELS` (to include/exclude based on hardware availability or features)
  - `TARGET_CPU_FEATURES_VARIANTS` (CPU feature sets to test)

### Runtime Process

The `iree-e2e-matmul-test` binary:

1. Loads the compiled `.vmfb` executable.
2. Initializes the HAL driver associated with the backend.
3. Sets up device and command buffers.
4. Runs the matmul tests on hardware or device emulator.
5. Compares output results against reference CPU computations.
6. Validates correctness and collects any profiling/performance info.

### Cross-Compilation and Emulation

- For platforms without native execution support (e.g., RISC-V), tests run under QEMU emulator wrapped by `run_riscv_test.sh`.
- Execution passes parameters to the emulator with configured sysroots and CPU features.
- Result codes report pass/fail generated by the IREE runner.

```mermaid
sequenceDiagram
    participant CMake as CMake/CTest
    participant Wrapper as run_riscv_test.sh
    participant QEMU as QEMU Emulator
    participant Runner as iree-run-module

    CMake->>Wrapper: Invoke test binary
    Wrapper->>QEMU: Start with sysroot and CPU features
    QEMU->>Runner: Execute matmul test
    Runner-->>QEMU: Return test status
    QEMU-->>Wrapper: Return execution status
    Wrapper-->>CMake: Report test pass/fail
```

Sources:  
[build_tools/cmake/iree_native_test.cmake:136-160](),  
[build_tools/cmake/test_riscv.sh:65-74](),  
[tests/e2e/matmul/CMakeLists.txt:27-38]()

---

## CompilationInfoId Variants and Data Type Combinations

### CompilationInfoId

This entity abstracts different lowering and scheduling strategies:

- For example, `LLVMGPUVectorDistributeMFMA` for targeting NVIDIA-style MMA intrinsic lowered kernels.
- `LLVMGPUVectorDistribute` for distributed vectorization without MMA.
- These impact tiling sizes, data layout, intrinsic selection, and pipeline configurations.

The test generator enumerates over these IDs to cover all supported lowering styles per backend, combined with matrix types.

### Data Type Combinations

Supported matrix element types include:

- Floating point: `f32`, `f16`, `bf16`
- Integer types: `i8`, `i32`
  
The tests instantiate every combination of LHS/RHS types with valid accumulator types, enabling validation of truncation, promotion, mixed-precision accumulation, etc.

For example:

- `(lhs_rhs_type=f32, acc_type=f32)`
- `(lhs_rhs_type=f16, acc_type=f32)`
- `(lhs_rhs_type=i8, acc_type=i32)`

These combinations exercise backend-specific lowering, such as use of specialized MMA intrinsics on GPUs or microkernels on CPU.

### Shape and Dynamicity Combination

The code also tests dynamic vs static shapes, exercising correctness and functional coverage on shape polymorphism.

Sources:  
[tests/e2e/matmul/generate_e2e_matmul_tests.py:120-147](),  
[tests/e2e/matmul/BUILD.bazel:30-185]()

---

## GPU Target Specializations via IREEGPUAttrs and KnownTargets

The GPU backend uses rich attributes defined in `IREEGPUAttrs` to encapsulate hardware capabilities, target-specific limits, and lowering configuration metadata.

### Key Classes and Concepts:

| Class / Struct | Description |
|-|-|
|`IREEGPU::LoweringConfigAttr`|Attribute to drive GPU-specific lowering including workgroup tile sizes.|
|`TargetAttr` & `TargetWgpAttr`|Represent known GPU target details like supported MMA intrinsics, maximal thread group sizes, subgroup sizes, and loading instructions.|
|`CompilationInfo`|Encapsulates compilation knob sets used by test configurations to target MMA, vectorization, and data tiling strategies.|

The target database (`KnownTargets.cpp`) contains static structs describing features and limits of GPU architectures (AMD GFX/GMC series, NVIDIA devices), allowing tests to select valid configurations matching hardware capabilities.

### Use in Tests

The `CompilationInfoId` used in test generation corresponds to varying attributes affecting:

- Vector width
- Use of MMA intrinsic maps (e.g., MFMA, WMMA)
- Workgroup sizes
- Thread distribution and swizzling strategies

This enables e2e tests to exercise backend lowering against all valid GPU capabilities.

Sources:  
[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.cpp:1-163](),  
[compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp:1-171](),  
[compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:1-184]()

---

## Summary Mermaid Diagram: From Natural Language to Code Entities

```mermaid
graph LR
    "MatmulTestSuite"["IREE e2e Matmul Test Suite"] --> "generate_e2e_matmul_tests.py"["generate_e2e_matmul_tests.py (test generator)"]
    "generate_e2e_matmul_tests.py" --> "TestShape"["TestShape (matrix dimensions)"]
    "generate_e2e_matmul_tests.py" --> "CompilationInfoId"["CompilationInfoId (backend compilation config)"]
    "generate_e2e_matmul_tests.py" --> "MatrixElemTypeId"["MatrixElemTypeId (data type enum)"]
    "generate_e2e_matmul_tests.py" --> "MLIRTestFunctions"["Generated MLIR Test Functions"]
    
    "MLIRTestFunctions" --> "CMakeLists.txt"["CMake `iree_generated_e2e_runner_test`"]
    "CMakeLists.txt" --> "TestExecution"["`iree-e2e-matmul-test` runner"]
    "TestExecution" --> "HALDrivers"["HAL Drivers (CUDA, ROCm, Vulkan)"]
    "HALDrivers" --> "GPUHardware"["GPU Hardware e.g. gfx942, sm_80"]

    subgraph "Backend Compilation Config"
        "CompilationInfoId" --> "IREEGPUAttrs"["IREEGPUAttrs (lowering config attributes)"]
        "IREEGPUAttrs" --> "KnownTargets"["KnownTargets.cpp (GPU target database)"]
    end
```

---

## Labeling and Test Selection Controls

Labels are used extensively to control test execution environment suitability:

| Label | Meaning | Usage Detail |
|-|-|-|
|`noriscv`|Test excludes riscv emulation runs|f16/bf16 types trigger assertions on riscv emulator, so excluded here.|
|`nowasm`|Excludes WebAssembly target|Same root issues as riscv, used conservatively.|
|`requires-arm-sme`|Test requires Arm Scalable Matrix Extensions|Used to gate tests targeting Arm SME instructions, including specialized `transpose` / `peel` strategies.|
|`requires-gpu-rocm`|Requires AMD GPU ROCm hardware|Ensures tests only run on CI with ROCm-enabled runners.|
|`requires-gpu-cuda`|Requires NVIDIA CUDA hardware|Similarly ensures correct runner affinity.|

These labels help reduce flaky or infeasible test runs in incompatible environments or hardware configurations.

Sources:  
[tests/e2e/matmul/BUILD.bazel:48-52](),  
[tests/e2e/matmul/CMakeLists.txt:35-38](),  
[build_tools/cmake/iree_check_test.cmake:7-19]()

---

# References

- `tests/e2e/matmul/generate_e2e_matmul_tests.py` for test generation logic and `TestShape`, `CompilationInfoId` definitions.  
- `tests/e2e/matmul/CMakeLists.txt` and `tests/e2e/matmul/BUILD.bazel` for test registration and targeting CPU/GPU backends.  
- `compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.*` and `KnownTargets.cpp` for GPU lowering attributes and hardware specifics.  
- Build tool CMake configurations for test execution orchestration and labeling.

This infrastructure ensures comprehensive GPU matrix multiplication coverage with an extendable and maintainable test generation system.

---

# Page: Package CI and External Framework Testing

# Package CI and External Framework Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_clang_tidy.yml](.github/workflows/build_clang_tidy.yml)
- [.github/workflows/build_package.yml](.github/workflows/build_package.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/clang_tidy.yml](.github/workflows/clang_tidy.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/oneshot_candidate_release.yml](.github/workflows/oneshot_candidate_release.yml)
- [.github/workflows/pkgci.yml](.github/workflows/pkgci.yml)
- [.github/workflows/pkgci_build_packages.yml](.github/workflows/pkgci_build_packages.yml)
- [.github/workflows/pkgci_test_amd_w7900.yml](.github/workflows/pkgci_test_amd_w7900.yml)
- [.github/workflows/pkgci_test_android.yml](.github/workflows/pkgci_test_android.yml)
- [.github/workflows/pkgci_test_nvidia_t4.yml](.github/workflows/pkgci_test_nvidia_t4.yml)
- [.github/workflows/pkgci_test_onnx.yml](.github/workflows/pkgci_test_onnx.yml)
- [.github/workflows/pkgci_test_pjrt.yml](.github/workflows/pkgci_test_pjrt.yml)
- [.github/workflows/pkgci_test_riscv64.yml](.github/workflows/pkgci_test_riscv64.yml)
- [.github/workflows/pkgci_test_sharktank.yml](.github/workflows/pkgci_test_sharktank.yml)
- [.github/workflows/pkgci_test_tensorflow.yml](.github/workflows/pkgci_test_tensorflow.yml)
- [.github/workflows/pkgci_test_torch.yml](.github/workflows/pkgci_test_torch.yml)
- [.github/workflows/pkgci_unit_test.yml](.github/workflows/pkgci_unit_test.yml)
- [.github/workflows/publish_website.yml](.github/workflows/publish_website.yml)
- [.github/workflows/samples.yml](.github/workflows/samples.yml)
- [.github/workflows/schedule_candidate_release.yml](.github/workflows/schedule_candidate_release.yml)
- [.github/workflows/validate_and_publish_release.yml](.github/workflows/validate_and_publish_release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtPureOps.td](compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtPureOps.td)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/FoldUnitExtentDims.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/FoldUnitExtentDims.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/ReshapeFusion.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/ReshapeFusion.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/fold_unit_dims.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/fold_unit_dims.mlir)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/reshape_fusion.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/reshape_fusion.mlir)
- [compiler/src/iree/compiler/DispatchCreation/FoldUnitExtentDims.cpp](compiler/src/iree/compiler/DispatchCreation/FoldUnitExtentDims.cpp)
- [compiler/src/iree/compiler/DispatchCreation/test/fold_unit_dims.mlir](compiler/src/iree/compiler/DispatchCreation/test/fold_unit_dims.mlir)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_cpu_llvm_sync_O0.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_cpu_llvm_sync_O0.json)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_cpu_llvm_sync_O2.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_cpu_llvm_sync_O2.json)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_cuda_O0.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_cuda_O0.json)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_hip_rdna3_O0.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_hip_rdna3_O0.json)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_hip_rdna3_O3.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_hip_rdna3_O3.json)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_hip_rdna4_O3.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_hip_rdna4_O3.json)
- [tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_vulkan_rdna3_O0.json](tests/external/iree-test-suites/onnx_ops/onnx_ops_gpu_vulkan_rdna3_O0.json)

</details>



This page documents the PkgCI system: the workflow that builds IREE's distributable Python packages and then runs tests against these packages across a range of hardware targets and external ML frameworks. The key distinction from the main CI (see page [HAL Device Drivers](#5.1)) is that PkgCI tests the *installed package artifacts* rather than a local build tree, simulating what an end user would receive.

For details on how packages are built and versioned, see page [Global Optimization and Preprocessing](#6.1). For end-to-end test infrastructure used within the main CI, see page [AMDGPU HAL Driver](#5.2).

---

## Orchestration Workflow

The top-level orchestrator for package CI is the workflow file `.github/workflows/pkgci.yml`. This workflow is triggered on the following events and branches:

| Trigger | Condition |
|---------|-----------|
| `workflow_dispatch` | Manual invocation |
| `pull_request` | Any pull request |
| `push` | Branches: `main`, `exppkg-*` (experimental package branches), and `sdxl` (short-term feature branch) |

To control concurrent runs, the workflow uses concurrency groupings by `${{ github.workflow }}-${{ github.event.number || github.sha }}` and sets `cancel-in-progress: true`. This configuration cancels queued and running workflows for the same PR number or commit hash when a new run starts, avoiding duplicate testing of identical code states. This concurrency control is defined at the top level of `.github/workflows/pkgci.yml` [pkgci.yml:20-27]().

### Job Structure and Dependencies

The workflow jobs are organized around a central `setup` job that determines which subsequent jobs to enable by setting an output `enabled-jobs`, which is a JSON array. Downstream jobs include guards that check if their job name is contained in this list (`contains(fromJson(needs.setup.outputs.enabled-jobs), 'job_name')`). This gating mechanism enables dynamic control over which tests are run.

The key jobs include:

- `build_packages`: builds the distributable packages.
- `unit_test`: runs unit tests using the built packages.
- Hardware-specific test jobs, e.g., `test_amd_w7900`, `test_amd_r9700`, `test_android`, `test_riscv64`.
- External framework tests like `test_onnx`, `test_sharktank`, `test_torch`, `test_tensorflow`, `test_pjrt`.
- `pkgci_summary`: aggregates the statuses of all jobs and reports summary results.

#### Job Dependency Graph

```mermaid
flowchart TD
  setup["setup\n(.github/workflows/setup.yml)"]
  build_packages["build_packages\n(pkgci_build_packages.yml)"]
  unit_test["unit_test\n(pkgci_unit_test.yml)"]
  test_amd_mi325["test_amd_mi325\n(pkgci_test_amd_mi325.yml)"]
  test_amd_mi355["test_amd_mi355\n(pkgci_test_amd_mi355.yml)"]
  test_amd_w7900["test_amd_w7900\n(pkgci_test_amd_w7900.yml)"]
  test_amd_r9700["test_amd_r9700\n(pkgci_test_amd_r9700.yml)"]
  test_android["test_android\n(pkgci_test_android.yml)"]
  test_riscv64["test_riscv64\n(pkgci_test_riscv64.yml)"]
  test_onnx["test_onnx\n(pkgci_test_onnx.yml)"]
  test_sharktank["test_sharktank\n(pkgci_test_sharktank.yml)"]
  test_torch["test_torch\n(pkgci_test_torch.yml)"]
  test_tensorflow["test_tensorflow\n(pkgci_test_tensorflow.yml)"]
  test_pjrt["test_pjrt\n(pkgci_test_pjrt.yml)"]
  pkgci_summary["pkgci_summary\n(workflow_summary.yml)"]

  setup --> build_packages
  build_packages --> unit_test
  build_packages --> test_amd_mi325
  build_packages --> test_amd_mi355
  build_packages --> test_amd_w7900
  build_packages --> test_amd_r9700
  build_packages --> test_android
  build_packages --> test_riscv64
  build_packages --> test_onnx
  build_packages --> test_sharktank
  build_packages --> test_torch
  build_packages --> test_tensorflow
  build_packages --> test_pjrt
  unit_test --> pkgci_summary
  test_amd_mi325 --> pkgci_summary
  test_amd_mi355 --> pkgci_summary
  test_amd_w7900 --> pkgci_summary
  test_amd_r9700 --> pkgci_summary
  test_android --> pkgci_summary
  test_riscv64 --> pkgci_summary
  test_onnx --> pkgci_summary
  test_sharktank --> pkgci_summary
  test_tensorflow --> pkgci_summary
  test_pjrt --> pkgci_summary
```

This structure ensures that the package build completes before any testing runs, and all jobs ultimately report to the summary job.

Sources: [.github/workflows/pkgci.yml:28-141]()

---

## Package Build and Environment Setup

Packages are built by the `build_packages` job, which leverages a dedicated workflow `.github/workflows/pkgci_build_packages.yml`. The output artifacts from this build are stored as GitHub workflow artifacts for consumption by subsequent test jobs.

Test jobs follow a common pattern for environment setup:

1. **Artifact Download**: Using `actions/download-artifact`, the test job downloads the relevant release packages artifact (e.g., `linux_x86_64_release_packages`). There is also support for overriding the source artifacts by specifying an `artifact_run_id` for referencing another workflow run.

2. **Virtual Environment Creation**: The Python virtual environment is prepared by running `build_tools/pkgci/setup_venv.py`, which installs the downloaded Python packages (`iree-base-compiler`, `iree-base-runtime`, and `iree-tools-*`) into the fresh environment.

3. **Building C++ Test Binaries**: For native tests needing compiled executables against the installed packages, `build_tools/pkgci/build_tests_using_package.sh` is run.

4. **Running Tests**: Tests are run via `build_tools/cmake/ctest_all.sh`, which runs the CTest suite with filtering by labels as needed.

This approach validates that IREE packages work correctly in an end-user install scenario, rather than testing intermediate build products.

Sources: [.github/workflows/pkgci_test_amd_mi355.yml:46-95]()

---

## Hardware-Specific Test Workflows

PkgCI includes multiple hardware-specific test workflows that run tests on dedicated physical hardware runners or specialized configurations. All hardware test jobs depend on the package build to ensure the tests run against the latest package artifacts.

### AMD GPU Tests

There are multiple test workflows targeting AMD GPUs with different architectures:

| Workflow file               | Runner label                             | Target ROCm chip | Container image                       |
|-----------------------------|----------------------------------------|-----------------|-------------------------------------|
| `pkgci_test_amd_mi325.yml`  | `linux-mi300-1gpu-ossci-iree-org` (inferred) | `gfx942` (CDNA3) | `rocm/dev-ubuntu-*`                  |
| `pkgci_test_amd_mi355.yml`  | `linux-mi35x-1gpu-ossci-iree-org`      | `gfx950` (CDNA4) | `rocm/dev-ubuntu-24.04:7.2`         |
| `pkgci_test_amd_w7900.yml`  | RDNA3 runner                           | `gfx1100` (RDNA3) | `rocm/dev-ubuntu-*`                  |
| `pkgci_test_amd_r9700.yml`  | RDNA4 runner (inferred)                | `gfx1201` (RDNA4) | `rocm/dev-ubuntu-*`                  |

The workflows run inside containerized environments configured with Docker GPU access options:

- `--device /dev/kfd`
- `--device /dev/dri`
- `--group-add video`
- `--ipc host`

They run CTest filtered to HIP GPU tests by setting environment variables controlling which tests to enable or skip:

| Environment Variable       | Purpose                           |
|----------------------------|---------------------------------|
| `IREE_HIP_ENABLE`           | Enable HIP driver tests          |
| `IREE_CPU_DISABLE`          | Disable CPU-only tests           |
| `IREE_VULKAN_DISABLE`       | Disable Vulkan driver tests      |
| `IREE_ROCM_TEST_TARGET_CHIP`| Target ROCm GPU chip string for the compiler |
| `IREE_AMD_CDNA3_TESTS_DISABLE` | Skip tests specific to CDNA3 hardware |
| `IREE_AMD_CDNA4_TESTS_DISABLE` | Skip tests specific to CDNA4 hardware |
| `IREE_AMD_RDNA3_TESTS_DISABLE` | Skip tests specific to RDNA3 hardware |
| `IREE_MULTI_DEVICE_TESTS_DISABLE` | Disable multi-device concurrency tests |

CTest is executed with a label regex filter:

```
^requires-gpu|^driver=hip$
```

This setup ensures hardware-specific tests are targeted correctly and avoids cross-architecture test contamination.

Sources: [.github/workflows/pkgci_test_amd_mi355.yml:22-95]()

### Android Tests

The `test_android` job (`pkgci_test_android.yml`) runs the test suite cross-compiled for Android. It receives the `write-caches` input propagated from the main `setup` job, allowing it to leverage compilation caches.

Sources: [.github/workflows/pkgci.yml:80-87]()

### RISC-V 64-Bit Tests

The `test_riscv64` job (`pkgci_test_riscv64.yml`) targets RISC-V 64-bit architecture. It also supports cache writes and typically runs under QEMU emulation, useful for cross-compilation validation.

Sources: [.github/workflows/pkgci.yml:88-94]()

---

## Framework Testing Workflows

PkgCI contains test workflows that verify IREE’s integration with external ML frameworks by running regression tests for models compiled and executed through these frameworks. These tests use the previously built packages installed into a virtual environment to ensure realistic usage conditions.

```mermaid
flowchart LR
  build_packages["build_packages\n(linux_x86_64_release_packages artifact)"]

  subgraph "Framework Tests"
    test_onnx["test_onnx\n(pkgci_test_onnx.yml)"]
    test_torch["test_torch\n(pkgci_test_torch.yml)"]
    test_tensorflow["test_tensorflow\n(pkgci_test_tensorflow.yml)"]
    test_pjrt["test_pjrt\n(pkgci_test_pjrt.yml)"]
    test_sharktank["test_sharktank\n(pkgci_test_sharktank.yml)"]
  end

  build_packages --> test_onnx
  build_packages --> test_torch
  build_packages --> test_tensorflow
  build_packages --> test_pjrt
  build_packages --> test_sharktank
```

| Workflow file          | Framework              | Notes                         |
|-----------------------|-----------------------|-------------------------------|
| `pkgci_test_onnx.yml` | ONNX Model Zoo         | Tests ONNX ops and models with JSON configs |
| `pkgci_test_torch.yml` | PyTorch / torch-mlir   | Tests Torch operator coverage and models   |
| `pkgci_test_tensorflow.yml` | TensorFlow         | Tests TensorFlow model import and execution |
| `pkgci_test_pjrt.yml`  | JAX PJRT plugin        | Tests PJRT plugin for JAX/XLA integration; accepts `write-caches` input |
| `pkgci_test_sharktank.yml` | Sharktank           | Large scale model validation and regression |

Sources: [.github/workflows/pkgci.yml:96-131]()

---

## JSON Test Configuration Format

Framework tests driven by JSON use configuration files stored under `tests/external/iree-test-suites/`. These JSON files specify:

- The test suite name (`config_name`).
- The flags to be passed to the IREE compiler.
- The flags to be passed to the IREE runtime.
- A dictionary of test names and their expected outcomes (`pass`, `skip`, or `fail`), alongside a default outcome.

### JSON Structure Example

```json
{
  "config_name": "gpu_hip_rdna3",
  "iree_compile_flags": [
    "--iree-hal-target-device=hip",
    "--iree-rocm-target=gfx1100"
  ],
  "iree_run_module_flags": [
    "--device=hip"
  ],
  "tests_and_expected_outcomes": {
    "default": "skip",
    "test_module_1": "pass",
    "test_module_2": "fail"
  }
}
```

- The `default` field controls what happens to tests not explicitly listed. A `skip` default ensures unknown tests do not run unexpectedly.
- Each test entry uses pytest node IDs as keys (e.g., `file::class::test_id[param]`).
- These config files are named to associate with hardware and backend (e.g., `onnx_models_gpu_hip_rdna3.json` associates with HIP on AMD RDNA3).

This mechanism allows fine-grained control and tracking of tests known to be flaky or unsupported on a given hardware configuration.

Sources: [tests/external/iree-test-suites/onnx_models/onnx_models_gpu_hip_rdna3.json:1-30]()

---

## Concurrency and Runner Management

Physical runners hosting hardware tests are strictly controlled to prevent conflicts when accessing GPUs or other accelerator resources.

- The top-level workflow `.github/workflows/pkgci.yml` leverages GitHub concurrency groups to cancel redundant runs per PR or commit [.github/workflows/pkgci.yml:20-27]().
- Hardware jobs set `CTEST_PARALLEL_LEVEL` conservatively (e.g., `2` for MI355 AMD GPU tests) to limit simultaneous test execution on the same hardware [.github/workflows/pkgci_test_amd_mi355.yml:87]().
- Environment variables selectively disable features or tests to keep the CTest suite hardware-specific, preventing tests for other architectures from running.

```mermaid
flowchart TD
  PR["pull_request / push event"]
  concurrency["concurrency group:\ngithub.workflow + github.event.number OR github.sha\ncancel-in-progress: true"]
  setup["setup job\n(enabled-jobs list)"]
  gate["job guard:\ncontains(fromJson(enabled-jobs), job_name)"]
  runner["hardware runner\ne.g. linux-mi35x-1gpu-ossci-iree-org"]
  container["Docker container\ne.g. rocm/dev-ubuntu-24.04:7.2"]
  ctest["ctest_all.sh\nwith CTEST_PARALLEL_LEVEL\nand IREE_CTEST_LABEL_REGEX"]

  PR --> concurrency
  concurrency --> setup
  setup --> gate
  gate --> runner
  runner --> container
  container --> ctest
```

This layered concurrency strategy ensures that each hardware runner executes one controlled test job at a time, preventing GPU resource contention and flakiness.

Sources: [.github/workflows/pkgci.yml:20-27](), [.github/workflows/pkgci_test_amd_mi355.yml:23-95]()

---

## Summary Job

The final job, `pkgci_summary`, is always run regardless of upstream job success or failure by using the `if: always()` condition. It invokes `.github/workflows/workflow_summary.yml` with a JSON object representing all upstream job statuses (`toJson(needs)`). This enables aggregated reporting, including pass/fail counts and alerting across the entire PkgCI run.

The summary job depends on all previous jobs to collect their results comprehensively, including hardware, unit, and framework testing jobs.

Sources: [.github/workflows/pkgci.yml:134-141]()

---

# Page: Release, Packaging, and Ecosystem Integrations

# Release, Packaging, and Ecosystem Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/pkgci/build_linux_packages.sh](build_tools/pkgci/build_linux_packages.sh)
- [build_tools/python_deploy/README.md](build_tools/python_deploy/README.md)
- [build_tools/python_deploy/build_linux_packages.sh](build_tools/python_deploy/build_linux_packages.sh)
- [build_tools/python_deploy/build_macos_packages.sh](build_tools/python_deploy/build_macos_packages.sh)
- [build_tools/python_deploy/build_windows_packages.ps1](build_tools/python_deploy/build_windows_packages.ps1)
- [build_tools/python_deploy/compute_common_version.py](build_tools/python_deploy/compute_common_version.py)
- [build_tools/python_deploy/compute_local_version.py](build_tools/python_deploy/compute_local_version.py)
- [build_tools/python_deploy/generate_release_index.py](build_tools/python_deploy/generate_release_index.py)
- [build_tools/python_deploy/install_macos_deps.sh](build_tools/python_deploy/install_macos_deps.sh)
- [build_tools/python_deploy/install_windows_deps.ps1](build_tools/python_deploy/install_windows_deps.ps1)
- [build_tools/python_deploy/promote_whl_from_rc_to_final.py](build_tools/python_deploy/promote_whl_from_rc_to_final.py)
- [build_tools/python_deploy/pypi_deploy.sh](build_tools/python_deploy/pypi_deploy.sh)
- [build_tools/python_deploy/pypi_deploy_requirements.txt](build_tools/python_deploy/pypi_deploy_requirements.txt)
- [compiler/setup.py](compiler/setup.py)
- [compiler/version.json](compiler/version.json)
- [docs/website/.gitignore](docs/website/.gitignore)
- [integrations/tensorflow/python_projects/iree_tf/setup.py](integrations/tensorflow/python_projects/iree_tf/setup.py)
- [integrations/tensorflow/python_projects/iree_tflite/setup.py](integrations/tensorflow/python_projects/iree_tflite/setup.py)
- [runtime/setup.py](runtime/setup.py)
- [runtime/version.json](runtime/version.json)

</details>



This page provides a high-level overview of the IREE release process, the types of Python packages produced, the versioning scheme used, key framework integrations, and the sample projects available in the repository. For detailed information about each sub-topic, please refer to the linked child pages.

---

## Overview of the Release Process

IREE follows a structured, mostly automated release pipeline triggered by either a daily scheduler or manual dispatch. The release pipeline starts by identifying a stable commit and computing version information. A draft GitHub release and associated tags are created which triggers parallel builds of various package artifacts across multiple platforms and Python versions. Once all builds complete successfully, validation jobs run against these built artifacts to ensure package integrity and functionality. Finally, the draft release is published, and version pointers such as the `latest-snapshot` branch are updated accordingly.

This process enables continuous integration and delivery of stable or experimental releases with robust quality assurance. For detailed pipeline logic and all workflow scripts, see [Package Building and Distribution](#8.1).

### Release Pipeline Diagram

```mermaid
flowchart TD
    Schedule["schedule_candidate_release.yml\n(daily cron: 05:00 UTC)"]
    Oneshot["oneshot_candidate_release.yml\n(manual dispatch)"]
    GetGreen["get_latest_green.sh\n(find stable commit)"]
    
    ComputeCommon["compute_common_version.py\n(compute common package version)"]
    ComputeLocal["compute_local_version.py\n(compiler/runtime versions)"]
    
    GitTag["git tag: iree-{version}\n(create draft GitHub release)"]
    BuildPackages["build_package.yml\n(build binaries and packages)"]
    ValidatePublish["validate_and_publish_release.yml\n(validate packages and publish)"]
    
    PyPi["PyPI / GitHub Releases\n(published artifacts)"]

    Schedule --> GetGreen
    GetGreen --> ComputeCommon
    GetGreen --> ComputeLocal
    Oneshot --> ComputeCommon
    Oneshot --> ComputeLocal

    ComputeCommon --> GitTag
    ComputeLocal --> GitTag

    GitTag --> BuildPackages
    BuildPackages --> ValidatePublish
    ValidatePublish --> PyPi
```

Sources: [.github/workflows/schedule_candidate_release.yml:1-95](), [.github/workflows/oneshot_candidate_release.yml:1-97](), [.github/workflows/build_package.yml:366-375](), [.github/workflows/validate_and_publish_release.yml:114-126]()

---

## Python Package Types and Artifacts

IREE produces a variety of release artifacts per version, serving different purposes and audiences:

| Package Name            | Type                | Description                                                   |
|------------------------|---------------------|---------------------------------------------------------------|
| `iree-dist-{version}-linux-x86_64.tar.xz` | Binary tarball      | CMake `install` output containing compiled binaries and headers (Linux only)           |
| `iree-base-compiler`   | Native Python wheel  | Platform-specific Python bindings for the IREE compiler subsystem                    |
| `iree-base-runtime`    | Native Python wheel  | Platform-specific Python bindings for the IREE runtime subsystem                     |
| `iree-tools-tf`        | Pure Python wheel    | TensorFlow compiler tools (importers and conversions), cross-platform                 |
| `iree-tools-tflite`    | Pure Python wheel    | TensorFlow Lite compiler tools (importers), cross-platform                           |

The pure Python wheels (`iree-tools-tf` and `iree-tools-tflite`) do not include native code and thus are built once per release and reused for all Python versions/platforms. Native wheels require per-platform builds, handled inside manylinux containers for Linux and via native system builds on macOS and Windows.

The native Python wheels use environment variables and CMake build flags to toggle backend and driver support, such as CUDA and ROCm.

Sources: [.github/workflows/build_package.yml:1-10](), [runtime/setup.py:1-194](), [compiler/setup.py:1-193]()

---

## Versioning Scheme

IREE uses both a component versioning scheme and a legacy calendar versioning (CalVer) for different parts of the codebase:

- **Component Versions (Current)**  
  The native packages `iree-base-compiler` and `iree-base-runtime` each have independent version numbers derived by `compute_local_version.py`, reflecting their individual stabilization and release cycles. A common cross-component version is computed by `compute_common_version.py` to represent overall product releases.

- **Legacy CalVer (for `iree-tools-*`)**  
  The `iree-tools-tf` and `iree-tools-tflite` packages use date-based semantic versions like `YYYYMMDD.<run_number>`. This older system remains for the pure Python tools.

- **Version Files**  
  During the release workflow, a set of JSON files encapsulate version information and are passed to build jobs:

  | File                                | Used By                              |
  |-----------------------------------|------------------------------------|
  | `version_info.json`                | Legacy CalVer tooling (`iree-tools-*`) |
  | `version_local.json`               | `iree-dist` binary tarball          |
  | `compiler/version_local.json`     | `iree-base-compiler` wheel          |
  | `runtime/version_local.json`      | `iree-base-runtime` wheel           |

These files include keys like `package-suffix`, `package-version`, and `iree-revision` (Git SHA). They allow consistent version propagation across all packaging artifacts.

Sources: [.github/workflows/build_package.yml:46-109](), [.github/workflows/schedule_candidate_release.yml:40-58](), [compiler/version.json:1-3](), [runtime/version.json:1-3]()

---

## Framework Integrations

IREE integrates closely with popular machine learning frameworks, providing seamless model import and execution capabilities. Key framework integration projects are located under the `integrations/` directory.

- **PJRT Plugin for JAX/XLA**  
  Supports execution of JAX programs via the PJRT interface using IREE as a backend. This plugin is modular with CPU, GPU, and CUDA variants tailored for different hardware. Integration tests rely on CTS (Conformance Test Suite) tooling.  
  Path: `integrations/pjrt/`

- **TensorFlow and TFLite Importers**  
  Provide tools to convert TensorFlow and TFLite models into IREE input formats for compilation. These tools include:  

  - `iree-import-tf` for TensorFlow models  
  - `iree-import-tflite` for TensorFlow Lite models  

  Testing uses Lit-based integration tests ensuring correctness and stability.  
  Path: `integrations/tensorflow/`

These integrations are distributed as separate Python packages with well-defined CLI entry points and dependencies, facilitating streamlined use alongside IREE core packages.

For full documentation on these frameworks and plugins, see [Framework Integrations (PJRT and TensorFlow)](#8.2).

Sources: [integrations/tensorflow/python_projects/iree_tf/setup.py:1-82](), [integrations/tensorflow/python_projects/iree_tflite/setup.py:1-81]()

---

## Sample and Experimental Projects

IREE includes a diverse set of sample projects and experimental code contained in these directories:

- `samples/` — Includes Colab notebooks, small demo programs such as `custom_dispatch`, `custom_module`, `simple_embedding`, `static_library`, `emitc_modules`, `webgpu`, and `vision_inference`. These serve as documentation-by-example to help understand usage patterns and API semantics.

- `experimental/` — Holds ongoing experimental features and proof-of-concept implementations under active development.

All sample projects are integrated into the build and test infrastructure, ensuring they stay functional and provide reference implementations for real use cases.

For a detailed survey of samples and experimental projects, including their build and test strategies, see [Samples and Experimental Projects](#8.3).

---

## Summary Diagram of Release and Packaging Workflow

This diagram connects the natural language concepts—such as "release pipeline," "packages," and "versioning"—to code entities and scripts managing those tasks:

```mermaid
flowchart TD
    subgraph "Release Scheduling"
        ScheduleCandidate["schedule_candidate_release.yml"]
        OneShotCandidate["oneshot_candidate_release.yml"]
        GetGreen["build_tools/scripts/get_latest_green.sh"]
        ComputeCommonVersion["build_tools/python_deploy/compute_common_version.py"]
        ComputeLocalVersion["build_tools/python_deploy/compute_local_version.py"]
        GitTag["git tag: iree-{version}"]
    end
    
    subgraph "Package Building"
        BuildPackageWorkflow[".github/workflows/build_package.yml"]
        BuildLinuxPackages["build_tools/python_deploy/build_linux_packages.sh"]
        BuildMacPackages["build_tools/python_deploy/build_macos_packages.sh"]
        BuildWinPackages["build_tools/python_deploy/build_windows_packages.ps1"]
        CompilerSetupPy["compiler/setup.py"]
        RuntimeSetupPy["runtime/setup.py"]
        TfSetupPy["integrations/tensorflow/python_projects/iree_tf/setup.py"]
        TfliteSetupPy["integrations/tensorflow/python_projects/iree_tflite/setup.py"]
    end
    
    subgraph "Validation and Publishing"
        ValidatePublishWorkflow[".github/workflows/validate_and_publish_release.yml"]
        PyPiPublishing["build_tools/python_deploy/pypi_deploy.sh"]
    end

    ScheduleCandidate --> GetGreen
    GetGreen --> ComputeCommonVersion
    GetGreen --> ComputeLocalVersion
    OneShotCandidate --> ComputeCommonVersion
    OneShotCandidate --> ComputeLocalVersion
    ComputeCommonVersion --> GitTag
    ComputeLocalVersion --> GitTag
    GitTag --> BuildPackageWorkflow
    BuildPackageWorkflow --> BuildLinuxPackages
    BuildPackageWorkflow --> BuildMacPackages
    BuildPackageWorkflow --> BuildWinPackages
    BuildLinuxPackages --> CompilerSetupPy
    BuildLinuxPackages --> RuntimeSetupPy
    BuildMacPackages --> CompilerSetupPy
    BuildMacPackages --> RuntimeSetupPy
    BuildWinPackages --> CompilerSetupPy
    BuildWinPackages --> RuntimeSetupPy
    BuildPackageWorkflow --> TfSetupPy
    BuildPackageWorkflow --> TfliteSetupPy
    BuildPackageWorkflow --> ValidatePublishWorkflow
    ValidatePublishWorkflow --> PyPiPublishing
```

---

## Links to Detailed Child Pages

- **[Package Building and Distribution](#8.1)**  
  Detailed documentation of the build workflows (`build_package.yml`), release scheduling workflows, container images, Python package builds, version propagation, and pre-commit plus clang-tidy quality checks.

- **[Framework Integrations (PJRT and TensorFlow)](#8.2)**  
  In-depth look at the PJRT plugin for JAX and the TensorFlow/TFLite import tools, including architecture, plugin variations, and their respective test suites.

- **[Samples and Experimental Projects](#8.3)**  
  Survey of the sample applications and experimental code, their integration into the build/test system, and usage examples.

---

This parent page provides the conceptual and structural overview needed to navigate IREE's release, packaging, and ecosystem integration landscape effectively. The child pages contain the granular implementation details and workflows referenced herein.

---

Sources:  
[runtime/setup.py:1-194](), [compiler/setup.py:1-193](), [build_tools/python_deploy/build_linux_packages.sh:1-181](), [build_tools/python_deploy/build_macos_packages.sh:1-93](), [integrations/tensorflow/python_projects/iree_tf/setup.py:1-82](), [integrations/tensorflow/python_projects/iree_tflite/setup.py:1-81](),  
[.github/workflows/build_package.yml:1-375](), [.github/workflows/schedule_candidate_release.yml:1-95](), [.github/workflows/oneshot_candidate_release.yml:1-97](), [.github/workflows/validate_and_publish_release.yml:1-154]()

---

# Page: Package Building and Distribution

# Package Building and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_clang_tidy.yml](.github/workflows/build_clang_tidy.yml)
- [.github/workflows/build_package.yml](.github/workflows/build_package.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/clang_tidy.yml](.github/workflows/clang_tidy.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/oneshot_candidate_release.yml](.github/workflows/oneshot_candidate_release.yml)
- [.github/workflows/pkgci.yml](.github/workflows/pkgci.yml)
- [.github/workflows/pkgci_build_packages.yml](.github/workflows/pkgci_build_packages.yml)
- [.github/workflows/pkgci_test_amd_w7900.yml](.github/workflows/pkgci_test_amd_w7900.yml)
- [.github/workflows/pkgci_test_android.yml](.github/workflows/pkgci_test_android.yml)
- [.github/workflows/pkgci_test_nvidia_t4.yml](.github/workflows/pkgci_test_nvidia_t4.yml)
- [.github/workflows/pkgci_test_onnx.yml](.github/workflows/pkgci_test_onnx.yml)
- [.github/workflows/pkgci_test_pjrt.yml](.github/workflows/pkgci_test_pjrt.yml)
- [.github/workflows/pkgci_test_riscv64.yml](.github/workflows/pkgci_test_riscv64.yml)
- [.github/workflows/pkgci_test_sharktank.yml](.github/workflows/pkgci_test_sharktank.yml)
- [.github/workflows/pkgci_test_tensorflow.yml](.github/workflows/pkgci_test_tensorflow.yml)
- [.github/workflows/pkgci_test_torch.yml](.github/workflows/pkgci_test_torch.yml)
- [.github/workflows/pkgci_unit_test.yml](.github/workflows/pkgci_unit_test.yml)
- [.github/workflows/publish_website.yml](.github/workflows/publish_website.yml)
- [.github/workflows/samples.yml](.github/workflows/samples.yml)
- [.github/workflows/schedule_candidate_release.yml](.github/workflows/schedule_candidate_release.yml)
- [.github/workflows/validate_and_publish_release.yml](.github/workflows/validate_and_publish_release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [build_tools/pkgci/build_linux_packages.sh](build_tools/pkgci/build_linux_packages.sh)
- [build_tools/python_deploy/README.md](build_tools/python_deploy/README.md)
- [build_tools/python_deploy/build_linux_packages.sh](build_tools/python_deploy/build_linux_packages.sh)
- [build_tools/python_deploy/build_macos_packages.sh](build_tools/python_deploy/build_macos_packages.sh)
- [build_tools/python_deploy/build_windows_packages.ps1](build_tools/python_deploy/build_windows_packages.ps1)
- [build_tools/python_deploy/compute_common_version.py](build_tools/python_deploy/compute_common_version.py)
- [build_tools/python_deploy/compute_local_version.py](build_tools/python_deploy/compute_local_version.py)
- [build_tools/python_deploy/generate_release_index.py](build_tools/python_deploy/generate_release_index.py)
- [build_tools/python_deploy/install_macos_deps.sh](build_tools/python_deploy/install_macos_deps.sh)
- [build_tools/python_deploy/install_windows_deps.ps1](build_tools/python_deploy/install_windows_deps.ps1)
- [build_tools/python_deploy/promote_whl_from_rc_to_final.py](build_tools/python_deploy/promote_whl_from_rc_to_final.py)
- [build_tools/python_deploy/pypi_deploy.sh](build_tools/python_deploy/pypi_deploy.sh)
- [build_tools/python_deploy/pypi_deploy_requirements.txt](build_tools/python_deploy/pypi_deploy_requirements.txt)
- [compiler/setup.py](compiler/setup.py)
- [compiler/version.json](compiler/version.json)
- [docs/website/.gitignore](docs/website/.gitignore)
- [integrations/tensorflow/python_projects/iree_tf/setup.py](integrations/tensorflow/python_projects/iree_tf/setup.py)
- [integrations/tensorflow/python_projects/iree_tflite/setup.py](integrations/tensorflow/python_projects/iree_tflite/setup.py)
- [runtime/setup.py](runtime/setup.py)
- [runtime/version.json](runtime/version.json)

</details>



This page documents the GitHub Actions workflows and tooling responsible for building, validating, and publishing IREE release packages. It covers the three-workflow release pipeline (`schedule_candidate_release.yml` → `build_package.yml` → `validate_and_publish_release.yml`), the manylinux container strategy for Linux builds, version metadata propagation via `version_info.json` files, pre-commit lint hooks, and the clang-tidy static analysis workflow.

For CI/CD workflows that govern continuous integration test runs (not release packaging), see [7.1. CI/CD Workflows and Automation](). For package-level testing against hardware targets, see [7.4. Package CI and External Framework Testing]().

---

## Release Pipeline Overview

The release process is split across three coordinated workflows. Normally, `schedule_candidate_release.yml` triggers automatically on a nightly cron, but all three workflows can also be dispatched manually.

**Release Workflow Orchestration**

```mermaid
flowchart TD
    schedule["schedule_candidate_release.yml\n(cron: 0 5 * * *)"]
    oneshot["oneshot_candidate_release.yml\n(manual dispatch)"]
    build["build_package.yml\n(Build Release Packages)"]
    validate["validate_and_publish_release.yml\n(Validate and Publish Release)"]
    gh_release["GitHub Draft Release\n(tag: iree-{version})"]

    schedule -->|"invoke via workflow_dispatch"| build
    oneshot -->|"invoke via workflow_dispatch"| build
    build -->|"if release_id != ''"| validate
    schedule -->|"creates draft release"| gh_release
    oneshot -->|"creates draft release"| gh_release
    build -->|"uploads artifacts to"| gh_release
    validate -->|"publishes draft"| gh_release
```

Sources: [.github/workflows/schedule_candidate_release.yml:1-95](), [.github/workflows/build_package.yml:366-375](), [.github/workflows/oneshot_candidate_release.yml:83-97]()

---

## schedule_candidate_release.yml

This workflow runs nightly at 10:00 PM PST (05:00 UTC) and initiates the release sequence.

**Steps:**

1. **Find the latest green commit** — calls `build_tools/scripts/get_latest_green.sh`, or uses the manually supplied `release-commit` input.
2. **Compute versions** — calls version scripts to produce four version strings:
   - `package_version` — common version via `compute_common_version.py -rc` [build_tools/python_deploy/compute_common_version.py]()
   - `legacy_package_version` — CalVer date string (`YYYYMMDD.<run_number>`) for `iree-tools-tf` / `iree-tools-tflite`
   - `compiler_package_version` — via `compute_local_version.py compiler -rc` [build_tools/python_deploy/compute_local_version.py]()
   - `runtime_package_version` — via `compute_local_version.py runtime -rc` [build_tools/python_deploy/compute_local_version.py]()
3. **Tag the commit** — creates a git tag `iree-{package_version}` and pushes it.
4. **Create a draft GitHub release** — uses `ncipollo/release-action`, marked `draft: true` and `prerelease: true`.
5. **Invoke `build_package.yml`** — dispatches it with all version strings and the draft release ID.

Sources: [.github/workflows/schedule_candidate_release.yml:1-95]()

---

## build_package.yml

`build_package.yml` is the central packaging workflow. It accepts version parameters as inputs and produces all distributable artifacts.

### Inputs

| Input | Description |
|---|---|
| `package_suffix` | Appended to package names (e.g. `+local`) |
| `legacy_package_version` | CalVer version for `iree-tools-*` packages |
| `package_version` | Common version for `iree-dist` tarball |
| `compiler_package_version` | Version for `iree-base-compiler` wheel |
| `runtime_package_version` | Version for `iree-base-runtime` wheel |
| `release_id` | GitHub release ID to upload artifacts to |
| `commit` | Specific commit SHA to build |

Sources: [.github/workflows/build_package.yml:14-40]()

### Job Structure

The workflow has two jobs: `setup_metadata` and `build_packages`.

**`setup_metadata` job**

Runs on `ubuntu-24.04`. Writes four JSON version files and uploads them as a single artifact named `version_local`:

| File | Purpose |
|---|---|
| `version_info.json` | Legacy CalVer version, used by `iree-tools-tf` / `iree-tools-tflite` |
| `version_local.json` | Common version for `iree-dist` tarball |
| `compiler/version_local.json` | Compiler package version |
| `runtime/version_local.json` | Runtime package version |

This job uses shell commands to synthesize JSON files embedding the provided version inputs and the current Git revision SHA. These files are then uploaded for consumption in matrix build jobs.

Sources: [.github/workflows/build_package.yml:46-110]()

**`build_packages` job**

Runs in a matrix strategy across platforms and package types. It downloads the version metadata artifact uploaded by the `setup_metadata` job, then selects the appropriate build script or tool to produce the package.

### Build Matrix

| Platform | Runner | Package | Experimental |
|---|---|---|---|
| `linux-x86_64` | `ubuntu-24.04` | `main-dist-linux` | No |
| `linux-aarch64` | `ubuntu-24.04-arm` | `main-dist-linux` | Yes |
| `linux-x86_64` | `ubuntu-24.04` | `py-compiler-pkg` | No |
| `linux-aarch64` | `ubuntu-24.04-arm` | `py-compiler-pkg` | Yes |
| `linux-x86_64` | `ubuntu-24.04` | `py-runtime-pkg` | No |
| `linux-aarch64` | `ubuntu-24.04-arm` | `py-runtime-pkg` | Yes |
| `linux-x86_64` | `ubuntu-24.04` | `py-tf-compiler-tools-pkg` | No |
| `macos` | `macos-14` | `py-compiler-pkg` | Yes |
| `macos` | `macos-14` | `py-runtime-pkg` | Yes |
| `windows` | `windows-2022` | `py-compiler-pkg` | No |
| `windows` | `windows-2022` | `py-runtime-pkg` | No |

Sources: [.github/workflows/build_package.yml:116-175]()

### Package Types and Build Mechanisms

- **`main-dist-linux`**: This produces the `iree-dist-{version}-linux-{arch}.tar.xz` tarball that contains pre-built CLI binaries and shared libraries. It is built by invoking a Python script `build_dist.py` inside a manylinux Docker container on Linux platforms. The build is configured with CMake and Ninja and uses the 'install' step to gather binaries.
  
- **`py-compiler-pkg`** (`iree-base-compiler` package): A Python wheel containing the IREE compiler. The build is performed by OS-specific scripts that invoke `compiler/setup.py`. On Linux, this happens inside the manylinux container using `build_linux_packages.sh`. On macOS and Windows, specialized shell or PowerShell scripts are used (`build_macos_packages.sh`, `build_windows_packages.ps1`). The scripts loop over supported Python versions.

- **`py-runtime-pkg`** (`iree-base-runtime` package): Similar to the compiler package, but wraps the runtime API. Build workflows similarly use `runtime/setup.py`.

- **`py-tf-compiler-tools-pkg`** (`iree-tools-tf` and `iree-tools-tflite` packages): These are pure Python wheel packages (no native extensions) providing TensorFlow-related compiler tools. They are only built on Linux x86_64 inside the manylinux container, invoking the packages' own `setup.py` tweaked to embed the legacy CalVer version.

Sources: [.github/workflows/build_package.yml:180-360](), [runtime/setup.py:1-194](), [compiler/setup.py:1-193](), [build_tools/python_deploy/build_linux_packages.sh:1-181](), [integrations/tensorflow/python_projects/iree_tf/setup.py](), [integrations/tensorflow/python_projects/iree_tflite/setup.py]()

---

### Manylinux Containers

Linux packaging workflows leverage manylinux Docker container images to build Python wheels with shared library and glibc version compatibility guarantees. This approaches building "portable Linux wheels".

| Architecture | Image Reference |
|---|---|
| x86_64 | `ghcr.io/iree-org/manylinux_x86_64@sha256:2e0246137819cf10ed84240a971f9dd75cc3eb62dc6907dfd2080ee966b3c9f4` |
| aarch64 | `quay.io/pypa/manylinux_2_28_aarch64` |

Each container includes `/opt/python/` subdirectories holding Python interpreter versions (e.g., `cp310-cp310`), as well as building tools like CMake and Ninja. The workflow mounts the entire repo workspace inside the container at `/work` for building the artifacts.

Sources: [.github/workflows/build_package.yml:178-244]()

---

### version_info.json Propagation

Version metadata is propagated through the `build_package.yml` workflow using multiple JSON files representing different version information for various packages.

**Version metadata flow through `build_package.yml`**

```mermaid
flowchart LR
    subgraph "setup_metadata job"
        meta_step["Write version_local step"]
        meta_artifact["Artifact: version_local\n(4 JSON files)"]
        meta_step --> meta_artifact
    end

    subgraph "build_packages job (each matrix cell)"
        dl["Download version_local.json\n(actions/download-artifact)"]
        build_script["OS build script\nor build_dist.py"]
        wheel["Output wheel / tarball\nin ./bindist/"]
        dl --> build_script --> wheel
    end

    meta_artifact --> dl

    subgraph "Artifact files"
        f1["version_info.json\n(legacy CalVer version)"]
        f2["version_local.json\n(common version)"]
        f3["compiler/version_local.json\n(compiler version)"]
        f4["runtime/version_local.json\n(runtime version)"]
    end

    meta_artifact --- f1
    meta_artifact --- f2
    meta_artifact --- f3
    meta_artifact --- f4
```

Each build job downloads `version_local` artifact and reads the appropriate JSON file to embed version information into the binaries or wheels it produces. The legacy `version_info.json` is still specifically used for the TensorFlow compiler tools packages.

Sources: [.github/workflows/build_package.yml:46-215](), [compiler/version.json](), [runtime/version.json]()

---

### Artifact Upload

Once a package is built, the workflow uploads its artifact(s) to GitHub Actions storage for review and further processing.

- Artifacts are named `wheels-{build-family}-{build-package}` (e.g., `wheels-linux-x86_64-py-compiler-pkg`).
- Artifacts have a retention time of 5 days.
- If a `release_id` is provided (indicating a release build), the workflow also uploads the built wheel or tarball files directly as assets to the corresponding GitHub release using the `dwenegar/upload-release-assets` action.

Sources: [.github/workflows/build_package.yml:346-364]()

---

## validate_and_publish_release.yml

This workflow is triggered by `build_package.yml` after building packages to validate them and then publish the GitHub release.

### `validate_packages` Job

This job runs on `ubuntu-24.04` and downloads all artifacts from the specified build run.

**Validation steps on Linux x86_64:**

- **Python package validation:**
  - Installs `iree-base-compiler[onnx]`
  - Installs `iree-base-runtime`, `iree-tools-tflite`, and `iree-tools-tf`
  - Runs Python module tests: `python -m iree.compiler._package_test` and `python -m iree.runtime._package_test`
  - Runs tests for the Tracy instrumented runtime variant
- **Binary validation from the `main-dist-linux` tarball:**  
  Executes each CLI binary with `--help` or runs it directly to ensure basic correctness:
  
| Binary | Test Command |
|---|---|
| `iree-benchmark-executable` | `--help` |
| `iree-benchmark-module` | `--help` |
| `iree-dump-module` | `--help` |
| `iree-cpuinfo` | (runs directly) |
| `iree-flatcc-cli` | `--help` |
| `iree-opt` | `--help` |
| `iree-run-mlir` | `--help` |
| `iree-run-module` | `--help` |
| `iree-tblgen` | `--help` |
| `iree-compile` | `--help` |
| `iree-link` | `--help` |

- **Console scripts from wheels:**  
  Ensures wheel-installed CLI entry points also invoke help correctly.

Sources: [.github/workflows/validate_and_publish_release.yml:18-113]()

### `publish_release` Job

After validation, this job publishes the previously draft GitHub release to a public released state using the `eregon/publish-release` action. It then updates the `latest-snapshot` branch to point to the released commit for quick access by users.

The workflow inspects the `package_version` semantics to skip `latest-snapshot` updates on patch releases (with a non-zero micro version component), maintaining branch stability.

Sources: [.github/workflows/validate_and_publish_release.yml:114-154]()

---

## Combined Release Workflow Sequence

```mermaid
sequenceDiagram
    participant "schedule_candidate_release.yml" as sched
    participant "get_latest_green.sh" as green
    participant "compute_common_version.py" as ver
    participant "build_package.yml" as build
    participant "validate_and_publish_release.yml" as val
    participant "GitHub Release" as gh

    sched->>"get_latest_green.sh": find latest green commit
    "get_latest_green.sh"->>sched: release_commit SHA
    sched->>"compute_common_version.py": compute versions (-rc)
    "compute_common_version.py"->>sched: package_version, compiler_version, runtime_version
    sched->>gh: create draft release (tag: iree-{version})
    sched->>"build_package.yml": workflow_dispatch (versions + release_id)
    "build_package.yml"->>"build_package.yml": setup_metadata (write version JSON files)
    "build_package.yml"->>"build_package.yml": build_packages matrix (manylinux / macOS / Windows)
    "build_package.yml"->>gh: upload iree-base-compiler wheels
    "build_package.yml"->>gh: upload iree-base-runtime wheels
    "build_package.yml"->>gh: upload iree-dist tarball
    "build_package.yml"->>"validate_and_publish_release.yml": workflow_dispatch (release_id)
    "validate_and_publish_release.yml"->>"validate_and_publish_release.yml": download + validate packages
    "validate_and_publish_release.yml"->>gh: publish draft release
    "validate_and_publish_release.yml"->>"validate_and_publish_release.yml": fast-forward latest-snapshot branch
```

Sources: [.github/workflows/schedule_candidate_release.yml:1-95](), [.github/workflows/build_package.yml:1-375](), [.github/workflows/validate_and_publish_release.yml:1-154]()

---

## Python Setup.py Builds: Compiler and Runtime

IREE splits its Python packages into two main areas:

- **Compiler package**: packaged via `compiler/setup.py`, exposing the compiler API and tools. The build involves a large LLVM build within CMake.
- **Runtime package**: packaged via `runtime/setup.py`, exposing the runtime API.

Both `setup.py` scripts are designed to be run either from source or from a CMake build tree and embed version metadata read from `version_local.json`. They support incremental and editable installs and detect environment variables such as `IREE_RUNTIME_BUILD_TRACY` that enable special features like Tracy instrumentation.

For build optimization, they use CMake with Ninja and support configurability via environment variables. Notable environment variables include:

- `IREE_RUNTIME_API_CMAKE_BUILD_DIR` or `IREE_COMPILER_API_CMAKE_BUILD_DIR` — specify CMake build directories.
- `IREE_RUNTIME_BUILD_TRACY` — whether to include the Tracy instrumentation.
- `CMAKE_C_COMPILER_LAUNCHER=ccache` for caching builds.

They enforce a minimum pip version of 21.3 due to compatibility issues with out-of-tree installs.

Sources: [runtime/setup.py:1-194](), [compiler/setup.py:1-193]()

---

## Pre-commit Hooks and Lint Workflow

IREE uses a `.pre-commit-config.yaml` to define various hooks for local and CI linting. The `lint.yml` GitHub Actions workflow runs these hooks on every pull request.

### Configured Hooks

| Hook ID | Tool | Scope | Purpose |
|---|---|---|---|
| `check-merge-conflict` | pre-commit-hooks | All files | Detect unresolved merge conflict markers |
| `check-yaml` | pre-commit-hooks | `*.yml` | Validate YAML syntax (excludes `mkdocs.yml`, `.clang-format`) |
| `end-of-file-fixer` | pre-commit-hooks | All text | Ensure files end with a newline |
| `trailing-whitespace` | pre-commit-hooks | All text | Remove trailing whitespace |
| `black` | psf/black v25.11.0 | `*.py` | Format Python files |
| `clang-format` | mirrors-clang-format v21.1.8 | C/C++ files | Format C/C++ source files |
| `markdownlint` | markdownlint-cli v0.47.0 | `docs/website/.*.md` | Lint Markdown files using a config file |
| `forbid-tabs` | Lucas-C/pre-commit-hooks | All text | Disallow tab characters except specified files |
| `typos` | crate-ci/typos v1.44.0 | All text | Spell-check using a project-specific allowlist |
| `do-not-submit` | jlebar/pre-commit-hooks | All | Block commits with 'DO NOT SUBMIT' markers |
| `buildifier` | bazelbuild/buildtools | Bazel files | Format and lint Bazel BUILD files |
| `bazel_to_cmake_1` | local | `BUILD.bazel` files | Sync CMakeLists.txt first pass |
| `bazel_to_cmake_2` | local | `CMakeLists.txt` files | Sync CMakeLists.txt second pass |
| `check_path_lengths` | local (script) | `compiler/**` | Ensure path lengths do not break Windows builds |
| `build_file_names` | local | BUILD files | Enforce BUILD files named BUILD.bazel |

The Bazel-to-CMake hooks synchronize `CMakeLists.txt` files from Bazel build files in two passes to avoid race conditions when multiple files are edited simultaneously.

The `typos` hook uses a custom allowlist file `build_tools/linters/typos.toml` listing domain-specific acronyms and terms not to be flagged.

Sources: [.pre-commit-config.yaml:1-125](), [build_tools/linters/typos.toml:1-86](), [.github/workflows/lint.yml:1-24]()

---

## Clang-tidy Static Analysis

IREE employs a two-workflow approach for clang-tidy:

### 1. build_clang_tidy.yml

Triggered on pushes modifying `third_party/llvm-project`. This job builds `clang-tidy` from the LLVM source tree bundled as a submodule inside a container:

- Container: `ghcr.io/iree-org/cpubuilder_ubuntu_jammy`
- CMake options disable unnecessary LLVM backends to speed build and enable `clang-tidy`.
- Produce artifacts: compiled binary and `llvm-project-revision.txt`.
- Artifact retention: 90 days.
- Cache: uses `sccache` with Azure Blob Storage backend.

Sources: [.github/workflows/build_clang_tidy.yml:1-101]()

### 2. clang_tidy.yml

Runs on pull requests changing `.h`, `.c`, `.cpp`, `.clang-tidy`, or this workflow itself.

**Steps:**

1. Download the prebuilt `clang-tidy` binary artifact from the latest `build_clang_tidy.yml`.
2. Generate a compilation database (`compile_commands.json`) by running CMake configure-only.
3. Run `cpp-linter/cpp-linter-action` with:
   - `files-changed-only: true`
   - `lines-changed-only: diff`
   - Ignore `third_party/`
   - Output results as a workflow step summary without PR inline comments.
4. Use `.clang-tidy` config files from the repo root with no override from workflow inputs.

**Workflow relationship diagram:**

```mermaid
flowchart LR
    subgraph "build_clang_tidy.yml"
        llvm["third_party/llvm-project"]
        ct_build["cmake --build clang-tidy"]
        ct_artifact["Artifact: iree-clang-tidy-linux-x86_64\n(90-day retention)"]
        llvm --> ct_build --> ct_artifact
    end

    subgraph "clang_tidy.yml (on PR)"
        dl_ct["dawidd6/action-download-artifact\niree-clang-tidy-linux-x86_64"]
        cmake_cfg["build_tools/cmake/build_all.sh\nIREE_CONFIGURE_ONLY=1"]
        compile_db["compile_commands.json"]
        linter["cpp-linter/cpp-linter-action\nfiles-changed-only, lines-changed-only=diff"]
        ct_artifact --> dl_ct
        dl_ct --> linter
        cmake_cfg --> compile_db --> linter
    end
```

Sources: [.github/workflows/build_clang_tidy.yml:50-97](), [.github/workflows/clang_tidy.yml:52-95]()

---

# Summary

IREE maintains a robust, automated, and cross-platform package building and release distribution pipeline utilizing GitHub Actions, Docker-based manylinux containers, and carefully organized version propagation. The release pipeline rigorously validates packages before publishing them on GitHub Releases.

The Python ecosystem is supported via dedicated `setup.py` installers for compiler and runtime APIs, with optimizations and environment configurations for both developer and CI workflows. Pre-commit hooks and clang-tidy workflows ensure ongoing code quality with minimal friction.

This comprehensive system ensures reliable, reproducible, and efficient packaging compliant with broad platform compatibility requirements.

Sources:
- [.github/workflows/build_package.yml]()
- [.github/workflows/schedule_candidate_release.yml]()
- [.github/workflows/validate_and_publish_release.yml]()
- [runtime/setup.py]()
- [compiler/setup.py]()
- [build_tools/python_deploy/build_linux_packages.sh]()
- [.pre-commit-config.yaml]()
- [.github/workflows/lint.yml]()
- [.github/workflows/build_clang_tidy.yml]()
- [.github/workflows/clang_tidy.yml]()

---

# Page: Framework Integrations (PJRT and TensorFlow)

# Framework Integrations (PJRT and TensorFlow)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_clang_tidy.yml](.github/workflows/build_clang_tidy.yml)
- [.github/workflows/build_package.yml](.github/workflows/build_package.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/clang_tidy.yml](.github/workflows/clang_tidy.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/oneshot_candidate_release.yml](.github/workflows/oneshot_candidate_release.yml)
- [.github/workflows/pkgci.yml](.github/workflows/pkgci.yml)
- [.github/workflows/pkgci_build_packages.yml](.github/workflows/pkgci_build_packages.yml)
- [.github/workflows/pkgci_test_amd_w7900.yml](.github/workflows/pkgci_test_amd_w7900.yml)
- [.github/workflows/pkgci_test_android.yml](.github/workflows/pkgci_test_android.yml)
- [.github/workflows/pkgci_test_nvidia_t4.yml](.github/workflows/pkgci_test_nvidia_t4.yml)
- [.github/workflows/pkgci_test_onnx.yml](.github/workflows/pkgci_test_onnx.yml)
- [.github/workflows/pkgci_test_pjrt.yml](.github/workflows/pkgci_test_pjrt.yml)
- [.github/workflows/pkgci_test_riscv64.yml](.github/workflows/pkgci_test_riscv64.yml)
- [.github/workflows/pkgci_test_sharktank.yml](.github/workflows/pkgci_test_sharktank.yml)
- [.github/workflows/pkgci_test_tensorflow.yml](.github/workflows/pkgci_test_tensorflow.yml)
- [.github/workflows/pkgci_test_torch.yml](.github/workflows/pkgci_test_torch.yml)
- [.github/workflows/pkgci_unit_test.yml](.github/workflows/pkgci_unit_test.yml)
- [.github/workflows/publish_website.yml](.github/workflows/publish_website.yml)
- [.github/workflows/samples.yml](.github/workflows/samples.yml)
- [.github/workflows/schedule_candidate_release.yml](.github/workflows/schedule_candidate_release.yml)
- [.github/workflows/validate_and_publish_release.yml](.github/workflows/validate_and_publish_release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [build_tools/pkgci/build_linux_packages.sh](build_tools/pkgci/build_linux_packages.sh)
- [build_tools/python_deploy/build_linux_packages.sh](build_tools/python_deploy/build_linux_packages.sh)
- [build_tools/python_deploy/build_macos_packages.sh](build_tools/python_deploy/build_macos_packages.sh)
- [build_tools/python_deploy/build_windows_packages.ps1](build_tools/python_deploy/build_windows_packages.ps1)
- [build_tools/python_deploy/install_macos_deps.sh](build_tools/python_deploy/install_macos_deps.sh)
- [build_tools/python_deploy/install_windows_deps.ps1](build_tools/python_deploy/install_windows_deps.ps1)
- [compiler/setup.py](compiler/setup.py)
- [integrations/tensorflow/python_projects/iree_tf/setup.py](integrations/tensorflow/python_projects/iree_tf/setup.py)
- [integrations/tensorflow/python_projects/iree_tflite/setup.py](integrations/tensorflow/python_projects/iree_tflite/setup.py)
- [runtime/setup.py](runtime/setup.py)

</details>



This section documents the integration of popular machine learning frameworks into IREE, focusing on the PJRT plugin facilitating JAX/XLA usage and the TensorFlow/TFLite importers. It covers the plugin architecture and variants for PJRT, configuration via environment variables, and CTS-based testing infrastructure. For TensorFlow, it details the import tooling, Python project setup, and lit-based integration tests. 

---

## 8.2.1 PJRT Plugin for JAX/XLA Integration

### Overview

IREE provides a PJRT (Portable JAX Runtime) plugin that enables runtime integration with [JAX](https://github.com/google/jax) via the XLA compilation pipeline. This plugin allows JAX programs to execute backed by IREE’s compiler and runtime infrastructure, targeting CPU and GPU devices with multiple HAL drivers including CPU, CUDA, and ROCm. The implementation resides in the `integrations/pjrt/` directory.

### Plugin Architecture

The PJRT plugin follows a modular architecture supporting multiple hardware targets as separate plugin variants:

- **Directory Structure:**  
  The folder `integrations/pjrt/` contains CPU, CUDA (and planned ROCm) subdirectories representing distinct plugin implementations.

- **Variants:**
  - **CPU Plugin:** Provides PJRT backend for CPU execution using the IREE CPU HAL driver. Enables running JAX-compiled programs on CPU hardware.
  - **CUDA Plugin:** Implements PJRT backend for NVIDIA GPUs with the CUDA HAL driver.
  - **ROCm Plugin:** Support for AMD ROCm GPUs is planned but not yet fully integrated.

Each plugin variant registers with the PJRT runtime, fulfilling the PJRT API for device management, compilation, and execution, enabling seamless JAX integration.

### Key Environment Variable

- `IREE_PJRT_IREE_COMPILER_OPTIONS`:  
  This environment variable allows passing additional options to the IREE compiler invoked within the PJRT plugin. It enables dynamic configuration of compilation flags and target backends at runtime without recompiling the plugin.

### CTS Testing Tooling

The PJRT integration is validated using Conformance Test Suite (CTS)-style tests that:

- Execute various JAX models end-to-end through the IREE PJRT plugins.
- Ensure correctness across CPU and CUDA targets.
- Utilize the installed plugin variants in actual testing environments, verifying the integration under CI.

---

### PJRT Integration Diagram: System to Code Entity Mapping

```mermaid
graph TD
  subgraph "Runtime Integration"
    PJRT_Runtime["PJRT Runtime Layer"]
    JAX_Library["JAX Client Library"]
    IREE_PJRT_Plugin["IREE PJRT Plugin (integrations/pjrt/)"]
  end
  
  subgraph "Plugin Variants"
    PJRT_CPU["PJRT CPU Plugin\n(integrations/pjrt/cpu/)"]
    PJRT_CUDA["PJRT CUDA Plugin\n(integrations/pjrt/cuda/)"]
    PJRT_ROCM["PJRT ROCm Plugin\n(planned)"]
  end
  
  JAX_Library -->|Calls via PJRT API| PJRT_Runtime
  PJRT_Runtime -->|Loads| IREE_PJRT_Plugin
  IREE_PJRT_Plugin --> PJRT_CPU
  IREE_PJRT_Plugin --> PJRT_CUDA
  IREE_PJRT_Plugin --> PJRT_ROCM
```

Sources: `.github/workflows/pkgci_test_pjrt.yml:7-90`()

---

## 8.2.2 TensorFlow/TFLite Importers

### Overview

IREE provides importers for TensorFlow and TensorFlow Lite models to convert existing ML models into IREE’s compilation pipeline to leverage its optimizations and backend runtime support. This integration lives under `integrations/tensorflow/` and involves tools, Python projects, and integration tests.

---

### Import Tools

- **`iree-import-tf`**  
  Command-line tool to import TensorFlow SavedModels or GraphDefs into IREE IR for compilation and execution.

- **`iree-import-tflite`**  
  Command-line tool targeting TensorFlow Lite FlatBuffer models, enabling import for the prevalent mobile and edge inference format.

These tools transform TensorFlow representations into standardized IREE IR, which can be compiled into optimized executables for various hardware backends.

---

### Python Project Setup

- **Python Packages:**  
  Located at `integrations/tensorflow/python_projects/`, these provide runtime and tooling support for TensorFlow and TFLite:

  - `iree_tf`: Python project wrapping TensorFlow integration components and runtime bindings.
  - `iree_tflite`: Equivalent Python package for TensorFlow Lite integration.

- **Installation:**  
  Each project contains a `setup.py` which supports installation via pip either in editable mode (for development) or as released packages. This setup manages Python API layers and native runtime binding dependencies.

---

### Lit-based Integration Tests

- IREE uses the MLIR `lit` testing framework to drive comprehensive integration tests residing in `integrations/tensorflow/test/`.
- Tests cover the full flow from import, IR transformation, compilation, and runtime execution validating correctness.
- The lit tests also exercise Python bindings and runtime correctness installed by the Python projects.

---

### TensorFlow Integration Diagram: Natural Language to Code Entities

```mermaid
graph TD
  subgraph "TensorFlow Integration Ecosystem"
    TF_Model["TensorFlow Model (SavedModel / GraphDef)"]
    TFLite_Model["TFLite FlatBuffer Model"]
    Import_TF["Tool: iree-import-tf"]
    Import_TFLite["Tool: iree-import-tflite"]
    Compiler["IREE Compiler Pipeline"]
    Python_Projects["Python Projects\n(integrations/tensorflow/python_projects/)"]
    Runtime_API["IREE Runtime API"]
    Lit_Tests["Lit-based Integration Tests\n(integrations/tensorflow/test/)"]
  end
  
  TF_Model -->|Imported By| Import_TF
  TFLite_Model -->|Imported By| Import_TFLite
  Import_TF --> Compiler
  Import_TFLite --> Compiler
  Compiler -->|Generates| Runtime_API
  Python_Projects --> Runtime_API
  Lit_Tests -->|Validate| Import_TF
  Lit_Tests -->|Validate| Import_TFLite
  Lit_Tests -->|Validate| Python_Projects
```

Sources:  
`integrations/tensorflow/python_projects/iree_tf/setup.py:1-42`(),  
`integrations/tensorflow/python_projects/iree_tflite/setup.py:1-40`()

---

## 8.2.3 Python Project Setup and Packaging

IREE’s Python support integrating PJRT and TensorFlow exposure follows typical Python packaging conventions with specific runtime and tooling considerations:

- **Runtime Python Package:**  
  The core runtime Python package is configured in `runtime/setup.py`. It supports optional features such as Tracy instrumentation and GPU HAL drivers, which are configurable through environment variables during build.

- **Compiler Python Bindings:**  
  Located in `compiler/bindings/python/`, these bindings expose MLIR dialect and compiler infrastructure APIs, enabling framework importers and tooling to integrate smoothly with IREE’s compiler.

- **PJRT Plugin Python Packages:**  
  The PJRT plugins for CPU and CUDA provide separate Python packages under `integrations/pjrt/python_packages/` (e.g., `iree_cpu_plugin`, `iree_cuda_plugin`), which can be installed to enable Python-based JAX integration tests and runtime usage.

- **CI Integration:**  
  Separate GitHub workflows exercise testing of these Python packages across platforms and Python versions:  
  - `pkgci_test_pjrt.yml` validates PJRT plugin functionality.  
  - `pkgci_test_tensorflow.yml` validates TensorFlow importer and runtime bindings.

---

## Summary Table of Key Components

| Component                         | Location                                   | Description                                      |
|----------------------------------|--------------------------------------------|-------------------------------------------------|
| PJRT Plugin variants             | `integrations/pjrt/`                        | CPU, CUDA plugin variants for JAX via PJRT API  |
| `IREE_PJRT_IREE_COMPILER_OPTIONS`| Environment Variable                        | Configures internal IREE compiler options        |
| CTS Tests for PJRT plugin        | `.github/workflows/pkgci_test_pjrt.yml`    | CI jobs for JAX integration plugin tests         |
| TensorFlow import tools          | `integrations/tensorflow/`                  | `iree-import-tf` and `iree-import-tflite` tools |
| TensorFlow Python projects       | `integrations/tensorflow/python_projects/` | Python runtime and bindings                      |
| Lit Integration tests (TF)       | `integrations/tensorflow/test/`             | MLIR lit-based tests for import and runtime      |
| Runtime Python package           | `runtime/setup.py`                          | Runtime packaging, GPU and tracing support       |
| Compiler Python bindings         | `compiler/bindings/python/`                 | MLIR dialect and compiler APIs                    |

---

# References and Sources

- PJRT Plugin and CTS CI tests:  
  `.github/workflows/pkgci_test_pjrt.yml:1-90`  
- TensorFlow Python Project Setup:  
  `integrations/tensorflow/python_projects/iree_tf/setup.py:1-42`  
  `integrations/tensorflow/python_projects/iree_tflite/setup.py:1-40`  
- Runtime Packaging and Setup:  
  `runtime/setup.py:1-194` (selected relevant lines)  

---

This completes the documentation for *8.2 Framework Integrations (PJRT and TensorFlow)*.

---

# Page: Samples and Experimental Projects

# 8.3 Samples and Experimental Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [experimental/README.md](experimental/README.md)
- [runtime/src/iree/hal/drivers/BUILD.bazel](runtime/src/iree/hal/drivers/BUILD.bazel)
- [runtime/src/iree/hal/drivers/CMakeLists.txt](runtime/src/iree/hal/drivers/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/amdgpu/cts/CMakeLists.txt](runtime/src/iree/hal/drivers/amdgpu/cts/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/cuda/cts/CMakeLists.txt](runtime/src/iree/hal/drivers/cuda/cts/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/cuda/registration/BUILD.bazel](runtime/src/iree/hal/drivers/cuda/registration/BUILD.bazel)
- [runtime/src/iree/hal/drivers/cuda/registration/CMakeLists.txt](runtime/src/iree/hal/drivers/cuda/registration/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/init.c](runtime/src/iree/hal/drivers/init.c)
- [runtime/src/iree/hal/drivers/local_sync/cts/CMakeLists.txt](runtime/src/iree/hal/drivers/local_sync/cts/CMakeLists.txt)
- [runtime/src/iree/hal/drivers/local_task/cts/CMakeLists.txt](runtime/src/iree/hal/drivers/local_task/cts/CMakeLists.txt)
- [samples/colab/README.md](samples/colab/README.md)
- [samples/colab/low_level_invoke_function.ipynb](samples/colab/low_level_invoke_function.ipynb)
- [samples/colab/pytorch_aot_advanced.ipynb](samples/colab/pytorch_aot_advanced.ipynb)
- [samples/colab/pytorch_aot_simple.ipynb](samples/colab/pytorch_aot_simple.ipynb)
- [samples/colab/pytorch_huggingface_whisper.ipynb](samples/colab/pytorch_huggingface_whisper.ipynb)
- [samples/colab/pytorch_jit.ipynb](samples/colab/pytorch_jit.ipynb)
- [samples/colab/tensorflow_edge_detection.ipynb](samples/colab/tensorflow_edge_detection.ipynb)
- [samples/colab/tensorflow_hub_import.ipynb](samples/colab/tensorflow_hub_import.ipynb)
- [samples/colab/tensorflow_mnist_training.ipynb](samples/colab/tensorflow_mnist_training.ipynb)
- [samples/colab/tensorflow_resnet.ipynb](samples/colab/tensorflow_resnet.ipynb)
- [samples/colab/test_notebooks.py](samples/colab/test_notebooks.py)
- [samples/colab/tflite_text_classification.ipynb](samples/colab/tflite_text_classification.ipynb)
- [samples/models/mnist.mlir](samples/models/mnist.mlir)
- [samples/simple_embedding/BUILD.bazel](samples/simple_embedding/BUILD.bazel)
- [samples/simple_embedding/CMakeLists.txt](samples/simple_embedding/CMakeLists.txt)
- [samples/static_library/CMakeLists.txt](samples/static_library/CMakeLists.txt)
- [samples/variables_and_state/variables_and_state.ipynb](samples/variables_and_state/variables_and_state.ipynb)
- [tools/build_config_template.txt.in](tools/build_config_template.txt.in)

</details>



This section provides a comprehensive survey of the `samples/` and `experimental/` directories in the IREE codebase. These directories hold hands-on examples, interactive notebooks, experimental prototypes, and reference projects demonstrating how to build, run, and test IREE-powered applications. The samples serve as documentation-by-example, showcasing various IREE compiler and runtime features with real code.

---

## Overview

- **`samples/` directory**: Contains practical sample applications and scripts. Key subdirectories include:
  - `colab/`: Interactive Google Colaboratory notebooks demonstrating IREE’s Python API and framework integrations (TensorFlow, PyTorch, TFLite, Hugging Face).
  - `custom_dispatch/`: Examples of writing custom dispatch logic in IREE.
  - `custom_module/`: Demonstrates building modules with user-defined features.
  - `simple_embedding/`: An embedding example exercising embedded ELF loading and multi-backend runtime.
  - `static_library/`: Illustrative static library usage examples for Linux.
  - `emitc_modules/`: Examples emitting and using EmitC (C code embedded as IR) modules.
  - `webgpu/`: WebGPU backend samples.
  - `vision_inference/`: Sample vision inference models and pipelines.

- **`experimental/` directory**: Contains experimental features and projects under active development or proof-of-concept status.

- **Build and test integration**: Samples are built using IREE’s CMake and Bazel build systems, with corresponding tests integrated into the repository's continuous integration (CI) workflows.

The following sections detail these components, their implementation, data flow, and key code entities.

---

## 1. Samples Directory: Colab Notebooks

### Purpose

The `samples/colab/` folder hosts a curated set of interactive Jupyter notebooks designed for Google Colaboratory. They exemplify:

- Compiling and running models with IREE's Python runtime bindings.
- Integration of IREE with popular ML frameworks like TensorFlow, PyTorch, TinyML (TFLite), and Hugging Face Transformers.
- Advanced workflows using the IREE Turbine system for JIT and AOT compilation.

### Contents

Prominent notebooks (see `samples/colab/README.md`) include:

- `low_level_invoke_function.ipynb`: Demonstrates basic low-level usage of IREE Python bindings by compiling MLIR IR and invoking a function programmatically.
- `tensorflow_mnist_training.ipynb`: Shows training a simple neural network on MNIST via TensorFlow, importing it into IREE, compiling, and running with runtime verification.
- `tensorflow_resnet.ipynb`: Runs a pre-trained ResNet50 model with TensorFlow and IREE.
- `tflite_text_classification.ipynb`: Runs a TFLite text classification model, demonstrating preprocessing, model compilation, and running predictions through IREE.
- `pytorch_jit.ipynb`, `pytorch_aot_simple.ipynb`, `pytorch_aot_advanced.ipynb`: Showcase PyTorch integration using IREE Turbine for JIT and AOT compilation, covering simple and advanced export APIs.
- `pytorch_huggingface_whisper.ipynb`: Demonstrates exporting a Hugging Face Whisper model via PyTorch to IREE runtime.

### Implementation Details

- These notebooks use the IREE Python API extensively (`iree.runtime`, `iree.compiler`, `iree.tools`).
- Compilation often involves invoking `iree.compiler.compile_file` or `compile_str` with backend-specific targets (e.g., `vmvx`, `llvm-cpu`, `vulkan`).
- Models or MLIR modules are compiled to flatbuffer bytecode that the runtime consumes.
- Examples show device and driver configuration via `iree.runtime.Config`, creation of `SystemContext` or binding to modules for invoking compiled functions.
- Some notebooks install IREE pip packages dynamically to ensure correct binary versions.
- Notebook tests run automatically in CI (`samples/colab/test_notebooks.py`) skipping or marking expected failures to maintain quality.

### Data flow in a Colab sample (e.g., TFLite text classification):

```mermaid
flowchart LR
  A[Download TFLite Model] --> B[Preprocess Input Text]
  B --> C[Compile Model with iree-compile (TFLite backend)]
  C --> D[IREE Runtime Load Compiled Module]
  D --> E[Run Inference]
  E --> F[Postprocess Output to Obtain Classification]
```

### Example test harness

The script `samples/colab/test_notebooks.py` dynamically discovers all notebooks, runs them with a bash wrapper script, and asserts successful execution for CI integration, skipping notebooks with known issues or dependencies.

---

## 2. Samples Directory: Simple Embedding

The `samples/simple_embedding/` directory showcases building a simple embedding model using IREE runtime and compiling it for multiple backends. Implementation highlights:

- Uses C source files (`simple_embedding.c`, device-specific drivers like `device_vmvx_sync.c`) that interact with IREE runtime modules.
- Bytecode modules are embedded in the sample as MLIR files compiled to bytecode (`simple_embedding_test.mlir`).
- Supports multiple HAL drivers and executable loaders: VMVX, Embedded ELF, Vulkan.
- Demonstrates multi-target compilation with linker-like dependencies.

### Build System

- The CMakeLists.txt auto-generates binaries based on enabled backends and drivers.
- Each target binary depends on specific runtime, async, and HAL components.
- Test binaries (native tests) use `iree_native_test()` macro to verify sample correctness.

### Code entity relation:

```mermaid
flowchart LR
  subgraph Build
    A[device_vmvx_sync.c] & B[simple_embedding.c] --> C[simple_embedding_vmvx_sync Binary]
    D[simple_embedding_test.mlir] --> E[Bytecode Module Target]
    C --> E
  end
  subgraph Runtime
    E --> F[iree::vm::Module]
    F --> G[HAL Drivers: local_sync, vmvx_module_loader]
  end
  Build --> Runtime
```

---

## 3. Other Samples

### Custom Dispatch and Custom Module

- Examples illustrating how users can extend IREE with custom dispatch logic (`samples/custom_dispatch/`) and define modular components (`samples/custom_module/`).
- Provides hands-on docs for integrating custom lowering or execution logic into the compiler and runtime.

### Static Library

- Demonstrates using IREE as a static library on Linux platforms.
- Shows how to embed and link precompiled modules statically.

### EmitC Modules

- Samples generating EmitC dialect C source code as MLIR modules, showing EmitC pipeline integration.
  
### WebGPU Backend

- WebGPU backend test samples that illustrate compiling and running on WebGPU capabilities.

### Vision Inference

- Contains vision inference sample models, such as image classification or object detection pipelines.

---

## 4. Experimental Directory

The `experimental/` directory hosts projects and features under active development or experimental status, not yet considered stable or supported. This can include:

- Prototypes of new backends or compiler targets.
- Experimental IR dialect extensions.
- Novel runtime or API components not ready for production.

Code ownership for `experimental/` is assigned to core contributors with knowledge in experimental features, ensuring coordinated evolution.

---

## 5. Building and Testing Samples

### Build Integration

- Samples are built via both CMake and Bazel internal build systems, depending on the target and developer preference.
- CMake rules automatically include samples under appropriate HAL driver and target backend conditions.
- Custom macros like `iree_cc_binary()`, `iree_bytecode_module()`, and `iree_native_test()` wrap compiling samples and registering tests.

### Testing

- Tests cover the correctness of samples and their compiled binaries.
- Python notebooks are verified via automation scripts leveraging `run_python_notebook.sh`.
- Native tests run compiled binary samples and check output correctness.
- The CI pipeline includes `samples.yml` to exercise sample builds and executions.

---

## 6. Summary Diagram: Natural Language Features to Code Entities

```mermaid
graph TD
  subgraph "Natural Language"
    NL1["Colab Notebooks"]
    NL2["Embedding Sample"]
    NL3["Custom Dispatch"]
    NL4["Experimental Projects"]
  end
  
  subgraph "Code Entities"
    CE1["samples/colab/*.ipynb"]
    CE2["samples/simple_embedding/simple_embedding.c"]
    CE3["samples/simple_embedding/CMakeLists.txt"]
    CE4["samples/custom_dispatch/"]
    CE5["experimental/"]
    CE6["samples/colab/test_notebooks.py"]
  end
  
  NL1 --> CE1
  NL1 --> CE6
  NL2 --> CE2
  NL2 --> CE3
  NL3 --> CE4
  NL4 --> CE5
```

---

## 7. Summary Diagram: Sample Build and Runtime Flow

```mermaid
flowchart LR
  SRC_FILES["Sample Source Files (.c / .mlir / .ipynb)"] --> BUILD["Build System (CMake / Bazel)"]
  BUILD --> BINARIES["Sample Binaries / Bytecode Modules"]
  BINARIES --> RUNTIME["IREE Runtime (HAL, VM, Python Bindings)"]
  RUNTIME --> EXECUTION["Execution / Inference / Testing"]
  EXECUTION --> CI["Continuous Integration (samples.yml, tests)"]

  STYLE SRC_FILES fill:#f9f,stroke:#333,stroke-width:2px
  STYLE BUILD fill:#bbf,stroke:#333,stroke-width:2px
  STYLE BINARIES fill:#bfb,stroke:#333,stroke-width:2px
  STYLE RUNTIME fill:#ffb,stroke:#333,stroke-width:2px
  STYLE EXECUTION fill:#fbf,stroke:#333,stroke-width:2px
  STYLE CI fill:#fbb,stroke:#333,stroke-width:2px
```

---

# Appendix: Notable File References

- `samples/colab/test_notebooks.py`: Notebook auto-test suite for CI integration.
- `samples/colab/tflite_text_classification.ipynb`: Detailed example using TFLite + IREE.
- `samples/colab/pytorch_jit.ipynb`, `pytorch_aot_simple.ipynb`, `pytorch_aot_advanced.ipynb`: PyTorch integration notebooks.
- `samples/colab/README.md`: Summary of available notebooks and usage instructions.
- `samples/simple_embedding/CMakeLists.txt`: Build configuration and targets for embedding sample.
- `experimental/README.md`: Overview and purpose of the experimental directory.

---

# Conclusion

The `samples/` and `experimental/` directories provide a rich resource of practical IREE usage examples and experimental prototypes. The samples demonstrate end-to-end workflows from model import, compilation, and runtime execution, serving both as user-facing documentation and as testbench assets integrated with IREE’s build and CI infrastructure. The experimental directory encourages innovation while signaling evolving or unstable areas in the project.

---

**Sources:**  
- `samples/colab/test_notebooks.py:1-65`  
- `samples/colab/tflite_text_classification.ipynb:1-187`  
- `samples/colab/pytorch_jit.ipynb:1-161`  
- `samples/colab/pytorch_aot_simple.ipynb:1-187`  
- `samples/colab/pytorch_aot_advanced.ipynb:1-185`  
- `samples/colab/README.md:1-39`  
- `samples/simple_embedding/CMakeLists.txt:1-218`  
- `experimental/README.md:1-20`

---

# Page: Performance Tuning and Profiling

# Performance Tuning and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/pkgci/README.md](build_tools/pkgci/README.md)
- [build_tools/pkgci/bisect/README.md](build_tools/pkgci/bisect/README.md)
- [build_tools/pkgci/bisect/bisect_example_timestamp.sh](build_tools/pkgci/bisect/bisect_example_timestamp.sh)
- [build_tools/pkgci/bisect/bisect_packages.py](build_tools/pkgci/bisect/bisect_packages.py)
- [build_tools/pkgci/setup_venv.py](build_tools/pkgci/setup_venv.py)
- [build_tools/third_party/tracy/CMakeLists.txt](build_tools/third_party/tracy/CMakeLists.txt)
- [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir](compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir)
- [compiler/plugins/target/ROCM/builtins/tuning/test/spec_gfx942.mlir](compiler/plugins/target/ROCM/builtins/tuning/test/spec_gfx942.mlir)
- [compiler/plugins/target/ROCM/test/default_tuning_specs_amdgpu.mlir](compiler/plugins/target/ROCM/test/default_tuning_specs_amdgpu.mlir)
- [compiler/plugins/target/ROCM/test/lowering_strategy_from_tuning_spec.mlir](compiler/plugins/target/ROCM/test/lowering_strategy_from_tuning_spec.mlir)
- [compiler/plugins/target/ROCM/test/tuning_spec_mmt_tile_and_fuse.mlir](compiler/plugins/target/ROCM/test/tuning_spec_mmt_tile_and_fuse.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/transform_gpu_reduce_bank_conflicts.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/transform_gpu_reduce_bank_conflicts.mlir)
- [compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp](compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp)
- [compiler/src/iree/compiler/Codegen/Common/test/external_strategy_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/external_strategy_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/link_tuning_specs.mlir](compiler/src/iree/compiler/Codegen/Common/test/link_tuning_specs.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/lowering_config_interpreter.mlir](compiler/src/iree/compiler/Codegen/Common/test/lowering_config_interpreter.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_tuning_specs.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_tuning_specs.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_tuning_specs_invalid_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_tuning_specs_invalid_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_user_config_from_tuning_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_user_config_from_tuning_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/tuning_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/tuning_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/tuning_spec_default.mlir](compiler/src/iree/compiler/Codegen/Common/test/tuning_spec_default.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/verify_tuning_specs.mlir](compiler/src/iree/compiler/Codegen/Common/test/verify_tuning_specs.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenDialect.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenDialect.cpp)
- [compiler/src/iree/compiler/Utils/TracingUtils.h](compiler/src/iree/compiler/Utils/TracingUtils.h)
- [docs/website/docs/developers/debugging/compile-time-regressions.md](docs/website/docs/developers/debugging/compile-time-regressions.md)
- [docs/website/docs/developers/debugging/sanitizers.md](docs/website/docs/developers/debugging/sanitizers.md)
- [docs/website/docs/developers/performance/profiling-with-tracy.md](docs/website/docs/developers/performance/profiling-with-tracy.md)
- [docs/website/docs/reference/tuning.md](docs/website/docs/reference/tuning.md)
- [runtime/src/iree/base/tracing.h](runtime/src/iree/base/tracing.h)
- [runtime/src/iree/base/tracing/BUILD.bazel](runtime/src/iree/base/tracing/BUILD.bazel)
- [runtime/src/iree/base/tracing/CMakeLists.txt](runtime/src/iree/base/tracing/CMakeLists.txt)
- [runtime/src/iree/base/tracing/console.c](runtime/src/iree/base/tracing/console.c)
- [runtime/src/iree/base/tracing/console.h](runtime/src/iree/base/tracing/console.h)
- [runtime/src/iree/base/tracing/tracy.cc](runtime/src/iree/base/tracing/tracy.cc)
- [runtime/src/iree/base/tracing/tracy.h](runtime/src/iree/base/tracing/tracy.h)
- [tests/e2e/rocm_specific/lds_matmul.mlir](tests/e2e/rocm_specific/lds_matmul.mlir)
- [tests/external/iree-test-suites/test_suite_files/attention_and_matmul_spec_punet_mi300.mlir](tests/external/iree-test-suites/test_suite_files/attention_and_matmul_spec_punet_mi300.mlir)
- [tests/external/iree-test-suites/test_suite_files/attention_and_matmul_spec_unet_fp16_mi308.mlir](tests/external/iree-test-suites/test_suite_files/attention_and_matmul_spec_unet_fp16_mi308.mlir)

</details>



This page provides a high-level overview of IREE's infrastructure for performance tuning and profiling. Achieving optimal performance for machine learning models on diverse hardware requires careful optimization. IREE offers several mechanisms to facilitate this, including a robust tuning specification system for GPU-specific optimizations and an integration with the Tracy profiler for detailed runtime analysis.

For detailed information on specific topics, please refer to the linked child pages.

## Tuning Specifications and User Configs

IREE employs a sophisticated tuning specification system to guide the compilation process for optimal performance on target hardware, especially GPUs. This system allows for overriding default heuristics with hand-tuned configurations for specific operations and hardware architectures.

At its core, the system uses MLIR files such as `iree_default_tuning_spec_gfx942.mlir` which define named transform sequences annotated with `compilation_info` and `decomposition_config` attributes for operations like matmul and attention [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir:8-115](). These tuning specs are created as MLIR modules with transform dialect annotations that specify precise lowering and codegen parameters tuned for the target GPU architecture.

During compilation, passes such as `MaterializeTuningSpecsPass` and `MaterializeUserConfigsPass` load and apply these tuning specifications, either the defaults embedded in the compiler or user-provided configs, integrating them into the compilation pipeline and overriding default heuristics when applicable [compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp:156-178](). The framework supports linking multiple tuning specs together (`linkTuningSpecs`) and performs SMT-based constraint insertion and verification to ensure correctness and performance. The ongoing evolution leverages the MLIR Transform Dialect to express tuning strategies declaratively and flexibly.

This system is critical for optimizing kernels on GPUs, where parameters such as tile sizes, workgroup and subgroup sizes, MMA layout attributes, and operand promotion impose significant performance trade-offs.

For details, see [Tuning Specifications and User Configs](#9.1).

---

### Tuning Workflow Overview

```mermaid
graph TD
    A[MLIR Input Module] --> B{MaterializeTuningSpecsPass}
    B --> C{MaterializeUserConfigsPass}
    C --> D[Apply Tuning Specs & User Configs]
    D --> E[Code Generation Pipeline]
    E --> F[Optimized Executable Artifact]

    subgraph Tuning Specs & Configs
        TS1[Default Tuning Spec e.g. iree_default_tuning_spec_gfx942.mlir]
        TS2[User Config Tuning Specs]
    end

    TS1 --> B
    TS2 --> C

    style A fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
```
*Title: IREE Tuning Specification Workflow*

Sources:  
- [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir:8-115]()  
- [compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp:156-178]()  
- [docs/website/docs/reference/tuning.md:10-38]()

## Tracy Profiling and Runtime Tracing

To gain visibility into runtime performance, IREE integrates with the Tracy profiler, a dual instrumentation and sampling based profiler that can record detailed execution timelines, call stacks, GPU events, and resource usage.

Instrumentation macros like `IREE_TRACE_ZONE_BEGIN` and `IREE_TRACE_ZONE_END` are defined in `runtime/src/iree/base/tracing.h` to annotate code regions for profiling, enabling selective and efficient zone marking throughout the runtime and driver code [runtime/src/iree/base/tracing.h:41-87](). The core Tracy client instrumentation is included textually in `runtime/src/iree/base/tracing/tracy.cc`, which manages trace event serialization and communication with the Tracy server [runtime/src/iree/base/tracing/tracy.cc:1-177](). The header `runtime/src/iree/base/tracing/tracy.h` configures Tracy for IREE's specific features such as callstack capturing, fiber support, and integration with GPU timing [runtime/src/iree/base/tracing/tracy.h:1-162]().

Users enable profiling by building IREE with the `IREE_TRACING_PROVIDER` CMake option, which includes the Tracy code and hooks throughout the runtime. The standalone `iree-tracy-capture` tool, built from sources in `build_tools/third_party/tracy/`, is used to receive and store profiling data from instrumented IREE programs [build_tools/third_party/tracy/CMakeLists.txt:148-154]().

GPU tracing support extends into IREE's drivers such as the Vulkan HAL driver, which insert GPU-specific timeline markers and performance events that Tracy can interpret [runtime/src/iree/hal/drivers/vulkan/tracing.cc]. The compiler also features tracing utilities for pass-level instrumentation [compiler/src/iree/compiler/Utils/TracingUtils.h](), facilitating end-to-end profiling including the compilation pipeline.

A comprehensive developer guide is available that explains how to build, run, capture, and analyze Tracy profiles for IREE workloads, emphasizing features like remote profiling support, symbolization, and callstack capture [docs/website/docs/developers/performance/profiling-with-tracy.md:1-175]().

For details, see [Tracy Profiling and Runtime Tracing](#9.2).

---

### Tracy Integration Architecture

```mermaid
graph TD
    UserApp[IREE Application (e.g. iree-run-module)] --> Macros[IREE_TRACING_* Macros]
    Macros --> TracingImpl[runtime/src/iree/base/tracing/tracy.cc]
    TracingImpl --> TracyLib[Tracy Profiler Library]
    TracyLib --> CaptureTool[iree-tracy-capture Tool]

    VulkanDriver[Vulkan HAL Driver] --> VulkanTracing[runtime/src/iree/hal/drivers/vulkan/tracing.cc]
    VulkanTracing --> TracingImpl

    Compiler[MLIR Compiler] --> CompilerTracing[compiler/src/iree/compiler/Utils/TracingUtils.h]
    CompilerTracing --> TracingImpl

    style UserApp fill:#ace,stroke:#333,stroke-width:2px
    style CaptureTool fill:#ace,stroke:#333,stroke-width:2px
```
*Title: IREE Tracy Profiling Integration*

Sources:  
- [runtime/src/iree/base/tracing.h:41-87]()  
- [runtime/src/iree/base/tracing/tracy.cc:1-177]()  
- [runtime/src/iree/base/tracing/tracy.h:1-162]()  
- [build_tools/third_party/tracy/CMakeLists.txt:148-154]()  
- [runtime/src/iree/hal/drivers/vulkan/tracing.cc]()  
- [compiler/src/iree/compiler/Utils/TracingUtils.h]()  
- [docs/website/docs/developers/performance/profiling-with-tracy.md:1-175]()  

---

## Overview of GPU-Specific Performance Workflows

The tuning specification system is especially vital for GPUs where many hardware-specific parameters influence performance. For AMD ROCm targets, hand-crafted tuning specs like `iree_default_tuning_spec_gfx942.mlir` provide carefully selected tile sizes, MMA layouts, and workgroup sizes based on empirical benchmarks [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir]().

These tuning specs encode configurations for compute shaders such as specialized MMA intrinsic usage (e.g. `MFMA_F32_16x16x16_F16`) and operand promotion strategies to optimize memory bandwidth and compute balance. The tuning workflow matches specific matmul or attention operations based on their dimension sizes and element types, applying tuned lowering configurations that enable usage of efficient hardware instructions and data layouts.

Tuning specs are applied as part of the transform dialect pipeline and materialization passes integrate them with user tuning configs, ensuring overrides are respected and SMT constraints are satisfied. This interplay between tuning specs, transform dialect, and passes allows fine-grained control over GPU kernel generation and performance.

For details on the tuning spec system, usage, and user config workflows, see [Tuning Specifications and User Configs](#9.1).

---

# Summary

IREE’s performance tuning and profiling infrastructure are essential components enabling high-performance execution across diverse hardware. The tuning specification system offers a powerful way to override default compilation heuristics with hardware- and workload-specific configurations, particularly for GPUs. Complementing this, IREE's Tracy integration provides rich runtime tracing and profiling capabilities to identify and address performance bottlenecks through detailed telemetry.

Together, these systems provide a feedback loop for continuous optimization from compilation through execution, empowering developers and integrators to tune their workloads effectively.

---

## Child Pages

- [Tuning Specifications and User Configs](#9.1)  
- [Tracy Profiling and Runtime Tracing](#9.2)  

---

Sources:  
- [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir:1-115]()  
- [compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp:156-178]()  
- [docs/website/docs/reference/tuning.md:10-38]()  
- [runtime/src/iree/base/tracing.h:41-87]()  
- [runtime/src/iree/base/tracing/tracy.cc:1-177]()  
- [runtime/src/iree/base/tracing/tracy.h:1-162]()  
- [build_tools/third_party/tracy/CMakeLists.txt:148-154]()  
- [docs/website/docs/developers/performance/profiling-with-tracy.md:1-175]()

---

# Page: Tuning Specifications and User Configs

# Tuning Specifications and User Configs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir](compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir)
- [compiler/plugins/target/ROCM/builtins/tuning/test/spec_gfx942.mlir](compiler/plugins/target/ROCM/builtins/tuning/test/spec_gfx942.mlir)
- [compiler/plugins/target/ROCM/test/default_tuning_specs_amdgpu.mlir](compiler/plugins/target/ROCM/test/default_tuning_specs_amdgpu.mlir)
- [compiler/plugins/target/ROCM/test/lowering_strategy_from_tuning_spec.mlir](compiler/plugins/target/ROCM/test/lowering_strategy_from_tuning_spec.mlir)
- [compiler/plugins/target/ROCM/test/tuning_spec_mmt_tile_and_fuse.mlir](compiler/plugins/target/ROCM/test/tuning_spec_mmt_tile_and_fuse.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/transform_gpu_reduce_bank_conflicts.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/transform_gpu_reduce_bank_conflicts.mlir)
- [compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp](compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp)
- [compiler/src/iree/compiler/Codegen/Common/PatchFuncOps.cpp](compiler/src/iree/compiler/Codegen/Common/PatchFuncOps.cpp)
- [compiler/src/iree/compiler/Codegen/Common/test/external_strategy_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/external_strategy_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/link_tuning_specs.mlir](compiler/src/iree/compiler/Codegen/Common/test/link_tuning_specs.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/lowering_config_interpreter.mlir](compiler/src/iree/compiler/Codegen/Common/test/lowering_config_interpreter.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_tuning_specs.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_tuning_specs.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_tuning_specs_invalid_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_tuning_specs_invalid_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_user_config_from_tuning_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_user_config_from_tuning_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/patch_func_ops.mlir](compiler/src/iree/compiler/Codegen/Common/test/patch_func_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/patch_func_ops_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/patch_func_ops_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/tuning_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/tuning_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/tuning_spec_default.mlir](compiler/src/iree/compiler/Codegen/Common/test/tuning_spec_default.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/verify_tuning_specs.mlir](compiler/src/iree/compiler/Codegen/Common/test/verify_tuning_specs.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.h](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.h)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.td](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.td)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenDialect.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenDialect.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenDialect.td](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenDialect.td)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenInterfaces.td](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenInterfaces.td)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenLibraryManager.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenLibraryManager.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenOps.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenOps.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenOps.td](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenOps.td)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/invalid.mlir](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/invalid.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/roundtrip.mlir](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/roundtrip.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/invalid.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/invalid.mlir)
- [docs/website/docs/reference/tuning.md](docs/website/docs/reference/tuning.md)
- [tests/e2e/rocm_specific/lds_matmul.mlir](tests/e2e/rocm_specific/lds_matmul.mlir)
- [tests/external/iree-test-suites/test_suite_files/attention_and_matmul_spec_punet_mi300.mlir](tests/external/iree-test-suites/test_suite_files/attention_and_matmul_spec_punet_mi300.mlir)
- [tests/external/iree-test-suites/test_suite_files/attention_and_matmul_spec_unet_fp16_mi308.mlir](tests/external/iree-test-suites/test_suite_files/attention_and_matmul_spec_unet_fp16_mi308.mlir)

</details>



This page details IREE's tuning specification system, which enables users to override compiler default heuristics for code generation configurations with user-defined tuning data. It covers the key components such as `iree_default_tuning_spec_gfx942`/`gfx950` tuning specs, the `MaterializeTuningSpecsPass`, `MaterializeUserConfigsPass`, the `linkTuningSpecs` utility, SMT constraint insertion and verification, and how these tuning specs influence and override default heuristics during compilation.

---

## Overview of Tuning Specifications

Tuning is a vital step in extracting high performance for specific workloads and hardware. During compilation, IREE determines parameters such as tile sizes, threading configurations, and memory access patterns. While default heuristics aim to produce broadly performant code, manually or automatically defined tuning specs allow for providing explicit configurations that better match workload and hardware characteristics, often yielding significant speedups.

The tuning process generally involves an iterative cycle:
1. **Compile** a model or workload to executable code.
2. **Benchmark** performance of the generated code.
3. **Adjust** tuning parameters or profiling knobs based on insights.
4. **Re-compile** with adjusted knobs and repeat.

This loop can be performed manually or automated with tools like the SHARK Tuner, which can search through the knob spaces for dispatch-specific optimizations [docs/website/docs/reference/tuning.md:10-76](), [docs/website/docs/reference/tuning.md:40-64]().

---

## Dispatches and Code Generation Parameters

Conceptually, tuning aims at the granularity of "dispatches"—blocks of concurrently executable code units created by IREE's compilation to target hardware backends.

For example, consider a MLIR function that performs a matrix multiplication followed by a reduction sum:

```mlir
func.func @matmul_reduce_32_1024_2048(%lhs: tensor<32x1024xf16>, %rhs: tensor<1024x2048xf16>) -> tensor<32xf32> {
  // MatMul and reduction ops
}
```

During compilation, this is split into separate dispatches, e.g., one for the matmul and another for the reduction, with lowering configs attached via attributes:

```mermaid
flowchart TD
    A["Original MLIR Function"] --> B{"IREE Compiler"}
    B --> C["Dispatch 0: MatMul"]
    B --> D["Dispatch 1: Sum Reduction"]
    C --> |"lowering_config, translation_info"| C_attr["Attributes on Dispatch 0"]
    D --> |"lowering_config, translation_info"| D_attr["Attributes on Dispatch 1"]
    C_attr --> E[Optimized MatMul Code]
    D_attr --> F[Optimized Reduction Code]
```

Here, `lowering_config` and `translation_info` attributes carry the tuned or default codegen parameters that dictate how the dispatches will be optimized and generated [docs/website/docs/reference/tuning.md:78-154]().

---

## The Tuning Specification System in IREE

IREE's tuning specs are MLIR modules containing `transform.named_sequence` dialect sequences encoding tuning configurations as transformation sequences. These sequences pattern-match specific operations in the compiled workload and annotate them with precise `lowering_config` and `translation_info` attributes.

### Default Tuning Specs for GPU Targets

For GPU backends, IREE ships with embedded default tuning specs tailored for architectures like AMD's gfx942 and gfx950. These are authored in MLIR files such as:

- `iree_default_tuning_spec_gfx942.mlir`  
- `iree_default_tuning_spec_gfx950.mlir`

Each tuning spec contains multiple `transform.named_sequence` and matching patterns (`transform.iree.match` ops) that identify operations (e.g., `linalg.matmul`, `linalg_ext.attention`) and assign tuned lowering configurations. For example:

```mlir
transform.named_sequence @apply_op_config(%op : !transform.any_op {transform.readonly},
                                        %config : !transform.any_param {transform.readonly}) {
  // Annotate matched op with compilation_info tuning config
  transform.annotate %op "compilation_info" = %config : !transform.any_op, !transform.any_param
  transform.annotate %op "__tuning_spec_applied__" : !transform.any_op
  transform.yield
}
```

For attention ops on gfx942, tuning configurations specify attributes like `mma_kind`, `subgroup_basis`, `reduction` sizes, and include LLVM function attributes for performance [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir:14-94]().

---

### MaterializeTuningSpecsPass

The `MaterializeTuningSpecsPass` is responsible for loading tuning specs into the compilation pipeline. It reads tuning specs from either:

- A user-supplied tuning spec MLIR file (via `--iree-codegen-tuning-spec-path` flag), or
- An internal default tuning spec embedded in the compiler (if enabled via `--iree-codegen-enable-default-tuning-specs`).

Once loaded, it serializes the tuning spec module into a `iree_codegen.tuning_spec_mlirbc` module attribute as MLIR bytecode. This bytecode attribute is attached to the current compilation module so that later passes can access the tuning spec directly.

This serialization and attachment mechanism allows the tuning spec to flow through the compiler pipeline without being explicitly merged or parsed repeatedly [compiler/plugins/target/ROCM/test/default_tuning_specs_amdgpu.mlir:1-32](), [compiler/plugins/target/ROCM/test/default_tuning_specs_amdgpu.mlir:37-84]().

---

### MaterializeUserConfigsPass

This pass applies tuning specs to the compilation IR by executing the MLIR Transform Dialect sequences defined in the tuning spec.

- It first attempts to load a transform dialect library module from the command-line flag `--iree-codegen-transform-dialect-library`. This file contains transform sequences encoding user configs.
- If no user library is specified, it retrieves and parses the tuning spec bytecode attribute attached earlier.
- The pass then applies the configured sequences (`transform.named_sequence`) to matching operations in the compilation module.
- This application annotates IR operations with concrete `lowering_config` and `translation_info` attributes, effectively overriding the default heuristics.

The pass reports success/failure depending on whether transform application succeeds and can emit debug remarks for diagnostics [compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp:56-75](), [compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp:156-179]().

```mermaid
flowchart TD
    A[User IR Module] --> B{MaterializeTuningSpecsPass}
    B --> C[Tuning Spec Module]
    C -->|Serialized as `iree_codegen.tuning_spec_mlirbc`| D[IR Module with Tuning Spec Attr]
    D --> E{MaterializeUserConfigsPass}
    E --> F[IR Module with Applied User Configs]
```

---

### Linking Multiple Tuning Specs: `linkTuningSpecs`

In scenarios where multiple tuning specs exist—such as a user config and a default embedded config—`linkTuningSpecs` merges them into a single unified tuning spec module.

- It takes both modules and links their nested sequences into a top-level sequence that applies both specs in order.
- The order of inclusion determines precedence; user specs typically override or augment default specs.
- This merged specs module is then what `MaterializeUserConfigsPass` executes to set configurations.

This linking ensures flexible extensibility, allowing new specs to be layered without modifying existing ones comprehensively [compiler/src/iree/compiler/Codegen/Common/Passes.h:60-70](), [compiler/plugins/target/ROCM/test/default_tuning_specs_amdgpu.mlir:66-83]().

```mermaid
flowchart TD
    U["User Tuning Spec Module"] --> L{linkTuningSpecs}
    D["Default Tuning Spec Module"] --> L
    L --> M[Linked Tuning Spec Module]
    M --> P{MaterializeUserConfigsPass}
    P --> Q[Module with Applied Combined Configs]
```

---

### SMT Constraint Insertion and Verification

IREE encodes and verifies correctness constraints on tuning specs and lowering configs using SMT (Satisfiability Modulo Theories) reasoning:

- **Insertion**: The `InsertSMTConstraints` pass inserts `iree_codegen.smt.constraints` ops into the IR specifying logical constraints for tile sizes, workgroup counts, or distribution parameters.
- **Conversion**: `ConvertConstraintsToSMT` converts these to the `smt.solver` dialect ops used for formal verification.
- **Assignment Verification**: The `MaterializeSMTConstraintAssignments` pass attempts to find variable assignments satisfying the constraints.
- **Testing**: Suite tests `verify_smt_constraints.mlir` and `verify_smt_constraints_violation.mlir` demonstrate verifying correct and erroneous constraints, respectively.

This SMT integration provides a powerful consistency check reducing errors or suboptimal configurations in the tuning process [compiler/src/iree/compiler/Codegen/Common/test/verify_smt_constraints.mlir:1-20]().

---

## Transform Dialect-based Tuning Workflow

IREE’s tuning relies heavily on the MLIR Transform Dialect, enabling declarative and modular specification of tuning via IR transforms.

### Key Steps in the Workflow

1. **Matching Operations**: `transform.iree.match` ops encode predicates to identify target codegen operations, checking opcode, operand types, dimension multiples, and more [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir:35-65]().

2. **Applying Configs**: Once matched, the tuning spec annotates these ops with `compilation_info` and `lowering_config` attributes using `transform.annotate` in named sequences, which encode tile sizes, workgroup shapes, MMA layouts, reduction factors, and LLVM function attributes [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir:14-22]().

3. **Materialization**: The `MaterializeUserConfigsPass` applies the named sequences from tuning specs onto the matching IR, producing a new IR with user/config-based lowering directives overriding standard heuristics.

### Architecture to Code Entity Mapping

```mermaid
graph LR
  subgraph Natural_Language
    N1("Tuning Specs (MLIR)")
    N2("Transform Dialect Matcher")
    N3("User/Default Configs")
  end

  subgraph Code_Entity_Space
    C1["@iree_default_tuning_spec_gfx942.mlir"]
    C2["transform.named_sequence"]
    C3["transform.iree.match"]
    C4["transform.annotate (compilation_info)"]
    C5["MaterializeUserConfigsPass"]
  end

  N1 --> C1
  N2 --> C3
  N3 --> C4
  C1 --> C2
  C2 --> C3
  C2 --> C4
  C5 --> C2
```

---

## How Tuning Specs Override Defaults

- When no tuning spec is applied, IREE relies on built-in heuristics encoded in passes for tile sizes, workgroup counts, etc.
- When tuning specs are present, `MaterializeUserConfigsPass` annotates the relevant ops with explicit configs, which take priority.
- These explicit configs encode detailed hardware-specific knowledge or learned parameters, improving performance and reducing guesswork.
- The `lowering_config` and `translation_info` attributes are the key carriers for tuning parameters, directly read by later codegen phases [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.cpp:28-75]().

---

## Summary Diagram of the Tuning Specification Data Flow

```mermaid
graph TD
    Src["Source MLIR Module"] --> Compile["IREE Compilation Pipeline"]
    Compile --> MaterializeSpecsPass["MaterializeTuningSpecsPass"]
    MaterializeSpecsPass --> ModuleWithSpec["Module with tuning_spec_mlirbc attribute"]
    ModuleWithSpec --> MaterializeUserConfigs["MaterializeUserConfigsPass"]
    MaterializeUserConfigs --> IRWithUserConfigs["Module with applied lowering_config/compilation_info"]

    subgraph Defaults
        Compile --> Heuristics["Default Heuristics"]
    end

    IRWithUserConfigs --> CodeGen["Codegen Pipeline"]
```

---

# References and Sources

- [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir:8-94]()
- [compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp:56-75]()
- [compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp:156-179]()
- [compiler/plugins/target/ROCM/test/default_tuning_specs_amdgpu.mlir:1-84]()
- [compiler/src/iree/compiler/Codegen/Common/Passes.h:60-70]()
- [docs/website/docs/reference/tuning.md:10-80]()
- [compiler/src/iree/compiler/Codegen/Common/test/verify_smt_constraints.mlir:1-20]()
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.cpp:28-75]()

---

This concludes the detailed documentation for the tuning specification and configuration system in IREE's compiler codebase.

---

# Page: Tracy Profiling and Runtime Tracing

# Tracy Profiling and Runtime Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/cmake/setup_ccache.sh](build_tools/cmake/setup_ccache.sh)
- [build_tools/pkgci/README.md](build_tools/pkgci/README.md)
- [build_tools/pkgci/bisect/README.md](build_tools/pkgci/bisect/README.md)
- [build_tools/pkgci/bisect/bisect_example_timestamp.sh](build_tools/pkgci/bisect/bisect_example_timestamp.sh)
- [build_tools/pkgci/bisect/bisect_packages.py](build_tools/pkgci/bisect/bisect_packages.py)
- [build_tools/pkgci/setup_venv.py](build_tools/pkgci/setup_venv.py)
- [build_tools/third_party/tracy/CMakeLists.txt](build_tools/third_party/tracy/CMakeLists.txt)
- [compiler/src/iree/compiler/Utils/TracingUtils.h](compiler/src/iree/compiler/Utils/TracingUtils.h)
- [docs/website/docs/community/index.md](docs/website/docs/community/index.md)
- [docs/website/docs/developers/building/cmake-with-ccache.md](docs/website/docs/developers/building/cmake-with-ccache.md)
- [docs/website/docs/developers/building/emscripten.md](docs/website/docs/developers/building/emscripten.md)
- [docs/website/docs/developers/debugging/android-with-lldb.md](docs/website/docs/developers/debugging/android-with-lldb.md)
- [docs/website/docs/developers/debugging/compile-time-regressions.md](docs/website/docs/developers/debugging/compile-time-regressions.md)
- [docs/website/docs/developers/debugging/model-development.md](docs/website/docs/developers/debugging/model-development.md)
- [docs/website/docs/developers/debugging/sanitizers.md](docs/website/docs/developers/debugging/sanitizers.md)
- [docs/website/docs/developers/design-docs/vm.md](docs/website/docs/developers/design-docs/vm.md)
- [docs/website/docs/developers/general/testing-guide.md](docs/website/docs/developers/general/testing-guide.md)
- [docs/website/docs/developers/performance/profiling-with-tracy.md](docs/website/docs/developers/performance/profiling-with-tracy.md)
- [docs/website/docs/developers/update-sdxl-golden-outputs.md](docs/website/docs/developers/update-sdxl-golden-outputs.md)
- [docs/website/docs/guides/deployment-configurations/bare-metal.md](docs/website/docs/guides/deployment-configurations/bare-metal.md)
- [docs/website/docs/guides/deployment-configurations/cpu.md](docs/website/docs/guides/deployment-configurations/cpu.md)
- [docs/website/docs/guides/deployment-configurations/gpu-cuda.md](docs/website/docs/guides/deployment-configurations/gpu-cuda.md)
- [docs/website/docs/guides/deployment-configurations/gpu-rocm.md](docs/website/docs/guides/deployment-configurations/gpu-rocm.md)
- [docs/website/docs/guides/deployment-configurations/gpu-vulkan.md](docs/website/docs/guides/deployment-configurations/gpu-vulkan.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-compiler-from-release.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-compiler-from-release.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-import-onnx-mobilenet.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-import-onnx-mobilenet.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-device-dump-amd.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-device-dump-amd.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-device-list-amd.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-device-list-amd.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-device-list-nvidia.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-device-list-nvidia.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-driver-list.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-run-module-driver-list.md)
- [docs/website/docs/guides/deployment-configurations/snippets/_iree-runtime-from-release.md](docs/website/docs/guides/deployment-configurations/snippets/_iree-runtime-from-release.md)
- [docs/website/docs/guides/ml-frameworks/jax.md](docs/website/docs/guides/ml-frameworks/jax.md)
- [docs/website/docs/guides/ml-frameworks/onnx.md](docs/website/docs/guides/ml-frameworks/onnx.md)
- [docs/website/docs/guides/ml-frameworks/pytorch.md](docs/website/docs/guides/ml-frameworks/pytorch.md)
- [docs/website/docs/guides/ml-frameworks/tensorflow.md](docs/website/docs/guides/ml-frameworks/tensorflow.md)
- [docs/website/docs/guides/ml-frameworks/tflite.md](docs/website/docs/guides/ml-frameworks/tflite.md)
- [docs/website/docs/reference/bindings/c-api.md](docs/website/docs/reference/bindings/c-api.md)
- [docs/website/docs/reference/bindings/python.md](docs/website/docs/reference/bindings/python.md)
- [runtime/src/iree/base/tracing.h](runtime/src/iree/base/tracing.h)
- [runtime/src/iree/base/tracing/BUILD.bazel](runtime/src/iree/base/tracing/BUILD.bazel)
- [runtime/src/iree/base/tracing/CMakeLists.txt](runtime/src/iree/base/tracing/CMakeLists.txt)
- [runtime/src/iree/base/tracing/console.c](runtime/src/iree/base/tracing/console.c)
- [runtime/src/iree/base/tracing/console.h](runtime/src/iree/base/tracing/console.h)
- [runtime/src/iree/base/tracing/tracy.cc](runtime/src/iree/base/tracing/tracy.cc)
- [runtime/src/iree/base/tracing/tracy.h](runtime/src/iree/base/tracing/tracy.h)

</details>



This page provides an in-depth technical overview of the Tracy profiler integration within IREE, explaining the runtime tracing macros, Tracy's implementation details, build system integration, GPU tracing including Vulkan, compiler tracing utilities, and developer guides for profiling workflows. It is targeted at developers who want to instrument, capture, and analyze performance and runtime behavior in IREE programs.

---

## 1. Overview of Tracy Integration in IREE

IREE leverages the [Tracy profiler](https://github.com/wolfpld/tracy) as the primary runtime tracing and profiling backend. Tracy supports both **instrumentation**—manual placement of zone begin/end markers in code—and **sampling**—periodic collection of call stacks and hardware events.

IREE's runtime tracing infrastructure is implemented in the `runtime/src/iree/base/tracing/` directory and provides:

- Preprocessor macros `IREE_TRACE_*` for inserting scoped zones, fiber events, plots, and mutex annotations.
- An internal runtime layer integrating and configuring Tracy's client (`runtime/src/iree/base/tracing/tracy.cc`).
- Flexible configuration of tracing features, such as callstack capture, device (GPU) instrumentation, fiber support, and allocation tracking.
- GPU tracing APIs correlating GPU workloads with CPU zones, currently implemented for Vulkan devices.
- A standalone capture tool (`iree-tracy-capture`) built from Tracy's capture server source for recording traces over TCP networks.
- Compiler utilities for emitting tracing instrumentation during compilation.
- Developer guides that describe how to build and use the tracing features to analyze IREE programs effectively.

This integration enables detailed, low overhead profiling robust enough for multi-threaded and heterogeneous GPU-accelerated workloads.

---

## 2. Build System Configuration: Enabling Tracy

IREE's build system integrates Tracy primarily via CMake, enabling flexible selection and compilation of tracing features.

Key CMake options controlling Tracy integration include:

```cmake
option(IREE_ENABLE_RUNTIME_TRACING "Enables instrumented runtime tracing." OFF)
set(IREE_TRACING_PROVIDER_DEFAULT "tracy" CACHE STRING "Default tracing implementation.")
set(IREE_TRACING_PROVIDER ${IREE_TRACING_PROVIDER_DEFAULT} CACHE STRING "Tracing backend provider")
option(IREE_BUILD_TRACY "Enables building the 'iree-tracy-capture' CLI tool." OFF)
```

- `IREE_ENABLE_RUNTIME_TRACING`: Globally enable tracing instrumentation macros and runtime tracing support.
- `IREE_TRACING_PROVIDER`: Selects the tracing backend provider; `"tracy"` is the default and only provider currently.
- `IREE_BUILD_TRACY`: Controls building the `iree-tracy-capture` standalone capture tool.

When enabled, the build system compiles and links in Tracy's client source directly (`runtime/src/iree/base/tracing/tracy.cc`), applying IREE's configured tracing feature mask.

Tracy's dependencies (e.g., `libzstd`, `capstone`, `ppqsort`) are managed as third-party fetch-content projects under `build_tools/third_party/tracy/CMakeLists.txt`.

This ensures Tracy is tightly integrated and configurable for IREE's requirements without relying on external system libraries.

Sources:  
`CMakeLists.txt:45-61`  
`build_tools/third_party/tracy/CMakeLists.txt:7-160`  
`runtime/src/iree/base/CMakeLists.txt:7-92`

---

## 3. Tracing Macros and Runtime Instrumentation API

### 3.1. Tracing Feature Flags and Configuration

In `runtime/src/iree/base/tracing.h`, tracing features are defined as bitflags with the prefix `IREE_TRACING_FEATURE_*` enabling granular control:

| Macro                                    | Description                                                   |
|-----------------------------------------|---------------------------------------------------------------|
| `IREE_TRACING_FEATURE_INSTRUMENTATION`  | Enables runtime instrumentation macros                        |
| `IREE_TRACING_FEATURE_INSTRUMENTATION_CALLSTACKS` | Capture callstacks on zone events                        |
| `IREE_TRACING_FEATURE_INSTRUMENTATION_DEVICE` | Enable GPU and external device API instrumentation         |
| `IREE_TRACING_FEATURE_ALLOCATION_TRACKING` | Track all runtime heap allocations                           |
| `IREE_TRACING_FEATURE_ALLOCATION_CALLSTACKS` | Capture callstacks at allocation events                    |
| `IREE_TRACING_FEATURE_FAST_LOCKS`       | Trace fast locks (including uncontended)                      |
| `IREE_TRACING_FEATURE_SLOW_LOCKS`       | Trace only slow locks (contended/os waits)                    |
| `IREE_TRACING_FEATURE_LOG_MESSAGES`     | Forward runtime log messages to tracer                        |
| `IREE_TRACING_FEATURE_FIBERS`            | Enable fiber event tracking (for asynchronous VM scheduling) |

A simple integer macro `IREE_TRACING_MODE` maps to several combinations of these flags for standard usage modes, allowing users to select performance vs detail tradeoffs.

### 3.2. Instrumentation Macros

The macros exposed for use throughout IREE code (in both C and C++ contexts) include:

```c
// Starts a zone for tracing with automatic naming if desired
IREE_TRACE_ZONE_BEGIN(zone_variable);
...
IREE_TRACE_ZONE_END(zone_variable);
```

These macros abstract the complexity of starting and ending Tracy instrumentation zones, resolving internally to calls like `iree_tracing_zone_begin_impl()`.

Variants support:

- Named zones with explicit names and source locations.
- Plot event tracking for numeric values over time.
- Mutex lock/unlock annotations for better lock contention profiling.
- Fiber-related events for asynchronous VM fiber tracking.

An example:

```c
void Compute() {
  IREE_TRACE_ZONE_BEGIN(z0);
  // Work to profile...
  IREE_TRACE_ZONE_END(z0);
}
```

### 3.3. GPU Tracing Contexts and Zones

IREE's tracing API defines GPU context types (`iree_tracing_gpu_context_type_t`), identifying supported device types: Vulkan, OpenGL, Direct3D, Metal, CUDA, HIP, OpenCL, ROCm, among others.

Using functions such as:

- `iree_tracing_gpu_context_allocate()`
- `iree_tracing_gpu_zone_begin()`
- `iree_tracing_gpu_zone_end()`

IREE can correlate GPU workload execution regions with CPU-side zones in the Tracy timeline. This provides precise visualization of GPU kernel execution alongside CPU host activity.

This device instrumentation is gated behind the `IREE_TRACING_FEATURE_INSTRUMENTATION_DEVICE` flag due to its added runtime and code size overhead.

Sources:  
`runtime/src/iree/base/tracing.h:39-180`  
`runtime/src/iree/base/tracing/tracy.h:12-170`  
`runtime/src/iree/base/tracing/tracy.cc:1-161`

---

## 4. Tracy Instrumentation Implementation: `tracy.cc`

The runtime implementation in `runtime/src/iree/base/tracing/tracy.cc` includes and adapts the Tracy client source code (`TracyClient.cpp`) directly to fit IREE's configuration and to integrate tracing features.

Key design points:

- **Source File Storage:**  
  Maintains a global thread-safe registry (`iree_tracing_source_file_storage_t`) of source files published at runtime. This allows Tracy to fetch and display source lines during analysis by matching filenames.

- **Zone Begin/End Events:**  
  Wrapped functions provide zone identifiers (`iree_zone_id_t`), allocate Tracy zones, and enqueue zone begin/end events on Tracy's internal queues.

- **Platform-specific Synchronization:**  
  On Windows, debugging helpers are protected with a mutex to safely load debug symbol data.

- **Initialization and Shutdown:**  
  `iree_tracing_tracy_initialize()` registers the source provider callback with Tracy, and `iree_tracing_tracy_deinitialize()` cleanly shuts down the profiler service, which is important for certain platforms like macOS.

### Data Flow Diagram for Zone Tracing

```mermaid
flowchart TD
  subgraph RuntimeTracing
    A[Tracing Macro: IREE_TRACE_ZONE_BEGIN]
    B[Calls iree_tracing_zone_begin_impl() in tracy.cc]
    C[Tracy Profiler: GetNextZoneId, Queue Zone Begin Event]
    D[TracyClient.cpp - Low-level Event Recording]
    E[Tracy Profiler UI: visualizes zones with timing]
  end
  subgraph SourceCodePublication
    F[Compiler emits source files]
    G[Runtime calls iree_tracing_publish_source_file()]
    H[Stored in iree_tracing_source_file_storage]
  end

  A --> B --> C --> D --> E
  F --> G --> H -.-> E
```

This arrangement tightly couples runtime instrumentation with Tracy's efficient event queuing and later analysis in the Tracy UI.

Sources:  
`runtime/src/iree/base/tracing/tracy.cc:15-161`

---

## 5. The `IREE_TRACING_PROVIDER` CMake Option and Provider Architecture

IREE's tracing framework is provider-agnostic in design, allowing plugging in different tracing backends. This is exposed through the CMake option:

```cmake
set(IREE_TRACING_PROVIDER "tracy" CACHE STRING "Tracing backend provider")
```

- The default and currently only provider is `"tracy"`.
- Providers can override the header defining the tracing macros by setting `IREE_TRACING_PROVIDER_H`.
- The provider is responsible for defining the macros and runtime API implementations.

With the `"tracy"` provider selected, `tracing.h` includes `tracy.h`, which configures the Tracy client, sets `TRACY_ENABLE` based on selected features, and provides all tracing macros.

This flexible architecture allows adding alternative profilers in the future without modifying core tracing macros or runtime API surfaces.

Sources:  
`runtime/src/iree/base/tracing.h:140-320`  
`runtime/src/iree/base/tracing/tracy.h:20-70`  
`CMakeLists.txt:45-61`

---

## 6. The `iree-tracy-capture` CLI Tool

IREE provides `iree-tracy-capture`, a standalone capture server built from Tracy's capture code, which records trace data from an instrumented IREE program over TCP.

Details:

- Built from the `third_party/tracy/capture/src/capture.cpp` source.
- When compiled with `IREE_BUILD_TRACY=ON`, the executable target `IREETracyCaptureServer` is created.
- It listens for incoming connections from instrumented IREE clients like `iree-run-module`.
- Received trace data can be saved to disk for later offline inspection.
- Supports remote or offline capture use cases (e.g., profiling on Android devices or remote servers).

Typical usage sequence:

1. Run an instrumented binary (`iree-run-module`) with tracing enabled.
2. Run `iree-tracy-capture` to record trace data on the same or a remote host.
3. Connect the Tracy UI to the capture server or load saved capture files to analyze program execution.

Sources:  
`build_tools/third_party/tracy/CMakeLists.txt:140-160`  
`docs/website/docs/developers/performance/profiling-with-tracy.md:84-185`

---

## 7. Vulkan GPU Tracing

IREE's Vulkan HAL driver integrates with Tracy to trace GPU workload execution:

- The tracing implementation for Vulkan is in `runtime/src/iree/hal/drivers/vulkan/tracing.cc` and `tracing.h`.
- It maintains GPU timestamp queries and converts these into GPU zone events visible in the Tracy timeline.
- GPU contexts are allocated using the tracing GPU context APIs (`iree_tracing_gpu_context_allocate`), correlating GPU times with host CPU zones.
- Device tracing can be enabled with `IREE_TRACING_FEATURE_INSTRUMENTATION_DEVICE`.

This integration allows developers to see detailed cross-device execution timelines (CPU + GPU) useful for debugging and performance tuning.

Sources:  
`runtime/src/iree/base/tracing.h:150-200` (general GPU tracing API references)  
`runtime/src/iree/hal/drivers/vulkan/tracing.cc` (inferred)

---

## 8. Compiler Tracing Utilities (`TracingUtils.h`)

IREE's compiler includes helper utilities in `compiler/src/iree/compiler/Utils/TracingUtils.h` that:

- Wrap compiler passes or operations with tracing zones.
- Provide scoped macros to time phases of compilation.
- Interface with runtime tracing feature flags set during compilation.
- Allow correlation of compiler IR events with runtime profiling.

This end-to-end tracing enables comprehensive profiling from compiler optimization pipelines through to runtime execution.

Sources:  
`compiler/src/iree/compiler/Utils/TracingUtils.h` (referenced, content not shown)

---

## 9. Developer Guide: Profiling with Tracy in IREE

The document at [`docs/website/docs/developers/performance/profiling-with-tracy.md`](docs/website/docs/developers/performance/profiling-with-tracy.md) is a key resource for developers to get started with profiling IREE programs.

It covers:

- Differences between manual instrumentation and sampling profiling.
- The client-server architecture where the instrumented IREE process is the Tracy client.
- Details on how to build IREE with tracing enabled and how to compile programs with embedded debug info:

```shell
cmake -G Ninja -B ../iree-build/ -S . \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DIREE_ENABLE_RUNTIME_TRACING=ON
cmake --build ../iree-build/ --target iree-run-module
```

```shell
iree-compile program.mlir \
  --iree-hal-target-device=vulkan \
  --iree-hal-executable-debug-level=3 \
  -o program.vmfb
```

- How to run instrumented programs and use the Tracy UI or `iree-tracy-capture` to collect and analyze traces.
- Visualization examples and troubleshooting notes.

### Developer Profiling Workflow

```mermaid
flowchart TD
  Dev[Developer]
  Build[Build IREE with Tracing\n(e.g. -DIREE_ENABLE_RUNTIME_TRACING=ON)]
  Compile[Compile IREE program with executable debug info\n(--iree-hal-executable-debug-level=3)]
  Run[IREE Program with Instrumentation\n(e.g. iree-run-module)]
  Trace_Client[Tracy Client Integration\n(instrumented runtime)]
  Trace_Server["Tracy Server\n(UI or iree-tracy-capture)"]
  Connect[Connect over TCP]
  Analyze[Analyze trace in Tracy UI]

  Dev --> Build --> Compile --> Run --> Trace_Client --> Connect --> Trace_Server --> Analyze
```

This guide should be the starting point for new contributors and users wanting to leverage IREE's profiling capabilities.

Sources:  
`docs/website/docs/developers/performance/profiling-with-tracy.md:5-185`

---

# Summary Mermaid Diagrams

## Diagram 1: Mapping System Concepts to Code Entities for Runtime Tracing

```mermaid
graph TD
  IREE_Runtime["IREE Runtime"]
  Tracing_Macros["IREE_TRACING_* Macros\n(runtime/src/iree/base/tracing.h)"]
  Tracing_Implementation["Tracy implementation\n(runtime/src/iree/base/tracing/tracy.cc)"]
  TracyClient["TracyClient.cpp (embedded in tracy.cc)"]
  Zone_API["Zone Begin/End API\n(iree_tracing_zone_begin_impl, zone_end)"]
  SourceFileStorage["Source file storage\n(iree_tracing_publish_source_file)"]
  Vulkan_Tracing["Vulkan GPU Tracing\n(runtime/src/iree/hal/drivers/vulkan/tracing.cc)"]
  CaptureTool["iree-tracy-capture CLI\n(build_tools/third_party/tracy)"]
  CMake_Integration["CMake IREE_TRACING_PROVIDER\nand build options (CMakeLists.txt)"]

  IREE_Runtime -->|Uses| Tracing_Macros
  Tracing_Macros -->|Calls| Zone_API
  Zone_API -->|Implements| Tracing_Implementation
  Tracing_Implementation -->|Includes| TracyClient
  Tracing_Implementation -->|Uses mutex and platform locks| SourceFileStorage
  IREE_Runtime -->|Uses for Vulkan GPU recording| Vulkan_Tracing
  CMake_Integration -->|Controls| Tracing_Implementation
  CaptureTool -->|Captures trace data from| IREE_Runtime
```

## Diagram 2: Developer Profiling Workflow with Tracy

```mermaid
flowchart TD
  Dev[Developer]
  Build[Build IREE with Tracing\n(e.g. -DIREE_ENABLE_RUNTIME_TRACING=ON)]
  Compile[Compile IREE program with executable debug info\n(--iree-hal-executable-debug-level=3)]
  Run[IREE Program with Instrumentation\n(e.g. iree-run-module)]
  Trace_Client[Tracy Client Integration\n(instrumented runtime)]
  Trace_Server["Tracy Server\n(UI or iree-tracy-capture)"]
  Connect[Connect over TCP]
  Analyze[Analyze trace in Tracy UI]

  Dev --> Build --> Compile --> Run --> Trace_Client --> Connect --> Trace_Server --> Analyze
```

---

# References

- `runtime/src/iree/base/tracing.h` [1-146]()  
- `runtime/src/iree/base/tracing/tracy.cc` [1-161]()  
- `runtime/src/iree/base/tracing/tracy.h` [1-170]()  
- `build_tools/third_party/tracy/CMakeLists.txt` [1-160]()  
- `runtime/src/iree/base/CMakeLists.txt` [7-92]()  
- `CMakeLists.txt` [45-61]()  
- `docs/website/docs/developers/performance/profiling-with-tracy.md` [5-185]()  
- `compiler/src/iree/compiler/Utils/TracingUtils.h` (referenced)  

---

# Summary

IREE's Tracy profiling integration offers a robust, flexible, and finely tunable tracing infrastructure spanning compiler passes to runtime and GPU device execution. Through build-time configuration, extensive macros for instrumentation, GPU context tracing, and tooling for trace capture and analysis, IREE empowers developers to deeply analyze and optimize application performance across heterogeneous hardware targets.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/bindings/c/iree/compiler/dialects/iree_codegen.h](compiler/bindings/c/iree/compiler/dialects/iree_codegen.h)
- [compiler/bindings/c/iree/compiler/dialects/iree_gpu.h](compiler/bindings/c/iree/compiler/dialects/iree_gpu.h)
- [compiler/bindings/python/IREECompilerDialectsModule.cpp](compiler/bindings/python/IREECompilerDialectsModule.cpp)
- [compiler/bindings/python/test/api/tuner_api_test.py](compiler/bindings/python/test/api/tuner_api_test.py)
- [compiler/bindings/python/test/ir/dialects_test.py](compiler/bindings/python/test/ir/dialects_test.py)
- [compiler/plugins/target/ROCM/test/target_device_features.mlir](compiler/plugins/target/ROCM/test/target_device_features.mlir)
- [compiler/src/iree/compiler/API/Internal/BUILD.bazel](compiler/src/iree/compiler/API/Internal/BUILD.bazel)
- [compiler/src/iree/compiler/API/Internal/CMakeLists.txt](compiler/src/iree/compiler/API/Internal/CMakeLists.txt)
- [compiler/src/iree/compiler/API/Internal/CompilerDriver.cpp](compiler/src/iree/compiler/API/Internal/CompilerDriver.cpp)
- [compiler/src/iree/compiler/API/Internal/IREECodegenDialectCAPI.cpp](compiler/src/iree/compiler/API/Internal/IREECodegenDialectCAPI.cpp)
- [compiler/src/iree/compiler/API/Internal/IREEGPUDialectCAPI.cpp](compiler/src/iree/compiler/API/Internal/IREEGPUDialectCAPI.cpp)
- [compiler/src/iree/compiler/API/Internal/IREEOptToolEntryPoint.cpp](compiler/src/iree/compiler/API/Internal/IREEOptToolEntryPoint.cpp)
- [compiler/src/iree/compiler/API/api_exports.c](compiler/src/iree/compiler/API/api_exports.c)
- [compiler/src/iree/compiler/API/api_exports.def](compiler/src/iree/compiler/API/api_exports.def)
- [compiler/src/iree/compiler/API/api_exports.ld](compiler/src/iree/compiler/API/api_exports.ld)
- [compiler/src/iree/compiler/API/api_exports.macos.lst](compiler/src/iree/compiler/API/api_exports.macos.lst)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUConvertToCoalescedDMA.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUConvertToCoalescedDMA.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_convert_to_coalesced_dma.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/gpu_convert_to_coalesced_dma.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUDialect.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUDialect.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUInterfaces.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUInterfaces.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.td](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUOps.td)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/bufferize_coalesced_gather_dma.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/bufferize_coalesced_gather_dma.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_attrs.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_attrs.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_ops.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/iree_gpu_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/BufferizationInterfaces.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/Transforms/BufferizationInterfaces.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_split_reduction_tests.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_split_reduction_tests.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.h](compiler/src/iree/compiler/Codegen/LLVMGPU/ConvertToLLVM.h)
- [compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.cpp](compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.h](compiler/src/iree/compiler/Codegen/Utils/CodegenOptions.h)
- [runtime/src/iree/hal/command_buffer.c](runtime/src/iree/hal/command_buffer.c)
- [runtime/src/iree/hal/command_buffer.h](runtime/src/iree/hal/command_buffer.h)
- [runtime/src/iree/hal/command_buffer_validation.c](runtime/src/iree/hal/command_buffer_validation.c)
- [runtime/src/iree/hal/command_buffer_validation.h](runtime/src/iree/hal/command_buffer_validation.h)
- [runtime/src/iree/hal/drivers/cuda/graph_command_buffer.c](runtime/src/iree/hal/drivers/cuda/graph_command_buffer.c)
- [runtime/src/iree/hal/drivers/cuda/stream_command_buffer.c](runtime/src/iree/hal/drivers/cuda/stream_command_buffer.c)
- [runtime/src/iree/hal/drivers/hip/graph_command_buffer.c](runtime/src/iree/hal/drivers/hip/graph_command_buffer.c)
- [runtime/src/iree/hal/drivers/hip/native_executable.c](runtime/src/iree/hal/drivers/hip/native_executable.c)
- [runtime/src/iree/hal/drivers/hip/native_executable.h](runtime/src/iree/hal/drivers/hip/native_executable.h)
- [runtime/src/iree/hal/drivers/hip/stream_command_buffer.c](runtime/src/iree/hal/drivers/hip/stream_command_buffer.c)
- [runtime/src/iree/hal/drivers/metal/direct_command_buffer.m](runtime/src/iree/hal/drivers/metal/direct_command_buffer.m)
- [runtime/src/iree/hal/local/inline_command_buffer.c](runtime/src/iree/hal/local/inline_command_buffer.c)
- [runtime/src/iree/hal/utils/deferred_command_buffer.c](runtime/src/iree/hal/utils/deferred_command_buffer.c)
- [runtime/src/iree/schemas/hip_executable_def.fbs](runtime/src/iree/schemas/hip_executable_def.fbs)
- [tests/e2e/matmul/BUILD.bazel](tests/e2e/matmul/BUILD.bazel)
- [tests/e2e/matmul/CMakeLists.txt](tests/e2e/matmul/CMakeLists.txt)
- [tests/e2e/matmul/compilation_info.py](tests/e2e/matmul/compilation_info.py)
- [tests/e2e/matmul/generate_e2e_batch_matmul_tests.py](tests/e2e/matmul/generate_e2e_batch_matmul_tests.py)
- [tests/e2e/matmul/generate_e2e_matmul_tests.py](tests/e2e/matmul/generate_e2e_matmul_tests.py)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts within the IREE compiler and runtime. It aims to provide an onboarding engineer with a comprehensive understanding of the terminology used, including MLIR dialect names, HAL concepts, codegen pipeline terms, GPU architecture abbreviations, and IREE-specific APIs. Each definition includes relevant code pointers to facilitate deeper exploration.

## MLIR Dialects

IREE leverages several custom MLIR dialects to represent different stages of its compilation pipeline.

### Flow Dialect
The `Flow` dialect (`iree_compiler/Dialect/Flow/IR/FlowOps.td`[]) is an MLIR dialect that represents the program after global optimization and before dispatch region formation. It focuses on expressing the high-level data flow and dispatch operations. Key operations include:
- `flow.dispatch.region` (`iree/compiler/Dialect/Flow/IR/FlowOps.td`[]): Defines a region of computation that will be dispatched to a hardware accelerator.
- `flow.dispatch.workgroups` (`iree/compiler/Dialect/Flow/IR/FlowOps.td`[]): Specifies the number of workgroups to launch for a dispatch.
- `flow.executable.export` (`iree/compiler/Dialect/Flow/IR/FlowOps.td`[]): Declares an entry point within an executable, including its workgroup count calculation function.

Sources:  
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp:41-74]()  
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td]()

### Stream Dialect
The `Stream` dialect (`iree_compiler/Dialect/Stream/IR/StreamOps.td`[]) is an MLIR dialect that represents the program after dispatch region formation and before HAL lowering. It focuses on expressing asynchronous operations, resource management, and synchronization. Key operations include:
- `stream.async.execute` (`iree/compiler/Dialect/Stream/IR/StreamOps.td`[]): Represents an asynchronous execution block.
- `stream.async.concurrent` (`iree/compiler/Dialect/Stream/IR/StreamOps.td`[]): Represents a group of asynchronous operations that can run concurrently.
- `stream.resource.alloc` (`iree/compiler/Dialect/Stream/IR/StreamOps.td`[]): Allocates a persistent resource.
- `stream.resource.alloca` (`iree/compiler/Dialect/Stream/IR/StreamOps.td`[]): Allocates a transient resource.
- `stream.resource.pack` (`iree/compiler/Dialect/Stream/IR/StreamOps.td`[]): Packs multiple resources into a single resource.
- `stream.resource.constants` (`iree/compiler/Dialect/Stream/IR/StreamOps.td`[]): Defines constant resources.
- `stream.timepoint` (`iree/compiler/Dialect/Stream/IR/StreamTypes.td`[]): Represents a point in time for synchronization.

Sources:  
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp:39-68]()  
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td]()

### HAL Dialect
The `HAL` (Hardware Abstraction Layer) dialect (`iree_compiler/Dialect/HAL/IR/HALOps.td`[]) is an MLIR dialect that provides a low-level interface to hardware devices. It defines operations for device management, memory allocation, command buffer recording, and synchronization primitives. Key operations include:
- `hal.executable.target` (`iree/compiler/Dialect/HAL/IR/HALAttrs.td`[]): Specifies the target backend for an executable.
- `hal.interface.binding.subspan` (`iree/compiler/Dialect/HAL/IR/HALOps.td`[]): Accesses a subspan of a bound resource.
- `hal.interface.constant.load` (`iree/compiler/Dialect/HAL/IR/HALOps.td`[]): Loads a constant from the interface.
- `hal.tensor.import` (`iree/compiler/Dialect/HAL/IR/HALOps.td`[]): Imports a tensor from a HAL buffer view.
- `hal.tensor.export` (`iree/compiler/Dialect/HAL/IR/HALOps.td`[]): Exports a tensor to a HAL buffer view.

Sources:  
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td]()

### LinalgExt Dialect
The `LinalgExt` dialect (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]) extends the standard MLIR Linalg dialect with operations for common machine learning computations that are not directly expressible or efficiently optimizable with standard Linalg operations. Examples include:
- `linalg_ext.scatter` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Scatter operation.
- `linalg_ext.gather` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Gather operation.
- `linalg_ext.map_load` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Load from a map.
- `linalg_ext.map_store` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Store to a map.
- `linalg_ext.sort` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Sort operation.
- `linalg_ext.fft` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Fast Fourier Transform.
- `linalg_ext.scan` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Scan operation.
- `linalg_ext.topk` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Top-K selection.
- `linalg_ext.attention` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Attention mechanism.
- `linalg_ext.online_attention` (`iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td`[]): Online attention mechanism.

Sources:  
- [compiler/src/iree/compiler/Dialect/LinalgExt/IR/LinalgExtOps.td]()

### Encoding Dialect
The `Encoding` dialect (`iree/compiler/Dialect/Encoding/IR/EncodingOps.td`[]) is used to specify and manage data layouts and encodings for tensors, particularly for hardware-specific optimizations. It includes attributes like `EncodingAttr` and operations like `encoding.set_encoding` and `encoding.unset_encoding`. This dialect helps propagate data-tiling hints from dispatch creation through codegen.

Sources:  
- [compiler/src/iree/compiler/Dialect/Encoding/IR/EncodingOps.td]()

## HAL Concepts

The Hardware Abstraction Layer (HAL) provides a unified interface for interacting with various hardware devices.

### `iree_hal_device_t`
The core interface for a HAL device. This C struct defines the contract that all HAL drivers must implement to expose device capabilities to the IREE runtime. It includes functions for device creation, command buffer submission, semaphore synchronization, and memory allocation.

Definition: `runtime/src/iree/hal/api.h` (conceptual, actual implementation is via C structs and function pointers).

Sources:  
- [runtime/src/iree/hal/api.h]()

### HAL Driver Architecture
IREE's HAL drivers translate generic HAL operations into device-specific API calls (e.g., Vulkan, CUDA, HIP, Metal). The driver architecture involves:
- **Driver Registration**: Drivers register themselves with the HAL system, typically during initialization (`init.c` in each driver).
- **Device Creation**: Functions create `iree_hal_device_t` instances representing logical devices.
- **Command Buffer Encoding**: Operations are encoded into device-specific command buffers, e.g.,:
  - AMDGPU uses AQL (Async Queue Language) command buffers.
  - ROCm uses PM4 command buffers.
- **Semaphore Synchronization**: Management of synchronization primitives like semaphores.
- **Memory Allocation**: Device memory allocation and deallocation.

Sources:  
- [runtime/src/iree/hal/drivers/amdgpu/init.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/memory_allocator.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/semaphore.c]()

### AMDGPU HAL Driver
The native AMDGPU HAL driver (`runtime/src/iree/hal/drivers/amdgpu/`) supports AMD GPUs with the following components:
- **Physical and Logical Device Abstraction**: Managing actual hardware and logical device interfaces.
- **AQL Command Buffer Encoding**: Translating operations to AMD's AQL packets.
- **Host Queue Dispatch**: Manages command buffer submission from host to device.
- **PM4 Command Buffer**: Packetized command buffer format.
- **Memory Allocator**: Device memory management.
- **Semaphore Implementation**: Synchronization primitives implemented for AMDGPU.
- **Device-side Binary Infrastructure**: Handling binaries executed on the device GPU.

Sources:  
- [runtime/src/iree/hal/drivers/amdgpu/](runtime/src/iree/hal/drivers/amdgpu/)

## Codegen Pipeline Terms

The code generation pipeline transforms high-level MLIR into low-level, hardware-specific code.

### `lowering_config` and `translation_info`
Attributes attached to MLIR operations that guide code generation:
- `lowering_config`: (Attribute `IREE::Codegen::LoweringConfigAttr`) Specifies tiling sizes, distribution strategies, and other codegen parameters for an operation. It shows hierarchical tiling levels like `distribution`, `vector_common_parallel`, and `vector_reduction`.
  - Example usage in LLVMCPU backend indicating tiling and vectorization:  
    ```mlir
    #iree_cpu.lowering_config<distribution = [32, 0],
                            vector_common_parallel = [16, 0],
                            vector_reduction = [0, 16]>
    ```
    [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir:23]()

- `translation_info`: (Attribute `IREE::Codegen::TranslationInfoAttr`) Specifies the overall codegen pipeline (e.g., `DoubleTilingExpert`), workgroup, and subgroup size for dispatch functions.
  - Example:  
    ```mlir
    #iree_codegen.translation_info<pipeline = #iree_cpu.pipeline<DoubleTilingExpert>>
    ```
    [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir:24]()

Sources:  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:65-72]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir:23-24]()

### LLVMGPU Backend
The LLVMGPU backend targets GPUs that compile via LLVM IR, including NVIDIA (NVVM) and AMD (ROCDL). Features:
- Pass pipelines managing vector distribution and lowering for GPU architectures.
- `addGPUVectorDistributePassPipeline`: Pipeline managing vector distribution on GPUs.
- `LLVMGPULowerExecutableTargetPass`: Main pass dispatching to architecture-specific GPU codegen.
- Optimizations like shared memory prefetching (`ROCDLPrefetchSharedMemoryCopy`) and buffer instruction optimization for ROCm.

Sources:  
- [compiler/src/iree/compiler/Codegen/LLVMGPU/LLVMGPULowerExecutableTarget.cpp]()

### LLVMCPU Backend
Targets CPU platform code generation. Key components:
- `LLVMCPULowerExecutableTargetPass`: Dispatches the pipeline for CPU codegen.
- `KernelDispatch`: Selects the appropriate kernel generation strategy including tiling and vectorization patterns.
- Architecture-specific tiling heuristics (e.g., for x86_64 AVX-512, AArch64 SVE/SME, RISC-V).
- Vector pre-processing strategies for loops like peeling and masking.
- `VectorPreProcStrategy` enum defines strategies: Peeling, Masking, None.

Sources:  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:143-153]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.cpp]()

### SPIRV Backend
Targets Vulkan-compatible GPUs. Features include:
- `SPIRVLowerExecutableTargetPass`: Entry point for SPIR-V codegen pass pipeline.
- Pipelines like `SPIRVBaseVectorize`, `SPIRVCooperativeMatrix`, and `SPIRVMatmulTensorCore`.
- Optimizations for load/store vectorization and tiling plus promotion to cooperative matrix operations.

Sources:  
- [compiler/src/iree/compiler/Codegen/SPIRV/SPIRVLowerExecutableTarget.cpp]()

## GPU Architecture Abbreviations and Concepts

### MMA (Matrix Multiply Accumulate)
Hardware instructions optimized for matrix multiplication. IREE manages several MMA-related attributes and utilities:

- `IREEGPUAttrs` (`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h`[]): Contains attribute classes like:
  - `MMAAttr`: Represents a standard MMA intrinsic.
  - `VirtualMMAAttr`: Represents a virtual MMA operation.
  - `ScaledMMAAttr`: Represents scaled MMA intrinsics.
  - `DataTiledMMAAttr`: Data-tiled MMA operations.

- `MMAIntrinsic` enum (`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td`[]): Lists MMA intrinsic kinds such as:
  - `MFMA_F32_4x4x4x16B_F16` (AMD)
  - `NV_MMA_M8N8K4_F16_F16` (NVIDIA)

- `KnownTargets` (`compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp`[]): Database of supported GPU targets and their capabilities, including MMA intrinsics.

- `WgpDetails` & `ChipDetails`: Structs describing hardware features and limits of Workgroup Processors (`Wgp`) and chips, e.g., counts of MMA operations supported.

- `MMASingleSubgroupLayout` and `GPUTileSwizzleUtils`: Utilities for memory layout and tile swizzling to optimize MMA memory accesses.

Sources:  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.cpp:119-186]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.h]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUEnums.td]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp:40-62]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp:65-79]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/GPUTileSwizzleUtils.cpp]()

### GPU Architecture Abbreviations
- **NVVM**: NVIDIA Virtual Machine IR dialect in LLVM for NVIDIA GPUs.
- **ROCDL**: Radeon Open Compute Device Language IR dialect in LLVM for AMD GPUs.
- **gfx942**, **gfx1100**: AMD GPU architecture codenames (ex: gfx942 for CDNA3, gfx1100 for RDNA3).
- **sm_80**: NVIDIA GPU architecture codename for Ampere generation.
- **WGP**: Workgroup Processor; hardware unit on AMD GPUs associating software workgroups.
- **SIMD**: Single Instruction, Multiple Data (parallel execution model).
- **VGPR**: Vector General Purpose Register on AMD GPUs vector units.
- **DMA**: Direct Memory Access, hardware feature for fast memory transfers.

Sources:  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp:109-110]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/KnownTargets.cpp:40-62]()

## IREE-specific APIs

### `iree_tensor_ext.dispatch.workload.ordinal`
Operation used in the Flow dialect within dispatch regions to extract a specific dynamic dimension from the workload size. It supports dynamic shape handling during dispatch codegen.

Example usage:  
```mlir
%dim0 = iree_tensor_ext.dispatch.workload.ordinal %2, 0 : index
```

Sources:  
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp:84-87]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_tests.mlir:24]()

### `iree_tensor_ext.dispatch.tensor.load` / `iree_tensor_ext.dispatch.tensor.store`
Operations that load from and store to dispatch tensors, a special tensor type designed for use within dispatch regions. They support slicing and dynamic dimensions.

Notable helpers:
- `getDroppedDimsImpl`: Determines which dimensions are dropped during such operations.
- `doesSliceSpanWholeTarget`: Checks if a slice covers the entire tensor.

Sources:  
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp:99-127]()  
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp:131-157]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/pipeline_tests.mlir:28-29]()

### `iree_cpu.lowering_config`
An LLVMCPU backend attribute specifying lowering configurations with parameters like distribution and vector tiling.

Example:  
```mlir
#iree_cpu.lowering_config<distribution = [32, 0], vector_common_parallel = [16, 0], vector_reduction = [0, 16]>
```

Sources:  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir:23]()

### `iree_codegen.translation_info`
Attribute specifying the overall translation pipeline and parameters like workgroup and subgroup size.

Example:  
```mlir
#iree_codegen.translation_info<pipeline = #iree_cpu.pipeline<DoubleTilingExpert>>
```

Sources:  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/KernelDispatch.cpp:65-72]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/select_x86_64_lowering_strategy.mlir:24]()

### GPU-Specific Lowering Config Attributes

- `iree_gpu.lowering_config`: A GPU-specific lowering configuration attribute that holds dictionary attributes for GPU compilation parameters including tiling strategies.  
  Definition:  
  [`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:24-51`][]

- `iree_gpu.derived_thread_config`: A derived thread-level lowering config for tiling decisions inferred after tile+fuse.  
  Definition:  
  [`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:53-75`][]

- `iree_gpu.use_global_load_dma`: Attribute tagging operations that utilize global load DMA for optimization, deriving tiling from translation info's workgroup/subgroup sizes.  
  Definition:  
  [`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:77-98`][]

- `iree_gpu.promote_with_cache_swizzle`: Indicates promotion of an operand inserting cache swizzle hints to optimize memory layout during promotion.  
  Definition:  
  [`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:100-134`][]

- `iree_gpu.swizzle_operand`: Indicates promotion with XOR swizzle to reduce bank conflicts in memory access patterns.  
  Definition:  
  [`compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:136-178`][]

Sources:  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:24-51]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:53-75]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:77-98]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:100-134]()  
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:136-178]()

## Diagrams

### IREE MLIR Dialect Flow

This diagram illustrates the high-level flow of MLIR dialects through the IREE compiler, showing how different dialects represent the program at various stages of compilation.

```mermaid
graph TD
    A[Input Frontends: StableHLO, Torch, TOSA] --> B(MLIR Core Dialects: Linalg, SCF, Arith, Tensor)
    B --> C{IREE Dialects}
    C -->|High-level data flow| D[Flow Dialect]
    D -->|Async ops & resource mgmt| E[Stream Dialect]
    E -->|Hardware device ops| F[HAL Dialect]
    F -->|Low-level code generation| G[Codegen Dialects: LLVMCPU, LLVMGPU, SPIRV]
    G --> H[Target-specific IR: LLVM IR, SPIR-V]
```

Sources:  
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td]()  
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td]()  
- [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td]()  
- [compiler/src/iree/compiler/Codegen/LLVMCPU/Passes.h]()  
- [compiler/src/iree/compiler/Codegen/Passes.h]()

### HAL Device Driver Architecture

This diagram illustrates the architecture of IREE's HAL device drivers, showing the key components and their interactions between runtime, device interface, and concrete drivers.

```mermaid
graph TD
    A[IREE Runtime] --> B(iree_hal_device_t Interface)
    B --> C{HAL Driver Implementations}
    C --> D[AMDGPU Driver]
    C --> E[CUDA Driver]
    C --> F[Vulkan Driver]
    C --> G[Metal Driver]
    D --> D1(AQL Command Buffer Encoding)
    D --> D2(Host Queue Dispatch)
    D --> D3(PM4 Command Buffer)
    D --> D4(Memory Allocator)
    D --> D5(Semaphore Implementation)
    D --> D6(Device-side Binary Infrastructure)
```

Sources:  
- [runtime/src/iree/hal/api.h]()  
- [runtime/src/iree/hal/drivers/amdgpu/init.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/aql_command_buffer.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/pm4_command_buffer.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/memory_allocator.c]()  
- [runtime/src/iree/hal/drivers/amdgpu/semaphore.c]()

---

This glossary aims to provide immediate clarity on key terms and concepts integral to understanding the IREE codebase, facilitating efficient onboarding and deeper exploration of the repository. For detailed implementation and further exploration, refer to the cited source files.