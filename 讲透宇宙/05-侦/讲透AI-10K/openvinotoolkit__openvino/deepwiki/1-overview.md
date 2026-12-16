<!-- source: DeepWiki mcp.deepwiki.com · repo openvinotoolkit/openvino · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/good_first_issue.yml](.github/ISSUE_TEMPLATE/good_first_issue.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AI_USAGE_POLICY.md](AI_USAGE_POLICY.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_PR.md](CONTRIBUTING_PR.md)
- [README.md](README.md)
- [docs/articles_en/get-started/install-openvino/install-openvino-npm.rst](docs/articles_en/get-started/install-openvino/install-openvino-npm.rst)
- [docs/articles_en/get-started/install-openvino/install-openvino-pip.rst](docs/articles_en/get-started/install-openvino/install-openvino-pip.rst)
- [docs/dev/assets/openvino-logo-purple-black.svg](docs/dev/assets/openvino-logo-purple-black.svg)
- [docs/dev/index.md](docs/dev/index.md)
- [src/common/util/CMakeLists.txt](src/common/util/CMakeLists.txt)
- [src/common/util/include/openvino/util/file_util.hpp](src/common/util/include/openvino/util/file_util.hpp)
- [src/common/util/include/openvino/util/ov_version.hpp](src/common/util/include/openvino/util/ov_version.hpp)
- [src/common/util/src/file_util.cpp](src/common/util/src/file_util.cpp)
- [src/core/dev_api/openvino/core/so_extension.hpp](src/core/dev_api/openvino/core/so_extension.hpp)
- [src/core/src/graph_util.cpp](src/core/src/graph_util.cpp)
- [src/core/tests/extension.cpp](src/core/tests/extension.cpp)
- [src/core/tests/ov_version.cpp](src/core/tests/ov_version.cpp)
- [src/frontends/common/src/manager.cpp](src/frontends/common/src/manager.cpp)
- [src/frontends/common/src/plugin_loader.hpp](src/frontends/common/src/plugin_loader.hpp)
- [src/frontends/common/src/utils.hpp](src/frontends/common/src/utils.hpp)
- [src/inference/dev_api/openvino/runtime/icache_manager.hpp](src/inference/dev_api/openvino/runtime/icache_manager.hpp)
- [src/inference/dev_api/openvino/runtime/icore.hpp](src/inference/dev_api/openvino/runtime/icore.hpp)
- [src/inference/dev_api/openvino/runtime/internal_properties.hpp](src/inference/dev_api/openvino/runtime/internal_properties.hpp)
- [src/inference/dev_api/openvino/runtime/single_file_storage.hpp](src/inference/dev_api/openvino/runtime/single_file_storage.hpp)
- [src/inference/dev_api/openvino/runtime/tlv_format.hpp](src/inference/dev_api/openvino/runtime/tlv_format.hpp)
- [src/inference/include/openvino/runtime/core.hpp](src/inference/include/openvino/runtime/core.hpp)
- [src/inference/src/cache_manager.hpp](src/inference/src/cache_manager.hpp)
- [src/inference/src/cpp/core.cpp](src/inference/src/cpp/core.cpp)
- [src/inference/src/dev/core_impl.cpp](src/inference/src/dev/core_impl.cpp)
- [src/inference/src/dev/core_impl.hpp](src/inference/src/dev/core_impl.hpp)
- [src/inference/src/dev/iplugin.cpp](src/inference/src/dev/iplugin.cpp)
- [src/inference/src/dev/tlv_format.cpp](src/inference/src/dev/tlv_format.cpp)
- [src/inference/src/model_reader.cpp](src/inference/src/model_reader.cpp)
- [src/inference/src/single_file_storage.cpp](src/inference/src/single_file_storage.cpp)
- [src/inference/tests/functional/caching_test.cpp](src/inference/tests/functional/caching_test.cpp)
- [src/inference/tests/functional/ov_core_test.cpp](src/inference/tests/functional/ov_core_test.cpp)
- [src/inference/tests/unit/single_file_storage.cpp](src/inference/tests/unit/single_file_storage.cpp)
- [src/inference/tests/unit/tlv_format.cpp](src/inference/tests/unit/tlv_format.cpp)
- [src/plugins/README.md](src/plugins/README.md)
- [src/plugins/intel_gpu/include/intel_gpu/runtime/file_util.hpp](src/plugins/intel_gpu/include/intel_gpu/runtime/file_util.hpp)
- [src/plugins/intel_gpu/src/runtime/file_util.cpp](src/plugins/intel_gpu/src/runtime/file_util.cpp)
- [src/tests/test_utils/common_test_utils/include/common_test_utils/file_utils.hpp](src/tests/test_utils/common_test_utils/include/common_test_utils/file_utils.hpp)
- [src/tests/test_utils/common_test_utils/include/common_test_utils/unicode_utils.hpp](src/tests/test_utils/common_test_utils/include/common_test_utils/unicode_utils.hpp)
- [src/tests/test_utils/common_test_utils/src/file_utils.cpp](src/tests/test_utils/common_test_utils/src/file_utils.cpp)
- [src/tests/test_utils/common_test_utils/src/unicode_utils.cpp](src/tests/test_utils/common_test_utils/src/unicode_utils.cpp)
- [src/tests/test_utils/common_test_utils/tests/file_util_test.cpp](src/tests/test_utils/common_test_utils/tests/file_util_test.cpp)
- [src/tests/test_utils/unit_test_utils/mocks/openvino/runtime/mock_icore.hpp](src/tests/test_utils/unit_test_utils/mocks/openvino/runtime/mock_icore.hpp)

</details>



This page describes the purpose, major subsystems, and high-level architecture of the OpenVINO repository. It serves as an entry point for navigating the codebase. 

As a parent page, this section provides a high-level overview. For detailed layout information, see [Repository Structure](#1.1). For practical onboarding and environment setup, see [Getting Started: Build and Environment Setup](#1.2). Detailed subsystem documentation begins at [OpenVINO Core Runtime](#2).

---

## Purpose

OpenVINO is an open-source deep learning inference toolkit from Intel [README.md:5-5](). The repository contains:

- A **core runtime** (`ov::Core`, `ov::CoreImpl`) that provides a unified API for loading, transforming, and executing neural network models [src/inference/include/openvino/runtime/core.hpp](), [src/inference/src/dev/core_impl.hpp:156-171]().
- **Model frontends** (`ov::frontend::FrontEndManager`) that convert framework-native formats (ONNX, TensorFlow, PyTorch, PaddlePaddle, TensorFlow Lite, GGUF, JAX) into the internal `ov::Model` representation [README.md:24-24](), [src/inference/src/dev/core_impl.cpp:1-40]().
- **Hardware plugins** (`ov::IPlugin`) that compile and execute `ov::Model` on specific target devices (Intel CPU, Intel GPU, Intel NPU) [README.md:25-25](), [src/inference/dev_api/openvino/runtime/iplugin.hpp]().
- **Python bindings** (`pyopenvino`) that expose the C++ runtime as the `openvino` Python package [README.md:36-37]().
- **Build and CI infrastructure** (`CMakeLists.txt`, GitHub Actions) for cross-platform compilation and testing.

Sources: [README.md:22-25](), [README.md:99-100](), [src/inference/src/dev/core_impl.cpp:1-40](), [src/inference/include/openvino/runtime/core.hpp]()

---

## Subsystem Map

| Subsystem | Primary Location | Key Public Symbol / Class |
|---|---|---|
| Core Runtime | `src/core/`, `src/inference/` | `ov::Core`, `ov::CoreImpl`, `ov::Model` [src/inference/include/openvino/runtime/core.hpp](), [src/inference/src/dev/core_impl.hpp:156-171]() |
| IR Frontend | `src/frontends/ir/` | `ov::frontend::ir::FrontEnd` |
| ONNX Frontend | `src/frontends/onnx/` | `ov::frontend::onnx::FrontEnd` |
| TensorFlow Frontend | `src/frontends/tensorflow/` | `ov::frontend::tensorflow::FrontEnd` |
| PyTorch Frontend | `src/frontends/pytorch/` | `ov::frontend::pytorch::FrontEnd` |
| Intel CPU Plugin | `src/plugins/intel_cpu/` | `ov::intel_cpu::Plugin` |
| Intel GPU Plugin | `src/plugins/intel_gpu/` | `ov::intel_gpu::Plugin` |
| Intel NPU Plugin | `src/plugins/intel_npu/` | `intel_npu::Plugin` |
| Python Bindings | `src/bindings/python/` | `pyopenvino` C extension |

Sources: [src/inference/src/dev/core_impl.hpp:156-171](), [src/inference/src/cpp/core.cpp:60-63](), [src/inference/src/dev/core_impl.cpp:13-22]()

---

## High-Level Architecture

### Diagram: OpenVINO Subsystem Relationships

```mermaid
flowchart TD
    user[""User Code (C++ or Python)""]
    core[""ov::Core (src/inference/src/cpp/core.cpp)""]
    coreimpl[""ov::CoreImpl (src/inference/src/dev/core_impl.hpp)""]
    fem[""ov::frontend::FrontEndManager""]
    fe_ir[""ir::FrontEnd""]
    fe_onnx[""onnx::FrontEnd""]
    fe_tf[""tensorflow::FrontEnd""]
    fe_pt[""pytorch::FrontEnd""]
    model[""ov::Model (src/core/include/openvino/core/model.hpp)""]
    cpu_plugin[""ov::intel_cpu::Plugin""]
    gpu_plugin[""ov::intel_gpu::Plugin""]
    npu_plugin[""ov::intel_npu::Plugin""]
    compiled[""ov::ICompiledModel""]
    infer[""ov::IInferRequest""]

    user --> core
    core --> coreimpl
    coreimpl --> fem
    fem --> fe_ir
    fem --> fe_onnx
    fem --> fe_tf
    fem --> fe_pt
    fe_ir & fe_onnx & fe_tf & fe_pt --> model
    model --> coreimpl
    coreimpl --> cpu_plugin
    coreimpl --> gpu_plugin
    coreimpl --> npu_plugin
    cpu_plugin & gpu_plugin & npu_plugin --> compiled
    compiled --> infer
```

Sources: [src/inference/src/cpp/core.cpp:67-74](), [src/inference/src/dev/core_impl.cpp:13-22](), [src/inference/src/dev/core_impl.hpp:156-171]()

---

## Core Runtime

`ov::Core` is the primary public entry point for users of the runtime [src/inference/include/openvino/runtime/core.hpp](). It delegates operations to `ov::CoreImpl`, which manages device plugins, model reading, compilation configurations, and model caching [src/inference/src/dev/core_impl.hpp:156-171]().

**Key classes:**

| Class | Location | Role |
|---|---|---|
| `ov::CoreImpl` | `src/inference/` | Plugin registry, model loading, compile dispatch [src/inference/src/dev/core_impl.hpp:156-171]() |
| `ov::Model` | `src/core/` | Internal graph representation (Nodes and Opsets) |
| `ov::Tensor` | `src/inference/` | Wrapper for host or remote memory access |
| `ov::op::v0::Constant` | `src/core/` | Representation of constant data in the graph |

**Compilation flow** (simplified):
1. `CoreImpl::compile_model` receives a model and a target device name [src/inference/src/cpp/core.cpp:113-121]().
2. If a model file path is provided, `FrontEndManager` detects the format and invokes the matching frontend to construct an `ov::Model` [src/inference/src/dev/core_impl.cpp:13-13]().
3. Device-specific configuration properties are parsed and flattened [src/inference/src/dev/core_impl.hpp:70-74]().
4. The core checks the cache manager, and on a miss, delegates execution to `IPlugin::compile_model` [src/inference/src/dev/core_impl.hpp:156-171]().

For detailed coverage, see [OpenVINO Core Runtime](#2) and [Model Reading and Frontend Integration](#2.1).

Sources: [src/inference/src/cpp/core.cpp:108-121](), [src/inference/src/dev/core_impl.cpp:95-141](), [src/inference/src/dev/core_impl.hpp:156-171]()

---

## Model Frontends

Frontends implement the common `FrontEnd` interface and are discovered dynamically by `FrontEndManager` [src/inference/src/cpp/core.cpp:10-10](). They translate framework-specific graph formats into the unified `ov::Model` [src/inference/src/cpp/core.cpp:80-85]().

### Diagram: Frontend Components and Translation Path

```mermaid
flowchart LR
    FEM[""ov::frontend::FrontEndManager""]
    IFE[""ov::frontend::FrontEnd""]
    IR[""ir::FrontEnd""]
    ONNX[""onnx::FrontEnd""]
    TF[""tensorflow::FrontEnd""]
    PT[""pytorch::FrontEnd""]
    TR[""ov::frontend::pytorch::TranslateSession""]
    OT[""op_table.cpp""]
    OV[""ov::Node""]

    FEM --> IFE
    IFE --> IR
    IFE --> ONNX
    IFE --> TF
    IFE --> PT

    PT --> TR
    TR --> OT
    OT --> OV
```

Sources: [src/inference/src/cpp/core.cpp:10-13](), [src/inference/src/dev/core_impl.cpp:13-16]()

For complete details on each frontend, see [Model Frontends](#3).

---

## Hardware Plugins

Hardware plugins bridge the hardware-agnostic `ov::Model` to specialized device instructions and optimizations.

### Diagram: Plugin Architecture and Backend Integration

```mermaid
flowchart TD
    IPlugin[""ov::IPlugin (src/inference/dev_api/openvino/runtime/iplugin.hpp)""]

    CPU[""ov::intel_cpu::Plugin""]
    GPU[""ov::intel_gpu::Plugin""]
    NPU[""ov::intel_npu::Plugin""]
    Snippets[""ov::snippets::Generator""]
    CLDNN[""cldnn::program""]
    NPUW[""ov::npuw::Partitioning""]

    IPlugin --> CPU
    IPlugin --> GPU
    IPlugin --> NPU

    CPU --> Snippets
    GPU --> CLDNN
    NPU --> NPUW
```

Sources: [src/inference/src/dev/core_impl.hpp:156-171](), [src/inference/src/dev/core_impl.cpp:40-45]()

### Intel CPU Plugin
Targets x86-64, AArch64, and RISC-V64 architectures. It provides optimized execution paths, JIT emitters, threading controls, and LLM acceleration primitives like PagedAttention. See [Intel CPU Plugin](#4).

### Intel GPU Plugin
Built on the `cldnn` framework. It utilizes OpenCL kernels and integrates oneDNN primitives for accelerated graphics and accelerator execution. See [Intel GPU Plugin](#5).

### Intel NPU Plugin
Targets Intel AI accelerators via the Level Zero API. It includes the `NPUW` subsystem for graph partitioning across heterogeneous devices. See [Intel NPU Plugin](#6).

---

## Python Bindings and Tools

OpenVINO provides bindings and command-line utilities to support workflows across languages and deployment pipelines.

- **Python Bindings (`pyopenvino`)**: Located in `src/bindings/python/`, exposing `ov::Core`, `ov::CompiledModel`, and `ov::InferRequest` [README.md:44-45]().
- **OVC (OpenVINO Converter)**: A command-line utility for converting models into OpenVINO IR [README.md:77-77]().
- **Benchmark Tool**: A utility for evaluating inference performance across devices.

Sources: [README.md:36-48](), [README.md:68-85]()

---

## Build System and CI

The repository uses a CMake-based build system and automated continuous integration workflows.

- **CMake Build System**: Configures options and targets via `CMakeLists.txt` and manages external dependencies like oneDNN [src/inference/src/dev/core_impl.cpp:42-45]().
- **CI/CD Workflows**: GitHub Actions pipelines handle multi-platform builds, sanitizers, and regression tests.
- **Packaging**: Automates distribution across PyPI, Conda, and native installers [README.md:12-19]().

Sources: [README.md:12-20](), [src/inference/src/dev/core_impl.cpp:42-45]()

---

## Data Flow: Model to Inference

### Diagram: High-Level Sequence from Model Loading to Execution

```mermaid
sequenceDiagram
    participant U as "User (Python/C++)"
    participant C as "ov::Core"
    participant FE as "FrontEnd (src/frontends)"
    participant P as "Plugin (src/plugins)"
    participant IR as "ov::InferRequest"

    U->>C: read_model(path)
    C->>FE: load() / convert()
    FE-->>C: ov::Model
    U->>C: compile_model(ov::Model, device)
    C->>P: compile_model()
    P-->>C: ov::ICompiledModel
    C-->>U: ov::CompiledModel
    U->>IR: infer(input_tensor)
    IR->>P: execute()
    IR-->>U: output_tensor
```

Sources: [src/inference/src/cpp/core.cpp:80-121](), [src/inference/src/cpp/core.cpp:164-168](), [README.md:67-85]()

---

