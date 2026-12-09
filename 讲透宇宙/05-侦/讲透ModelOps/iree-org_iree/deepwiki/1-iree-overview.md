<!-- source: DeepWiki mcp.deepwiki.com · repo iree-org/iree · page 1 IREE Overview · fetched 2026-11-28 -->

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

