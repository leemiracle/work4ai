# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [backends/apple/coreml/compiler/torch_ops.py](backends/apple/coreml/compiler/torch_ops.py)
- [backends/apple/coreml/test/test_torch_ops.py](backends/apple/coreml/test/test_torch_ops.py)
- [backends/arm/operator_support/clone_dim_order_support.py](backends/arm/operator_support/clone_dim_order_support.py)
- [backends/arm/test/assets/export_memory_planning_mem_id_3.py](backends/arm/test/assets/export_memory_planning_mem_id_3.py)
- [backends/arm/test/misc/test_partition_decomposed_quantized_ops.py](backends/arm/test/misc/test_partition_decomposed_quantized_ops.py)
- [backends/arm/test/passes/test_remove_clone_pass.py](backends/arm/test/passes/test_remove_clone_pass.py)
- [backends/cuda/tests/test_device_placement.py](backends/cuda/tests/test_device_placement.py)
- [docs/README.md](docs/README.md)
- [docs/source/android-vulkan.md](docs/source/android-vulkan.md)
- [docs/source/backends-overview.md](docs/source/backends-overview.md)
- [docs/source/backends/coreml/coreml-overview.md](docs/source/backends/coreml/coreml-overview.md)
- [docs/source/backends/cuda/cuda-overview.md](docs/source/backends/cuda/cuda-overview.md)
- [docs/source/backends/tensorrt/tensorrt-overview.md](docs/source/backends/tensorrt/tensorrt-overview.md)
- [docs/source/desktop-section.md](docs/source/desktop-section.md)
- [docs/source/edge-platforms-section.md](docs/source/edge-platforms-section.md)
- [docs/source/embedded-section.md](docs/source/embedded-section.md)
- [docs/source/getting-started.md](docs/source/getting-started.md)
- [docs/source/pico2_tutorial.md](docs/source/pico2_tutorial.md)
- [docs/source/raspberry_pi_llama_tutorial.md](docs/source/raspberry_pi_llama_tutorial.md)
- [docs/source/using-executorch-building-from-source.md](docs/source/using-executorch-building-from-source.md)
- [docs/source/using-executorch-export.md](docs/source/using-executorch-export.md)
- [examples/README.md](examples/README.md)
- [examples/arm/ethos-u-porting-guide.md](examples/arm/ethos-u-porting-guide.md)
- [examples/raspberry_pi/pico2/CMakeLists.txt](examples/raspberry_pi/pico2/CMakeLists.txt)
- [examples/raspberry_pi/pico2/README.md](examples/raspberry_pi/pico2/README.md)
- [examples/raspberry_pi/pico2/build_firmware_pico.sh](examples/raspberry_pi/pico2/build_firmware_pico.sh)
- [examples/raspberry_pi/pico2/export_mlp_mnist.py](examples/raspberry_pi/pico2/export_mlp_mnist.py)
- [examples/raspberry_pi/pico2/main.cpp](examples/raspberry_pi/pico2/main.cpp)
- [examples/raspberry_pi/pico2/model_pte.c](examples/raspberry_pi/pico2/model_pte.c)
- [examples/raspberry_pi/pico2/model_pte.h](examples/raspberry_pi/pico2/model_pte.h)
- [examples/raspberry_pi/pico2/pte_to_array.py](examples/raspberry_pi/pico2/pte_to_array.py)
- [examples/raspberry_pi/setup.sh](examples/raspberry_pi/setup.sh)
- [exir/backend/canonical_partitioners/group_partitioner.py](exir/backend/canonical_partitioners/group_partitioner.py)
- [exir/backend/test/test_group_partitioner.py](exir/backend/test/test_group_partitioner.py)
- [exir/capture/_config.py](exir/capture/_config.py)
- [exir/passes/BUCK](exir/passes/BUCK)
- [exir/passes/__init__.py](exir/passes/__init__.py)
- [exir/passes/constant_prop_pass.py](exir/passes/constant_prop_pass.py)
- [exir/passes/convert_constant_dim_order_pass.py](exir/passes/convert_constant_dim_order_pass.py)
- [exir/passes/dim_order_ops_registry.py](exir/passes/dim_order_ops_registry.py)
- [exir/passes/legalize_portable_dim_order_pass.py](exir/passes/legalize_portable_dim_order_pass.py)
- [exir/passes/memory_format_ops_pass.py](exir/passes/memory_format_ops_pass.py)
- [exir/passes/propagate_device_config.py](exir/passes/propagate_device_config.py)
- [exir/passes/propagate_device_pass.py](exir/passes/propagate_device_pass.py)
- [exir/passes/scalar_to_tensor_pass.py](exir/passes/scalar_to_tensor_pass.py)
- [exir/program/_program.py](exir/program/_program.py)
- [exir/tests/targets.bzl](exir/tests/targets.bzl)
- [exir/tests/test_legalize_portable_dim_order_pass.py](exir/tests/test_legalize_portable_dim_order_pass.py)
- [exir/tests/test_memory_format_ops_pass.py](exir/tests/test_memory_format_ops_pass.py)
- [exir/tests/test_memory_format_ops_pass_utils.py](exir/tests/test_memory_format_ops_pass_utils.py)
- [exir/tests/test_passes.py](exir/tests/test_passes.py)
- [exir/tests/test_propagate_device_pass.py](exir/tests/test_propagate_device_pass.py)
- [exir/tracer.py](exir/tracer.py)

</details>



**ExecuTorch** is PyTorch's unified solution for deploying AI models on-device—from smartphones to microcontrollers. It is built for privacy, performance, and portability, powering on-device AI across Meta's family of apps including Instagram, WhatsApp, and Ray-Ban Meta Smart Glasses [README.md:15-23]().

ExecuTorch enables the deployment of LLMs, vision, speech, and multimodal models using familiar PyTorch APIs, providing a seamless path from research to production without manual C++ rewrites or vendor lock-in [README.md:15-19]().

**Scope**: This page provides a high-level architecture overview and compilation pipeline. For detailed information on specific components:
- **Installation and First Steps**: See [Getting Started](#1.1).
- **High-level Export APIs and Stage Pipeline**: See [Export API and Recipe System](#1.2).
- **Build System**: See [Build System and Infrastructure](#2).
- **IR and Passes**: See [EXIR Core System](#3).
- **Quantization**: See [Quantization Systems](#4).
- **Hardware Backends**: See [Backend Delegation Architecture](#5).
- **LLM Support**: See [Model Export and LLM Support](#6).
- **Runtime**: See [Runtime Execution](#8).

Sources: [README.md:15-23]()

## Architecture Overview

ExecuTorch uses **ahead-of-time (AOT) compilation** to prepare models for edge deployment. The architecture consists of a Python-based export and lowering pipeline and a lightweight C++ runtime [README.md:15-19](), [CONTRIBUTING.md:25-57]().

### System Component Map
This diagram maps high-level system components to their primary code entities.

```mermaid
graph TB
    subgraph "Python Export Environment"
        ExportAPI["torch.export.export()"]
        EXIR["ExirExportedProgram<br/>exir/program/_program.py"]
        Edge["EdgeProgramManager<br/>exir/program/_program.py"]
        Exec["ExecutorchProgramManager<br/>exir/program/_program.py"]
    end
    
    subgraph "Hardware Backends"
        XNNPACK["XnnpackPartitioner<br/>backends/xnnpack/partition/xnnpack_partitioner.py"]
        CoreML["CoreMLPartitioner<br/>backends/apple/coreml"]
        QNN["QnnPartitioner<br/>backends/qualcomm"]
        Vulkan["VulkanPartitioner<br/>backends/vulkan"]
        EthosU["EthosUPartitioner<br/>backends/arm"]
    end
    
    subgraph "On-Device Runtime"
        PTE[".pte Binary File"]
        Module["Module Class<br/>extension/module/module.h"]
        Runtime["Runtime Class<br/>extension/pybindings/portable_lib.py"]
    end
    
    ExportAPI --> EXIR
    EXIR --> Edge
    Edge --> Exec
    
    Exec -.partition.-> XNNPACK
    Exec -.partition.-> CoreML
    Exec -.partition.-> QNN
    Exec -.partition.-> Vulkan
    Exec -.partition.-> EthosU
    
    Exec --> PTE
    PTE --> Module
    PTE --> Runtime
```
Sources: [README.md:15-19](), [CONTRIBUTING.md:25-57](), [exir/program/_program.py:1-40]()

For environment setup, installation scripts (`install_requirements.py`, `install_executorch.sh`), and the first-run export workflow, see [Getting Started](#1.1).

## Compilation Pipeline and Export System

The compilation process transforms a standard PyTorch `nn.Module` into an optimized `.pte` file through distinct export and stage pipelines (`TorchExportStage`, `ToEdgeStage`, `ExecutorchStage`) [docs/source/getting-started.md:70-110]().

### Pipeline Stages
```mermaid
graph LR
    subgraph "Capture"
        A["nn.Module"] -- "torch.export.export()" --> B["ExportedProgram<br/>(ATen Dialect)"]
    end
    
    subgraph "Lowering"
        B -- "to_edge()" --> C["EdgeProgramManager<br/>(Edge Dialect)"]
        C -- "to_executorch()" --> D["ExecutorchProgramManager<br/>(Memory Planned)"]
    end
    
    subgraph "Serialization"
        D -- "save_pte_program()" --> E[".pte File"]
    end
```

1. **Export**: Capture the model graph using `torch.export.export()` [docs/source/getting-started.md:93-106]().
2. **To Edge**: Transform the graph into the **Edge Dialect** via `to_edge_transform_and_lower()`, where backend partitioners identify subgraphs for hardware acceleration [docs/source/getting-started.md:98-106]().
3. **To ExecuTorch**: Convert the edge graph into the final ExecuTorch format via `.to_executorch()`, triggering memory planning and instruction emission [docs/source/getting-started.md:103-106]().
4. **Serialization**: Save the program as a `.pte` file, a FlatBuffer-based format optimized for on-device execution [docs/source/getting-started.md:108-110]().

For details on the high-level `export()` API, `ExportSession`, `ExportRecipe`, `LoweringRecipe`, `QuantizationRecipe`, and backend recipe providers, see [Export API and Recipe System](#1.2).

Sources: [docs/source/getting-started.md:70-110](), [exir/program/_program.py:25-35]()

## Runtime Execution

The ExecuTorch runtime is a lightweight C++ library designed for portability across mobile (Android, iOS) and embedded systems [README.md:15-19](), [CONTRIBUTING.md:58-71]().

### Code Entity Interaction
This diagram shows how runtime classes interact to execute a model.

```mermaid
graph TD
    PTE[".pte File"] --> Data["DataLoader<br/>extension/data_loader"]
    Data --> Prog["Program<br/>runtime/executor/program.h"]
    Prog --> Meth["Method<br/>runtime/executor/method.h"]
    
    subgraph "Execution Context"
        Meth --> Mem["MemoryManager<br/>runtime/executor/method.h"]
        Meth --> Registry["operator_registry.cpp<br/>runtime/kernel"]
        Meth --> Backend["BackendInterface<br/>runtime/backend/interface.h"]
    end
    
    Meth -- "execute()" --> Output["EValue Outputs"]
```

The high-level `Module` wrapper simplifies this process for developers, allowing them to load a `.pte` file and run inference with a single `forward()` call [CONTRIBUTING.md:68](). For fine-grained binary size control, selective build keeps only the required operator kernels [README.md:63-66]().

Sources: [README.md:63-66](), [CONTRIBUTING.md:58-71]()

## Hardware Backend Support

ExecuTorch provides a unified "One Export, Multiple Backends" experience [README.md:55-62](). Subgraphs can be delegated to specialized hardware while unsupported operators fall back to optimized CPU kernels [docs/source/backends-overview.md:5-10]().

| Backend | Platform | Hardware | Partitioner |
| :--- | :--- | :--- | :--- |
| **XNNPACK** | All | CPU (ARM/x86) | `XnnpackPartitioner` [docs/source/backends-overview.md:23](), [CONTRIBUTING.md:36]() |
| **Core ML** | iOS, macOS | NPU/GPU/CPU | `CoreMLPartitioner` [docs/source/backends-overview.md:26](), [CONTRIBUTING.md:27]() |
| **Vulkan** | Android, Linux, Windows | GPU | `VulkanPartitioner` [docs/source/backends-overview.md:28](), [CONTRIBUTING.md:35]() |
| **Qualcomm** | Android | NPU (HTP/DSP) | `QnnPartitioner` [docs/source/backends-overview.md:30](), [CONTRIBUTING.md:33]() |
| **Arm Ethos-U** | Embedded | Ethos-U NPU | `EthosUPartitioner` [docs/source/backends-overview.md:32](), [CONTRIBUTING.md:28]() |
| **Cadence** | Embedded | HiFi DSP | `CadencePartitioner` [docs/source/backends-overview.md:37](), [CONTRIBUTING.md:29]() |

Sources: [docs/source/backends-overview.md:1-40](), [CONTRIBUTING.md:25-37]()

For details on getting started, see [Getting Started](#1.1).

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/docker/build.sh](.ci/docker/build.sh)
- [.ci/docker/ci_commit_pins/pytorch.txt](.ci/docker/ci_commit_pins/pytorch.txt)
- [.ci/docker/common/install_cuda.sh](.ci/docker/common/install_cuda.sh)
- [.ci/docker/common/install_cuda_windows_cross_compile.sh](.ci/docker/common/install_cuda_windows_cross_compile.sh)
- [.ci/docker/common/install_pytorch.sh](.ci/docker/common/install_pytorch.sh)
- [.ci/docker/ubuntu/Dockerfile](.ci/docker/ubuntu/Dockerfile)
- [.ci/scripts/test_wheel_package_qnn.sh](.ci/scripts/test_wheel_package_qnn.sh)
- [.ci/scripts/utils.sh](.ci/scripts/utils.sh)
- [.github/workflows/docker-builds.yml](.github/workflows/docker-builds.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [backends/arm/test/assets/export_memory_planning_mem_id_3.py](backends/arm/test/assets/export_memory_planning_mem_id_3.py)
- [docs/README.md](docs/README.md)
- [docs/source/android-vulkan.md](docs/source/android-vulkan.md)
- [docs/source/backends/coreml/coreml-overview.md](docs/source/backends/coreml/coreml-overview.md)
- [docs/source/desktop-section.md](docs/source/desktop-section.md)
- [docs/source/edge-platforms-section.md](docs/source/edge-platforms-section.md)
- [docs/source/embedded-section.md](docs/source/embedded-section.md)
- [docs/source/getting-started.md](docs/source/getting-started.md)
- [docs/source/pico2_tutorial.md](docs/source/pico2_tutorial.md)
- [docs/source/raspberry_pi_llama_tutorial.md](docs/source/raspberry_pi_llama_tutorial.md)
- [docs/source/using-executorch-building-from-source.md](docs/source/using-executorch-building-from-source.md)
- [docs/source/using-executorch-export.md](docs/source/using-executorch-export.md)
- [examples/README.md](examples/README.md)
- [examples/arm/ethos-u-porting-guide.md](examples/arm/ethos-u-porting-guide.md)
- [examples/models/moshi/mimi/install_requirements.sh](examples/models/moshi/mimi/install_requirements.sh)
- [examples/models/moshi/mimi/test_mimi.py](examples/models/moshi/mimi/test_mimi.py)
- [examples/raspberry_pi/pico2/CMakeLists.txt](examples/raspberry_pi/pico2/CMakeLists.txt)
- [examples/raspberry_pi/pico2/README.md](examples/raspberry_pi/pico2/README.md)
- [examples/raspberry_pi/pico2/build_firmware_pico.sh](examples/raspberry_pi/pico2/build_firmware_pico.sh)
- [examples/raspberry_pi/pico2/export_mlp_mnist.py](examples/raspberry_pi/pico2/export_mlp_mnist.py)
- [examples/raspberry_pi/pico2/main.cpp](examples/raspberry_pi/pico2/main.cpp)
- [examples/raspberry_pi/pico2/model_pte.c](examples/raspberry_pi/pico2/model_pte.c)
- [examples/raspberry_pi/pico2/model_pte.h](examples/raspberry_pi/pico2/model_pte.h)
- [examples/raspberry_pi/pico2/pte_to_array.py](examples/raspberry_pi/pico2/pte_to_array.py)
- [examples/raspberry_pi/setup.sh](examples/raspberry_pi/setup.sh)
- [install_requirements.py](install_requirements.py)
- [runtime/core/portable_type/c10/torch/headeronly/macros/Macros.h](runtime/core/portable_type/c10/torch/headeronly/macros/Macros.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/BFloat16.h](runtime/core/portable_type/c10/torch/headeronly/util/BFloat16.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/Half.h](runtime/core/portable_type/c10/torch/headeronly/util/Half.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/TypeSafeSignMath.h](runtime/core/portable_type/c10/torch/headeronly/util/TypeSafeSignMath.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/bit_cast.h](runtime/core/portable_type/c10/torch/headeronly/util/bit_cast.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/complex.h](runtime/core/portable_type/c10/torch/headeronly/util/complex.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/floating_point_utils.h](runtime/core/portable_type/c10/torch/headeronly/util/floating_point_utils.h)
- [torch_pin.py](torch_pin.py)

</details>



This page documents the installation procedures, environment setup, and the basic export-and-run workflow for new ExecuTorch users. ExecuTorch provides a PyTorch-native compilation and runtime stack designed to take a PyTorch model and prepare it for efficient on-device inference [README.md:15-19]().

---

## System Requirements and Environment Setup

ExecuTorch requires a host environment to execute ahead-of-time (AOT) compilation, export PyTorch models, and run host-side validation. Target end-user device requirements depend on the selected hardware backend [docs/source/getting-started.md:8-9]().

### Operating System & Software Prerequisites
*   **Operating Systems**: Linux (x86_64, ARM64), macOS (ARM64, x86_64), and Windows (x86_64) [docs/source/using-executorch-building-from-source.md:21-29](), [docs/source/getting-started.md:13-14]().
*   **Python**: Version 3.11 to 3.15 [docs/source/using-executorch-building-from-source.md:39-39](), [docs/source/getting-started.md:11-11]().
*   **C++ Toolchain**: A C++17-compatible compiler such as `g++` 7+, `clang++` 5+, or Visual Studio 2022+ with Clang-CL [docs/source/using-executorch-building-from-source.md:28-38](), [docs/source/getting-started.md:12-15]().
*   **Virtual Environment**: `conda` is recommended for dependency management [docs/source/using-executorch-building-from-source.md:33-35]().

### Setting up the Conda Environment
Clone the repository with recursive submodules and create an isolated Python environment [docs/source/using-executorch-building-from-source.md:56-62]():

```bash
git clone -b viable/strict --recurse-submodules https://github.com/pytorch/executorch.git
cd executorch
conda create -yn executorch python=3.11
conda activate executorch
```

Sources: [docs/source/using-executorch-building-from-source.md:21-62](), [docs/source/getting-started.md:8-16]()

---

## Installation Pipeline

Installation is managed via helper scripts that configure required dependencies, PyTorch versions, and internal modules.

### Dependency Management via `install_requirements.py`
The script `install_requirements.py` resolves and installs required Python packages and PyTorch wheels [install_requirements.py:71-130](). It dynamically evaluates platform requirements, pinning nightly or stable versions and integrating optional components like `torchao` [install_requirements.py:35-53]() and tokenizer extensions [install_requirements.py:135-156]().

*   **PyTorch URL Resolution**: Uses `determine_torch_url` from `install_utils.py` to target appropriate package repositories based on CUDA flags [install_requirements.py:14-14](), [install_requirements.py:81-85]().
*   **Local Submodules**: Automatically includes local packages from source when required, such as `third-party/ao` and `extension/llm/tokenizers` [install_requirements.py:133-156]().

### Package Installation via `install_executorch.sh`
The wrapper script `install_executorch.sh` orchestrates package installation. It supports flags such as `--editable`, `--clean`, `--minimal`, and `--optional-dependency` [docs/source/using-executorch-building-from-source.md:82-90]().

Title: Installation and Environment Setup Flow
```mermaid
graph TD
    subgraph "UserEnvironment"
        ENV["CondaEnvironment"]
    end

    subgraph "RepositoryScripts"
        SH["install_executorch.sh"]
        PY_REQ["install_requirements.py"]
    end

    subgraph "ExternalResources"
        PYT["PyTorchWheelOrNightly"]
        SUB["GitSubmodules"]
        PIN[".ci/docker/ci_commit_pins/pytorch.txt"]
    end

    ENV -->|"Invokes"| SH
    SH -->|"Executes"| PY_REQ
    PY_REQ -->|"ReadsPin"| PIN
    PY_REQ -->|"PipInstall"| PYT
    PY_REQ -->|"InstallsLocal"| SUB
    SH -->|"BuildsPackage"| PKG["ExecutorchPythonPackage"]
```
Sources: [install_requirements.py:71-130](), [docs/source/using-executorch-building-from-source.md:73-104]()

---

## Basic Workflow: Export and Run

ExecuTorch models follow a multi-stage compilation flow: eager PyTorch model $\rightarrow$ `torch.export` $\rightarrow$ Edge Dialect (`to_edge`) $\rightarrow$ Backend Lowering (`to_backend`) $\rightarrow$ ExecuTorch Program (`to_executorch`) $\rightarrow$ serialization to a `.pte` file [docs/source/getting-started.md:2-5](), [docs/source/getting-started.md:91-110]().

### Exporting a Model to `.pte`
The following example demonstrates exporting a torchvision model using the XNNPACK backend partitioner [docs/source/getting-started.md:93-110]():

```python
import torch
import torchvision.models as models
from torchvision.models.mobilenetv2 import MobileNet_V2_Weights
from executorch.backends.xnnpack.partition.xnnpack_partitioner import XnnpackPartitioner
from executorch.exir import to_edge_transform_and_lower

model = models.mobilenetv2.mobilenet_v2(weights=MobileNet_V2_Weights.DEFAULT).eval()
sample_inputs = (torch.randn(1, 3, 224, 224), )

et_program = to_edge_transform_and_lower(
    torch.export.export(model, sample_inputs),
    partitioner=[XnnpackPartitioner()]
).to_executorch()

with open("model.pte", "wb") as f:
    f.write(et_program.buffer)
```

### Running the Exported Artifact
Once generated, the `.pte` file can be executed via the Python runtime API or loaded into a C++ runner application [docs/source/getting-started.md:2-6]().

**Python Runtime Execution:**
```python
from executorch.runtime import Runtime

runtime = Runtime.get()
program = runtime.load_program("model.pte")
method = program.load_method("forward")

outputs = method.execute(sample_inputs)
```

Title: Model Export and Execution Pipeline
```mermaid
graph LR
    subgraph "ModelPreparation"
        M1["torch.nn.Module"]
        PART["XnnpackPartitioner"]
    end

    subgraph "EXIRCumCompilationPipeline"
        EP["torch.export.ExportedProgram"]
        EDGE["exir.EdgeProgram"]
        PTE["exir.ExecutorchProgram"]
    end

    subgraph "RuntimeExecution"
        RT["executorch::runtime::Program"]
        METH["executorch::runtime::Method"]
    end

    M1 -->|"torch.export.export()"| EP
    EP -->|"to_edge_transform_and_lower()"| EDGE
    PART -.->|"Partitions"| EDGE
    EDGE -->|"to_executorch()"| PTE
    PTE -->|"Serialization"| FILE[".pte_file"]
    FILE -->|"Program::load()"| RT
    RT -->|"load_method()"| METH
    METH -->|"execute()"| OUT["EValueOutputs"]
```
Sources: [docs/source/getting-started.md:91-110](), [README.md:15-19]()

---

## Verification

To ensure that the installation and environment are properly configured, verify the toolchain by running model validation scripts included in the test infrastructure [docs/source/getting-started.md:121-126]().

```bash
python -m executorch.examples.xnnpack.aot_compiler --model_name="mv2" --delegate
```

Sources: [docs/source/using-executorch-building-from-source.md:121-126](), [.ci/scripts/test_model.sh:112-112]()

---

# Page: Export API and Recipe System

# Export API and Recipe System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/apple/coreml/recipes/coreml_recipe_provider.py](backends/apple/coreml/recipes/coreml_recipe_provider.py)
- [backends/apple/coreml/recipes/coreml_recipe_types.py](backends/apple/coreml/recipes/coreml_recipe_types.py)
- [backends/apple/coreml/test/test_coreml_recipes.py](backends/apple/coreml/test/test_coreml_recipes.py)
- [backends/nxp/recipes/nxp_recipe_provider.py](backends/nxp/recipes/nxp_recipe_provider.py)
- [backends/nxp/recipes/nxp_recipe_types.py](backends/nxp/recipes/nxp_recipe_types.py)
- [backends/nxp/tests/generic_tests/test_recipe_export.py](backends/nxp/tests/generic_tests/test_recipe_export.py)
- [backends/xnnpack/recipes/xnnpack_recipe_provider.py](backends/xnnpack/recipes/xnnpack_recipe_provider.py)
- [backends/xnnpack/recipes/xnnpack_recipe_types.py](backends/xnnpack/recipes/xnnpack_recipe_types.py)
- [backends/xnnpack/test/recipes/test_xnnpack_recipes.py](backends/xnnpack/test/recipes/test_xnnpack_recipes.py)
- [export/__init__.py](export/__init__.py)
- [export/export.py](export/export.py)
- [export/recipe.py](export/recipe.py)
- [export/stages.py](export/stages.py)
- [export/tests/test_export_recipe.py](export/tests/test_export_recipe.py)
- [export/tests/test_export_session.py](export/tests/test_export_session.py)
- [export/tests/test_export_stages.py](export/tests/test_export_stages.py)

</details>



The Export API and Recipe System provides a high-level, recipe-driven abstraction over the low-level ExecuTorch Intermediate Representation (EXIR) compilation pipeline. It streamlines the translation of PyTorch models (`nn.Module`, `GraphModule`, or `ExportedProgram`) into deployable ExecuTorch `.pte` binaries by encapsulating graph capture, transformation, quantization, hardware lowering, and emission into a modular stage pipeline.

Sources: [export/export.py:1-107](), [export/stages.py:1-70](), [export/recipe.py:1-38]()

---

## 1. High-Level `export()` API and `ExportSession`

The primary entry point for high-level model export is the `export()` function defined in `export/export.py`. It instantiates an `ExportSession` object and immediately triggers its pipeline execution.

### Key Functions and Classes

*   `export(...)`: A convenience function defined at [export/export.py:44-106]() that accepts a model, example inputs, an optional `ExportRecipe`, dynamic shapes, and artifact directories, returning a fully processed `ExportSession`.
*   `ExportSession`: Manages the overall state and stage execution lifecycle during model export [export/export.py:112-172](). It handles input verification, stage registration, intermediate artifact retention or release (`release_intermediate_artifacts`), and re-exporting.

```python
from executorch.export import export, ExportRecipe
import torch

model = MyModel()
session = export(
    model=model,
    example_inputs=[(torch.randn(1, 3, 224, 224),)],
    export_recipe=ExportRecipe.get_recipe("xnnpack_fp32")
)
```

Sources: [export/export.py:44-172]()

---

## 2. Stage Pipeline Architecture

The execution inside `ExportSession` is structured as a directed sequence of pipeline stages defined in `export/stages.py`. Each stage processes a `PipelineArtifact` containing intermediate data and contextual metadata.

### Core Stage Components

*   `PipelineArtifact`: Encapsulates model data (`data: Any`) and dictionary-based execution context (`context: Dict[str, Any]`) passed between stages [export/stages.py:52-69]().
*   `Stage`: Abstract base class defining the stage lifecycle interface, including `stage_type`, `valid_predecessor_stages`, `can_start_pipeline`, and `run(artifact)` [export/stages.py:71-140]().

### Concrete Stage Implementations

| Stage Class | Stage Type | Description | File Reference |
| :--- | :--- | :--- | :--- |
| `TorchExportStage` | `StageType.TORCH_EXPORT` | Captures eager PyTorch modules via `torch.export.export()` into `ExportedProgram` objects. | [export/stages.py:142-203]() |
| `QuantizeStage` | `StageType.QUANTIZE` | Applies PT2E post-training quantization (PTQ) or quantization-aware training (QAT) via torchao (`prepare_pt2e`, `convert_pt2e`). | [export/stages.py:28-38]() |
| `EdgeTransformAndLowerStage` / `ToEdgeStage` | `StageType.TO_EDGE_TRANSFORM_AND_LOWER` | Lowers and transforms the program into the Edge dialect (`EdgeProgramManager`). | [export/stages.py:26-28]() |
| `ExecutorchStage` | `StageType.TO_EXECUTORCH` | Performs final lowering, memory planning, out-variant assignment, and converts the program into an `ExecutorchProgramManager`. | [export/stages.py:29]() |

### Pipeline Architecture Diagram

Title: Stage Pipeline Data Flow and Code Entities
```mermaid
graph TD
    subgraph "Execution_Control"
        A["export.export.export"] --> B["export.export.ExportSession"]
    end

    subgraph "Pipeline_Stages"
        B --> C["export.stages.TorchExportStage"]
        C --> D["export.stages.QuantizeStage"]
        D --> E["export.stages.EdgeTransformAndLowerStage"]
        E --> F["export.stages.ExecutorchStage"]
    end

    subgraph "Artifact_Management"
        C -.->|"PipelineArtifact"| D
        D -.->|"PipelineArtifact"| E
        E -.->|"PipelineArtifact"| F
    end

    style A stroke-width:2px
    style B stroke-width:2px
    style F stroke-width:2px
```

Sources: [export/export.py:44-106](), [export/stages.py:52-203]()

---

## 3. Recipe System and Configuration Data Structures

Recipes in `export/recipe.py` encapsulate complete compilation strategies, bundling configuration options for quantization, edge transformation, lowering, and backend execution.

### Key Recipe Classes

*   `ExportRecipe`: The top-level configuration container holding optional `QuantizationRecipe`, `LoweringRecipe`, and backend-specific configurations [export/recipe.py:118-178]() (e.g., `ExecutorchBackendConfig`).
*   `QuantizationRecipe`: Configures quantization behavior, supporting `torchao` quantizers, `AOQuantizationConfig` lists, calibration input functions, pre/post-prepare passes, and train functions for QAT [export/recipe.py:133-178]().
*   `LoweringRecipe`: Configures edge compilation parameters (`EdgeCompileConfig`) and backend partitioners (`Partitioner`) [export/recipe.py:144-154]().
*   `AOQuantizationConfig`: Pairs an `AOBaseConfig` with an optional layer-filtering function `filter_fn` [export/recipe.py:119-130]().

Sources: [export/recipe.py:118-178]()

---

## 4. Backend Recipe Providers and Registration

Backends extend the recipe framework by implementing `BackendRecipeProvider` and defining custom `RecipeType` enums. This allows backends like XNNPACK and CoreML to expose standardized presets (e.g., FP32, INT8 static/dynamic quantization, int4 weight-only quantization).

### Recipe Resolution Flow

When a user calls `ExportRecipe.get_recipe(recipe_type, **kwargs)`, the global `recipe_registry` queries registered backend providers to instantiate the corresponding `ExportRecipe`.

### Backend Integration Diagram

Title: Backend Recipe Provider Mapping to Code Entities
```mermaid
graph LR
    subgraph "User_API"
        A["export.recipe.ExportRecipe.get_recipe"] --> B["export.recipe_registry.recipe_registry"]
    end

    subgraph "Backend_Providers"
        B --> C["backends.xnnpack.recipes.xnnpack_recipe_provider.XNNPACKRecipeProvider"]
        B --> D["backends.apple.coreml.recipes.coreml_recipe_provider.CoreMLRecipeProvider"]
    end

    subgraph "Output_Recipes"
        C --> E["export.recipe.ExportRecipe"]
        D --> E
    end

    style A stroke-width:2px
    style B stroke-width:2px
    style E stroke-width:2px
```

Sources: [backends/xnnpack/recipes/xnnpack_recipe_provider.py:40-141](), [backends/apple/coreml/recipes/coreml_recipe_provider.py:34-112](), [export/recipe.py:87-102]()

---

# Page: Build System and Infrastructure

# Build System and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bandit.yaml](.bandit.yaml)
- [.ci/scripts/test-native.sh](.ci/scripts/test-native.sh)
- [.ci/scripts/test_native_llm_runner.py](.ci/scripts/test_native_llm_runner.py)
- [.ci/scripts/tests/test_torch_cpu_library_cmake.py](.ci/scripts/tests/test_torch_cpu_library_cmake.py)
- [.ci/scripts/wheel/test_clean_install.py](.ci/scripts/wheel/test_clean_install.py)
- [.ci/scripts/wheel/test_cpp_sdk.py](.ci/scripts/wheel/test_cpp_sdk.py)
- [.ci/scripts/wheel/test_cuda_linux.py](.ci/scripts/wheel/test_cuda_linux.py)
- [.ci/scripts/wheel/test_shared_libraries.py](.ci/scripts/wheel/test_shared_libraries.py)
- [.github/workflows/test-native.yml](.github/workflows/test-native.yml)
- [.lintrunner.toml](.lintrunner.toml)
- [.mypy.ini](.mypy.ini)
- [CMakeLists.txt](CMakeLists.txt)
- [backends/native/README.md](backends/native/README.md)
- [backends/native/examples/CMakeLists.txt](backends/native/examples/CMakeLists.txt)
- [backends/native/examples/hf_llm/runtime/CMakeLists.txt](backends/native/examples/hf_llm/runtime/CMakeLists.txt)
- [backends/native/examples/vision/BUCK](backends/native/examples/vision/BUCK)
- [backends/native/examples/vision/CMakeLists.txt](backends/native/examples/vision/CMakeLists.txt)
- [backends/native/examples/vision/ClassificationRunner.cpp](backends/native/examples/vision/ClassificationRunner.cpp)
- [backends/native/examples/vision/ClassificationRunner.h](backends/native/examples/vision/ClassificationRunner.h)
- [backends/native/examples/vision/run_classification.cpp](backends/native/examples/vision/run_classification.cpp)
- [backends/native/examples/vision/run_classification_cpu.cpp](backends/native/examples/vision/run_classification_cpu.cpp)
- [backends/native/examples/vision/run_classification_ggml_cpu.cpp](backends/native/examples/vision/run_classification_ggml_cpu.cpp)
- [backends/qualcomm/CMakeLists.txt](backends/qualcomm/CMakeLists.txt)
- [codegen/tools/CMakeLists.txt](codegen/tools/CMakeLists.txt)
- [codegen/tools/selective_build.cpp](codegen/tools/selective_build.cpp)
- [codegen/tools/selective_build.pyi](codegen/tools/selective_build.pyi)
- [docs/source/using-executorch-cpp.md](docs/source/using-executorch-cpp.md)
- [examples/qualcomm/oss_scripts/mobilevit_v2.py](examples/qualcomm/oss_scripts/mobilevit_v2.py)
- [examples/qualcomm/scripts/mobilebert_fine_tune.py](examples/qualcomm/scripts/mobilebert_fine_tune.py)
- [extension/llm/custom_ops/CMakeLists.txt](extension/llm/custom_ops/CMakeLists.txt)
- [extension/llm/runner/CMakeLists.txt](extension/llm/runner/CMakeLists.txt)
- [extension/training/CMakeLists.txt](extension/training/CMakeLists.txt)
- [install_executorch.py](install_executorch.py)
- [profiler/parse_profiler_results.py](profiler/parse_profiler_results.py)
- [profiler/profiler_results_cli.py](profiler/profiler_results_cli.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-lintrunner.txt](requirements-lintrunner.txt)
- [setup.py](setup.py)
- [tools/cmake/Codegen.cmake](tools/cmake/Codegen.cmake)
- [tools/cmake/Utils.cmake](tools/cmake/Utils.cmake)
- [tools/cmake/executorch-config.cmake](tools/cmake/executorch-config.cmake)
- [tools/cmake/executorch-wheel-config.cmake](tools/cmake/executorch-wheel-config.cmake)
- [tools/cmake/preset/default.cmake](tools/cmake/preset/default.cmake)
- [tools/cmake/preset/pybind.cmake](tools/cmake/preset/pybind.cmake)
- [util/python_profiler.py](util/python_profiler.py)

</details>



## Purpose and Scope

This document describes the CMake-based build system for ExecuTorch, covering the configuration, compilation, and installation of core runtime libraries, kernel libraries, backend delegates, extensions, and Python bindings. The build system orchestrates schema generation, selective builds for binary size optimization, and manages dependencies across multiple third-party libraries.

For detailed information on specific subsystems, see the following child pages:
- **[CMake Configuration and Targets](#2.1)**: Deep dive into the root `CMakeLists.txt` structure, build flags, and library targets.
- **[Kernel Libraries and Selective Build](#2.2)**: Details on portable/optimized kernels and the operator filtering system.
- **[Schema Generation and FlatBuffers](#2.3)**: Documentation of the FlatBuffers compilation pipeline and program schema.
- **[Python Bindings and Dependencies](#2.4)**: Explanation of `pybind11` integration and PyTorch dependency management.
- **[Buck2 and Shim Build Layer](#2.5)**: Documentation of Buck2 integration, shim macros, and parallel build targets.

---

## CMake Build System Architecture

### Root Build Orchestration

The ExecuTorch build system is anchored by `CMakeLists.txt` [CMakeLists.txt:1-221](), which orchestrates compilation of all components. The system requires CMake 3.24+ and defaults to C++17 [CMakeLists.txt:48-131](). It supports cross-compilation for various processors including Hexagon [CMakeLists.txt:89-96](). The build utilizes `ccache` when available to speed up compilation cycles [tools/cmake/Utils.cmake:23-46]().

Title: ExecuTorch Build Orchestration
```mermaid
graph TB
    subgraph "Root Build Logic"
        "CMakeLists.txt"[CMakeLists.txt]
        "version.txt"[version.txt]
        "Codegen.cmake"[Codegen.cmake]
        "Utils.cmake"[Utils.cmake]
    end
    
    subgraph "Core Targets"
        "executorch_core"[executorch_core]
        "executorch"[executorch]
        "program_schema"[program_schema]
    end
    
    subgraph "Kernel & Backend Targets"
        "portable_ops_lib"[portable_ops_lib]
        "optimized_native_cpu_ops_lib"[optimized_native_cpu_ops_lib]
        "xnnpack_backend"[xnnpack_backend]
        "qnn_executorch_backend"[qnn_executorch_backend]
    end
    
    subgraph "Python Integration"
        "setup.py"[setup.py]
        "_portable_lib"[portable_lib.so]
    end
    
    "CMakeLists.txt" --> "version.txt"
    "CMakeLists.txt" --> "Codegen.cmake"
    "CMakeLists.txt" --> "Utils.cmake"
    
    "CMakeLists.txt" --> "executorch_core"
    "executorch_core" --> "executorch"
    "program_schema" --> "executorch"
    
    "CMakeLists.txt" --> "portable_ops_lib"
    "CMakeLists.txt" --> "xnnpack_backend"
    
    "setup.py" -- "invokes" --> "CMakeLists.txt"
    "executorch" --> "_portable_lib"
```
**Sources:** [CMakeLists.txt:48-131](), [CMakeLists.txt:104-107](), [tools/cmake/Codegen.cmake:1-13]()

### Version Management
Version information is read from `version.txt` [CMakeLists.txt:54-55]() and parsed to extract major, minor, and patch components [CMakeLists.txt:58-64](). A header file is generated from `runtime/core/version.h.in` [CMakeLists.txt:104-107](). For Python packaging, `setup.py` reads the same file to maintain a single source of truth [setup.py:50-80]().

**Sources:** [CMakeLists.txt:54-107](), [setup.py:50-80]()

---

## Build Configuration System

### Configuration Presets and Options
Build options are defined in `tools/cmake/preset/default.cmake` [tools/cmake/preset/default.cmake:19-198]() using the `define_overridable_option()` macro. These options control features like logging, verification, and backend inclusion. Users can also utilize specialized presets like `pybind.cmake` for managing Python wheel distributions [tools/cmake/preset/pybind.cmake:1-139]().

**Key Build Options:**
| Option | Default | Purpose |
|--------|---------|---------|
| `EXECUTORCH_ENABLE_LOGGING` | Debug: ON | Enable `ET_LOG` macros [tools/cmake/preset/default.cmake:19-22]() |
| `EXECUTORCH_BUILD_XNNPACK` | OFF | Build XNNPACK backend [tools/cmake/preset/default.cmake:179-180]() |
| `EXECUTORCH_BUILD_PYBIND` | OFF | Build Python bindings [tools/cmake/preset/default.cmake:145-146]() |
| `EXECUTORCH_OPTIMIZE_SIZE` | OFF | Optimize for binary size (-Os) [tools/cmake/preset/default.cmake:59-61]() |
| `EXECUTORCH_BUILD_QNN` | OFF | Build Qualcomm QNN backend [tools/cmake/preset/default.cmake:148-149]() |

**Sources:** [tools/cmake/preset/default.cmake:19-198](), [tools/cmake/preset/pybind.cmake:1-139]()

---

## Core and Kernel Libraries

### Library Hierarchy
The build system produces a tiered set of libraries starting from a minimal runtime (`executorch_core`) to specialized operator libraries. It also includes support for LLM-specific kernels and extensions via `EXECUTORCH_BUILD_KERNELS_LLM` [tools/cmake/preset/default.cmake:75-76]() and `EXECUTORCH_BUILD_EXTENSION_LLM` [tools/cmake/preset/default.cmake:104-105]().

Title: Operator Library Dependencies
```mermaid
graph LR
    subgraph "Base Runtime"
        "executorch_core"[executorch_core]
    end
    
    subgraph "Kernels"
        "portable_kernels"[portable_kernels]
        "optimized_kernels"[optimized_kernels]
        "quantized_kernels"[quantized_kernels]
    end
    
    subgraph "Registration"
        "portable_ops_lib"[portable_ops_lib]
        "optimized_ops_lib"[optimized_native_cpu_ops_lib]
    end
    
    "executorch_core" --> "portable_ops_lib"
    "portable_kernels" --> "portable_ops_lib"
    "optimized_kernels" --> "optimized_ops_lib"
    "portable_ops_lib" --> "optimized_ops_lib"
```
**Sources:** [tools/cmake/preset/default.cmake:158-163](), [tools/cmake/executorch-config.cmake:66-72]()

---

## Python and CI Infrastructure

### Python Packaging and Dependencies
`setup.py` manages the creation of the `executorch` wheel by invoking CMake [setup.py:81-85](). Dependency management is handled via `pyproject.toml` [pyproject.toml:1-14](), `install_requirements.py`, and `install_executorch.py` [install_executorch.py:175-180](). Tooling and linting conform to `.lintrunner.toml` standards [🕊️ .lintrunner.toml:1-110]().

### CI/CD Infrastructure
ExecuTorch uses a robust testing and continuous integration infrastructure spanning lint validation, wheel packaging, backend checks, and device farm testing [requirements-dev.txt:1-28](), [.lintrunner.toml:1-110]().

**Sources:** [setup.py:81-85](), [pyproject.toml:1-14](), [.lintrunner.toml:1-110]()

---

## Platform-Specific Infrastructure

### Apple and Mobile
Apple builds are supported through presets and environment configuration, integrating Metal, CoreML, and MLX backends on macOS and iOS systems [tools/cmake/preset/pybind.cmake:44-83]().

### Embedded Systems and Other Targets
The build system supports cross-compilation across multiple target platforms including Android, Zephyr RTOS, WebAssembly, and embedded microcontrollers using configurable toolchain files and CMake presets.

**Sources:** [tools/cmake/preset/pybind.cmake:44-139]()

---

# Page: CMake Configuration and Targets

# CMake Configuration and Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/test-native.sh](.ci/scripts/test-native.sh)
- [.ci/scripts/test_ios_ci.sh](.ci/scripts/test_ios_ci.sh)
- [.ci/scripts/test_native_llm_runner.py](.ci/scripts/test_native_llm_runner.py)
- [.ci/scripts/tests/test_torch_cpu_library_cmake.py](.ci/scripts/tests/test_torch_cpu_library_cmake.py)
- [.ci/scripts/wheel/test_cuda_linux.py](.ci/scripts/wheel/test_cuda_linux.py)
- [.github/workflows/apple.yml](.github/workflows/apple.yml)
- [.github/workflows/build-presets.yml](.github/workflows/build-presets.yml)
- [.github/workflows/test-native.yml](.github/workflows/test-native.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [Package.swift](Package.swift)
- [backends/apple/coreml/BUCK](backends/apple/coreml/BUCK)
- [backends/apple/coreml/CMakeLists.txt](backends/apple/coreml/CMakeLists.txt)
- [backends/apple/coreml/runtime/delegate/ETCoreMLModel.h](backends/apple/coreml/runtime/delegate/ETCoreMLModel.h)
- [backends/apple/coreml/runtime/delegate/ETCoreMLModel.mm](backends/apple/coreml/runtime/delegate/ETCoreMLModel.mm)
- [backends/apple/coreml/runtime/delegate/ETCoreMLModelCache.h](backends/apple/coreml/runtime/delegate/ETCoreMLModelCache.h)
- [backends/apple/coreml/runtime/delegate/ETCoreMLModelCache.mm](backends/apple/coreml/runtime/delegate/ETCoreMLModelCache.mm)
- [backends/apple/coreml/runtime/delegate/ETCoreMLModelManager.mm](backends/apple/coreml/runtime/delegate/ETCoreMLModelManager.mm)
- [backends/apple/coreml/runtime/test/ETCoreMLModelCacheTests.mm](backends/apple/coreml/runtime/test/ETCoreMLModelCacheTests.mm)
- [backends/apple/coreml/runtime/test/pixel_buffer_binding_test.mm](backends/apple/coreml/runtime/test/pixel_buffer_binding_test.mm)
- [backends/apple/coreml/runtime/workspace/executorchcoreml.xcodeproj/project.pbxproj](backends/apple/coreml/runtime/workspace/executorchcoreml.xcodeproj/project.pbxproj)
- [backends/apple/coreml/runtime/workspace/executorchcoreml.xcodeproj/xcshareddata/xcschemes/executorchcoreml_tests.xcscheme](backends/apple/coreml/runtime/workspace/executorchcoreml.xcodeproj/xcshareddata/xcschemes/executorchcoreml_tests.xcscheme)
- [backends/apple/coreml/targets.bzl](backends/apple/coreml/targets.bzl)
- [backends/native/README.md](backends/native/README.md)
- [backends/native/examples/CMakeLists.txt](backends/native/examples/CMakeLists.txt)
- [backends/native/examples/hf_llm/runtime/CMakeLists.txt](backends/native/examples/hf_llm/runtime/CMakeLists.txt)
- [backends/native/examples/vision/BUCK](backends/native/examples/vision/BUCK)
- [backends/native/examples/vision/CMakeLists.txt](backends/native/examples/vision/CMakeLists.txt)
- [backends/native/examples/vision/ClassificationRunner.cpp](backends/native/examples/vision/ClassificationRunner.cpp)
- [backends/native/examples/vision/ClassificationRunner.h](backends/native/examples/vision/ClassificationRunner.h)
- [backends/native/examples/vision/run_classification.cpp](backends/native/examples/vision/run_classification.cpp)
- [backends/native/examples/vision/run_classification_cpu.cpp](backends/native/examples/vision/run_classification_cpu.cpp)
- [backends/native/examples/vision/run_classification_ggml_cpu.cpp](backends/native/examples/vision/run_classification_ggml_cpu.cpp)
- [codegen/tools/CMakeLists.txt](codegen/tools/CMakeLists.txt)
- [codegen/tools/selective_build.cpp](codegen/tools/selective_build.cpp)
- [codegen/tools/selective_build.pyi](codegen/tools/selective_build.pyi)
- [docs/source/_static/img/swiftpm_xcode.mp4](docs/source/_static/img/swiftpm_xcode.mp4)
- [docs/source/_static/img/swiftpm_xcode.png](docs/source/_static/img/swiftpm_xcode.png)
- [docs/source/_static/img/swiftpm_xcode1.png](docs/source/_static/img/swiftpm_xcode1.png)
- [docs/source/_static/img/swiftpm_xcode2.png](docs/source/_static/img/swiftpm_xcode2.png)
- [docs/source/using-executorch-ios.md](docs/source/using-executorch-ios.md)
- [examples/apple/coreml/executor_runner/coreml_executor_runner.xcodeproj/project.pbxproj](examples/apple/coreml/executor_runner/coreml_executor_runner.xcodeproj/project.pbxproj)
- [extension/llm/apple/CMakeLists.txt](extension/llm/apple/CMakeLists.txt)
- [extension/llm/custom_ops/CMakeLists.txt](extension/llm/custom_ops/CMakeLists.txt)
- [extension/llm/runner/CMakeLists.txt](extension/llm/runner/CMakeLists.txt)
- [extension/training/CMakeLists.txt](extension/training/CMakeLists.txt)
- [scripts/build_apple_frameworks.sh](scripts/build_apple_frameworks.sh)
- [scripts/build_apple_llm_demo.sh](scripts/build_apple_llm_demo.sh)
- [scripts/test_ios.sh](scripts/test_ios.sh)
- [tools/cmake/Codegen.cmake](tools/cmake/Codegen.cmake)
- [tools/cmake/Utils.cmake](tools/cmake/Utils.cmake)
- [tools/cmake/executorch-config.cmake](tools/cmake/executorch-config.cmake)
- [tools/cmake/preset/README.md](tools/cmake/preset/README.md)
- [tools/cmake/preset/apple_common.cmake](tools/cmake/preset/apple_common.cmake)
- [tools/cmake/preset/default.cmake](tools/cmake/preset/default.cmake)
- [tools/cmake/preset/linux.cmake](tools/cmake/preset/linux.cmake)
- [tools/cmake/preset/llm.cmake](tools/cmake/preset/llm.cmake)
- [tools/cmake/preset/macos.cmake](tools/cmake/preset/macos.cmake)
- [tools/cmake/preset/windows.cmake](tools/cmake/preset/windows.cmake)

</details>



## Purpose and Scope

This document details the ExecuTorch CMake build system infrastructure, covering the root `CMakeLists.txt` architecture, overridable build options (`EXECUTORCH_*` flags), configuration presets (`CMakePresets.json` and files under `tools/cmake/preset/`), core library targets, `Utils.cmake` and `Codegen.cmake` helpers, package export logic (`executorch-config.cmake`), and installation rules.

For information on kernel implementations and selective build pipelines, see **Kernel Libraries and Selective Build**. For FlatBuffers schema compilation, see **Schema Generation and FlatBuffers**. For Python packaging and bindings, see **Python Bindings and Dependencies**.

---

## Root `CMakeLists.txt` Structure and Version Management

The root `CMakeLists.txt` orchestrates the entire native build pipeline, setting up CMake minimum requirements, parsing version data, configuring compiler standards, and loading build presets.

### Initialization and Version Parsing

The build system requires CMake version 3.24 or higher [CMakeLists.txt:48](). It reads the single source of truth version string from `version.txt` [CMakeLists.txt:53-55](), extracts the major, minor, and patch numbers using regex matching [CMakeLists.txt:57-63](), and initializes the project via `project(executorch)` [CMakeLists.txt:78-80](). It also generates `version.h` from `runtime/core/version.h.in` using `configure_file` [CMakeLists.txt:104-107]().

Title: Build System Initialization Flow
```mermaid
graph TB
    VersionFile["version.txt"] --> ParseVersion["Regex Match ET_VERSION_* CMakeLists.txt:57-63"]
    ParseVersion --> ProjInit["project(executorch) CMakeLists.txt:78-80"]
    ProjInit --> GenHeader["configure_file(version.h.in) CMakeLists.txt:104-107"]
    GenHeader --> LoadPresets["include(preset.cmake) CMakeLists.txt:109"]
    LoadPresets --> LoadCodegen["include(Codegen.cmake) CMakeLists.txt:110"]
    LoadPresets --> LoadUtils["include(Utils.cmake) CMakeLists.txt:111"]
```
**Sources:** [CMakeLists.txt:48-114]()

### Compiler Standard and Sanitizer Support

The build system sets the C++ standard to C++20 on Windows (to support vendored `c10` headers requiring features like `std::bit_width`), while defaulting to C++17 on other toolchains [CMakeLists.txt:116-129](). When `EXECUTORCH_USE_SANITIZER` is enabled, AddressSanitizer and UndefinedBehaviorSanitizer flags (`-fsanitize=address,undefined`) are appended to C, CXX, and linker flags [CMakeLists.txt:142-167]().

**Sources:** [CMakeLists.txt:116-168]()

---

## Build Options and Configuration Flags (`EXECUTORCH_*`)

Configurable options are declared using `define_overridable_option` [tools/cmake/preset/default.cmake:19-198](). These flags control compilation features, kernel libraries, extensions, and backend integrations.

### Major Option Categories

Title: ExecuTorch Build Option Architecture
```mermaid
graph LR
    RootOptions["define_overridable_option tools/cmake/preset/default.cmake:19-198"]
    
    RootOptions --> CoreOpts["Core & Runtime<br/>EXECUTORCH_ENABLE_LOGGING:19-22<br/>EXECUTORCH_ENABLE_PROGRAM_VERIFICATION:49-51<br/>EXECUTORCH_PAL_DEFAULT:36-39"]
    RootOptions --> BackendOpts["Backends<br/>EXECUTORCH_BUILD_XNNPACK:179-180<br/>EXECUTORCH_BUILD_VULKAN:183-184<br/>EXECUTORCH_BUILD_QNN:148-149<br/>EXECUTORCH_BUILD_COREML:24-25"]
    RootOptions --> KernelOpts["Kernels<br/>EXECUTORCH_BUILD_KERNELS_LLM:75-76<br/>EXECUTORCH_BUILD_KERNELS_OPTIMIZED:158-159<br/>EXECUTORCH_BUILD_KERNELS_QUANTIZED:160-162"]
    RootOptions --> ExtOpts["Extensions<br/>EXECUTORCH_BUILD_EXTENSION_LLM_RUNNER:114-116<br/>EXECUTORCH_BUILD_EXTENSION_MODULE:118-120<br/>EXECUTORCH_BUILD_PYBIND:145-146"]
```
**Sources:** [tools/cmake/preset/default.cmake:19-198]()

---

## CMake Presets and Platform Toolchains

ExecuTorch provides a comprehensive `CMakePresets.json` file along with preset configuration snippets under `tools/cmake/preset/` to simplify cross-compilation across hosts and targets.

### Key Presets

| Preset Name | Target Platform / Purpose | Cache Variables / Toolchain |
| :--- | :--- | :--- |
| `common` | Hidden base preset | Sets binaryDir to `${sourceDir}/cmake-out` [CMakePresets.json:5-8] |
| `android-arm64-v8a` | Android ARM64 | Uses `tools/cmake/preset/android.cmake`, `ANDROID_ABI=arm64-v8a` [CMakePresets.json:10-23] |
| `macos` | macOS Native | Uses `ios.toolchain.cmake`, `PLATFORM=MAC_ARM64` [CMakePresets.json:40-56] |
| `ios` / `ios-simulator` | iOS Devices & Simulators | Uses `ios.toolchain.cmake`, `PLATFORM=OS64` or `SIMULATORARM64` [CMakePresets.json:58-92] |
| `pybind` | Python Bindings Wheel Build | Uses `tools/cmake/preset/pybind.cmake` [CMakePresets.json:130-142] |
| `llm` | LLM Runtime Libraries | Uses `tools/cmake/preset/llm.cmake` [CMakePresets.json:144-158] |

**Sources:** [CMakePresets.json:1-158](), [.github/workflows/build-presets.yml:25]()

---

## Core Library Targets and `Utils.cmake` Helpers

The build system defines a modular set of static and shared library targets, supported by helper macros located in `tools/cmake/Utils.cmake`.

### Core Targets

*   `executorch_core`: The minimal runtime library containing core data structures, allocators, and tensor classes, linked against the configured PAL implementation (`EXECUTORCH_PAL_DEFAULT`, defaulting to `posix`) [tools/cmake/preset/default.cmake:36-39]().
*   `executorch`: Extends core runtime with primitive operator dispatch.
*   `executorch-shared`: Shared library target combining core runtime components for dynamic linking [executorch-config.cmake:66-68]().

### `Utils.cmake` Helper Functions

`tools/cmake/Utils.cmake` provides robust link-time and caching utilities:
*   `executorch_try_enabling_ccache()`: Locates `ccache` and configures compiler launchers `CMAKE_CXX_COMPILER_LAUNCHER` and `CMAKE_C_COMPILER_LAUNCHER` [tools/cmake/Utils.cmake:23-46]().
*   `executorch_target_whole_archive(target_name archive_target)`: Bundles a static archive's entire contents into a target using platform-specific mechanisms (`-force_load` on Apple [tools/cmake/Utils.cmake:111-115](), `/WHOLEARCHIVE` on MSVC [tools/cmake/Utils.cmake:130-134](), or `--push-state,--whole-archive` on ELF linkers [tools/cmake/Utils.cmake:135-141]()).

Title: Whole Archive Linking Flow
```mermaid
graph TB
    Target["executorch_target_whole_archive Utils.cmake:93-147"] --> CheckOS{"Host OS?"}
    CheckOS -->|Apple| MachO["target_link_options PRIVATE -force_load Utils.cmake:111-115"]
    CheckOS -->|MSVC| Windows["target_link_options PRIVATE /WHOLEARCHIVE Utils.cmake:130-134"]
    CheckOS -->|Linux/ELF| ELF["target_link_options PRIVATE --whole-archive Utils.cmake:135-141"]
    MachO --> LinkLib["target_link_libraries PRIVATE archive_target Utils.cmake:146"]
    Windows --> LinkLib
    ELF --> LinkLib
```
**Sources:** [tools/cmake/Utils.cmake:23-147]()

---

## Code Generation and Selective Build Helpers (`Codegen.cmake`)

`tools/cmake/Codegen.cmake` implements CMake functions that invoke Python codegen scripts for selective operator builds and custom operator registration.

### Key Codegen Functions

*   `gen_selected_ops()`: Parses schema YAML files and model inputs by invoking `python3 -m codegen.tools.gen_oplist` to produce `selected_operators.yaml` [tools/cmake/Codegen.cmake:15-96]().
*   `gen_selected_max_kernel_num()`: Computes the right-sized `MAX_KERNEL_NUM` header `selected_max_kernel_num.h` from oplist YAMLs to optimize operator registry footprint [tools/cmake/Codegen.cmake:108-152]().
*   `gen_selected_prim_ops_lib()`: Generates selective primitive operator registration libraries [tools/cmake/Codegen.cmake:157-189]().

Title: Code Generation & Selective Build Pipeline
```mermaid
graph TB
    SchemaYAML["OPS_SCHEMA_YAML Codegen.cmake:16"] --> GenOps["gen_selected_ops() Codegen.cmake:15-96"]
    ModelFile["OPS_FROM_MODEL Codegen.cmake:17"] --> GenOps
    GenOps --> OplistYAML["selected_operators.yaml Codegen.cmake:40"]
    OplistYAML --> GenMaxKernel["gen_selected_max_kernel_num() Codegen.cmake:108-152"]
    GenMaxKernel --> HeaderOut["selected_max_kernel_num.h Codegen.cmake:125-127"]
```
**Sources:** [tools/cmake/Codegen.cmake:15-189]()

---

## Package Configuration (`executorch-config.cmake`) and Installation Rules

Downstream consumers integrate ExecuTorch via standard `find_package(executorch REQUIRED)` calls [executorch-config.cmake:8-11]().

### `executorch-config.cmake` Mechanics

The configuration file `tools/cmake/executorch-config.cmake` defines package variables and imports target exports:
*   Defines `EXECUTORCH_FOUND`, `EXECUTORCH_INCLUDE_DIRS`, and `EXECUTORCH_LIBRARIES` [executorch-config.cmake:16-21]().
*   Includes `ExecuTorchTargets.cmake` published during installation [executorch-config.cmake:39]().
*   Iterates through required core libraries (`executorch`, `executorch_core`, `portable_kernels`) or `executorch-shared` [executorch-config.cmake:66-72]() and resolves optional components (such as backends, runners, and custom ops) [executorch-config.cmake:98-143]().

Title: Package Resolution Architecture
```mermaid
graph LR
    subgraph "Natural Language Space"
        Consumer["Consumer Application"]
        Config["ExecuTorch Package Config"]
    end

    subgraph "Code Entity Space"
        FindPkg["find_package(executorch REQUIRED) executorch-config.cmake:11"]
        Targets["ExecuTorchTargets.cmake executorch-config.cmake:39"]
        Libs["EXECUTORCH_LIBRARIES executorch-config.cmake:68,71"]
    end

    Consumer -.-> FindPkg
    FindPkg -.-> Config
    Config -.-> Targets
    Targets -.-> Libs
```
**Sources:** [tools/cmake/executorch-config.cmake:1-153]()

### Installation Rules

Libraries, archives, and public headers are exported and installed according to GNU install directories:
*   Targets are exported to the `ExecuTorchTargets` export set [extension/llm/runner/CMakeLists.txt:93-96]().
*   Header files are installed under `${CMAKE_INSTALL_INCLUDEDIR}/executorch/` [extension/llm/runner/CMakeLists.txt:101-106]().

**Sources:** [extension/llm/runner/CMakeLists.txt:93-106]()

---

# Page: Kernel Libraries and Selective Build

# Kernel Libraries and Selective Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/tests/test_is_aten_target.py](.ci/scripts/tests/test_is_aten_target.py)
- [.ci/scripts/unittest-buck2.sh](.ci/scripts/unittest-buck2.sh)
- [backends/cortex_m/test/ops/test_conv.py](backends/cortex_m/test/ops/test_conv.py)
- [codegen/api/__init__.py](codegen/api/__init__.py)
- [codegen/api/custom_ops.py](codegen/api/custom_ops.py)
- [codegen/api/et_cpp.py](codegen/api/et_cpp.py)
- [codegen/api/types/__init__.py](codegen/api/types/__init__.py)
- [codegen/api/types/signatures.py](codegen/api/types/signatures.py)
- [codegen/api/types/types.py](codegen/api/types/types.py)
- [codegen/api/unboxing.py](codegen/api/unboxing.py)
- [codegen/gen.py](codegen/gen.py)
- [codegen/model.py](codegen/model.py)
- [codegen/parse.py](codegen/parse.py)
- [codegen/targets.bzl](codegen/targets.bzl)
- [codegen/templates/RegisterCodegenUnboxedKernels.cpp](codegen/templates/RegisterCodegenUnboxedKernels.cpp)
- [codegen/templates/RegisterKernels.cpp](codegen/templates/RegisterKernels.cpp)
- [codegen/test/targets.bzl](codegen/test/targets.bzl)
- [codegen/test/test_executorch_custom_ops.py](codegen/test/test_executorch_custom_ops.py)
- [codegen/test/test_executorch_gen.py](codegen/test/test_executorch_gen.py)
- [codegen/test/test_executorch_signatures.py](codegen/test/test_executorch_signatures.py)
- [codegen/test/test_executorch_types.py](codegen/test/test_executorch_types.py)
- [codegen/test/test_executorch_unboxing.py](codegen/test/test_executorch_unboxing.py)
- [codegen/test/test_selective_build.py](codegen/test/test_selective_build.py)
- [codegen/tools/combine_prim_ops_headers.py](codegen/tools/combine_prim_ops_headers.py)
- [codegen/tools/gen_all_oplist.py](codegen/tools/gen_all_oplist.py)
- [codegen/tools/gen_oplist.py](codegen/tools/gen_oplist.py)
- [codegen/tools/gen_selected_prim_ops.py](codegen/tools/gen_selected_prim_ops.py)
- [codegen/tools/targets.bzl](codegen/tools/targets.bzl)
- [codegen/tools/test/test_gen_oplist.py](codegen/tools/test/test_gen_oplist.py)
- [codegen/tools/test/test_gen_selected_prim_ops.py](codegen/tools/test/test_gen_selected_prim_ops.py)
- [configurations/CMakeLists.txt](configurations/CMakeLists.txt)
- [devtools/bundled_program/bundled_program.cpp](devtools/bundled_program/bundled_program.cpp)
- [devtools/bundled_program/bundled_program.h](devtools/bundled_program/bundled_program.h)
- [examples/arm/example_modules/prim_ops.py](examples/arm/example_modules/prim_ops.py)
- [examples/portable/custom_ops/custom_ops_2_out.cpp](examples/portable/custom_ops/custom_ops_2_out.cpp)
- [examples/selective_build/targets.bzl](examples/selective_build/targets.bzl)
- [kernels/aten/functions.yaml](kernels/aten/functions.yaml)
- [kernels/optimized/CMakeLists.txt](kernels/optimized/CMakeLists.txt)
- [kernels/optimized/cpu/fft_utils.h](kernels/optimized/cpu/fft_utils.h)
- [kernels/optimized/cpu/op_fft_c2r.cpp](kernels/optimized/cpu/op_fft_c2r.cpp)
- [kernels/optimized/cpu/op_fft_r2c.cpp](kernels/optimized/cpu/op_fft_r2c.cpp)
- [kernels/optimized/cpu/op_gelu.cpp](kernels/optimized/cpu/op_gelu.cpp)
- [kernels/optimized/cpu/op_linear.cpp](kernels/optimized/cpu/op_linear.cpp)
- [kernels/optimized/cpu/op_log_softmax.cpp](kernels/optimized/cpu/op_log_softmax.cpp)
- [kernels/optimized/cpu/op_native_layer_norm.cpp](kernels/optimized/cpu/op_native_layer_norm.cpp)
- [kernels/optimized/cpu/op_where.cpp](kernels/optimized/cpu/op_where.cpp)
- [kernels/optimized/cpu/targets.bzl](kernels/optimized/cpu/targets.bzl)
- [kernels/optimized/optimized.yaml](kernels/optimized/optimized.yaml)
- [kernels/optimized/test/supported_features_def.yaml](kernels/optimized/test/supported_features_def.yaml)
- [kernels/optimized/test/targets.bzl](kernels/optimized/test/targets.bzl)
- [kernels/optimized/utils/math_utils.h](kernels/optimized/utils/math_utils.h)
- [kernels/portable/CMakeLists.txt](kernels/portable/CMakeLists.txt)
- [kernels/portable/cpu/op_amax.cpp](kernels/portable/cpu/op_amax.cpp)
- [kernels/portable/cpu/op_amin.cpp](kernels/portable/cpu/op_amin.cpp)
- [kernels/portable/cpu/op_any.cpp](kernels/portable/cpu/op_any.cpp)
- [kernels/portable/cpu/op_arange.cpp](kernels/portable/cpu/op_arange.cpp)
- [kernels/portable/cpu/op_argmax.cpp](kernels/portable/cpu/op_argmax.cpp)
- [kernels/portable/cpu/op_argmin.cpp](kernels/portable/cpu/op_argmin.cpp)
- [kernels/portable/cpu/op_as_strided_copy.cpp](kernels/portable/cpu/op_as_strided_copy.cpp)
- [kernels/portable/cpu/op_avg_pool1d.cpp](kernels/portable/cpu/op_avg_pool1d.cpp)
- [kernels/portable/cpu/op_convolution.cpp](kernels/portable/cpu/op_convolution.cpp)
- [kernels/portable/cpu/op_glu.cpp](kernels/portable/cpu/op_glu.cpp)
- [kernels/portable/cpu/op_log_softmax.cpp](kernels/portable/cpu/op_log_softmax.cpp)
- [kernels/portable/cpu/op_mean.cpp](kernels/portable/cpu/op_mean.cpp)
- [kernels/portable/cpu/op_native_dropout.cpp](kernels/portable/cpu/op_native_dropout.cpp)
- [kernels/portable/cpu/op_native_group_norm.cpp](kernels/portable/cpu/op_native_group_norm.cpp)
- [kernels/portable/cpu/op_native_layer_norm.cpp](kernels/portable/cpu/op_native_layer_norm.cpp)
- [kernels/portable/cpu/op_softmax.cpp](kernels/portable/cpu/op_softmax.cpp)
- [kernels/portable/cpu/op_sum.cpp](kernels/portable/cpu/op_sum.cpp)
- [kernels/portable/cpu/op_var.cpp](kernels/portable/cpu/op_var.cpp)
- [kernels/portable/cpu/targets.bzl](kernels/portable/cpu/targets.bzl)
- [kernels/portable/cpu/util/CMakeLists.txt](kernels/portable/cpu/util/CMakeLists.txt)
- [kernels/portable/cpu/util/broadcast_indexes_range.h](kernels/portable/cpu/util/broadcast_indexes_range.h)
- [kernels/portable/cpu/util/broadcast_util.h](kernels/portable/cpu/util/broadcast_util.h)
- [kernels/portable/cpu/util/delinearize_index.cpp](kernels/portable/cpu/util/delinearize_index.cpp)
- [kernels/portable/cpu/util/delinearize_index.h](kernels/portable/cpu/util/delinearize_index.h)
- [kernels/portable/cpu/util/elementwise_util.h](kernels/portable/cpu/util/elementwise_util.h)
- [kernels/portable/cpu/util/kernel_ops_util.cpp](kernels/portable/cpu/util/kernel_ops_util.cpp)
- [kernels/portable/cpu/util/kernel_ops_util.h](kernels/portable/cpu/util/kernel_ops_util.h)
- [kernels/portable/cpu/util/normalization_ops_util.h](kernels/portable/cpu/util/normalization_ops_util.h)
- [kernels/portable/cpu/util/reduce_util.cpp](kernels/portable/cpu/util/reduce_util.cpp)
- [kernels/portable/cpu/util/reduce_util.h](kernels/portable/cpu/util/reduce_util.h)
- [kernels/portable/cpu/util/targets.bzl](kernels/portable/cpu/util/targets.bzl)
- [kernels/portable/cpu/util/test/broadcast_indexes_range_test.cpp](kernels/portable/cpu/util/test/broadcast_indexes_range_test.cpp)
- [kernels/portable/cpu/util/test/reduce_test.cpp](kernels/portable/cpu/util/test/reduce_test.cpp)
- [kernels/portable/functions.yaml](kernels/portable/functions.yaml)
- [kernels/prim_ops/selective_build_prim_ops.h](kernels/prim_ops/selective_build_prim_ops.h)
- [kernels/quantized/CMakeLists.txt](kernels/quantized/CMakeLists.txt)
- [kernels/test/CMakeLists.txt](kernels/test/CMakeLists.txt)
- [kernels/test/UnaryUfuncRealHBBF16ToFloatHBF16Test.cpp](kernels/test/UnaryUfuncRealHBBF16ToFloatHBF16Test.cpp)
- [kernels/test/op_amax_test.cpp](kernels/test/op_amax_test.cpp)
- [kernels/test/op_amin_test.cpp](kernels/test/op_amin_test.cpp)
- [kernels/test/op_any_test.cpp](kernels/test/op_any_test.cpp)
- [kernels/test/op_arange_test.cpp](kernels/test/op_arange_test.cpp)
- [kernels/test/op_argmax_test.cpp](kernels/test/op_argmax_test.cpp)
- [kernels/test/op_argmin_test.cpp](kernels/test/op_argmin_test.cpp)
- [kernels/test/op_avg_pool1d_test.cpp](kernels/test/op_avg_pool1d_test.cpp)
- [kernels/test/op_convolution_test.cpp](kernels/test/op_convolution_test.cpp)
- [kernels/test/op_fft_c2r_test.cpp](kernels/test/op_fft_c2r_test.cpp)
- [kernels/test/op_glu_test.cpp](kernels/test/op_glu_test.cpp)
- [kernels/test/op_linear_test.cpp](kernels/test/op_linear_test.cpp)
- [kernels/test/op_log_softmax_test.cpp](kernels/test/op_log_softmax_test.cpp)
- [kernels/test/op_mean_test.cpp](kernels/test/op_mean_test.cpp)
- [kernels/test/op_native_dropout_test.cpp](kernels/test/op_native_dropout_test.cpp)
- [kernels/test/op_native_group_norm_test.cpp](kernels/test/op_native_group_norm_test.cpp)
- [kernels/test/op_native_layer_norm_test.cpp](kernels/test/op_native_layer_norm_test.cpp)
- [kernels/test/op_softmax_test.cpp](kernels/test/op_softmax_test.cpp)
- [kernels/test/op_sum_test.cpp](kernels/test/op_sum_test.cpp)
- [kernels/test/op_var_test.cpp](kernels/test/op_var_test.cpp)
- [kernels/test/supported_features_summary.md](kernels/test/supported_features_summary.md)
- [kernels/test/targets.bzl](kernels/test/targets.bzl)
- [shim_et/xplat/executorch/build/build_variables.bzl](shim_et/xplat/executorch/build/build_variables.bzl)
- [shim_et/xplat/executorch/build/runtime_wrapper.bzl](shim_et/xplat/executorch/build/runtime_wrapper.bzl)
- [shim_et/xplat/executorch/codegen/codegen.bzl](shim_et/xplat/executorch/codegen/codegen.bzl)
- [shim_et/xplat/executorch/kernels/optimized/op_registration_util.bzl](shim_et/xplat/executorch/kernels/optimized/op_registration_util.bzl)
- [shim_et/xplat/executorch/kernels/portable/op_registration_util.bzl](shim_et/xplat/executorch/kernels/portable/op_registration_util.bzl)
- [third-party/gtest_defs.bzl](third-party/gtest_defs.bzl)

</details>



This page documents ExecuTorch's kernel library organization, the selective build system for reducing binary size, the code generation infrastructure for operator registration, and internal CPU utility layers (`elementwise_util`, `reduce_util`, `broadcast`, `prim_ops`, and `aten` layers). Kernel libraries provide operator implementations that execute during inference, while selective build enables including only necessary operators and data types.

---

## 1. Kernel Library Types

ExecuTorch provides multiple primary kernel library categories optimized for different use cases, plus support for primitive operations (`prim_ops`) and ATen compatibility layers.

### Portable Kernels
The `portable` library provides reference implementations of ATen operators written in pure C++. These kernels prioritize portability and code clarity over performance, serving as a baseline implementation that works across all platforms.
- **Key characteristics:** Pure C++ implementation with no platform-specific hardware dependencies.
- **Source location:** `kernels/portable/cpu/` [kernels/portable/functions.yaml:1-20]()
- **Build target:** `portable_ops_lib` / `all_deps` [kernels/portable/cpu/util/targets.bzl:10-12]()

### Optimized Kernels
The `optimized` library provides performance-optimized implementations using BLAS libraries, SIMD vectorization, and architecture-specific instructions.
- **Key characteristics:** Leverages CPU vector intrinsics via `libvec` [kernels/optimized/lib_defs.bzl:123-148]() and architecture-specific variants (e.g., ARMv8.2-a+fp16 for `grid_sampler_2d`) [kernels/optimized/cpu/targets.bzl:91-110]().
- **Integration:** Uses optimization packages like `sleef` for vectorized transcendental functions [kernels/optimized/cpu/targets.bzl:4-7]().
- **Build target:** `optimized_native_cpu_ops_lib` [kernels/test/CMakeLists.txt:71-76]()

### Quantized Kernels
The `quantized` library implements operator variants operating on quantized data types (INT4, INT8, INT16) alongside runtime quantization parameters.
- **Key characteristics:** Implements operators in the `quantized_decomposed` namespace.
- **Build target:** `quantized_ops_lib` [kernels/test/targets.bzl:172]()

### Primitive Operations (`prim_ops`)
Primitive operations handle foundational runtime graph execution needs, such as tensor view manipulation (`et_view`) and index copying (`et_copy_index`).
- **Source location:** `kernels/prim_ops/` [shim_et/xplat/executorch/build/build_variables.bzl:29-33]()
- **Registry:** Managed via selective registration utilities `prim_ops_registry_selective` [shim_et/xplat/codegen/codegen.bzl:107-112]().

### ATen Layers
ExecuTorch supports an ATen mode where operators link directly against host PyTorch/ATen headers and native functions instead of standalone embedded implementations.
- **Build integration:** Controlled via `_aten` suffixes and `aten_target` flags [shim_et/xplat/executorch/kernels/portable/op_registration_util.bzl:102-115]().

Sources: [kernels/portable/functions.yaml:1-20](), [kernels/portable/cpu/util/targets.bzl:10-42](), [kernels/optimized/cpu/targets.bzl:4-110](), [shim_et/xplat/executorch/build/build_variables.bzl:29-33](), [shim_et/xplat/executorch/kernels/portable/op_registration_util.bzl:102-115]()

---

## 2. CPU Kernel Utilities Architecture

Portable and optimized kernels rely heavily on shared internal CPU utility libraries located under `kernels/portable/cpu/util/`.

### Elementwise and Broadcast Utilities
- **`elementwise_util` (`elementwise_util.h`):** Provides templates for iterating over broadcasted elementwise tensors, supporting tensor dimension checks, threading (`parallel_for`), and scalar/vector dispatch [kernels/portable/cpu/util/targets.bzl:116-148]().
- **`broadcast_util` (`broadcast_util.h`, `delinearize_index.cpp`):** Computes multi-dimensional broadcasting strides and coordinates mapping between flat indices and broadcasted tensor axes [kernels/portable/cpu/util/targets.bzl:77-96]().

### Reduction Utilities
- **`reduce_util` (`reduce_util.h`):** Manages multi-dimensional tensor reductions (e.g., `sum`, `amax`, `amin`, `mean`). It features robust index mapping templates like `apply_on_flat_ix_with_dim_mask_and_base()` which computes carry-overs across non-reduced and reduced dimensions [kernels/portable/cpu/util/reduce_util.h:46-139]().
- **Helper functions:** Provides `get_reduced_dim_product()`, `get_out_numel()`, and `get_init_index()` to establish axis offsets before reduction iterations [kernels/portable/cpu/util/reduce_util.h:147-202]().

```mermaid
graph TB
    subgraph "Code Entity Space (CPU Utilities)"
        Elem["elementwise_util.h"]
        Broad["broadcast_util.h / delinearize_index.cpp"]
        Reduce["reduce_util.h"]
        Dtype["dtype_util.h"]
        VecMath["vectorized_math"]
    end

    subgraph "Code Entity Space (Kernels)"
        OpAdd["op_add.cpp"]
        OpSum["op_sum.cpp"]
        OpConv["op_convolution.cpp"]
    end

    OpAdd -- "uses" --> Elem
    OpAdd -- "uses" --> Broad
    OpSum -- "uses" --> Reduce
    OpSum -- "uses" --> Broad
    Elem -- "depends on" --> Broad
    Elem -- "depends on" --> Dtype
    Elem -- "depends on" --> VecMath
```
**Diagram: CPU Kernel Utilities and Operator Dependency Structure**

Sources: [kernels/portable/cpu/util/targets.bzl:77-148](), [kernels/portable/cpu/util/reduce_util.h:46-202]()

---

## 3. Kernel Registration Pipeline and Codegen

Operators are registered into the ExecuTorch runtime via code generation scripts that parse YAML operator descriptions and generate C++ dispatch tables.

### Codegen Pipeline Components
1. **`gen_oplist.py`:** Extracts required operator signatures from models or YAML configurations [codegen/tools/gen_oplist.py]().
2. **`gen.py`:** Core code generation script that reads `functions.yaml` and schema definitions to emit registration bindings (`RegisterKernelsEverything.cpp`, `RegisterCodegenUnboxedKernelsEverything.cpp`) [shim_et/xplat/executorch/codegen/codegen.bzl:27-35]().
3. **`Codegen.cmake` / `codegen.bzl`:** Build system integration rules that invoke Python generators and assemble kernel source filelists [shim_et/xplat/executorch/build/build_variables.bzl:16-18](), [shim_et/xplat/executorch/codegen/codegen.bzl:1-12]().

```mermaid
sequenceDiagram
    participant YAML as functions.yaml
    participant Gen as gen.py / gen_oplist.py
    participant CMake as Codegen.cmake / codegen.bzl
    participant Reg as RegisterKernelsEverything.cpp

    YAML->>Gen: Parse operator signatures & schemas
    Gen->>CMake: Emit source lists & target rules
    CMake->>Reg: Generate static registration initializers
    Reg->>Runtime: Register operator overloads at startup
```
**Diagram: Kernel Registration Data Flow**

Sources: [kernels/portable/functions.yaml:1-20](), [shim_et/xplat/executorch/codegen/codegen.bzl:1-35](), [shim_et/xplat/build/build_variables.bzl:16-18]()

---

## 4. Selective Build System

The selective build system allows developers to strip unused operators and data types to achieve minimal binary footprints.

- **Model-based / List-based Selection:** Using tools like `gen_oplist.py`, the build pipeline inspects a model's exported graph (`.pte`) to produce a `selected_operators.yaml` file [kernels/portable/functions.yaml:4-8]().
- **Dtype Selective Build:** Filters out unused scalar types (`ScalarType`) to prevent compiling template instantiations for data types absent from the target model. The `all_deps` target aggregates all portable components to facilitate subset compilation [kernels/portable/cpu/util/targets.bzl:10-42]().
- **Whole-Archive Linking:** Kernel libraries are compiled with `link_whole = True` to ensure static initializers register operator implementations without being stripped by the linker [shim_et/xplat/executorch/kernels/optimized/op_registration_util.bzl:139-143]().

Sources: [kernels/portable/functions.yaml:4-8](), [kernels/portable/cpu/util/targets.bzl:10-42](), [shim_et/xplat/executorch/kernels/optimized/op_registration_util.bzl:139-143]()

---

## 5. Testing Infrastructure

ExecuTorch provides Google Test suites for verifying individual operators across kernel implementations.

- **Header Wrappers:** `codegen_function_header_wrapper` generates headers (`FunctionHeaderWrapper.h`) linking tests directly to backend-specific operator namespaces [kernels/test/targets.bzl:2-11,170-173]().
- **Feature Flag Generation:** `gen_supported_features.py` parses `supported_features.yaml` to generate `supported_features.h`, exposing compile-time feature and dtype availability [kernels/test/targets.bzl:81-131]().
- **Common Operator Tests:** The `_common_op_test` macro instantiates test cases across portable, optimized, and ATen target configurations [kernels/test/targets.bzl:4-11,175]().

Sources: [kernels/test/targets.bzl:2-175](), [kernels/test/CMakeLists.txt:20-70]()

---

## 6. Summary of Key Build Targets

| Target Name | Purpose | Source Location |
| :--- | :--- | :--- |
| `portable_ops_lib` | Reference kernels for all ATen ops | `kernels/portable/` |
| `optimized_native_cpu_ops_lib` | SIMD/BLAS optimized kernels | `kernels/optimized/` |
| `quantized_ops_lib` | Kernels for quantized data types | `kernels/quantized/` |
| `libvec` | SIMD vectorization abstraction layer | `kernels/optimized/` |
| `all_deps` | Aggregated utility targets for portable kernels | `kernels/portable/cpu/util/` |

Sources: [kernels/portable/cpu/util/targets.bzl:12-42](), [shim_et/xplat/executorch/kernels/optimized/op_registration_util.bzl:90-143](), [kernels/test/CMakeLists.txt:71-86]()

---

# Page: Schema Generation and FlatBuffers

# Schema Generation and FlatBuffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/test_minimal_wheel.sh](.ci/scripts/test_minimal_wheel.sh)
- [backends/qualcomm/serialization/qc_schema_serialize.py](backends/qualcomm/serialization/qc_schema_serialize.py)
- [backends/vulkan/_passes/remove_redundant_ops.py](backends/vulkan/_passes/remove_redundant_ops.py)
- [backends/vulkan/runtime/graph/ops/glsl/scalar_tensor.glsl](backends/vulkan/runtime/graph/ops/glsl/scalar_tensor.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/scalar_tensor.yaml](backends/vulkan/runtime/graph/ops/glsl/scalar_tensor.yaml)
- [backends/vulkan/runtime/graph/ops/impl/ScalarTensor.cpp](backends/vulkan/runtime/graph/ops/impl/ScalarTensor.cpp)
- [backends/vulkan/serialization/vulkan_graph_builder.py](backends/vulkan/serialization/vulkan_graph_builder.py)
- [backends/vulkan/serialization/vulkan_graph_serialize.py](backends/vulkan/serialization/vulkan_graph_serialize.py)
- [backends/vulkan/test/test_serialization.py](backends/vulkan/test/test_serialization.py)
- [backends/vulkan/test/test_vulkan_graph_builder.py](backends/vulkan/test/test_vulkan_graph_builder.py)
- [backends/xnnpack/partition/graphs/bilinear_2d.py](backends/xnnpack/partition/graphs/bilinear_2d.py)
- [backends/xnnpack/serialization/xnnpack_graph_serialize.py](backends/xnnpack/serialization/xnnpack_graph_serialize.py)
- [devtools/CMakeLists.txt](devtools/CMakeLists.txt)
- [devtools/bundled_program/CMakeLists.txt](devtools/bundled_program/CMakeLists.txt)
- [devtools/bundled_program/serialize/__init__.py](devtools/bundled_program/serialize/__init__.py)
- [devtools/etdump/CMakeLists.txt](devtools/etdump/CMakeLists.txt)
- [devtools/etdump/emitter.cpp](devtools/etdump/emitter.cpp)
- [devtools/etdump/etdump_filter.cpp](devtools/etdump/etdump_filter.cpp)
- [devtools/etdump/etdump_filter.h](devtools/etdump/etdump_filter.h)
- [devtools/etdump/etdump_flatcc.cpp](devtools/etdump/etdump_flatcc.cpp)
- [devtools/etdump/etdump_flatcc.h](devtools/etdump/etdump_flatcc.h)
- [devtools/etdump/serialize.py](devtools/etdump/serialize.py)
- [devtools/etdump/targets.bzl](devtools/etdump/targets.bzl)
- [devtools/etdump/tests/BUCK](devtools/etdump/tests/BUCK)
- [devtools/etdump/tests/CMakeLists.txt](devtools/etdump/tests/CMakeLists.txt)
- [devtools/etdump/tests/etdump_device_no_allocator_test.cpp](devtools/etdump/tests/etdump_device_no_allocator_test.cpp)
- [devtools/etdump/tests/etdump_device_test.cpp](devtools/etdump/tests/etdump_device_test.cpp)
- [devtools/etdump/tests/etdump_filter_test.cpp](devtools/etdump/tests/etdump_filter_test.cpp)
- [devtools/etdump/tests/etdump_test.cpp](devtools/etdump/tests/etdump_test.cpp)
- [devtools/etdump/tests/serialize_test.py](devtools/etdump/tests/serialize_test.py)
- [devtools/etdump/tests/targets.bzl](devtools/etdump/tests/targets.bzl)
- [devtools/etdump/utils.h](devtools/etdump/utils.h)
- [docs/source/pte-file-format.md](docs/source/pte-file-format.md)
- [exir/_serialize/_cord.py](exir/_serialize/_cord.py)
- [exir/_serialize/_flatbuffer.py](exir/_serialize/_flatbuffer.py)
- [exir/_serialize/_flatbuffer_program.py](exir/_serialize/_flatbuffer_program.py)
- [exir/_serialize/_named_data_store.py](exir/_serialize/_named_data_store.py)
- [exir/_serialize/_program.py](exir/_serialize/_program.py)
- [exir/_serialize/_serialize.py](exir/_serialize/_serialize.py)
- [exir/_serialize/data_serializer.py](exir/_serialize/data_serializer.py)
- [exir/_serialize/generate_program.py](exir/_serialize/generate_program.py)
- [exir/_serialize/generated/__init__.py](exir/_serialize/generated/__init__.py)
- [exir/_serialize/generated/executorch_flatbuffer/AllocationDetails.py](exir/_serialize/generated/executorch_flatbuffer/AllocationDetails.py)
- [exir/_serialize/generated/executorch_flatbuffer/BackendDelegate.py](exir/_serialize/generated/executorch_flatbuffer/BackendDelegate.py)
- [exir/_serialize/test/test_cord.py](exir/_serialize/test/test_cord.py)
- [exir/_serialize/test/test_flatbuffer.py](exir/_serialize/test/test_flatbuffer.py)
- [exir/_serialize/test/test_flatbuffer_program.py](exir/_serialize/test/test_flatbuffer_program.py)
- [exir/_serialize/test/test_named_data_store.py](exir/_serialize/test/test_named_data_store.py)
- [exir/_serialize/test/test_program.py](exir/_serialize/test/test_program.py)
- [exir/_serialize/test/test_serialize.py](exir/_serialize/test/test_serialize.py)
- [exir/serde/schema_check.py](exir/serde/schema_check.py)
- [extension/data_loader/test/CMakeLists.txt](extension/data_loader/test/CMakeLists.txt)
- [extension/evalue_util/CMakeLists.txt](extension/evalue_util/CMakeLists.txt)
- [extension/evalue_util/test/CMakeLists.txt](extension/evalue_util/test/CMakeLists.txt)
- [extension/flat_tensor/serialize/flat_tensor.fbs](extension/flat_tensor/serialize/flat_tensor.fbs)
- [extension/flat_tensor/serialize/flat_tensor_schema.py](extension/flat_tensor/serialize/flat_tensor_schema.py)
- [extension/flat_tensor/serialize/serialize.py](extension/flat_tensor/serialize/serialize.py)
- [extension/flat_tensor/test/test_serialize.py](extension/flat_tensor/test/test_serialize.py)
- [extension/kernel_util/test/CMakeLists.txt](extension/kernel_util/test/CMakeLists.txt)
- [extension/memory_allocator/test/CMakeLists.txt](extension/memory_allocator/test/CMakeLists.txt)
- [runtime/core/event_tracer.h](runtime/core/event_tracer.h)
- [runtime/core/test/event_tracer_test.cpp](runtime/core/test/event_tracer_test.cpp)
- [runtime/executor/program_validation.cpp](runtime/executor/program_validation.cpp)
- [runtime/executor/program_validation.h](runtime/executor/program_validation.h)
- [runtime/executor/test/program_validation_test.cpp](runtime/executor/test/program_validation_test.cpp)
- [schema/extended_header.cpp](schema/extended_header.cpp)
- [schema/extended_header.h](schema/extended_header.h)
- [schema/test/extended_header_test.cpp](schema/test/extended_header_test.cpp)
- [third-party/CMakeLists.txt](third-party/CMakeLists.txt)
- [third-party/flatcc-host/CMakeLists.txt](third-party/flatcc-host/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes ExecuTorch's FlatBuffers-based schema system. It covers FlatBuffers schema compilation infrastructure (`flatc` and `flatcc`), the core program schema (`schema/program.fbs`), `scalar_type.fbs`, backend-specific schemas (such as Vulkan and XNNPACK), the `flat_tensor` extension for external weights and out-of-band tensors, and forward/backward compatibility rules.

For information about the runtime program structure that these schemas represent, see [Program Structure and Compilation Flow](3.1). For kernel registration and codegen, see [Kernel Libraries and Selective Build](2.2).

Sources: [third-party/CMakeLists.txt:1-156](), [exir/_serialize/_flatbuffer.py:38-81]()

---

## Overview

ExecuTorch uses FlatBuffers as its primary serialization format for high-performance on-device inference. Unlike JSON, FlatBuffers allows accessing serialized data without a parsing/unpacking step, mapping directly into memory via zero-copy views.

The codebase utilizes two distinct FlatBuffers implementations depending on the target component:
- **`flatc`**: Google's C++ compiler for generating `_generated.h` headers used by the core runtime, `exir` serialization, and backend graph builders [third-party/CMakeLists.txt:84-118]().
- **`flatcc`**: A memory-efficient C-based implementation used for `ETDump` to maintain minimal binary size and strict C compatibility in embedded profiling tools [third-party/CMakeLists.txt:147-156](), [devtools/etdump/etdump_flatcc.cpp:1-29]().

### Core Schema Components
| Component | Schema File | Purpose |
| :--- | :--- | :--- |
| **Program** | `schema/program.fbs` | Defines the top-level `.pte` structure (graphs, nodes, values, execution plans). |
| **Scalar Type** | `schema/scalar_type.fbs` | Shared enum defining tensor dtypes (`Float`, `Int8`, `Byte`, etc.). |
| **Backend Payload** | `backends/*/schema.fbs` | Custom delegated subgraph serialization schemas (e.g., Vulkan, XNNPACK, QNN). |
| **Flat Tensor** | `extension/flat_tensor/serialize/flat_tensor.fbs` | Extension for out-of-band large constants, weights, and memory-mapped segments. |

Sources: [third-party/CMakeLists.txt:84-156](), [devtools/etdump/etdump_flatcc.cpp:1-29]()

---

## Schema Compilation Infrastructure (`flatc` and `flatcc`)

The CMake build system automates the generation of host tools and C++ headers from `.fbs` schema files. Because compilation tools must run on the host machine during cross-compilation (e.g., targeting Android, iOS, or embedded microcontrollers), `third-party/CMakeLists.txt` configures `ExternalProject_Add` targets for both `flatc` and `flatcc` [third-party/CMakeLists.txt:84-118](), [third-party/CMakeLists.txt:147-156]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        SchemaCompiler["Schema Compiler Host Tool"]
        CProfileCompiler["C Profiling Schema Compiler"]
    end

    subgraph "Code Entity Space (third-party/CMakeLists.txt)"
        FlatcEP["ExternalProject_Add flatbuffers_ep"]
        FlatccEP["ExternalProject_Add flatcc_ep"]
        FlatcTarget["add_executable flatc IMPORTED"]
        FlatccCliTarget["add_executable flatcc_cli IMPORTED"]
    end

    SchemaCompiler --> FlatcEP
    CProfileCompiler --> FlatccEP
    FlatcEP --> FlatcTarget
    FlatccEP --> FlatccCliTarget
```
**Title**: Schema Compiler Infrastructure and Build Targets

1. **`flatbuffers_ep`**: Configures and builds Google's `flatc` compiler from source in `third-party/flatbuffers`, forcing host toolchain settings (`-DCMAKE_TOOLCHAIN_FILE=`) and applying max alignment flags (`-DFLATBUFFERS_MAX_ALIGNMENT`) [third-party/CMakeLists.txt:84-118]().
2. **`flatcc_ep`**: Builds the `flatcc` C compiler and CLI tooling from `third-party/flatcc-host` and `third-party/flatcc` for `ETDump` serialization [third-party/CMakeLists.txt:147-156](), [devtools/etdump/etdump_flatcc.cpp:1-29]().
3. **Schema Patching**: Python utilities in `exir/_serialize/_flatbuffer.py` parse and patch schema alignments (`_patch_schema_alignment`) to inject custom tensor or delegate force-alignments before invoking `flatc` [exir/_serialize/_flatbuffer.py:38-81]().

Sources: [third-party/CMakeLists.txt:84-156](), [exir/_serialize/_flatbuffer.py:38-81](), [devtools/etdump/etdump_flatcc.cpp:1-29]()

---

## Core Program Schema and Scalar Types

The core schema (`schema/program.fbs`) defines how an exported program is structured into execution graphs, chains, and values.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PyTorchModel["Exported Program"]
        TensorDType["Tensor Data Type"]
    end

    subgraph "Code Entity Space (exir/serde/_flatbuffer.py)"
        PrepareSchema["_prepare_schema()"]
        PatchAlignment["_patch_schema_alignment()"]
    end

    PyTorchModel --> PrepareSchema
    TensorDType --> PatchAlignment

    subgraph "FlatBuffers Schema (schema/program.fbs)"
        ProgramTable["table Program"]
        ScalarTypeEnum["enum ScalarType"]
    end

    PrepareSchema -.-> ProgramTable
    PatchAlignment -.-> ScalarTypeEnum
```
**Title**: Core Program Schema Mapping

### Data Type Mapping
`schema/scalar_type.fbs` provides the single source of truth for tensor element types across both Python serialization (`exir`) and C++ runtime components (`etensor` / `etdump`):

| PyTorch DType | Serialized ScalarType Enum | C++ Runtime Mapping |
| :--- | :--- | :--- |
| `torch.float32` | `FLOAT` | `ScalarType::Float` |
| `torch.int32` | `INT` | `ScalarType::Int` |
| `torch.uint8` | `BYTE` | `ScalarType::Byte` |
| `torch.bfloat16` | `BFLOAT16` | `ScalarType::BFloat16` |
| `torch.bool` | `BOOL` | `ScalarType::Bool` |

Sources: [exir/_serialize/_flatbuffer.py:176-191](), [devtools/etdump/etdump_flatcc.cpp:50-80]()

---

## Backend-Specific Schemas

Delegating backends define their own specialized FlatBuffers schemas to serialize hardware-specific compilation artifacts, weights, and graph structures into the delegate metadata payload of a `.pte` file.

```mermaid
graph TD
    subgraph "Natural Language Space"
        VulkanComputeGraph["Vulkan Compute Graph"]
        BackendSerializer["Graph Serializer Utility"]
    end

    subgraph "Code Entity Space (backends/vulkan/serialization/vulkan_graph_serialize.py)"
        VkGraphClass["class VkGraph"]
        ConvertFn["convert_to_flatbuffer()"]
        RunFlatc["_run_flatc()"]
    end

    VulkanComputeGraph --> VkGraphClass
    BackendSerializer --> ConvertFn
    ConvertFn --> RunFlatc
```
### Backend Schema Implementations
- **Vulkan (`backends/vulkan/serialization/schema.fbs`)**: Serializes Vulkan compute graph nodes, storage types (`VkStorageType`), memory layouts (`VkMemoryLayout`), and shader metadata via `convert_to_flatbuffer()` [backends/vulkan/serialization/vulkan_graph_serialize.py:99-117](). It handles special floating-point rewrites for non-finite tokens (like `Infinity` to `+inf`) required by `flatc` [backends/vulkan/serialization/vulkan_graph_serialize.py:70-96]().
- **XNNPACK (`backends/xnnpack/serialization/`)**: Serializes XNNPACK node visitors, workspace configurations, and operator parameters.
- **Qualcomm QNN (`backends/qualcomm/serialization/`)**: Serializes QNN context binaries and parameter mappings (`qc_schema_serialize.py`).

Sources: [backends/vulkan/serialization/vulkan_graph_serialize.py:70-117]()

---

## Flat Tensor Extension and External Weights

The `flat_tensor` extension (`extension/flat_tensor/serialize/flat_tensor.fbs`) provides a dedicated mechanism to store large constants, weights, and out-of-band tensor segments, enabling memory-mapped loading in resource-constrained environments.

### Serialization Flow
Managed by `FlatTensorSerializer` in `extension/flat_tensor/serialize/serialize.py`, the file layout consists of a fixed binary header, the serialized FlatBuffer metadata, and aligned raw data segments [extension/flat_tensor/serialize/serialize.py:54-102]().

```mermaid
graph TD
    subgraph "FlatTensor Serialization (serialize.py)"
        FlatTensorCls["class FlatTensor"]
        HeaderCls["class FlatTensorHeader"]
        DataSegCls["class DataSegment"]
    end

    subgraph "Binary Layout (.ptd format)"
        MagicBytes["Header Magic: FH01"]
        HeaderFields["Offsets and Sizes"]
        FlatbufferMeta["Serialized FlatBuffer Metadata"]
        PaddingBytes["Alignment Padding"]
        AlignedWeights["Aligned Raw Tensor Bytes"]
    end

    HeaderCls --> MagicBytes
    HeaderCls --> HeaderFields
    FlatTensorCls --> FlatbufferMeta
    DataSegCls --> AlignedWeights
```
**Title**: FlatTensor Binary Layout and Serialization Flow

1. **Header Validation**: Files begin with magic bytes `FH01` and an `EXPECTED_LENGTH` (40 bytes) defining flatbuffer offsets and segment base sizes [extension/flat_tensor/serialize/serialize.py:110-143]().
2. **Named Data Store**: `NamedDataStore` (`exir/_serialize/_named_data_store.py`) collects buffers from backends, performs deduplication using fast fingerprinting and SHA-256 digests, and assigns alignments via least common multiples (`math.lcm`) [exir/_serialize/_named_data_store.py:57-174]().

Sources: [extension/flat_tensor/serialize/serialize.py:54-143](), [exir/_serialize/_named_data_store.py:57-174]()

---

## Compatibility, Versioning, and Alignment

To maintain stability between Python export environments and C++ deployment runtimes, ExecuTorch enforces strict compatibility and versioning rules:

1. **Schema Versioning**: Core schemas and container headers include explicit version identifiers (e.g., `_FLAT_TENSOR_VERSION: int = 0` [extension/flat_tensor/serialize/serialize.py:45-51](), `ETDUMP_VERSION 0` [devtools/etdump/etdump_flatcc.h:20]()).
2. **Header Validation**: Runtimes validate magic bytes and header sizes before parsing payloads (e.g., checking `b"FH01"` for flat tensors [extension/flat_tensor/serialize/serialize.py:110-115](), `b"eh00"` for extended program headers [exir/_serialize/_program.py:130-135]()).
3. **Forward and Backward Compatibility**: FlatBuffers natively supports forward and backward compatibility by appending new fields at the end of tables and utilizing default values. Deprecated or legacy fields (such as split low/high memory offsets) are preserved in `schema/program.fbs` to prevent binary layout shifts for older model `.pte` files.
4. **Alignment Enforcement**: Schema annotations like `(force_align: N)` are dynamically patched during export via `_patch_schema_alignment` to satisfy hardware alignment constraints for tensor buffers and delegates [exir/_serialize/_flatbuffer.py:38-81]().

Sources: [exir/_serialize/_flatbuffer.py:38-81](), [extension/flat_tensor/serialize/serialize.py:45-51](), [exir/_serialize/_program.py:130-135](), [devtools/etdump/etdump_flatcc.h:20]()

---

# Page: Python Bindings and Dependencies

# Python Bindings and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bandit.yaml](.bandit.yaml)
- [.ci/docker/build.sh](.ci/docker/build.sh)
- [.ci/docker/ci_commit_pins/pytorch.txt](.ci/docker/ci_commit_pins/pytorch.txt)
- [.ci/docker/common/install_cuda.sh](.ci/docker/common/install_cuda.sh)
- [.ci/docker/common/install_cuda_windows_cross_compile.sh](.ci/docker/common/install_cuda_windows_cross_compile.sh)
- [.ci/docker/common/install_pytorch.sh](.ci/docker/common/install_pytorch.sh)
- [.ci/docker/ubuntu/Dockerfile](.ci/docker/ubuntu/Dockerfile)
- [.ci/scripts/test_wheel_package_qnn.sh](.ci/scripts/test_wheel_package_qnn.sh)
- [.ci/scripts/utils.sh](.ci/scripts/utils.sh)
- [.ci/scripts/wheel/test_clean_install.py](.ci/scripts/wheel/test_clean_install.py)
- [.ci/scripts/wheel/test_cpp_sdk.py](.ci/scripts/wheel/test_cpp_sdk.py)
- [.ci/scripts/wheel/test_shared_libraries.py](.ci/scripts/wheel/test_shared_libraries.py)
- [.github/workflows/docker-builds.yml](.github/workflows/docker-builds.yml)
- [.lintrunner.toml](.lintrunner.toml)
- [.mypy.ini](.mypy.ini)
- [backends/qualcomm/CMakeLists.txt](backends/qualcomm/CMakeLists.txt)
- [docs/source/runtime-python-api-reference.rst](docs/source/runtime-python-api-reference.rst)
- [docs/source/using-executorch-cpp.md](docs/source/using-executorch-cpp.md)
- [examples/models/moshi/mimi/install_requirements.sh](examples/models/moshi/mimi/install_requirements.sh)
- [examples/models/moshi/mimi/test_mimi.py](examples/models/moshi/mimi/test_mimi.py)
- [examples/qualcomm/oss_scripts/mobilevit_v2.py](examples/qualcomm/oss_scripts/mobilevit_v2.py)
- [examples/qualcomm/scripts/mobilebert_fine_tune.py](examples/qualcomm/scripts/mobilebert_fine_tune.py)
- [extension/pybindings/BUCK](extension/pybindings/BUCK)
- [extension/pybindings/README.md](extension/pybindings/README.md)
- [extension/pybindings/portable_lib.py](extension/pybindings/portable_lib.py)
- [extension/pybindings/pybindings.cpp](extension/pybindings/pybindings.cpp)
- [extension/pybindings/pybindings.pyi](extension/pybindings/pybindings.pyi)
- [extension/pybindings/pybindings_cuda.h](extension/pybindings/pybindings_cuda.h)
- [extension/pybindings/pybindings_executorch_result.h](extension/pybindings/pybindings_executorch_result.h)
- [extension/pybindings/test/make_test.py](extension/pybindings/test/make_test.py)
- [extension/pybindings/test/test_pybindings.py](extension/pybindings/test/test_pybindings.py)
- [extension/pybindings/test/test_pybindings_cuda_dlpack.py](extension/pybindings/test/test_pybindings_cuda_dlpack.py)
- [extension/pybindings/test/test_pybindings_no_aten.py](extension/pybindings/test/test_pybindings_no_aten.py)
- [install_executorch.py](install_executorch.py)
- [install_requirements.py](install_requirements.py)
- [profiler/parse_profiler_results.py](profiler/parse_profiler_results.py)
- [profiler/profiler_results_cli.py](profiler/profiler_results_cli.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-lintrunner.txt](requirements-lintrunner.txt)
- [runtime/__init__.py](runtime/__init__.py)
- [runtime/core/portable_type/c10/torch/headeronly/macros/Macros.h](runtime/core/portable_type/c10/torch/headeronly/macros/Macros.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/BFloat16.h](runtime/core/portable_type/c10/torch/headeronly/util/BFloat16.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/Half.h](runtime/core/portable_type/c10/torch/headeronly/util/Half.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/TypeSafeSignMath.h](runtime/core/portable_type/c10/torch/headeronly/util/TypeSafeSignMath.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/bit_cast.h](runtime/core/portable_type/c10/torch/headeronly/util/bit_cast.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/complex.h](runtime/core/portable_type/c10/torch/headeronly/util/complex.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/floating_point_utils.h](runtime/core/portable_type/c10/torch/headeronly/util/floating_point_utils.h)
- [runtime/test/BUCK](runtime/test/BUCK)
- [runtime/test/targets.bzl](runtime/test/targets.bzl)
- [runtime/test/test_runtime.py](runtime/test/test_runtime.py)
- [setup.py](setup.py)
- [shim_et/xplat/executorch/extension/pybindings/pybindings.bzl](shim_et/xplat/executorch/extension/pybindings/pybindings.bzl)
- [tools/cmake/executorch-wheel-config.cmake](tools/cmake/executorch-wheel-config.cmake)
- [tools/cmake/preset/pybind.cmake](tools/cmake/preset/pybind.cmake)
- [torch_pin.py](torch_pin.py)
- [util/python_profiler.py](util/python_profiler.py)

</details>



## Purpose and Scope

This page documents the pybind11 integration that enables Python access to the ExecuTorch C++ runtime through the `_portable_lib.so` shared library. It covers the C++ implementation in `extension/pybindings/pybindings.cpp`, PyTorch dependency management (`install_requirements.py`, `torch_pin.py`, `pyproject.toml`, and `setup.py`), RPATH configuration, wheel packaging and validation, and the `lintrunner` code quality infrastructure.

For the high-level Python Export API that sits atop these bindings, see [Export API and Recipe System](#1.2). For the C++ runtime architecture, see [Core Runtime Architecture](#8.1).

---

## 1. Pybind11 Integration and `_portable_lib.so`

### Overview and Code Mapping

The ExecuTorch Python bindings bridge the core C++ runtime classes into Python via pybind11 (`extension/pybindings/pybindings.cpp`). This allows users to load `.pte` files, configure memory managers, set inputs using PyTorch tensors or native buffers, and execute models directly from Python scripts.

**Diagram: Natural Language to Code Entity Space (Python Bindings)**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_PROG["Model Program"]
        NL_METH["Executable Method"]
        NL_MOD["High-level Module"]
        NL_LOAD["Data Loader"]
    end

    subgraph "CodeEntitySpace"
        CE_PROG["executorch::runtime::Program [runtime/executor/program.h]()"]
        CE_METH["executorch::runtime::Method [runtime/executor/method.h]()"]
        CE_MOD["executorch::extension::Module [extension/module/module.h]()"]
        CE_LOAD["executorch::extension::pybindings::PyDataLoader [extension/pybindings/pybindings.pyi]()"]
    end

    NL_PROG --> CE_PROG
    NL_METH --> CE_METH
    NL_MOD --> CE_MOD
    NL_LOAD --> CE_LOAD
```

Sources: `[extension/pybindings/pybindings.cpp:84-110]()`, `[extension/pybindings/pybindings.pyi:75-121]()`, `[runtime/executor/program.h:1-50]()`, `[runtime/executor/method.h:1-50]()`, `[extension/module/module.h:1-50]()`

### Implementation Details and Error Handling

The extension module translates C++ error codes and runtime logs into standard Python exceptions. Because ExecuTorch returns lightweight error enums (`executorch::runtime::Error`) while logging detailed string diagnostics internally, the bindings use thread-local storage buffers via `RuntimeErrorScope` to capture runtime diagnostic logs and attach them to raised exceptions (`std::runtime_error` or `std::out_of_range`).

**Key Functions and Macros:**
*   `THROW_IF_ERROR`: Evaluates an expression returning `Error`, formatting the error message and appending runtime log output if the result is not `Error::Ok` `[extension/pybindings/pybindings.cpp:72-82]()`.
*   `THROW_INDEX_IF_ERROR`: Similar to `THROW_IF_ERROR`, but throws `std::out_of_range` for index-related validation failures `[extension/pybindings/pybindings.cpp:84-92]`.
*   `RuntimeErrorScope`: A RAII struct that manages thread-local `runtime_errors` state per binding invocation stack depth `[extension/pybindings/pybindings.cpp:157-162]()`.
*   `PyDataLoader`: Implements the `DataLoader` interface in C++ while delegating payload reads to Python byte streams or file-like objects `[extension/pybindings/pybindings.cpp:108]()`.

**Diagram: Data Flow from Python to C++ Runtime**

```mermaid
graph TD
    subgraph "PythonSpace"
        PY_INPUT["torch.Tensor"]
        PY_MOD["ExecuTorchModule [extension/pybindings/pybindings.pyi:84]()"]
    end

    subgraph "Pybind11Bridge"
        BRIDGE_CALL["pybindings.cpp:ExecuTorchModule::forward"]
        ATEN_CONV["aten_bridge.cpp:alias_attensor_to_etensor"]
    end

    subgraph "ExecuTorchRuntime"
        CPP_METHOD["executorch::runtime::Method::execute [runtime/executor/method.h]()"]
        CPP_PROG["executorch::runtime::Program [runtime/executor/program.h]()"]
    end

    PY_MOD -- "calls" --> BRIDGE_CALL
    PY_INPUT -- "passed_to" --> BRIDGE_CALL
    BRIDGE_CALL -- "converts_tensor" --> ATEN_CONV
    ATEN_CONV -- "wraps_data" --> CPP_METHOD
    CPP_METHOD -- "runs_kernels" --> CPP_PROG
```

Sources: `[extension/pybindings/pybindings.cpp:72-162]()`, `[extension/pybindings/pybindings.pyi:84-121]()`, `[runtime/executor/method.h:1-50]()`, `[runtime/executor/program.h:1-50]()`

---

## 2. PyTorch and Package Dependency Management

### PyTorch Version Pinning

ExecuTorch depends closely on nightly or specific release branches of PyTorch to consume upstream `torch.export` infrastructure. The reference PyTorch commit pin is stored in `.ci/docker/ci_commit_pins/pytorch.txt` `[.ci/docker/ci_commit_pins/pytorch.txt:1]()`.

### `install_requirements.py` Workflow

The `install_requirements.py` script provisions the Python environment with required packages:
1.  **Environment validation**: Checks that the active Python interpreter version is compatible `[install_requirements.py:71-79]()`.
2.  **Core requirements**: Installs `requirements-dev.txt` and the appropriate PyTorch build matching CUDA availability (e.g., CUDA 13.4 wheels or CPU nightlies) via `TORCH_URL_BASE` `[install_requirements.py:115-130]()`.
3.  **Local submodules & extensions**: Conditionally installs local components like `third-party/ao` (TorchAO) and `extension/llm/tokenizers` using `--no-build-isolation` `[install_requirements.py:133-160]()`. On macOS with Python 3.15+, it injects `-D_LIBCPP_DISABLE_AVAILABILITY` to compile `sentencepiece` successfully against modern system headers `[install_requirements.py:136-154]()`.

### `pyproject.toml` and `setup.py` Configuration

The package build metadata is defined in `pyproject.toml` and driven by `setup.py`:
*   `pyproject.toml` declares build-system requirements (such as `cmake>=3.26`, `patchelf` on Linux, `ninja`, and `setuptools>=77.0.3`) `[pyproject.toml:1-15]()`. It also declares optional dependency groups like `vgf`, `ethos_u`, and `openvino` `[pyproject.toml:67-93]()`.
*   `setup.py` dynamically resolves dependencies based on build flags (such as `EXECUTORCH_BUILD_MINIMAL`) and filters out `_UNSHIPPABLE_HEADERS`—header files that depend on un-vendored third-party libraries (like FlatBuffers headers or internal test utilities) which cannot be compiled independently by downstream consumers `[setup.py:101-123]()`.

**Diagram: Dependency Installation and Package Build Flow**

```mermaid
graph LR
    START["install_requirements.py"] --> PIN_CHECK["Read pytorch.txt Pin"]
    PIN_CHECK --> PIP_DEV["pip install -r requirements-dev.txt"]
    PIP_DEV --> TORCH_INST["pip install torch"]
    TORCH_INST --> LOCAL_INST["pip install --no-build-isolation third-party/ao"]
    LOCAL_INST --> PYPROJECT["pyproject.toml Build Metadata"]
    PYPROJECT --> SETUP_PY["setup.py Filter _UNSHIPPABLE_HEADERS"]
    SETUP_PY --> END["Wheel Packaging Complete"]
```

Sources: `[install_requirements.py:71-160]()`, `[.ci/docker/ci_commit_pins/pytorch.txt:1]`, `[pyproject.toml:1-93]()`, `[setup.py:101-123]()`

---

## 3. RPATH Configuration and Wheel Packaging

### macOS Loader Path Deduplication

When building wheels or shared libraries on macOS (`darwin`), dependent libraries (`libtorch_cpu.dylib`, `libtorch.dylib`, `libc10.dylib`) may contain redundant or absolute `@loader_path` RPATH entries that break wheel validation. The `.ci/scripts/utils.sh` script provides `dedupe_macos_loader_path_rpaths` to clean and normalize these search paths using `install_name_tool` `[.ci/scripts/utils.sh:47-84]()`:

```bash
while install_name_tool -delete_rpath @loader_path "${lib_path}" 2>/dev/null; do
  removed=1
done
if [[ "${removed}" == "1" ]]; then
  install_name_tool -add_rpath @loader_path "${lib_path}" || true
fi
```

### Linux RPATH Management

On Linux, `patchelf` (declared as a build dependency in `pyproject.toml` `[pyproject.toml:7]()` and `requirements-dev.txt` `[requirements-dev.txt:6]()`) is used during wheel packaging to adjust ELF `RUNPATH`/`RPATH` entries, ensuring that `_portable_lib.so` can correctly locate linked runtime shared libraries.

Sources: `[.ci/scripts/utils.sh:47-84]()`, `[pyproject.toml:7]`, `[requirements-dev.txt:6]`

---

## 4. Lintrunner and Code Quality Setup

ExecuTorch uses `lintrunner` with rules defined in `.lintrunner.toml` to enforce code formatting and style guidelines across Python, C++, and build scripts `[.lintrunner.toml:1-237]()`.

### Active Linters

*   **UFMT**: Combines `black` and `usort` for automatic Python code formatting `[.lintrunner.toml:33-66]()`. Target Python versions and rules are configured under `[tool.black]` and `[tool.ruff.lint]` in `pyproject.toml` `[pyproject.toml:148-173]()`.
*   **CLANGFORMAT**: Enforces consistent C++ brace and indentation styling across `.h` and `.cpp` files, excluding third-party submodules and Objective-C wrappers `[.lintrunner.toml:67-110]()`.
*   **CPPCHECK**: Performs static analysis on C++ sources with custom arguments and suppressions configured for kernel code and macros `[.lintrunner.toml:111-237]()`.

**Diagram: Linting and Code Quality Validation Pipeline**

```mermaid
graph TD
    subgraph "Lintrunner Adapters [.lintrunner.toml]"
        L_UFMT["UFMT (Black/uSort) [.lintrunner.toml:33]()"]
        L_CFMT["CLANGFORMAT [.lintrunner.toml:67]()"]
        L_CPP["CPPCHECK [.lintrunner.toml:111]()"]
    end

    CODE_PY["Python Files (*.py)"] --> L_UFMT
    CODE_CPP["C++ Files (*.cpp, *.h)"] --> L_CFMT
    CODE_CPP --> L_CPP
    L_UFMT --> PASS["Lint Validation Passed"]
    L_CFMT --> PASS
    L_CPP --> PASS
```

Sources: `[.lintrunner.toml:1-237]`, `[pyproject.toml:148-173]`

---

# Page: Buck2 and Shim Build Layer

# Buck2 and Shim Build Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/check_c10_sync.sh](.ci/scripts/check_c10_sync.sh)
- [.ci/scripts/tests/test_is_aten_target.py](.ci/scripts/tests/test_is_aten_target.py)
- [.ci/scripts/unittest-buck2.sh](.ci/scripts/unittest-buck2.sh)
- [codegen/api/__init__.py](codegen/api/__init__.py)
- [codegen/api/custom_ops.py](codegen/api/custom_ops.py)
- [codegen/api/et_cpp.py](codegen/api/et_cpp.py)
- [codegen/api/types/__init__.py](codegen/api/types/__init__.py)
- [codegen/api/types/signatures.py](codegen/api/types/signatures.py)
- [codegen/api/types/types.py](codegen/api/types/types.py)
- [codegen/api/unboxing.py](codegen/api/unboxing.py)
- [codegen/gen.py](codegen/gen.py)
- [codegen/model.py](codegen/model.py)
- [codegen/parse.py](codegen/parse.py)
- [codegen/targets.bzl](codegen/targets.bzl)
- [codegen/templates/RegisterCodegenUnboxedKernels.cpp](codegen/templates/RegisterCodegenUnboxedKernels.cpp)
- [codegen/templates/RegisterKernels.cpp](codegen/templates/RegisterKernels.cpp)
- [codegen/test/targets.bzl](codegen/test/targets.bzl)
- [codegen/test/test_executorch_custom_ops.py](codegen/test/test_executorch_custom_ops.py)
- [codegen/test/test_executorch_gen.py](codegen/test/test_executorch_gen.py)
- [codegen/test/test_executorch_signatures.py](codegen/test/test_executorch_signatures.py)
- [codegen/test/test_executorch_types.py](codegen/test/test_executorch_types.py)
- [codegen/test/test_executorch_unboxing.py](codegen/test/test_executorch_unboxing.py)
- [codegen/test/test_selective_build.py](codegen/test/test_selective_build.py)
- [codegen/tools/combine_prim_ops_headers.py](codegen/tools/combine_prim_ops_headers.py)
- [codegen/tools/gen_all_oplist.py](codegen/tools/gen_all_oplist.py)
- [codegen/tools/gen_oplist.py](codegen/tools/gen_oplist.py)
- [codegen/tools/gen_selected_prim_ops.py](codegen/tools/gen_selected_prim_ops.py)
- [codegen/tools/targets.bzl](codegen/tools/targets.bzl)
- [codegen/tools/test/test_gen_oplist.py](codegen/tools/test/test_gen_oplist.py)
- [codegen/tools/test/test_gen_selected_prim_ops.py](codegen/tools/test/test_gen_selected_prim_ops.py)
- [devtools/bundled_program/bundled_program.cpp](devtools/bundled_program/bundled_program.cpp)
- [devtools/bundled_program/bundled_program.h](devtools/bundled_program/bundled_program.h)
- [examples/arm/example_modules/prim_ops.py](examples/arm/example_modules/prim_ops.py)
- [examples/portable/custom_ops/custom_ops_2_out.cpp](examples/portable/custom_ops/custom_ops_2_out.cpp)
- [examples/selective_build/targets.bzl](examples/selective_build/targets.bzl)
- [kernels/optimized/lib_defs.bzl](kernels/optimized/lib_defs.bzl)
- [kernels/portable/cpu/targets.bzl](kernels/portable/cpu/targets.bzl)
- [kernels/prim_ops/selective_build_prim_ops.h](kernels/prim_ops/selective_build_prim_ops.h)
- [runtime/core/portable_type/c10/README.md](runtime/core/portable_type/c10/README.md)
- [runtime/core/portable_type/c10/c10/macros/Export.h](runtime/core/portable_type/c10/c10/macros/Export.h)
- [runtime/core/portable_type/c10/c10/macros/Macros.h](runtime/core/portable_type/c10/c10/macros/Macros.h)
- [runtime/core/portable_type/c10/c10/targets.bzl](runtime/core/portable_type/c10/c10/targets.bzl)
- [runtime/core/portable_type/c10/c10/util/BFloat16-inl.h](runtime/core/portable_type/c10/c10/util/BFloat16-inl.h)
- [runtime/core/portable_type/c10/c10/util/BFloat16.h](runtime/core/portable_type/c10/c10/util/BFloat16.h)
- [runtime/core/portable_type/c10/c10/util/Half-inl.h](runtime/core/portable_type/c10/c10/util/Half-inl.h)
- [runtime/core/portable_type/c10/c10/util/Half.h](runtime/core/portable_type/c10/c10/util/Half.h)
- [runtime/core/portable_type/c10/c10/util/TypeSafeSignMath.h](runtime/core/portable_type/c10/c10/util/TypeSafeSignMath.h)
- [runtime/core/portable_type/c10/c10/util/bit_cast.h](runtime/core/portable_type/c10/c10/util/bit_cast.h)
- [runtime/core/portable_type/c10/c10/util/complex.h](runtime/core/portable_type/c10/c10/util/complex.h)
- [runtime/core/portable_type/c10/c10/util/floating_point_utils.h](runtime/core/portable_type/c10/c10/util/floating_point_utils.h)
- [runtime/core/portable_type/c10/c10/util/irange.h](runtime/core/portable_type/c10/c10/util/irange.h)
- [runtime/core/portable_type/c10/torch/headeronly/macros/Export.h](runtime/core/portable_type/c10/torch/headeronly/macros/Export.h)
- [runtime/core/portable_type/c10/torch/headeronly/targets.bzl](runtime/core/portable_type/c10/torch/headeronly/targets.bzl)
- [shim_et/xplat/executorch/build/runtime_wrapper.bzl](shim_et/xplat/executorch/build/runtime_wrapper.bzl)
- [shim_et/xplat/executorch/codegen/codegen.bzl](shim_et/xplat/executorch/codegen/codegen.bzl)
- [shim_et/xplat/executorch/kernels/optimized/lib_defs.bzl](shim_et/xplat/executorch/kernels/optimized/lib_defs.bzl)
- [third-party/gtest_defs.bzl](third-party/gtest_defs.bzl)

</details>



### Purpose and Scope
ExecuTorch supports two primary build systems: **CMake** for open-source (OSS) flexibility and cross-platform embedding, and **Buck2** for large-scale monorepo development within Meta (`fbcode` and `xplat`). The shim build layer located under `shim_et/xplat/executorch` bridges Buck2 abstractions and normalizes target definitions across different environments. This page documents the core build macros (`runtime_wrapper.bzl`, `codegen.bzl`, `env_interface.bzl`), the repository-wide `targets.bzl` convention, and the mechanism for keeping Buck2 and CMake configurations synchronized.

---

## 1. Build Macros and The Shim Layer (`shim_et/xplat/executorch`)

The shim layer defines a unified wrapper around native Buck2 rules, enabling common build logic to execute in both Meta's internal `fbcode`/`xplat` environments and OSS Buck2 setups. 

### Core Components
* **`runtime_wrapper.bzl`**: Exposes the `runtime` struct wrapper (`[shim_et/xplat/executorch/build/runtime_wrapper.bzl:1-27]()`). It provides cross-environment wrappers like `runtime.cxx_library`, `runtime.python_library`, and `runtime.python_binary`.
* **Target Patching (`_patch_executorch_references`)**: Automatically rewrites target paths starting with `//executorch/...` to `//xplat/executorch/...` when operating in xplat mode, and handles static vs. dynamic dependency suffixing (`[shim_et/xplat/executorch/build/runtime_wrapper.bzl:47-83]()`).
* **Build Mode & Platform Flags (`_patch_build_mode_flags`)**: Appends sanitizer flags (ASAN, TSAN, UBSAN), build modes (debug, optimized), and WebAssembly threading flags (`-pthread`, `-matomics`) based on active configuration configs (`[shim_et/xplat/executorch/build/runtime_wrapper.bzl:85-136]()`).
* **ATen Target Detection (`_is_aten_target`)**: Inspects external dependencies (`libtorch`, `c10`, `gmock_aten`) to determine if a target compiles against PyTorch/ATen header definitions (`[shim_et/xplat/executorch/build/runtime_wrapper.bzl:138-171]()`).

```mermaid
graph TD
    subcode ["Code Entity Space"]
        RW["runtime_wrapper.bzl<br/>(runtime.cxx_library)"]
        PER["_patch_executorch_references()"]
        PBF["_patch_build_mode_flags()"]
        IAT["_is_aten_target()"]
    end

    subnl ["Natural Language Space"]
        S1["Define Common Build Target"] --> RW
        RW --> PER
        RW --> PBF
        RW --> IAT
        PER -->|"Rewrite //executorch to //xplat/executorch"| TargetOut["Resolved Buck2 Target"]
        PBF -->|"Inject -D__ET_BUILD_MODE_* & Sanitizers"| TargetOut
        IAT -->|"Detect ATen / libtorch bindings"| TargetOut
    end

    style RW fill:none,stroke:#000,stroke-width:1px
    style PER fill:none,stroke:#000,stroke-width:1px
    style PBF fill:none,stroke:#000,stroke-width:1px
    style IAT fill:none,stroke:#000,stroke-width:1px
```

Sources: `[shim_et/xplat/executorch/build/runtime_wrapper.bzl:1-171]()`

---

##  2. The `targets.bzl` Convention Across the Repository

To prevent code duplication between Meta's internal `TARGETS` files and OSS `BUCK`/`BUILD` files, ExecuTorch enforces a strict directory-level convention:
1. Every shared directory contains a `targets.bzl` file that defines a function named `define_common_targets()` (`[shim_et/xplat/executorch/build/runtime_wrapper.bzl:4-10]()`).
2. Both `TARGETS` (fbcode) and `BUCK`/`BUILD` files load this file and invoke `define_common_targets()` (`[shim_et/xplat/executorch/build/runtime_wrapper.bzl:15-19]()`).

### Example: `c10` and Tool Targets
For instance, the `c10` compatibility layer defines its targets via `define_common_targets()`, handling platform-specific dependencies like Sleef vector libraries (`[runtime/core/portable_type/c10/c10/targets.bzl:54-99]()`):

```python
def define_common_targets():
    runtime.cxx_library(
        name = "aten_headers_for_executorch",
        srcs = [],
        visibility = ["PUBLIC"],
        exported_deps = select({
            "DEFAULT": [],
            "ovr_config//cpu:arm64": [
                "fbsource//third-party/sleef:sleef",
            ] if not runtime.is_oss else [],
        }),
        # ...
    )
```

Similarly, code generation tools under `codegen/tools/` define their python binaries and libraries using this pattern (`[codegen/tools/targets.bzl:11-33]()`):

```python
    runtime.python_binary(
        name = "gen_oplist",
        main_module = "executorch.codegen.tools.gen_oplist",
        deps = [
            ":gen_oplist_lib",
        ],
        package_style = "inplace",
        visibility = ["PUBLIC"],
    )
```

```mermaid
graph TD
    subcode ["Code Entity Space"]
        T_BZL["targets.bzl<br/>(define_common_targets)"]
        RCX["runtime.cxx_library()"]
        RPY["runtime.python_binary()"]
        TARGETS_FILE["TARGETS (fbcode)"]
        BUCK_FILE["BUCK / BUILD (xplat / OSS)"]
    end

    subnl ["Natural Language Space"]
        TARGETS_FILE -->|"load(:targets.bzl)"| T_BZL
        BUCK_FILE -->|"load(:targets.bzl)"| T_BZL
        T_BZL --> RCX
        T_BZL --> RPY
    end

    style T_BZL fill:none,stroke:#000,stroke-width:1px
    style RCX fill:none,stroke:#000,stroke-width:1px
    style RPY fill:none,stroke:#000,stroke-width:1px
    style TARGETS_FILE fill:none,stroke:#000,stroke-width:1px
    style BUCK_FILE fill:none,stroke:#000,stroke-width:1px
```

Sources: `[runtime/core/portable_type/c10/c10/targets.bzl:54-99](), [codegen/tools/targets.bzl:11-33], [shim_et/xplat/executorch/build/runtime_wrapper.bzl:1-27]()`

---

## 3. Codegen Build Integration (`codegen.bzl`)

Operator registration, unboxing logic, and selective build headers are generated at build time using the codegen build layer (`[shim_et/xplat/executorch/codegen/codegen.bzl]()`). 

### Key Macros
* **`et_operator_library`**: Defines operator libraries, extracts primitive operations (`executorch_prim::`) via `_extract_prim_ops_from_lists` (`[shim_et/xplat/executorch/codegen/codegen.bzl:117-196]()`), and manages `selected_operators.yaml` generation.
* **`executorch_generated_lib`**: Compiles generated unboxed kernels, registers operators against `functions.yaml`, and links kernel provider libraries (such as portable or optimized CPU kernels).

Sources: `[shim_et/xplat/executorch/codegen/codegen.bzl:1-202]()`

---

## 4. Keeping Buck2 and CMake Builds in Sync

Because ExecuTorch supports both CMake and Buck2, developers must maintain feature parity across build definitions when adding new sources, headers, or dependencies.

### Synchronization Mechanisms
1. **CI Validation**: Continuous integration scripts such as `.ci/scripts/unittest-buck2.sh` execute target queries and test builds across core runtime, kernels, and backends (`[.ci/scripts/unittest-buck2.sh:13-44]()`):
   ```bash
   buck2 query "//backends/arm/... + //kernels/portable/... + //runtime/..."
   buck2 build //kernels/portable/... //runtime/core/... //runtime/executor:...
   ```
2. **Explicit Target Enumeration**: CMakeLists.txt files explicitly list source files and dependencies mirroring the targets declared in `targets.bzl`. When new `.cpp` or `.h` files are introduced, they must be added to both the CMake `target_sources` command and the corresponding `targets.bzl` file.
3. **Generated Headers**: Codegen tools (`gen.py`, `gen_oplist.py`) are invoked identically by CMake custom commands and Buck2 genrules to ensure C++ function declarations and unboxers are generated with identical contents.

Sources: `[.ci/scripts/unittest-buck2.sh:1-59]()`

---

# Page: EXIR Core System

# EXIR Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/apple/coreml/compiler/torch_ops.py](backends/apple/coreml/compiler/torch_ops.py)
- [backends/apple/coreml/test/test_torch_ops.py](backends/apple/coreml/test/test_torch_ops.py)
- [backends/arm/operator_support/clone_dim_order_support.py](backends/arm/operator_support/clone_dim_order_support.py)
- [backends/arm/test/misc/test_partition_decomposed_quantized_ops.py](backends/arm/test/misc/test_partition_decomposed_quantized_ops.py)
- [backends/arm/test/passes/test_remove_clone_pass.py](backends/arm/test/passes/test_remove_clone_pass.py)
- [backends/cuda/tests/test_device_placement.py](backends/cuda/tests/test_device_placement.py)
- [docs/source/backends-overview.md](docs/source/backends-overview.md)
- [docs/source/backends/cuda/cuda-overview.md](docs/source/backends/cuda/cuda-overview.md)
- [docs/source/backends/tensorrt/tensorrt-overview.md](docs/source/backends/tensorrt/tensorrt-overview.md)
- [exir/backend/canonical_partitioners/group_partitioner.py](exir/backend/canonical_partitioners/group_partitioner.py)
- [exir/backend/test/test_group_partitioner.py](exir/backend/test/test_group_partitioner.py)
- [exir/capture/_config.py](exir/capture/_config.py)
- [exir/passes/BUCK](exir/passes/BUCK)
- [exir/passes/__init__.py](exir/passes/__init__.py)
- [exir/passes/constant_prop_pass.py](exir/passes/constant_prop_pass.py)
- [exir/passes/convert_constant_dim_order_pass.py](exir/passes/convert_constant_dim_order_pass.py)
- [exir/passes/dim_order_ops_registry.py](exir/passes/dim_order_ops_registry.py)
- [exir/passes/legalize_portable_dim_order_pass.py](exir/passes/legalize_portable_dim_order_pass.py)
- [exir/passes/memory_format_ops_pass.py](exir/passes/memory_format_ops_pass.py)
- [exir/passes/propagate_device_config.py](exir/passes/propagate_device_config.py)
- [exir/passes/propagate_device_pass.py](exir/passes/propagate_device_pass.py)
- [exir/passes/scalar_to_tensor_pass.py](exir/passes/scalar_to_tensor_pass.py)
- [exir/program/_program.py](exir/program/_program.py)
- [exir/tests/targets.bzl](exir/tests/targets.bzl)
- [exir/tests/test_legalize_portable_dim_order_pass.py](exir/tests/test_legalize_portable_dim_order_pass.py)
- [exir/tests/test_memory_format_ops_pass.py](exir/tests/test_memory_format_ops_pass.py)
- [exir/tests/test_memory_format_ops_pass_utils.py](exir/tests/test_memory_format_ops_pass_utils.py)
- [exir/tests/test_passes.py](exir/tests/test_passes.py)
- [exir/tests/test_propagate_device_pass.py](exir/tests/test_propagate_device_pass.py)
- [exir/tracer.py](exir/tracer.py)

</details>



## Purpose and Scope

The EXIR (ExecuTorch Intermediate Representation) Core System is the central compilation infrastructure that transforms PyTorch models from their exported form through various optimization and lowering stages to the final ExecuTorch runtime format. This system manages the entire pipeline including graph transformations (`[exir/pass_manager.py]`), memory planning (`[exir/memory_planning.py]()`), verification (`[exir/verification/verifier.py]()`), and serialization (`[exir/emit/_emitter.py]()`).

**Scope**: This document covers the core EXIR compilation pipeline, pass management system, memory planning, emission/serialization, and verification mechanisms. For details on related systems, see:
- [Program Structure and Compilation Flow](#3.1)
- [Graph Transformation Pass System](#3.2)
- [Memory Planning and Allocation](#3.3)
- [Program Emission and Serialization](#3.4)
- [Verification and Dialect System](#3.5)

---

## Program Structure and Compilation Flow

The EXIR system centers around three primary program representations that form a sequential compilation pipeline: `ExportedProgram` (`[torch/export/exported_program.py]()`), `EdgeProgramManager` (`[exir/program/_program.py]()`), and `ExecutorchProgramManager` (`[exir/program/_program.py]()`).

### Core Program Classes and Flow

```mermaid
graph TD
    EP["torch.export.ExportedProgram"]
    EPM["exir.EdgeProgramManager<br/>exir/program/_program.py"]
    EPM_Edge["exir.EdgeProgramManager<br/>(after to_edge transformation)"]
    ExecPM["exir.ExecutorchProgramManager<br/>exir/program/_program.py"]
    
    EP -->|"wrapped by"| EPM
    EPM -->|"to_edge()"| EPM_Edge
    EPM_Edge -->|"to_executorch()"| ExecPM
    
    EPM -->|"contains"| methods["self._methods<br/>(Dict[str, ExportedProgram])"]
    
    ExecPM -->|"generates"| PTE[".pte File<br/>(serialized binary)"]
    ExecPM -->|"contains"| emitter_output["self._emitter_output<br/>(EmitterOutput)"]
```

The compilation flow is driven by two key transformation methods: `to_edge()`, which transforms an `ExportedProgram` from ATen dialect to Edge dialect `[exir/program/_program.py:28-38]()`, and `to_executorch()`, which converts an Edge dialect program to the final ExecuTorch format with memory planning `[exir/program/_program.py:217-224]()`.

For details, see [Program Structure and Compilation Flow](#3.1).

Sources: `[exir/program/_program.py:197-236]()`, `[exir/capture/_config.py:35-53]()`

---

## Graph Transformation Pass System

The EXIR system uses a flexible pass infrastructure based on `torch.fx` to transform graphs through multiple optimization and lowering stages.

### Pass Management Architecture

```mermaid
graph TD
    PassBase["torch.fx.passes.infra.pass_base.PassBase"]
    PassManager["torch.fx.passes.infra.pass_manager.PassManager"]
    ExportPass["exir.pass_base.ExportPass<br/>exir/pass_base.py"]
    
    PassBase -->|extends| ExportPass
    
    ExportPass -->|implements| Methods["call_operator()<br/>call_module()<br/>call_function()"]
    
    PassManager -->|manages| PassList["List[PassType]"]
    PassList -->|contains| ExportPass
    
    Transform["_transform()<br/>exir/program/_program.py"]
    Transform -->|uses| PassManager
```

Key passes include `SpecPropPass` for propagating tensor specifications `[exir/passes/spec_prop_pass.py]()`, `constant_prop_pass` for constant propagation `[exir/passes/constant_prop_pass.py:111-136]()`, and `ToOutVarPass` for converting operators to their functional out-variants `[exir/capture/_config.py:69]()`.

For details, see [Graph Transformation Pass System](#3.2).

Sources: `[exir/program/_program.py:40-51]()`, `[exir/tests/test_passes.py:43-78]()`, `[exir/passes/constant_prop_pass.py:111-136]()`

---

## Memory Planning and Allocation

Memory planning determines the memory layout and allocation strategy for tensors during runtime execution. The system assigns `mem_id` (memory pool) and `mem_offset` (byte offset within pool) to each tensor `[exir/memory_planning.py:70-86]()`.

### Memory Planning Pipeline

```mermaid
graph LR
    Input["torch.fx.GraphModule<br/>with TensorSpec"]
    
    Config["executorch.exir.capture._config.ExecutorchBackendConfig"]
    Config -->|selects| Algo["exir.passes.MemoryPlanningPass<br/>exir/passes/memory_planning_pass.py"]
    
    Input --> Collect["collect_specs_from_nodes()"]
    Collect --> LifeTime["Assign lifetime:<br/>spec.lifetime = [start, end]"]
    
    LifeTime --> AlgoExec["apply_algo()<br/>exir/memory_planning.py"]
    AlgoExec --> Assign["Assign mem_id, mem_offset"]
    
    Assign --> Verify["Verifier.verify_storage_reuse()"]
```

The system defaults to a greedy algorithm that minimizes total memory usage by reusing memory from tensors whose lifetimes have ended `[exir/memory_planning.py:34-37]()`.

For details, see [Memory Planning and Allocation](#3.3).

Sources: `[exir/memory_planning.py:48-145]()`, `[exir/tests/test_memory_planning.py:30-40]`, `[exir/capture/_config.py:60-63]()`

---

## Program Emission and Serialization

The emission system converts the transformed `ExportedProgram` into the ExecuTorch runtime format (`.pte`) by walking the FX graph and generating serialized instructions and values.

### Emitter System

```mermaid
graph TD
    EmitProg["emit_program()<br/>exir/emit/_emitter.py"]
    
    EmitProg --> State["_ProgramState<br/>(constant_buffer, mutable_buffer)"]
    
    State --> EmitMethod["_TopLevelEmitter"]
    
    EmitMethod --> Walk["Walk FX nodes"]
    
    Walk --> EmitValues["_emit_evalue():<br/>Convert to EValue schema"]
    Walk --> EmitInstr["Emit Instruction:<br/>KernelCall/DelegateCall"]
    
    EmitValues --> Serialize["serialize_for_executorch()<br/>exir/exir/_serialize/_serialize.py"]
    EmitInstr --> Serialize
```

The emitter uses `_ProgramState` to manage global state like constant buffers `[exir/emit/_emitter.py:103-136]()` and `EValue` objects to represent runtime values including Tensors, Ints, and Lists `[exir/emit/_emitter.py:50-83]()`.

For details, see [Program Emission and Serialization](#3.4).

Sources: `[exir/emit/_emitter.py:103-136]()`, `[exir/emit/test/test_emit.py:153-178]()`, `[exir/lowered_backend_module.py:153-177]()`

---

## Verification and Dialect System

The EXIR verification system ensures that graphs conform to specific operator dialects (ATen or Edge) and semantic constraints at each stage of the compilation pipeline.

### Dialect Verifiers

| Verifier | Target Dialect | Primary Checks |
|----------|----------------|----------------|
| `EXIRATenDialectVerifier` | ATen Dialect | Core ATen opset, no mutation/view in preserved ops `[exir/verification/verifier.py:84-176]()` |
| `EXIREdgeDialectVerifier` | Edge Dialect | EdgeOpOverload usage, contiguous tensors, dtype validation `[exir/verification/verifier.py:18-24]()` |

The `EdgeOpArgValidator` performs detailed validation of operator arguments to ensure they match the ExecuTorch operator specifications `[exir/verification/arg_validator.py:24-27]()`.

For details, see [Verification and Dialect System](#3.5).

Sources: `[exir/verification/verifier.py:61-188]()`, `[exir/program/test/test_program.py:208-215]()`, `[exir/capture/_config.py:37-53]()`

---

# Page: Program Structure and Compilation Flow

# Program Structure and Compilation Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/apple/coreml/compiler/torch_ops.py](backends/apple/coreml/compiler/torch_ops.py)
- [backends/apple/coreml/test/test_torch_ops.py](backends/apple/coreml/test/test_torch_ops.py)
- [backends/arm/operator_support/clone_dim_order_support.py](backends/arm/operator_support/clone_dim_order_support.py)
- [backends/arm/test/misc/test_partition_decomposed_quantized_ops.py](backends/arm/test/misc/test_partition_decomposed_quantized_ops.py)
- [backends/arm/test/passes/test_remove_clone_pass.py](backends/arm/test/passes/test_remove_clone_pass.py)
- [backends/cuda/tests/test_device_placement.py](backends/cuda/tests/test_device_placement.py)
- [docs/source/backends-overview.md](docs/source/backends-overview.md)
- [docs/source/backends/cuda/cuda-overview.md](docs/source/backends/cuda/cuda-overview.md)
- [docs/source/backends/tensorrt/tensorrt-overview.md](docs/source/backends/tensorrt/tensorrt-overview.md)
- [exir/backend/canonical_partitioners/group_partitioner.py](exir/backend/canonical_partitioners/group_partitioner.py)
- [exir/backend/test/test_group_partitioner.py](exir/backend/test/test_group_partitioner.py)
- [exir/capture/_config.py](exir/capture/_config.py)
- [exir/passes/BUCK](exir/passes/BUCK)
- [exir/passes/__init__.py](exir/passes/__init__.py)
- [exir/passes/constant_prop_pass.py](exir/passes/constant_prop_pass.py)
- [exir/passes/convert_constant_dim_order_pass.py](exir/passes/convert_constant_dim_order_pass.py)
- [exir/passes/dim_order_ops_registry.py](exir/passes/dim_order_ops_registry.py)
- [exir/passes/legalize_portable_dim_order_pass.py](exir/passes/legalize_portable_dim_order_pass.py)
- [exir/passes/memory_format_ops_pass.py](exir/passes/memory_format_ops_pass.py)
- [exir/passes/propagate_device_config.py](exir/passes/propagate_device_config.py)
- [exir/passes/propagate_device_pass.py](exir/passes/propagate_device_pass.py)
- [exir/passes/scalar_to_tensor_pass.py](exir/passes/scalar_to_tensor_pass.py)
- [exir/program/_program.py](exir/program/_program.py)
- [exir/tests/targets.bzl](exir/tests/targets.bzl)
- [exir/tests/test_legalize_portable_dim_order_pass.py](exir/tests/test_legalize_portable_dim_order_pass.py)
- [exir/tests/test_memory_format_ops_pass.py](exir/tests/test_memory_format_ops_pass.py)
- [exir/tests/test_memory_format_ops_pass_utils.py](exir/tests/test_memory_format_ops_pass_utils.py)
- [exir/tests/test_passes.py](exir/tests/test_passes.py)
- [exir/tests/test_propagate_device_pass.py](exir/tests/test_propagate_device_pass.py)
- [exir/tracer.py](exir/tracer.py)

</details>



## Purpose and Scope

This document details the internal architecture of ExecuTorch programs and the compilation pipeline that transforms a standard PyTorch model into an on-device executable binary (`.pte` file). It covers core data structures—specifically `ExportedProgram`, `EdgeProgramManager` (representing edge-dialect programs), and `ExecutorchProgramManager`—along with transformation methods like `to_edge`, `to_edge_transform_and_lower`, and `to_executorch`. It also examines configuration structures (`EdgeCompileConfig` and `ExecutorchBackendConfig`), memory planning, constant propagation, and FlatBuffers emission.

---

## 1. High-Level Compilation Pipeline and Flow

The compilation process translates an eager PyTorch `torch.nn.Module` into a serialized ExecuTorch program through a sequence of lowering stages. The workflow starts with export capture via PyTorch 2 export, converts the ATen-dialect graph into the ExecuTorch Edge dialect, optionally partitions subgraphs for hardware backends, finalizes operator lowering and memory planning, and serializes the result into a `.pte` file.

Title: Compilation Pipeline and Code Entity Flow
```mermaid
graph TD
    Model["torch.nn.Module"] --> TorchExport["torch.export.export()"]
    TorchExport --> Ep["torch.export.ExportedProgram"]
    Ep --> ToEdge["executorch.exir.to_edge()"]
    ToEdge --> EdgeMgr["executorch.exir.EdgeProgramManager"]
    EdgeMgr --> Lower["to_backend() / to_edge_transform_and_lower()"]
    Lower --> ETMgr["executorch.exir.ExecutorchProgramManager"]
    ETMgr --> ToET["ExecutorchProgramManager.to_executorch()"]
    ToET --> Emit["executorch.exir.emit.emit_program()"]
    Emit --> Pte[".pte File"]

    style Ep fill:#f9f9f9
    style EdgeMgr fill:#f9f9f9
    style ETMgr fill:#f9f9f9
```
Sources: [exir/program/_program.py:198-255](), [exir/capture/_config.py:37-140]()

---

## 2. Core Data Structures: `EdgeProgramManager` and `ExecutorchProgramManager`

ExecuTorch represents programs at different abstraction levels using manager classes that encapsulate one or more FX `GraphModule` instances (such as forward and custom methods).

### EdgeProgramManager
Returned by `to_edge()`, `EdgeProgramManager` holds programs represented in the Edge dialect [exir/program/_program.py:198-212](). 
-   **Methods**: Provides access to underlying `ExportedProgram` representations via `.exported_program(method_name)` [exir/program/_program.py:209-212]().
-   **Pass Application**: Allows users to run transformations on edge-dialect graphs via `.transform(*passes)` [exir/program/_program.py:222-225]().

### ExecutorchProgramManager and Lowered Programs
Returned by `.to_executorch()` or `to_edge_transform_and_lower()`, `ExecutorchProgramManager` manages the fully lowered ExecuTorch program [exir/program/_program.py:231-255](). It holds the serialized FlatBuffers byte buffer (`.buffer`), reference to the compiled `Program` schema object, and auxiliary data stores like external weight files (`.ptd`) or delegate blobs [exir/program/_program.py:231-255]().

Title: Core Program Management Entity Relationship
```mermaid
classDiagram
    class EdgeProgramManager {
        +methods: Dict[str, ExportedProgram]
        +exported_program(method_name) ExportedProgram
        +transform(passes) EdgeProgramManager
        +to_backend(partitioner, compile_specs) EdgeProgramManager
        +to_executorch(config) ExecutorchProgramManager
    }
    class ExecutorchProgramManager {
        +buffer: bytes
        +executorch_program: Program
        +exported_program(method_name) ExportedProgram
        +to_executorch(config) ExecutorchProgramManager
    }
    class ExportedProgram {
        <<torch.export>>
        +graph_module: GraphModule
        +graph_signature: ExportGraphSignature
    }

    EdgeProgramManager "1" *-- "many" ExportedProgram : "manages edge graph"
    ExecutorchProgramManager "1" *-- "1" ExportedProgram : "manages lowered graph"
    EdgeProgramManager ..> ExecutorchProgramManager : "lowered via to_executorch()"

    style EdgeProgramManager fill:#f9f9f9
    style ExecutorchProgramManager fill:#f9f9f9
```
Sources: [exir/program/_program.py:198-255]()

---

## 3. Compilation Configuration: `EdgeCompileConfig` and `ExecutorchBackendConfig`

Two primary configuration classes govern how models are validated, transformed, and emitted.

### EdgeCompileConfig
Defined in `exir/capture/_config.py`, `EdgeCompileConfig` controls the transformation from PyTorch's ATen dialect to the ExecuTorch Edge dialect [exir/capture/_config.py:37-53](). Key fields include:
-   `_check_ir_validity`: Toggles strict verification of the resulting intermediate representation against edge dialect specifications [exir/capture/_config.py:40]().
-   `preserve_ops`: A list of operator overloads (`OpOverload`) that must be preserved without decomposition [exir/capture/_config.py:52]().
-   `_core_aten_ops_exception_list`: Temporary exemption list for core ATen ops lacking edge decompositions [exir/capture/_config.py:46-48]().

### ExecutorchBackendConfig
`ExecutorchBackendConfig` controls downstream lowering, memory planning, and code emission [exir/capture/_config.py:56-140](). Key parameters include:
-   `memory_planning_pass`: Specifies the memory allocation strategy (e.g., `MemoryPlanningPass`) [exir/capture/_config.py:61]().
-   `to_out_var_pass`: Converts functional operators to their memory-efficient `.out` variants [exir/capture/_config.py:69]().
-   `remove_view_copy`: Elides static view operations and converts `view_copy` to lightweight runtime views [exir/capture/_config.py:98-101]().
-   `external_constants`: Controls whether weights are embedded inline in the `.pte` file or stored externally (e.g., in `.ptd` files) [exir/capture/_config.py:110]().
-   `enable_non_cpu_memory_planning`: Partitions memory allocations by device (e.g., CPU vs accelerator memory) and inserts explicit device-copy nodes [exir/capture/_config.py:134]().

Sources: [exir/capture/_config.py:37-140]()

---

## 4. Transformations, Lowering, and Delegation Flow

The compilation process provides flexible integration points for hardware backends through graph partitioning and operator replacement.

1.  **`to_edge()`**: Takes a `torch.export.ExportedProgram`, runs decomposition tables, replaces unsupported operators, and converts the graph to the Edge dialect.
2.  **Partitioning (`to_backend` / `Partitioner`)**: Users can apply partitioners (such as `XnnpackPartitioner` or hardware-specific partitioners) to identify subgraphs supported by backends. Partitioners tag nodes with `delegation_tag` and associate them with a `DelegationSpec` containing target backend names and `CompileSpec` entries [exir/tests/test_propagate_device_pass.py:146-168]().
3.  **`to_executorch()`**: Applies final passes, performs memory planning, assigns tensor buffer offsets, converts operations to out-variants, and invokes the emitter.

Sources: [exir/program/_program.py:198-255](), [exir/tests/test_propagate_device_pass.py:146-168]()

---

## 5. Constant Propagation and Memory Planning

During the `to_executorch` lowering phase, ExecuTorch optimizes model footprint and activation memory via dedicated compiler passes.

### Constant Propagation
The constant propagation pass (`constant_prop_pass.py`) evaluates subgraphs with static inputs at compile time [exir/passes/constant_prop_pass.py:111-136](). It detects parameters, buffers, and lifted constants, folding deterministic operations to reduce runtime computation [exir/passes/constant_prop_pass.py:121-136]().

### Memory Planning
ExecuTorch performs static memory planning to minimize peak memory consumption by sharing buffer allocations across tensors with non-overlapping lifetimes [exir/passes/memory_planning_pass.py:238-246]().
-   **Algorithms**: Implements deterministic planners (e.g., greedy and naive allocation strategies) [exir/memory_planning.py:34-37]().
-   **TensorSpec**: Tensors in the graph are decorated with `TensorSpec` metadata containing `mem_id` (identifying memory pools) and `mem_offset` (byte offset within the pool) [exir/memory_planning.py:116-135]().

Sources: [exir/passes/constant_prop_pass.py:111-136](), [exir/passes/memory_planning_pass.py:238-246](), [exir/memory_planning.py:34-135]()

---

## 6. Emission and FlatBuffers Serialization

The final stage of `ExecutorchProgramManager.to_executorch()` serializes the compiled program into a binary format [exir/program/_program.py:231-255]().

1.  **`_ProgramState`**: Gathers all program-level artifacts, including constant weight buffers, mutable activation buffers, and backend delegate binary blobs [exir/emit/_emitter.py:103-135]().
2.  **Instruction Emission**: The `_Emitter` traverses the FX graph to generate sequential execution instructions, including `KernelCall` for portable/optimized CPU operators and `DelegateCall` (`executorch_call_delegate`) for offloaded backend subgraphs [exir/emit/_emitter.py:11-19]().
3.  **FlatBuffers Serialization**: The resulting `Program` struct (defined in `exir/schema.py`) is serialized via `serialize_for_executorch` into a `.pte` container file [exir/program/_program.py:24](), [exir/program/_program.py:77]().

Sources: [exir/program/_program.py:24-77](), [exir/emit/_emitter.py:11-135]()

---

# Page: Graph Transformation Pass System

# Graph Transformation Pass System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/apple/coreml/compiler/torch_ops.py](backends/apple/coreml/compiler/torch_ops.py)
- [backends/apple/coreml/test/test_torch_ops.py](backends/apple/coreml/test/test_torch_ops.py)
- [backends/arm/_passes/remove_permutes_around_elementwise_tosa_ops.py](backends/arm/_passes/remove_permutes_around_elementwise_tosa_ops.py)
- [backends/arm/operator_support/clone_dim_order_support.py](backends/arm/operator_support/clone_dim_order_support.py)
- [backends/arm/test/misc/test_partition_decomposed_quantized_ops.py](backends/arm/test/misc/test_partition_decomposed_quantized_ops.py)
- [backends/arm/test/passes/test_remove_clone_pass.py](backends/arm/test/passes/test_remove_clone_pass.py)
- [backends/arm/test/passes/test_remove_permutes_around_elementwise_tosa_ops.py](backends/arm/test/passes/test_remove_permutes_around_elementwise_tosa_ops.py)
- [backends/arm/test/quantizer/test_tosa_quantizer_validate.py](backends/arm/test/quantizer/test_tosa_quantizer_validate.py)
- [backends/cortex_m/quantizer_reporter.py](backends/cortex_m/quantizer_reporter.py)
- [backends/cuda/tests/test_device_placement.py](backends/cuda/tests/test_device_placement.py)
- [backends/transforms/channels_last_layout.py](backends/transforms/channels_last_layout.py)
- [backends/transforms/channels_last_ops.py](backends/transforms/channels_last_ops.py)
- [backends/transforms/decompose_channels_last_pass.py](backends/transforms/decompose_channels_last_pass.py)
- [backends/transforms/fuse_cascaded_transpose_or_permute_ops.py](backends/transforms/fuse_cascaded_transpose_or_permute_ops.py)
- [backends/transforms/fuse_transpose_or_permute_op_pairs_pass.py](backends/transforms/fuse_transpose_or_permute_op_pairs_pass.py)
- [backends/transforms/permute_pass_utils.py](backends/transforms/permute_pass_utils.py)
- [backends/transforms/postpone_permute_below_squeeze_view.py](backends/transforms/postpone_permute_below_squeeze_view.py)
- [backends/transforms/remove_permutes_around_elementwise_ops.py](backends/transforms/remove_permutes_around_elementwise_ops.py)
- [backends/transforms/replace_nop_transpose_or_permute_with_view.py](backends/transforms/replace_nop_transpose_or_permute_with_view.py)
- [backends/transforms/replace_ops_with_channels_last_variants.py](backends/transforms/replace_ops_with_channels_last_variants.py)
- [backends/transforms/targets.bzl](backends/transforms/targets.bzl)
- [backends/transforms/test/test_channels_last_ops.py](backends/transforms/test/test_channels_last_ops.py)
- [backends/transforms/test/test_decompose_channels_last_pass.py](backends/transforms/test/test_decompose_channels_last_pass.py)
- [backends/transforms/test/test_permute_optimization_passes.py](backends/transforms/test/test_permute_optimization_passes.py)
- [backends/transforms/test/test_replace_ops_with_channels_last_variants.py](backends/transforms/test/test_replace_ops_with_channels_last_variants.py)
- [docs/source/backends-overview.md](docs/source/backends-overview.md)
- [docs/source/backends/cuda/cuda-overview.md](docs/source/backends/cuda/cuda-overview.md)
- [docs/source/backends/tensorrt/tensorrt-overview.md](docs/source/backends/tensorrt/tensorrt-overview.md)
- [exir/backend/canonical_partitioners/group_partitioner.py](exir/backend/canonical_partitioners/group_partitioner.py)
- [exir/backend/test/test_group_partitioner.py](exir/backend/test/test_group_partitioner.py)
- [exir/capture/_config.py](exir/capture/_config.py)
- [exir/dialects/edge/dtype/runner.py](exir/dialects/edge/dtype/runner.py)
- [exir/dialects/edge/dtype/supported.py](exir/dialects/edge/dtype/supported.py)
- [exir/dialects/edge/edge.yaml](exir/dialects/edge/edge.yaml)
- [exir/dialects/edge/op/sample_input.py](exir/dialects/edge/op/sample_input.py)
- [exir/dialects/edge/test/test_edge_ops.py](exir/dialects/edge/test/test_edge_ops.py)
- [exir/dialects/edge/test/test_edge_yaml.py](exir/dialects/edge/test/test_edge_yaml.py)
- [exir/pass_base.py](exir/pass_base.py)
- [exir/passes/BUCK](exir/passes/BUCK)
- [exir/passes/__init__.py](exir/passes/__init__.py)
- [exir/passes/constant_prop_pass.py](exir/passes/constant_prop_pass.py)
- [exir/passes/convert_constant_dim_order_pass.py](exir/passes/convert_constant_dim_order_pass.py)
- [exir/passes/dim_order_ops_registry.py](exir/passes/dim_order_ops_registry.py)
- [exir/passes/legalize_portable_dim_order_pass.py](exir/passes/legalize_portable_dim_order_pass.py)
- [exir/passes/memory_format_ops_pass.py](exir/passes/memory_format_ops_pass.py)
- [exir/passes/propagate_device_config.py](exir/passes/propagate_device_config.py)
- [exir/passes/propagate_device_pass.py](exir/passes/propagate_device_pass.py)
- [exir/passes/quantize_io_pass.py](exir/passes/quantize_io_pass.py)
- [exir/passes/scalar_to_tensor_pass.py](exir/passes/scalar_to_tensor_pass.py)
- [exir/program/_program.py](exir/program/_program.py)
- [exir/program/test/test_program.py](exir/program/test/test_program.py)
- [exir/tests/targets.bzl](exir/tests/targets.bzl)
- [exir/tests/test_arg_validator.py](exir/tests/test_arg_validator.py)
- [exir/tests/test_dynamic_shape_propagation.py](exir/tests/test_dynamic_shape_propagation.py)
- [exir/tests/test_extract_io_quant_params.py](exir/tests/test_extract_io_quant_params.py)
- [exir/tests/test_legalize_portable_dim_order_pass.py](exir/tests/test_legalize_portable_dim_order_pass.py)
- [exir/tests/test_memory_format_ops_pass.py](exir/tests/test_memory_format_ops_pass.py)
- [exir/tests/test_memory_format_ops_pass_utils.py](exir/tests/test_memory_format_ops_pass_utils.py)
- [exir/tests/test_pass_infra.py](exir/tests/test_pass_infra.py)
- [exir/tests/test_passes.py](exir/tests/test_passes.py)
- [exir/tests/test_propagate_device_pass.py](exir/tests/test_propagate_device_pass.py)
- [exir/tests/test_verification.py](exir/tests/test_verification.py)
- [exir/tracer.py](exir/tracer.py)
- [exir/verification/arg_validator.py](exir/verification/arg_validator.py)
- [exir/verification/test/test_verifier.py](exir/verification/test/test_verifier.py)
- [exir/verification/verifier.py](exir/verification/verifier.py)

</details>



## Purpose and Scope

This page documents the pass management architecture of ExecuTorch, covering core classes (`PassManager`, `ExportPass`, `PassBase`), pass ordering across compilation stages, and frequently-used transformation passes (`SpecPropPass`, constant propagation, memory format ops, `PropagateDevicePass`, and `DebugHandleGeneratorPass`). It also details the shared `backends/transforms` library of reusable layout and operator fusion passes. For backend delegation specifics, see page 5. For quantization transformations, see page 4. For the overall EXIR pipeline, see page 3.1.

---

## Pass Infrastructure and Types

ExecuTorch uses a hierarchical pass system built on PyTorch's FX pass infrastructure (`torch.fx.passes.infra.pass_base.PassBase`) [exir/pass_base.py:46-46](). Passes operate on `torch.fx.GraphModule` instances and transform computation graphs through node-level rewriting or structural analysis.

### Core Pass Classes and Architecture

Title: Code Entity Space Bridge for Pass Infrastructure Classes
```mermaid
graph TD
    PB["PassBase<br/>exir/pass_base.py"]
    EP["ExportPass<br/>exir/pass_base.py"]
    PM["PassManager<br/>torch.fx.passes.infra.pass_manager"]
    PR["PassResult<br/>exir/pass_base.py"]

    PB -->|inherits| EP
    PM -->|executes| PB
    PB -->|returns| PR
    EP -->|overrides call_operator| PR
```
Sources: [exir/pass_base.py:46-48](), [exir/program/_program.py:41-43](), [exir/tests/test_passes.py:43-44]()

**Key Components:**
- **`PassBase`**: The abstract base class from `torch.fx.passes.infra.pass_base` defining the execution contract [exir/pass_base.py:46-46]().
- **`ExportPass`**: An ExecuTorch-specific subclass that traverses FX graphs node-by-node, providing visitor hooks such as `call_operator`, `placeholder`, `call_module`, `get_attr`, and `output` [exir/pass_base.py:46-48](), [exir/program/test/test_program.py:187-195]().
- **`PassManager`**: Orchestrates sequential execution of multiple passes with graph validation checks [exir/program/_program.py:100-101](), [exir/program/test/test_program.py:40-40]().
- **`PassResult`**: A data container returned by passes containing the modified `graph_module` and a boolean `modified` flag [exir/tests/test_passes.py:43-44]().

`PassType` is defined as `Union[Callable[[torch.fx.GraphModule], Optional[PassResult]], PassBase]`, allowing pass lists to accept both raw callables and class instances [exir/program/_program.py:41-43](), [exir/pass_base.py:56-56]().

Sources: [exir/pass_base.py:46-56](), [exir/program/_program.py:41-43](), [exir/tests/test_passes.py:43-44]()

---

## Pass Ordering and Execution Lifecycle

Graph passes execute at distinct compilation boundaries, transforming programs from PyTorch ATen dialect down to ExecuTorch edge dialect and finally into optimized runtime representations.

Title: Code Entity Space Bridge for Pass Execution Pipeline
```mermaid
graph TB
    TRANS["_transform()<br/>exir/program/_program.py"]
    EPM["ExportedProgramPassManager<br/>exir/program/_program.py"]
    ORP["OpReplacePass<br/>exir/passes/replace_aten_with_edge_pass.py"]
    SPP["SpecPropPass<br/>exir/passes/spec_prop_pass.py"]
    MPP["MemoryPlanningPass<br/>exir/passes/memory_planning_pass.py"]
    VER["EXIREdgeDialectVerifier<br/>exir/verification/verifier.py"]

    TRANS --> EPM
    EPM --> ORP
    ORP --> SPP
    SPP --> MPP
    MPP --> VER
```
Sources: [exir/program/_program.py:43-165](), [exir/passes/spec_prop_pass.py:1-20](), [exir/passes/memory_planning_pass.py:238-246](), [exir/verification/verifier.py:86-89]()

The `_transform()` function takes variadic pass arguments, wraps them in an `ExportedProgramPassManager`, and executes them sequentially [exir/program/_program.py:141-172](). If modifications occur, graph signatures are updated and verifiers are invoked [exir/program/_program.py:165-172](), [exir/verification/verifier.py:86-89]().

Sources: [exir/program/_program.py:141-172](), [exir/verification/verifier.py:86-89]()

---

## Common Core Transformation Passes

### SpecPropPass (`SpecPropPass`)
`SpecPropPass` evaluates and propagates `TensorSpec` metadata, shapes, and strides across graph nodes [exir/program/_program.py:81-81](), [exir/tests/test_passes.py:80-80](). It ensures that downstream passes and lowering delegates have access to fully resolved tensor type and dimension information.

Sources: [exir/program/_program.py:81-81](), [exir/tests/test_passes.py:80-80]()

### Constant Propagation (`ConstPass` / `constant_prop_pass`)
Constant propagation evaluates expressions with known constant inputs at compile time to reduce runtime compute [exir/passes/constant_prop_pass.py:1-10](). 
- **`get_constant_placeholder_dict`**: Extracts placeholder mappings to actual `torch.Tensor` parameters and buffers [exir/passes/constant_prop_pass.py:111-136]().
- **`is_const`**: Recursively validates if instruction arguments are static primitives or constant nodes [exir/passes/constant_prop_pass.py:63-83]().
- Quantization primitives (`_QUANT_PRIMITIVES_EDGE`) and select size-inflating ops (like `aten.full.default`) are explicitly skipped to prevent excessive binary size growth [exir/passes/constant_prop_pass.py:38-44]().

Sources: [exir/passes/constant_prop_pass.py:1-202]()

### Memory Format and Layout Ops (`MemoryFormatOpsPass`)
`MemoryFormatOpsPass` and related utilities (`LegalizePortableDimOrderPass`, `convert_constant_dim_order_pass`) manage tensor memory layouts and `dim_order` annotations [exir/program/_program.py:48-52](), [exir/passes/__init__.py:46-52](). They ensure compatibility with backend-specific memory formats (e.g., channels-last execution).

Sources: [exir/program/_program.py:48-52](), [exir/passes/__init__.py:46-52]()

### Device Configuration (`PropagateDevicePass` / `PropagateDeviceConfig`)
`PropagateDevicePass` inspects hardware targets and assigns appropriate device placements and configuration metadata to graph nodes, enabling heterogeneous execution across CPU, NPU, and accelerator delegates [exir/program/_program.py:68-69]().

Sources: [exir/program/_program.py:68-69]()

### Debug Handle Generator (`DebugHandleGeneratorPass`)
`DebugHandleGeneratorPass` assigns unique integer identifiers to FX graph nodes [exir/tests/test_passes.py:58-61](). These handles are serialized into the `.pte` container and emitted into `ETDump`, allowing runtime errors and profiling profiles to map back to original source lines [exir/passes/__init__.py:37-37]().

Sources: [exir/tests/test_passes.py:58-61](), [exir/passes/__init__.py:37-37]()

---

## Shared Backends and Transforms Library

ExecuTorch provides a shared library of reusable graph transformation passes located under `backends/transforms/` [backends/transforms/targets.bzl:1-20]() for hardware backends to optimize models prior to lowering.

**Key Passes in `backends/transforms/`:**
- **`AddMmToLinearPass` (`addmm_mm_to_linear.py`)**: Rewrites `addmm` and `mm` patterns into standardized `linear` operations [backends/transforms/targets.bzl:18-34]().
- **`RemovePermutesAroundElementwiseOps` (`remove_permutes_around_elementwise_ops.py`)**: Identifies elementwise operation subgraphs sandwiched between transposition or permutation operators and eliminates redundant permutes [backends/transforms/remove_permutes_around_elementwise_ops.py:26-34]().
- **`FuseCascadedTransposeOrPermuteOps` (`fuse_cascaded_transpose_or_permute_ops.py`)**: Fuses sequential transpose or permute operations into a single combined permutation [backends/transforms/test/test_permute_optimization_passes.py:18-20]().
- **`FuseRmsNormPass` (`fuse_rms_norm.py`)**: Combines subgraphs implementing Root Mean Square Normalization into optimized single-op representations [backends/transforms/targets.bzl:70-83]().

Sources: [backends/transforms/targets.bzl:1-230](), [backends/transforms/remove_permutes_around_elementwise_ops.py:26-34](), [backends/transforms/test/test_permute_optimization_passes.py:18-37]()

---

# Page: Memory Planning and Allocation

# Memory Planning and Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exir/BUCK](exir/BUCK)
- [exir/banked_memory_planning.py](exir/banked_memory_planning.py)
- [exir/emit/_emit_program.py](exir/emit/_emit_program.py)
- [exir/emit/_emitter.py](exir/emit/_emitter.py)
- [exir/emit/test/test_emit.py](exir/emit/test/test_emit.py)
- [exir/inplace_aliasing.py](exir/inplace_aliasing.py)
- [exir/memory_planning.py](exir/memory_planning.py)
- [exir/passes/executorch_prim_ops_registry.py](exir/passes/executorch_prim_ops_registry.py)
- [exir/passes/memory_planning_pass.py](exir/passes/memory_planning_pass.py)
- [exir/passes/spec_prop_pass.py](exir/passes/spec_prop_pass.py)
- [exir/tests/test_banked_memory_planning.py](exir/tests/test_banked_memory_planning.py)
- [exir/tests/test_memory_planning.py](exir/tests/test_memory_planning.py)
- [extension/kernel_util/test/make_boxed_from_unboxed_functor_test.cpp](extension/kernel_util/test/make_boxed_from_unboxed_functor_test.cpp)
- [kernels/aten/targets.bzl](kernels/aten/targets.bzl)
- [kernels/optimized/targets.bzl](kernels/optimized/targets.bzl)
- [kernels/prim_ops/et_copy_index.cpp](kernels/prim_ops/et_copy_index.cpp)
- [kernels/prim_ops/et_view.cpp](kernels/prim_ops/et_view.cpp)
- [kernels/prim_ops/register_prim_ops.cpp](kernels/prim_ops/register_prim_ops.cpp)
- [kernels/prim_ops/targets.bzl](kernels/prim_ops/targets.bzl)
- [kernels/prim_ops/test/prim_ops_test.cpp](kernels/prim_ops/test/prim_ops_test.cpp)
- [kernels/quantized/targets.bzl](kernels/quantized/targets.bzl)
- [runtime/executor/test/executor_test.cpp](runtime/executor/test/executor_test.cpp)
- [runtime/kernel/operator_registry.cpp](runtime/kernel/operator_registry.cpp)
- [runtime/kernel/operator_registry.h](runtime/kernel/operator_registry.h)
- [runtime/kernel/test/operator_registry_test.cpp](runtime/kernel/test/operator_registry_test.cpp)
- [runtime/kernel/test/test_util.h](runtime/kernel/test/test_util.h)

</details>



This page covers the memory planning and allocation subsystem in ExecuTorch. Memory planning determines how tensor data is laid out in physical or virtual memory during execution. It is a vital optimization pass that minimizes peak runtime memory consumption by computing lifetimes and reusing memory storage blocks across tensors whose lifetimes do not overlap.

---

## 1. Overview and Scope

ExecuTorch memory planning bridges high-level model execution semantics and low-level runtime hardware buffers. During the compilation pipeline (specifically when lowering from the Edge dialect to the ExecuTorch dialect), the compiler analyzes every tensor's creation, usage, and destruction. It assigns each tensor a memory pool identifier (`mem_id`), an allocation offset (`mem_offset`), and lifetime bounds. 

The core responsibilities of this subsystem include:
- **Lifetime Analysis**: Tracking instruction-level producer-consumer boundaries across FX graph nodes `[exir/memory_planning.py:48-70]()`.
- **Memory Allocation Algorithms**: Packing non-overlapping tensors efficiently using greedy best-fit or naive sequential strategies `[exir/memory_planning.py:454-652]()`.
- **Mutable Buffer Management**: Coordinating stateful model weights and mutable buffers across graph entry points `[exir/passes/memory_planning_pass.py:85-120]()`.
- **Compile-Time Verification**: Enforcing that tensors sharing memory offsets do not have overlapping execution lifetimes `[exir/memory_planning.py:50-263]()`.
- **Runtime Hierarchical Management**: Instantiating allocators via `HierarchicalAllocator` and `MemoryManager` at runtime `[runtime/core/hierarchical_allocator.h:1-50]()`.

Sources: [exir/memory_planning.py:48-70](), [exir/passes/memory_planning_pass.py:85-120]()

---

## 2. Memory Planning in the Compilation Flow

Memory planning is executed by `MemoryPlanningPass` within `to_executorch()` when transforming an `ExportedProgram` into an `ExecutorchProgram` `[exir/passes/memory_planning_pass.py:30-181]()`.

**Diagram: Memory Planning Compilation Architecture**
```mermaid
graph TB
    subgraph "Natural Space: Compilation Pipeline"
        A["ExportedProgram"] --> B["to_edge()"]
        B --> C["PassManager<br/>(SpecPropPass, ToOutVarPass)"]
        C --> D["MemoryPlanningPass<br/>(exir/passes/memory_planning_pass.py)"]
    end

    subgraph "Code Entity Space: Allocation & Verification"
        D --> E["collect_specs_from_nodes()<br/>(exir/memory_planning.py)"]
        E --> F["apply_algo()<br/>(greedy / naive)"]
        F --> G["Verifier.verify_storage_reuse()<br/>(exir/memory_planning.py)"]
        G --> H["_Emitter<br/>(exir/emit/_emitter.py)"]
    end

    style D fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
```

### Key Compilation Steps
1. **Node Filtering and Inspection**: `collect_specs_from_nodes` gathers all tensor specifications (`TensorSpec`) referenced in the graph `[exir/memory_planning.py:178-190]()`.
2. **Algorithm Execution**: `apply_algo` invokes the selected memory planning algorithm (`greedy` or `naive`) `[exir/memory_planning.py:33-45]()`.
3. **Attribute Assignment**: `TensorSpec` attributes `mem_id` and `mem_offset` are populated with concrete pool indices and byte offsets `[exir/tensor.py:84-93]()`.
4. **Serialization**: The `_Emitter` serializes the planned specs into FlatBuffers `Program` structures `[exir/emit/_emitter.py:50-94]`.

Sources: [exir/passes/memory_planning_pass.py:30-181](), [exir/memory_planning.py:33-45]()

---

## 3. TensorSpec and Memory Attributes

The `TensorSpec` class holds tensor metadata, including memory allocation parameters required by the runtime `[exir/emit/_emitter.py:85-94]()`.

| Attribute | Type | Description |
|-----------|------|-------------|
| `mem_id` | `Optional[int]` | Memory pool identifier (`0` is typically reserved for constants). |
| `mem_offset` | `Optional[int]` | Byte offset within the designated memory pool. |
| `mem_obj_id` | `Optional[int]` | Unique ID for tensors sharing the same storage (e.g., views). |
| `lifetime` | `Tuple[int, int]` | Instruction index range `[start, end]` where the tensor is live. |
| `allocated_memory` | `int` | Total byte footprint including alignment padding. |

**Diagram: TensorSpec Memory Attributes Mapping**
```mermaid
graph LR
    subgraph "Python Data Structure"
    TS["TensorSpec<br/>(exir/tensor.py)"]
    end

    subgraph "Attributes"
    TS --> MI["mem_id: int"]
    TS --> MO["mem_offset: int"]
    TS --> LT["lifetime: Tuple[int, int]"]
    TS --> AM["allocated_memory: int"]
    end

    subgraph "Runtime Consumer"
    HA["HierarchicalAllocator<br/>(runtime/core/hierarchical_allocator.h)"]
    end

    MI --> HA
    MO --> HA
    AM --> HA

    style TS fill:#f9f,stroke:#333,stroke-width:2px
    style HA fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [exir/emit/_emitter.py:85-94](), [exir/memory_planning.py:264-291]()

---

## 4. Memory Planning Algorithms

ExecuTorch provides two main allocation algorithms: `greedy()` and `naive()` `[exir/memory_planning.py:33-45]()`.

### Greedy Algorithm (`greedy`)
The greedy algorithm minimizes peak memory by sorting tensors by their lifetime start instruction. For each tensor, it scans existing allocations in the target memory pool (`mem_id`) to find the smallest suitable gap that satisfies alignment requirements. If no gap fits, the pool size is extended.
- **File & Implementation**: `exir/memory_planning.py:485-652`

### Naive Algorithm (`naive`)
The naive algorithm allocates tensors sequentially back-to-back without storage reuse. This is useful primarily for debugging or as a baseline performance comparison.
- **File & Implementation**: `exir/memory_planning.py:454-482`

**Diagram: Memory Planning Algorithm Flow**
```mermaid
graph TB
    subgraph "Input Processing"
    I["TensorSpecs with Lifetimes"] --> S["Sort by Lifetime Start"]
    end

    subgraph "greedy() Implementation"
    S --> G["Iterate Tensors"]
    G --> F["Find Smallest Gap in Pool"]
    F --> R{"Gap Found?"}
    R -- Yes --> U["Reuse Gap Offset"]
    R -- No --> E["Extend Pool Size & Append"]
    end

    subgraph "naive() Implementation"
    S --> N["Sequential Allocation<br/>(No Reuse)"]
    end

    style G fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [exir/memory_planning.py:33-45](), [exir/memory_planning.py:454-652]()

---

## 5. Mutable Buffer Handling

Stateful models (such as LLMs with KV-caches or models with running statistics) use mutable buffers. Mutable buffers must retain their memory across multiple execution plan invocations.

- **Detection**: `_is_mutable_buffer()` checks if graph input placeholders correspond to mutable buffers defined in the `ExportGraphSignature` `[exir/passes/memory_planning_pass.py:63-78]()`.
- **Pass Integration**: `_insert_mutable_buffer_specs()` collects mutable buffers and ensures they are assigned to reserved memory pools without overlapping transient activation tensors `[exir/passes/memory_planning_pass.py:85-120]()`.

Sources: [exir/passes/memory_planning_pass.py:63-120]()

---

## 6. Verification

The `Verifier` class validates memory planning outcomes before program serialization `[exir/memory_planning.py:50-263]`.

```mermaid
graph TB
    subgraph "Verification Code Structure"
    V["Verifier<br/>(exir/memory_planning.py)"] --> VR["verify_storage_reuse()"]
    VR --> TS["Collect All TensorSpecs"]
    TS --> Pair["Check Every Tensor Pair (lhs, rhs)"]
    Pair --> SO["storage_overlap()"]
    Pair --> LO["lifetime_overlap()"]
    SO --> Check{"Overlap in Storage AND Lifetime?"}
    LO --> Check
    Check -- Yes --> Err["Raise InternalError / Violation"]
    Check -- No --> Pass["Valid Memory Plan"]
    end

    style V fill:#f9f,stroke:#333,stroke-width:2px
    style Check fill:#f9f,stroke:#333,stroke-width:2px
```

- **Storage Overlap**: Two tensors overlap in storage if their `mem_id` matches and their `[mem_offset, mem_offset + allocated_memory]` ranges intersect `[exir/memory_planning.py:134-152]()`.
- **Lifetime Overlap**: Two tensors overlap in execution lifetime if their instruction index intervals intersect `[exir/memory_planning.py:120-132]()`.
- **Assertion**: If both storage and lifetime overlap for distinct tensors not explicitly sharing storage via `mem_obj_id`, `verify_storage_reuse()` flags an error `[exir/memory_planning.py:165-193]()`.

Sources: [exir/memory_planning.py:50-263](), [exir/tests/test_memory_planning.py:38-40]()

---

## 7. Runtime Memory Management

At runtime, memory planned by the compiler is managed by core C++ infrastructure in `executorch::runtime` `[runtime/core/hierarchical_allocator.h:1-50]()`.

- **`HierarchicalAllocator`**: Manages segmented memory pools. It uses the `mem_id` and `mem_offset` fields embedded in the compiled metadata to hand out memory pointers.
- **`MemoryManager`**: A container class holding allocators for constants, activations/non-constants, and temporary scratchpads.
- **`TensorImpl`**: Holds the resolved `data_` pointer and tracks dynamic shape bounds within pre-allocated memory pools `[runtime/core/portable_type/tensor_impl.cpp:73-96]()`.

Sources: [runtime/core/hierarchical_allocator.h:1-50](), [runtime/core/memory_allocator.h:1-40]()

---

# Page: Program Emission and Serialization

# Program Emission and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codegen/tools/test/test_gen_oplist_real_model.py](codegen/tools/test/test_gen_oplist_real_model.py)
- [docs/source/pte-file-format.md](docs/source/pte-file-format.md)
- [exir/BUCK](exir/BUCK)
- [exir/_serialize/_cord.py](exir/_serialize/_cord.py)
- [exir/_serialize/_named_data_store.py](exir/_serialize/_named_data_store.py)
- [exir/_serialize/_program.py](exir/_serialize/_program.py)
- [exir/_serialize/_serialize.py](exir/_serialize/_serialize.py)
- [exir/_serialize/data_serializer.py](exir/_serialize/data_serializer.py)
- [exir/_serialize/test/test_cord.py](exir/_serialize/test/test_cord.py)
- [exir/_serialize/test/test_named_data_store.py](exir/_serialize/test/test_named_data_store.py)
- [exir/_serialize/test/test_program.py](exir/_serialize/test/test_program.py)
- [exir/_serialize/test/test_serialize.py](exir/_serialize/test/test_serialize.py)
- [exir/banked_memory_planning.py](exir/banked_memory_planning.py)
- [exir/emit/_emit_program.py](exir/emit/_emit_program.py)
- [exir/emit/_emitter.py](exir/emit/_emitter.py)
- [exir/emit/test/test_emit.py](exir/emit/test/test_emit.py)
- [exir/inplace_aliasing.py](exir/inplace_aliasing.py)
- [exir/memory_planning.py](exir/memory_planning.py)
- [exir/passes/executorch_prim_ops_registry.py](exir/passes/executorch_prim_ops_registry.py)
- [exir/passes/memory_planning_pass.py](exir/passes/memory_planning_pass.py)
- [exir/passes/spec_prop_pass.py](exir/passes/spec_prop_pass.py)
- [exir/tests/test_banked_memory_planning.py](exir/tests/test_banked_memory_planning.py)
- [exir/tests/test_memory_planning.py](exir/tests/test_memory_planning.py)
- [exir/version.py](exir/version.py)
- [extension/data_loader/test/buffer_data_loader_test.cpp](extension/data_loader/test/buffer_data_loader_test.cpp)
- [extension/flat_tensor/flat_tensor_data_map.cpp](extension/flat_tensor/flat_tensor_data_map.cpp)
- [extension/flat_tensor/flat_tensor_data_map.h](extension/flat_tensor/flat_tensor_data_map.h)
- [extension/flat_tensor/serialize/flat_tensor.fbs](extension/flat_tensor/serialize/flat_tensor.fbs)
- [extension/flat_tensor/serialize/flat_tensor_header.cpp](extension/flat_tensor/serialize/flat_tensor_header.cpp)
- [extension/flat_tensor/serialize/flat_tensor_header.h](extension/flat_tensor/serialize/flat_tensor_header.h)
- [extension/flat_tensor/serialize/flat_tensor_schema.py](extension/flat_tensor/serialize/flat_tensor_schema.py)
- [extension/flat_tensor/serialize/serialize.cpp](extension/flat_tensor/serialize/serialize.cpp)
- [extension/flat_tensor/serialize/serialize.h](extension/flat_tensor/serialize/serialize.h)
- [extension/flat_tensor/serialize/serialize.py](extension/flat_tensor/serialize/serialize.py)
- [extension/flat_tensor/serialize/targets.bzl](extension/flat_tensor/serialize/targets.bzl)
- [extension/flat_tensor/targets.bzl](extension/flat_tensor/targets.bzl)
- [extension/flat_tensor/test/flat_tensor_data_map_test.cpp](extension/flat_tensor/test/flat_tensor_data_map_test.cpp)
- [extension/flat_tensor/test/flat_tensor_header_test.cpp](extension/flat_tensor/test/flat_tensor_header_test.cpp)
- [extension/flat_tensor/test/targets.bzl](extension/flat_tensor/test/targets.bzl)
- [extension/flat_tensor/test/test_serialize.cpp](extension/flat_tensor/test/test_serialize.cpp)
- [extension/flat_tensor/test/test_serialize.py](extension/flat_tensor/test/test_serialize.py)
- [extension/kernel_util/test/make_boxed_from_unboxed_functor_test.cpp](extension/kernel_util/test/make_boxed_from_unboxed_functor_test.cpp)
- [extension/training/module/test/state_dict_util_test.cpp](extension/training/module/test/state_dict_util_test.cpp)
- [extension/training/module/test/targets.bzl](extension/training/module/test/targets.bzl)
- [kernels/aten/targets.bzl](kernels/aten/targets.bzl)
- [kernels/optimized/targets.bzl](kernels/optimized/targets.bzl)
- [kernels/prim_ops/et_copy_index.cpp](kernels/prim_ops/et_copy_index.cpp)
- [kernels/prim_ops/et_view.cpp](kernels/prim_ops/et_view.cpp)
- [kernels/prim_ops/register_prim_ops.cpp](kernels/prim_ops/register_prim_ops.cpp)
- [kernels/prim_ops/targets.bzl](kernels/prim_ops/targets.bzl)
- [kernels/prim_ops/test/prim_ops_test.cpp](kernels/prim_ops/test/prim_ops_test.cpp)
- [kernels/quantized/targets.bzl](kernels/quantized/targets.bzl)
- [runtime/core/data_loader.h](runtime/core/data_loader.h)
- [runtime/core/freeable_buffer.h](runtime/core/freeable_buffer.h)
- [runtime/core/named_data_map.h](runtime/core/named_data_map.h)
- [runtime/core/test/freeable_buffer_test.cpp](runtime/core/test/freeable_buffer_test.cpp)
- [runtime/executor/program_validation.cpp](runtime/executor/program_validation.cpp)
- [runtime/executor/program_validation.h](runtime/executor/program_validation.h)
- [runtime/executor/pte_data_map.cpp](runtime/executor/pte_data_map.cpp)
- [runtime/executor/pte_data_map.h](runtime/executor/pte_data_map.h)
- [runtime/executor/test/executor_test.cpp](runtime/executor/test/executor_test.cpp)
- [runtime/executor/test/program_validation_test.cpp](runtime/executor/test/program_validation_test.cpp)
- [runtime/executor/test/pte_data_map_test.cpp](runtime/executor/test/pte_data_map_test.cpp)
- [runtime/kernel/operator_registry.cpp](runtime/kernel/operator_registry.cpp)
- [runtime/kernel/operator_registry.h](runtime/kernel/operator_registry.h)
- [runtime/kernel/test/operator_registry_test.cpp](runtime/kernel/test/operator_registry_test.cpp)
- [runtime/kernel/test/test_util.h](runtime/kernel/test/test_util.h)
- [schema/extended_header.cpp](schema/extended_header.cpp)
- [schema/extended_header.h](schema/extended_header.h)
- [schema/test/extended_header_test.cpp](schema/test/extended_header_test.cpp)
- [schema/test/test_schema.py](schema/test/test_schema.py)
- [test/size_test.cpp](test/size_test.cpp)

</details>



## Purpose and Scope

This document describes the emission and serialization system that transforms an `ExportedProgram` (in Edge dialect, after memory planning) into a serialized `.pte` (PyTorch ExecuTorch) binary file. This process converts the graph module representation into a low-level instruction-based format encoded using FlatBuffers.

For information about the compilation pipeline leading up to emission, see [exir/program/_program.py](). For memory planning that occurs before emission, see [exir/memory_planning.py:1-55]().

Sources: [exir/memory_planning.py:1-55]()

## Overview

The emission and serialization process consists of two main stages:

1.  **Emission**: Converting the FX graph into an instruction-based intermediate representation (`Program` schema objects) using the `_Emitter` and `_ProgramState` classes [exir/emit/_emitter.py:7-26]().
2.  **Serialization**: Encoding the `Program` using FlatBuffers into a binary `.pte` file via serialization utilities [exir/_serialize/_serialize.py:20-25]().

### High-Level Flow

Title: "Emission and Serialization Data Flow"
```mermaid
graph TB
    EP["ExportedProgram"]
    ETProg["ExecutorchProgramManager"]
    Buffer["buffer property"]
    
    EmitFunc["emit_program()"]
    EmitOut["Program Schema Object"]
    
    Serialize["serialize_for_executorch()"]
    Cord["Cord Binary"]
    PTEFile[".pte File"]
    
    EP --> ETProg
    ETProg --> Buffer
    Buffer --> EmitFunc
    EmitFunc --> EmitOut
    EmitOut --> Serialize
    Serialize --> Cord
    Cord --> PTEFile
    
    EmitFunc -.-> Emitter["_Emitter<br/>exir/emit/_emitter.py"]
    EmitFunc -.-> PState["_ProgramState<br/>exir/emit/_emitter.py"]
    EmitFunc -.-> EState["_EmitterState<br/>exir/emit/_emitter.py"]
```

Sources: [exir/emit/_emitter.py:7-26](), [exir/emit/_emitter.py:103-158]()

## Core Components

### Class Hierarchy and State Management

Title: "Core Emission Entities and Code Mapping"
```mermaid
graph TB
    subgraph StateManagement["State Management Classes"]
        PState["_ProgramState<br/>exir/emit/_emitter.py"]
        EState["_EmitterState<br/>exir/emit/_emitter.py"]
        
        PState --> ConstBuf["constant_buffer"]
        PState --> MutBuf["mutable_buffer"]
        PState --> DelegateData["backend_delegate_data"]
        PState --> Specs["allocated_specs"]
        
        EState --> Values["values: List[EValue]"]
        EState --> Ops["operators: List[Operator]"]
        EState --> Delegates["delegates: List[BackendDelegate]"]
    end
    
    subgraph EmissionEngine["Emission Engine"]
        Emitter["_Emitter<br/>exir/emit/_emitter.py"]
        RunCall["run()"]
        EmitNode["placeholder / call_function / output"]
        
        Emitter --> RunCall
        Emitter --> EmitNode
    end
    
    PState -.-> Emitter
    EState -.-> Emitter
```

Sources: [exir/emit/_emitter.py:103-161]()

### _ProgramState

`_ProgramState` stores data shared across all methods in a multi-entry-point program [exir/emit/_emitter.py:103-110]().

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `allocated_specs` | `List[TensorSpec]` | Tensor specifications with memory allocations [exir/emit/_emitter.py:112-113]() |
| `constant_buffer` | `List[Buffer]` | Constant tensor data storage (index 0 reserved) [exir/emit/_emitter.py:119-120]() |
| `mutable_buffer` | `List[Buffer]` | Mutable tensor initial states (index 0 reserved) [exir/emit/_emitter.py:121-122]() |
| `backend_delegate_data` | `List[BackendDelegateInlineData]` | Serialized delegate payloads [exir/emit/_emitter.py:124-125]() |
| `cached_spec_hash_values` | `Dict[str, int]` | Deduplication lookup for constant tensors [exir/emit/_emitter.py:116-117]() |

Sources: [exir/emit/_emitter.py:103-137]()

### _EmitterState

`_EmitterState` tracks ephemeral state local to a single execution plan or subgraph [exir/emit/_emitter.py:138-144]().

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `values` | `List[EValue]` | All values in the execution plan [exir/emit/_emitter.py:146-146]() |
| `operators` | `List[Operator]` | Unique operators used in the execution plan [exir/emit/_emitter.py:147-147]() |
| `delegates` | `List[BackendDelegate]` | Backend delegate references [exir/emit/_emitter.py:148-148]() |
| `operator_cache` | `Dict[Tuple[str, str], int]` | Maps operator name and overload to index [exir/emit/_emitter.py:149-149]() |

Sources: [exir/emit/_emitter.py:138-161]()

## Emission Process

The `_Emitter` class extends `torch.fx.Interpreter` and processes graph nodes (`placeholder`, `call_function`, `output`) to emit low-level instructions [exir/emit/_emitter.py:7-26](). During emission, operations are checked against operator registries, arguments are translated into `EValue` instances, and instructions such as `KernelCall`, `DelegateCall`, or `MoveCall` are constructed [exir/emit/_emitter.py:61-74]().

Sources: [exir/emit/_emitter.py:7-26](), [exir/emit/_emitter.py:61-74]()

## EValue System and Tensor Serialization

All runtime values are represented as `EValue` union structures corresponding to the FlatBuffers schema definitions [exir/emit/_emitter.py:65-84](). Tensors are serialized based on whether they are constants, memory-planned activations (`mem_id` and `mem_offset`), or mutable buffers [exir/emit/_emitter.py:389-434]().

Sources: [exir/emit/_emitter.py:65-84](), [exir/emit/_emitter.py:389-434]()

## Serialization to FlatBuffers and Named Data Store

After emission, the `Program` object is serialized into a binary `.pte` file using FlatBuffers serialization routines [exir/_serialize/_serialize.py:20-25](). 

The `NamedDataStore` class manages arbitrary data blobs (such as backend weights or compiled delegate artifacts) that can be bundled into the PTE or written to external files (`.ptd`) via the `flat_tensor` extension [exir/_serialize/_named_data_store.py:57-78](), [extension/flat_tensor/serialize/serialize.py:54-76](). At runtime, external flat tensors are loaded and parsed via `FlatTensorDataMap` [extension/flat_tensor/flat_tensor_data_map.cpp:147-162]().

Sources: [exir/_serialize/_named_data_store.py:57-78](), [extension/flat_tensor/serialize/serialize.py:54-76](), [extension/flat_tensor/flat_tensor_data_map.cpp:147-162]()

---

# Page: Verification and Dialect System

# Verification and Dialect System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/arm/test/quantizer/test_tosa_quantizer_validate.py](backends/arm/test/quantizer/test_tosa_quantizer_validate.py)
- [backends/cortex_m/quantizer_reporter.py](backends/cortex_m/quantizer_reporter.py)
- [docs/source/compiler-delegate-and-partitioner.md](docs/source/compiler-delegate-and-partitioner.md)
- [exir/backend/backend_api.py](exir/backend/backend_api.py)
- [exir/backend/backend_details.py](exir/backend/backend_details.py)
- [exir/backend/test/BUCK](exir/backend/test/BUCK)
- [exir/backend/test/backend_with_compiler_demo.py](exir/backend/test/backend_with_compiler_demo.py)
- [exir/backend/test/test_delegate_scratch.py](exir/backend/test/test_delegate_scratch.py)
- [exir/backend/test/test_lowered_backend_module.py](exir/backend/test/test_lowered_backend_module.py)
- [exir/dialects/_ops.py](exir/dialects/_ops.py)
- [exir/dialects/edge/dtype/runner.py](exir/dialects/edge/dtype/runner.py)
- [exir/dialects/edge/dtype/supported.py](exir/dialects/edge/dtype/supported.py)
- [exir/dialects/edge/edge.yaml](exir/dialects/edge/edge.yaml)
- [exir/dialects/edge/op/sample_input.py](exir/dialects/edge/op/sample_input.py)
- [exir/dialects/edge/test/test_edge_ops.py](exir/dialects/edge/test/test_edge_ops.py)
- [exir/dialects/edge/test/test_edge_yaml.py](exir/dialects/edge/test/test_edge_yaml.py)
- [exir/lowered_backend_module.py](exir/lowered_backend_module.py)
- [exir/pass_base.py](exir/pass_base.py)
- [exir/passes/quantize_io_pass.py](exir/passes/quantize_io_pass.py)
- [exir/print_program.py](exir/print_program.py)
- [exir/program/test/test_program.py](exir/program/test/test_program.py)
- [exir/serde/export_serialize.py](exir/serde/export_serialize.py)
- [exir/serde/schema.py](exir/serde/schema.py)
- [exir/serde/serialize.py](exir/serde/serialize.py)
- [exir/tests/test_arg_validator.py](exir/tests/test_arg_validator.py)
- [exir/tests/test_dynamic_shape_propagation.py](exir/tests/test_dynamic_shape_propagation.py)
- [exir/tests/test_extract_io_quant_params.py](exir/tests/test_extract_io_quant_params.py)
- [exir/tests/test_pass_infra.py](exir/tests/test_pass_infra.py)
- [exir/tests/test_serde.py](exir/tests/test_serde.py)
- [exir/tests/test_verification.py](exir/tests/test_verification.py)
- [exir/verification/arg_validator.py](exir/verification/arg_validator.py)
- [exir/verification/test/test_verifier.py](exir/verification/test/test_verifier.py)
- [exir/verification/verifier.py](exir/verification/verifier.py)
- [pytest-windows.ini](pytest-windows.ini)
- [runtime/core/device_allocator.cpp](runtime/core/device_allocator.cpp)
- [runtime/core/device_allocator.h](runtime/core/device_allocator.h)
- [runtime/core/test/device_allocator_test.cpp](runtime/core/test/device_allocator_test.cpp)

</details>



## Purpose and Scope

The verification system ensures that graphs conform to specific intermediate representation (IR) dialects at different stages of the EXIR compilation pipeline. This document covers:

- **ATen dialect verification**: Validates that operators are in the Core ATen opset using `EXIRATenDialectVerifier` [exir/verification/verifier.py:107-127]().
- **Edge dialect verification**: Validates tensor layouts, memory formats, operator arguments, and Edge-specific constraints via `EXIREdgeDialectVerifier` [exir/verification/verifier.py:23]().
- **SpecViolationError**: Exception mechanism for reporting dialect violations [exir/verification/verifier.py:35]().
- **Operator Validation**: The `EdgeOpArgValidator` and its role in ensuring dtype and argument consistency [exir/verification/verifier.py:27-30]().
- **Edge Operator Spec**: How `edge.yaml` [exir/dialects/edge/edge.yaml]() defines the valid operator set.
- **Serialization and Deserialization (`exir/serde`)**: How exported programs, graph modules, and custom dialect operators are serialized and persisted using `exir/serde/serialize.py` [exir/serde/serialize.py:1-50]() and `exir/serde/export_serialize.py` [exir/serde/export_serialize.py:113-119]().

## Dialect System Overview

The EXIR system uses two main IR dialects that graphs pass through during compilation:

| Dialect | Opset Namespace | Primary Verifier | Stage |
|:---|:---|:---|:---|
| **ATen Dialect** | `torch.ops.aten.*` | `EXIRATenDialectVerifier` [exir/verification/verifier.py:107-127]() | After `torch.export` |
| **Edge Dialect** | `executorch.exir.dialects.edge._ops.*` | `EXIREdgeDialectVerifier` [exir/verification/verifier.py:23]() | After `to_edge()` |

### Compilation and Verification Flow

The following diagram illustrates how verification classes integrate into the transformation pipeline, bridging code entity names with system execution stages.

```mermaid
graph TD
    subgraph PyTorchSpace["PyTorch Space"]
        TorchModule["torch.nn.Module"] --> ExportCall["torch.export.export()"]
        ExportCall --> ATenEP["ExportedProgram (ATen Dialect)"]
    end

    subgraph EXIRToEdgeStage["EXIR to_edge Stage"]
        ATenEP --> VerifierATen["EXIRATenDialectVerifier()"]
        VerifierATen --> PassManagerSys["PassManager / Transformations"]
        PassManagerSys --> VerifierEdge["EXIREdgeDialectVerifier()"]
        VerifierEdge --> EdgeManager["EdgeProgramManager"]
    end

    subgraph EXIRSerialization["EXIR Serde & Emission"]
        EdgeManager --> ToExec["to_executorch()"]
        ToExec --> SerdeSerialize["GraphModuleSerializer / serialize()"]
        SerdeSerialize --> PTEFile[".pte FlatBuffers Binary"]
    end

    VerifierATen -- "SpecViolationError" --> FailState["Compilation Failed"]
    VerifierEdge -- "SpecViolationError" --> FailState
```
Sources: [exir/program/test/test_program.py:32](), [exir/verification/verifier.py:35](), [exir/serde/serialize.py:60-96]()

## ATen Dialect Verification

The `EXIRATenDialectVerifier` ensures that graphs exported from PyTorch use only operators from the Core ATen opset, which is the canonical, stable set of operators suitable for compilation [exir/verification/verifier.py:107-127]().

### Core ATen Opset Checking

The verifier checks every `call_function` node in the graph module. An operator is valid if it meets any of the following criteria:
1. It is part of the core aten opset or exception list managed by `_EXIRATenDialectVerifier._get_core_aten_ops_exception_list()` [exir/verification/verifier.py:136-152]().
2. It is explicitly listed in `EdgeCompileConfig.preserve_ops` [exir/verification/verifier.py:124-125]().

**ATen Validation Logic**

```mermaid
graph LR
    Node["torch.fx.Node"] --> IsAten{"Namespace == 'aten'?"}
    IsAten -- "No" --> Valid["Valid (Custom/Backend Op)"]
    IsAten -- "Yes" --> InException{"In _get_core_aten_ops_exception_list()?"}
    InException -- "Yes" --> Valid
    InException -- "No" --> InPreserve{"In preserve_ops?"}
    InPreserve -- "Yes" --> IsView{"Is Op.is_view?"}
    IsView -- "Yes" --> Invalid["Invalid (Cannot preserve views)"]
    IsView -- "No" --> Valid
    InPreserve -- "No" --> IsCore{"Has Core Tag?"}
    IsCore -- "Yes" --> Valid
    IsCore -- "No" --> Invalid
```
Sources: [exir/verification/verifier.py:136-172](), [exir/capture/_config.py:32-35]()

## Edge Dialect Verification and Operator Validation

The `EXIREdgeDialectVerifier` performs stricter checks required for on-device execution. It ensures that the graph has been properly lowered from ATen to Edge ops and satisfies backend constraints.

### Edge Dialect Constraints

| Constraint | Implementation | Description |
|:---|:---|:---|
| **Contiguity** | `_check_tensors_are_contiguous` | All parameters and buffers must be contiguous [exir/verification/verifier.py:45-53](). |
| **Dtype Consistency** | `EdgeOpArgValidator` | Ensures operator inputs and outputs have matching dtypes to avoid implicit promotion [exir/verification/verifier.py:27-30](). |
| **Memory Layout** | `_check_valid_dim_order_ops` | Validates that `dim_order_ops` are only used when appropriate (e.g., matching the `use_dim_order` flag) [exir/verification/verifier.py:75-82](). |
| **Operator Set** | `EXIREdgeDialectVerifier` | Ensures nodes call `executorch.exir.dialects.edge` operators and handles `EdgeOpOverload` types [exir/verification/verifier.py:18-23](). |

### Operator Argument Validation

The `EdgeOpArgValidator` uses a "Fake Mode" execution strategy to validate the graph. It intercepts operator calls and checks for specification violations like mismatched dtypes [exir/verification/verifier.py:27-30]().

**EdgeOpArgValidator Data Flow**

```mermaid
graph TD
    subgraph VerificationContext["Verification Context"]
        GM["torch.fx.GraphModule"]
        FakeMode["FakeTensorMode"]
        Validator["EdgeOpArgValidator"]
    end

    GM -- "Iterate Nodes" --> Validator
    Validator -- "Run Node with Fake Inputs" --> Dispatch["__torch_dispatch__"]
    Dispatch -- "Check Dtypes" --> Result{"Match?"}
    Result -- "No" --> Error["Record SpecViolationError"]
    Result -- "Yes" --> Continue["Continue execution"]
```
Sources: [exir/verification/verifier.py:27-30](), [exir/verification/arg_validator.py:1-()]()

Sources: [exir/verification/verifier.py:27-30](), [exir/verification/arg_validator.py:1-()]()

## The edge.yaml Operator Spec

The Edge dialect is defined by a YAML specification file (`exir/dialects/edge/edge.yaml`). This file defines the "out-variant" operators that ExecuTorch supports.

- **Purpose**: Acts as the source of truth for the Edge dialect opset.
- **Lowering**: During `to_edge()`, various passes transform functional ATen ops into Edge out-variant `EdgeOpOverload` ops [exir/program/_program.py:199-201]().
- **Validation**: The `EXIREdgeDialectVerifier` checks that operators in the graph are members of the valid Edge opset using `EdgeOpOverload` wrappers [exir/verification/test/test_verifier.py:34-39]().

Sources: [exir/dialects/edge/edge.yaml](), [exir/program/test/test_program.py:199](), [exir/verification/test/test_verifier.py:34-39]()

## Serialization and Deserialization (`exir/serde`)

The `exir/serde` package provides robust serialization and deserialization for export programs, graph modules, and edge dialects. Because standard PyTorch export serialization does not natively capture all EXIR dialects or `EdgeOpOverload` representations, ExecuTorch implements a custom serialization layer [exir/serde/export_serialize.py:10-12]().

### Serialization Architecture

```mermaid
graph TD
    subgraph ExportedProgramSpace["ExportedProgram Space"]
        EP["ExportedProgram / EdgeProgramManager"] --> GraphMod["GraphModule"]
    end

    subgraph SerdeSystem["exir/serde Layer"]
        GraphMod --> GMS["GraphModuleSerializer"]
        GMS --> OpSerialize["serialize_operator(target)"]
        OpSerialize --> CheckEdgeOp{"Is EdgeOpOverload?"}
        CheckEdgeOp -- "Yes" --> RemapEdge["Map to executorch.exir.dialects.edge.ops"]
        CheckEdgeOp -- "No" --> StandardSerde["Standard torch._export.serde"]
    end

    subgraph ArtifactOutput["Serialized Artifacts"]
        RemapEdge --> JSONBytes["JSON / Serialized Bytes"]
        StandardSerde --> JSONBytes
    end
```
Sources: [exir/serde/serialize.py:60-96](), [exir/serde/export_serialize.py:1-120]()

### Key Serde Components
- **`GraphModuleSerializer`**: Extends PyTorch's base graph module serializer to handle custom ExecuTorch nodes such as `memory.alloc`, `executorch_call_delegate`, and `EdgeOpOverload` [exir/serde/serialize.py:60-137]().
- **`serialize_operator`**: Inspects target callables, mapping `executorch.exir.dialects.edge` namespaces correctly into persistent schema identifiers [exir/serde/serialize.py:69-96]().
- **Metadata and Debug Handles**: Preserves debug handles (`debug_handle`) and source node mappings (`from_node`) during serialization to support runtime profiling and inspection tools [exir/serde/serialize.py:152-164]().

Sources: [exir/serde/serialize.py:60-164](), [exir/serde/export_serialize.py:60-120]()

## SpecViolationError and Configuration

### Error Handling

When a verifier detects an inconsistency, it raises a `SpecViolationError` [exir/verification/verifier.py:35](). This error includes:
- The name of the violating operator.
- The specific node in the graph.
- A description of the spec violation (such as non-contiguous tensors or invalid argument types).

### Configuration via EdgeCompileConfig

Users can control the strictness of the verification system using `EdgeCompileConfig` [exir/capture/_config.py:32-35]().

| Flag | Role |
|:---|:---|
| `_check_ir_validity` | Global toggle for verification. |
| `_core_aten_ops_exception_list` | List of `OpOverload` to ignore during ATen verification [exir/verification/verifier.py:136-150](). |
| `preserve_ops` | List of ops to prevent from being decomposed [exir/verification/verifier.py:124-125](). |

Sources: [exir/capture/_config.py:32-35](), [exir/verification/verifier.py:107-150]()

## Summary of Key Components

| Class/Function | File | Role |
|:---|:---|:---|
| `EXIRATenDialectVerifier` | [exir/verification/verifier.py:107]() | Validates Core ATen conformance. |
| `EXIREdgeDialectVerifier` | [exir/verification/verifier.py:23]() | Validates Edge IR constraints. |
| `EdgeOpArgValidator` | [exir/verification/arg_validator.py:25]() | Checks for dtype and shape consistency. |
| `SpecViolationError` | [exir/verification/verifier.py:35]() | Standard exception for dialect errors. |
| `GraphModuleSerializer` | [exir/serde/serialize.py:60]() | Serializes graph modules with ExecuTorch edge ops. |
| `EdgeCompileConfig` | [exir/capture/_config.py:32]() | Configures verifier and capture behavior. |

Sources: [exir/verification/verifier.py:23-150](), [exir/serde/serialize.py:60-96](), [exir/capture/_config.py:32-35]()

---

# Page: Quantization Systems

# Quantization Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/arm/_passes/normalize_while_initial_args_pass.py](backends/arm/_passes/normalize_while_initial_args_pass.py)
- [backends/arm/common/annotation_meta.py](backends/arm/common/annotation_meta.py)
- [backends/arm/quantizer/arm_quantizer.py](backends/arm/quantizer/arm_quantizer.py)
- [backends/arm/quantizer/arm_quantizer_utils.py](backends/arm/quantizer/arm_quantizer_utils.py)
- [backends/arm/quantizer/quantization_config.py](backends/arm/quantizer/quantization_config.py)
- [backends/arm/quantizer/quantizer_support.py](backends/arm/quantizer/quantizer_support.py)
- [backends/arm/test/misc/test_int64.py](backends/arm/test/misc/test_int64.py)
- [backends/arm/test/misc/test_quant_custom_meta.py](backends/arm/test/misc/test_quant_custom_meta.py)
- [backends/arm/test/misc/test_rescale_range.py](backends/arm/test/misc/test_rescale_range.py)
- [backends/arm/test/misc/test_shared_qspecs.py](backends/arm/test/misc/test_shared_qspecs.py)
- [backends/arm/test/models/test_nn_functional.py](backends/arm/test/models/test_nn_functional.py)
- [backends/arm/test/models/test_torch_functions.py](backends/arm/test/models/test_torch_functions.py)
- [backends/arm/test/ops/test_alias_copy.py](backends/arm/test/ops/test_alias_copy.py)
- [backends/arm/test/ops/test_arange.py](backends/arm/test/ops/test_arange.py)
- [backends/arm/test/ops/test_as_strided_copy.py](backends/arm/test/ops/test_as_strided_copy.py)
- [backends/arm/test/ops/test_eye.py](backends/arm/test/ops/test_eye.py)
- [backends/arm/test/ops/test_log1p.py](backends/arm/test/ops/test_log1p.py)
- [backends/arm/test/ops/test_ones.py](backends/arm/test/ops/test_ones.py)
- [backends/arm/test/ops/test_while.py](backends/arm/test/ops/test_while.py)
- [backends/arm/test/ops/test_zeros.py](backends/arm/test/ops/test_zeros.py)
- [backends/arm/test/passes/test_canonicalize_view_copy_permute_pass.py](backends/arm/test/passes/test_canonicalize_view_copy_permute_pass.py)
- [backends/arm/test/passes/test_fuse_view_copy.py](backends/arm/test/passes/test_fuse_view_copy.py)
- [backends/arm/test/quantizer/test_uint8_io_quantization.py](backends/arm/test/quantizer/test_uint8_io_quantization.py)
- [backends/cadence/aot/BUCK](backends/cadence/aot/BUCK)
- [backends/cadence/aot/compiler.py](backends/cadence/aot/compiler.py)
- [backends/cadence/aot/compiler_utils.py](backends/cadence/aot/compiler_utils.py)
- [backends/cadence/aot/decompose_ops.py](backends/cadence/aot/decompose_ops.py)
- [backends/cadence/aot/export_example.py](backends/cadence/aot/export_example.py)
- [backends/cadence/aot/functions.yaml](backends/cadence/aot/functions.yaml)
- [backends/cadence/aot/functions_hifi.yaml](backends/cadence/aot/functions_hifi.yaml)
- [backends/cadence/aot/fuse_ops.py](backends/cadence/aot/fuse_ops.py)
- [backends/cadence/aot/memory_constraints.py](backends/cadence/aot/memory_constraints.py)
- [backends/cadence/aot/memory_planning.py](backends/cadence/aot/memory_planning.py)
- [backends/cadence/aot/memory_planning_algo.py](backends/cadence/aot/memory_planning_algo.py)
- [backends/cadence/aot/ops_registrations.py](backends/cadence/aot/ops_registrations.py)
- [backends/cadence/aot/pass_utils.py](backends/cadence/aot/pass_utils.py)
- [backends/cadence/aot/passes.py](backends/cadence/aot/passes.py)
- [backends/cadence/aot/quantizer/fusion_pass.py](backends/cadence/aot/quantizer/fusion_pass.py)
- [backends/cadence/aot/quantizer/patterns.py](backends/cadence/aot/quantizer/patterns.py)
- [backends/cadence/aot/quantizer/quantizer.py](backends/cadence/aot/quantizer/quantizer.py)
- [backends/cadence/aot/quantizer/utils.py](backends/cadence/aot/quantizer/utils.py)
- [backends/cadence/aot/ref_implementations.py](backends/cadence/aot/ref_implementations.py)
- [backends/cadence/aot/remove_ops.py](backends/cadence/aot/remove_ops.py)
- [backends/cadence/aot/reorder_ops.py](backends/cadence/aot/reorder_ops.py)
- [backends/cadence/aot/replace_ops.py](backends/cadence/aot/replace_ops.py)
- [backends/cadence/aot/simplify_ops.py](backends/cadence/aot/simplify_ops.py)
- [backends/cadence/aot/tests/test_fusion_ops_passes.py](backends/cadence/aot/tests/test_fusion_ops_passes.py)
- [backends/cadence/aot/tests/test_memory_passes.py](backends/cadence/aot/tests/test_memory_passes.py)
- [backends/cadence/aot/tests/test_quantizer_ops.py](backends/cadence/aot/tests/test_quantizer_ops.py)
- [backends/cadence/aot/tests/test_ref_implementations.py](backends/cadence/aot/tests/test_ref_implementations.py)
- [backends/cadence/aot/tests/test_remove_ops_passes.py](backends/cadence/aot/tests/test_remove_ops_passes.py)
- [backends/cadence/aot/tests/test_reorder_ops_passes.py](backends/cadence/aot/tests/test_reorder_ops_passes.py)
- [backends/cadence/aot/tests/test_replace_ops_passes.py](backends/cadence/aot/tests/test_replace_ops_passes.py)
- [backends/cadence/aot/tests/test_simplify_ops_passes.py](backends/cadence/aot/tests/test_simplify_ops_passes.py)
- [backends/cadence/aot/tests/test_type_dispatch_passes.py](backends/cadence/aot/tests/test_type_dispatch_passes.py)
- [backends/cadence/aot/type_dispatch.py](backends/cadence/aot/type_dispatch.py)
- [backends/cadence/aot/utils.py](backends/cadence/aot/utils.py)
- [backends/cadence/generic/operators/op_quantized_max_pool2d.cpp](backends/cadence/generic/operators/op_quantized_max_pool2d.cpp)
- [backends/cadence/generic/operators/op_quantized_max_pool2d.h](backends/cadence/generic/operators/op_quantized_max_pool2d.h)
- [backends/cadence/generic/operators/op_quantized_max_pool2d_nhwc.cpp](backends/cadence/generic/operators/op_quantized_max_pool2d_nhwc.cpp)
- [backends/cadence/generic/operators/targets.bzl](backends/cadence/generic/operators/targets.bzl)
- [backends/cadence/hifi/operators/op_quantized_max_pool2d_nhwc.cpp](backends/cadence/hifi/operators/op_quantized_max_pool2d_nhwc.cpp)
- [backends/cadence/hifi/operators/targets.bzl](backends/cadence/hifi/operators/targets.bzl)
- [backends/cortex_m/test/misc/test_portable_int8.py](backends/cortex_m/test/misc/test_portable_int8.py)
- [backends/transforms/fuse_view_copy.py](backends/transforms/fuse_view_copy.py)
- [backends/transforms/test/test_fuse_view_copy.py](backends/transforms/test/test_fuse_view_copy.py)
- [examples/arm/quantizer_tutorial.ipynb](examples/arm/quantizer_tutorial.ipynb)
- [util/activation_memory_profiler.py](util/activation_memory_profiler.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the quantization infrastructure in ExecuTorch. Quantization enables models to execute efficiently on resource-constrained hardware by converting floating-point operations and weights to lower-precision integer arithmetic (such as `int8`, `int16`, or `int4`). ExecuTorch achieves this through deep integration with `torchao` and the PyTorch 2.0 Export (`PT2E`) framework.

This is a **PARENT** page. For deep technical details, implementation specifics, and advanced usage, refer to the child pages:
- **[Quantization Framework and Patterns](#4.1)** — Detailed exploration of the `prepare_pt2e`/`convert_pt2e` lifecycle, `QuantizationPattern`, quantization annotations, Q/DQ node injection, custom quantized kernels, and quantization fusion passes.
- **[Backend-Specific Quantization](#4.2)** — Comprehensive guide to hardware-specific quantizers (`ArmQuantizer`, `CadenceQuantizer`, `XNNPACKQuantizer`, `QnnQuantizer`, `TOSAQuantizer`, etc.), their supported quantization schemes (per-tensor, per-channel, block-wise, symmetric/asymmetric), and Quantization-Aware Training (QAT) flows.

---

## Quantization Strategy Overview

ExecuTorch adopts a graph-based quantization model centered around `torchao`. The compilation flow captures a PyTorch `torch.nn.Module`, annotates operations and tensors with quantization specifications, inserts observers or fake-quantization modules via `prepare_pt2e()`, calibrates with representative data, and converts the annotated graph via `convert_pt2e()` into decomposed quantized operators (`quantize_per_tensor`, `dequantize_per_tensor`, etc.).

### Natural Language Space to Code Entity Space: Quantization Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        PT2E["PT2E Quantization Workflow"]
        ConfigGen["Quantization Configuration"]
        Calibration["Calibration & PTQ"]
        QAT["Quantization-Aware Training"]
    end

    subgraph "Code Entity Space"
        direction LR
        Prep["torchao.quantization.pt2e.prepare_pt2e()"]
        Conv["torchao.quantization.pt2e.convert_pt2e()"]
        PrepQAT["torchao.quantization.pt2e.prepare_qat_pt2e()"]
        ArmQ["executorch.backends.arm.quantizer.arm_quantizer.ArmQuantizer"]
        CadenceQ["executorch.backends.cadence.aot.quantizer.quantizer.CadenceQuantizer"]
    end

    PT2E -.-> Prep
    PT2E -.-> Conv
    ConfigGen -.-> ArmQ
    ConfigGen -.-> CadenceQ
    Calibration -.-> Prep
    QAT -.-> PrepQAT
```
Sources: [backends/arm/quantizer/arm_quantizer.py:89-93](), [backends/cadence/aot/compiler.py:79-146]()

---

## Quantization Framework and Patterns

The core quantization framework relies on `torchao` abstractions to manipulate FX graphs prior to lowering them into the Edge dialect. Quantization specifications (`QuantizationSpec`) define parameters like `qscheme`, data types (`ScalarType`), and ranges. Backends and the core runtime cooperate to identify fusible patterns (such as convolution followed by ReLU or batch normalization) and insert efficient quantized kernel variants (`op_quantize.cpp`, `op_dequantize.cpp`, `op_embedding.cpp`).

For a detailed walkthrough of graph annotation, annotation patterns, Q/DQ node insertion rules, and optimization passes like `QuantFusionPass`, see [Quantization Framework and Patterns](#4.1).

Sources: [backends/cadence/aot/compiler.py:170-175](), [backends/arm/quantizer/arm_quantizer.py:57-61]()

---

## Backend-Specific Quantization

Different hardware targets impose unique constraints on quantization schemes, alignment, zero-point representations, and bit-widths (e.g., `int4`, `int8`, `int16`, or `int32` biases). ExecuTorch backends implement custom subclassed quantizers inheriting from `torchao` quantizer interfaces to validate and annotate graphs according to target hardware capabilities.

For backend-specific configurations, compile specs, activation/weight quantization mappings, and QAT integration for `ArmQuantizer`, `CadenceQuantizer`, `XNNPACKQuantizer`, `QnnQuantizer`, `TOSAQuantizer`, and others, see [Backend-Specific Quantization](#4.2).

Sources: [backends/arm/quantizer/arm_quantizer.py:57-62](), [backends/cadence/aot/quantizer/quantizer.py:27-30]()

---

## Quantization Testing and Validation

ExecuTorch provides testing harnesses and validation utilities across backends to verify numerical parity between original floating-point models and their quantized counterparts. These test runners automate export, preparation, calibration, conversion, and execution against reference models.

### Natural Language Space to Code Entity Space: Backend Quantization Testing

```mermaid
graph TD
    subgraph "Natural Language Space"
        TestHarness["Backend Quantization Test Suite"]
        TesterRun["Execution & Numerical Validation"]
    end

    subgraph "Code Entity Space"
        direction LR
        TestRef["TestRefImplementations"]
        CadenceComp["executorch.backends.cadence.aot.compiler.prepare_pt2"]
        ArmTest["executorch.backends.arm.quantizer.arm_quantizer.ArmQuantizer"]
        TesterClass["executorch.backends.cadence.aot.tests.test_ref_implementations.TestRefImplementations"]
    end

    TestHarness -.-> CadenceComp
    TestHarness -.-> ArmTest
    TesterRun -.-> TestRef
    TesterRun -.-> TesterClass
```
Sources: [backends/cadence/aot/tests/test_ref_implementations.py:23-23](), [backends/cadence/aot/compiler.py:79-85]()

Sources: [backends/cadence/aot/tests/test_ref_implementations.py:23-25](), [backends/cadence/aot/compiler.py:79-85]()

---

# Page: Quantization Framework and Patterns

# Quantization Framework and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/apple/coreml/test/test_coreml_quantizer.py](backends/apple/coreml/test/test_coreml_quantizer.py)
- [backends/arm/test/quantizer/test_tosa_quantizer_validate.py](backends/arm/test/quantizer/test_tosa_quantizer_validate.py)
- [backends/cortex_m/quantizer_reporter.py](backends/cortex_m/quantizer_reporter.py)
- [backends/example/test_example_delegate.py](backends/example/test_example_delegate.py)
- [backends/transforms/test/test_duplicate_dynamic_quant_chain.py](backends/transforms/test/test_duplicate_dynamic_quant_chain.py)
- [backends/vulkan/quantizer/vulkan_quantizer.py](backends/vulkan/quantizer/vulkan_quantizer.py)
- [backends/vulkan/quantizer/vulkan_quantizer_utils.py](backends/vulkan/quantizer/vulkan_quantizer_utils.py)
- [backends/vulkan/test/quantizer/test_vulkan_quantizer.py](backends/vulkan/test/quantizer/test_vulkan_quantizer.py)
- [backends/xnnpack/_passes/channels_last_tagged_reshape_pass.py](backends/xnnpack/_passes/channels_last_tagged_reshape_pass.py)
- [backends/xnnpack/_passes/remove_redundant_copy_pass.py](backends/xnnpack/_passes/remove_redundant_copy_pass.py)
- [backends/xnnpack/operators/__init__.py](backends/xnnpack/operators/__init__.py)
- [backends/xnnpack/operators/op_to_copy.py](backends/xnnpack/operators/op_to_copy.py)
- [backends/xnnpack/operators/op_upsample_nearest2d.py](backends/xnnpack/operators/op_upsample_nearest2d.py)
- [backends/xnnpack/partition/config/__init__.py](backends/xnnpack/partition/config/__init__.py)
- [backends/xnnpack/partition/config/generic_node_configs.py](backends/xnnpack/partition/config/generic_node_configs.py)
- [backends/xnnpack/quantizer/xnnpack_quantizer.py](backends/xnnpack/quantizer/xnnpack_quantizer.py)
- [backends/xnnpack/quantizer/xnnpack_quantizer_utils.py](backends/xnnpack/quantizer/xnnpack_quantizer_utils.py)
- [backends/xnnpack/runtime/XNNCompiler.cpp](backends/xnnpack/runtime/XNNCompiler.cpp)
- [backends/xnnpack/serialization/runtime_schema.fbs](backends/xnnpack/serialization/runtime_schema.fbs)
- [backends/xnnpack/serialization/schema.fbs](backends/xnnpack/serialization/schema.fbs)
- [backends/xnnpack/serialization/xnnpack_graph_schema.py](backends/xnnpack/serialization/xnnpack_graph_schema.py)
- [backends/xnnpack/test/ops/test_to_copy.py](backends/xnnpack/test/ops/test_to_copy.py)
- [backends/xnnpack/test/ops/test_to_copy_dtype.py](backends/xnnpack/test/ops/test_to_copy_dtype.py)
- [backends/xnnpack/test/passes/test_channels_last_tagged_reshape.py](backends/xnnpack/test/passes/test_channels_last_tagged_reshape.py)
- [backends/xnnpack/test/passes/test_remove_redundant_copy_pass.py](backends/xnnpack/test/passes/test_remove_redundant_copy_pass.py)
- [backends/xnnpack/test/quantizer/test_pt2e_quantization.py](backends/xnnpack/test/quantizer/test_pt2e_quantization.py)
- [backends/xnnpack/test/quantizer/test_representation.py](backends/xnnpack/test/quantizer/test_representation.py)
- [backends/xnnpack/test/quantizer/test_xnnpack_quantizer.py](backends/xnnpack/test/quantizer/test_xnnpack_quantizer.py)
- [backends/xnnpack/test/test_xnnpack_utils.py](backends/xnnpack/test/test_xnnpack_utils.py)
- [backends/xnnpack/test/tester/tester.py](backends/xnnpack/test/tester/tester.py)
- [backends/xnnpack/utils/utils.py](backends/xnnpack/utils/utils.py)
- [backends/xnnpack/xnnpack_preprocess.py](backends/xnnpack/xnnpack_preprocess.py)
- [docs/source/tutorials_source/export-to-executorch-tutorial.py](docs/source/tutorials_source/export-to-executorch-tutorial.py)
- [exir/_serialize/padding.py](exir/_serialize/padding.py)
- [exir/dialects/edge/dtype/runner.py](exir/dialects/edge/dtype/runner.py)
- [exir/dialects/edge/dtype/supported.py](exir/dialects/edge/dtype/supported.py)
- [exir/dialects/edge/edge.yaml](exir/dialects/edge/edge.yaml)
- [exir/dialects/edge/op/sample_input.py](exir/dialects/edge/op/sample_input.py)
- [exir/dialects/edge/test/test_edge_ops.py](exir/dialects/edge/test/test_edge_ops.py)
- [exir/dialects/edge/test/test_edge_yaml.py](exir/dialects/edge/test/test_edge_yaml.py)
- [exir/pass_base.py](exir/pass_base.py)
- [exir/passes/quantize_io_pass.py](exir/passes/quantize_io_pass.py)
- [exir/program/test/test_program.py](exir/program/test/test_program.py)
- [exir/tests/test_arg_validator.py](exir/tests/test_arg_validator.py)
- [exir/tests/test_dynamic_shape_propagation.py](exir/tests/test_dynamic_shape_propagation.py)
- [exir/tests/test_extract_io_quant_params.py](exir/tests/test_extract_io_quant_params.py)
- [exir/tests/test_pass_infra.py](exir/tests/test_pass_infra.py)
- [exir/tests/test_verification.py](exir/tests/test_verification.py)
- [exir/verification/arg_validator.py](exir/verification/arg_validator.py)
- [exir/verification/test/test_verifier.py](exir/verification/test/test_verifier.py)
- [exir/verification/verifier.py](exir/verification/verifier.py)

</details>



## Purpose and Scope

This document details the quantization framework within ExecuTorch, focusing on its tight integration with PyTorch 2.0 Export (`torchao` `prepare_pt2e`/`convert_pt2e`), quantization annotations, Q/DQ (Quantize/Dequantize) node representations, quantized kernel implementations, and optimization passes like quantization fusion and backend partitioning.

---

## Quantization Pipeline and TorchAO Integration

ExecuTorch relies on the PT2E (PyTorch 2.0 Export) quantization workflow supplied by `torchao`. This workflow takes a standard `torch.fx.GraphModule`, annotates operations, inserts observers, and converts floating-point operations into quantized integer representations suitable for ExecuTorch runtimes or delegated backends.

### Transformation Stages

1.  **Preparation (`prepare_pt2e`)**: Traverses the FX graph and inserts observers or fake-quantize modules based on user-provided `QuantizationConfig` and `QuantizationSpec` objects [backends/arm/quantizer/arm_quantizer.py:82-86]().
2.  **Calibration**: Executes the prepared model using representative input datasets to gather tensor statistics (min/max ranges, scaling factors, and zero points).
3.  **Conversion (`convert_pt2e`)**: Replaces the inserted observers with explicit decomposition nodes—such as `quantize_per_tensor` and `dequantize_per_tensor`—yielding a fully quantized graph ready for lowering or runtime execution [backends/arm/quantizer/arm_quantizer.py:82-83]().

```mermaid
graph TD
    subgraph "executorch::quantizer"
        Prep["prepare_pt2e()"]
        Calib["Calibration Run"]
        Conv["convert_pt2e()"]
    end

    subgraph "torchao::quantization"
        QConfig["QuantizationConfig"]
        QSpec["QuantizationSpec"]
        Annotator["OP_TO_ANNOTATOR"]
    end

    subgraph "EXIR / Graph Space"
        FXGraph["torch.fx.GraphModule"]
        QDQGraph["Q/DQ Decomposed Graph"]
    end

    QConfig --> Annotator
    QSpec --> Annotator
    Annotator --> FXGraph
    FXGraph --> Prep
    Prep --> Calib
    Calib --> Conv
    Conv --> QDQGraph
```
**Sources:** [backends/arm/quantizer/arm_quantizer.py:82-86](), [backends/xnnpack/quantizer/xnnpack_quantizer_utils.py:68-75]()

---

## Quantization Annotation and Configuration

Quantizers (such as `XNNPACKQuantizer` or `TOSAQuantizer`) map operators to their respective quantization specifications using configuration structures and annotation helpers [backends/xnnpack/quantizer/xnnpack_quantizer_utils.py:68-75]().

### Configuration and Annotator Mapping
Operators are registered in an annotator dictionary (`OP_TO_ANNOTATOR`) which dictates how inputs, weights, and biases receive their `QuantizationSpec` [backends/xnnpack/quantizer/xnnpack_quantizer_utils.py:68-75](). For example, `_annotate_linear` attaches activation and weight specifications to `torch.ops.aten.linear.default` nodes [backends/xnnpack/quantizer/xnnpack_quantizer_utils.py:132-177]().

*   **`QuantizationConfig`**: Defines specific rules for input activations, output activations, weights, and biases.
*   **`QuantizationAnnotation`**: Stored within node metadata (`node.meta[Q_ANNOTATION_KEY]`), tracking whether a node and its operands have been successfully annotated [backends/xnnpack/quantizer/xnnpack_quantizer_utils.py:116-130]().

| Quantization Mode | Target Dtypes | Description | File Reference |
| :--- | :--- | :--- | :--- |
| `STATIC_QUANT` | `int8`, `quint8` | Fixed scales and zero-points determined via calibration | [backends/xnnpack/partition/config/xnnpack_config.py:160-161]() |
| `DYNAMIC_QUANT` | `qint8`, `qdint8` | Scales computed dynamically per token or per batch at runtime | [backends/xnnpack/partition/config/xnnpack_config.py:146-151]() |
| `FP32` | `float32` | Fallback precision for unquantized operators | [backends/xnnpack/partition/config/xnnpack_config.py:153-155]() |

**Sources:** [backends/xnnpack/quantizer/xnnpack_quantizer_utils.py:68-177](), [backends/xnnpack/partition/config/xnnpack_config.py:146-161]()

---

## Q/DQ Node Insertion and Representation

Post-conversion, the FX graph features explicit Quantize (`Q`) and Dequantize (`DQ`) nodes surrounding core mathematical operations.

### Graph Structural Flow

```mermaid
graph LR
    Placeholder["placeholder(x)"] -- "float tensor" --> DQ_In["dequantize_per_tensor"]
    DQ_In -- "quantized input" --> CoreOp["aten.linear / convolution"]
    CoreOp -- "quantized output" --> Q_Out["quantize_per_tensor"]
    Q_Out -- "dequantized output" --> DQ_Out["dequantize_per_tensor"]
    DQ_Out -- "downstream consumer" --> Output["output"]

    subgraph "Q/DQ Pattern"
        DQ_In
        CoreOp
        Q_Out
    end
```
**Sources:** [backends/xnnpack/partition/config/generic_node_configs.py:133-179](), [backends/xnnpack/test/tester/tester.py:47-54]()

During partitioning and compilation (e.g., in XNNPACK or Arm backends), these explicit Q/DQ pairs are inspected. For instance, `GenericNodePartitionerConfig.get_node_and_deps()` validates that inputs originate from dequantization nodes and outputs flow into quantization nodes, tagging them as implicit Q/DQ pairs (`tag_as_implicit_q_dq`) before delegate lowering [backends/xnnpack/partition/config/generic_node_configs.py:133-179]().

**Sources:** [backends/xnnpack/partition/config/generic_node_configs.py:133-179](), [backends/xnnpack/utils/quant_utils.py:17-33]()

---

## Quantized Kernel Implementations

ExecuTorch provides portable reference implementations alongside optimized, hardware-specific quantized execution handlers.

### Key Kernel Components
*   **Quantization / Dequantization math**: Implemented in portable operators mapping floating-point values to integer domains via scaling ($S$) and zero-point ($ZP$):
    $$\text{Q} = \text{clamp}\left(\left\lfloor \frac{F}{S} \rceil + ZP, \text{quant\_min}, \text{quant\_max}\right\$$
    $$F = (\text{Q} - ZP) \times S$$
*   **`op_quantize.cpp` & `op_dequantize.cpp`**: Provide runtime tensor transformation kernels across various data types (`int8`, `uint8`, `int32`).
*   **`op_embedding.cpp`**: Implements quantized embedding lookup tables, critical for memory-constrained large language model (LLM) inference where weights are stored in low-bit formats (e.g., `int4`, `qint8`).

**Sources:** [backends/xnnpack/runtime/XNNCompiler.cpp:72-137](), [backends/xnnpack/serialization/schema.fbs:9-41]()

---

## Quant Fusion Pass and Optimization

To eliminate runtime overhead from redundant quantization and dequantization round-trips, ExecuTorch relies on graph transformation passes and backend partitioners.

### Fusion and Memory Format Transformations
1.  **Quant Fusion**: Merges sequential `dequantize -> op -> quantize` patterns into fused execution blocks handled directly by backend delegates or optimized runtime operators.
2.  **Memory Format Tagging (`ChannelsLastTaggedReshapePass`)**: For backends like XNNPACK, memory-sensitive operators (such as `convolution` and pooling) require `channels_last` (NHWC) layouts. Quantized and floating-point activation paths are analyzed to insert necessary format conversion stubs (`_to_copy`) without disrupting quantization parameters [backends/xnnpack/_passes/channels_last_tagged_reshape_pass.py:33-71]().

```mermaid
graph TD
    subgraph "Pass Pipeline"
        PassManager["XNNPACKPassManager"]
        ReshapePass["ChannelsLastTaggedReshapePass"]
        Partitioner["XnnpackPartitioner"]
    end

    subgraph "Graph Module Analysis"
        CheckNode["GenericNodePartitionerConfig.get_node_and_deps()"]
        TagQ["tag_as_implicit_q_dq()"]
    end

    PassManager --> ReshapePass
    ReshapePass --> Partitioner
    Partitioner --> CheckNode
    CheckNode --> TagQ
```
**Sources:** [backends/xnnpack/_passes/channels_last_tagged_reshape_pass.py:33-71](), [backends/xnnpack/partition/config/generic_node_configs.py:133-179](), [backends/xnnpack/test/tester/tester.py:57-67]()

---

# Page: Backend-Specific Quantization

# Backend-Specific Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/arm/_passes/normalize_while_initial_args_pass.py](backends/arm/_passes/normalize_while_initial_args_pass.py)
- [backends/arm/common/annotation_meta.py](backends/arm/common/annotation_meta.py)
- [backends/arm/quantizer/arm_quantizer.py](backends/arm/quantizer/arm_quantizer.py)
- [backends/arm/quantizer/arm_quantizer_utils.py](backends/arm/quantizer/arm_quantizer_utils.py)
- [backends/arm/quantizer/quantization_config.py](backends/arm/quantizer/quantization_config.py)
- [backends/arm/quantizer/quantizer_support.py](backends/arm/quantizer/quantizer_support.py)
- [backends/arm/scripts/docgen/ethos-u/ethos-u-getting-started-tutorial.md.in](backends/arm/scripts/docgen/ethos-u/ethos-u-getting-started-tutorial.md.in)
- [backends/arm/test/misc/test_int64.py](backends/arm/test/misc/test_int64.py)
- [backends/arm/test/misc/test_quant_custom_meta.py](backends/arm/test/misc/test_quant_custom_meta.py)
- [backends/arm/test/misc/test_rescale_range.py](backends/arm/test/misc/test_rescale_range.py)
- [backends/arm/test/misc/test_shared_qspecs.py](backends/arm/test/misc/test_shared_qspecs.py)
- [backends/arm/test/models/test_nn_functional.py](backends/arm/test/models/test_nn_functional.py)
- [backends/arm/test/models/test_torch_functions.py](backends/arm/test/models/test_torch_functions.py)
- [backends/arm/test/ops/test_alias_copy.py](backends/arm/test/ops/test_alias_copy.py)
- [backends/arm/test/ops/test_arange.py](backends/arm/test/ops/test_arange.py)
- [backends/arm/test/ops/test_as_strided_copy.py](backends/arm/test/ops/test_as_strided_copy.py)
- [backends/arm/test/ops/test_eye.py](backends/arm/test/ops/test_eye.py)
- [backends/arm/test/ops/test_log1p.py](backends/arm/test/ops/test_log1p.py)
- [backends/arm/test/ops/test_ones.py](backends/arm/test/ops/test_ones.py)
- [backends/arm/test/ops/test_while.py](backends/arm/test/ops/test_while.py)
- [backends/arm/test/ops/test_zeros.py](backends/arm/test/ops/test_zeros.py)
- [backends/arm/test/passes/test_canonicalize_view_copy_permute_pass.py](backends/arm/test/passes/test_canonicalize_view_copy_permute_pass.py)
- [backends/arm/test/passes/test_fuse_grid_sampler_flow_offset_pass.py](backends/arm/test/passes/test_fuse_grid_sampler_flow_offset_pass.py)
- [backends/arm/test/passes/test_fuse_view_copy.py](backends/arm/test/passes/test_fuse_view_copy.py)
- [backends/arm/test/quantizer/test_uint8_io_quantization.py](backends/arm/test/quantizer/test_uint8_io_quantization.py)
- [backends/arm/vgf/_passes/fuse_grid_sampler_flow_offset.py](backends/arm/vgf/_passes/fuse_grid_sampler_flow_offset.py)
- [backends/arm/vgf/shaders/flow_offset_grid_sampler_int8_align_corners.glsl](backends/arm/vgf/shaders/flow_offset_grid_sampler_int8_align_corners.glsl)
- [backends/arm/vgf/shaders/grid_sampler.py](backends/arm/vgf/shaders/grid_sampler.py)
- [backends/cortex_m/CMakeLists.txt](backends/cortex_m/CMakeLists.txt)
- [backends/cortex_m/ops/cmsis_scratch_buffer_context.h](backends/cortex_m/ops/cmsis_scratch_buffer_context.h)
- [backends/cortex_m/ops/cortex_m_ops_common.h](backends/cortex_m/ops/cortex_m_ops_common.h)
- [backends/cortex_m/ops/op_maximum.cpp](backends/cortex_m/ops/op_maximum.cpp)
- [backends/cortex_m/ops/op_minimum.cpp](backends/cortex_m/ops/op_minimum.cpp)
- [backends/cortex_m/ops/op_pad.cpp](backends/cortex_m/ops/op_pad.cpp)
- [backends/cortex_m/ops/op_quantized_add.cpp](backends/cortex_m/ops/op_quantized_add.cpp)
- [backends/cortex_m/ops/op_quantized_avg_pool2d.cpp](backends/cortex_m/ops/op_quantized_avg_pool2d.cpp)
- [backends/cortex_m/ops/op_quantized_conv2d.cpp](backends/cortex_m/ops/op_quantized_conv2d.cpp)
- [backends/cortex_m/ops/op_quantized_depthwise_conv2d.cpp](backends/cortex_m/ops/op_quantized_depthwise_conv2d.cpp)
- [backends/cortex_m/ops/op_quantized_linear.cpp](backends/cortex_m/ops/op_quantized_linear.cpp)
- [backends/cortex_m/ops/op_quantized_max_pool2d.cpp](backends/cortex_m/ops/op_quantized_max_pool2d.cpp)
- [backends/cortex_m/ops/op_quantized_mul.cpp](backends/cortex_m/ops/op_quantized_mul.cpp)
- [backends/cortex_m/ops/op_quantized_transpose_conv2d.cpp](backends/cortex_m/ops/op_quantized_transpose_conv2d.cpp)
- [backends/cortex_m/ops/op_softmax.cpp](backends/cortex_m/ops/op_softmax.cpp)
- [backends/cortex_m/ops/op_transpose.cpp](backends/cortex_m/ops/op_transpose.cpp)
- [backends/cortex_m/ops/operators.py](backends/cortex_m/ops/operators.py)
- [backends/cortex_m/ops/operators.yaml](backends/cortex_m/ops/operators.yaml)
- [backends/cortex_m/passes/scratch_buffer_sizes.py](backends/cortex_m/passes/scratch_buffer_sizes.py)
- [backends/cortex_m/quantizer/node_finders.py](backends/cortex_m/quantizer/node_finders.py)
- [backends/cortex_m/quantizer/quantization_configs.py](backends/cortex_m/quantizer/quantization_configs.py)
- [backends/cortex_m/quantizer/quantizer.py](backends/cortex_m/quantizer/quantizer.py)
- [backends/cortex_m/test/build_test_runner.sh](backends/cortex_m/test/build_test_runner.sh)
- [backends/cortex_m/test/misc/test_node_finders.py](backends/cortex_m/test/misc/test_node_finders.py)
- [backends/cortex_m/test/misc/test_portable_int8.py](backends/cortex_m/test/misc/test_portable_int8.py)
- [backends/cortex_m/test/misc/test_quantizer_reporter.py](backends/cortex_m/test/misc/test_quantizer_reporter.py)
- [backends/cortex_m/test/ops/test_pad.py](backends/cortex_m/test/ops/test_pad.py)
- [backends/nxp/aten_passes/convert_1d_conv_to_2d.py](backends/nxp/aten_passes/convert_1d_conv_to_2d.py)
- [backends/nxp/backend/edge_helper.py](backends/nxp/backend/edge_helper.py)
- [backends/nxp/backend/edge_program_converter.py](backends/nxp/backend/edge_program_converter.py)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/__init__.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/__init__.py)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/amin_converter.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/amin_converter.py)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/bmm_converter.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/bmm_converter.py)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/mean_dim_converter.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/mean_dim_converter.py)
- [backends/nxp/backend/ir/converter/node_converters/shared/reduce_utils.py](backends/nxp/backend/ir/converter/node_converters/shared/reduce_utils.py)
- [backends/nxp/backend/node_format_inference.py](backends/nxp/backend/node_format_inference.py)
- [backends/nxp/neutron_partitioner.py](backends/nxp/neutron_partitioner.py)
- [backends/nxp/quantizer/neutron_quantizer.py](backends/nxp/quantizer/neutron_quantizer.py)
- [backends/nxp/quantizer/patterns.py](backends/nxp/quantizer/patterns.py)
- [backends/nxp/quantizer/utils.py](backends/nxp/quantizer/utils.py)
- [backends/nxp/tests/calibration_dataset.py](backends/nxp/tests/calibration_dataset.py)
- [backends/nxp/tests/generic_tests/test_batch_norm_fusion.py](backends/nxp/tests/generic_tests/test_batch_norm_fusion.py)
- [backends/nxp/tests/generic_tests/test_quantizer.py](backends/nxp/tests/generic_tests/test_quantizer.py)
- [backends/nxp/tests/generic_tests/test_split_group_convolution.py](backends/nxp/tests/generic_tests/test_split_group_convolution.py)
- [backends/nxp/tests/ir/converter/node_converter/test_amin_converter.py](backends/nxp/tests/ir/converter/node_converter/test_amin_converter.py)
- [backends/nxp/tests/ir/converter/node_converter/test_bmm_converter.py](backends/nxp/tests/ir/converter/node_converter/test_bmm_converter.py)
- [backends/nxp/tests/ir/converter/node_converter/test_mean_dim_converter.py](backends/nxp/tests/ir/converter/node_converter/test_mean_dim_converter.py)
- [backends/nxp/tests/model_output_comparator.py](backends/nxp/tests/model_output_comparator.py)
- [backends/transforms/fuse_view_copy.py](backends/transforms/fuse_view_copy.py)
- [backends/transforms/test/test_fuse_view_copy.py](backends/transforms/test/test_fuse_view_copy.py)
- [docs/source/backends/nxp/op-support.csv](docs/source/backends/nxp/op-support.csv)
- [examples/arm/QAT_example/README.md](examples/arm/QAT_example/README.md)
- [examples/arm/QAT_example/pruning.py](examples/arm/QAT_example/pruning.py)
- [examples/arm/QAT_example/qat_loop.py](examples/arm/QAT_example/qat_loop.py)
- [examples/arm/QAT_example/rife_vgf/__init__.py](examples/arm/QAT_example/rife_vgf/__init__.py)
- [examples/arm/QAT_example/rife_vgf/extension.py](examples/arm/QAT_example/rife_vgf/extension.py)
- [examples/arm/QAT_example/rife_vgf/passes/__init__.py](examples/arm/QAT_example/rife_vgf/passes/__init__.py)
- [examples/arm/QAT_example/rife_vgf/passes/fuse_rife_final_warps.py](examples/arm/QAT_example/rife_vgf/passes/fuse_rife_final_warps.py)
- [examples/arm/QAT_example/rife_vgf/passes/group_warp_sampler_inputs.py](examples/arm/QAT_example/rife_vgf/passes/group_warp_sampler_inputs.py)
- [examples/arm/QAT_example/rife_vgf/passes/pack_rife_warps_and_concat.py](examples/arm/QAT_example/rife_vgf/passes/pack_rife_warps_and_concat.py)
- [examples/arm/QAT_example/rife_vgf/passes/pad_rife_block0_concat.py](examples/arm/QAT_example/rife_vgf/passes/pad_rife_block0_concat.py)
- [examples/arm/QAT_example/rife_vgf/passes/rewrite_warp_downsample_to_tosa_custom.py](examples/arm/QAT_example/rife_vgf/passes/rewrite_warp_downsample_to_tosa_custom.py)
- [examples/arm/QAT_example/rife_vgf/passes/rife_blend.py](examples/arm/QAT_example/rife_vgf/passes/rife_blend.py)
- [examples/arm/QAT_example/rife_vgf/passes/test_fuse_rife_final_warps.py](examples/arm/QAT_example/rife_vgf/passes/test_fuse_rife_final_warps.py)
- [examples/arm/QAT_example/rife_vgf/passes/test_pack_rife_warps_and_concat.py](examples/arm/QAT_example/rife_vgf/passes/test_pack_rife_warps_and_concat.py)
- [examples/arm/QAT_example/rife_vgf/passes/test_pad_rife_block0_concat.py](examples/arm/QAT_example/rife_vgf/passes/test_pad_rife_block0_concat.py)
- [examples/arm/QAT_example/rife_vgf/passes/test_rewrite_warp_downsample_to_tosa_custom.py](examples/arm/QAT_example/rife_vgf/passes/test_rewrite_warp_downsample_to_tosa_custom.py)
- [examples/arm/QAT_example/rife_vgf/passes/test_rife_blend.py](examples/arm/QAT_example/rife_vgf/passes/test_rife_blend.py)
- [examples/arm/QAT_example/rife_vgf/shaders/__init__.py](examples/arm/QAT_example/rife_vgf/shaders/__init__.py)
- [examples/arm/QAT_example/rife_vgf/shaders/final_warps.glsl](examples/arm/QAT_example/rife_vgf/shaders/final_warps.glsl)
- [examples/arm/QAT_example/rife_vgf/shaders/final_warps.py](examples/arm/QAT_example/rife_vgf/shaders/final_warps.py)
- [examples/arm/QAT_example/rife_vgf/shaders/pack_warps.glsl](examples/arm/QAT_example/rife_vgf/shaders/pack_warps.glsl)
- [examples/arm/QAT_example/rife_vgf/shaders/pack_warps.py](examples/arm/QAT_example/rife_vgf/shaders/pack_warps.py)
- [examples/arm/QAT_example/rife_vgf/shaders/warp_downsample2_sampler_int8_align_corners.glsl](examples/arm/QAT_example/rife_vgf/shaders/warp_downsample2_sampler_int8_align_corners.glsl)
- [examples/arm/QAT_example/rife_vgf/shaders/warp_downsample2_sampler_int8_align_corners.spirv.b64](examples/arm/QAT_example/rife_vgf/shaders/warp_downsample2_sampler_int8_align_corners.spirv.b64)
- [examples/arm/QAT_example/rife_vgf/shaders/warp_downsample4_sampler_int8_align_corners.glsl](examples/arm/QAT_example/rife_vgf/shaders/warp_downsample4_sampler_int8_align_corners.glsl)
- [examples/arm/QAT_example/rife_vgf/shaders/warp_downsample4_sampler_int8_align_corners.spirv.b64](examples/arm/QAT_example/rife_vgf/shaders/warp_downsample4_sampler_int8_align_corners.spirv.b64)
- [examples/arm/QAT_example/test_pruning.py](examples/arm/QAT_example/test_pruning.py)
- [examples/arm/quantizer_tutorial.ipynb](examples/arm/quantizer_tutorial.ipynb)
- [examples/nxp/__init__.py](examples/nxp/__init__.py)
- [examples/nxp/experimental/__init__.py](examples/nxp/experimental/__init__.py)
- [examples/nxp/experimental/cifar_net/__init__.py](examples/nxp/experimental/cifar_net/__init__.py)
- [examples/nxp/models/__init__.py](examples/nxp/models/__init__.py)

</details>



## Purpose and Scope

This page documents backend-specific quantization implementations in ExecuTorch. While the general quantization framework and patterns are covered in [4.1 Quantization Framework and Patterns](), this page focuses on how individual hardware backends (Cadence DSP, Qualcomm QNN, ARM TOSA/Ethos-U, NXP Neutron, Cortex-M, and XNNPACK) customize quantization to match their hardware capabilities and constraints.

Each backend implements its own quantizer classes, custom quantized operators, and quantization schemes tailored to specific data types (INT4/INT8/INT16), quantization granularities (per-tensor/channel/block), and numerical representations supported by the target hardware.

---

## Backend Quantization Architecture Overview

Different hardware accelerators support distinct quantization capabilities that necessitate backend-specific implementations and annotation strategies using `torchao` PT2E quantizers.

Title: Hardware to Code Entity Mapping
```mermaid
graph TB
    subgraph "Hardware Capabilities"
        CadenceCap["Cadence DSP<br/>- INT8/INT16/INT32<br/>- Per-tensor only<br/>- Symmetric & asymmetric"]
        QNNCap["Qualcomm HTP/DSP<br/>- INT4/INT8/INT16<br/>- Per-tensor/channel/block<br/>- Asymmetric primary"]
        ARMCap["ARM Ethos-U/TOSA<br/>- INT8 profile<br/>- Rescaling required<br/>- Table ops for nonlinear"]
        NeutronCap["NXP Neutron<br/>- INT8/INT16<br/>- Per-tensor/channel<br/>- Symmetric weights"]
        CortexMCap["ARM Cortex-M<br/>- CMSIS-NN kernels<br/>- INT8 per-channel/tensor<br/>- Explicit layout"]
    end
    
    subgraph "Backend Quantizers"
        CadenceQ["CadenceAtenQuantizer<br/>backends/cadence/aot/quantizer/quantizer.py"]
        QnnQ["QnnQuantizer<br/>backends/qualcomm/quantizer/quantizer.py"]
        ARMQ["ArmQuantizer<br/>backends/arm/quantizer/arm_quantizer.py"]
        NeutronQ["NeutronAtenQuantizer<br/>backends/nxp/quantizer/neutron_quantizer.py"]
        CortexMQ["CortexMQuantizer<br/>backends/cortex_m/quantizer/quantizer.py"]
    end
    
    subgraph "Custom Operators & Passes"
        CadenceOps["cadence::quantized_layer_norm<br/>FusionPass"]
        QnnOps["QNN Node Visitors<br/>FoldQDQ Pass<br/>TagQuantIO Pass"]
        ARMOps["TOSA rescale ops<br/>ArmPassManager<br/>InsertTableOpsPass"]
        NeutronOps["NeutronAtenPassManager<br/>Symmetric weight folding"]
        CortexMOps["cortex_m::quantized_conv2d<br/>CortexMPassManager"]
    end
    
    CadenceCap --> CadenceQ
    QNNCap --> QnnQ
    ARMCap --> ARMQ
    NeutronCap --> NeutronQ
    CortexMCap --> CortexMQ
    
    CadenceQ --> CadenceOps
    QnnQ --> QnnOps
    ARMQ --> ARMOps
    NeutronQ --> NeutronOps
    CortexMQ --> CortexMOps
```

Sources: `[backends/arm/quantizer/arm_quantizer.py:9-30]()`, `[backends/cortex_m/quantizer/quantizer.py:49-68]()`, `[backends/nxp/quantizer/neutron_quantizer.py:103-110]()`, `[backends/arm/quantizer/quantization_config.py:148-168]()`

---

## ARM TOSA and Ethos-U Quantization

### ArmQuantizer and TOSA Profile

The `ArmQuantizer` (along with `TOSAQuantizer`, `EthosUQuantizer`, and `VgfQuantizer`) satisfies strict TOSA profile requirements defined in `[backends/arm/quantizer/arm_quantizer.py:105-113]()`. It supports symmetric weight quantization and affine activation quantization.

**Key Characteristics:**
- **Symmetric Weights**: ARM hardware typically expects symmetric weights (`zero_point = 0`) using `torch.per_channel_symmetric` or `torch.per_tensor_symmetric` `[backends/arm/quantizer/arm_quantizer.py:186-196]()`.
- **INT32 Bias**: Biases are derived from activation and weight scales using `_get_int32_bias_qspec` and stored as `torch.int32` `[backends/arm/quantizer/arm_quantizer_utils.py:147-167]()`.
- **Quantization Configs**: Provided through configuration helpers like `get_symmetric_quantization_config` and `get_uint8_io_quantization_config` `[backends/arm/quantizer/arm_quantizer.py:109-113]()`.

Title: ArmQuantizer Annotation Flow
```mermaid
graph LR
    subgraph "Input Graph"
        Model["GraphModule"]
        CompileSpec["ArmCompileSpec"]
    end
    
    subgraph "Quantization Setup"
        ArmQ["ArmQuantizer / TOSAQuantizer"]
        Config["QuantizationConfig<br/>backends/arm/quantizer/quantization_config.py"]
    end
    
    subgraph "Annotation & Conversion"
        Annotate["annotate_graph<br/>backends/arm/quantizer/quantization_annotator.py"]
        Prepare["prepare_pt2e"]
        Convert["convert_pt2e"]
    end
    
    Model --> ArmQ
    CompileSpec --> ArmQ
    Config --> ArmQ
    ArmQ --> Annotate
    Annotate --> Prepare
    Prepare --> Convert
```

Sources: `[backends/arm/quantizer/arm_quantizer.py:118-208]()`, `[backends/arm/quantizer/arm_quantizer_utils.py:131-167]()`, `[backends/arm/quantizer/quantization_config.py:148-168]()`

---

## Cortex-M and CMSIS-NN Quantization

### CortexMQuantizer and CMSIS-NN Integration

The `CortexMQuantizer` inherits from `ComposableQuantizer` and targets microcontrollers running CMSIS-NN kernels `[backends/cortex_m/quantizer/quantizer.py:49-68]()`.

**Key Components:**
- **Per-Channel & Per-Tensor Configs**: Convolutions and linear layers use per-channel integer quantization (`INT8_PER_CHANNEL_CONFIG`), while elementwise operations use per-tensor configurations (`INT8_PER_TENSOR_CONFIG` or `INT16_PER_TENSOR_CONFIG`) `[backends/cortex_m/quantizer/quantizer.py:55-70]()`.
- **Pattern Matching**: Uses `PatternMatcher` with `CORTEX_M_QUANTIZER_SUPPORT_DICT` or explicit layout support dicts to identify supported operators `[backends/cortex_m/quantizer/quantizer.py:71-95]`.
- **Operator Library**: Registers custom kernels such as `cortex_m::quantized_conv2d`, `cortex_m::quantized_linear`, and `cortex_m::quantized_add` with fixed-point multiplier and shift parameters defined in `[backends/cortex_m/ops/operators.yaml:1-128]()` and implemented in `[backends/cortex_m/ops/operators.py:47-205]()`.

Sources: `[backends/cortex_m/quantizer/quantizer.py:49-121]()`, `[backends/cortex_m/ops/operators.yaml:1-128]()`, `[backends/cortex_m/ops/operators.py:47-205]()`

---

## NXP Neutron Quantization

### NeutronAtenQuantizer and Pattern Recognition

The NXP Neutron backend targets its NPU using `NeutronAtenQuantizer` `[backends/nxp/quantizer/neutron_quantizer.py:103-110]()`. It identifies sequential partitions in the ATen graph via `find_sequential_partitions_aten` and applies quantization annotations to partition anchors.

**Quantization Specification:**
- **Activations**: Uses `HistogramObserver` (or `FusedMovingAvgObsFakeQuantize` for QAT) with `torch.per_tensor_affine`, `torch.int8`, and `quant_min=-128`, `quant_max=127` `[backends/nxp/quantizer/neutron_quantizer.py:190-207]()`.
- **Weights**: Uses `MinMaxObserver` with `torch.int8` `[backends/nxp/quantizer/neutron_quantizer.py:210-215]()`.
- **Bias**: Derived via `DerivedQuantizationSpec` to maintain numerical consistency `[backends/nxp/quantizer/patterns.py:80-83]()`.
- **Partitioner Integration**: The `QDQClusterRecognizer` inspects Quantize-Dequantize cluster structures surrounding compute nodes (like convolutions and matrix multiplications) to enable backend delegation `[backends/nxp/neutron_partitioner.py:51-76]()`.

Sources: `[backends/nxp/quantizer/neutron_quantizer.py:103-215]`, `[backends/nxp/quantizer/patterns.py:76-95]()`, `[backends/nxp/neutron_partitioner.py:51-165]()`

---

## Qualcomm QNN Backend Quantization

### QnnQuantizer Architecture

The Qualcomm backend supports sophisticated quantization schemes including per-block quantization for weights, managed via `QnnQuantizer` `[backends/qualcomm/quantizer/quantizer.py:29-50]()`. It leverages `torchao` integration for `prepare_pt2e` and `convert_pt2e` flows.

**Key Features:**
- **Per-Block Quantization**: Weights can be quantized in blocks for memory-constrained LLM inference.
- **Precision Modes**: Supports 8-bit (`use_8a8w`), 16-bit (`use_16a16w`), and mixed precision (`use_16a4w`).
- **Annotation Skipping**: Utilizes `_AnnotationSkipper` during partitioning to keep specific subgraphs in floating-point representation.

Sources: `[backends/qualcomm/quantizer/quantizer.py:29-50]()`

---

## Cadence DSP Quantization

### CadenceAtenQuantizer and Custom Ops

The Cadence backend utilizes `CadenceAtenQuantizer` to annotate ATen graphs for DSP execution, supporting asymmetric and symmetric INT8, INT16, and INT32 precision.

**Key Features:**
- **Custom Operators**: Defines specialized quantized operators in `functions.yaml` such as `cadence::quantize_per_tensor_asym8s.out` and `cadence::dequantize_per_tensor_asym16u.out`.
- **Fusion Pass**: Replaces standard ATen patterns with optimized Cadence-specific quantized operations including `cadence::quantized_linear` and `cadence::quantized_layer_norm`.
- **Multiplier Quantization**: Converts floating-point scales into integer multipliers and shifts for fixed-point DSP math.

Sources: `[backends/cadence/aot/quantizer/quantizer.py:64-171]()`, `[backends/cadence/aot/quantizer/fusion_pass.py:9-210]()`

---

## Comparison of Quantization Schemes

| Backend | Primary DTypes | Granularity | Key Feature |
|---------|----------------|-------------|-------------|
| **Qualcomm QNN** | INT4, INT8, INT16 | Per-block, Per-channel | LLM-optimized per-block weights |
| **ARM TOSA / Ethos-U** | INT8 | Per-channel | Strict TOSA profile compliance and INT32 bias |
| **ARM Cortex-M** | INT8, INT16 | Per-channel, Per-tensor | CMSIS-NN fixed-point multiplier/shift and explicit layout |
| **NXP Neutron** | INT8, INT16 | Per-channel, Per-tensor | Sequential partition anchoring and QDQ clustering |
| **Cadence DSP** | INT8, INT16, INT32 | Per-tensor | Fixed-point DSP math and layer normalization fusion |

Sources: `[backends/qualcomm/quantizer/quantizer.py:29-35]`, `[backends/arm/quantizer/arm_quantizer.py:111-125]()`, `[backends/cortex_m/quantizer/quantizer.py:49-70]()`, `[backends/nxp/quantizer/neutron_quantizer.py:190-215]()`, `[backends/cadence/aot/quantizer/fusion_pass.py:116-132]()`

---

# Page: Backend Delegation Architecture

# Backend Delegation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/compiler-delegate-and-partitioner.md](docs/source/compiler-delegate-and-partitioner.md)
- [exir/backend/backend_api.py](exir/backend/backend_api.py)
- [exir/backend/backend_details.py](exir/backend/backend_details.py)
- [exir/backend/test/BUCK](exir/backend/test/BUCK)
- [exir/backend/test/backend_with_compiler_demo.py](exir/backend/test/backend_with_compiler_demo.py)
- [exir/backend/test/test_delegate_scratch.py](exir/backend/test/test_delegate_scratch.py)
- [exir/backend/test/test_lowered_backend_module.py](exir/backend/test/test_lowered_backend_module.py)
- [exir/dialects/_ops.py](exir/dialects/_ops.py)
- [exir/lowered_backend_module.py](exir/lowered_backend_module.py)
- [exir/print_program.py](exir/print_program.py)
- [exir/serde/export_serialize.py](exir/serde/export_serialize.py)
- [exir/serde/schema.py](exir/serde/schema.py)
- [exir/serde/serialize.py](exir/serde/serialize.py)
- [exir/tests/test_serde.py](exir/tests/test_serde.py)
- [pytest-windows.ini](pytest-windows.ini)
- [runtime/core/device_allocator.cpp](runtime/core/device_allocator.cpp)
- [runtime/core/device_allocator.h](runtime/core/device_allocator.h)
- [runtime/core/test/device_allocator_test.cpp](runtime/core/test/device_allocator_test.cpp)

</details>



## Purpose and Scope

This document describes the backend delegation architecture in ExecuTorch, which enables offloading subgraphs to specialized hardware accelerators and optimized implementations. Backend delegation transforms an Edge dialect program into a format that contains both native ExecuTorch operations and delegated subgraphs that execute on specific backends (Vulkan GPU, Qualcomm HTP/DSP, ARM TOSA/Ethos-U, Cadence DSP, XNNPACK, etc.).

This page covers the core delegation mechanisms common to all backends: partitioning, operator support checking, delegation tagging, `CompileSpec`, and the backend lowering interface (`BackendDetails`). For backend-specific implementation details, refer to the respective child pages:
- [Partitioning and Operator Support](#5.1) — Explains `CapabilityBasedPartitioner` and subgraph extraction.
- [Vulkan GPU Backend](#5.2) — Documenting `VulkanBackend` and the GLSL shader pipeline.
- [Qualcomm QNN Backend](#5.3) — Documenting `QnnBackend` and HTP/DSP execution.
- [ARM TOSA and Ethos-U Backend](#5.4) — Documenting `TOSABackend` and Ethos-U integration.
- [Cadence DSP Backend](#5.5) — Documenting Cadence AOT compilation and HiFi optimizations.
- [XNNPACK CPU Backend](#5.6) — Documenting XNNPACK delegate, compiler, and executor runtime.
- [CUDA / AOTI and Apple Metal Backends](#5.7) — Documenting AOTInductor backends and Apple Metal shims.
- [Native Runtime Backend and CPU/Engine Abstraction](#5.8) — Documenting native runtime package format and engines.
- [Other Backends](#5.9) — Documenting CoreML, MLX, OpenVINO, WebGPU, and micro-accelerator delegates.

Sources: [exir/backend/backend_api.py:43-65](), [exir/backend/backend_details.py:99-106]()

---

## Backend Delegation Pipeline

The backend delegation process transforms an Edge dialect program into an `ExecutorchProgram` containing delegated subgraphs. This happens between the `to_edge()` and `to_executorch()` stages of the compilation pipeline.

Title: "Backend Delegation Data Flow"
```mermaid
graph LR
    subgraph "Input"
        Edge["ExportedProgram"]
    end
    
    subgraph "Backend Delegation (Code Space)"
        API["to_backend"]
        Partitioner["Partitioner.partition"]
        Preprocess["BackendDetails.preprocess"]
    end
    
    subgraph "Output Entities"
        LBM["LoweredBackendModule"]
        Blob["processed_bytes"]
        CS["CompileSpec"]
    end
    
    Edge --> API
    API --> Partitioner
    Partitioner --> Preprocess
    Preprocess --> LBM
    LBM --> Blob
    LBM --> CS
```
Sources: [exir/backend/backend_api.py:43-139](), [exir/lowered_backend_module.py:56-95]()

**Pipeline stages:**

1. **Partitioning**: The `Partitioner` analyzes the graph and tags nodes that can be delegated to a backend using `delegation_tag` metadata [exir/backend/backend_api.py:174-175]().
2. **Lowering**: The `BackendDetails.preprocess()` method transforms tagged subgraphs into backend-specific representations, returning a `PreprocessResult` [exir/backend/backend_details.py:137-140]().
3. **Serialization**: Lowered subgraphs are serialized into binary blobs (`processed_bytes`) and wrapped in a `LoweredBackendModule` [exir/lowered_backend_module.py:77-95]().
4. **Execution**: The runtime dispatches delegated subgraphs using the `executorch_call_delegate` higher-order operator [exir/backend/backend_api.py:26-26]().

Sources: [exir/backend/backend_api.py:26-175](), [exir/backend/backend_details.py:137-140](), [exir/lowered_backend_module.py:77-95]()

---

## Core Components

### Partitioner and Backend Interface

All backends implement a `Partitioner` subclass to identify delegatable operations and a `BackendDetails` subclass to handle the compilation (preprocessing) of those operations.

Title: "Backend Delegation Entity Mapping"
```mermaid
graph TB
    subgraph "Search & Tagging (Partitioner)"
        P_Base["Partitioner"]
        P_Result["PartitionResult"]
        P_Impl["CapabilityBasedPartitioner"]
    end
    
    subgraph "Lowering & Compilation (Backend)"
        B_Details["BackendDetails"]
        B_Pre["preprocess"]
        B_Res["PreprocessResult"]
        B_Spec["CompileSpec"]
    end
    
    subgraph "Runtime Representation"
        LBM["LoweredBackendModule"]
        Call["executorch_call_delegate"]
    end
    
    P_Base --> P_Impl
    P_Impl -- returns --> P_Result
    
    B_Details -- implements --> B_Pre
    B_Pre -- takes --> B_Spec
    B_Pre -- returns --> B_Res
    
    B_Res -- initializes --> LBM
    LBM -- invoked_by --> Call
```
Sources: [exir/backend/backend_api.py:43-139](), [exir/backend/backend_details.py:99-158](), [exir/lowered_backend_module.py:56-95]()

**Key classes:**

| Class | Purpose | File |
| :--- | :--- | :--- |
| `Partitioner` | Base interface for identifying delegatable subgraphs. | [exir/backend/partitioner.py:34-47]() |
| `BackendDetails` | Base class for backend-specific preprocessing logic. | [exir/backend/backend_details.py:99-105]() |
| `LoweredBackendModule` | A `torch.nn.Module` subclass that wraps a lowered backend artifact. | [exir/lowered_backend_module.py:56-76]() |
| `CompileSpec` | Static metadata to configure the backend compilation process. | [exir/backend/compile_spec_schema.py:17]() |
| `PreprocessResult` | Wraps `processed_bytes`, scratch specs, and debug handle maps. | [exir/backend/backend_details.py:55-87]() |

Sources: [exir/backend/partitioner.py:34-47](), [exir/backend/backend_details.py:55-105](), [exir/lowered_backend_module.py:56-76](), [exir/backend/compile_spec_schema.py:17]()

---

### Operator Support Checking and Partitioning

Each backend determines if a node is delegatable by checking data types, tensor shapes, and operator-specific constraints via its partitioner.

*   **Partitioning API**: The `to_backend(edge_program, partitioner)` call invokes the partitioner, generating a `PartitionResult` [exir/backend/backend_api.py:60-63]().
*   **Delegation Tagging**: Nodes are grouped by assigning a `delegation_tag` in their metadata dictionary [exir/backend/backend_api.py:174-180]().
*   **Subgraph Extraction**: Connected tagged nodes are extracted into isolated subgraphs for lowering.

Sources: [exir/backend/backend_api.py:60-180]()

---

### Backend Preprocessing and Lowering

The `BackendDetails.preprocess` method serves as the entry point for backend-specific compilation.

1.  **Input**: An `ExportedProgram` in Edge dialect and a list of `CompileSpec` objects [exir/backend/backend_details.py:137-140]().
2.  **Compilation**: The backend executes internal translation, optimization, and target binary generation.
3.  **Output**: A `PreprocessResult` containing `processed_bytes`, `debug_handle_map`, and optional `scratch_specs` [exir/backend/backend_details.py:55-87]().

Sources: [exir/backend/backend_details.py:55-87](), [exir/backend/backend_details.py:137-140]()

---

## Major Backend Categories

ExecuTorch supports a wide array of hardware backends. Detailed architecture and runtime flows are documented in the respective child pages:

- **CPU and General Backends**: XNNPACK (`backends/xnnpack`), Native Runtime (`backends/native`), OpenVINO, WebGPU.
- **GPU Backends**: Vulkan (`backends/vulkan`), Apple Metal (`backends/apple/mps`), CUDA / AOTI (`backends/cuda`).
- **NPU and DSP Backends**: Qualcomm QNN (`backends/qualcomm`), ARM TOSA & Ethos-U (`backends/arm`), Cadence DSP (`backends/cadence`), Apple CoreML / MLX (`backends/apple/coreml`), Samsung Exynos ENN, MediaTek NPU, NXP Neutron.

For comprehensive deep dives into each backend's pass pipeline, custom operators, quantization, and runtime execution, navigate to sections [Partitioning and Operator Support](#5.1) through [Other Backends](#5.9).

Sources: [exir/backend/backend_details.py:99-105]()

---

# Page: Partitioning and Operator Support

# Partitioning and Operator Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/apple/coreml/compiler/torch_ops.py](backends/apple/coreml/compiler/torch_ops.py)
- [backends/apple/coreml/test/test_torch_ops.py](backends/apple/coreml/test/test_torch_ops.py)
- [backends/arm/operator_support/clone_dim_order_support.py](backends/arm/operator_support/clone_dim_order_support.py)
- [backends/arm/test/misc/test_partition_decomposed_quantized_ops.py](backends/arm/test/misc/test_partition_decomposed_quantized_ops.py)
- [backends/arm/test/passes/test_remove_clone_pass.py](backends/arm/test/passes/test_remove_clone_pass.py)
- [backends/cuda/tests/test_device_placement.py](backends/cuda/tests/test_device_placement.py)
- [docs/source/backends-overview.md](docs/source/backends-overview.md)
- [docs/source/backends/cuda/cuda-overview.md](docs/source/backends/cuda/cuda-overview.md)
- [docs/source/backends/tensorrt/tensorrt-overview.md](docs/source/backends/tensorrt/tensorrt-overview.md)
- [docs/source/compiler-delegate-and-partitioner.md](docs/source/compiler-delegate-and-partitioner.md)
- [exir/backend/backend_api.py](exir/backend/backend_api.py)
- [exir/backend/backend_details.py](exir/backend/backend_details.py)
- [exir/backend/canonical_partitioners/group_partitioner.py](exir/backend/canonical_partitioners/group_partitioner.py)
- [exir/backend/test/BUCK](exir/backend/test/BUCK)
- [exir/backend/test/backend_with_compiler_demo.py](exir/backend/test/backend_with_compiler_demo.py)
- [exir/backend/test/test_delegate_scratch.py](exir/backend/test/test_delegate_scratch.py)
- [exir/backend/test/test_group_partitioner.py](exir/backend/test/test_group_partitioner.py)
- [exir/backend/test/test_lowered_backend_module.py](exir/backend/test/test_lowered_backend_module.py)
- [exir/capture/_config.py](exir/capture/_config.py)
- [exir/dialects/_ops.py](exir/dialects/_ops.py)
- [exir/lowered_backend_module.py](exir/lowered_backend_module.py)
- [exir/passes/BUCK](exir/passes/BUCK)
- [exir/passes/__init__.py](exir/passes/__init__.py)
- [exir/passes/constant_prop_pass.py](exir/passes/constant_prop_pass.py)
- [exir/passes/convert_constant_dim_order_pass.py](exir/passes/convert_constant_dim_order_pass.py)
- [exir/passes/dim_order_ops_registry.py](exir/passes/dim_order_ops_registry.py)
- [exir/passes/legalize_portable_dim_order_pass.py](exir/passes/legalize_portable_dim_order_pass.py)
- [exir/passes/memory_format_ops_pass.py](exir/passes/memory_format_ops_pass.py)
- [exir/passes/propagate_device_config.py](exir/passes/propagate_device_config.py)
- [exir/passes/propagate_device_pass.py](exir/passes/propagate_device_pass.py)
- [exir/passes/scalar_to_tensor_pass.py](exir/passes/scalar_to_tensor_pass.py)
- [exir/print_program.py](exir/print_program.py)
- [exir/program/_program.py](exir/program/_program.py)
- [exir/serde/export_serialize.py](exir/serde/export_serialize.py)
- [exir/serde/schema.py](exir/serde/schema.py)
- [exir/serde/serialize.py](exir/serde/serialize.py)
- [exir/tests/targets.bzl](exir/tests/targets.bzl)
- [exir/tests/test_legalize_portable_dim_order_pass.py](exir/tests/test_legalize_portable_dim_order_pass.py)
- [exir/tests/test_memory_format_ops_pass.py](exir/tests/test_memory_format_ops_pass.py)
- [exir/tests/test_memory_format_ops_pass_utils.py](exir/tests/test_memory_format_ops_pass_utils.py)
- [exir/tests/test_passes.py](exir/tests/test_passes.py)
- [exir/tests/test_propagate_device_pass.py](exir/tests/test_propagate_device_pass.py)
- [exir/tests/test_serde.py](exir/tests/test_serde.py)
- [exir/tracer.py](exir/tracer.py)
- [pytest-windows.ini](pytest-windows.ini)
- [runtime/core/device_allocator.cpp](runtime/core/device_allocator.cpp)
- [runtime/core/device_allocator.h](runtime/core/device_allocator.h)
- [runtime/core/test/device_allocator_test.cpp](runtime/core/test/device_allocator_test.cpp)

</details>



## Purpose and Scope

This page documents the **partitioning mechanism** used to identify subgraphs in an `ExportedProgram` that can be delegated to hardware-accelerated backends. Partitioning determines which nodes are suitable for delegation based on operator support checks, quantization constraints, and backend-specific requirements.

The partitioning process typically happens within the `to_backend` API, which transforms an `ExportedProgram` in the Edge dialect into a program containing `executorch_call_delegate` nodes [exir/backend/backend_api.py:44-134]().

**Key concepts covered:**
- `Partitioner` interface and `PartitionResult` [exir/backend/partitioner.py:20-103]()
- `CapabilityBasedPartitioner` and node tagging [exir/backend/backend_api.py:163-228]()
- `OperatorSupportBase` for declaring hardware capabilities [exir/backend/canonical_partitioners/group_partitioner.py:41-75]()
- Subgraph extraction and `LoweredBackendModule` [exir/lowered_backend_module.py:54-133]()
- Canonical partitioners (Group, Pattern-Op, and All-Node) [exir/backend/canonical_partitioners/group_partitioner.py:41-65]()

---

## Partitioning Architecture Overview

Backend partitioning occurs after model export and quantization but before lowering to backend-specific formats. Partitioners identify compatible nodes and group them into functional units.

### Partitioner Interface and Data Flow

The partitioning logic is encapsulated in the `Partitioner` interface. It consumes an `ExportedProgram` and returns a `PartitionResult`.

Title: "Partitioner Data Flow"
```mermaid
graph LR
    subgraph "Input Space"
        EP["ExportedProgram"]
        CS["CompileSpecList"]
    end

    subgraph "Logic Space (Partitioner)"
        PART["Partitioner.partition()"]
        OPSUP["OperatorSupportBase"]
        CBP["CapabilityBasedPartitioner"]
    end

    subgraph "Output Space"
        PR["PartitionResult"]
        TAGGED["TaggedGraphModule"]
        DS["DelegationSpecMapping"]
    end

    EP --> PART
    CS --> PART
    PART --> OPSUP
    OPSUP --> CBP
    CBP --> TAGGED
    TAGGED --> PR
    PR --> DS
```
Sources: [exir/backend/partitioner.py:20-103](), [exir/backend/backend_api.py:44-64]()

The `Partitioner` walks the graph and tags each node with a `delegation_tag` string (e.g., `"tag0"`, `"tag1"`) in the node's `meta` dictionary [exir/backend/backend_api.py:163-174](). These tags map to a `DelegationSpec`, which contains the `backend_id` and the `CompileSpec` for that specific partition [exir/backend/partitioner.py:19-33]().

### Key Components

| Class/Entity | File Path | Role |
| :--- | :--- | :--- |
| `Partitioner` | [exir/backend/partitioner.py:36-103]() | Abstract base class for defining backend-specific partitioning logic. |
| `PartitionResult` | [exir/backend/partitioner.py:106-114]() | Container for the tagged `ExportedProgram` and the mapping of tags to `DelegationSpec`. |
| `CapabilityBasedPartitioner` | [exir/backend/canonical_partitioners/group_partitioner.py:41-41]() | A standard FX utility (extended by ExecuTorch) to group supported nodes into greedy partitions. |
| `OperatorSupportBase` | [exir/backend/canonical_partitioners/group_partitioner.py:70-70]() | Interface for checking if a specific `torch.fx.Node` is compatible with a backend. |

Sources: [exir/backend/partitioner.py:20-114](), [exir/backend/canonical_partitioners/group_partitioner.py:41-75]()

---

## Operator Support Checking

Backends declare support through the `OperatorSupportBase` interface. This is typically implemented as a chain of checks to verify if an operation can be offloaded to hardware.

### Support Check Categories
1. **Operator Inclusion:** Checking if the `node.target` exists in the backend's supported operator list.
2. **Constraint Validation:** Checking tensor ranks, dtypes, or specific attribute values (e.g., only 4D convolutions supported) [backends/test/suite/runner.py:50-65]().
3. **Pattern Matching:** Identifying fusable sequences (e.g., `dq -> op -> q`) to be replaced by a single backend op [exir/backend/utils.py:106-162]().

### Test Suite Support
The test runner uses `UNSUPPORTED_PORTABLE_OPS` and rank checks to skip tests that the portable kernel library cannot execute [backends/test/suite/runner.py:17-24](), [backends/test/suite/runner.py:50-65]().

Sources: [backends/test/suite/runner.py:17-65](), [exir/backend/utils.py:106-162]()

---

## Delegation Tagging and Subgraph Extraction

Once nodes are tagged, ExecuTorch transforms the graph by extracting the tagged subgraphs into submodules.

### Tagging Rules
- **Placeholders:** Only placeholders for parameters, buffers, or lifted constants should be tagged [exir/backend/backend_api.py:177-185]().
- **Outputs:** Output nodes must **never** be tagged [exir/backend/backend_api.py:175-176]().
- **Consistency:** If a constant data node (placeholder) is tagged, all its users must belong to the same tag to ensure consistent ownership [exir/backend/backend_api.py:188-195]().

### Subgraph Extraction Flow
1. **Group Nodes:** Collect all nodes sharing the same `delegation_tag` [exir/backend/backend_api.py:163-174]().
2. **Create Submodule:** Use `create_submodule_from_nodes` to move these nodes into a new `torch.fx.GraphModule` [exir/backend/utils.py:164-166]().
3. **Preprocess:** Call the backend's `preprocess` method on the extracted subgraph to generate the compiled blob [exir/backend/backend_api.py:115-118]().
4. **Lowered Module:** Wrap the compiled blob and original subgraph in a `LoweredBackendModule` [exir/lowered_backend_module.py:54-85]().
5. **Call Delegate:** Replace the original nodes in the main graph with a single `executorch_call_delegate` node pointing to the `LoweredBackendModule` [exir/backend/backend_api.py:26-34]().

Sources: [exir/backend/backend_api.py:26-195](), [exir/lowered_backend_module.py:54-85]()

---

## Canonical Partitioners

ExecuTorch provides "Canonical Partitioners" to simplify common partitioning tasks.

### 1. Group Based Partitioner
The `GroupBasedPartitioner` extends the standard `CapabilityBasedPartitioner`. It allows for explicit grouping of nodes that should be kept together in the same partition, even if they are not topologically adjacent [exir/backend/canonical_partitioners/group_partitioner.py:41-65]().

**Key Features:**
- **Explicit Node Grouping:** Specifies groups of nodes that must stay together [exir/backend/canonical_partitioners/group_partitioner.py:50-51]().
- **Cycle Prevention:** Uses a `_DependencyViewer` to ensure merging partitions doesn't create cycles in the execution graph [exir/backend/canonical_partitioners/group_partitioner.py:18-40](), [exir/backend/canonical_partitioners/group_partitioner.py:98-135]().
- **Single Node Control:** Options to allow or disallow single-node partitions [exir/backend/canonical_partitioners/group_partitioner.py:55-56]().

### 2. All-Node Partitioner
Used primarily for testing or for backends that can consume the entire graph. It attempts to tag every node in the graph module for delegation [exir/backend/test/test_backends_lifted.py:147-148]().

Title: "Partitioning Code Entity Map"
```mermaid
graph TD
    subgraph "exir/backend/backend_api.py"
        TB["to_backend"]
        GNT["_get_node_list_with_same_tag"]
    end

    subgraph "exir/backend/partitioner.py"
        PI["Partitioner"]
        DS["DelegationSpec"]
        PR["PartitionResult"]
    end

    subgraph "exir/backend/canonical_partitioners/"
        GBP["GroupBasedPartitioner"]
        DV["_DependencyViewer"]
    end

    TB --> PI
    PI --> PR
    PR --> DS
    GBP --> DV
    GNT --> TB
```
Sources: [exir/backend/backend_api.py:44-134](), [exir/backend/partitioner.py:20-114](), [exir/backend/canonical_partitioners/group_partitioner.py:18-82]()

---

## Constant Duplication Pass

In many partitioning scenarios, a single constant (like a weight buffer) might be used by multiple partitions or by both a partitioned and a non-partitioned part of the graph.

ExecuTorch uses `_maybe_duplicate_constant_nodes` to clone constant `placeholder` nodes so that each partition has its own unique copy [exir/backend/backend_api.py:21-24](). This is critical because a `placeholder` can only be tagged for one partition; duplication allows the same data to be "owned" by multiple delegated segments.

Sources: [exir/backend/backend_api.py:21-24](), [exir/backend/utils.py:18-20]()

---

## Operator Support in Testing

The ExecuTorch test suite uses these partitioning mechanisms to validate backend implementations.

### Test Runner Flow
1. **Discovery:** Find tests for specific operators [backends/test/suite/discovery.py:28-30]().
2. **Export & Lower:** Export the model to Edge dialect and apply the backend's partitioner [backends/test/suite/runner.py:152-166]().
3. **Verification:** Check if the expected number of nodes were delegated using `count_ops` [backends/test/suite/runner.py:171-178]().
4. **Execution:** Run the resulting `.pte` file and compare results [backends/test/suite/runner.py:197-210]().

Sources: [backends/test/suite/runner.py:87-210](), [backends/test/suite/reporting.py:12-38]()

---

# Page: Vulkan GPU Backend

# Vulkan GPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/test-cuda-build.sh](.ci/scripts/test-cuda-build.sh)
- [.ci/scripts/test_minimal_wheel.sh](.ci/scripts/test_minimal_wheel.sh)
- [.ci/scripts/tests/test_cuda_workflow.py](.ci/scripts/tests/test_cuda_workflow.py)
- [backends/cuda/runtime/platform/platform.cpp](backends/cuda/runtime/platform/platform.cpp)
- [backends/qualcomm/serialization/qc_schema_serialize.py](backends/qualcomm/serialization/qc_schema_serialize.py)
- [backends/transforms/fuse_conv_with_clamp.py](backends/transforms/fuse_conv_with_clamp.py)
- [backends/vulkan/CMakeLists.txt](backends/vulkan/CMakeLists.txt)
- [backends/vulkan/_passes/__init__.py](backends/vulkan/_passes/__init__.py)
- [backends/vulkan/_passes/conv1d_as_conv2d.py](backends/vulkan/_passes/conv1d_as_conv2d.py)
- [backends/vulkan/_passes/insert_prepack_nodes.py](backends/vulkan/_passes/insert_prepack_nodes.py)
- [backends/vulkan/_passes/remove_redundant_ops.py](backends/vulkan/_passes/remove_redundant_ops.py)
- [backends/vulkan/_passes/squeeze_unsqueeze_inputs.py](backends/vulkan/_passes/squeeze_unsqueeze_inputs.py)
- [backends/vulkan/_passes/tag_memory_meta_pass.py](backends/vulkan/_passes/tag_memory_meta_pass.py)
- [backends/vulkan/cmake/ShaderLibrary.cmake](backends/vulkan/cmake/ShaderLibrary.cmake)
- [backends/vulkan/custom_ops_lib.py](backends/vulkan/custom_ops_lib.py)
- [backends/vulkan/op_registry.py](backends/vulkan/op_registry.py)
- [backends/vulkan/partitioner/vulkan_partitioner.py](backends/vulkan/partitioner/vulkan_partitioner.py)
- [backends/vulkan/patterns/BUCK](backends/vulkan/patterns/BUCK)
- [backends/vulkan/patterns/__init__.py](backends/vulkan/patterns/__init__.py)
- [backends/vulkan/patterns/quantized_convolution.py](backends/vulkan/patterns/quantized_convolution.py)
- [backends/vulkan/patterns/quantized_embedding.py](backends/vulkan/patterns/quantized_embedding.py)
- [backends/vulkan/patterns/quantized_linear.py](backends/vulkan/patterns/quantized_linear.py)
- [backends/vulkan/patterns/swiglu.py](backends/vulkan/patterns/swiglu.py)
- [backends/vulkan/patterns/weight_packing_utils.py](backends/vulkan/patterns/weight_packing_utils.py)
- [backends/vulkan/runtime/gen_vulkan_spv.py](backends/vulkan/runtime/gen_vulkan_spv.py)
- [backends/vulkan/runtime/graph/ops/glsl/activations.h](backends/vulkan/runtime/graph/ops/glsl/activations.h)
- [backends/vulkan/runtime/graph/ops/glsl/apply_rotary_emb_interleaved.glsl](backends/vulkan/runtime/graph/ops/glsl/apply_rotary_emb_interleaved.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/apply_rotary_emb_interleaved.yaml](backends/vulkan/runtime/graph/ops/glsl/apply_rotary_emb_interleaved.yaml)
- [backends/vulkan/runtime/graph/ops/glsl/common.glslh](backends/vulkan/runtime/graph/ops/glsl/common.glslh)
- [backends/vulkan/runtime/graph/ops/glsl/embedding_buffer.glsl](backends/vulkan/runtime/graph/ops/glsl/embedding_buffer.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/embedding_buffer.yaml](backends/vulkan/runtime/graph/ops/glsl/embedding_buffer.yaml)
- [backends/vulkan/runtime/graph/ops/glsl/embedding_legacy.glsl](backends/vulkan/runtime/graph/ops/glsl/embedding_legacy.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/embedding_legacy.yaml](backends/vulkan/runtime/graph/ops/glsl/embedding_legacy.yaml)
- [backends/vulkan/runtime/graph/ops/glsl/embedding_q4gsw.glsl](backends/vulkan/runtime/graph/ops/glsl/embedding_q4gsw.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/embedding_q4gsw.yaml](backends/vulkan/runtime/graph/ops/glsl/embedding_q4gsw.yaml)
- [backends/vulkan/runtime/graph/ops/glsl/embedding_texture.glsl](backends/vulkan/runtime/graph/ops/glsl/embedding_texture.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/embedding_texture.yaml](backends/vulkan/runtime/graph/ops/glsl/embedding_texture.yaml)
- [backends/vulkan/runtime/graph/ops/glsl/index_select.glsl](backends/vulkan/runtime/graph/ops/glsl/index_select.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/indexing.glslh](backends/vulkan/runtime/graph/ops/glsl/indexing.glslh)
- [backends/vulkan/runtime/graph/ops/glsl/max_pool2d.glsl](backends/vulkan/runtime/graph/ops/glsl/max_pool2d.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/max_pool2d.yaml](backends/vulkan/runtime/graph/ops/glsl/max_pool2d.yaml)
- [backends/vulkan/runtime/graph/ops/glsl/rotary_embedding.glsl](backends/vulkan/runtime/graph/ops/glsl/rotary_embedding.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/rotary_embedding.yaml](backends/vulkan/runtime/graph/ops/glsl/rotary_embedding.yaml)
- [backends/vulkan/runtime/graph/ops/glsl/scalar_tensor.glsl](backends/vulkan/runtime/graph/ops/glsl/scalar_tensor.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/scalar_tensor.yaml](backends/vulkan/runtime/graph/ops/glsl/scalar_tensor.yaml)
- [backends/vulkan/runtime/graph/ops/glsl/unary_op.glsl](backends/vulkan/runtime/graph/ops/glsl/unary_op.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/unary_op.yaml](backends/vulkan/runtime/graph/ops/glsl/unary_op.yaml)
- [backends/vulkan/runtime/graph/ops/impl/BatchNorm.cpp](backends/vulkan/runtime/graph/ops/impl/BatchNorm.cpp)
- [backends/vulkan/runtime/graph/ops/impl/Embedding.cpp](backends/vulkan/runtime/graph/ops/impl/Embedding.cpp)
- [backends/vulkan/runtime/graph/ops/impl/EmbeddingQ4gsw.cpp](backends/vulkan/runtime/graph/ops/impl/EmbeddingQ4gsw.cpp)
- [backends/vulkan/runtime/graph/ops/impl/Flip.cpp](backends/vulkan/runtime/graph/ops/impl/Flip.cpp)
- [backends/vulkan/runtime/graph/ops/impl/GridPriors.cpp](backends/vulkan/runtime/graph/ops/impl/GridPriors.cpp)
- [backends/vulkan/runtime/graph/ops/impl/IndexSelect.cpp](backends/vulkan/runtime/graph/ops/impl/IndexSelect.cpp)
- [backends/vulkan/runtime/graph/ops/impl/Pool.cpp](backends/vulkan/runtime/graph/ops/impl/Pool.cpp)
- [backends/vulkan/runtime/graph/ops/impl/RotaryEmbedding.cpp](backends/vulkan/runtime/graph/ops/impl/RotaryEmbedding.cpp)
- [backends/vulkan/runtime/graph/ops/impl/ScalarTensor.cpp](backends/vulkan/runtime/graph/ops/impl/ScalarTensor.cpp)
- [backends/vulkan/runtime/graph/ops/impl/SymIntOps.cpp](backends/vulkan/runtime/graph/ops/impl/SymIntOps.cpp)
- [backends/vulkan/runtime/graph/ops/impl/UnaryOp.cpp](backends/vulkan/runtime/graph/ops/impl/UnaryOp.cpp)
- [backends/vulkan/runtime/vk_api/Adapter.cpp](backends/vulkan/runtime/vk_api/Adapter.cpp)
- [backends/vulkan/runtime/vk_api/Adapter.h](backends/vulkan/runtime/vk_api/Adapter.h)
- [backends/vulkan/runtime/vk_api/Device.cpp](backends/vulkan/runtime/vk_api/Device.cpp)
- [backends/vulkan/runtime/vk_api/Device.h](backends/vulkan/runtime/vk_api/Device.h)
- [backends/vulkan/runtime/vk_api/Exception.cpp](backends/vulkan/runtime/vk_api/Exception.cpp)
- [backends/vulkan/runtime/vk_api/Exception.h](backends/vulkan/runtime/vk_api/Exception.h)
- [backends/vulkan/runtime/vk_api/Runtime.cpp](backends/vulkan/runtime/vk_api/Runtime.cpp)
- [backends/vulkan/runtime/vk_api/Runtime.h](backends/vulkan/runtime/vk_api/Runtime.h)
- [backends/vulkan/runtime/vk_api/Shader.cpp](backends/vulkan/runtime/vk_api/Shader.cpp)
- [backends/vulkan/runtime/vk_api/Shader.h](backends/vulkan/runtime/vk_api/Shader.h)
- [backends/vulkan/runtime/vk_api/memory/vma_api.cpp](backends/vulkan/runtime/vk_api/memory/vma_api.cpp)
- [backends/vulkan/runtime/vk_api/memory/vma_api.h](backends/vulkan/runtime/vk_api/memory/vma_api.h)
- [backends/vulkan/serialization/vulkan_graph_builder.py](backends/vulkan/serialization/vulkan_graph_builder.py)
- [backends/vulkan/serialization/vulkan_graph_serialize.py](backends/vulkan/serialization/vulkan_graph_serialize.py)
- [backends/vulkan/targets.bzl](backends/vulkan/targets.bzl)
- [backends/vulkan/test/CMakeLists.txt](backends/vulkan/test/CMakeLists.txt)
- [backends/vulkan/test/compute_api_tests.bzl](backends/vulkan/test/compute_api_tests.bzl)
- [backends/vulkan/test/custom_ops/targets.bzl](backends/vulkan/test/custom_ops/targets.bzl)
- [backends/vulkan/test/op_tests/CMakeLists.txt](backends/vulkan/test/op_tests/CMakeLists.txt)
- [backends/vulkan/test/op_tests/cases.py](backends/vulkan/test/op_tests/cases.py)
- [backends/vulkan/test/op_tests/generate_op_correctness_tests.py](backends/vulkan/test/op_tests/generate_op_correctness_tests.py)
- [backends/vulkan/test/op_tests/sdpa_av_test.cpp](backends/vulkan/test/op_tests/sdpa_av_test.cpp)
- [backends/vulkan/test/scripts/test_model.sh](backends/vulkan/test/scripts/test_model.sh)
- [backends/vulkan/test/scripts/test_op.sh](backends/vulkan/test/scripts/test_op.sh)
- [backends/vulkan/test/targets.bzl](backends/vulkan/test/targets.bzl)
- [backends/vulkan/test/test_serialization.py](backends/vulkan/test/test_serialization.py)
- [backends/vulkan/test/test_vulkan_delegate.py](backends/vulkan/test/test_vulkan_delegate.py)
- [backends/vulkan/test/test_vulkan_graph_builder.py](backends/vulkan/test/test_vulkan_graph_builder.py)
- [backends/vulkan/test/test_vulkan_passes.py](backends/vulkan/test/test_vulkan_passes.py)
- [backends/vulkan/test/test_vulkan_tensor_repr.py](backends/vulkan/test/test_vulkan_tensor_repr.py)
- [backends/vulkan/utils.py](backends/vulkan/utils.py)
- [backends/vulkan/vulkan_preprocess.py](backends/vulkan/vulkan_preprocess.py)
- [backends/xnnpack/partition/graphs/bilinear_2d.py](backends/xnnpack/partition/graphs/bilinear_2d.py)
- [backends/xnnpack/serialization/xnnpack_graph_serialize.py](backends/xnnpack/serialization/xnnpack_graph_serialize.py)
- [devtools/bundled_program/serialize/__init__.py](devtools/bundled_program/serialize/__init__.py)
- [devtools/etdump/serialize.py](devtools/etdump/serialize.py)
- [devtools/etdump/tests/serialize_test.py](devtools/etdump/tests/serialize_test.py)
- [examples/vulkan/__init__.py](examples/vulkan/__init__.py)
- [exir/_serialize/_flatbuffer.py](exir/_serialize/_flatbuffer.py)
- [exir/_serialize/_flatbuffer_program.py](exir/_serialize/_flatbuffer_program.py)
- [exir/_serialize/generate_program.py](exir/_serialize/generate_program.py)
- [exir/_serialize/generated/__init__.py](exir/_serialize/generated/__init__.py)
- [exir/_serialize/generated/executorch_flatbuffer/AllocationDetails.py](exir/_serialize/generated/executorch_flatbuffer/AllocationDetails.py)
- [exir/_serialize/generated/executorch_flatbuffer/BackendDelegate.py](exir/_serialize/generated/executorch_flatbuffer/BackendDelegate.py)
- [exir/_serialize/test/test_flatbuffer.py](exir/_serialize/test/test_flatbuffer.py)
- [exir/_serialize/test/test_flatbuffer_program.py](exir/_serialize/test/test_flatbuffer_program.py)
- [exir/serde/schema_check.py](exir/serde/schema_check.py)
- [install_utils.py](install_utils.py)
- [schema/CMakeLists.txt](schema/CMakeLists.txt)

</details>



This document describes the Vulkan Backend system for ExecuTorch, which enables GPU-accelerated model inference on devices with Vulkan support. The Vulkan backend targets mobile and embedded devices, providing efficient execution through compute shaders and optimized memory layouts.

For information about backend delegation architecture, see Backend Partitioning and Operator Support [5.1]().

## Architecture Overview

The Vulkan backend follows a compile-once, execute-many architecture. During compilation, the model graph is partitioned, transformed, and serialized into a Vulkan-specific format. At runtime, the serialized graph is loaded and executed without re-encoding command buffers between inferences.

### Compilation Pipeline

Compilation Flow with Key Code Entities

```mermaid
graph TB
    EP["ExportedProgram"]
    PART["VulkanPartitioner<br/>vulkan_partitioner.py"]
    PREPROC["VulkanBackend.preprocess()<br/>vulkan_preprocess.py:149"]
    
    subgraph "Graph Transformations"
        FUSE["FusePatternsPass<br/>_passes/fuse_patterns.py"]
        ADDMM["AddmmToLinearTransform<br/>transforms/addmm_mm_to_linear.py"]
        QUANT["FuseQuantizedOpsTransform<br/>_passes/__init__.py"]
        PREPACK["insert_prepack_nodes()<br/>_passes/__init__.py"]
    end
    
    TAG["TagMemoryMetaPass<br/>_passes/tag_memory_meta_pass.py:134"]
    BUILDER["VkGraphBuilder<br/>vulkan_graph_builder.py"]
    SERIAL["serialize_vulkan_graph()<br/>vulkan_graph_serialize.py"]
    
    subgraph "Serialized Format"
        VKGRAPH["VkGraph flatbuffer"]
    end
    
    PTE[".pte File"]
    
    EP --> PART
    PART --> PREPROC
    PREPROC --> FUSE
    FUSE --> ADDMM
    ADDMM --> QUANT
    QUANT --> PREPACK
    PREPACK --> TAG
    TAG --> BUILDER
    BUILDER --> VKGRAPH
    VKGRAPH --> SERIAL
    SERIAL --> PTE
```

**Sources**: [backends/vulkan/vulkan_preprocess.py:149-297](), [backends/vulkan/partitioner/vulkan_partitioner.py:1-580](), [backends/vulkan/_passes/tag_memory_meta_pass.py:134-180]()

### Runtime Execution

Runtime Loading and Execution Flow

```mermaid
graph TB
    PTE[".pte File<br/>Flatbuffer data"]
    
    subgraph "Backend Initialization"
        INIT["VulkanBackend::init()<br/>VulkanBackend.cpp"]
        CGRAPH["ComputeGraph<br/>ComputeGraph.h"]
    end
    
    subgraph "Execution Phases"
        PREPACK["PrepackNode"]
        EXEC["ExecuteNode"]
        SUBMIT["submit_cmd_to_gpu<br/>ComputeGraph.cpp"]
    end
    
    subgraph "GPU Resources"
        VTENSOR["vTensor<br/>Tensor.h:150"]
        CONTEXT["api::Context<br/>Context.h"]
    end
    
    PTE --> INIT
    INIT --> CGRAPH
    CGRAPH --> PREPACK
    CGRAPH --> EXEC
    PREPACK --> CONTEXT
    EXEC --> CONTEXT
    CONTEXT --> SUBMIT
    EXEC --> VTENSOR
```

**Sources**: [backends/vulkan/runtime/vk_api/Adapter.cpp:1-178](), [backends/vulkan/utils.py:1-2086]()

## Operator Support and Registry

The Vulkan backend maintains a registry of supported operators through `vulkan_supported_ops`, where each operator is associated with an `OpFeatures` object that describes its capabilities and memory requirements.

### OpFeatures Structure

The `OpFeatures` class in [backends/vulkan/op_registry.py:28-105]() describes operator capabilities and memory requirements. Each operator in `vulkan_supported_ops` is associated with an `OpFeatures` instance.

OpFeatures Attributes and Methods

```mermaid
graph TB
    OP["OpFeatures<br/>op_registry.py:28"]
    
    subgraph "Storage Constraints"
        INPUT["inputs_storage<br/>TensorRepSetList<br/>op_registry.py:85"]
        OUTPUT["outputs_storage<br/>TensorRepSetList<br/>op_registry.py:88"]
    end
    
    subgraph "Dtype Constraints"
        INPUTDT["inputs_dtypes<br/>DtypeSetList<br/>op_registry.py:77"]
        OUTPUTDT["outputs_dtypes<br/>DtypeSetList<br/>op_registry.py:80"]
    end
    
    subgraph "Capability Flags"
        RESIZE["supports_resize<br/>bool<br/>op_registry.py:96"]
        HIGHDIM["supports_highdim<br/>bool<br/>op_registry.py:97"]
        PREPACK["supports_prepacking<br/>bool<br/>op_registry.py:98"]
    end
    
    subgraph "Validation Functions"
        CHECK["are_node_inputs_supported_fn<br/>Callable<br/>op_registry.py:100"]
        PICK["pick_io_storage_fn<br/>Callable<br/>op_registry.py:104"]
        CHECKDT["check_dtypes()<br/>op_registry.py:106"]
        MAKEREP["make_op_repsets()<br/>op_registry.py:117"]
    end
    
    OP --> INPUT
    OP --> OUTPUT
    OP --> INPUTDT
    OP --> OUTPUTDT
    OP --> RESIZE
    OP --> HIGHDIM
    OP --> PREPACK
    OP --> CHECK
    OP --> PICK
    OP --> CHECKDT
    OP --> MAKEREP
```

**Sources**: [backends/vulkan/op_registry.py:28-131]()

### Operator Categories

| Category | Examples | Storage Types | Features |
|----------|----------|---------------|----------|
| Binary Elementwise | `add`, `sub`, `mul`, `div` | `ANY_STORAGE` | Dynamic shapes [backends/vulkan/test/op_tests/cases.py:43-90]() |
| Matrix Multiplication | `mm`, `bmm`, `linear` | `CONTIGUOUS_ANY` | Prepacking [backends/vulkan/test/op_tests/cases.py:132-198]() |
| Convolution | `convolution`, `conv2d` | `CHANNELS_PACKED_TEXTURE` | Prepacking [backends/vulkan/custom_ops_lib.py:35-71]() |
| Ephemeral Ops | `getitem`, `sym_size` | `ANY_STORAGE` | Handled symbolically [backends/vulkan/op_registry.py:164-179]() |

**Sources**: [backends/vulkan/op_registry.py:1-2183](), [backends/vulkan/test/op_tests/cases.py:1-2467]()

### Registration Example

The registry uses the `@update_features` decorator to associate operators with their feature descriptors:

```python
# Binary ops support any storage type with dynamic shapes
@update_features([
    exir_ops.edge.aten.add.Tensor,
    exir_ops.edge.aten.sub.Tensor,
    exir_ops.edge.aten.mul.Tensor,
])
def register_binary_op():
    return OpFeatures(
        inputs_storage=utils.ANY_STORAGE,
        supports_resize=True,
    )
```

**Sources**: [backends/vulkan/op_registry.py:141-156]()

## Graph Partitioning

The `VulkanPartitioner` identifies subgraphs that can be delegated to the Vulkan backend based on operator support, tensor representations, and hardware constraints.

### VulkanSupportedOperators

The `VulkanSupportedOperators` class in [backends/vulkan/partitioner/vulkan_partitioner.py:72-131]() extends `OperatorSupportBase` to evaluate whether individual FX nodes are compatible with Vulkan kernel implementations.

**Sources**: [backends/vulkan/partitioner/vulkan_partitioner.py:72-131]()

## Graph Transformation and Serialization

The preprocessing phase applies graph transformations to optimize and prepare the model for Vulkan execution, followed by serialization to a flatbuffer format.

### Transformation Passes

Preprocessing applies passes such as `AddmmToLinearTransform`, `FuseClampPass`, `FuseViewCopyTransform`, `FoldQDQPass`, `FuseQuantizedOpsTransform`, and `TagMemoryMetaPass` before building the Vulkan graph representation [backends/vulkan/vulkan_preprocess.py:13-30]().

**Sources**: [backends/vulkan/vulkan_preprocess.py:13-41]()

## Runtime Execution

The runtime loads the serialized graph and executes it using the `ComputeGraph` class, managing GPU resources, command buffer encoding, and staging buffers.

**Sources**: [backends/vulkan/runtime/vk_api/Adapter.cpp:1-178]()

## Tensor Representation

The `vTensor` class provides GPU-backed tensor storage with support for multiple storage types (such as buffers and 3D textures) and memory layouts (such as width-packed and channels-packed).

**Sources**: [backends/vulkan/utils.py:12-16]()

## Memory Management

The Vulkan backend implements memory management strategies including shared object pools and temporary tensor reuse (`TmpTensor`) to optimize GPU memory allocation.

**Sources**: [backends/vulkan/_passes/tag_memory_meta_pass.py:28-53]()

## Operator Implementation & Shaders

Operators are implemented through execution nodes that dispatch GLSL compute shaders compiled to SPIR-V via `gen_vulkan_spv.py` [backends/vulkan/runtime/gen_vulkan_spv.py:1-53]().

**Sources**: [backends/vulkan/targets.bzl:96-140](), [backends/vulkan/runtime/gen_vulkan_spv.py:1-53]()

## Testing Infrastructure

The Vulkan backend includes comprehensive testing via per-operator test suites (`cases.py`), low-level API tests, and end-to-end model delegate tests (`test_vulkan_delegate.py`).

**Sources**: [backends/vulkan/test/op_tests/cases.py:8-42](), [backends/vulkan/test/test_vulkan_delegate.py:136-200]()

---

# Page: Qualcomm QNN Backend

# Qualcomm QNN Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/qualcomm/custom_op_enablement.md](.claude/skills/qualcomm/custom_op_enablement.md)
- [backends/qualcomm/README.md](backends/qualcomm/README.md)
- [backends/qualcomm/__init__.py](backends/qualcomm/__init__.py)
- [backends/qualcomm/_passes/__init__.py](backends/qualcomm/_passes/__init__.py)
- [backends/qualcomm/_passes/backends/gpu/qnn_gpu_pass_manager.py](backends/qualcomm/_passes/backends/gpu/qnn_gpu_pass_manager.py)
- [backends/qualcomm/_passes/backends/htp/qnn_htp_pass_manager.py](backends/qualcomm/_passes/backends/htp/qnn_htp_pass_manager.py)
- [backends/qualcomm/_passes/backends/lpai/__init__.py](backends/qualcomm/_passes/backends/lpai/__init__.py)
- [backends/qualcomm/_passes/backends/lpai/qnn_lpai_pass_manager.py](backends/qualcomm/_passes/backends/lpai/qnn_lpai_pass_manager.py)
- [backends/qualcomm/_passes/canonicalize_conv.py](backends/qualcomm/_passes/canonicalize_conv.py)
- [backends/qualcomm/_passes/decompose_binary_alpha.py](backends/qualcomm/_passes/decompose_binary_alpha.py)
- [backends/qualcomm/_passes/fold_qdq.py](backends/qualcomm/_passes/fold_qdq.py)
- [backends/qualcomm/_passes/i64_to_i32.py](backends/qualcomm/_passes/i64_to_i32.py)
- [backends/qualcomm/_passes/insert_io_qdq.py](backends/qualcomm/_passes/insert_io_qdq.py)
- [backends/qualcomm/_passes/layout_transform.py](backends/qualcomm/_passes/layout_transform.py)
- [backends/qualcomm/_passes/lift_constant_scalar_operands.py](backends/qualcomm/_passes/lift_constant_scalar_operands.py)
- [backends/qualcomm/_passes/lpai_partition_fallback_support.py](backends/qualcomm/_passes/lpai_partition_fallback_support.py)
- [backends/qualcomm/_passes/qnn_pass_manager.py](backends/qualcomm/_passes/qnn_pass_manager.py)
- [backends/qualcomm/_passes/seq_mse.py](backends/qualcomm/_passes/seq_mse.py)
- [backends/qualcomm/_passes/utils.py](backends/qualcomm/_passes/utils.py)
- [backends/qualcomm/aot/python/PyQnnManagerAdaptor.cpp](backends/qualcomm/aot/python/PyQnnManagerAdaptor.cpp)
- [backends/qualcomm/aot/python/PyQnnManagerAdaptor.h](backends/qualcomm/aot/python/PyQnnManagerAdaptor.h)
- [backends/qualcomm/aot/wrappers/OpWrapper.h](backends/qualcomm/aot/wrappers/OpWrapper.h)
- [backends/qualcomm/aot/wrappers/QuantizeParamsWrapper.cpp](backends/qualcomm/aot/wrappers/QuantizeParamsWrapper.cpp)
- [backends/qualcomm/aot/wrappers/QuantizeParamsWrapper.h](backends/qualcomm/aot/wrappers/QuantizeParamsWrapper.h)
- [backends/qualcomm/aot/wrappers/TensorWrapper.h](backends/qualcomm/aot/wrappers/TensorWrapper.h)
- [backends/qualcomm/builders/README.md](backends/qualcomm/builders/README.md)
- [backends/qualcomm/builders/__init__.py](backends/qualcomm/builders/__init__.py)
- [backends/qualcomm/builders/node_visitor.py](backends/qualcomm/builders/node_visitor.py)
- [backends/qualcomm/builders/op_embedding.py](backends/qualcomm/builders/op_embedding.py)
- [backends/qualcomm/builders/op_scatter_elements.py](backends/qualcomm/builders/op_scatter_elements.py)
- [backends/qualcomm/builders/qnn_constants.py](backends/qualcomm/builders/qnn_constants.py)
- [backends/qualcomm/debugger/README.md](backends/qualcomm/debugger/README.md)
- [backends/qualcomm/debugger/utils.py](backends/qualcomm/debugger/utils.py)
- [backends/qualcomm/export_utils.py](backends/qualcomm/export_utils.py)
- [backends/qualcomm/partition/common_defs.py](backends/qualcomm/partition/common_defs.py)
- [backends/qualcomm/partition/qnn_partitioner.py](backends/qualcomm/partition/qnn_partitioner.py)
- [backends/qualcomm/partition/utils.py](backends/qualcomm/partition/utils.py)
- [backends/qualcomm/qnn_preprocess.py](backends/qualcomm/qnn_preprocess.py)
- [backends/qualcomm/quantizer/README.md](backends/qualcomm/quantizer/README.md)
- [backends/qualcomm/quantizer/annotators/htp_rules.py](backends/qualcomm/quantizer/annotators/htp_rules.py)
- [backends/qualcomm/quantizer/annotators/lpai_rules.py](backends/qualcomm/quantizer/annotators/lpai_rules.py)
- [backends/qualcomm/quantizer/backend_opinfo_adapter.py](backends/qualcomm/quantizer/backend_opinfo_adapter.py)
- [backends/qualcomm/quantizer/custom_annotation.py](backends/qualcomm/quantizer/custom_annotation.py)
- [backends/qualcomm/quantizer/observers/concat_observer.py](backends/qualcomm/quantizer/observers/concat_observer.py)
- [backends/qualcomm/quantizer/observers/per_block_param_observer.py](backends/qualcomm/quantizer/observers/per_block_param_observer.py)
- [backends/qualcomm/quantizer/observers/per_channel_param_observer.py](backends/qualcomm/quantizer/observers/per_channel_param_observer.py)
- [backends/qualcomm/quantizer/qconfig.py](backends/qualcomm/quantizer/qconfig.py)
- [backends/qualcomm/quantizer/quantizer.py](backends/qualcomm/quantizer/quantizer.py)
- [backends/qualcomm/quantizer/validators.py](backends/qualcomm/quantizer/validators.py)
- [backends/qualcomm/runtime/QnnExecuTorch.h](backends/qualcomm/runtime/QnnExecuTorch.h)
- [backends/qualcomm/runtime/QnnExecuTorchBackend.cpp](backends/qualcomm/runtime/QnnExecuTorchBackend.cpp)
- [backends/qualcomm/runtime/QnnManager.cpp](backends/qualcomm/runtime/QnnManager.cpp)
- [backends/qualcomm/runtime/QnnManager.h](backends/qualcomm/runtime/QnnManager.h)
- [backends/qualcomm/runtime/SharedBuffer.cpp](backends/qualcomm/runtime/SharedBuffer.cpp)
- [backends/qualcomm/runtime/SharedBuffer.h](backends/qualcomm/runtime/SharedBuffer.h)
- [backends/qualcomm/runtime/backends/QnnBackendFactory.cpp](backends/qualcomm/runtime/backends/QnnBackendFactory.cpp)
- [backends/qualcomm/runtime/backends/QnnMemManager.cpp](backends/qualcomm/runtime/backends/QnnMemManager.cpp)
- [backends/qualcomm/runtime/backends/QnnMemManager.h](backends/qualcomm/runtime/backends/QnnMemManager.h)
- [backends/qualcomm/runtime/backends/direct_mode/CMakeLists.txt](backends/qualcomm/runtime/backends/direct_mode/CMakeLists.txt)
- [backends/qualcomm/runtime/backends/direct_mode/QnnExecuTorchIdlWrapper.cpp](backends/qualcomm/runtime/backends/direct_mode/QnnExecuTorchIdlWrapper.cpp)
- [backends/qualcomm/runtime/backends/direct_mode/QnnExecuTorchIdlWrapper.h](backends/qualcomm/runtime/backends/direct_mode/QnnExecuTorchIdlWrapper.h)
- [backends/qualcomm/scripts/build.sh](backends/qualcomm/scripts/build.sh)
- [backends/qualcomm/scripts/sign_library.sh](backends/qualcomm/scripts/sign_library.sh)
- [backends/qualcomm/serialization/qc_compiler_spec.fbs](backends/qualcomm/serialization/qc_compiler_spec.fbs)
- [backends/qualcomm/serialization/qc_schema.py](backends/qualcomm/serialization/qc_schema.py)
- [backends/qualcomm/tests/models.py](backends/qualcomm/tests/models.py)
- [backends/qualcomm/tests/rework/conftest.py](backends/qualcomm/tests/rework/conftest.py)
- [backends/qualcomm/tests/rework/htp/op/v68/test.py](backends/qualcomm/tests/rework/htp/op/v68/test.py)
- [backends/qualcomm/tests/rework/passes/passes_helper.py](backends/qualcomm/tests/rework/passes/passes_helper.py)
- [backends/qualcomm/tests/rework/passes/test.py](backends/qualcomm/tests/rework/passes/test.py)
- [backends/qualcomm/tests/rework/src/op.py](backends/qualcomm/tests/rework/src/op.py)
- [backends/qualcomm/tests/rework/src/pattern.py](backends/qualcomm/tests/rework/src/pattern.py)
- [backends/qualcomm/tests/test_import_side_effects.py](backends/qualcomm/tests/test_import_side_effects.py)
- [backends/qualcomm/tests/test_passes.py](backends/qualcomm/tests/test_passes.py)
- [backends/qualcomm/tests/test_qnn_delegate.py](backends/qualcomm/tests/test_qnn_delegate.py)
- [backends/qualcomm/tests/test_qnn_delegate_x86.py](backends/qualcomm/tests/test_qnn_delegate_x86.py)
- [backends/qualcomm/tests/utils.py](backends/qualcomm/tests/utils.py)
- [backends/qualcomm/utils/check_qnn_version.py](backends/qualcomm/utils/check_qnn_version.py)
- [backends/qualcomm/utils/qnn_manager_lifecycle.py](backends/qualcomm/utils/qnn_manager_lifecycle.py)
- [backends/qualcomm/utils/qnn_sdk_setup.py](backends/qualcomm/utils/qnn_sdk_setup.py)
- [backends/qualcomm/utils/utils.py](backends/qualcomm/utils/utils.py)
- [examples/models/llama/runner/CMakeLists.txt](examples/models/llama/runner/CMakeLists.txt)
- [examples/qualcomm/CMakeLists.txt](examples/qualcomm/CMakeLists.txt)
- [examples/qualcomm/executor_runner/CMakeLists.txt](examples/qualcomm/executor_runner/CMakeLists.txt)
- [examples/qualcomm/executor_runner/qnn_executor_runner.cpp](examples/qualcomm/executor_runner/qnn_executor_runner.cpp)
- [examples/qualcomm/oss_scripts/llama/CMakeLists.txt](examples/qualcomm/oss_scripts/llama/CMakeLists.txt)
- [examples/qualcomm/oss_scripts/llama/README.md](examples/qualcomm/oss_scripts/llama/README.md)
- [examples/qualcomm/oss_scripts/llama/__init__.py](examples/qualcomm/oss_scripts/llama/__init__.py)
- [examples/qualcomm/oss_scripts/llama/decoder_constants.py](examples/qualcomm/oss_scripts/llama/decoder_constants.py)
- [examples/qualcomm/oss_scripts/llama/llama.py](examples/qualcomm/oss_scripts/llama/llama.py)
- [examples/qualcomm/oss_scripts/llama/model/static_llama.py](examples/qualcomm/oss_scripts/llama/model/static_llama.py)
- [examples/qualcomm/oss_scripts/llama/qnn_llama_runner.cpp](examples/qualcomm/oss_scripts/llama/qnn_llama_runner.cpp)
- [examples/qualcomm/oss_scripts/llama/range_setting_pt2e.py](examples/qualcomm/oss_scripts/llama/range_setting_pt2e.py)
- [examples/qualcomm/oss_scripts/llama/runner/rpc_mem.cpp](examples/qualcomm/oss_scripts/llama/runner/rpc_mem.cpp)
- [examples/qualcomm/oss_scripts/llama/runner/rpc_mem.h](examples/qualcomm/oss_scripts/llama/runner/rpc_mem.h)
- [examples/qualcomm/oss_scripts/llama/runner/runner.cpp](examples/qualcomm/oss_scripts/llama/runner/runner.cpp)
- [examples/qualcomm/oss_scripts/llama/runner/runner.h](examples/qualcomm/oss_scripts/llama/runner/runner.h)
- [examples/qualcomm/oss_scripts/llama/wrappers/base_component.py](examples/qualcomm/oss_scripts/llama/wrappers/base_component.py)
- [examples/qualcomm/oss_scripts/llama/wrappers/llm_wrappers.py](examples/qualcomm/oss_scripts/llama/wrappers/llm_wrappers.py)
- [examples/qualcomm/oss_scripts/whisper/CMakeLists.txt](examples/qualcomm/oss_scripts/whisper/CMakeLists.txt)
- [examples/qualcomm/oss_scripts/whisper/qnn_whisper_runner.cpp](examples/qualcomm/oss_scripts/whisper/qnn_whisper_runner.cpp)
- [examples/qualcomm/oss_scripts/whisper/runner/decoder.cpp](examples/qualcomm/oss_scripts/whisper/runner/decoder.cpp)
- [examples/qualcomm/oss_scripts/whisper/runner/decoder.h](examples/qualcomm/oss_scripts/whisper/runner/decoder.h)
- [examples/qualcomm/oss_scripts/whisper/runner/encoder.cpp](examples/qualcomm/oss_scripts/whisper/runner/encoder.cpp)
- [examples/qualcomm/util_scripts/README.md](examples/qualcomm/util_scripts/README.md)
- [examples/qualcomm/util_scripts/cli.py](examples/qualcomm/util_scripts/cli.py)
- [examples/qualcomm/utils.py](examples/qualcomm/utils.py)
- [export/target_recipes.py](export/target_recipes.py)
- [export/tests/test_target_recipes.py](export/tests/test_target_recipes.py)

</details>



The Qualcomm QNN Backend integrates the Qualcomm Neural Network (SDK) with ExecuTorch to enable on-device inference on Qualcomm Snapdragon chipsets. The backend compiles PyTorch models to QNN context binaries that execute on the Hexagon Tensor Processor (HTP) or Digital Signal Processor (DSP), providing hardware-accelerated inference for edge deployment.

For general backend delegation architecture, see [Backend Delegation Architecture](#5). For quantization used across backends, see [Quantization Systems](#4.3). For partitioning logic, see [Partitioning and Operator Support](#5.1).

Sources: [backends/qualcomm/README.md:1-25](), [backends/qualcomm/qnn_preprocess.py:28-39]()

## 1. QNN Backend Architecture & Core Components

The QNN backend compiles PyTorch models to QNN context binaries through a multi-stage pipeline involving graph transformation via `QnnPassManager`, partitioning via `QnnPartitioner`, and graph construction via `QnnBackend`.

### Compilation Pipeline Overview

Diagram: QNN Backend Compilation Flow (`QnnPassManager`, `QnnPartitioner`, `QnnBackend`)

```mermaid
graph TB
    subgraph "Model_Export"
        A["torch.nn.Module"] --> B["torch.export.export()"]
        B --> C["ExportedProgram"]
    end
    
    subgraph "Edge_Transformation"
        C --> D["to_edge_transform_and_lower_to_qnn()"]
        D --> E["QnnPassManager"]
        E --> F["LayoutTransform"]
        F --> G["Edge Program"]
    end
    
    subgraph "Partitioning"
        G --> H["QnnPartitioner"]
        H --> I["propose_partitions()"]
        I --> J["DelegationSpec"]
    end
    
    subgraph "QNN_Lowering"
        J --> K["QnnBackend.preprocess()"]
        K --> L["PyQnnManagerAdaptor"]
        L --> M["QNN SDK libQnnHtp.so"]
        M --> N["Context Binary"]
    end
    
    N --> O["ExecutorchProgram (.pte)"]
```

**QNN Backend Compilation Flow**: Models are exported via `torch.export`, transformed through edge passes managed by `QnnPassManager`, partitioned by `QnnPartitioner`, and lowered through `QnnBackend.preprocess()` which uses `PyQnnManagerAdaptor` to interface with the QNN SDK.

Sources: [backends/qualcomm/utils/utils.py:71-87](), [backends/qualcomm/partition/qnn_partitioner.py:24-28](), [backends/qualcomm/qnn_preprocess.py:28-39]()

### QNN SDK Integration Layer

Diagram: QNN SDK Integration Architecture (`PyQnnManagerAdaptor`, `QnnManager`)

```mermaid
graph TB
    subgraph "Python_Bindings"
        A["PyQnnManagerAdaptor.QnnManager"] --> B["Init()"]
        B --> C["Compose()"]
        C --> D["Finalize()"]
        D --> E["Destroy()"]
    end
    
    subgraph "QNN_SDK_Libraries"
        F["libQnnHtp.so"] --> G["HTP Backend"]
        H["libQnnHtpV73Skel.so"] --> I["V73 Skeleton"]
        J["libQnnHtpV75Skel.so"] --> K["V75 Skeleton"]
    end
    
    subgraph "Context_Generation"
        L["get_node_visitors()"] --> M["NodeVisitor instances"]
        M --> N["define_tensor()"]
        N --> O["define_node()"]
        O --> P["QNN Graph"]
    end
    
    C --> F
    M --> C
    P --> D
```

**QNN SDK Integration**: `PyQnnManagerAdaptor` provides Python bindings to the QNN SDK. The `QnnManager` lifecycle (`Init` -> `Compose` -> `Finalize` -> `Destroy`) orchestrates graph construction through node visitors that call QNN SDK APIs.

Sources: [backends/qualcomm/utils/utils.py:12-12](), [backends/qualcomm/builders/node_visitor_manager.py:81](), [backends/qualcomm/runtime/QnnManager.cpp:25-50]()

Sources for section: [backends/qualcomm/qnn_preprocess.py:28-39](), [backends/qualcomm/partition/qnn_partitioner.py:24-28](), [backends/qualcomm/_passes/qnn_pass_manager.py:100-110]()

---

## 2. HTP Backend Configuration and Options

The HTP (Hexagon Tensor Processor) and DSP backends are configured through helper functions like `generate_htp_compiler_spec()` and structured backend options objects.

### Compiler Spec Generation

```mermaid
graph TB
    subgraph "Spec_Generation"
        A["generate_htp_compiler_spec()"] --> B["QnnExecuTorchHtpBackendOptions"]
        B --> C["use_fp16"]
        B --> D["precision"]
        B --> E["performance_mode"]
        B --> F["use_multi_contexts"]
    end
    
    subgraph "Program_Spec"
        G["generate_qnn_executorch_compiler_spec()"] --> H["QnnExecuTorchOptions"]
        H --> I["soc_model"]
        H --> J["backend_options"]
        H --> K["online_prepare"]
        H --> L["shared_buffer"]
    end
    
    subgraph "Target_Chipsets"
        M["QcomChipset.SM8650"] --> N["HtpArch.V75"]
        O["QcomChipset.SM8550"] --> P["HtpArch.V73"]
        Q["QcomChipset.SM8450"] --> R["HtpArch.V69"]
    end
    
    B --> J
    I --> M
    I --> O
    I --> Q
```

**HTP Compiler Spec**: `generate_htp_compiler_spec()` creates `QnnExecuTorchHtpBackendOptions` with FP16/quantized precision, performance modes, and multi-context support. `generate_qnn_executorch_compiler_spec()` wraps this in `QnnExecuTorchOptions` with chipset-specific configuration.

Sources: [backends/qualcomm/utils/utils.py:74-82](), [backends/qualcomm/serialization/qc_schema.py:53-120]()

### HTP Backend Options Table

| Option | Type | Description |
|--------|------|-------------|
| `use_fp16` | bool | Enable FP16 precision for non-quantized models |
| `precision` | `QnnExecuTorchHtpPrecision` | `kHtpQuantized`, `kHtpFp16` |
| `performance_mode` | `QnnExecuTorchHtpPerformanceMode` | `kHtpDefault`, `kHtpSustainedHighPerformance`, `kHtpBurst`, etc. |
| `use_multi_contexts` | bool | Enable multiple QNN contexts for large models |
| `max_sf_buf_size` | int | Maximum spill-fill buffer size in bytes |
| `use_weight_sharing` | bool | Enable weight sharing across graphs |

Sources: [backends/qualcomm/serialization/qc_schema.py:195-210]()

Sources for section: [backends/qualcomm/utils/utils.py:74-82](), [backends/qualcomm/serialization/qc_schema.py:195-210]()

---

## 3. QNN Graph Building and NodeVisitor Builders

The QNN backend constructs QNN graphs by traversing the partitioned ExecuTorch graph and translating each operation to QNN SDK calls using `NodeVisitor` builders.

### Node Visitor Architecture

```mermaid
graph TB
    subgraph "Visitor_Manager"
        A["get_node_visitors()"] --> B["NodeVisitor instances"]
        B --> C["Conv2dVisitor"]
        B --> D["LinearVisitor"]
        B --> E["MatmulVisitor"]
        B --> F["QuantizeVisitor"]
    end
    
    subgraph "Graph_Traversal"
        G["graph_module.graph.nodes"] --> H["NodeVisitor.define_node()"]
        H --> I["get_tensor()"]
        H --> J["make_qnn_encodings()"]
        H --> K["PyQnnWrapper calls"]
    end
    
    subgraph "QNN_API_Calls"
        K --> L["define_tensor()"]
        K --> M["add_tensor()"]
        K --> N["define_node()"]
        K --> O["add_node()"]
    end
    
    subgraph "Tensor_Management"
        P["QNN_TENSOR_TYPE_MAP"] --> Q["torch.float32 -> QNN_DATATYPE_FLOAT_32"]
        R["QNN_QUANT_TYPE_MAP"] --> S["torch.uint8 -> QNN_DATATYPE_UFIXED_POINT_8"]
    end
    
    I --> L
    J --> R
```

**Node Visitor Architecture**: `get_node_visitors()` returns visitor instances for each operation type [backends/qualcomm/builders/node_visitor_manager.py:81](). Visitors traverse the graph, extract tensor metadata, configure quantization encodings, and invoke QNN SDK APIs.

Sources: [backends/qualcomm/builders/node_visitor.py:20-25](), [backends/qualcomm/builders/node_visitor_manager.py:81]()

### Quantization Encoding in Builders

QNN tensors require quantization encodings that specify scale, offset, and data type:

```mermaid
graph TB
    subgraph "Encoding_Types"
        A["PER_TENSOR_ENCODING"] --> B["quantize_per_tensor.default"]
        A --> C["dequantize_per_tensor.default"]
        D["PER_CHANNEL_ENCODING"] --> E["quantize_per_channel.default"]
        D --> F["dequantize_per_channel.default"]
    end
    
    subgraph "Quant_Attributes"
        G["QCOM_QUANT_ATTRS"] --> H["QCOM_SCALE"]
        G --> I["QCOM_ZERO_POINT"]
        G --> J["QCOM_DTYPE"]
        G --> K["QCOM_AXIS"]
    end
    
    subgraph "QNN_Config"
        L["make_qnn_encodings()"] --> M["QNN_DEFINITION_DEFINED"]
        L --> N["QNN_QUANTIZATION_ENCODING_SCALE_OFFSET"]
        L --> O["scale, offset tensors"]
    end
    
    H --> L
    I --> L
    J --> L
    K --> L
```

**Quantization Encoding Construction**: `make_qnn_encodings()` extracts quantization attributes (`scale`, `zero_point`, `dtype`, `axis`) from node metadata and constructs QNN quantization encodings.

Sources: [backends/qualcomm/builders/node_visitor.py:15-25](), [backends/qualcomm/utils/constants.py:45-54]()

Sources for section: [backends/qualcomm/builders/node_visitor.py:20-25](), [backends/qualcomm/builders/node_visitor_manager.py:81]()

---

## 4. QNN Context Binary Generation and Validation

The QNN backend serializes compiled models to context binaries embedded in `.pte` files via FlatBuffers.

### Serialization Flow

```mermaid
graph TB
    subgraph "QNN_Options"
        A["QnnExecuTorchOptions"] --> B["soc_model"]
        A --> C["backend_options"]
        A --> D["graph_name"]
        A --> E["op_package_options"]
    end
    
    subgraph "Backend_Options"
        C --> F["QnnExecuTorchBackendOptions"]
        F --> G["backend_type"]
        F --> H["htp_options"]
        F --> I["library_path"]
    end
    
    subgraph "Serialization"
        J["option_to_flatbuffer()"] --> K["FlatBuffer bytes"]
        L["CompileSpec(QCOM_QNN_COMPILE_SPEC)"] --> M["compile_specs[0]"]
        K --> M
    end
    
    subgraph "PTE_Embedding"
        N["ExecutorchProgram"] --> O["execution_plan[0].delegates"]
        O --> P["delegate.id = 'QnnBackend'"]
        O --> Q["delegate.processed.index"]
        Q --> R["backend_delegate_data"]
        M --> R
    end
```

**Context Binary Serialization**: `QnnExecuTorchOptions` is serialized to FlatBuffer format via `option_to_flatbuffer()` [backends/qualcomm/serialization/qc_schema_serialize.py:53-56]() and embedded in `CompileSpec`.

Sources: [backends/qualcomm/serialization/qc_schema_serialize.py:53-56](), [backends/qualcomm/utils/utils.py:63-65]()

### Context Binary Utility Testing

`generate_context_binary()` and `validate_context_binary()` interact with QNN SDK utilities (`qnn-context-binary-generator`, `qnn-context-binary-utility`) to build and verify context binaries during testing [backends/qualcomm/tests/utils.py:77-189]().

Sources for section: [backends/qualcomm/serialization/qc_schema_serialize.py:53-56](), [backends/qualcomm/tests/utils.py:77-189]()

---

## 5. Execution on HTP/DSP, SDK Download and Config Scripts

Execution on Qualcomm hardware relies on the QNN SDK environment setup scripts and runtime managers.

### SDK Setup and Lifecycle

The environment setup scripts (`setup_qnn_sdk` in `backends/qualcomm/utils/qnn_sdk_setup.py`) configure paths, environment variables (`QNN_SDK_ROOT`, `ANDROID_NDK_ROOT`), and target architectures [backends/qualcomm/tests/utils.py:84-87]().

At runtime, `QnnExecuTorchBackend` (`backends/qualcomm/runtime/QnnExecuTorchBackend.cpp`) manages graph loading and execution via `QnnManager` (`backends/qualcomm/runtime/QnnManager.cpp`).

Sources for section: [backends/qualcomm/utils/qnn_sdk_setup.py:1-70](), [backends/qualcomm/runtime/QnnExecuTorchBackend.cpp:1-50]()

---

## 6. QnnQuantizer

The `QnnQuantizer` integrates with `torchao` to prepare and convert models for quantized execution on QNN [backends/qualcomm/quantizer/quantizer.py:1-50]().

### Quantization Flow

```mermaid
graph TB
    subgraph "TorchAO_Integration"
        A["torch.nn.Module"] --> B["prepare_pt2e(model, quantizer)"]
        B --> C["Annotated GraphModule"]
        C --> D["Calibration / Dummy Inputs"]
        D --> E["convert_pt2e(prepared_model)"]
    end
    
    subgraph "QnnQuantizer_Rules"
        F["QnnQuantizer"] --> G["htp_rules.py"]
        F --> H["lpai_rules.py"]
        G --> I["Per-tensor / Per-channel specs"]
    end
    
    C --> F
    E --> J["Quantized Edge Program"]
```

**QnnQuantizer Pipeline**: `QnnQuantizer` uses `prepare_pt2e` and `convert_pt2e` from `torchao` [backends/qualcomm/tests/utils.py:70-74]() guided by hardware annotation rules (`htp_rules.py`, `lpai_rules.py`) to insert Q/DQ nodes suitable for QNN backends.

Sources: [backends/qualcomm/quantizer/quantizer.py:1-50](), [backends/qualcomm/tests/utils.py:70-74]()

Sources for section: [backends/qualcomm/quantizer/quantizer.py:1-50](), [backends/qualcomm/tests/utils.py:70-74]()

---

## 7. Llama-on-QNN Static Model Flow

The Qualcomm backend supports optimized Large Language Model execution through a specialized static model flow, primarily targeting Llama architectures (`examples/qualcomm/oss_scripts/llama/llama.py`).

### LLM Compilation Flow

```mermaid
graph TB
    subgraph "LLM_Preparation"
        A["Llama model config"] --> B["MultiModalManager.quantize()"]
        B --> C["Calibration data"]
        C --> D["QnnQuantizer"]
    end
    
    subgraph "LLM_Lowering"
        D --> E["compile_specs (HTP options)"]
        E --> F["MultiModalManager.compile()"]
        F --> G["Text Decoder Graph"]
        F --> H["Vision/Audio Encoders"]
    end
    
    subgraph "HTP_Optimizations"
        I["use_mha2sha = True"] --> J["Multi-Head Attention to SHA"]
        K["use_multi_contexts = True"] --> L["Sharding across contexts"]
        M["use_weight_sharing = True"] --> N["Memory efficiency"]
    end
    
    G --> I
    G --> K
    G --> M
```

**Llama on QNN**: The flow uses `MultiModalManager` (`examples/qualcomm/oss_scripts/llama/wrappers/llm_wrappers.py`) to orchestrate quantization and compilation of model components (text decoder, vision encoder) [examples/qualcomm/oss_scripts/llama/llama.py:107-118](). It applies HTP-specific optimizations like Multi-Head Attention to Single-Head Attention (MHA2SHA) conversion, multi-context sharding, and weight sharing [examples/qualcomm/oss_scripts/llama/llama.py:148-172]().

Sources: [examples/qualcomm/oss_scripts/llama/llama.py:107-175](), [examples/qualcomm/oss_scripts/llama/wrappers/llm_wrappers.py:1-70]()

Sources for section: [examples/qualcomm/oss_scripts/llama/llama.py:107-175](), [examples/qualcomm/oss_scripts/llama/wrappers/llm_wrappers.py:1-70]()

---

# Page: ARM TOSA and Ethos-U Backend

# ARM TOSA and Ethos-U Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/arm/README.md](backends/arm/README.md)
- [backends/arm/_passes/convert_expand_copy_to_repeat.py](backends/arm/_passes/convert_expand_copy_to_repeat.py)
- [backends/arm/_passes/convert_full_like_to_full_pass.py](backends/arm/_passes/convert_full_like_to_full_pass.py)
- [backends/arm/_passes/convert_int64_const_ops_to_int32.py](backends/arm/_passes/convert_int64_const_ops_to_int32.py)
- [backends/arm/_passes/convert_int64_output_ops_to_int32.py](backends/arm/_passes/convert_int64_output_ops_to_int32.py)
- [backends/arm/_passes/decompose_index_copy_pass.py](backends/arm/_passes/decompose_index_copy_pass.py)
- [backends/arm/_passes/fuse_equal_placeholders_pass.py](backends/arm/_passes/fuse_equal_placeholders_pass.py)
- [backends/arm/_passes/insert_int32_casts_after_int64_placeholders.py](backends/arm/_passes/insert_int32_casts_after_int64_placeholders.py)
- [backends/arm/_passes/match_arg_dtype_pass.py](backends/arm/_passes/match_arg_dtype_pass.py)
- [backends/arm/common/arm_compile_spec.py](backends/arm/common/arm_compile_spec.py)
- [backends/arm/ethosu/compile_spec.py](backends/arm/ethosu/compile_spec.py)
- [backends/arm/ethosu/partitioner.py](backends/arm/ethosu/partitioner.py)
- [backends/arm/operator_support/where_support.py](backends/arm/operator_support/where_support.py)
- [backends/arm/public_api_manifests/api_manifest_running.toml](backends/arm/public_api_manifests/api_manifest_running.toml)
- [backends/arm/runtime/VGFMutableAlias.h](backends/arm/runtime/VGFMutableAlias.h)
- [backends/arm/scripts/docgen/docgen.py](backends/arm/scripts/docgen/docgen.py)
- [backends/arm/scripts/docgen/ethos-u/backends-arm-ethos-u-overview.md.in](backends/arm/scripts/docgen/ethos-u/backends-arm-ethos-u-overview.md.in)
- [backends/arm/scripts/docgen/ethos-u/backends-arm-ethos-u-partitioner.md.in](backends/arm/scripts/docgen/ethos-u/backends-arm-ethos-u-partitioner.md.in)
- [backends/arm/scripts/docgen/ethos-u/backends-arm-ethos-u-quantization.md.in](backends/arm/scripts/docgen/ethos-u/backends-arm-ethos-u-quantization.md.in)
- [backends/arm/scripts/docgen/vgf/backends-arm-vgf-overview.md.in](backends/arm/scripts/docgen/vgf/backends-arm-vgf-overview.md.in)
- [backends/arm/scripts/docgen/vgf/backends-arm-vgf-partitioner.md.in](backends/arm/scripts/docgen/vgf/backends-arm-vgf-partitioner.md.in)
- [backends/arm/scripts/docgen/vgf/backends-arm-vgf-quantization.md.in](backends/arm/scripts/docgen/vgf/backends-arm-vgf-quantization.md.in)
- [backends/arm/scripts/docgen/vgf/vgf-getting-started-tutorial.md.in](backends/arm/scripts/docgen/vgf/vgf-getting-started-tutorial.md.in)
- [backends/arm/test/misc/test_compile_spec.py](backends/arm/test/misc/test_compile_spec.py)
- [backends/arm/test/misc/test_vgf_backend.py](backends/arm/test/misc/test_vgf_backend.py)
- [backends/arm/test/misc/test_vgf_check_env.py](backends/arm/test/misc/test_vgf_check_env.py)
- [backends/arm/test/misc/test_vgf_smoke.py](backends/arm/test/misc/test_vgf_smoke.py)
- [backends/arm/test/ops/test_clone.py](backends/arm/test/ops/test_clone.py)
- [backends/arm/test/ops/test_div.py](backends/arm/test/ops/test_div.py)
- [backends/arm/test/ops/test_expand.py](backends/arm/test/ops/test_expand.py)
- [backends/arm/test/ops/test_full.py](backends/arm/test/ops/test_full.py)
- [backends/arm/test/ops/test_hardtanh.py](backends/arm/test/ops/test_hardtanh.py)
- [backends/arm/test/ops/test_log.py](backends/arm/test/ops/test_log.py)
- [backends/arm/test/ops/test_maximum.py](backends/arm/test/ops/test_maximum.py)
- [backends/arm/test/ops/test_minimum.py](backends/arm/test/ops/test_minimum.py)
- [backends/arm/test/ops/test_mul.py](backends/arm/test/ops/test_mul.py)
- [backends/arm/test/ops/test_permute.py](backends/arm/test/ops/test_permute.py)
- [backends/arm/test/ops/test_pow.py](backends/arm/test/ops/test_pow.py)
- [backends/arm/test/ops/test_reciprocal.py](backends/arm/test/ops/test_reciprocal.py)
- [backends/arm/test/ops/test_relu.py](backends/arm/test/ops/test_relu.py)
- [backends/arm/test/ops/test_sub.py](backends/arm/test/ops/test_sub.py)
- [backends/arm/test/ops/test_where.py](backends/arm/test/ops/test_where.py)
- [backends/arm/test/passes/test_convert_int64_const_ops_to_int32.py](backends/arm/test/passes/test_convert_int64_const_ops_to_int32.py)
- [backends/arm/test/passes/test_convert_int64_output_ops_to_int32.py](backends/arm/test/passes/test_convert_int64_output_ops_to_int32.py)
- [backends/arm/test/passes/test_fuse_equal_placeholders_ops_pass.py](backends/arm/test/passes/test_fuse_equal_placeholders_ops_pass.py)
- [backends/arm/test/passes/test_insert_int32_casts_after_int64_placeholders_pass.py](backends/arm/test/passes/test_insert_int32_casts_after_int64_placeholders_pass.py)
- [backends/arm/tosa/compile_spec.py](backends/arm/tosa/compile_spec.py)
- [backends/arm/tosa/partitioner.py](backends/arm/tosa/partitioner.py)
- [backends/arm/vgf/_passes/__init__.py](backends/arm/vgf/_passes/__init__.py)
- [backends/arm/vgf/_passes/group_independent_custom_shaders.py](backends/arm/vgf/_passes/group_independent_custom_shaders.py)
- [backends/arm/vgf/backend.py](backends/arm/vgf/backend.py)
- [backends/arm/vgf/check_env.py](backends/arm/vgf/check_env.py)
- [backends/arm/vgf/compile_spec.py](backends/arm/vgf/compile_spec.py)
- [backends/arm/vgf/model_converter.py](backends/arm/vgf/model_converter.py)
- [backends/arm/vgf/partitioner.py](backends/arm/vgf/partitioner.py)
- [docs/source/backends/arm-ethos-u/arm-ethos-u-overview.md](docs/source/backends/arm-ethos-u/arm-ethos-u-overview.md)
- [docs/source/backends/arm-ethos-u/arm-ethos-u-partitioner.md](docs/source/backends/arm-ethos-u/arm-ethos-u-partitioner.md)
- [docs/source/backends/arm-ethos-u/arm-ethos-u-quantization.md](docs/source/backends/arm-ethos-u/arm-ethos-u-quantization.md)
- [docs/source/backends/arm-ethos-u/arm-ethos-u-troubleshooting.md](docs/source/backends/arm-ethos-u/arm-ethos-u-troubleshooting.md)
- [docs/source/backends/arm-ethos-u/tutorials/ethos-u-getting-started.md](docs/source/backends/arm-ethos-u/tutorials/ethos-u-getting-started.md)
- [docs/source/backends/arm-vgf/arm-vgf-overview.md](docs/source/backends/arm-vgf/arm-vgf-overview.md)
- [docs/source/backends/arm-vgf/arm-vgf-partitioner.md](docs/source/backends/arm-vgf/arm-vgf-partitioner.md)
- [docs/source/backends/arm-vgf/arm-vgf-quantization.md](docs/source/backends/arm-vgf/arm-vgf-quantization.md)
- [docs/source/backends/arm-vgf/arm-vgf-troubleshooting.md](docs/source/backends/arm-vgf/arm-vgf-troubleshooting.md)
- [docs/source/backends/arm-vgf/tutorials/vgf-getting-started.md](docs/source/backends/arm-vgf/tutorials/vgf-getting-started.md)
- [examples/arm/README.md](examples/arm/README.md)
- [examples/arm/example_modules/add.py](examples/arm/example_modules/add.py)
- [examples/arm/minimal_classic_ml/CMakeLists.txt](examples/arm/minimal_classic_ml/CMakeLists.txt)
- [examples/arm/minimal_classic_ml/README.md](examples/arm/minimal_classic_ml/README.md)
- [examples/arm/minimal_classic_ml/main.cpp](examples/arm/minimal_classic_ml/main.cpp)

</details>



The ARM backend family for ExecuTorch lowers PyTorch models to the **TOSA (Tensor Operator Set Architecture)** intermediate representation and compiles them for deployment on **Arm® Ethos™-U NPUs** and **Vulkan® ML (VKML)** devices using the **VGF** format. This page provides a high-level architectural overview of the ARM backend system, bridging ahead-of-time (AOT) compilation with on-device execution.

For detailed deep-dives, see the child pages:
- [Arm Pass Pipeline and Operator Lowering](#5.4.1)
- [Arm Runtime: Ethos-U, VGF and Baremetal Runner](#5.4.2)
- [Arm Testing and Documentation Generation](#5.4.3)

Sources: [backends/arm/tosa/backend.py:1-16](), [backends/arm/README.md:1-24]()

---

## 1. TOSA Dialect and Backend Architecture

TOSA serves as the hardware-agnostic intermediate format between PyTorch operations and ARM hardware targets. The backend translates an `ExportedProgram` into TOSA flatbuffers via `TOSABackend` (`backends/arm/tosa/backend.py`) and specific target partitioners.

```mermaid
graph TB
    subgraph "Code Entity Space"
        ExportedProgram["ExportedProgram"]
        TOSAPartitioner["TOSAPartitioner<br/>(backends/arm/tosa/partitioner.py)"]
        TOSABackend["TOSABackend<br/>(backends/arm/tosa/backend.py)"]
        NodeVisitor["NodeVisitor<br/>(backends/arm/operators/node_visitor.py)"]
        TosaFlatbuffer["TOSA Flatbuffer"]
    end
    
    ExportedProgram --> TOSAPartitioner
    TOSAPartitioner --> TOSABackend
    TOSABackend --> NodeVisitor
    NodeVisitor --> TosaFlatbuffer

    subgraph "Natural Language Space"
        NL_Model["PyTorch Model"] --> NL_Export["Export Graph"]
        NL_Export --> NL_Partition["Partition Subgraphs"]
        NL_Partition --> NL_Translate["Translate to TOSA"]
    end
```

Sources: [backends/arm/tosa/backend.py:1-20](), [backends/arm/tosa/partitioner.py:1-20]()

---

## 2. ArmPassManager and Operator Lowering

The `ArmPassManager` (`backends/arm/_passes/arm_pass_manager.py`) orchestrates multi-stage graph transformations required to adapt PyTorch programs into TOSA-compliant graphs. This includes QDQ folding, rescale/table insertion, and operator decompositions.

For detailed information on pass stages, QDQ folding, rescale and table insertions, decomposition passes (such as mean-dimension, layer-norm, linear, and conv rewrites), permute/view propagation, and TOSA profile constraints for Ethos-U55/U85, see [Arm Pass Pipeline and Operator Lowering](#5.4.1).

Sources: [backends/arm/_passes/arm_pass_manager.py:1-155](), [backends/arm/_passes/__init__.py:9-128]()

---

## 3. Partitioners and Compile Specs

Target backends configure their lowering rules via specialized compile specs (`ArmCompileSpec`, `TosaCompileSpec`, `EthosUCompileSpec`, `VgfCompileSpec`) and partitioners (`EthosUPartitioner`, `VgfPartitioner`). These classes inspect graph nodes against target operator support lists and tag subgraphs for delegation.

```mermaid
graph TB
    subgraph "Code Entity Space"
        ArmCompileSpec["ArmCompileSpec<br/>(backends/arm/common/arm_compile_spec.py)"]
        EthosUCompileSpec["EthosUCompileSpec<br/>(backends/arm/ethosu/compile_spec.py)"]
        VgfCompileSpec["VgfCompileSpec<br/>(backends/arm/vgf/compile_spec.py)"]
        CapabilityPartitioner["CapabilityBasedPartitioner<br/>(torch.fx.passes.infra.partitioner)"]
    end

    subgraph "Natural Language Space"
        NL_Spec["Target Constraints"] --> NL_Config["Compile Configuration"]
        NL_Config --> NL_Tagging["Subgraph Partitioning"]
    end

    ArmCompileSpec --> EthosUCompileSpec
    ArmCompileSpec --> VgfCompileSpec
    EthosUCompileSpec --> CapabilityPartitioner
    VgfCompileSpec --> CapabilityPartitioner
```

Sources: [backends/arm/common/arm_compile_spec.py:1-30](), [backends/arm/ethosu/compile_spec.py:1-55](), [backends/arm/vgf/compile_spec.py:1-50]()

---

## 4. Ethos-U, VGF, and Baremetal Runtime

Execution of compiled artifacts depends on the target runtime. For Ethos-U, `EthosUBackend.cpp` interfaces with either bare-metal driver hooks (`EthosUBackend_CoreDriver.cpp`) or Linux userspace drivers (`EthosUBackend_LinuxDriver.cpp`). For Vulkan-capable devices, `VgfBackend` handles JIT compilation of VGF/VKML formats.

For details on `EthosUBackend` runtime parsing of `VelaBinStream`, VGF/VKML Vulkan execution stats, `arm_executor_runner`, Corstone FVP execution, and toolchain setup scripts, see [Arm Runtime: Ethos-U, VGF and Baremetal Runner](#5.4.2).

Sources: [backends/arm/README.md:66-98](), [backends/arm/vgf/backend.py:1-202]()

---

## 5. Testing and Documentation Generation

Testing pipelines validate operator correctness and numerical stability against reference models using `ArmTester` and `TosaReferenceModelDispatch`.

For details on `ArmTester`, runner utilities, TOSA reference model dispatch, operator/model test suites, PTE diff utilities, and documentation generation scripts, see [Arm Testing and Documentation Generation](#5.4.3).

Sources: [backends/arm/test/tester/arm_tester.py:108-200](), [backends/arm/test/runner_utils.py:47-178]()

---

# Page: Arm Pass Pipeline and Operator Lowering

# Arm Pass Pipeline and Operator Lowering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/arm/SYMINT_ET_LOWERING.md](backends/arm/SYMINT_ET_LOWERING.md)
- [backends/arm/_passes/__init__.py](backends/arm/_passes/__init__.py)
- [backends/arm/_passes/accumulate_index_put_pass.py](backends/arm/_passes/accumulate_index_put_pass.py)
- [backends/arm/_passes/arm_pass.py](backends/arm/_passes/arm_pass.py)
- [backends/arm/_passes/arm_pass_manager.py](backends/arm/_passes/arm_pass_manager.py)
- [backends/arm/_passes/arm_pass_utils.py](backends/arm/_passes/arm_pass_utils.py)
- [backends/arm/_passes/broadcast_args_pass.py](backends/arm/_passes/broadcast_args_pass.py)
- [backends/arm/_passes/canonicalize_gather_pass.py](backends/arm/_passes/canonicalize_gather_pass.py)
- [backends/arm/_passes/cast_int64_pass.py](backends/arm/_passes/cast_int64_pass.py)
- [backends/arm/_passes/cast_to_int32_pass.py](backends/arm/_passes/cast_to_int32_pass.py)
- [backends/arm/_passes/convert_split_to_slice.py](backends/arm/_passes/convert_split_to_slice.py)
- [backends/arm/_passes/convert_squeezes_to_view.py](backends/arm/_passes/convert_squeezes_to_view.py)
- [backends/arm/_passes/decompose_add_sub_alpha_pass.py](backends/arm/_passes/decompose_add_sub_alpha_pass.py)
- [backends/arm/_passes/decompose_addmm_pass.py](backends/arm/_passes/decompose_addmm_pass.py)
- [backends/arm/_passes/decompose_as_strided_copy_pass.py](backends/arm/_passes/decompose_as_strided_copy_pass.py)
- [backends/arm/_passes/decompose_batch_norm_no_stats.py](backends/arm/_passes/decompose_batch_norm_no_stats.py)
- [backends/arm/_passes/decompose_cosine_similarity_pass.py](backends/arm/_passes/decompose_cosine_similarity_pass.py)
- [backends/arm/_passes/decompose_cumsum_pass.py](backends/arm/_passes/decompose_cumsum_pass.py)
- [backends/arm/_passes/decompose_div_pass.py](backends/arm/_passes/decompose_div_pass.py)
- [backends/arm/_passes/decompose_div_tensor_mode.py](backends/arm/_passes/decompose_div_tensor_mode.py)
- [backends/arm/_passes/decompose_embedding_pass.py](backends/arm/_passes/decompose_embedding_pass.py)
- [backends/arm/_passes/decompose_floor_divide_pass.py](backends/arm/_passes/decompose_floor_divide_pass.py)
- [backends/arm/_passes/decompose_glu_pass.py](backends/arm/_passes/decompose_glu_pass.py)
- [backends/arm/_passes/decompose_grouped_conv_pass.py](backends/arm/_passes/decompose_grouped_conv_pass.py)
- [backends/arm/_passes/decompose_groupnorm_pass.py](backends/arm/_passes/decompose_groupnorm_pass.py)
- [backends/arm/_passes/decompose_index_select_to_gather_pass.py](backends/arm/_passes/decompose_index_select_to_gather_pass.py)
- [backends/arm/_passes/decompose_index_tensor_to_gather_pass.py](backends/arm/_passes/decompose_index_tensor_to_gather_pass.py)
- [backends/arm/_passes/decompose_layernorm_pass.py](backends/arm/_passes/decompose_layernorm_pass.py)
- [backends/arm/_passes/decompose_leaky_relu_pass.py](backends/arm/_passes/decompose_leaky_relu_pass.py)
- [backends/arm/_passes/decompose_linalg_vector_norm_pass.py](backends/arm/_passes/decompose_linalg_vector_norm_pass.py)
- [backends/arm/_passes/decompose_linear_pass.py](backends/arm/_passes/decompose_linear_pass.py)
- [backends/arm/_passes/decompose_logit_pass.py](backends/arm/_passes/decompose_logit_pass.py)
- [backends/arm/_passes/decompose_meandim_pass.py](backends/arm/_passes/decompose_meandim_pass.py)
- [backends/arm/_passes/decompose_ne_pass.py](backends/arm/_passes/decompose_ne_pass.py)
- [backends/arm/_passes/decompose_permute_for_u55_pass.py](backends/arm/_passes/decompose_permute_for_u55_pass.py)
- [backends/arm/_passes/decompose_round_pass.py](backends/arm/_passes/decompose_round_pass.py)
- [backends/arm/_passes/decompose_select.py](backends/arm/_passes/decompose_select.py)
- [backends/arm/_passes/decompose_sign_pass.py](backends/arm/_passes/decompose_sign_pass.py)
- [backends/arm/_passes/decompose_var_pass.py](backends/arm/_passes/decompose_var_pass.py)
- [backends/arm/_passes/decorate_fp32_to_int32_casting_pass.py](backends/arm/_passes/decorate_fp32_to_int32_casting_pass.py)
- [backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py](backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py)
- [backends/arm/_passes/fuse_batch_norm2d_pass.py](backends/arm/_passes/fuse_batch_norm2d_pass.py)
- [backends/arm/_passes/fuse_constant_ops_pass.py](backends/arm/_passes/fuse_constant_ops_pass.py)
- [backends/arm/_passes/insert_data_layout_casts_pass.py](backends/arm/_passes/insert_data_layout_casts_pass.py)
- [backends/arm/_passes/insert_dynamic_padding.py](backends/arm/_passes/insert_dynamic_padding.py)
- [backends/arm/_passes/insert_rescales_pass.py](backends/arm/_passes/insert_rescales_pass.py)
- [backends/arm/_passes/insert_table_ops.py](backends/arm/_passes/insert_table_ops.py)
- [backends/arm/_passes/match_arg_ranks_pass.py](backends/arm/_passes/match_arg_ranks_pass.py)
- [backends/arm/_passes/propagate_view_copy_permute_pass.py](backends/arm/_passes/propagate_view_copy_permute_pass.py)
- [backends/arm/_passes/replace_scalar_with_tensor_pass.py](backends/arm/_passes/replace_scalar_with_tensor_pass.py)
- [backends/arm/_passes/resolve_view_copy_inferred_dim_pass.py](backends/arm/_passes/resolve_view_copy_inferred_dim_pass.py)
- [backends/arm/_passes/rewrite_conv_pass.py](backends/arm/_passes/rewrite_conv_pass.py)
- [backends/arm/_passes/rewrite_high_rank_singleton_permute_pass.py](backends/arm/_passes/rewrite_high_rank_singleton_permute_pass.py)
- [backends/arm/_passes/scalars_to_attribute_pass.py](backends/arm/_passes/scalars_to_attribute_pass.py)
- [backends/arm/_passes/size_adjust_input_pass.py](backends/arm/_passes/size_adjust_input_pass.py)
- [backends/arm/_passes/symbolic_shape_utils.py](backends/arm/_passes/symbolic_shape_utils.py)
- [backends/arm/_passes/symbolic_value_range.py](backends/arm/_passes/symbolic_value_range.py)
- [backends/arm/_passes/unsqueeze_scalar_placeholders_pass.py](backends/arm/_passes/unsqueeze_scalar_placeholders_pass.py)
- [backends/arm/operator_support/__init__.py](backends/arm/operator_support/__init__.py)
- [backends/arm/operator_support/embedding_support.py](backends/arm/operator_support/embedding_support.py)
- [backends/arm/operator_support/ethos_u55_support.py](backends/arm/operator_support/ethos_u55_support.py)
- [backends/arm/operator_support/gather_support.py](backends/arm/operator_support/gather_support.py)
- [backends/arm/operator_support/index_select_support.py](backends/arm/operator_support/index_select_support.py)
- [backends/arm/operator_support/index_tensor_support.py](backends/arm/operator_support/index_tensor_support.py)
- [backends/arm/operator_support/minmax_support.py](backends/arm/operator_support/minmax_support.py)
- [backends/arm/operator_support/symint_arithmetic_support.py](backends/arm/operator_support/symint_arithmetic_support.py)
- [backends/arm/operator_support/tosa_profile_supported_op_lists.py](backends/arm/operator_support/tosa_profile_supported_op_lists.py)
- [backends/arm/operator_support/tosa_supported_operators.py](backends/arm/operator_support/tosa_supported_operators.py)
- [backends/arm/operator_support/unfold_copy_support.py](backends/arm/operator_support/unfold_copy_support.py)
- [backends/arm/operators/__init__.py](backends/arm/operators/__init__.py)
- [backends/arm/operators/op_tosa_conv2d.py](backends/arm/operators/op_tosa_conv2d.py)
- [backends/arm/operators/op_tosa_depthwise_conv2d.py](backends/arm/operators/op_tosa_depthwise_conv2d.py)
- [backends/arm/quantizer/quantization_annotator.py](backends/arm/quantizer/quantization_annotator.py)
- [backends/arm/test/misc/test_high_rank_permute_view_invariants.py](backends/arm/test/misc/test_high_rank_permute_view_invariants.py)
- [backends/arm/test/misc/test_mixed_type_lowering.py](backends/arm/test/misc/test_mixed_type_lowering.py)
- [backends/arm/test/misc/test_symbolic_materialization_helper.py](backends/arm/test/misc/test_symbolic_materialization_helper.py)
- [backends/arm/test/misc/test_transpose_counts.py](backends/arm/test/misc/test_transpose_counts.py)
- [backends/arm/test/misc/tosa_dialect/test_tosa_shape_support.py](backends/arm/test/misc/tosa_dialect/test_tosa_shape_support.py)
- [backends/arm/test/ops/test_batch_norm.py](backends/arm/test/ops/test_batch_norm.py)
- [backends/arm/test/ops/test_div_tensor_mode.py](backends/arm/test/ops/test_div_tensor_mode.py)
- [backends/arm/test/ops/test_embedding.py](backends/arm/test/ops/test_embedding.py)
- [backends/arm/test/ops/test_gather.py](backends/arm/test/ops/test_gather.py)
- [backends/arm/test/ops/test_gelu.py](backends/arm/test/ops/test_gelu.py)
- [backends/arm/test/ops/test_index_copy.py](backends/arm/test/ops/test_index_copy.py)
- [backends/arm/test/ops/test_index_put.py](backends/arm/test/ops/test_index_put.py)
- [backends/arm/test/ops/test_index_select.py](backends/arm/test/ops/test_index_select.py)
- [backends/arm/test/ops/test_index_tensor.py](backends/arm/test/ops/test_index_tensor.py)
- [backends/arm/test/ops/test_leaky_relu.py](backends/arm/test/ops/test_leaky_relu.py)
- [backends/arm/test/ops/test_multihead_attention.py](backends/arm/test/ops/test_multihead_attention.py)
- [backends/arm/test/ops/test_pixel_shuffling.py](backends/arm/test/ops/test_pixel_shuffling.py)
- [backends/arm/test/ops/test_round.py](backends/arm/test/ops/test_round.py)
- [backends/arm/test/ops/test_scalars.py](backends/arm/test/ops/test_scalars.py)
- [backends/arm/test/ops/test_slice_scatter.py](backends/arm/test/ops/test_slice_scatter.py)
- [backends/arm/test/ops/test_unfold_copy.py](backends/arm/test/ops/test_unfold_copy.py)
- [backends/arm/test/passes/test_cast_int64_pass.py](backends/arm/test/passes/test_cast_int64_pass.py)
- [backends/arm/test/passes/test_decompose_embedding_pass.py](backends/arm/test/passes/test_decompose_embedding_pass.py)
- [backends/arm/test/passes/test_decompose_groupnorm_pass.py](backends/arm/test/passes/test_decompose_groupnorm_pass.py)
- [backends/arm/test/passes/test_decompose_index_tensor_to_gather_pass.py](backends/arm/test/passes/test_decompose_index_tensor_to_gather_pass.py)
- [backends/arm/test/passes/test_decompose_linear_pass.py](backends/arm/test/passes/test_decompose_linear_pass.py)
- [backends/arm/test/passes/test_decompose_select_pass.py](backends/arm/test/passes/test_decompose_select_pass.py)
- [backends/arm/test/passes/test_decorate_fp32_to_int32_casting_pass.py](backends/arm/test/passes/test_decorate_fp32_to_int32_casting_pass.py)
- [backends/arm/test/passes/test_dim_maps.py](backends/arm/test/passes/test_dim_maps.py)
- [backends/arm/test/passes/test_fold_qdq_pass.py](backends/arm/test/passes/test_fold_qdq_pass.py)
- [backends/arm/test/passes/test_fuse_batchnorm_pass.py](backends/arm/test/passes/test_fuse_batchnorm_pass.py)
- [backends/arm/test/passes/test_fuse_constant_ops_pass.py](backends/arm/test/passes/test_fuse_constant_ops_pass.py)
- [backends/arm/test/passes/test_insert_data_layout_casts_pass.py](backends/arm/test/passes/test_insert_data_layout_casts_pass.py)
- [backends/arm/test/passes/test_insert_dynamic_padding_pass.py](backends/arm/test/passes/test_insert_dynamic_padding_pass.py)
- [backends/arm/test/passes/test_insert_rescale_i32_pass.py](backends/arm/test/passes/test_insert_rescale_i32_pass.py)
- [backends/arm/test/passes/test_insert_table_ops_pass.py](backends/arm/test/passes/test_insert_table_ops_pass.py)
- [backends/arm/test/passes/test_ioquantization_pass.py](backends/arm/test/passes/test_ioquantization_pass.py)
- [backends/arm/test/passes/test_permute_view_swap.py](backends/arm/test/passes/test_permute_view_swap.py)
- [backends/arm/test/passes/test_propagate_permutes_views_pass.py](backends/arm/test/passes/test_propagate_permutes_views_pass.py)
- [backends/arm/test/passes/test_rank_match_after_propagation.py](backends/arm/test/passes/test_rank_match_after_propagation.py)
- [backends/arm/test/passes/test_rescale_pass.py](backends/arm/test/passes/test_rescale_pass.py)
- [backends/arm/test/passes/test_resolve_view_copy_inferred_dim_pass.py](backends/arm/test/passes/test_resolve_view_copy_inferred_dim_pass.py)
- [backends/arm/test/passes/test_rewrite_conv_pass.py](backends/arm/test/passes/test_rewrite_conv_pass.py)
- [backends/arm/test/passes/test_size_adjust_input_pass.py](backends/arm/test/passes/test_size_adjust_input_pass.py)
- [backends/arm/test/passes/test_symbolic_value_range.py](backends/arm/test/passes/test_symbolic_value_range.py)
- [backends/arm/test/passes/test_unsqueeze_before_repeat_pass.py](backends/arm/test/passes/test_unsqueeze_before_repeat_pass.py)
- [backends/arm/test/passes/test_view_permute_swap.py](backends/arm/test/passes/test_view_permute_swap.py)
- [backends/arm/tosa/dialect/__init__.py](backends/arm/tosa/dialect/__init__.py)
- [backends/arm/tosa/dialect/ops/conv2d.py](backends/arm/tosa/dialect/ops/conv2d.py)
- [backends/arm/tosa/dialect/ops/conv3d.py](backends/arm/tosa/dialect/ops/conv3d.py)
- [backends/arm/tosa/dialect/ops/depthwise_conv2d.py](backends/arm/tosa/dialect/ops/depthwise_conv2d.py)
- [backends/transforms/dim_maps.py](backends/transforms/dim_maps.py)
- [backends/transforms/propagate_view_copy_permute_pass.py](backends/transforms/propagate_view_copy_permute_pass.py)
- [backends/transforms/replace_scalar_with_tensor.py](backends/transforms/replace_scalar_with_tensor.py)
- [backends/transforms/test/test_propagate_view_copy_permute_pass.py](backends/transforms/test/test_propagate_view_copy_permute_pass.py)

</details>



## Purpose and Scope

This wiki page details the Arm backend graph transformation pipeline within ExecuTorch (`backends/arm/`), focusing on the `ArmPassManager` orchestration, Quantization-Dequantization (QDQ) folding, rescale and table insertion, operator decompositions (such as `meandim`, `layernorm`, `linear`, and `conv` rewrites), permute and view propagation, and hardware-specific operator support checks for TOSA profiles and Ethos-U55/U85 NPUs.

---

## 1. Arm Pass Manager & Stage Orchestration

The Arm pass pipeline transforms an EXIR graph into a form fully compliant with TOSA specifications and target hardware constraints. This pipeline is managed by `ArmPassManager`, which sequences normalization, dtype casting, constant folding, decomposition, and layout optimization passes.

```mermaid
graph TD
    subgraph "ArmPassManager"
        A["ArmPassManager.run()"] --> B["FoldAndAnnotateQParamsPass"]
        B --> C["Decomposition Passes (Linear, LayerNorm, Conv)"]
        C --> D["PropagateViewCopyPermuteUpPass / DownPass"]
        D --> E["InsertTableOpsPass & InsertRescalePass"]
        E --> F["TOSA Dialect Conversion (ExirToTosaPass)"]
    end
```
*Sources: `backends/arm/_passes/arm_pass_manager.py:1-212`()*, `backends/arm/_passes/__init__.py:1-119`()

---

## 2. Quantization, QDQ Folding, and Rescale/Table Insertion

Quantization handling in the Arm backend relies heavily on folding Quantize (Q) and Dequantize (DQ) nodes into operator metadata, inserting necessary rescale nodes for fixed-point arithmetic, and mapping unsupported unary functions to lookup tables (LUTs).

### QDQ Folding
The pass `FoldAndAnnotateQParamsPass` traverses the graph, strips explicit `quantize_per_tensor`/`dequantize_per_tensor` nodes around targeted operators, and saves quantization parameters (`QuantArgs`) directly into the FX node's `.meta` dictionary under `"input_qparams"` and `"output_qparams"`.

```mermaid
sequenceGraph
    participant FX as "FX Graph"
    participant FQ as "FoldAndAnnotateQParamsPass"
    participant META as "Node Meta Store"
    
    FX->>FQ: Encounter Q -> Op -> DQ chain
    FQ->>META: Extract scale, zero_point, dtype
    FQ->>META: Store in node.meta["input_qparams"] / ["output_qparams"]
    FQ->>FX: Erase Q/DQ nodes, update Op to consume quantized inputs
```
*Sources: `backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py:98-124`()*, `backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py:126-174`()

### Table and Rescale Operations
Unary elementwise operations that lack direct hardware support (such as `erf`, `exp`, `log`, `sigmoid`, `tanh`, or custom special variants like `softplus` and `gelu`) are rewritten into TOSA table lookup operations via `TableOps`.

```mermaid
graph LR
    U["Unary Op (e.g., aten.sigmoid)"] --> T["TableOps Helper"]
    T --> I["InsertTableOpsPass"]
    I --> R["TOSA TABLE Operator"]
```
*Sources: `backends/arm/_passes/insert_table_ops.py:30-84`()*, `backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py:18-24`()

---

## 3. Operator Decomposition Passes

To bridge PyTorch/EXIR operators to the primitive instruction set of TOSA, multiple specialized decomposition passes break down complex high-level operators into primitive tensor manipulations.

* **`DecomposeMeanDimPass`**: Rewrites reduction `mean` operations into `sum` followed by division or scaling.
* **`DecomposeLayerNormPass`**: Breaks down `layer_norm` into mean, variance, normalization, scaling (`gamma`), and bias (`beta`) primitives.
* **`DecomposeLinear` (`DecomposeLinearPass`)**: Converts `linear` layers into matrix multiplication (`matmul`) and addition (`add`).
* **`RewriteConvPass`**: Transforms high-level convolution representations to align with TOSA convolution data formats, stride constraints, and padding configurations.

```mermaid
graph TD
    subgraph "Decomposition Passes"
    LD["DecomposeLinearPass"] --> MM["aten.mm + aten.add"]
    LN["DecomposeLayerNormPass"] --> RED["Reduce Mean & Var + Elementwise Ops"]
    MD["DecomposeMeanDimPass"] --> SM["aten.sum + Multiply (Scale)"]
    RC["RewriteConvPass"] --> TC["TOSA Conv2d / DepthwiseConv2d"]
    end
```
*Sources: `backends/arm/_passes/arm_pass_manager.py:78-90`()*, `backends/arm/_passes/arm_pass_manager.py:178-186`()

---

## 4. Permute and View Propagation

Memory layout and tensor dimension order adjustments are handled by view and permute propagation passes to minimize redundant data movement and transpose operations in hardware.

* **`PropagateViewCopyPermuteUpPass` / `PropagateViewCopyPermuteDownPass`**: Push view and permute operations past elementwise or layout-transparent operators to combine them with preceding or succeeding transposes.
* **`CanonicalizeViewCopyPermutePass`**: Cleans up redundant or no-op view/permute sequences.

```mermaid
graph LR
    V1["aten.view_copy"] --> P1["aten.permute_copy"]
    P1 --> Prop["PropagateViewCopyPermuteUpPass"]
    Prop --> Merged["Optimized Layout Transformation"]
```
*Sources: `backends/arm/_passes/arm_pass_manager.py:18-20`()*, `backends/arm/_passes/arm_pass_manager.py:161-163`()

---

## 5. Operator Support Checks and TOSA/Ethos-U Profile Constraints

Before partitioning a graph for TOSA delegation, operator support checks validate that every node complies with the target TOSA specification profile (e.g., INT vs. FP profiles) and hardware constraints such as those imposed by Arm Ethos-U55 and Ethos-U85 NPUs.

### Operator Support Validation Architecture
The class `SupportedTOSAOperatorCheck` serves as the base checker interface, registering handlers via `register_tosa_support_check`. Specialized checkers like `EthosU55DtypeSupport` enforce strict datatype rules (e.g., restricting convolutions and activations to `int8`/`int16` and biases to `int32`), while `EthosU55NotSupported` explicitly filters out unsupported operators.

```mermaid
graph TD
    subgraph "Support Verification"
    Node["fx.Node"] --> Check["SupportedTOSAOperatorCheck.is_node_supported"]
    Check --> Spec["Check TosaSpecification (FP/INT)"]
    Spec --> U55["EthosU55DtypeSupport"]
    U55 -->|Valid Dtype & Profile| Accept["Delegate to TOSA"]
    U55 -->|Unsupported Dtype/Op| Reject["WhyNoPartitionReporter.report_reject"]
    end
```
*Sources: `backends/arm/operator_support/tosa_supported_operators.py:90-137`()*, `backends/arm/operator_support/ethos_u55_support.py:59-168`()

### TOSA Profile Supported Lists
Supported operators are categorized by profile flags and feature sets, referencing explicit EXIR operator overload definitions:
* **`TOSA_PRO_INT_SupportList`**: Contains integer-profile operations natively supported or handled via pre-quantization decompositions and table lookups.
* **`TOSA_PRO_FP_SupportList`**: Includes floating-point operations available under floating-point TOSA profiles.

*Sources: `backends/arm/operator_support/tosa_profile_supported_op_lists.py:20-159`()*, `backends/arm/operator_support/tosa_supported_operators.py:68-75`()

---

# Page: Arm Runtime: Ethos-U, VGF and Baremetal Runner

# Arm Runtime: Ethos-U, VGF and Baremetal Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/detect_ci.sh](.ci/scripts/detect_ci.sh)
- [backends/arm/CMakeLists.txt](backends/arm/CMakeLists.txt)
- [backends/arm/cmake/ArmEthosUSDK.cmake](backends/arm/cmake/ArmEthosUSDK.cmake)
- [backends/arm/cmake/ArmRunnerUtilsInternal.cmake](backends/arm/cmake/ArmRunnerUtilsInternal.cmake)
- [backends/arm/requirements-arm-vgf-runtime.txt](backends/arm/requirements-arm-vgf-runtime.txt)
- [backends/arm/requirements-arm-vgf.txt](backends/arm/requirements-arm-vgf.txt)
- [backends/arm/runtime/EthosUBackend.cpp](backends/arm/runtime/EthosUBackend.cpp)
- [backends/arm/runtime/EthosUBackend_CoreDriver.cpp](backends/arm/runtime/EthosUBackend_CoreDriver.cpp)
- [backends/arm/runtime/EthosUBackend_Internal.h](backends/arm/runtime/EthosUBackend_Internal.h)
- [backends/arm/runtime/VGFBackend.cpp](backends/arm/runtime/VGFBackend.cpp)
- [backends/arm/runtime/VGFExecutionStats.h](backends/arm/runtime/VGFExecutionStats.h)
- [backends/arm/runtime/VGFSetup.cpp](backends/arm/runtime/VGFSetup.cpp)
- [backends/arm/runtime/VGFSetup.h](backends/arm/runtime/VGFSetup.h)
- [backends/arm/runtime/VGFVulkanFeatures.h](backends/arm/runtime/VGFVulkanFeatures.h)
- [backends/arm/runtime/VGFZeroCopy.h](backends/arm/runtime/VGFZeroCopy.h)
- [backends/arm/runtime/VelaBinStream.cpp](backends/arm/runtime/VelaBinStream.cpp)
- [backends/arm/runtime/VelaBinStream.h](backends/arm/runtime/VelaBinStream.h)
- [backends/arm/runtime/targets.bzl](backends/arm/runtime/targets.bzl)
- [backends/arm/scripts/build_executor_runner.sh](backends/arm/scripts/build_executor_runner.sh)
- [backends/arm/scripts/build_executorch.sh](backends/arm/scripts/build_executorch.sh)
- [backends/arm/scripts/corstone_utils.cmake](backends/arm/scripts/corstone_utils.cmake)
- [backends/arm/scripts/fvp_utils.sh](backends/arm/scripts/fvp_utils.sh)
- [backends/arm/scripts/mlsdk_utils.sh](backends/arm/scripts/mlsdk_utils.sh)
- [backends/arm/scripts/run_fvp.sh](backends/arm/scripts/run_fvp.sh)
- [backends/arm/scripts/run_vkml.sh](backends/arm/scripts/run_vkml.sh)
- [backends/arm/scripts/setup-mlsdk-from-source.sh](backends/arm/scripts/setup-mlsdk-from-source.sh)
- [backends/arm/scripts/toolchain_utils.sh](backends/arm/scripts/toolchain_utils.sh)
- [backends/arm/scripts/utils.sh](backends/arm/scripts/utils.sh)
- [backends/arm/scripts/vulkan_utils.sh](backends/arm/scripts/vulkan_utils.sh)
- [backends/arm/test/modules/test_moe.py](backends/arm/test/modules/test_moe.py)
- [backends/arm/test/setup_testing.sh](backends/arm/test/setup_testing.sh)
- [backends/arm/test/targets.bzl](backends/arm/test/targets.bzl)
- [backends/arm/test/test_arm_backend.sh](backends/arm/test/test_arm_backend.sh)
- [backends/arm/test/test_arm_baremetal.sh](backends/arm/test/test_arm_baremetal.sh)
- [backends/arm/test/test_ethos_u_sdk_cmake.py](backends/arm/test/test_ethos_u_sdk_cmake.py)
- [backends/arm/test/test_model.py](backends/arm/test/test_model.py)
- [backends/arm/test/test_run_fvp.py](backends/arm/test/test_run_fvp.py)
- [backends/arm/test/vela_external_blocks_test.cpp](backends/arm/test/vela_external_blocks_test.cpp)
- [backends/arm/test/vgf_execution_stats_test.cpp](backends/arm/test/vgf_execution_stats_test.cpp)
- [backends/arm/test/vgf_vulkan_features_test.cpp](backends/arm/test/vgf_vulkan_features_test.cpp)
- [backends/arm/test/vgf_zero_copy_test.cpp](backends/arm/test/vgf_zero_copy_test.cpp)
- [examples/arm/ethos-u-setup/aarch64-linux-musl-toolchain.cmake](examples/arm/ethos-u-setup/aarch64-linux-musl-toolchain.cmake)
- [examples/arm/ethos-u-setup/core_platform/0001-Remove-hello_world-from-26.08-applications.patch](examples/arm/ethos-u-setup/core_platform/0001-Remove-hello_world-from-26.08-applications.patch)
- [examples/arm/ethos-u-setup/ethos-u/0001-Remove-unused-projects-from-26.08-manifest.patch](examples/arm/ethos-u-setup/ethos-u/0001-Remove-unused-projects-from-26.08-manifest.patch)
- [examples/arm/executor_runner/CMakeLists.txt](examples/arm/executor_runner/CMakeLists.txt)
- [examples/arm/executor_runner/arm_executor_runner.cpp](examples/arm/executor_runner/arm_executor_runner.cpp)
- [examples/arm/executor_runner/arm_perf_monitor.cpp](examples/arm/executor_runner/arm_perf_monitor.cpp)
- [examples/arm/executor_runner/arm_perf_monitor.h](examples/arm/executor_runner/arm_perf_monitor.h)
- [examples/arm/run.sh](examples/arm/run.sh)
- [examples/arm/setup.sh](examples/arm/setup.sh)

</details>



This page documents the low-level execution runtimes, binary stream parsers, Vulkan-based VGF/VKML runtimes, standalone baremetal runners (`arm_executor_runner`), Corstone Fixed Virtual Platform (FVP) execution flows, and the developer setup and toolchain scripts for the ExecuTorch Arm backend family.

---

## 1. EthosUBackend Runtime and VelaBinStream Parsing

The Ethos-U runtime delegates model execution to Arm Ethos-U NPUs (such as Cortex-M with Ethos-U55, U65, or U85). The core backend interface is implemented by `EthosUBackend`, which subclasses `executorch::runtime::BackendInterface` [backends/arm/runtime/EthosUBackend.cpp:129-143]().

### Initialization and Stream Validation

When an exported program containing an Ethos-U delegate is loaded, `EthosUBackend::init()` receives a `FreeableBuffer` containing the Vela compiler output stream (`vela_bin`) [backends/arm/runtime/EthosUBackend.cpp:140-158](). 

1. **Validation**: The raw buffer is passed to `vela_bin_validate()` to ensure the Vela binary stream format is well-formed [backends/arm/runtime/EthosUBackend.cpp:160-163]().
2. **Allocation**: An `ExecutionHandle` instance is allocated from the runtime allocator [backends/arm/runtime/EthosUBackend.cpp:165-170]().
3. **Parsing**: `vela_bin_read()` parses the binary stream, associating network weights and command streams with the runtime's `named_data_map` [backends/arm/runtime/EthosUBackend.cpp:176-182]().

```mermaid
graph TD
    A["FreeableBuffer"] --> B["EthosUBackend::init()"]
    B --> C["vela_bin_validate()"]
    C -->|Valid| D["MemoryAllocator::allocateInstance()"]
    D --> E["vela_bin_read()"]
    E --> F["ExecutionHandle"]
    
    subcodes["Code Entities"]
    style subcodes fill:none,stroke:none
```
*Sources: [backends/arm/runtime/EthosUBackend.cpp:140-182](), [backends/arm/runtime/targets.bzl:33-56]()*

### VelaBinStream Structure

The `vela_bin_stream` library provides streaming parsers for Vela-generated command streams, input/output tensors (`VelaIO`, `VelaIOs`), and constant memory areas [backends/arm/runtime/targets.bzl:20-32](). Tensor shapes, element sizes, and byte alignments are validated against ExecuTorch tensors prior to execution [backends/arm/runtime/EthosUBackend.cpp:63-90]().

*Sources: [backends/arm/runtime/EthosUBackend.cpp:63-90](), [backends/arm/runtime/targets.bzl:20-32]()*, [backends/arm/runtime/VelaBinStream.h]()

---

## 2. VGF/VKML Vulkan Runtime (`VGFBackend`) & Zero-Copy

For Arm ML SDK targets leveraging Vulkan graph extensions (VKML), `VGFBackend` implements `BackendInterface` to process VGF format representations [backends/arm/runtime/targets.bzl:57-101](), [backends/arm/runtime/VGFBackend.cpp]().

### VgfRepr and Setup Pipeline

The VGF runtime translates flatbuffer-encoded VGF graphs into Vulkan data graph pipelines and dispatches them via VKML extensions (`vkCreateTensorARM`, `vkCmdDispatchDataGraphARM`) [backends/arm/runtime/VGFBackend.cpp:79-93](). 

- **`VGFSetup.cpp`**: Prepares graphs by allocating Vulkan structures, parsing resource tables, and handling tensor rank-0/scalar sentinel dimensions (`kScalarSentinelDimension = 1`) [backends/arm/runtime/VGFSetup.cpp:9-58]().
- **`VGFExecutionStats.h` / `VGFNeuralStatistics.h`**: Track neural execution performance metrics and hardware statistics when profiling is enabled [backends/arm/runtime/VGFExecutionStats.h](), [backends/arm/runtime/VGFNeuralStatistics.h]().

### Zero-Copy Execution and Cleanup

To maximize efficiency on supported hardware, `VGFBackend` supports zero-copy tensor importing controlled by `ET_VGF_ZERO_COPY` or the `EXECUTORCH_VGF_ZERO_COPY_IO` build option [backends/arm/runtime/VGFBackend.cpp:112-117](), [backends/arm/runtime/targets.bzl:14-17]().

The `VgfZeroCopyExecutionCleanup` RAII helper guarantees that caller-owned `EValue` storage imported into Vulkan is properly released upon completion or abnormal error returns [backends/arm/runtime/VGFBackend.cpp:121-159]().

```mermaid
graph TD
    A["VGFBackend::execute()"] --> B["VgfZeroCopyExecutionCleanup"]
    B --> C["Import Host Tensors (Zero-Copy)"]
    C --> D["vkCmdDispatchDataGraphARM()"]
    D --> E["VgfZeroCopyExecutionCleanup::finish()"]
    E --> F["release_execution_zero_copy_imports()"]

    subcodes["Code Entities"]
    style subcodes fill:none,stroke:none
```
*Sources: [backends/arm/runtime/VGFBackend.cpp:121-159](), [backends/arm/runtime/targets.bzl:14-17]()*

---

## 3. Standalone Baremetal Runner (`arm_executor_runner`)

The `arm_executor_runner` is a reference C++ application designed to run ExecuTorch programs on Arm Cortex-M and Ethos-U baremetal environments or Corstone FVPs [examples/arm/executor_runner/arm_executor_runner.cpp:9-102]().

### Configuration Macros

The runner behavior is configured via preprocessor definitions and CMake cache options [examples/arm/executor_runner/arm_executor_runner.cpp:14-102](), [examples/arm/executor_runner/CMakeLists.txt:50-110]():

* `ET_MODEL_PTE_ADDR` / `ET_MODEL_PTE_SIZE`: Specifies the flash/memory address and size of an external PTE model [examples/arm/executor_runner/arm_executor_runner.cpp:16-18]().
* `ET_COMPILED_PTE`: Embeds the model as a C array (`model_pte.h`) in the network model linker section [examples/arm/executor_runner/arm_executor_runner.cpp:20-28]().
* `ET_BUNDLE_IO`: Enables Devtools BundleIO to test models with bundled input and reference output validation (`ET_ATOL`, `ET_RTOL`) [examples/arm/executor_runner/arm_executor_runner.cpp:36-43]().
* `ET_EVENT_TRACER_ENABLED`: Integrates ETDump event tracing to generate cycle data and benchmark execution [examples/arm/executor_runner/arm_executor_runner.cpp:46-53]().

### Memory Pools and Linker Integration

Memory management in baremetal targets avoids standard dynamic `malloc` via `et_pal_allocate()`, instead relying on explicit allocator pools [examples/arm/executor_runner/arm_executor_runner.cpp:82-102]():

* `ET_ARM_BAREMETAL_METHOD_ALLOCATOR_POOL_SIZE`: Setup pool size for the model [examples/arm/executor_runner/arm_executor_runner.cpp:85-87]().
* `ET_ARM_BAREMETAL_SEMIHOSTING_FILE_ALLOCATOR_POOL_SIZE`: Pool for semihosted files and input tensors [examples/arm/executor_runner/arm_executor_runner.cpp:88-95]().
* `ET_ARM_BAREMETAL_FAST_SCRATCH_TEMP_ALLOCATOR_POOL_SIZE`: Temporary scratch allocator size during inference [examples/arm/executor_runner/arm_executor_runner.cpp:96-98]().

The CMake build configures target link options, selective operator libraries (`arm_portable_ops_lib`, `arm_quantized_ops_lib`, `arm_cortex_m_ops_lib`), and links against `executorch_delegate_ethos_u` [examples/arm/executor_runner/CMakeLists.txt:175-225]().

*Sources: [examples/arm/executor_runner/arm_executor_runner.cpp:9-102](), [examples/arm/executor_runner/CMakeLists.txt:50-225]()*

---

## 4. Corstone FVP Execution & Developer Scripts

Development and CI validation rely on command-line helper scripts located in `examples/arm/` and `backends/arm/test/` [examples/arm/setup.sh](), [examples/arm/run.sh](), [backends/arm/test/test_arm_baremetal.sh]().

### Setup and Toolchain Provisioning (`setup.sh`)

`setup.sh` provides an interface to download, configure, and install toolchains, FVP models, Vela compiler tools, and MLSDK dependencies [examples/arm/setup.sh:20-67]:

* `--target-toolchain`: Selects between GNU baremetal (`arm-none-eabi`), Zephyr, or Linux musl toolchains [examples/arm/setup.sh:53]().
* `--enable-fvps` / `--enable-vela`: Provisions Arm Fixed Virtual Platforms and the Vela compiler [examples/arm/setup.sh:54-55]().
* `--enable-emulation-layer`: Sets up the Vulkan ML emulation layer and SDK dependencies for VGF testing [examples/arm/setup.sh:58-61]().

### Build and Run Automation (`run.sh`)

`run.sh` wraps the compilation of models (via `aot_arm_compiler`), CMake configuration of `arm_executor_runner`, and execution on Corstone FVPs or local runtimes [examples/arm/run.sh:62-97]:
* `--model_name=<MODEL>` specifies the input model [examples/arm/run.sh:66]().
* `--target=<TARGET>` selects the target architecture (e.g., `ethos-u55-128`) [examples/arm/run.sh:75]().
* `--bundleio` and `--etdump` inject profiling and validation toolhooks [examples/arm/run.sh:77-78]().

### Baremetal Testing and Vulkan Validation (`test_arm_baremetal.sh`)

Test execution scripts configure Khronos Vulkan validation layers (`VkLayer_khronos_validation.json`) and filter known validation VUID workarounds for VKML/VGF testing environments [backends/arm/test/test_arm_baremetal.sh:24-119]().

*Sources: [examples/arm/setup.sh:20-67](), [examples/arm/run.sh:62-97](), [backends/arm/test/test_arm_baremetal.sh:24-119]()*

---

# Page: Arm Testing and Documentation Generation

# Arm Testing and Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/setup-vulkan-linux-deps.sh](.ci/scripts/setup-vulkan-linux-deps.sh)
- [.ci/scripts/tests/vulkan/test_export_vulkan_llm.py](.ci/scripts/tests/vulkan/test_export_vulkan_llm.py)
- [.ci/scripts/tests/vulkan/test_vulkan_cmake_package.sh](.ci/scripts/tests/vulkan/test_vulkan_cmake_package.sh)
- [.ci/scripts/unittest-linux-cmake.sh](.ci/scripts/unittest-linux-cmake.sh)
- [.ci/scripts/unittest-macos-cmake.sh](.ci/scripts/unittest-macos-cmake.sh)
- [.github/workflows/vulkan.yml](.github/workflows/vulkan.yml)
- [backends/arm/_passes/cast_int_comparison_inputs_pass.py](backends/arm/_passes/cast_int_comparison_inputs_pass.py)
- [backends/arm/_passes/constant_folding_pass.py](backends/arm/_passes/constant_folding_pass.py)
- [backends/arm/_passes/control_flow_const_inline.py](backends/arm/_passes/control_flow_const_inline.py)
- [backends/arm/_passes/decompose_bool_equality_pass.py](backends/arm/_passes/decompose_bool_equality_pass.py)
- [backends/arm/_passes/decompose_slice_scatter_pass.py](backends/arm/_passes/decompose_slice_scatter_pass.py)
- [backends/arm/_passes/decompose_strided_slice_copy_pass.py](backends/arm/_passes/decompose_strided_slice_copy_pass.py)
- [backends/arm/_passes/decompose_sum_pass.py](backends/arm/_passes/decompose_sum_pass.py)
- [backends/arm/_passes/decompose_tril_pass.py](backends/arm/_passes/decompose_tril_pass.py)
- [backends/arm/_passes/decompose_unsupported_bilinear_resize_pass.py](backends/arm/_passes/decompose_unsupported_bilinear_resize_pass.py)
- [backends/arm/_passes/normalize_delegate_io_layout_pass.py](backends/arm/_passes/normalize_delegate_io_layout_pass.py)
- [backends/arm/_passes/remove_noop_pass.py](backends/arm/_passes/remove_noop_pass.py)
- [backends/arm/_passes/rewrite_pad.py](backends/arm/_passes/rewrite_pad.py)
- [backends/arm/_passes/rewrite_slice.py](backends/arm/_passes/rewrite_slice.py)
- [backends/arm/_passes/rewrite_upsample.py](backends/arm/_passes/rewrite_upsample.py)
- [backends/arm/_passes/symbolic_materialization_helper.py](backends/arm/_passes/symbolic_materialization_helper.py)
- [backends/arm/_passes/symbolic_to_tosa_shape_pass.py](backends/arm/_passes/symbolic_to_tosa_shape_pass.py)
- [backends/arm/arm_vela.py](backends/arm/arm_vela.py)
- [backends/arm/ethosu/backend.py](backends/arm/ethosu/backend.py)
- [backends/arm/operator_support/control_flow_support.py](backends/arm/operator_support/control_flow_support.py)
- [backends/arm/operator_support/convolution_support.py](backends/arm/operator_support/convolution_support.py)
- [backends/arm/operator_support/pool_2d_support.py](backends/arm/operator_support/pool_2d_support.py)
- [backends/arm/operator_support/reduce_sum_support.py](backends/arm/operator_support/reduce_sum_support.py)
- [backends/arm/operator_support/right_shift_support.py](backends/arm/operator_support/right_shift_support.py)
- [backends/arm/operator_support/slice_copy_support.py](backends/arm/operator_support/slice_copy_support.py)
- [backends/arm/operator_support/to_dim_order_copy_support.py](backends/arm/operator_support/to_dim_order_copy_support.py)
- [backends/arm/operator_support/upsample_support.py](backends/arm/operator_support/upsample_support.py)
- [backends/arm/operators/op_cond_if.py](backends/arm/operators/op_cond_if.py)
- [backends/arm/operators/op_tosa_transpose_conv2d.py](backends/arm/operators/op_tosa_transpose_conv2d.py)
- [backends/arm/operators/op_while.py](backends/arm/operators/op_while.py)
- [backends/arm/process_node.py](backends/arm/process_node.py)
- [backends/arm/requirements-arm-ethos-u.txt](backends/arm/requirements-arm-ethos-u.txt)
- [backends/arm/requirements-arm-model-explorer.txt](backends/arm/requirements-arm-model-explorer.txt)
- [backends/arm/requirements-arm-tosa.txt](backends/arm/requirements-arm-tosa.txt)
- [backends/arm/scripts/docgen/BUCK](backends/arm/scripts/docgen/BUCK)
- [backends/arm/scripts/docgen/README.md](backends/arm/scripts/docgen/README.md)
- [backends/arm/scripts/docgen/__init__.py](backends/arm/scripts/docgen/__init__.py)
- [backends/arm/scripts/docgen/generate_op_support.py](backends/arm/scripts/docgen/generate_op_support.py)
- [backends/arm/scripts/pre-push](backends/arm/scripts/pre-push)
- [backends/arm/test/BUCK](backends/arm/test/BUCK)
- [backends/arm/test/common.py](backends/arm/test/common.py)
- [backends/arm/test/conftest.py](backends/arm/test/conftest.py)
- [backends/arm/test/misc/test_artifact_dumping.py](backends/arm/test/misc/test_artifact_dumping.py)
- [backends/arm/test/misc/test_convolution_operator_support.py](backends/arm/test/misc/test_convolution_operator_support.py)
- [backends/arm/test/misc/test_custom_partition.py](backends/arm/test/misc/test_custom_partition.py)
- [backends/arm/test/misc/test_debug_feats.py](backends/arm/test/misc/test_debug_feats.py)
- [backends/arm/test/misc/test_diff_pte.py](backends/arm/test/misc/test_diff_pte.py)
- [backends/arm/test/misc/test_docgen_op_support.py](backends/arm/test/misc/test_docgen_op_support.py)
- [backends/arm/test/misc/test_runner_utils.py](backends/arm/test/misc/test_runner_utils.py)
- [backends/arm/test/misc/test_tosa_operator_support.py](backends/arm/test/misc/test_tosa_operator_support.py)
- [backends/arm/test/misc/test_vulkan_validation_layer.py](backends/arm/test/misc/test_vulkan_validation_layer.py)
- [backends/arm/test/misc/tosa_dialect/test_data_layout_ops.py](backends/arm/test/misc/tosa_dialect/test_data_layout_ops.py)
- [backends/arm/test/misc/tosa_dialect/test_tosa_resize.py](backends/arm/test/misc/tosa_dialect/test_tosa_resize.py)
- [backends/arm/test/models/Qwen3_VL/test_qwen3_vl_model.py](backends/arm/test/models/Qwen3_VL/test_qwen3_vl_model.py)
- [backends/arm/test/models/stable_diffusion/test_CLIPTextModelWithProjection.py](backends/arm/test/models/stable_diffusion/test_CLIPTextModelWithProjection.py)
- [backends/arm/test/models/stable_diffusion/test_SD3Transformer2DModel.py](backends/arm/test/models/stable_diffusion/test_SD3Transformer2DModel.py)
- [backends/arm/test/models/stable_diffusion/test_T5EncoderModel.py](backends/arm/test/models/stable_diffusion/test_T5EncoderModel.py)
- [backends/arm/test/models/stable_diffusion/test_vae_AutoencoderKL.py](backends/arm/test/models/stable_diffusion/test_vae_AutoencoderKL.py)
- [backends/arm/test/models/test_T5ForConditionalGeneration_arm.py](backends/arm/test/models/test_T5ForConditionalGeneration_arm.py)
- [backends/arm/test/models/test_conformer.py](backends/arm/test/models/test_conformer.py)
- [backends/arm/test/models/test_deit_tiny_arm.py](backends/arm/test/models/test_deit_tiny_arm.py)
- [backends/arm/test/models/test_dl3_arm.py](backends/arm/test/models/test_dl3_arm.py)
- [backends/arm/test/models/test_inception_v3_arm.py](backends/arm/test/models/test_inception_v3_arm.py)
- [backends/arm/test/models/test_llama.py](backends/arm/test/models/test_llama.py)
- [backends/arm/test/models/test_lstm_arm.py](backends/arm/test/models/test_lstm_arm.py)
- [backends/arm/test/models/test_mobilenet_v2_arm.py](backends/arm/test/models/test_mobilenet_v2_arm.py)
- [backends/arm/test/models/test_mobilenet_v3_arm.py](backends/arm/test/models/test_mobilenet_v3_arm.py)
- [backends/arm/test/models/test_resnet18.py](backends/arm/test/models/test_resnet18.py)
- [backends/arm/test/models/test_w2l_arm.py](backends/arm/test/models/test_w2l_arm.py)
- [backends/arm/test/ops/test_adaptive_avg_pool1d.py](backends/arm/test/ops/test_adaptive_avg_pool1d.py)
- [backends/arm/test/ops/test_add.py](backends/arm/test/ops/test_add.py)
- [backends/arm/test/ops/test_avg_pool2d.py](backends/arm/test/ops/test_avg_pool2d.py)
- [backends/arm/test/ops/test_bmm.py](backends/arm/test/ops/test_bmm.py)
- [backends/arm/test/ops/test_cat.py](backends/arm/test/ops/test_cat.py)
- [backends/arm/test/ops/test_cond.py](backends/arm/test/ops/test_cond.py)
- [backends/arm/test/ops/test_constant_pad_nd.py](backends/arm/test/ops/test_constant_pad_nd.py)
- [backends/arm/test/ops/test_conv1d.py](backends/arm/test/ops/test_conv1d.py)
- [backends/arm/test/ops/test_conv2d.py](backends/arm/test/ops/test_conv2d.py)
- [backends/arm/test/ops/test_conv3d.py](backends/arm/test/ops/test_conv3d.py)
- [backends/arm/test/ops/test_conv_combos.py](backends/arm/test/ops/test_conv_combos.py)
- [backends/arm/test/ops/test_depthwise_conv.py](backends/arm/test/ops/test_depthwise_conv.py)
- [backends/arm/test/ops/test_eq.py](backends/arm/test/ops/test_eq.py)
- [backends/arm/test/ops/test_ge.py](backends/arm/test/ops/test_ge.py)
- [backends/arm/test/ops/test_gt.py](backends/arm/test/ops/test_gt.py)
- [backends/arm/test/ops/test_layer_norm.py](backends/arm/test/ops/test_layer_norm.py)
- [backends/arm/test/ops/test_le.py](backends/arm/test/ops/test_le.py)
- [backends/arm/test/ops/test_linear.py](backends/arm/test/ops/test_linear.py)
- [backends/arm/test/ops/test_logsoftmax.py](backends/arm/test/ops/test_logsoftmax.py)
- [backends/arm/test/ops/test_lt.py](backends/arm/test/ops/test_lt.py)
- [backends/arm/test/ops/test_masked_fill.py](backends/arm/test/ops/test_masked_fill.py)
- [backends/arm/test/ops/test_matmul.py](backends/arm/test/ops/test_matmul.py)
- [backends/arm/test/ops/test_max_pool.py](backends/arm/test/ops/test_max_pool.py)
- [backends/arm/test/ops/test_mean_dim.py](backends/arm/test/ops/test_mean_dim.py)
- [backends/arm/test/ops/test_mm.py](backends/arm/test/ops/test_mm.py)
- [backends/arm/test/ops/test_ne.py](backends/arm/test/ops/test_ne.py)
- [backends/arm/test/ops/test_repeat.py](backends/arm/test/ops/test_repeat.py)
- [backends/arm/test/ops/test_slice.py](backends/arm/test/ops/test_slice.py)
- [backends/arm/test/ops/test_softmax.py](backends/arm/test/ops/test_softmax.py)
- [backends/arm/test/ops/test_split.py](backends/arm/test/ops/test_split.py)
- [backends/arm/test/ops/test_sum.py](backends/arm/test/ops/test_sum.py)
- [backends/arm/test/ops/test_to_copy.py](backends/arm/test/ops/test_to_copy.py)
- [backends/arm/test/ops/test_transpose_conv2d.py](backends/arm/test/ops/test_transpose_conv2d.py)
- [backends/arm/test/ops/test_tril.py](backends/arm/test/ops/test_tril.py)
- [backends/arm/test/ops/test_unary_combos.py](backends/arm/test/ops/test_unary_combos.py)
- [backends/arm/test/ops/test_upsample_bilinear2d.py](backends/arm/test/ops/test_upsample_bilinear2d.py)
- [backends/arm/test/ops/test_upsample_nearest2d.py](backends/arm/test/ops/test_upsample_nearest2d.py)
- [backends/arm/test/ops/test_var.py](backends/arm/test/ops/test_var.py)
- [backends/arm/test/ops/test_view.py](backends/arm/test/ops/test_view.py)
- [backends/arm/test/passes/test_cast_int_comparison_inputs_pass.py](backends/arm/test/passes/test_cast_int_comparison_inputs_pass.py)
- [backends/arm/test/passes/test_comparison_dtype_pass.py](backends/arm/test/passes/test_comparison_dtype_pass.py)
- [backends/arm/test/passes/test_decompose_unsupported_bilinear_resize_pass.py](backends/arm/test/passes/test_decompose_unsupported_bilinear_resize_pass.py)
- [backends/arm/test/passes/test_remove_data_layout_noops.py](backends/arm/test/passes/test_remove_data_layout_noops.py)
- [backends/arm/test/passes/test_rewrite_upsample_pass.py](backends/arm/test/passes/test_rewrite_upsample_pass.py)
- [backends/arm/test/passes/test_symbolic_to_tosa_shape_pass.py](backends/arm/test/passes/test_symbolic_to_tosa_shape_pass.py)
- [backends/arm/test/pytest.ini](backends/arm/test/pytest.ini)
- [backends/arm/test/run_with_vulkan_validation.sh](backends/arm/test/run_with_vulkan_validation.sh)
- [backends/arm/test/runner_utils.py](backends/arm/test/runner_utils.py)
- [backends/arm/test/tester/analyze_output_utils.py](backends/arm/test/tester/analyze_output_utils.py)
- [backends/arm/test/tester/arm_tester.py](backends/arm/test/tester/arm_tester.py)
- [backends/arm/test/tester/pte_diff_utils.py](backends/arm/test/tester/pte_diff_utils.py)
- [backends/arm/test/tester/serialize.py](backends/arm/test/tester/serialize.py)
- [backends/arm/test/tester/test_pipeline.py](backends/arm/test/tester/test_pipeline.py)
- [backends/arm/tosa/backend.py](backends/arm/tosa/backend.py)
- [backends/arm/tosa/dialect/ops/data_layout_ops.py](backends/arm/tosa/dialect/ops/data_layout_ops.py)
- [backends/arm/tosa/dialect/ops/resize.py](backends/arm/tosa/dialect/ops/resize.py)
- [backends/arm/tosa/mapping.py](backends/arm/tosa/mapping.py)
- [backends/arm/tosa/resize_utils.py](backends/arm/tosa/resize_utils.py)
- [backends/vulkan/test/utils.py](backends/vulkan/test/utils.py)
- [devtools/scripts/generate_profiling_csv.py](devtools/scripts/generate_profiling_csv.py)
- [devtools/scripts/profile_model.sh](devtools/scripts/profile_model.sh)
- [docs/source/backends/arm-ethos-u/U55_op_support.md](docs/source/backends/arm-ethos-u/U55_op_support.md)
- [docs/source/backends/arm-ethos-u/U85_op_support.md](docs/source/backends/arm-ethos-u/U85_op_support.md)
- [docs/source/backends/arm-vgf/VGF_op_support.md](docs/source/backends/arm-vgf/VGF_op_support.md)
- [docs/source/ptd-file-format.md](docs/source/ptd-file-format.md)
- [examples/arm/image_classification_example_ethos_u/README.md](examples/arm/image_classification_example_ethos_u/README.md)
- [examples/arm/image_classification_example_ethos_u/model_export/README.md](examples/arm/image_classification_example_ethos_u/model_export/README.md)
- [examples/arm/image_classification_example_ethos_u/model_export/export_deit.py](examples/arm/image_classification_example_ethos_u/model_export/export_deit.py)
- [examples/arm/image_classification_example_ethos_u/model_export/train_deit.py](examples/arm/image_classification_example_ethos_u/model_export/train_deit.py)
- [examples/arm/image_classification_example_ethos_u/requirements.txt](examples/arm/image_classification_example_ethos_u/requirements.txt)
- [examples/arm/image_classification_example_ethos_u/runtime/rgb_to_array.py](examples/arm/image_classification_example_ethos_u/runtime/rgb_to_array.py)
- [examples/arm/image_classification_example_vgf/model_export/README.md](examples/arm/image_classification_example_vgf/model_export/README.md)
- [examples/arm/image_classification_example_vgf/model_export/export_deit.py](examples/arm/image_classification_example_vgf/model_export/export_deit.py)
- [examples/arm/image_classification_example_vgf/model_export/train_deit.py](examples/arm/image_classification_example_vgf/model_export/train_deit.py)
- [examples/arm/visualize.py](examples/arm/visualize.py)
- [examples/models/llama/convert_weights.py](examples/models/llama/convert_weights.py)
- [examples/models/llama/hf_download.py](examples/models/llama/hf_download.py)
- [examples/vulkan/export.py](examples/vulkan/export.py)
- [extension/flat_tensor/README.md](extension/flat_tensor/README.md)
- [schema/README.md](schema/README.md)

</details>



## Purpose and Scope
This page documents the testing and documentation generation infrastructure for the ExecuTorch Arm backend. It covers the `ArmTester` harness, test pipeline execution frameworks, `runner_utils` alongside TOSA reference model dispatch, operator and model test suites, Program Transport Executable (`.pte`) diff utilities, and automated documentation generation scripts for operator support tracking.

---

## 1. ArmTester and Test Pipeline Architecture

The Arm backend validation framework relies on `ArmTester`, defined in `backends/arm/test/tester/arm_tester.py`, which subclasses core ExecuTorch testing stages to handle Arm-specific compilation steps (`TosaCompileSpec`, `EthosUCompileSpec`, `VgfCompileSpec`). 

Test pipelines are structured using `BasePipeline` in `backends/arm/test/tester/test_pipeline.py`, containing ordered `PipelineStage` objects that execute sequential steps like export, operator verification (`aten` vs `exir` dialects), partitioning, and target execution.

```mermaid
graph TD
    sub5["NaturalLanguageSpace: Arm Test Pipeline Execution"]
    sub graph CodeSpace["CodeEntitySpace: Pipeline & Tester"]
        BP["BasePipeline"] --> AT["ArmTester"]
        PS["PipelineStage"] --> BP
        AT --> TO["ToEdgeTransformAndLower"]
        AT --> PT["Partition"]
        AT --> SE["Serialize"]
    end
    
    style BP stroke:#333,stroke-width:2px
    style AT stroke:#333,stroke-width:2px
```
*Diagram 1: Mapping pipeline abstractions to underlying test runner classes.*

- `ArmTester`: Orchestrates model lowering, compilation specification parsing (`backends/arm/test/tester/arm_tester.py`), and execution comparison against eager PyTorch or reference models.
- `BasePipeline`: Manages sequences of `PipelineStage` items (`backends/arm/test/tester/test_pipeline.py`), allowing dynamic injection, popping, or updating of test phases (e.g., insertion of cast passes or validation checks).

Sources: `backends/arm/test/tester/arm_tester.py:1-195`, `backends/arm/test/tester/test_pipeline.py:1-194`

---

## 2. Runner Utilities and TOSA Reference Model Dispatch

`runner_utils.py` provides shared utility functions for test suites, managing target platforms (`corstone-300`, `corstone-320`, `vkml_emulation_layer`), input name extraction, quantization parameter parsing (`get_input_quantization_params`), and dispatching executions to the TOSA reference model (`backends/arm/test/runner_utils.py`).

```mermaid
graph TD
    sub5["NaturalLanguageSpace: Runner Utilities & Dispatch"]
    sub graph CodeSpace ["CodeEntitySpace: runner_utils.py"]
        RU["runner_utils.py"] --> GI["get_input_names"]
        RU --> QP["get_input_quantization_params"]
        RU --> TR["TosaReferenceModelDispatch"]
        RU --> VC["model_converter_env"]
    end
    
    style RU stroke:#333,stroke-width:2px
```
*Diagram 2: Core modules in `runner_utils` handling serialization, parameters, and emulation dispatch.*

- `get_input_names`: Extracts input tensor identifiers from `ExportedProgram` or lowered backend modules (`backends/arm/test/runner_utils.py`).
- `get_input_quantization_params`: Inspects quantization decomposed nodes (`quantize_per_tensor`) to retrieve zero-points, scales, and bit-widths (`backends/arm/test/runner_utils.py`).

Sources: `backends/arm/test/runner_utils.py:1-201`

---

## 3. Operator and Model Test Suites

Operator test suites (e.g., `test_add.py`, `test_conv2d.py`) and model test suites (e.g., `test_llama.py`) validate lowering accuracy across floating-point (`TosaPipelineFP`), quantized (`TosaPipelineINT`, `EthosU55PipelineINT`), and VGF pipelines.

```mermaid
graph TD
    sub5["NaturalLanguageSpace: Test Suites & Fixtures"]
    sub graph CodeSpace ["CodeEntitySpace: pytest & pipelines"]
        CF["conftest.py"] --> TA["test_add.py"]
        CF --> TC["test_conv2d.py"]
        CF --> TL["test_llama.py"]
        TA --> TP["TosaPipelineINT"]
        TL --> LM["TestLlama.prepare_model"]
    end
    
    style CF stroke:#333,stroke-width:2px
```
*Diagram 3: Test suite architecture driven by pytest fixtures and pipeline configs.*

- **Pytest Fixtures (`conftest.py`)**: Configures runtime random seeding (`_setup_random_seed`), custom command-line options (`--llama_inputs`, `--dump_artifacts`), and skipped tests for uninstalled simulator binaries or model converters (`backends/arm/test/conftest.py`).
- **Model Preparation (`test_llama.py`)**: Loads LLaMA checkpoints, applies configuration via `LlmConfig`, and swaps KV caches with static quantized alternatives (`backends/arm/test/models/test_llama.py`).

Sources: `backends/arm/test/ops/test_add.py:1-210`, `backends/arm/test/ops/test_conv2d.py:1-236`, `backends/arm/test/models/test_llama.py:1-160`, `backends/arm/test/conftest.py:1-205`

---

## 4. PTE Diff and Output Analysis Utilities

Output comparison and graph diffing are handled by `pte_diff_utils.py` and `analyze_output_utils.py`. These tools measure numerical divergence between PyTorch eager models and compiled Arm backends.

- `compare_rel_frobenius_and_cosine_similarity`: Computes relative Frobenius norms and cosine similarities to verify numerical stability [backends/arm/test/tester/test_pipeline.py:40-42]().
- **PTE Diffs**: `_diff_pte` and helper functions (`pte_diff_within_tolerance`, `format_tosa_delegate_diff`) inspect differences inside TOSA delegate flatbuffer payloads across compiled binaries [backends/arm/test/tester/test_pipeline.py:44-64]().

Sources: `backends/arm/test/tester/test_pipeline.py:40-64`, `backends/arm/test/misc/test_debug_feats.py:1-193`

---

## 5. Documentation Generation and Operator Support Scripts

The repository maintains automated documentation generators for backend operator coverage (`generate_op_support.py`) and pre-push validation hooks (`backends/arm/scripts/pre-push`).

```mermaid
graph TD
    sub5["NaturalLanguageSpace: Documentation Generation & Pre-push Flow"]
    sub graph CodeSpace ["CodeEntitySpace: Docgen Scripts"]
        PP["backends/arm/scripts/pre-push"] --> DG["docgen.py"]
        PP --> OS["generate_op_support.py"]
        OS --> U55["U55_op_support.md"]
        OS --> U85["U85_op_support.md"]
        OS --> VGF["VGF_op_support.md"]
    end
    
    style PP stroke:#333,stroke-width:2px
    style OS stroke:#333,stroke-width:2px
```
*Diagram 4: Verification workflow ensuring operator markdown documentation stays up-to-date.*

- **Operator Support Generation (`generate_op_support.py`)**: Scans backend operator support tables and coverage criteria, updating markdown artifacts such as `U55_op_support.md` and `VGF_op_support.md`.
- **Pre-Push Hooks (`backends/arm/scripts/pre-push`)**: Automatically executes docgen checks and operator support coverage validations before permitting git pushes [backends/arm/scripts/pre-push:66-124]().

Sources: `backends/arm/scripts/pre-push:1-180`

---

# Page: Cadence DSP Backend

# Cadence DSP Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/cadence/CMakeLists.txt](backends/cadence/CMakeLists.txt)
- [backends/cadence/aot/BUCK](backends/cadence/aot/BUCK)
- [backends/cadence/aot/compiler.py](backends/cadence/aot/compiler.py)
- [backends/cadence/aot/compiler_utils.py](backends/cadence/aot/compiler_utils.py)
- [backends/cadence/aot/decompose_ops.py](backends/cadence/aot/decompose_ops.py)
- [backends/cadence/aot/export_example.py](backends/cadence/aot/export_example.py)
- [backends/cadence/aot/functions.yaml](backends/cadence/aot/functions.yaml)
- [backends/cadence/aot/functions_fusion_g3.yaml](backends/cadence/aot/functions_fusion_g3.yaml)
- [backends/cadence/aot/functions_hifi.yaml](backends/cadence/aot/functions_hifi.yaml)
- [backends/cadence/aot/fuse_ops.py](backends/cadence/aot/fuse_ops.py)
- [backends/cadence/aot/memory_constraints.py](backends/cadence/aot/memory_constraints.py)
- [backends/cadence/aot/memory_planning.py](backends/cadence/aot/memory_planning.py)
- [backends/cadence/aot/memory_planning_algo.py](backends/cadence/aot/memory_planning_algo.py)
- [backends/cadence/aot/ops_registrations.py](backends/cadence/aot/ops_registrations.py)
- [backends/cadence/aot/pass_utils.py](backends/cadence/aot/pass_utils.py)
- [backends/cadence/aot/passes.py](backends/cadence/aot/passes.py)
- [backends/cadence/aot/quantizer/fusion_pass.py](backends/cadence/aot/quantizer/fusion_pass.py)
- [backends/cadence/aot/quantizer/patterns.py](backends/cadence/aot/quantizer/patterns.py)
- [backends/cadence/aot/quantizer/quantizer.py](backends/cadence/aot/quantizer/quantizer.py)
- [backends/cadence/aot/quantizer/utils.py](backends/cadence/aot/quantizer/utils.py)
- [backends/cadence/aot/ref_implementations.py](backends/cadence/aot/ref_implementations.py)
- [backends/cadence/aot/remove_ops.py](backends/cadence/aot/remove_ops.py)
- [backends/cadence/aot/reorder_ops.py](backends/cadence/aot/reorder_ops.py)
- [backends/cadence/aot/replace_ops.py](backends/cadence/aot/replace_ops.py)
- [backends/cadence/aot/simplify_ops.py](backends/cadence/aot/simplify_ops.py)
- [backends/cadence/aot/tests/test_fusion_ops_passes.py](backends/cadence/aot/tests/test_fusion_ops_passes.py)
- [backends/cadence/aot/tests/test_memory_passes.py](backends/cadence/aot/tests/test_memory_passes.py)
- [backends/cadence/aot/tests/test_quantizer_ops.py](backends/cadence/aot/tests/test_quantizer_ops.py)
- [backends/cadence/aot/tests/test_ref_implementations.py](backends/cadence/aot/tests/test_ref_implementations.py)
- [backends/cadence/aot/tests/test_remove_ops_passes.py](backends/cadence/aot/tests/test_remove_ops_passes.py)
- [backends/cadence/aot/tests/test_reorder_ops_passes.py](backends/cadence/aot/tests/test_reorder_ops_passes.py)
- [backends/cadence/aot/tests/test_replace_ops_passes.py](backends/cadence/aot/tests/test_replace_ops_passes.py)
- [backends/cadence/aot/tests/test_simplify_ops_passes.py](backends/cadence/aot/tests/test_simplify_ops_passes.py)
- [backends/cadence/aot/tests/test_type_dispatch_passes.py](backends/cadence/aot/tests/test_type_dispatch_passes.py)
- [backends/cadence/aot/type_dispatch.py](backends/cadence/aot/type_dispatch.py)
- [backends/cadence/aot/utils.py](backends/cadence/aot/utils.py)
- [backends/cadence/build_cadence_runner.sh](backends/cadence/build_cadence_runner.sh)
- [backends/cadence/common/xt_macros.h](backends/cadence/common/xt_macros.h)
- [backends/cadence/fusion_g3/operators/CMakeLists.txt](backends/cadence/fusion_g3/operators/CMakeLists.txt)
- [backends/cadence/fusion_g3/operators/op_add.cpp](backends/cadence/fusion_g3/operators/op_add.cpp)
- [backends/cadence/fusion_g3/operators/op_cat.cpp](backends/cadence/fusion_g3/operators/op_cat.cpp)
- [backends/cadence/fusion_g3/operators/op_clamp.cpp](backends/cadence/fusion_g3/operators/op_clamp.cpp)
- [backends/cadence/fusion_g3/operators/op_dequantize.cpp](backends/cadence/fusion_g3/operators/op_dequantize.cpp)
- [backends/cadence/fusion_g3/operators/op_div.cpp](backends/cadence/fusion_g3/operators/op_div.cpp)
- [backends/cadence/fusion_g3/operators/op_exp.cpp](backends/cadence/fusion_g3/operators/op_exp.cpp)
- [backends/cadence/fusion_g3/operators/op_hardtanh.cpp](backends/cadence/fusion_g3/operators/op_hardtanh.cpp)
- [backends/cadence/fusion_g3/operators/op_lt.cpp](backends/cadence/fusion_g3/operators/op_lt.cpp)
- [backends/cadence/fusion_g3/operators/op_mean.cpp](backends/cadence/fusion_g3/operators/op_mean.cpp)
- [backends/cadence/fusion_g3/operators/op_mul.cpp](backends/cadence/fusion_g3/operators/op_mul.cpp)
- [backends/cadence/fusion_g3/operators/op_native_layer_norm.cpp](backends/cadence/fusion_g3/operators/op_native_layer_norm.cpp)
- [backends/cadence/fusion_g3/operators/op_permute_copy.cpp](backends/cadence/fusion_g3/operators/op_permute_copy.cpp)
- [backends/cadence/fusion_g3/operators/op_quantize.cpp](backends/cadence/fusion_g3/operators/op_quantize.cpp)
- [backends/cadence/fusion_g3/operators/op_rsqrt.cpp](backends/cadence/fusion_g3/operators/op_rsqrt.cpp)
- [backends/cadence/fusion_g3/operators/op_sigmoid.cpp](backends/cadence/fusion_g3/operators/op_sigmoid.cpp)
- [backends/cadence/fusion_g3/operators/op_slice_copy.cpp](backends/cadence/fusion_g3/operators/op_slice_copy.cpp)
- [backends/cadence/fusion_g3/operators/op_softmax.cpp](backends/cadence/fusion_g3/operators/op_softmax.cpp)
- [backends/cadence/fusion_g3/operators/op_sqrt.cpp](backends/cadence/fusion_g3/operators/op_sqrt.cpp)
- [backends/cadence/fusion_g3/operators/op_sub.cpp](backends/cadence/fusion_g3/operators/op_sub.cpp)
- [backends/cadence/fusion_g3/operators/op_tanh.cpp](backends/cadence/fusion_g3/operators/op_tanh.cpp)
- [backends/cadence/fusion_g3/operators/op_transpose_copy.cpp](backends/cadence/fusion_g3/operators/op_transpose_copy.cpp)
- [backends/cadence/fusion_g3/operators/op_where.cpp](backends/cadence/fusion_g3/operators/op_where.cpp)
- [backends/cadence/fusion_g3/operators/operators.h](backends/cadence/fusion_g3/operators/operators.h)
- [backends/cadence/fusion_g3/operators/targets.bzl](backends/cadence/fusion_g3/operators/targets.bzl)
- [backends/cadence/fusion_g3/operators/tests/test_op_add.cpp](backends/cadence/fusion_g3/operators/tests/test_op_add.cpp)
- [backends/cadence/fusion_g3/operators/xt_utils.h](backends/cadence/fusion_g3/operators/xt_utils.h)
- [backends/cadence/generic/kernels/kernels.cpp](backends/cadence/generic/kernels/kernels.cpp)
- [backends/cadence/generic/operators/CMakeLists.txt](backends/cadence/generic/operators/CMakeLists.txt)
- [backends/cadence/generic/operators/op_quantized_max_pool2d.cpp](backends/cadence/generic/operators/op_quantized_max_pool2d.cpp)
- [backends/cadence/generic/operators/op_quantized_max_pool2d.h](backends/cadence/generic/operators/op_quantized_max_pool2d.h)
- [backends/cadence/generic/operators/op_quantized_max_pool2d_nhwc.cpp](backends/cadence/generic/operators/op_quantized_max_pool2d_nhwc.cpp)
- [backends/cadence/generic/operators/targets.bzl](backends/cadence/generic/operators/targets.bzl)
- [backends/cadence/hifi/kernels/CMakeLists.txt](backends/cadence/hifi/kernels/CMakeLists.txt)
- [backends/cadence/hifi/kernels/kernels.h](backends/cadence/hifi/kernels/kernels.h)
- [backends/cadence/hifi/operators/CMakeLists.txt](backends/cadence/hifi/operators/CMakeLists.txt)
- [backends/cadence/hifi/operators/op_clamp.cpp](backends/cadence/hifi/operators/op_clamp.cpp)
- [backends/cadence/hifi/operators/op_dequantize_per_tensor.cpp](backends/cadence/hifi/operators/op_dequantize_per_tensor.cpp)
- [backends/cadence/hifi/operators/op_eq.cpp](backends/cadence/hifi/operators/op_eq.cpp)
- [backends/cadence/hifi/operators/op_ge.cpp](backends/cadence/hifi/operators/op_ge.cpp)
- [backends/cadence/hifi/operators/op_gt.cpp](backends/cadence/hifi/operators/op_gt.cpp)
- [backends/cadence/hifi/operators/op_le.cpp](backends/cadence/hifi/operators/op_le.cpp)
- [backends/cadence/hifi/operators/op_log2.cpp](backends/cadence/hifi/operators/op_log2.cpp)
- [backends/cadence/hifi/operators/op_lt.cpp](backends/cadence/hifi/operators/op_lt.cpp)
- [backends/cadence/hifi/operators/op_maximum.cpp](backends/cadence/hifi/operators/op_maximum.cpp)
- [backends/cadence/hifi/operators/op_mean.cpp](backends/cadence/hifi/operators/op_mean.cpp)
- [backends/cadence/hifi/operators/op_minimum.cpp](backends/cadence/hifi/operators/op_minimum.cpp)
- [backends/cadence/hifi/operators/op_ne.cpp](backends/cadence/hifi/operators/op_ne.cpp)
- [backends/cadence/hifi/operators/op_permute_copy.cpp](backends/cadence/hifi/operators/op_permute_copy.cpp)
- [backends/cadence/hifi/operators/op_pow.cpp](backends/cadence/hifi/operators/op_pow.cpp)
- [backends/cadence/hifi/operators/op_quantize_per_tensor.cpp](backends/cadence/hifi/operators/op_quantize_per_tensor.cpp)
- [backends/cadence/hifi/operators/op_quantized_add_asym8sxasym8s_asym8s_per_tensor_out.cpp](backends/cadence/hifi/operators/op_quantized_add_asym8sxasym8s_asym8s_per_tensor_out.cpp)
- [backends/cadence/hifi/operators/op_quantized_add_asym8uxasym8u_asym8u_per_tensor_out.cpp](backends/cadence/hifi/operators/op_quantized_add_asym8uxasym8u_asym8u_per_tensor_out.cpp)
- [backends/cadence/hifi/operators/op_quantized_fully_connected_packed_out.cpp](backends/cadence/hifi/operators/op_quantized_fully_connected_packed_out.cpp)
- [backends/cadence/hifi/operators/op_quantized_layer_norm.cpp](backends/cadence/hifi/operators/op_quantized_layer_norm.cpp)
- [backends/cadence/hifi/operators/op_quantized_max_pool2d_nhwc.cpp](backends/cadence/hifi/operators/op_quantized_max_pool2d_nhwc.cpp)
- [backends/cadence/hifi/operators/op_quantized_relu_out.cpp](backends/cadence/hifi/operators/op_quantized_relu_out.cpp)
- [backends/cadence/hifi/operators/op_relu.cpp](backends/cadence/hifi/operators/op_relu.cpp)
- [backends/cadence/hifi/operators/op_remainder.cpp](backends/cadence/hifi/operators/op_remainder.cpp)
- [backends/cadence/hifi/operators/op_softmax.cpp](backends/cadence/hifi/operators/op_softmax.cpp)
- [backends/cadence/hifi/operators/op_where.cpp](backends/cadence/hifi/operators/op_where.cpp)
- [backends/cadence/hifi/operators/operators.h](backends/cadence/hifi/operators/operators.h)
- [backends/cadence/hifi/operators/targets.bzl](backends/cadence/hifi/operators/targets.bzl)
- [backends/cadence/hifi/operators/tests/BUCK](backends/cadence/hifi/operators/tests/BUCK)
- [backends/cadence/hifi/operators/tests/CMakeLists.txt](backends/cadence/hifi/operators/tests/CMakeLists.txt)
- [backends/cadence/hifi/operators/tests/test_op_dequantize_per_tensor_out.cpp](backends/cadence/hifi/operators/tests/test_op_dequantize_per_tensor_out.cpp)
- [backends/cadence/hifi/operators/tests/test_op_log2.cpp](backends/cadence/hifi/operators/tests/test_op_log2.cpp)
- [backends/cadence/hifi/operators/tests/test_op_permute_copy.cpp](backends/cadence/hifi/operators/tests/test_op_permute_copy.cpp)
- [backends/cadence/hifi/operators/tests/test_op_quantize_per_tensor.cpp](backends/cadence/hifi/operators/tests/test_op_quantize_per_tensor.cpp)
- [backends/cadence/hifi/operators/tests/test_op_quantized_fully_connected_packed_out.cpp](backends/cadence/hifi/operators/tests/test_op_quantized_fully_connected_packed_out.cpp)
- [backends/cadence/hifi/operators/tests/test_op_quantized_layer_norm.cpp](backends/cadence/hifi/operators/tests/test_op_quantized_layer_norm.cpp)
- [backends/cadence/hifi/operators/tests/test_op_quantized_relu_out.cpp](backends/cadence/hifi/operators/tests/test_op_quantized_relu_out.cpp)
- [backends/cadence/hifi/operators/tests/test_op_relu.cpp](backends/cadence/hifi/operators/tests/test_op_relu.cpp)
- [backends/cadence/runtime/executor_main.sh](backends/cadence/runtime/executor_main.sh)
- [backends/cadence/utils/facto_util.py](backends/cadence/utils/facto_util.py)
- [util/activation_memory_profiler.py](util/activation_memory_profiler.py)

</details>



## Purpose and Scope

The Cadence DSP Backend provides Ahead-of-Time (AOT) compilation support for executing PyTorch models on Cadence Digital Signal Processors (DSPs). This backend implements DSP-specific optimizations including custom quantized operators, graph transformation passes, compile-time type dispatch, and hierarchical memory planning tailored for DSP memory architectures. It supports multiple DSP variants, including HiFi, Fusion G3, and generic fallback operator libraries. Testing relies on the FACTO framework.

## Architecture Overview

The Cadence backend transforms a PyTorch model through several compilation stages before generating an `ExecutorchProgram` optimized for DSP execution.

```mermaid
graph TB
    Model["torch.nn.Module"]
    Trace["trace()<br/>ExportedProgram"]
    Quantize["quantize_pt2()<br/>w/ CadenceQuantizer"]
    Edge["to_edge()<br/>EdgeProgramManager"]
    Passes["apply_exir_ops_passes()<br/>Replace/Fuse/Remove"]
    Memory["CadenceMemoryPlanning<br/>Hierarchical allocation"]
    Final["to_executorch()<br/>ExecutorchProgramManager"]
    
    Model --> Trace
    Trace --> Quantize
    Quantize --> Edge
    Edge --> Passes
    Passes --> Memory
    Memory --> Final
    
    subgraph "Custom Operators"
        OpsReg["ops_registrations.py<br/>cadence namespace"]
        RefImpl["ref_implementations.py<br/>Numerical reference"]
    end
    
    subgraph "Graph Transforms"
        Replace["ReplaceOps<br/>Aten → Cadence"]
        Fuse["FuseOps<br/>Pattern fusion"]
        Remove["RemoveOps<br/>Nop elimination"]
    end
    
    Passes --> Replace
    Passes --> Fuse
    Passes --> Remove
    
    OpsReg -.- Replace
    RefImpl -.- OpsReg
```

**Diagram: Cadence Compilation Pipeline**

Sources: [backends/cadence/aot/compiler.py:53-73](), [backends/cadence/aot/compiler.py:211-245](), [backends/cadence/aot/passes.py:46-141]()

## Custom Operator Registration and Reference Implementations

### The Cadence Namespace and Registration

The Cadence backend defines custom operators in the `cadence` namespace using PyTorch's `Library` API [backends/cadence/aot/ops_registrations.py:23-23](). These operators provide DSP-optimized implementations for quantized operations.

```mermaid
graph LR
    LibDef["Library('cadence', 'DEF')<br/>lib.define()"]
    MetaKern["@register_fake<br/>Meta kernels"]
    RefImpl["@impl_tracked(m, op)<br/>Reference implementations"]
    Validation["_validate_ref_impl_exists()<br/>Ensures consistency"]
    
    LibDef --> MetaKern
    LibDef --> RefImpl
    MetaKern --> Validation
    RefImpl --> Validation
```

**Diagram: Operator Registration System**

The registration system requires three components for each operator:

| Component | File | Purpose |
|-----------|------|---------|
| Schema Definition | `ops_registrations.py` | Defines operator signature using `lib.define()` [backends/cadence/aot/ops_registrations.py:86-165]() |
| Meta Kernel | `ops_registrations.py` | Shape inference via `register_fake` [backends/cadence/aot/ops_registrations.py:74-83]() |
| Reference Implementation | `ref_implementations.py` | CPU implementation via `impl_tracked` [backends/cadence/aot/ref_implementations.py:44-48]() |

Key operator categories include `quantize_per_tensor` variants (asym8s, asym8u, asym16s, asym16u, asym32s) and corresponding `dequantize_per_tensor` operations [backends/cadence/aot/ops_registrations.py:86-165]().

Sources: [backends/cadence/aot/ops_registrations.py:23-165](), [backends/cadence/aot/ref_implementations.py:19-52]()

### Reference Implementation Validation

The backend enforces that every registered meta kernel has a corresponding reference implementation to ensure numerical correctness during testing. This is validated by `_validate_ref_impl_exists()` [backends/cadence/aot/ops_registrations.py:35-71](), which compares the set of tracked meta kernels `_REGISTERED_META_KERNELS` against those in `ref_implementations.py` [backends/cadence/aot/ref_implementations.py:50-52]().

Sources: [backends/cadence/aot/ops_registrations.py:35-71](), [backends/cadence/aot/ref_implementations.py:50-54]()

## Optimization Passes: Replace, Fuse, Remove, Reorder, and Simplify

The Cadence backend applies comprehensive graph transformation passes, organized by optimization behavior via `CadencePassAttribute` [backends/cadence/aot/pass_utils.py:116-121]().

### Pass Categories

| Category | Description | Key Classes |
|----------|-------------|-------------|
| **Replace** | Substitutes ATen ops for Cadence-specific or simpler forms. | `ReplacePT2QuantWithCadenceQuantPass` [backends/cadence/aot/replace_ops.py:120-145](), `ReplaceLogicalNotBooleanWhereWithWherePass` [backends/cadence/aot/replace_ops.py:54-94]() |
| **Fuse** | Combines operator sequences into single nodes. | `FuseMMWithAdd` [backends/cadence/aot/fuse_ops.py:63-184](), `FuseCascadedTransposeOrPermuteOps` [backends/cadence/aot/fuse_ops.py:35-36]() |
| **Remove** | Eliminates redundant or no-op nodes. | `RemoveNopExpandOpPass` [backends/cadence/aot/remove_ops.py:131-150](), `RemoveDetachCopyPass` [backends/cadence/aot/remove_ops.py:57-67]() |
| **Reorder** | Moves operations across branches or nodes for better locality. | `AdvanceQuantizeOpAboveDefInBranchPass` [backends/cadence/aot/reorder_ops.py:81-163](), `SinkOpsCloserToUsePass` [backends/cadence/aot/tests/test_reorder_ops_passes.py:174-174]() |
| **Simplify** | Simplifies slicing, padding, and view shapes. | `SimplifySliceOpPass` [backends/cadence/aot/simplify_ops.py:21-21]() |

### Replace and Remove Details

Replace passes substitute standard operators with Cadence-specific implementations. For example, `ReplacePT2QuantWithCadenceQuantPass` converts `quantized_decomposed.quantize_per_tensor` to `cadence.quantize_per_tensor` [backends/cadence/aot/replace_ops.py:120-145](). Remove passes prune dead or no-op constructs, such as `RemoveToOpsPass` eliminating `aten.to` layout/dtype conversions [backends/cadence/aot/remove_ops.py:153-167]().

Sources: [backends/cadence/aot/replace_ops.py:1-2662](), [backends/cadence/aot/remove_ops.py:1-1025](), [backends/cadence/aot/fuse_ops.py:1-1170](), [backends/cadence/aot/reorder_ops.py:1-1463](), [backends/cadence/aot/simplify_ops.py:1-218]()

## Compile-Time Type Dispatch

Compile-time type dispatch handles mapping abstract tensor types, scalar types, and quantized type variants to specific device-supported function signatures and kernels. Type dispatch utilities (`type_dispatch.py`) inspect tensor metadata and operator schemas during compilation to select optimal bit-widths and dispatch paths (such as selecting between int8, int16, int32, or float variants).

Sources: [backends/cadence/aot/type_dispatch.py:1-100]()

## Memory Planning and Hierarchical Allocation

### Hierarchical Memory Planning

Cadence DSPs feature multiple memory tiers (e.g., DRAM, SRAM, DTCM). The `CadenceMemoryPlanning` class [backends/cadence/aot/memory_planning.py:20-23]() manages allocation across these tiers.

- **DRAM (Level 0):** Large, slower memory.
- **SRAM/DTCM (Levels 1+):** Smaller, faster local memory.

The `MemoryConfig` [backends/cadence/aot/utils.py:31-31]() object specifies sizes and alignments for each level. Memory planning uses greedy and specialized allocation algorithms (`memory_planning_algo.py`) while respecting `MemConstraints` [backends/cadence/aot/memory_constraints.py:33-33](), such as pinning graph inputs/outputs to DRAM or ensuring iDMA buffers reside in local memory [backends/cadence/aot/memory_constraints.py:746-750]().

```mermaid
graph TB
    Graph["FX Graph Module"] --> Plan["CadenceMemoryPlanning"]
    Plan --> Config["MemoryConfig<br/>Tiers: DRAM, SRAM, DTCM"]
    Plan --> Algo["Memory Planning Algo<br/>Greedy / Naive"]
    Plan --> Constraints["MemConstraints<br/>Pinning & iDMA Buffers"]
    Algo --> Tensors["TensorSpec<br/>mem_id & mem_offset"]
    Constraints --> Tensors
```

**Diagram: Memory Planning Architecture**

Sources: [backends/cadence/aot/memory_planning.py:20-50](), [backends/cadence/aot/memory_planning_algo.py:1-100](), [backends/cadence/aot/memory_constraints.py:33-750](), [backends/cadence/aot/utils.py:30-35]()

## HiFi, Generic, and Fusion G3 Operator Libraries

The backend provides optimized kernel libraries targeting different Cadence microarchitectures:

- **HiFi Operators (`backends/cadence/hifi/operators/`):** Optimized DSP implementations for primitives such as elementwise operations, vector math, softmax, and quantized modules like `op_quantized_fully_connected_packed_out.cpp` [backends/cadence/hifi/operators/op_quantized_fully_connected_packed_out.cpp:1-40]() and `op_quantized_relu_out.cpp`.
- **Fusion G3 Operators (`backends/cadence/fusion_g3/operators/`):** Specialized fused operators for Fusion G3 DSP architectures, including custom implementations for addition (`op_add.cpp`), multiplication (`op_mul.cpp`), quantization/dequantization (`op_quantize.cpp`, `op_dequantize.cpp`), reduction (`op_mean.cpp`), and concatenation (`op_cat.cpp`).
- **Generic Fallback (`backends/cadence/generic/operators/`):** Portable reference implementations serving fallback roles.

Operator mapping is configured via `functions.yaml` and `functions_hifi.yaml`, linking high-level schemas to underlying C++ target rules defined in `targets.bzl` and `CMakeLists.txt` files.

Sources: [backends/cadence/hifi/operators/op_quantized_fully_connected_packed_out.cpp:1-40](), [backends/cadence/fusion_g3/operators/op_add.cpp:1-20](), [backends/cadence/fusion_g3/operators/op_quantize.cpp:1-20](), [backends/cadence/aot/functions.yaml:1-236]()

## FACTO-Based Testing

Testing infrastructure for the Cadence backend leverages FACTO (`facto_util.py`), an end-to-end framework validation tool that runs compiled models against software simulators or hardware targets, performing automated numerical verification, assertion checking, and regression testing across generated `.pte` files and reference torch implementations.

Sources: [backends/cadence/utils/facto_util.py:1-100]()

---

# Page: XNNPACK CPU Backend

# XNNPACK CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/download_hf_hub.sh](.ci/scripts/download_hf_hub.sh)
- [.ci/scripts/test_lora.sh](.ci/scripts/test_lora.sh)
- [.ci/scripts/test_lora_multimethod.sh](.ci/scripts/test_lora_multimethod.sh)
- [backends/apple/coreml/test/test_coreml_quantizer.py](backends/apple/coreml/test/test_coreml_quantizer.py)
- [backends/cadence/aot/quantizer/BUCK](backends/cadence/aot/quantizer/BUCK)
- [backends/cadence/aot/quantizer/passes/BUCK](backends/cadence/aot/quantizer/passes/BUCK)
- [backends/cadence/aot/quantizer/passes/fuse_ops.py](backends/cadence/aot/quantizer/passes/fuse_ops.py)
- [backends/cadence/runtime/BUCK](backends/cadence/runtime/BUCK)
- [backends/cadence/utils/targets.bzl](backends/cadence/utils/targets.bzl)
- [backends/example/test_example_delegate.py](backends/example/test_example_delegate.py)
- [backends/samsung/_passes/conv1d_to_conv2d.py](backends/samsung/_passes/conv1d_to_conv2d.py)
- [backends/test/multi_method_delegate_test.cpp](backends/test/multi_method_delegate_test.cpp)
- [backends/test/targets.bzl](backends/test/targets.bzl)
- [backends/transforms/test/test_duplicate_dynamic_quant_chain.py](backends/transforms/test/test_duplicate_dynamic_quant_chain.py)
- [backends/vulkan/partitioner/BUCK](backends/vulkan/partitioner/BUCK)
- [backends/vulkan/quantizer/BUCK](backends/vulkan/quantizer/BUCK)
- [backends/vulkan/quantizer/vulkan_quantizer.py](backends/vulkan/quantizer/vulkan_quantizer.py)
- [backends/vulkan/quantizer/vulkan_quantizer_utils.py](backends/vulkan/quantizer/vulkan_quantizer_utils.py)
- [backends/vulkan/serialization/BUCK](backends/vulkan/serialization/BUCK)
- [backends/vulkan/test/quantizer/test_vulkan_quantizer.py](backends/vulkan/test/quantizer/test_vulkan_quantizer.py)
- [backends/xnnpack/CMakeLists.txt](backends/xnnpack/CMakeLists.txt)
- [backends/xnnpack/_passes/__init__.py](backends/xnnpack/_passes/__init__.py)
- [backends/xnnpack/_passes/channels_last_tagged_reshape_pass.py](backends/xnnpack/_passes/channels_last_tagged_reshape_pass.py)
- [backends/xnnpack/_passes/conv1d_unsqueeze_pass.py](backends/xnnpack/_passes/conv1d_unsqueeze_pass.py)
- [backends/xnnpack/_passes/convert_to_sdpa.py](backends/xnnpack/_passes/convert_to_sdpa.py)
- [backends/xnnpack/_passes/decompose_cat.py](backends/xnnpack/_passes/decompose_cat.py)
- [backends/xnnpack/_passes/fuse_pad_into_conv_pass.py](backends/xnnpack/_passes/fuse_pad_into_conv_pass.py)
- [backends/xnnpack/_passes/remove_redundant_copy_pass.py](backends/xnnpack/_passes/remove_redundant_copy_pass.py)
- [backends/xnnpack/cmake/Dependencies.cmake](backends/xnnpack/cmake/Dependencies.cmake)
- [backends/xnnpack/operators/__init__.py](backends/xnnpack/operators/__init__.py)
- [backends/xnnpack/operators/node_visitor.py](backends/xnnpack/operators/node_visitor.py)
- [backends/xnnpack/operators/op_conv2d.py](backends/xnnpack/operators/op_conv2d.py)
- [backends/xnnpack/operators/op_dynamic_dequantize_ops.py](backends/xnnpack/operators/op_dynamic_dequantize_ops.py)
- [backends/xnnpack/operators/op_dynamic_quantize_ops.py](backends/xnnpack/operators/op_dynamic_quantize_ops.py)
- [backends/xnnpack/operators/op_linear.py](backends/xnnpack/operators/op_linear.py)
- [backends/xnnpack/operators/op_quant_dequant.py](backends/xnnpack/operators/op_quant_dequant.py)
- [backends/xnnpack/operators/op_skip_ops.py](backends/xnnpack/operators/op_skip_ops.py)
- [backends/xnnpack/operators/op_static_constant_pad.py](backends/xnnpack/operators/op_static_constant_pad.py)
- [backends/xnnpack/operators/op_to_copy.py](backends/xnnpack/operators/op_to_copy.py)
- [backends/xnnpack/operators/op_upsample_nearest2d.py](backends/xnnpack/operators/op_upsample_nearest2d.py)
- [backends/xnnpack/operators/op_view_copy.py](backends/xnnpack/operators/op_view_copy.py)
- [backends/xnnpack/operators/quant_params.py](backends/xnnpack/operators/quant_params.py)
- [backends/xnnpack/partition/config/__init__.py](backends/xnnpack/partition/config/__init__.py)
- [backends/xnnpack/partition/config/gemm_configs.py](backends/xnnpack/partition/config/gemm_configs.py)
- [backends/xnnpack/partition/config/generic_node_configs.py](backends/xnnpack/partition/config/generic_node_configs.py)
- [backends/xnnpack/partition/config/xnnpack_config.py](backends/xnnpack/partition/config/xnnpack_config.py)
- [backends/xnnpack/quantizer/xnnpack_quantizer.py](backends/xnnpack/quantizer/xnnpack_quantizer.py)
- [backends/xnnpack/quantizer/xnnpack_quantizer_utils.py](backends/xnnpack/quantizer/xnnpack_quantizer_utils.py)
- [backends/xnnpack/runtime/XNNCompiler.cpp](backends/xnnpack/runtime/XNNCompiler.cpp)
- [backends/xnnpack/runtime/XNNCompiler.h](backends/xnnpack/runtime/XNNCompiler.h)
- [backends/xnnpack/runtime/XNNExecutor.cpp](backends/xnnpack/runtime/XNNExecutor.cpp)
- [backends/xnnpack/runtime/XNNExecutor.h](backends/xnnpack/runtime/XNNExecutor.h)
- [backends/xnnpack/runtime/XNNPACKBackend.cpp](backends/xnnpack/runtime/XNNPACKBackend.cpp)
- [backends/xnnpack/runtime/XNNPACKBackend.h](backends/xnnpack/runtime/XNNPACKBackend.h)
- [backends/xnnpack/runtime/XNNWeightsCache.cpp](backends/xnnpack/runtime/XNNWeightsCache.cpp)
- [backends/xnnpack/runtime/XNNWeightsCache.h](backends/xnnpack/runtime/XNNWeightsCache.h)
- [backends/xnnpack/runtime/XNNWeightsCacheManager.cpp](backends/xnnpack/runtime/XNNWeightsCacheManager.cpp)
- [backends/xnnpack/runtime/XNNWeightsCacheManager.h](backends/xnnpack/runtime/XNNWeightsCacheManager.h)
- [backends/xnnpack/runtime/XNNWorkspace.h](backends/xnnpack/runtime/XNNWorkspace.h)
- [backends/xnnpack/runtime/XNNWorkspaceManager.cpp](backends/xnnpack/runtime/XNNWorkspaceManager.cpp)
- [backends/xnnpack/runtime/XNNWorkspaceManager.h](backends/xnnpack/runtime/XNNWorkspaceManager.h)
- [backends/xnnpack/runtime/XnnpackBackendOptions.cpp](backends/xnnpack/runtime/XnnpackBackendOptions.cpp)
- [backends/xnnpack/runtime/XnnpackBackendOptions.h](backends/xnnpack/runtime/XnnpackBackendOptions.h)
- [backends/xnnpack/serialization/runtime_schema.fbs](backends/xnnpack/serialization/runtime_schema.fbs)
- [backends/xnnpack/serialization/schema.fbs](backends/xnnpack/serialization/schema.fbs)
- [backends/xnnpack/serialization/xnnpack_graph_schema.py](backends/xnnpack/serialization/xnnpack_graph_schema.py)
- [backends/xnnpack/targets.bzl](backends/xnnpack/targets.bzl)
- [backends/xnnpack/test/CMakeLists.txt](backends/xnnpack/test/CMakeLists.txt)
- [backends/xnnpack/test/ops/test_conv2d.py](backends/xnnpack/test/ops/test_conv2d.py)
- [backends/xnnpack/test/ops/test_linear.py](backends/xnnpack/test/ops/test_linear.py)
- [backends/xnnpack/test/ops/test_lstm.py](backends/xnnpack/test/ops/test_lstm.py)
- [backends/xnnpack/test/ops/test_multiply.py](backends/xnnpack/test/ops/test_multiply.py)
- [backends/xnnpack/test/ops/test_static_constant_pad.py](backends/xnnpack/test/ops/test_static_constant_pad.py)
- [backends/xnnpack/test/ops/test_to_copy.py](backends/xnnpack/test/ops/test_to_copy.py)
- [backends/xnnpack/test/ops/test_to_copy_dtype.py](backends/xnnpack/test/ops/test_to_copy_dtype.py)
- [backends/xnnpack/test/passes/test_channels_last_tagged_reshape.py](backends/xnnpack/test/passes/test_channels_last_tagged_reshape.py)
- [backends/xnnpack/test/passes/test_fuse_pad_into_conv_pass.py](backends/xnnpack/test/passes/test_fuse_pad_into_conv_pass.py)
- [backends/xnnpack/test/passes/test_remove_redundant_copy_pass.py](backends/xnnpack/test/passes/test_remove_redundant_copy_pass.py)
- [backends/xnnpack/test/quantizer/test_pt2e_quantization.py](backends/xnnpack/test/quantizer/test_pt2e_quantization.py)
- [backends/xnnpack/test/quantizer/test_representation.py](backends/xnnpack/test/quantizer/test_representation.py)
- [backends/xnnpack/test/quantizer/test_xnnpack_quantizer.py](backends/xnnpack/test/quantizer/test_xnnpack_quantizer.py)
- [backends/xnnpack/test/runtime/test_weight_cache.cpp](backends/xnnpack/test/runtime/test_weight_cache.cpp)
- [backends/xnnpack/test/runtime/test_workspace_manager.cpp](backends/xnnpack/test/runtime/test_workspace_manager.cpp)
- [backends/xnnpack/test/runtime/test_workspace_sharing.cpp](backends/xnnpack/test/runtime/test_workspace_sharing.cpp)
- [backends/xnnpack/test/runtime/test_xnn_weights_cache.cpp](backends/xnnpack/test/runtime/test_xnn_weights_cache.cpp)
- [backends/xnnpack/test/runtime/test_xnn_weights_cache_manager.cpp](backends/xnnpack/test/runtime/test_xnn_weights_cache_manager.cpp)
- [backends/xnnpack/test/runtime/test_xnnexecutor.cpp](backends/xnnpack/test/runtime/test_xnnexecutor.cpp)
- [backends/xnnpack/test/targets.bzl](backends/xnnpack/test/targets.bzl)
- [backends/xnnpack/test/test_xnnpack_partitioner.py](backends/xnnpack/test/test_xnnpack_partitioner.py)
- [backends/xnnpack/test/test_xnnpack_utils.py](backends/xnnpack/test/test_xnnpack_utils.py)
- [backends/xnnpack/test/tester/tester.py](backends/xnnpack/test/tester/tester.py)
- [backends/xnnpack/third-party/xnnpack.buck.bzl](backends/xnnpack/third-party/xnnpack.buck.bzl)
- [backends/xnnpack/third-party/xnnpack_src_defs.bzl](backends/xnnpack/third-party/xnnpack_src_defs.bzl)
- [backends/xnnpack/utils/quant_utils.py](backends/xnnpack/utils/quant_utils.py)
- [backends/xnnpack/utils/utils.py](backends/xnnpack/utils/utils.py)
- [backends/xnnpack/xnnpack_preprocess.py](backends/xnnpack/xnnpack_preprocess.py)
- [docs/source/tutorials_source/export-to-executorch-tutorial.py](docs/source/tutorials_source/export-to-executorch-tutorial.py)
- [examples/models/qwen3/config/qwen3_xnnpack_lora.yaml](examples/models/qwen3/config/qwen3_xnnpack_lora.yaml)
- [exir/_serialize/padding.py](exir/_serialize/padding.py)
- [export/tests/test_print_delegation_info.py](export/tests/test_print_delegation_info.py)
- [shim_et/xplat/executorch/third-party/glob_defs.bzl](shim_et/xplat/executorch/third-party/glob_defs.bzl)
- [third-party/TARGETS](third-party/TARGETS)

</details>



## Purpose and Scope
This document provides a comprehensive technical specification of the ExecuTorch XNNPACK CPU backend delegate (`backends/xnnpack/`) [backends/xnnpack/CMakeLists.txt](). The XNNPACK delegate accelerates mobile CPU inference by partitioning operators, transforming graphs for optimized memory layouts (such as channels-last NHWC), serializing subgraphs into FlatBuffers schemas, compiling them via XNNPACK runtime APIs (`XNNCompiler` and `XNNExecutor`), and managing shared execution workspaces and weight caches.

---

## 1. Partitioning System and Configs

The XNNPACK partitioner uses configuration classes derived from `XNNPartitionerConfig` to inspect PyTorch `ExportedProgram` graphs, check operator constraints, and identify subgraphs eligible for delegation [backends/xnnpack/partition/config/xnnpack_config.py]() [backends/xnnpack/partition/config/generic_node_configs.py]().

### Partitioner Architecture
- **`XNNPartitionerConfig`**: Base class defining common constraints (such as dynamic shape restrictions and precision support) [backends/xnnpack/partition/config/xnnpack_config.py]().
- **`GenericNodePartitionerConfig`**: Handles elementwise, unary, and reduction operations, validating quantization patterns (dequant -> node -> optional fused activation -> quant) and tagging them as implicit Q/DQ nodes [backends/xnnpack/partition/config/generic_node_configs.py:121-180]().
- **`GEMMConfig`**: Generalizes GEMM-like operations (`Linear`, `Convolution`, `Addmm`) across precision types (`FP32`, `STATIC_QUANT`, `DYNAMIC_QUANT`) [backends/xnnpack/partition/config/gemm_configs.py:53-117]().
- **`ALL_PARTITIONER_CONFIGS`**: Registry of all supported partitioner configurations, including `AbsConfig`, `AddConfig`, `ConvolutionConfig`, `LinearConfig`, and `QuantizedPerTensorConfig` [backends/xnnpack/partition/config/__init__.py:80-138]().

```mermaid
graph TD
    A["ExportedProgram"] --> B["XnnpackPartitioner"]
    B --> C["ALL_PARTITIONER_CONFIGS"]
    C --> D["GenericNodePartitionerConfig"]
    C --> E["GEMMConfig"]
    D --> F["check_constraints()"]
    E --> G["_detect_precision()"]
    F --> H["Tag Implicit Q/DQ"]
    G --> H
    H --> I["Lowered Subgraph"]

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Partitioning Flow from `ExportedProgram` through `ALL_PARTITIONER_CONFIGS` to lowered subgraphs.*

Sources: 
- `backends/xnnpack/partition/config/xnnpack_config.py`
- `backends/xnnpack/partition/config/generic_node_configs.py` [backends/xnnpack/partition/config/generic_node_configs.py:121-180]()
- `backends/xnnpack/partition/config/gemm_configs.py` [backends/xnnpack/partition/config/gemm_configs.py:53-117]()
- `backends/xnnpack/partition/config/__init__.py` [backends/xnnpack/partition/config/__init__.py:80-138]()

---

## 2. Operator Visitors and Serialization Schema

Once subgraphs are partitioned, ExecuTorch serializes them using FlatBuffers. The serialization data structures are defined in `schema.fbs` and `runtime_schema.fbs` [backends/xnnpack/CMakeLists.txt:43-53]() and mirrored in Python via `xnnpack_graph_schema.py` [backends/xnnpack/operators/node_visitor.py:22-34]().

### NodeVisitor and Serialization Flow
- **`NodeVisitor`**: Visits nodes in the FX graph and serializes them into an `XNNGraph` structure, mapping input and output tensors to `XValue`, `XNNTensorValue`, and `XNNQuantizedTensorValue` [backends/xnnpack/operators/node_visitor.py:83-117]().
- **`gen_ids_and_flags()`**: Determines whether a tensor is a graph input/output or an intermediate value, assigning external tensor IDs and I/O flags [backends/xnnpack/operators/node_visitor.py:131-208]().
- **FlatBuffers Schema**: Encodes nodes (`XNode`), values (`XValue`), datatypes (`XNNDatatype`), and constant offset descriptors (`ConstantDataOffset`) into compact binary payloads [backends/xnnpack/operators/node_visitor.py:22-34]().

```mermaid
graph TD
    subgraph Python Space
        A["NodeVisitor"] --> B["gen_ids_and_flags()"]
        B --> C["XNNGraph"]
    end
    subgraph Serialization
        C --> D["FlatBuffers schema.fbs"]
        D --> E[".pte Delegate Payload"]
    end
    subgraph C++ Runtime
        E --> F["XNNCompiler::compileModel()"]
        F --> G["xnn_subgraph_t"]
    end

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Serialization and compilation pathway from Python `NodeVisitor` to XNNPACK subgraph.*

Sources:
- `backends/xnnpack/operators/node_visitor.py` [backends/xnnpack/operators/node_visitor.py:83-208]()
- `backends/xnnpack/serialization/schema.fbs`

---

## 3. Graph Passes (`_passes` and Channels-Last Tagging)

Before operators are visited and serialized, graphs undergo transformation passes in `backends/xnnpack/_passes/`.

### Channels-Last Tagging (`ChannelsLastTaggedReshapePass`)
- **Memory Format Transformation**: XNNPACK operators like 2D convolutions and pooling layers execute more efficiently in channels-last (`NHWC`) layout. The `ChannelsLastTaggedReshapePass` inserts memory format tags and layout conversion stubs without immediately mutating the entire graph [backends/xnnpack/_passes/channels_last_tagged_reshape_pass.py:33-58]().
- **Memory-Sensitive Operations**: 
  - NHWC sensitive: `exir_ops.edge.aten.convolution.default`, `exir_ops.edge.aten.max_pool2d.default`, `exir_ops.edge.aten.avg_pool2d.default` [backends/xnnpack/_passes/channels_last_tagged_reshape_pass.py:61-71]().
  - NCHW sensitive: `exir_ops.edge.aten.linear.default`, `exir_ops.edge.aten.squeeze_copy.dim` [backends/xnnpack/_passes/channels_last_tagged_reshape_pass.py:73-78]().
- **Tagging & Partners**: Uses `XNN_NHWC_NODE` metadata flags and `PARTNER_NODE` tracking to avoid redundant transpose insertions across divergent branches [backends/xnnpack/_passes/channels_last_tagged_reshape_pass.py:98-107]().

Sources:
- `backends/xnnpack/_passes/channels_last_tagged_reshape_pass.py` [backends/xnnpack/_passes/channels_last_tagged_reshape_pass.py:33-107]()

---

## 4. Runtime Execution (`XNNCompiler` and `XNNExecutor`)

The runtime manages model compilation, setup, and operator dispatch using the XNNPACK C API.

### Key Runtime Classes
- **`XnnpackBackend`**: Implements the ExecuTorch `BackendInterface` (`init`, `execute`, `is_available`) [backends/xnnpack/runtime/XNNPACKBackend.cpp:44-64]().
- **`XNNCompiler::compileModel()`**: Parses the FlatBuffers payload (`processed->data()`), builds the `xnn_subgraph_t` via registered `DefineNodeFunc` handlers, creates the `xnn_runtime_t` execution plan, and links weights [backends/xnnpack/runtime/XNNCompiler.cpp:60-137]().
- **`XNNExecutor`**: Manages execution state, tensor bindings, and argument preparation (`prepare_args`) during `execute()` [backends/xnnpack/runtime/XNNPACKBackend.cpp:160-182]().

Sources:
- `backends/xnnpack/runtime/XNNPACKBackend.cpp` [backends/xnnpack/runtime/XNNPACKBackend.cpp:44-182]()
- `backends/xnnpack/runtime/XNNCompiler.cpp` [backends/xnnpack/runtime/XNNCompiler.cpp:60-137]()

---

## 5. Workspace and Weights Cache Management

To optimize memory usage and reduce cold-start latency, the XNNPACK backend provides workspace sharing and persistent weight caching.

### Memory and Cache Management
- **`XNNWorkspace` / `XNNWorkspaceManager`**: Allocates and coordinates shared execution workspaces across multiple runtime instances, reducing peak memory consumption [backends/xnnpack/runtime/XNNPACKBackend.cpp:79-91]().
- **`XNNWeightsCache`**: Caches packed weights to disk or memory using `xnn_weights_cache` structures. It implements file-backed memory-mapping (`mmap`) with advisory exclusive locking (`open_locked`) to ensure process-safe weight sharing [backends/xnnpack/runtime/XNNWeightsCache.cpp:34-109]() and provides recovery mechanisms (`reset_for_fresh_write`) [backends/xnnpack/runtime/XNNWeightsCache.cpp:114-142]().

Sources:
- `backends/xnnpack/runtime/XNNPACKBackend.cpp` [backends/xnnpack/runtime/XNNPACKBackend.cpp:79-121]()
- `backends/xnnpack/runtime/XNNWeightsCache.cpp` [backends/xnnpack/runtime/XNNWeightsCache.cpp:34-142]()

---

## 6. Testing Harness (`XNNPACKTester`)

Backend correctness is verified through dedicated unit tests and the `Tester` harness (`backends/xnnpack/test/tester/tester.py`).

### Testing Infrastructure
- **`XNNPACKTester`**: Encapsulates model building, edge lowering (`ToEdgeTransformAndLower`), quantization (`Quantize`), partitioning (`Partition`), and numerical comparison against PyTorch reference outputs [backends/xnnpack/test/ops/test_linear.py:28-32]().
- **Operator Test Suites**: Comprehensive test modules (e.g., `test_linear.py`, `test_conv2d.py`, `test_to_copy.py`) validate FP32, FP16, BF16, and quantized (per-tensor, per-channel, and dynamic quantization) behaviors [backends/xnnpack/test/ops/test_linear.py:57-93]().

Sources:
- `backends/xnnpack/test/ops/test_linear.py` [backends/xnnpack/test/ops/test_linear.py:28-93]()
- `backends/xnnpack/test/tester/tester.py`

---

# Page: CUDA / AOTI and Apple Metal Backends

# CUDA / AOTI and Apple Metal Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/aoti/CMakeLists.txt](backends/aoti/CMakeLists.txt)
- [backends/aoti/aoti_backend.py](backends/aoti/aoti_backend.py)
- [backends/aoti/common_shims.cpp](backends/aoti/common_shims.cpp)
- [backends/aoti/common_shims.h](backends/aoti/common_shims.h)
- [backends/aoti/common_shims_slim.cpp](backends/aoti/common_shims_slim.cpp)
- [backends/aoti/common_shims_slim.h](backends/aoti/common_shims_slim.h)
- [backends/aoti/tests/test_common_shims.cpp](backends/aoti/tests/test_common_shims.cpp)
- [backends/aoti/tests/test_common_shims_slim.cpp](backends/aoti/tests/test_common_shims_slim.cpp)
- [backends/aoti/utils.h](backends/aoti/utils.h)
- [backends/apple/metal/CMakeLists.txt](backends/apple/metal/CMakeLists.txt)
- [backends/apple/metal/metal_backend.py](backends/apple/metal/metal_backend.py)
- [backends/apple/metal/passes/__init__.py](backends/apple/metal/passes/__init__.py)
- [backends/apple/metal/passes/decompose_linear_pass.py](backends/apple/metal/passes/decompose_linear_pass.py)
- [backends/apple/metal/runtime/metal_backend.cpp](backends/apple/metal/runtime/metal_backend.cpp)
- [backends/apple/metal/runtime/ops/common.h](backends/apple/metal/runtime/ops/common.h)
- [backends/apple/metal/runtime/ops/common.mm](backends/apple/metal/runtime/ops/common.mm)
- [backends/apple/metal/runtime/ops/op_bmm.mm](backends/apple/metal/runtime/ops/op_bmm.mm)
- [backends/apple/metal/runtime/ops/op_convolution.mm](backends/apple/metal/runtime/ops/op_convolution.mm)
- [backends/apple/metal/runtime/ops/op_linear_4bit.mm](backends/apple/metal/runtime/ops/op_linear_4bit.mm)
- [backends/apple/metal/runtime/ops/op_mm.mm](backends/apple/metal/runtime/ops/op_mm.mm)
- [backends/apple/metal/runtime/ops/op_sdpa.mm](backends/apple/metal/runtime/ops/op_sdpa.mm)
- [backends/apple/metal/runtime/ops/op_topk.mm](backends/apple/metal/runtime/ops/op_topk.mm)
- [backends/apple/metal/runtime/shims/et_metal.h](backends/apple/metal/runtime/shims/et_metal.h)
- [backends/apple/metal/runtime/shims/et_metal.mm](backends/apple/metal/runtime/shims/et_metal.mm)
- [backends/apple/metal/runtime/shims/memory.cpp](backends/apple/metal/runtime/shims/memory.cpp)
- [backends/apple/metal/runtime/shims/memory.h](backends/apple/metal/runtime/shims/memory.h)
- [backends/apple/metal/runtime/shims/utils.cpp](backends/apple/metal/runtime/shims/utils.cpp)
- [backends/apple/metal/runtime/shims/utils.h](backends/apple/metal/runtime/shims/utils.h)
- [backends/apple/metal/runtime/test/test_memory.cpp](backends/apple/metal/runtime/test/test_memory.cpp)
- [backends/apple/metal/tests/test_modules.py](backends/apple/metal/tests/test_modules.py)
- [backends/cuda/BUCK](backends/cuda/BUCK)
- [backends/cuda/CMakeLists.txt](backends/cuda/CMakeLists.txt)
- [backends/cuda/autotune/inputs.py](backends/cuda/autotune/inputs.py)
- [backends/cuda/batching/CMakeLists.txt](backends/cuda/batching/CMakeLists.txt)
- [backends/cuda/batching/cuda_executor.cpp](backends/cuda/batching/cuda_executor.cpp)
- [backends/cuda/batching/cuda_executor.h](backends/cuda/batching/cuda_executor.h)
- [backends/cuda/batching/targets.bzl](backends/cuda/batching/targets.bzl)
- [backends/cuda/batching/test/export_toy_decoder.py](backends/cuda/batching/test/export_toy_decoder.py)
- [backends/cuda/batching/test/test_cuda_executor.cpp](backends/cuda/batching/test/test_cuda_executor.cpp)
- [backends/cuda/coalesced_int4_tensor.py](backends/cuda/coalesced_int4_tensor.py)
- [backends/cuda/cuda_backend.py](backends/cuda/cuda_backend.py)
- [backends/cuda/cuda_weight_collector.py](backends/cuda/cuda_weight_collector.py)
- [backends/cuda/merge_ptes.py](backends/cuda/merge_ptes.py)
- [backends/cuda/passes/lower_offgraph_kv.py](backends/cuda/passes/lower_offgraph_kv.py)
- [backends/cuda/quantize_op_dispatch/__init__.py](backends/cuda/quantize_op_dispatch/__init__.py)
- [backends/cuda/quantize_op_dispatch/int4_dispatch.py](backends/cuda/quantize_op_dispatch/int4_dispatch.py)
- [backends/cuda/quantize_op_dispatch/int8_dispatch.py](backends/cuda/quantize_op_dispatch/int8_dispatch.py)
- [backends/cuda/runtime/aoti_cuda_shims.lib](backends/cuda/runtime/aoti_cuda_shims.lib)
- [backends/cuda/runtime/aoti_cuda_shims.lib.md](backends/cuda/runtime/aoti_cuda_shims.lib.md)
- [backends/cuda/runtime/cuda_backend.cpp](backends/cuda/runtime/cuda_backend.cpp)
- [backends/cuda/runtime/cuda_delegate_handle.h](backends/cuda/runtime/cuda_delegate_handle.h)
- [backends/cuda/runtime/cuda_kv_cache.cpp](backends/cuda/runtime/cuda_kv_cache.cpp)
- [backends/cuda/runtime/cuda_kv_cache.h](backends/cuda/runtime/cuda_kv_cache.h)
- [backends/cuda/runtime/cuda_kv_pool.cpp](backends/cuda/runtime/cuda_kv_pool.cpp)
- [backends/cuda/runtime/cuda_kv_pool.h](backends/cuda/runtime/cuda_kv_pool.h)
- [backends/cuda/runtime/cuda_weight_cache.cpp](backends/cuda/runtime/cuda_weight_cache.cpp)
- [backends/cuda/runtime/cuda_weight_cache.h](backends/cuda/runtime/cuda_weight_cache.h)
- [backends/cuda/runtime/shims/index.cu](backends/cuda/runtime/shims/index.cu)
- [backends/cuda/runtime/shims/index.h](backends/cuda/runtime/shims/index.h)
- [backends/cuda/runtime/shims/memory.cpp](backends/cuda/runtime/shims/memory.cpp)
- [backends/cuda/runtime/shims/memory.h](backends/cuda/runtime/shims/memory.h)
- [backends/cuda/runtime/shims/tests/CMakeLists.txt](backends/cuda/runtime/shims/tests/CMakeLists.txt)
- [backends/cuda/runtime/shims/tests/targets.bzl](backends/cuda/runtime/shims/tests/targets.bzl)
- [backends/cuda/runtime/shims/tests/test_aoti_torch__reinterpret_tensor.cpp](backends/cuda/runtime/shims/tests/test_aoti_torch__reinterpret_tensor.cpp)
- [backends/cuda/runtime/shims/tests/test_aoti_torch_assign_tensors_out.cpp](backends/cuda/runtime/shims/tests/test_aoti_torch_assign_tensors_out.cpp)
- [backends/cuda/runtime/shims/tests/test_aoti_torch_copy_.cpp](backends/cuda/runtime/shims/tests/test_aoti_torch_copy_.cpp)
- [backends/cuda/runtime/shims/tests/test_aoti_torch_create_tensor_from_blob_v2.cpp](backends/cuda/runtime/shims/tests/test_aoti_torch_create_tensor_from_blob_v2.cpp)
- [backends/cuda/runtime/shims/tests/test_aoti_torch_delete_tensor_object.cpp](backends/cuda/runtime/shims/tests/test_aoti_torch_delete_tensor_object.cpp)
- [backends/cuda/runtime/shims/tests/test_aoti_torch_empty_strided.cpp](backends/cuda/runtime/shims/tests/test_aoti_torch_empty_strided.cpp)
- [backends/cuda/runtime/shims/tests/test_aoti_torch_item_bool.cpp](backends/cuda/runtime/shims/tests/test_aoti_torch_item_bool.cpp)
- [backends/cuda/runtime/shims/tests/test_aoti_torch_new_tensor_handle.cpp](backends/cuda/runtime/shims/tests/test_aoti_torch_new_tensor_handle.cpp)
- [backends/cuda/runtime/targets.bzl](backends/cuda/runtime/targets.bzl)
- [backends/cuda/runtime/test/test_cuda_cache_routing.cpp](backends/cuda/runtime/test/test_cuda_cache_routing.cpp)
- [backends/cuda/runtime/test/test_cuda_kv_cache.cpp](backends/cuda/runtime/test/test_cuda_kv_cache.cpp)
- [backends/cuda/runtime/test/test_cuda_output_copy.cpp](backends/cuda/runtime/test/test_cuda_output_copy.cpp)
- [backends/cuda/runtime/test/test_cuda_weight_cache.cpp](backends/cuda/runtime/test/test_cuda_weight_cache.cpp)
- [backends/cuda/runtime/utils.h](backends/cuda/runtime/utils.h)
- [backends/cuda/tests/targets.bzl](backends/cuda/tests/targets.bzl)
- [backends/cuda/tests/test_antialiased_resize.py](backends/cuda/tests/test_antialiased_resize.py)
- [backends/cuda/tests/test_autotune_inputs.py](backends/cuda/tests/test_autotune_inputs.py)
- [backends/cuda/tests/test_cuda_export.py](backends/cuda/tests/test_cuda_export.py)
- [backends/cuda/tests/test_cuda_partitioner.py](backends/cuda/tests/test_cuda_partitioner.py)
- [backends/cuda/tests/test_cuda_weight_reuse.py](backends/cuda/tests/test_cuda_weight_reuse.py)
- [backends/cuda/tests/test_dflash_offgraph_kv.py](backends/cuda/tests/test_dflash_offgraph_kv.py)
- [backends/cuda/tests/test_int4_dispatch.py](backends/cuda/tests/test_int4_dispatch.py)
- [backends/cuda/tests/test_merge_ptes.py](backends/cuda/tests/test_merge_ptes.py)
- [backends/cuda/tests/test_missing_weights_blob.py](backends/cuda/tests/test_missing_weights_blob.py)
- [backends/cuda/tests/test_offgraph_kv.py](backends/cuda/tests/test_offgraph_kv.py)
- [backends/cuda/tests/test_output_stride_rearrange.py](backends/cuda/tests/test_output_stride_rearrange.py)
- [backends/cuda/tests/test_sort_shim.py](backends/cuda/tests/test_sort_shim.py)
- [backends/cuda/tests/test_tq4_sdpa.py](backends/cuda/tests/test_tq4_sdpa.py)
- [backends/cuda/tests/test_triton_sdpa.py](backends/cuda/tests/test_triton_sdpa.py)
- [backends/cuda/tests/test_triton_sdpa_splitk.py](backends/cuda/tests/test_triton_sdpa_splitk.py)
- [backends/cuda/triton/kernels/sdpa.py](backends/cuda/triton/kernels/sdpa.py)
- [backends/cuda/triton/kernels/tq4_sdpa.py](backends/cuda/triton/kernels/tq4_sdpa.py)
- [examples/models/gemma4_31b/cuda_packers.py](examples/models/gemma4_31b/cuda_packers.py)
- [examples/models/gemma4_31b/cuda_source_transformations.py](examples/models/gemma4_31b/cuda_source_transformations.py)
- [examples/models/muse-glimmer/CMakeLists.txt](examples/models/muse-glimmer/CMakeLists.txt)
- [examples/models/muse-glimmer/README.md](examples/models/muse-glimmer/README.md)
- [examples/models/muse-glimmer/export/export_dflash.py](examples/models/muse-glimmer/export/export_dflash.py)
- [examples/models/muse-glimmer/export/export_solo.py](examples/models/muse-glimmer/export/export_solo.py)
- [examples/models/muse-glimmer/model/dflash_model.py](examples/models/muse-glimmer/model/dflash_model.py)
- [examples/models/muse-glimmer/runtime/BUCK](examples/models/muse-glimmer/runtime/BUCK)
- [examples/models/muse-glimmer/runtime/backend_factory.cpp](examples/models/muse-glimmer/runtime/backend_factory.cpp)
- [examples/models/muse-glimmer/runtime/cuda_dflash_executor.cpp](examples/models/muse-glimmer/runtime/cuda_dflash_executor.cpp)
- [examples/models/muse-glimmer/runtime/cuda_dflash_executor.h](examples/models/muse-glimmer/runtime/cuda_dflash_executor.h)
- [examples/models/muse-glimmer/runtime/engine/dflash_session.cpp](examples/models/muse-glimmer/runtime/engine/dflash_session.cpp)
- [examples/models/muse-glimmer/runtime/engine/dflash_session.h](examples/models/muse-glimmer/runtime/engine/dflash_session.h)
- [examples/models/muse-glimmer/runtime/engine/muse_glimmer_engine.cpp](examples/models/muse-glimmer/runtime/engine/muse_glimmer_engine.cpp)
- [examples/models/muse-glimmer/runtime/runners/dflash.cpp](examples/models/muse-glimmer/runtime/runners/dflash.cpp)
- [examples/models/muse-glimmer/source_transformations/cuda.py](examples/models/muse-glimmer/source_transformations/cuda.py)
- [examples/models/muse-glimmer/tests/BUCK](examples/models/muse-glimmer/tests/BUCK)
- [examples/models/muse-glimmer/tests/cuda_dflash_executor_test.cpp](examples/models/muse-glimmer/tests/cuda_dflash_executor_test.cpp)
- [examples/models/muse-glimmer/tests/cuda_dflash_native_test.cpp](examples/models/muse-glimmer/tests/cuda_dflash_native_test.cpp)
- [examples/models/muse-glimmer/tests/test_cuda_dflash_packed.py](examples/models/muse-glimmer/tests/test_cuda_dflash_packed.py)
- [examples/models/muse-glimmer/tests/test_cuda_pipeline.py](examples/models/muse-glimmer/tests/test_cuda_pipeline.py)
- [examples/models/muse-glimmer/tests/test_export_dflash.py](examples/models/muse-glimmer/tests/test_export_dflash.py)
- [extension/cuda/runtime_api.h](extension/cuda/runtime_api.h)
- [extension/llm/batching/BUCK](extension/llm/batching/BUCK)
- [extension/llm/batching/targets.bzl](extension/llm/batching/targets.bzl)
- [extension/llm/batching/test/BUCK](extension/llm/batching/test/BUCK)
- [extension/llm/batching/test/session_table_test.cpp](extension/llm/batching/test/session_table_test.cpp)
- [extension/llm/batching/test/targets.bzl](extension/llm/batching/test/targets.bzl)
- [extension/llm/batching/test/test_sampler.py](extension/llm/batching/test/test_sampler.py)
- [extension/llm/batching/util/session_table.cpp](extension/llm/batching/util/session_table.cpp)
- [extension/llm/batching/util/session_table.h](extension/llm/batching/util/session_table.h)
- [extension/llm/modules/turboquant/kv_cache.py](extension/llm/modules/turboquant/kv_cache.py)
- [runtime/BUCK](runtime/BUCK)
- [runtime/cuda.py](runtime/cuda.py)

</details>



This page documents the AOTInductor (AOTI) based backend infrastructure in ExecuTorch, with a primary focus on the NVIDIA CUDA backend (`cuda_backend.py` and its C++ runtime) and the Apple Metal backend (`metal_backend.py` and its MPS runtime). It covers the shared AOTI shim layer, custom memory management, execution handles, KV cache mechanisms, batching executors, Triton-accelerated kernels (such as SDPA and int4 GEMM), and platform-specific shims.

---

## 1. AOTInductor Architecture and Common Infrastructure

ExecuTorch uses AOTInductor to compile PyTorch programs into standalone native shared libraries (`.so` files) without depending on full `libtorch` at runtime. The `AotiBackend` mixin class defines the contract for these AOTI-driven backends [backends/aoti/aoti_backend.py:59-69]().

```mermaid
graph TD
    subgraph "Python Export Space"
        PE[torch.export] -->|Model| AB[AotiBackend]
        AB -->|Compile Options| IC[torch._inductor.aot_compile]
        IC -->|Generate So & Weights| PR[PreprocessResult]
    end
    subgraph "Runtime Delegation Space"
        PR -->|Serialized PTE| LD[ProgramLoader]
        LD -->|Dispatch| CBI[CudaBackend / MetalBackend]
        CBI -->|Invoke Shims| SH[common_shims.cpp / memory.cpp]
    end

    classDef default font-family:monospace;
```
*Diagram 1: AOTI Compilation and Runtime Delegation Flow mapping Python export mechanisms to runtime execution entities.*

`AotiBackend` provides hooks for device-specific compilation options, weight serialization (`save_data_externally`), custom graph transformation passes, and code signing (`codesign_so`) [backends/aoti/aoti_backend.py:71-139](). Common runtime shims (`common_shims.cpp`) implement essential AOTI-to-runtime bridge APIs, allowing compiled kernels to interface with tensor metadata and memory storage transparently.

Sources: `backends/aoti/aoti_backend.py:59-170](), [backends/aoti/common_shims.cpp:1-50]()`

---

## 2. CUDA Backend Implementation

The CUDA backend compiles model graphs into native CUDA libraries using AOTInductor combined with Triton kernels. 

### Python-Side Compilation (`cuda_backend.py`)
`CudaBackend` inherits from `BackendDetails` and `AotiBackend`. It injects compilation options via `get_aoti_compile_options`, configures low-memory modes (such as compiling constants on disk using `pickle_weights`), and applies custom passes like `LowerOffGraphKVPass` and `ReplaceEdgeOpWithTritonOpPass` [backends/cuda/cuda_backend.py:32-49]().

### C++ Runtime (`cuda_backend.cpp`)
At runtime, `CudaBackend` implements `executorch::runtime::BackendInterface` [backends/cuda/runtime/cuda_backend.cpp:167-168](). It manages execution initialization, compilation specifications, and CUDA stream management.

```mermaid
graph TD
    subgraph "BackendInterface Space"
        CB[CudaBackend::init] -->|Parse Spec| CDH[CudaDelegateHandle]
        CDH -->|Initialize KV Cache| CKC[CudaKvCache]
        CB -->|Execute Method| EXEC[CudaBackend::execute]
        EXEC -->|SlimTensor Mapping| ST[SlimTensor]
        EXEC -->|Commit Steps| CKC
    end

    classDef default font-family:monospace;
```
*Diagram 2: CUDA Backend Runtime Architecture showing delegation handle lifecycle and KV cache synchronization via `CudaDelegateHandle` and `CudaKvCache`.*

Sources: `backends/cuda/cuda_backend.py:20-55](), [backends/cuda/runtime/cuda_backend.cpp:100-168]()`

---

## 3. AOTI Shim Layer and Runtime Support

The AOTI shim layer bridges AOTInductor generated code and ExecuTorch’s memory infrastructure. Key components reside in `backends/cuda/runtime/shims/memory.cpp` and `backends/aoti/common_shims.cpp`.

### Tensor Creation from Blobs
The shim layer implements `aoti_torch_create_tensor_from_blob_v2` and `aoti_torch_create_tensor_from_blob` to construct zero-copy `SlimTensor` objects from raw device pointers or memory blobs [backends/cuda/runtime/shims/memory.cpp:108-167]().

```cpp
AOTITorchError aoti_torch_create_tensor_from_blob_v2(
    void* data,
    int64_t ndim,
    const int64_t* sizes_ptr,
    const int64_t* strides_ptr,
    int64_t storage_offset,
    int32_t dtype,
    int32_t device_type,
    int32_t device_index,
    SlimTensor** ret_new_tensor,
    int32_t layout,
    const uint8_t* opaque_metadata,
    int64_t opaque_metadata_size);
```
*(Reference: `backends/cuda/runtime/shims/memory.cpp`)*

### SlimTensor and Memory Management
`SlimTensor` provides lightweight tensor wrapping around `c10::Storage` and `Device` abstractions, avoiding full `at::Tensor` overhead in libtorch-free deployments [backends/cuda/runtime/cuda_backend.cpp:33-40](). Platform initialization (`et_pal_init()`) is automatically invoked upon DLL/shared library load via static initializers (`PalInitializer`) [backends/cuda/runtime/shims/memory.cpp:29-38]().

Sources: `backends/cuda/runtime/shims/memory.cpp:108-202](), [backends/aoti/common_shims.cpp:1-60]()`

---

## 4. CUDA KV Cache and Batching Executor

For Large Language Models (LLMs), the CUDA backend implements specialized off-graph KV cache management and batching executors.

### Off-Graph KV Cache (`cuda_kv_cache.cpp`)
To avoid memory reallocation and overhead inside compiled execution graphs, KV caches are managed out-of-graph. 
- `commit_offgraph_kv_step()` advances the KV cache pointers by the step width after each successful token generation step [backends/cuda/runtime/cuda_backend.cpp:103-110]().
- `CudaKvCache` coordinates sliding-window or global attention states across inference calls.

### Batching Executor (`cuda_executor.cpp`)
The batching execution engine (`cuda_executor.cpp`) enables batched token generation requests, handling dynamic sequence lengths and batch parallelism by dispatching multi-stream execution graph operations.

Sources: `backends/cuda/runtime/cuda_backend.cpp:100-110](), [backends/cuda/batching/cuda_executor.cpp:1-50]()`

---

## 5. Triton Kernels for CUDA

To maximize hardware utilization without depending on ATen fallbacks, the CUDA backend relies on Triton-optimized kernels.

### Scaled Dot-Product Attention (SDPA)
`backends/cuda/triton/kernels/sdpa.py` provides optimized SDPA implementations supporting:
- **Split-K Attention**: Used for long sequence lengths (`L_kv >= 256`) to parallelize reductions across thread blocks [backends/cuda/triton/kernels/sdpa.py:70-76]().
- **Grouped-Query Attention (GQA) Packing**: Folds multiple query heads sharing a single KV head into the sequence dimension of a single tile, reducing redundant memory loads [backends/cuda/triton/kernels/sdpa.py:14-33]().

### Quantized GEMM Kernels
Triton kernels also handle int4 and int5 quantized weight-only matrix multiplications (`test_int4_quantized_gemm.py`, `test_int5_quantized_gemm.py`), enabling high-throughput execution for quantized LLMs on consumer and enterprise GPUs [backends/cuda/tests/targets.bzl:162-205]().

Sources: `backends/cuda/triton/kernels/sdpa.py:1-125](), [backends/cuda/tests/targets.bzl:160-200]()`

---

## 6. Apple Metal Backend

The Apple Metal backend (`MetalBackend`) compiles PyTorch graphs into optimized Metal/MPS kernels using AOTInductor for macOS and iOS deployment [backends/apple/metal/metal_backend.py:21-26]().

### Compilation and Custom Passes
`MetalBackend` overrides `get_aoti_compile_options` to disable `libtorch` linking, enable binary blob weight packaging (`aot_inductor.package_constants_on_disk_format = "binary_blob"`), and inject custom C-shims for TorchAO 4-bit weights and specialized operators (`metal::gather_qmv`, `metal::gated_delta_rule`) [backends/apple/metal/metal_backend.py:69-114](). It also applies `DecomposeLinearPass` during graph preparation [backends/apple/metal/metal_backend.py:60-67]().

### Runtime and Shims (`et_metal.mm`)
The runtime layer (`backends/apple/metal/runtime/metal_backend.cpp` and `backends/apple/metal/runtime/shims/et_metal.mm`) handles Metal command buffer submission, pipeline state creation, and zero-copy buffer sharing between CPU and GPU memory spaces. Code signing for macOS Hardened Runtime compatibility is supported via `codesign_so()` [backends/apple/metal/metal_backend.py:117-127]().

Sources: `backends/apple/metal/metal_backend.py:1-135](), [backends/apple/metal/runtime/metal_backend.cpp:1-50]()`

---

# Page: Native Runtime Backend and CPU/Engine Abstraction

# Native Runtime Backend and CPU/Engine Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/cpu/BUCK](backends/cpu/BUCK)
- [backends/cpu/CMakeLists.txt](backends/cpu/CMakeLists.txt)
- [backends/cpu/README.md](backends/cpu/README.md)
- [backends/cpu/cpu_backend.bzl](backends/cpu/cpu_backend.bzl)
- [backends/cpu/partitioner.py](backends/cpu/partitioner.py)
- [backends/cpu/preprocess.py](backends/cpu/preprocess.py)
- [backends/cpu/runtime/CPUBackend.cpp](backends/cpu/runtime/CPUBackend.cpp)
- [backends/cpu/runtime/CPUPlan.cpp](backends/cpu/runtime/CPUPlan.cpp)
- [backends/cpu/runtime/CPUPlan.h](backends/cpu/runtime/CPUPlan.h)
- [backends/cpu/runtime/KernelProvider.cpp](backends/cpu/runtime/KernelProvider.cpp)
- [backends/cpu/runtime/KernelProvider.h](backends/cpu/runtime/KernelProvider.h)
- [backends/cpu/runtime/op_helpers/Convolution.cpp](backends/cpu/runtime/op_helpers/Convolution.cpp)
- [backends/cpu/runtime/op_helpers/Convolution.h](backends/cpu/runtime/op_helpers/Convolution.h)
- [backends/cpu/runtime/providers/reference/README.md](backends/cpu/runtime/providers/reference/README.md)
- [backends/cpu/runtime/providers/reference/ReferenceProvider.cpp](backends/cpu/runtime/providers/reference/ReferenceProvider.cpp)
- [backends/cpu/runtime/providers/reference/ReferenceProvider.h](backends/cpu/runtime/providers/reference/ReferenceProvider.h)
- [backends/cpu/runtime/providers/xnnpack/README.md](backends/cpu/runtime/providers/xnnpack/README.md)
- [backends/cpu/runtime/providers/xnnpack/XNNPACKProvider.cpp](backends/cpu/runtime/providers/xnnpack/XNNPACKProvider.cpp)
- [backends/cpu/runtime/test/BufferTestUtil.h](backends/cpu/runtime/test/BufferTestUtil.h)
- [backends/cpu/runtime/test/CPUPlanTest.cpp](backends/cpu/runtime/test/CPUPlanTest.cpp)
- [backends/cpu/runtime/test/ProviderTest.cpp](backends/cpu/runtime/test/ProviderTest.cpp)
- [backends/cpu/targets.bzl](backends/cpu/targets.bzl)
- [backends/cpu/test/test_aot.py](backends/cpu/test/test_aot.py)
- [backends/cpu/test/test_export_torchvision.py](backends/cpu/test/test_export_torchvision.py)
- [backends/cpu/test/test_runtime.py](backends/cpu/test/test_runtime.py)
- [backends/cpu/test/test_workflow_export.py](backends/cpu/test/test_workflow_export.py)
- [backends/cpu/workflows/README.md](backends/cpu/workflows/README.md)
- [backends/cpu/workflows/__init__.py](backends/cpu/workflows/__init__.py)
- [backends/cpu/workflows/export.py](backends/cpu/workflows/export.py)
- [backends/native/BUCK](backends/native/BUCK)
- [backends/native/CMakeLists.txt](backends/native/CMakeLists.txt)
- [backends/native/__init__.py](backends/native/__init__.py)
- [backends/native/custom_ops.py](backends/native/custom_ops.py)
- [backends/native/examples/audio/BUCK](backends/native/examples/audio/BUCK)
- [backends/native/examples/audio/export_hf_whisper.py](backends/native/examples/audio/export_hf_whisper.py)
- [backends/native/examples/hf_llm/BUCK](backends/native/examples/hf_llm/BUCK)
- [backends/native/examples/hf_llm/convert_meta_llama.py](backends/native/examples/hf_llm/convert_meta_llama.py)
- [backends/native/examples/hf_llm/export_hf_llm.py](backends/native/examples/hf_llm/export_hf_llm.py)
- [backends/native/examples/hf_llm/hf_utils.py](backends/native/examples/hf_llm/hf_utils.py)
- [backends/native/examples/hf_llm/runtime/BUCK](backends/native/examples/hf_llm/runtime/BUCK)
- [backends/native/examples/hf_llm/runtime/LlmRunner.cpp](backends/native/examples/hf_llm/runtime/LlmRunner.cpp)
- [backends/native/examples/hf_llm/runtime/LlmRunnerUtils.cpp](backends/native/examples/hf_llm/runtime/LlmRunnerUtils.cpp)
- [backends/native/examples/hf_llm/runtime/LlmRunnerUtils.h](backends/native/examples/hf_llm/runtime/LlmRunnerUtils.h)
- [backends/native/examples/hf_llm/runtime/LlmRunnerUtilsTest.cpp](backends/native/examples/hf_llm/runtime/LlmRunnerUtilsTest.cpp)
- [backends/native/examples/hf_llm/test_export_hf_llm.py](backends/native/examples/hf_llm/test_export_hf_llm.py)
- [backends/native/examples/hf_llm/test_verify_samples.py](backends/native/examples/hf_llm/test_verify_samples.py)
- [backends/native/partitioner.py](backends/native/partitioner.py)
- [backends/native/passes/__init__.py](backends/native/passes/__init__.py)
- [backends/native/passes/_utils.py](backends/native/passes/_utils.py)
- [backends/native/passes/fuse_rope.py](backends/native/passes/fuse_rope.py)
- [backends/native/passes/reinplace.py](backends/native/passes/reinplace.py)
- [backends/native/passes/remove_runtime_asserts.py](backends/native/passes/remove_runtime_asserts.py)
- [backends/native/passes/replace_copy_with_alias.py](backends/native/passes/replace_copy_with_alias.py)
- [backends/native/preprocess.py](backends/native/preprocess.py)
- [backends/native/runtime/CMakeLists.txt](backends/native/runtime/CMakeLists.txt)
- [backends/native/runtime/cpu/CMakeLists.txt](backends/native/runtime/cpu/CMakeLists.txt)
- [backends/native/runtime/engine/BUCK](backends/native/runtime/engine/BUCK)
- [backends/native/runtime/engine/ggml/GgmlEngine.cpp](backends/native/runtime/engine/ggml/GgmlEngine.cpp)
- [backends/native/runtime/engine/ggml/GgmlEngine.h](backends/native/runtime/engine/ggml/GgmlEngine.h)
- [backends/native/runtime/engine/ggml/GgmlExecutor.cpp](backends/native/runtime/engine/ggml/GgmlExecutor.cpp)
- [backends/native/runtime/engine/ggml/GgmlExecutor.h](backends/native/runtime/engine/ggml/GgmlExecutor.h)
- [backends/native/runtime/engine/targets.bzl](backends/native/runtime/engine/targets.bzl)
- [backends/native/runtime/vulkan/BUCK](backends/native/runtime/vulkan/BUCK)
- [backends/native/runtime/vulkan/TODO.md](backends/native/runtime/vulkan/TODO.md)
- [backends/native/runtime/vulkan/VulkanConstantMaterializationTracker.cpp](backends/native/runtime/vulkan/VulkanConstantMaterializationTracker.cpp)
- [backends/native/runtime/vulkan/VulkanConstantMaterializationTracker.h](backends/native/runtime/vulkan/VulkanConstantMaterializationTracker.h)
- [backends/native/runtime/vulkan/VulkanEngine.cpp](backends/native/runtime/vulkan/VulkanEngine.cpp)
- [backends/native/runtime/vulkan/VulkanEngine.h](backends/native/runtime/vulkan/VulkanEngine.h)
- [backends/native/runtime/vulkan/VulkanEngineExecutable.cpp](backends/native/runtime/vulkan/VulkanEngineExecutable.cpp)
- [backends/native/runtime/vulkan/VulkanEngineExecutable.h](backends/native/runtime/vulkan/VulkanEngineExecutable.h)
- [backends/native/runtime/vulkan/passes/FuseQuantizedLinear.cpp](backends/native/runtime/vulkan/passes/FuseQuantizedLinear.cpp)
- [backends/native/runtime/vulkan/passes/FuseQuantizedLinear.h](backends/native/runtime/vulkan/passes/FuseQuantizedLinear.h)
- [backends/native/runtime/vulkan/passes/InsertPrepack.cpp](backends/native/runtime/vulkan/passes/InsertPrepack.cpp)
- [backends/native/runtime/vulkan/passes/InsertPrepack.h](backends/native/runtime/vulkan/passes/InsertPrepack.h)
- [backends/native/runtime/vulkan/passes/MaterializeViewCopies.cpp](backends/native/runtime/vulkan/passes/MaterializeViewCopies.cpp)
- [backends/native/runtime/vulkan/passes/MaterializeViewCopies.h](backends/native/runtime/vulkan/passes/MaterializeViewCopies.h)
- [backends/native/runtime/vulkan/passes/UseReferenceGgufKQuant.cpp](backends/native/runtime/vulkan/passes/UseReferenceGgufKQuant.cpp)
- [backends/native/runtime/vulkan/passes/UseReferenceGgufKQuant.h](backends/native/runtime/vulkan/passes/UseReferenceGgufKQuant.h)
- [backends/native/runtime/vulkan/targets.bzl](backends/native/runtime/vulkan/targets.bzl)
- [backends/native/serialization/graph_serialize.py](backends/native/serialization/graph_serialize.py)
- [backends/native/test/BUCK](backends/native/test/BUCK)
- [backends/native/test/CMakeLists.txt](backends/native/test/CMakeLists.txt)
- [backends/native/test/e2e/BUCK](backends/native/test/e2e/BUCK)
- [backends/native/test/e2e/test_cross_engine.py](backends/native/test/e2e/test_cross_engine.py)
- [backends/native/test/runtime/BUCK](backends/native/test/runtime/BUCK)
- [backends/native/test/runtime/PtnRunner.h](backends/native/test/runtime/PtnRunner.h)
- [backends/native/test/runtime/ggml/BUCK](backends/native/test/runtime/ggml/BUCK)
- [backends/native/test/runtime/ggml/ggml_ptn_runner.cpp](backends/native/test/runtime/ggml/ggml_ptn_runner.cpp)
- [backends/native/test/runtime/ggml/test_ggml_engine.cpp](backends/native/test/runtime/ggml/test_ggml_engine.cpp)
- [backends/native/test/runtime/ggml/test_ggml_ops.py](backends/native/test/runtime/ggml/test_ggml_ops.py)
- [backends/native/test/runtime/ptn_runner_main.cpp](backends/native/test/runtime/ptn_runner_main.cpp)
- [backends/native/test/runtime/vulkan/BUCK](backends/native/test/runtime/vulkan/BUCK)
- [backends/native/test/runtime/vulkan/targets.bzl](backends/native/test/runtime/vulkan/targets.bzl)
- [backends/native/test/runtime/vulkan/test_fuse_quantized_linear.cpp](backends/native/test/runtime/vulkan/test_fuse_quantized_linear.cpp)
- [backends/native/test/runtime/vulkan/test_insert_prepack.cpp](backends/native/test/runtime/vulkan/test_insert_prepack.cpp)
- [backends/native/test/runtime/vulkan/test_materialize_view_copies.cpp](backends/native/test/runtime/vulkan/test_materialize_view_copies.cpp)
- [backends/native/test/runtime/vulkan/test_vulkan_constant_materialization_tracker.cpp](backends/native/test/runtime/vulkan/test_vulkan_constant_materialization_tracker.cpp)
- [backends/native/test/runtime/vulkan/test_vulkan_engine.cpp](backends/native/test/runtime/vulkan/test_vulkan_engine.cpp)
- [backends/native/test/runtime/vulkan/vulkan_ptn_runner.cpp](backends/native/test/runtime/vulkan/vulkan_ptn_runner.cpp)
- [backends/native/test/test_fuse_conv_batch_norm.py](backends/native/test/test_fuse_conv_batch_norm.py)
- [backends/native/test/test_hf_whisper.py](backends/native/test/test_hf_whisper.py)
- [backends/native/test/test_partitioner.py](backends/native/test/test_partitioner.py)
- [backends/native/test/test_passes.py](backends/native/test/test_passes.py)
- [backends/native/test/test_preprocess.py](backends/native/test/test_preprocess.py)
- [backends/native/test/test_quant.py](backends/native/test/test_quant.py)
- [backends/native/test/test_serialize.py](backends/native/test/test_serialize.py)
- [backends/native/test/utils.py](backends/native/test/utils.py)
- [backends/transforms/fuse_batch_norm_with_conv.py](backends/transforms/fuse_batch_norm_with_conv.py)
- [backends/transforms/test/test_fuse_batch_norm_with_conv.py](backends/transforms/test/test_fuse_batch_norm_with_conv.py)
- [backends/vulkan/runtime/graph/ops/glsl/convolution/conv1d/conv1d.glsl](backends/vulkan/runtime/graph/ops/glsl/convolution/conv1d/conv1d.glsl)
- [pytest.ini](pytest.ini)
- [shim_et/third-party/llama.cpp/ggml_ci.bzl](shim_et/third-party/llama.cpp/ggml_ci.bzl)

</details>



## Purpose and Scope
This document details the architecture of the `backends/native/` package and the `backends/cpu/` kernel provider abstraction within ExecuTorch. It covers the `.ptn` container package format, the FlatBuffers-based graph serialization schema (`native_graph.fbs`), the polymorphic `Engine` interface (`EngineHost`, `EngineContext`, `EngineExecutable`), native runtime engines (GGML, Vulkan, and reference CPU), partitioning logic, end-to-end example runners (such as vision classification and Hugging Face LLM runners), and the `KernelProvider` abstraction layer.

---

## 1. The .ptn Package Format and Graph Serialization

The native runtime uses the `.ptn` package format to bundle exported graphs, metadata, and externalized weights. The graph representation is serialized using FlatBuffers according to the schema defined in `backends/native/serialization/native_graph.fbs` (exposed via `backends/native/BUCK` [backends/native/BUCK:7-11]()).

The serialization layer translates `torch.fx` graphs into a topological list of nodes, each containing an `OpKind`, target operation name string, and tagged arguments (`ArgumentValue` union) [backends/native/serialization/graph_serialize.py:10-21]().

| Component | Code Entity / File Path | Role |
| :--- | :--- | :--- |
| **Schema Definition** | `backends/native/serialization/native_graph.fbs` | FlatBuffers schema defining `Program`, `Method`, `Graph`, `Node`, `TensorMeta`, and `QuantSpec`. |
| **Python Serializer** | `backends/native/serialization/graph_serialize.py` | Converts `torch.fx` graph modules into binary `.ptn` payloads and extracts constant tensors [backends/native/serialization/graph_serialize.py:10-21](). |
| **Operator Resolver** | `backends/native/serialization/graph_serialize.py:130-159` | `serialize_operator()` unwraps `OpOverload` targets into fully qualified string identifiers [backends/native/serialization/graph_serialize.py:130-159](). |
| **Package Reader** | `backends/native/runtime/deserialize/Package.h` | C++ package loader handling `.ptn` archive extraction, constant tensor views, and memory-mapped buffers. |

```mermaid
graph TD
    subgraph "Python Compiler Space"
        A["torch.fx Graph Module"] -->|serialize_operator| B["backends/native/serialization/graph_serialize.py"]
        B -->|flatc compiler| C["native_graph.fbs Schema"]
    end
    subgraph "Serialization Artifact"
        C --> D[".ptn Package File"]
    end
    subgraph "C++ Runtime Space"
        D -->|Package::view_constant| E["backends/native/runtime/deserialize/Package.h"]
        E --> F["backends/native/runtime/Program.h"]
    end
```
*Figure 1: Serialization and deserialization data flow from `torch.fx` to the `.ptn` package.*

Sources: `backends/native/serialization/graph_serialize.py`, `backends/native/BUCK`, `backends/native/runtime/deserialize/Package.h`

---

## 2. Engine Abstraction: EngineHost, EngineContext, and EngineExecutable

The runtime execution layer abstracts hardware accelerators behind a unified engine interface defined in `backends/native/runtime/engine/Engine.h` [backends/native/runtime/engine/targets.bzl:14-33](). This decoupling allows different hardware runtimes (GGML, Vulkan, CPU) to share common program loading, input/output binding, and verification pipelines.

The core interface consists of three primary abstractions:
1. `EngineHost`: Manages process-wide device state, registry lookup, and hardware capabilities.
2. `EngineContext`: Encapsulates a single loaded program instance and manages its persistent memory allocation.
3. `EngineExecutable`: Compiles and executes a specific lowered `Method` within the program graph.

```mermaid
graph TD
    subgraph "Engine Interface Space"
        H["EngineHost (backends/native/runtime/engine/Engine.h)"] -->|creates| C["EngineContext"]
        C -->|compiles| E["EngineExecutable"]
    end
    subgraph "Concrete Implementations"
        E -->|GGML Backend| G["GgmlExecutable (backends/native/runtime/engine/ggml/GgmlExecutor.cpp)"]
        E -->|Vulkan Backend| V["VulkanEngineExecutable (backends/native/runtime/vulkan/VulkanEngineExecutable.cpp)"]
    end
```
*Figure 2: Polymorphic inheritance hierarchy from `EngineHost` to concrete execution implementations.*

Sources: `backends/native/runtime/engine/Engine.h`, `backends/native/runtime/engine/targets.bzl`, `backends/native/runtime/engine/ggml/GgmlExecutor.cpp`, `backends/native/runtime/vulkan/VulkanEngineExecutable.cpp`

---

## 3. Runtime Engines (GGML, Vulkan, and CPU)

Native runtimes provide specialized graph executors tailored for distinct hardware targets.

### GGML Engine (`backends/native/runtime/engine/ggml/`)
* **`GgmlEngine`**: Implements the `Engine` interface using llama.cpp's `ggml` backend infrastructure (`GgmlEngine.cpp`) [backends/native/runtime/engine/targets.bzl:49-91]().
* **`GgmlExecutable`**: Handles operator lowering, constant folding for batch normalization layers (`fold_batch_norms()`), persistent tensor initialization, and attention mask extent bucketing (`attended_key_extent()`) [backends/native/runtime/engine/ggml/GgmlExecutor.cpp:52-180]().
* **Multi-backend support**: Compiled into distinct binary variants supporting CPU, CUDA, HIP, and Metal [backends/native/runtime/engine/targets.bzl:39-48]().

### Vulkan Engine (`backends/native/runtime/vulkan/`)
* **`VulkanEngine`**: Interfaces with ExecuTorch's Vulkan runtime (`VulkanEngine.h`).
* **`VulkanEngineExecutable`**: Translates native graph nodes into `vkcompute::ComputeGraph` execution nodes, executing shader prepacking passes (`InsertPrepack`, `FuseQuantizedLinear`, `LowerHFAttention`) and dispatching SPIR-V kernels via Vulkan command buffers [backends/native/runtime/vulkan/VulkanEngineExecutable.cpp:43-52]().

Sources: `backends/native/runtime/engine/targets.bzl`, `backends/native/runtime/engine/ggml/GgmlEngine.cpp`, `backends/native/runtime/engine/ggml/GgmlExecutor.cpp`, `backends/native/runtime/vulkan/VulkanEngine.h`, `backends/native/runtime/vulkan/VulkanEngineExecutable.cpp`

---

## 4. Partitioner and Compilation Pipeline

Lowering PyTorch modules to the native execution format is handled by partitioners that evaluate operator support and extract subgraphs for delegation.

* **`CPUPartitioner`**: Analyzes the `torch.fx` graph using `backends/cpu/partitioner.py`, isolating supported operator subgraphs into `CpuBackend` delegation blocks [backends/cpu/test/test_runtime.py:17-55]().
* **`to_native()` API**: The export pipeline packages transformed modules into `.ptn` format, invoking graph serialization passes and generating constant metadata maps [backends/native/test/runtime/ggml/test_ggml_ops.py:22]().

```python
# Conceptual lowering flow (backends/cpu/test/test_runtime.py)
edge = to_edge_transform_and_lower(
    torch.export.export(model, inputs), partitioner=[CPUPartitioner()]
)
program = edge.to_executorch()
```
* [backends/cpu/test/test_runtime.py:48-52]()

Sources: `backends/cpu/partitioner.py`, `backends/cpu/test/test_runtime.py`, `backends/native/test/runtime/ggml/test_ggml_ops.py`

---

## 5. Example Runners: Vision and HF LLM

The repository includes end-to-end example runners demonstrating native model inference.

* **Vision Classification Runners**: Execute prepacked convolutional networks using `vulkan_ptn_runner` or `ggml_ptn_runner` binaries, validating tensor correctness against eager PyTorch execution [backends/native/test/e2e/test_cross_engine.py:38-80]().
* **Hugging Face LLM Runners (`LlmRunner.cpp`)**: Implement autoregressive text generation loops using quantized GGUF weights (Q4_K, Q6_K, INT8) and static KV-cache memory management [backends/native/examples/hf_llm/runtime/LlmRunner.cpp]().

Sources: `backends/native/test/e2e/test_cross_engine.py`, `backends/native/examples/hf_llm/runtime/LlmRunner.cpp`

---

## 6. Backends/CPU KernelProvider Abstraction

The `backends/cpu/` subdirectory implements an extensible kernel provider abstraction that decouples operator dispatch from concrete numerical kernels.

* **`KernelProvider`**: Defined in `backends/cpu/runtime/KernelProvider.h`, this interface declares virtual dispatch methods for vectorized math, convolutions, and linear algebra.
* **`ReferenceProvider`**: Implements fallback operator routines using portable C++ loops (`ReferenceProvider.cpp`).
* **`XNNPACKProvider`**: Integrates XNNPACK accelerated primitives (`XNNPACKProvider.cpp`) [backends/cpu/runtime/providers/xnnpack/XNNPACKProvider.cpp]().
* **`CPUBackend`**: Coordinates operator execution plans by resolving requested operations through the active `KernelProvider` instance (`CPUBackend.cpp`, `CPUPlan.cpp`) [backends/cpu/runtime/CPUBackend.cpp, backends/cpu/runtime/CPUPlan.cpp]().

```mermaid
graph TD
    subgraph "Execution Plan"
        A["CPUPlan (backends/cpu/runtime/CPUPlan.cpp)"] -->|dispatches op| B["CPUBackend (backends/cpu/runtime/CPUBackend.cpp)"]
    end
    subgraph "KernelProvider Interface"
        B -->|invokes| C["KernelProvider (backends/cpu/runtime/KernelProvider.h)"]
    end
    subgraph "Concrete Providers"
        C -->|Reference kernels| D["ReferenceProvider (backends/cpu/runtime/providers/reference/ReferenceProvider.cpp)"]
        C -->|Optimized primitives| E["XNNPACKProvider (backends/cpu/runtime/providers/xnnpack/XNNPACKProvider.cpp)"]
    end
```
*Figure 3: Dispatch hierarchy from execution plans to concrete CPU kernel providers.*

Sources: `backends/cpu/runtime/KernelProvider.h`, `backends/cpu/runtime/CPUBackend.cpp`, `backends/cpu/runtime/CPUPlan.cpp`, `backends/cpu/runtime/providers/reference/ReferenceProvider.cpp`, `backends/cpu/runtime/providers/xnnpack/XNNPACKProvider.cpp`

---

# Page: Other Backends

# Other Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/setup-webgpu-linux-deps.sh](.ci/scripts/setup-webgpu-linux-deps.sh)
- [.ci/scripts/test_espressif.sh](.ci/scripts/test_espressif.sh)
- [.github/workflows/_test_cortex_m_ops.yml](.github/workflows/_test_cortex_m_ops.yml)
- [.github/workflows/mlx.yml](.github/workflows/mlx.yml)
- [.github/workflows/test-backend-cortex-m.yml](.github/workflows/test-backend-cortex-m.yml)
- [.github/workflows/test-espressif.yml](.github/workflows/test-espressif.yml)
- [backends/aoti/passes/replace_view_copy_with_view.py](backends/aoti/passes/replace_view_copy_with_view.py)
- [backends/apple/coreml/compiler/coreml_preprocess.py](backends/apple/coreml/compiler/coreml_preprocess.py)
- [backends/apple/coreml/partition/coreml_partitioner.py](backends/apple/coreml/partition/coreml_partitioner.py)
- [backends/apple/coreml/runtime/delegate/ETCoreMLModelLoader.mm](backends/apple/coreml/runtime/delegate/ETCoreMLModelLoader.mm)
- [backends/apple/coreml/runtime/delegate/ETCoreMLModelManager.h](backends/apple/coreml/runtime/delegate/ETCoreMLModelManager.h)
- [backends/apple/coreml/runtime/delegate/ETCoreMLStrings.mm](backends/apple/coreml/runtime/delegate/ETCoreMLStrings.mm)
- [backends/apple/coreml/runtime/delegate/backend_delegate.h](backends/apple/coreml/runtime/delegate/backend_delegate.h)
- [backends/apple/coreml/runtime/delegate/backend_delegate.mm](backends/apple/coreml/runtime/delegate/backend_delegate.mm)
- [backends/apple/coreml/runtime/delegate/coreml_backend_delegate.mm](backends/apple/coreml/runtime/delegate/coreml_backend_delegate.mm)
- [backends/apple/coreml/runtime/delegate/model_metadata.h](backends/apple/coreml/runtime/delegate/model_metadata.h)
- [backends/apple/coreml/runtime/delegate/serde_json.mm](backends/apple/coreml/runtime/delegate/serde_json.mm)
- [backends/apple/coreml/runtime/include/coreml_backend/coreml_backend_options.h](backends/apple/coreml/runtime/include/coreml_backend/coreml_backend_options.h)
- [backends/apple/coreml/runtime/test/ETCoreMLModelManagerTests.mm](backends/apple/coreml/runtime/test/ETCoreMLModelManagerTests.mm)
- [backends/apple/coreml/runtime/test/coreml_backend_options_test.cpp](backends/apple/coreml/runtime/test/coreml_backend_options_test.cpp)
- [backends/apple/coreml/test/test_coreml_partitioner.py](backends/apple/coreml/test/test_coreml_partitioner.py)
- [backends/arm/test/misc/test_ethosu_scratch.py](backends/arm/test/misc/test_ethosu_scratch.py)
- [backends/arm/test/misc/test_external_vela_blocks.py](backends/arm/test/misc/test_external_vela_blocks.py)
- [backends/arm/test/ops/test_copy.py](backends/arm/test/ops/test_copy.py)
- [backends/cortex_m/BUCK](backends/cortex_m/BUCK)
- [backends/cortex_m/ops/BUCK](backends/cortex_m/ops/BUCK)
- [backends/cortex_m/ops/op_quantized_div.cpp](backends/cortex_m/ops/op_quantized_div.cpp)
- [backends/cortex_m/ops/targets.bzl](backends/cortex_m/ops/targets.bzl)
- [backends/cortex_m/passes/BUCK](backends/cortex_m/passes/BUCK)
- [backends/cortex_m/passes/__init__.py](backends/cortex_m/passes/__init__.py)
- [backends/cortex_m/passes/activation_fusion_pass.py](backends/cortex_m/passes/activation_fusion_pass.py)
- [backends/cortex_m/passes/aten_to_cortex_m_pass.py](backends/cortex_m/passes/aten_to_cortex_m_pass.py)
- [backends/cortex_m/passes/clamp_hardswish_pass.py](backends/cortex_m/passes/clamp_hardswish_pass.py)
- [backends/cortex_m/passes/cortex_m_pass_manager.py](backends/cortex_m/passes/cortex_m_pass_manager.py)
- [backends/cortex_m/passes/decompose_hardswish_pass.py](backends/cortex_m/passes/decompose_hardswish_pass.py)
- [backends/cortex_m/passes/decompose_mean_pass.py](backends/cortex_m/passes/decompose_mean_pass.py)
- [backends/cortex_m/passes/explicit_layout_pass.py](backends/cortex_m/passes/explicit_layout_pass.py)
- [backends/cortex_m/passes/matmul_to_bmm_pass.py](backends/cortex_m/passes/matmul_to_bmm_pass.py)
- [backends/cortex_m/passes/quantized_clamp_activation_pass.py](backends/cortex_m/passes/quantized_clamp_activation_pass.py)
- [backends/cortex_m/quantizer/pattern_checkers.py](backends/cortex_m/quantizer/pattern_checkers.py)
- [backends/cortex_m/quantizer/quantizer_support.py](backends/cortex_m/quantizer/quantizer_support.py)
- [backends/cortex_m/quantizer/targets.bzl](backends/cortex_m/quantizer/targets.bzl)
- [backends/cortex_m/test/conftest.py](backends/cortex_m/test/conftest.py)
- [backends/cortex_m/test/ops/test_activation.py](backends/cortex_m/test/ops/test_activation.py)
- [backends/cortex_m/test/ops/test_activation_quant.py](backends/cortex_m/test/ops/test_activation_quant.py)
- [backends/cortex_m/test/ops/test_add.py](backends/cortex_m/test/ops/test_add.py)
- [backends/cortex_m/test/ops/test_avg_pool2d.py](backends/cortex_m/test/ops/test_avg_pool2d.py)
- [backends/cortex_m/test/ops/test_batch_matmul.py](backends/cortex_m/test/ops/test_batch_matmul.py)
- [backends/cortex_m/test/ops/test_conv_transpose.py](backends/cortex_m/test/ops/test_conv_transpose.py)
- [backends/cortex_m/test/ops/test_div.py](backends/cortex_m/test/ops/test_div.py)
- [backends/cortex_m/test/ops/test_linear.py](backends/cortex_m/test/ops/test_linear.py)
- [backends/cortex_m/test/ops/test_lstm.py](backends/cortex_m/test/ops/test_lstm.py)
- [backends/cortex_m/test/ops/test_max_pool2d.py](backends/cortex_m/test/ops/test_max_pool2d.py)
- [backends/cortex_m/test/ops/test_maximum.py](backends/cortex_m/test/ops/test_maximum.py)
- [backends/cortex_m/test/ops/test_mean.py](backends/cortex_m/test/ops/test_mean.py)
- [backends/cortex_m/test/ops/test_minimum.py](backends/cortex_m/test/ops/test_minimum.py)
- [backends/cortex_m/test/ops/test_mul.py](backends/cortex_m/test/ops/test_mul.py)
- [backends/cortex_m/test/ops/test_softmax.py](backends/cortex_m/test/ops/test_softmax.py)
- [backends/cortex_m/test/ops/test_sub.py](backends/cortex_m/test/ops/test_sub.py)
- [backends/cortex_m/test/ops/test_transpose.py](backends/cortex_m/test/ops/test_transpose.py)
- [backends/cortex_m/test/targets.bzl](backends/cortex_m/test/targets.bzl)
- [backends/cortex_m/test/test_explicit_layout_pipeline.py](backends/cortex_m/test/test_explicit_layout_pipeline.py)
- [backends/cortex_m/test/test_pass_manager.py](backends/cortex_m/test/test_pass_manager.py)
- [backends/cortex_m/test/tester.py](backends/cortex_m/test/tester.py)
- [backends/espressif/README.md](backends/espressif/README.md)
- [backends/espressif/__init__.py](backends/espressif/__init__.py)
- [backends/espressif/espnn_preprocess.py](backends/espressif/espnn_preprocess.py)
- [backends/espressif/espnn_runtime/CMakeLists.txt](backends/espressif/espnn_runtime/CMakeLists.txt)
- [backends/espressif/espnn_runtime/Kconfig](backends/espressif/espnn_runtime/Kconfig)
- [backends/espressif/espnn_runtime/idf_component.yml](backends/espressif/espnn_runtime/idf_component.yml)
- [backends/espressif/espnn_runtime/include/espnn/espnn_backend.h](backends/espressif/espnn_runtime/include/espnn/espnn_backend.h)
- [backends/espressif/espnn_runtime/include/espnn/int8_interpreter.h](backends/espressif/espnn_runtime/include/espnn/int8_interpreter.h)
- [backends/espressif/espnn_runtime/include/espnn/xts3_graph.h](backends/espressif/espnn_runtime/include/espnn/xts3_graph.h)
- [backends/mlx/CMakeLists.txt](backends/mlx/CMakeLists.txt)
- [backends/mlx/builder/op_helpers.py](backends/mlx/builder/op_helpers.py)
- [backends/mlx/custom_ops.py](backends/mlx/custom_ops.py)
- [backends/mlx/examples/whisper/export_whisper.py](backends/mlx/examples/whisper/export_whisper.py)
- [backends/mlx/llm/switch.py](backends/mlx/llm/switch.py)
- [backends/mlx/ops.py](backends/mlx/ops.py)
- [backends/mlx/patterns.py](backends/mlx/patterns.py)
- [backends/mlx/runtime/MLXBackend.cpp](backends/mlx/runtime/MLXBackend.cpp)
- [backends/mlx/runtime/MLXBatchedCache.h](backends/mlx/runtime/MLXBatchedCache.h)
- [backends/mlx/runtime/MLXCache.h](backends/mlx/runtime/MLXCache.h)
- [backends/mlx/runtime/MLXCellCache.h](backends/mlx/runtime/MLXCellCache.h)
- [backends/mlx/runtime/MLXInterpreter.h](backends/mlx/runtime/MLXInterpreter.h)
- [backends/mlx/runtime/MLXSequenceCache.h](backends/mlx/runtime/MLXSequenceCache.h)
- [backends/mlx/serialization/generate.py](backends/mlx/serialization/generate.py)
- [backends/mlx/serialization/schema.fbs](backends/mlx/serialization/schema.fbs)
- [backends/mlx/test/CMakeLists.txt](backends/mlx/test/CMakeLists.txt)
- [backends/mlx/test/mlx_batch_control_test.cpp](backends/mlx/test/mlx_batch_control_test.cpp)
- [backends/mlx/test/mlx_sequence_control_test.cpp](backends/mlx/test/mlx_sequence_control_test.cpp)
- [backends/mlx/test/test_ops.py](backends/mlx/test/test_ops.py)
- [backends/nxp/README.md](backends/nxp/README.md)
- [backends/nxp/backend/custom_delegation_options.py](backends/nxp/backend/custom_delegation_options.py)
- [backends/nxp/backend/ir/conversion_context.py](backends/nxp/backend/ir/conversion_context.py)
- [backends/nxp/backend/ir/converter/builder/aten_model_builder_director.py](backends/nxp/backend/ir/converter/builder/aten_model_builder_director.py)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/cat_converter.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/cat_converter.py)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/clone_converter.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/clone_converter.py)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/constant_pad_nd_converter.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/constant_pad_nd_converter.py)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/convolution_converter.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/convolution_converter.py)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/qdq_dequantize_converter.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/qdq_dequantize_converter.py)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/softmax_converter.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/softmax_converter.py)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/view_copy_converter.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/view_copy_converter.py)
- [backends/nxp/backend/ir/converter/node_converters/shared/conv_utils.py](backends/nxp/backend/ir/converter/node_converters/shared/conv_utils.py)
- [backends/nxp/nxp_backend.py](backends/nxp/nxp_backend.py)
- [backends/nxp/requirements-eiq.txt](backends/nxp/requirements-eiq.txt)
- [backends/nxp/run_unittests.sh](backends/nxp/run_unittests.sh)
- [backends/nxp/tests/executorch_pipeline.py](backends/nxp/tests/executorch_pipeline.py)
- [backends/nxp/tests/executors.py](backends/nxp/tests/executors.py)
- [backends/nxp/tests/generic_tests/test_context_sensitive_delegation.py](backends/nxp/tests/generic_tests/test_context_sensitive_delegation.py)
- [backends/nxp/tests/generic_tests/test_neutron_compiler_manager.py](backends/nxp/tests/generic_tests/test_neutron_compiler_manager.py)
- [backends/nxp/tests/ir/converter/node_converter/test_cat_converter.py](backends/nxp/tests/ir/converter/node_converter/test_cat_converter.py)
- [backends/nxp/tests/ir/converter/node_converter/test_clone_converter.py](backends/nxp/tests/ir/converter/node_converter/test_clone_converter.py)
- [backends/nxp/tests/ir/converter/node_converter/test_constant_pad_nd_converter.py](backends/nxp/tests/ir/converter/node_converter/test_constant_pad_nd_converter.py)
- [backends/nxp/tests/ir/converter/node_converter/test_conv_converter.py](backends/nxp/tests/ir/converter/node_converter/test_conv_converter.py)
- [backends/nxp/tests/ir/converter/node_converter/test_softmax_converter.py](backends/nxp/tests/ir/converter/node_converter/test_softmax_converter.py)
- [backends/nxp/tests/ir/converter/node_converter/test_view_copy_converter.py](backends/nxp/tests/ir/converter/node_converter/test_view_copy_converter.py)
- [backends/test/suite/flows/cortex_m.py](backends/test/suite/flows/cortex_m.py)
- [backends/test/suite/flows/webgpu.py](backends/test/suite/flows/webgpu.py)
- [backends/transforms/remove_unused_constants_pass.py](backends/transforms/remove_unused_constants_pass.py)
- [backends/transforms/test/test_remove_unused_constants_pass.py](backends/transforms/test/test_remove_unused_constants_pass.py)
- [backends/webgpu/CMakeLists.txt](backends/webgpu/CMakeLists.txt)
- [backends/webgpu/__init__.py](backends/webgpu/__init__.py)
- [backends/webgpu/partitioner/partitioner.py](backends/webgpu/partitioner/partitioner.py)
- [backends/webgpu/runtime/WebGPUBackend.cpp](backends/webgpu/runtime/WebGPUBackend.cpp)
- [backends/webgpu/runtime/WebGPUCompat.h](backends/webgpu/runtime/WebGPUCompat.h)
- [backends/webgpu/runtime/WebGPUDevice.cpp](backends/webgpu/runtime/WebGPUDevice.cpp)
- [backends/webgpu/runtime/WebGPUDevice.h](backends/webgpu/runtime/WebGPUDevice.h)
- [backends/webgpu/runtime/WebGPUGraph.cpp](backends/webgpu/runtime/WebGPUGraph.cpp)
- [backends/webgpu/runtime/WebGPUGraph.h](backends/webgpu/runtime/WebGPUGraph.h)
- [backends/webgpu/runtime/WebGPUQueryPool.cpp](backends/webgpu/runtime/WebGPUQueryPool.cpp)
- [backends/webgpu/runtime/WebGPUQueryPool.h](backends/webgpu/runtime/WebGPUQueryPool.h)
- [backends/webgpu/runtime/ops/arange/Arange.cpp](backends/webgpu/runtime/ops/arange/Arange.cpp)
- [backends/webgpu/runtime/ops/arange/arange.wgsl](backends/webgpu/runtime/ops/arange/arange.wgsl)
- [backends/webgpu/runtime/ops/arange/arange_int.wgsl](backends/webgpu/runtime/ops/arange/arange_int.wgsl)
- [backends/webgpu/runtime/ops/arange/arange_int_wgsl.h](backends/webgpu/runtime/ops/arange/arange_int_wgsl.h)
- [backends/webgpu/runtime/ops/arange/arange_wgsl.h](backends/webgpu/runtime/ops/arange/arange_wgsl.h)
- [backends/webgpu/runtime/ops/select_as_symint/SelectAsSymint.cpp](backends/webgpu/runtime/ops/select_as_symint/SelectAsSymint.cpp)
- [backends/webgpu/runtime/ops/to_copy/ToCopy.cpp](backends/webgpu/runtime/ops/to_copy/ToCopy.cpp)
- [backends/webgpu/scripts/test_webgpu_native_ci.sh](backends/webgpu/scripts/test_webgpu_native_ci.sh)
- [backends/webgpu/test/native/test_compute_dispatch.cpp](backends/webgpu/test/native/test_compute_dispatch.cpp)
- [backends/webgpu/test/ops/test_arange.py](backends/webgpu/test/ops/test_arange.py)
- [backends/webgpu/test/test_build_webgpu.sh](backends/webgpu/test/test_build_webgpu.sh)
- [backends/webgpu/test/test_webgpu_native.cpp](backends/webgpu/test/test_webgpu_native.cpp)
- [backends/webgpu/test/test_webgpu_partitioner.py](backends/webgpu/test/test_webgpu_partitioner.py)
- [backends/webgpu/test/tester.py](backends/webgpu/test/tester.py)
- [docs/source/_static/img/nxp/example_fully_delegated_model.png](docs/source/_static/img/nxp/example_fully_delegated_model.png)
- [docs/source/backends/nxp/nxp-dim-order.md](docs/source/backends/nxp/nxp-dim-order.md)
- [docs/source/backends/nxp/nxp-overview.md](docs/source/backends/nxp/nxp-overview.md)
- [docs/source/backends/nxp/nxp-partitioner.rst](docs/source/backends/nxp/nxp-partitioner.rst)
- [docs/source/backends/nxp/nxp-quantization.md](docs/source/backends/nxp/nxp-quantization.md)
- [docs/source/backends/nxp/tutorials/nxp-basic-tutorial.md](docs/source/backends/nxp/tutorials/nxp-basic-tutorial.md)
- [docs/source/quantization-overview.md](docs/source/quantization-overview.md)
- [examples/apple/coreml/llama/BUCK](examples/apple/coreml/llama/BUCK)
- [examples/apple/coreml/scripts/BUCK](examples/apple/coreml/scripts/BUCK)
- [examples/apple/coreml/scripts/coreml_compute_plan.py](examples/apple/coreml/scripts/coreml_compute_plan.py)
- [examples/apple/coreml/scripts/extract_coreml_models.py](examples/apple/coreml/scripts/extract_coreml_models.py)
- [examples/apple/coreml/scripts/test_coreml_compute_plan.py](examples/apple/coreml/scripts/test_coreml_compute_plan.py)
- [examples/espressif/README.md](examples/espressif/README.md)
- [examples/espressif/build.sh](examples/espressif/build.sh)
- [examples/espressif/camera_stream/main/CMakeLists.txt](examples/espressif/camera_stream/main/CMakeLists.txt)
- [examples/espressif/executor_runner/CMakeLists.txt](examples/espressif/executor_runner/CMakeLists.txt)
- [examples/espressif/executor_runner/esp_executor_runner.cpp](examples/espressif/executor_runner/esp_executor_runner.cpp)
- [examples/espressif/executor_runner/esp_executor_runner.h](examples/espressif/executor_runner/esp_executor_runner.h)
- [examples/espressif/executor_runner/esp_perf_monitor.cpp](examples/espressif/executor_runner/esp_perf_monitor.cpp)
- [examples/espressif/executor_runner/esp_perf_monitor.h](examples/espressif/executor_runner/esp_perf_monitor.h)
- [examples/espressif/export_smoke_model.py](examples/espressif/export_smoke_model.py)
- [examples/espressif/platform/esp_pal.cpp](examples/espressif/platform/esp_pal.cpp)
- [examples/espressif/setup.sh](examples/espressif/setup.sh)
- [examples/espressif/test_emulator.py](examples/espressif/test_emulator.py)
- [examples/models/qwen3_5_moe/mlx_source_transformations.py](examples/models/qwen3_5_moe/mlx_source_transformations.py)
- [examples/nxp/README.md](examples/nxp/README.md)
- [examples/nxp/aot_neutron_compile.py](examples/nxp/aot_neutron_compile.py)
- [examples/nxp/run_aot_example.sh](examples/nxp/run_aot_example.sh)
- [examples/nxp/setup.sh](examples/nxp/setup.sh)
- [examples/qualcomm/scripts/export_example.py](examples/qualcomm/scripts/export_example.py)
- [exir/tests/test_delegate.py](exir/tests/test_delegate.py)
- [extension/llm/cache/CMakeLists.txt](extension/llm/cache/CMakeLists.txt)
- [extension/llm/cache/cache.h](extension/llm/cache/cache.h)
- [extension/llm/cache/cache_registry.cpp](extension/llm/cache/cache_registry.cpp)
- [extension/llm/cache/cache_registry.h](extension/llm/cache/cache_registry.h)
- [extension/llm/cache/cell_cache.cpp](extension/llm/cache/cell_cache.cpp)
- [extension/llm/cache/cell_cache.h](extension/llm/cache/cell_cache.h)
- [extension/llm/cache/sequence_cache.h](extension/llm/cache/sequence_cache.h)
- [extension/llm/cache/test/cache_test.cpp](extension/llm/cache/test/cache_test.cpp)

</details>



## Purpose and Scope

This page documents the backend delegation systems not covered in the primary backend pages. For detailed information about the major backends, see:
- Vulkan GPU Backend: [5.2]()
- Qualcomm QNN Backend: [5.3]()
- ARM TOSA and Ethos-U Backend: [5.4]()
- Cadence DSP Backend: [5.5]()

This section covers:
- **Apple backends**: CoreML and MPS for Apple Neural Engine and Metal Performance Shaders, and MLX for unified memory architectures.
- **XNNPACK**: CPU optimization backend for mobile and embedded devices.
- **AOTI backends**: CUDA and Metal backends using AOT Inductor (AOTI).
- **Embedded & IoT backends**: Espressif ESP32/ESP32-S3 runners, Cortex-M CMSIS-NN backend, NXP Neutron NPU, MediaTek Neuron, OpenVINO, Samsung ENN, and WebGPU.

All backends follow the common delegation architecture described in [5.1](), with backend-specific schemas, preprocessing steps, and runtime components.

Sources: [docs/source/backends/nxp/nxp-overview.md:1-54](), [examples/espressif/executor_runner/esp_executor_runner.cpp:1-52]()

---

## Backend Build Configuration Overview

The ExecuTorch build system provides CMake options to enable each backend independently. The configuration follows a consistent pattern across all backends.

```mermaid
graph TB
    subgraph "CMake Build Options"
        CoreML["EXECUTORCH_BUILD_COREML"]
        MPS["EXECUTORCH_BUILD_MPS"]
        XNNPACK["EXECUTORCH_BUILD_XNNPACK"]
        Neuron["EXECUTORCH_BUILD_NEURON"]
        OpenVINO["EXECUTORCH_BUILD_OPENVINO"]
        ENN["EXECUTORCH_BUILD_ENN"]
        NXP["EXECUTORCH_BUILD_NXP_NEUTRON"]
        CortexM["EXECUTORCH_BUILD_CORTEX_M"]
        CUDA["EXECUTORCH_BUILD_CUDA"]
        Metal["EXECUTORCH_BUILD_METAL"]
        WebGPU["EXECUTORCH_BUILD_WEBGPU"]
    end
    
    subgraph "Backend Subdirectories"
        CoreMLDir["backends/apple/coreml/"]
        MPSDir["backends/apple/mps/"]
        XNNPACKDir["backends/xnnpack/"]
        NeuronDir["backends/mediatek/"]
        OpenVINODir["backends/openvino/"]
        ENNDir["backends/samsung/"]
        NXPDir["backends/nxp/"]
        CortexMDir["backends/cortex_m/"]
        CUDADir["backends/cuda/"]
        MetalDir["backends/apple/metal/"]
        WebGPUDir["backends/webgpu/"]
    end
    
    subgraph "Backend Targets"
        CoreMLTarget["coremldelegate"]
        MPSTarget["mpsdelegate"]
        XNNPACKTarget["xnnpack_backend"]
        NeuronTarget["neuron_backend"]
        OpenVINOTarget["openvino_backend"]
        ENNTarget["enn_backend"]
        NXPTarget["executorch_delegate_neutron"]
        CUDATarget["aoti_cuda_backend"]
        MetalTarget["metal_backend"]
        WebGPUTarget["webgpu_backend"]
    end
    
    CoreML --> CoreMLDir --> CoreMLTarget
    MPS --> MPSDir --> MPSTarget
    XNNPACK --> XNNPACKDir --> XNNPACKTarget
    Neuron --> NeuronDir --> NeuronTarget
    OpenVINO --> OpenVINODir --> OpenVINOTarget
    ENN --> ENNDir --> ENNTarget
    NXP --> NXPDir --> NXPTarget
    CortexM --> CortexMDir
    CUDA --> CUDADir --> CUDATarget
    Metal --> MetalDir --> MetalTarget
    WebGPU --> WebGPUDir --> WebGPUTarget
```

Sources: [backends/cuda/CMakeLists.txt:1-10](), [backends/cortex_m/CMakeLists.txt:1-15](), [backends/webgpu/CMakeLists.txt:1-15]()

---

## Apple CoreML, Metal, and MLX Backends

The Apple backends target the Neural Engine (ANE), Metal GPU acceleration, and unified memory architectures.

### CoreML Backend
The CoreML delegation process involves partitioning subgraphs that can be handled by the Core ML framework. The `CoreMLPartitioner` identifies compatible operators and encapsulates them into a delegate blob.

```mermaid
graph LR
    subgraph "CoreML Export Flow"
        EP["ExportedProgram"] --> Pre["coreml_preprocess.py"]
        Pre --> Part["CoreMLPartitioner"]
        Part --> Lower["to_edge_transform_and_lower"]
        Lower --> PTE[".pte file"]
    end
    subgraph "Runtime"
        PTE --> Manager["ETCoreMLModelManager"]
        Manager --> CoreMLFW["Core ML Framework"]
    end
```

### MLX Backend Architecture and Operator Handlers
The MLX backend (`backends/mlx/`) provides compilation and execution on Apple silicon via the MLX C++ framework. 
- **Op Handlers**: Converted ATen/custom operators register with `MLXOpRegistry` [backends/mlx/ops.py:9-35]() and map to graph nodes such as `AddNode`, `AddmmNode`, `ConvolutionNode`, `RopeNode`, and `SdpaNode` [backends/mlx/ops.py:41-166]().
- **Interpreter**: `MLXInterpreter.h` executes runtime graph nodes using MLX primitives, handling shape inference via `infer_shape_with_minus_one()`, axis normalization via `normalize_axis()`, and custom activation implementations like `gelu_tanh_impl()` and `gelu_none_impl()` [backends/mlx/runtime/MLXInterpreter.h:44-136]().
- **Re-inplace & Passes**: The `MLXReinplacePass` converts elementwise chains into in-place operations (`add_`, `sigmoid_`, `relu_`, `mul_`, `clamp_`, `exp_`, `gelu_`, `sub_`) to run within rolling buffers [backends/mlx/test/test_ops.py:117-171]().

Sources: [backends/apple/coreml/partition/coreml_partitioner.py:1-50](), [backends/apple/coreml/compiler/coreml_preprocess.py:1-40](), [backends/mlx/ops.py:9-166](), [backends/mlx/runtime/MLXInterpreter.h:44-136](), [backends/mlx/test/test_ops.py:117-171]()

---

## XNNPACK CPU Backend

XNNPACK provides optimized kernels for CPU execution across mobile platforms, integrated via the `XNNPACKBackend` [backends/xnnpack/runtime/XNNPACKBackend.cpp:1-20]().

### Implementation Detail: `XNNCompiler`
The `XNNCompiler` lowers serialized XNNPACK graphs (defined in FlatBuffers) into an `xnn_subgraph_t`.

Key functions:
- `getDataType()`: Converts `fb_xnnpack::XNNDatatype` to `xnn_datatype` [backends/xnnpack/runtime/XNNCompiler.cpp:103-136]().
- `getConstantDataPtr()`: Resolves constant data from FlatBuffer payloads or `NamedDataMap` [backends/xnnpack/runtime/XNNCompiler.cpp:178-215]().
- `convertF32TensorToBF16()`: Utility for floating-point conversion during compilation [backends/xnnpack/runtime/XNNCompiler.cpp:71-83]().

### XNNPACK Partitioner Configuration
The `XNNPartitionerConfig` system determines node compatibility:
- `GenericNodePartitionerConfig`: Handles constraints and quantization patterns like `dq -> node -> q` [backends/xnnpack/partition/config/generic_node_configs.py:34-92]().
- `AddConfig`: Specifically checks for `alpha == 1.0` constraints [backends/xnnpack/partition/config/generic_node_configs.py:135-144]().
- `AvgPoolingConfig`: Validates `ceil_mode`, `count_include_pad`, and `divisor_override` [backends/xnnpack/partition/config/generic_node_configs.py:164-203]().

Sources: [backends/xnnpack/runtime/XNNCompiler.cpp:22-215](), [backends/xnnpack/partition/config/generic_node_configs.py:34-203](), [backends/xnnpack/partition/config/__init__.py:76-131]()

---

## NXP Neutron Backend

The NXP Neutron backend targets NPUs on NXP i.MX platforms (such as `imxrt700`) using the eIQ Neutron SDK [docs/source/backends/nxp/nxp-overview.md:1-22]().

### Pipeline Integration & Quantization
- **Quantizer**: `NeutronQuantizer` manages quantization schemes and calibration routines via `calibrate_and_quantize` [backends/nxp/tests/executorch_pipeline.py:39-40]().
- **Pipeline Execution**: The `to_quantized_edge_program` function coordinates export, calibration, TorchAO conversion (`prepare_qat_pt2e`, `convert_pt2e`), and edge lowering with `NeutronEdgePassManager` [backends/nxp/tests/executorch_pipeline.py:178-193](), [examples/nxp/aot_neutron_compile.py:66-70]().
- **Kernel Selection**: Multi-file kernel selection outputs are merged via `eiq_neutron_sdk.merge_kernel_selection_files()` to generate firmware support code [backends/nxp/tests/executorch_pipeline.py:62-76]().

Sources: [docs/source/backends/nxp/nxp-overview.md:1-37](), [backends/nxp/tests/executorch_pipeline.py:39-193](), [examples/nxp/aot_neutron_compile.py:66-70]()

---

## ARM Cortex-M and CMSIS-NN Backend

The Cortex-M backend (`backends/cortex_m/`) enables accelerated quantized inference on microcontrollers via CMSIS-NN kernels.

### Pass Management & Lowering Architecture
- **`CortexMPassManager`**: Executes a sequence of compiler passes including `RemoveGetItemPass`, `ReplaceScalarWithTensorArgPass`, `FoldAndAnnotateQParamsPass`, `ActivationFusionPass`, `QuantizedClampActivationPass`, `DecomposeHardswishPass`, `AtenToCortexMPass`, and `ReplaceQuantNodesPass` [backends/cortex_m/passes/cortex_m_pass_manager.py:143-160]().
- **Quantized Dype Preservation**: `_PreserveQuantizedDtype` and `_preserving_quantized_dtype()` wrap export passes to prevent ATen fake tensor propagation from converting int8/int16 types back to float during intermediate retracing [backends/cortex_m/passes/cortex_m_pass_manager.py:95-116]().
- **Dialect Lowering**: `AtenToCortexMPass` maps supported quantized patterns to CMSIS-NN primitives and restores max pool with indices fallbacks where necessary [backends/cortex_m/passes/aten_to_cortex_m_pass.py:51-81]().

Sources: [backends/cortex_m/passes/cortex_m_pass_manager.py:68-160](), [backends/cortex_m/passes/aten_to_cortex_m_pass.py:51-160]()

---

## CUDA and AOTI Backends

The `CudaBackend` [backends/cuda/cuda_backend.py:113-118]() leverages AOT Inductor (AOTI) to generate optimized CUDA kernels with `libtorch-free` execution.

### Memory Management and Shims
To manage GPU memory efficiently during compilation, especially for large models like Qwen3.5-MoE, the backend uses `_compile_time_cpu_clones`. This forces Inductor's mutated-buffer clones onto CPU to avoid exceeding GPU memory limits during the build phase [backends/cuda/cuda_backend.py:62-107]().

### Runtime and Environment
- `_find_ptxas_for_version`: Locates the appropriate `ptxas` binary for kernel compilation [backends/cuda/cuda_backend.py:125-173]().
- `_setup_cuda_environment_for_fatbin`: Configures environment variables for portable fatbin kernel generation [backends/cuda/cuda_backend.py:176-180]().

Sources: [backends/cuda/cuda_backend.py:35-180](), [backends/aoti/aoti_backend.py:1-20]()

---

## Espressif ESP32 and Microcontroller Backends

The Espressif backend runner (`examples/espressif/executor_runner/esp_executor_runner.cpp`) provides on-device execution for ESP32 and ESP32-S3 chips.

### Memory Architecture and Configuration
- **Memory Pools**: Allocates method memory and scratch memory pools (`ET_ESP_METHOD_ALLOCATOR_POOL_SIZE`, `ET_ESP_SCRATCH_TEMP_ALLOCATOR_POOL_SIZE`), with automatic external PSRAM placement via `EXT_RAM_BSS_ATTR` when `CONFIG_SPIRAM` is enabled [examples/espressif/executor_runner/esp_executor_runner.cpp:155-185]().
- **Model Loading**: Supports compiled-in model byte arrays (`model_pte.h`) or filesystem loading via SPIFFS/LittleFS/SD card when `FILESYSTEM_LOAD` is defined [examples/espressif/executor_runner/esp_executor_runner.cpp:48-52]().
- **DevTools**: Integrates `ET_BUNDLE_IO` for bundled input/output verification and `ET_EVENT_TRACER_ENABLED` for profiling via ETDump [examples/espressif/executor_runner/esp_executor_runner.cpp:22-40]().

Sources: [examples/espressif/executor_runner/esp_executor_runner.cpp:1-185]()

---

## WebGPU, OpenVINO, MediaTek NPU, and Samsung ENN Backends

Additional hardware targets integrate through specific delegates and runtime builders:
- **WebGPU Backend**: Implements graph lowering and shader dispatch (`WebGPUGraph.cpp`, `WebGPUGraph.h`) to execute models within web browsers and standalone WebGPU environments.
- **OpenVINO Backend**: Lowers ExecuTorch graphs to Intel OpenVINO runtime representations for CPU, GPU, and NPU execution.
- **MediaTek Neuron Backend**: Interfaces with MediaTek APUs using `neuron_backend` targets and compilation specs.
- **Samsung ENN Backend**: Delegates tensor subgraphs to Samsung Exynos Neural Network (ENN) runtimes on mobile SoCs.

Sources: [backends/webgpu/runtime/WebGPUGraph.cpp:1-20](), [backends/webgpu/runtime/WebGPUGraph.h:1-20]()

---

## Backend Delegation Architecture & Code Entities

Backends interface with ExecuTorch via standardized partitioners, compiler registries, and runtime execution bindings.

```mermaid
graph TB
    subgraph "Natural Language Space"
        MLXSys["Apple MLX Backend"]
        CortexMSys["ARM Cortex-M CMSIS-NN"]
        NXPSys["NXP Neutron NPU"]
    end

    subgraph "Code Entity Space"
        MLXOpReg["executorch.backends.mlx.builder.op_registry:REGISTRY"]
        MLXInterp["executorch::backends::mlx::ops::infer_shape_with_minus_one"]
        CortexPass["executorch.backends.cortex_m.passes.cortex_m_pass_manager:CortexMPassManager"]
        CortexPassCls["executorch.backends.cortex_m.passes.aten_to_cortex_m_pass:AtenToCortexMPass"]
        NXPPart["executorch.backends.nxp.neutron_partitioner:NeutronPartitioner"]
        NXPPipeline["executorch.backends.nxp.tests.executorch_pipeline:to_quantized_edge_program"]
    end

    MLXSys --> MLXOpReg
    MLXSys --> MLXInterp
    CortexMSys --> CortexPass
    CortexMSys --> CortexPassCls
    NXPSys --> NXPPart
    NXPSys --> NXPPipeline
```

Sources: [backends/mlx/builder/op_registry.py:1-30](), [backends/mlx/runtime/MLXInterpreter.h:64-107](), [backends/cortex_m/passes/cortex_m_pass_manager.py:143-160](), [backends/cortex_m/passes/aten_to_cortex_m_pass.py:51-81](), [backends/nxp/neutron_partitioner.py:1-30](), [backends/nxp/tests/executorch_pipeline.py:178-193]()

---

## Backend Runtime Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        ESPRun["Espressif ESP32 Runner"]
        XNNRun["XNNPACK CPU Backend"]
        AppleCoreML["Apple CoreML Backend"]
    end

    subgraph "Code Entity Space"
        ESPRunnerCPP["examples/espressif/executor_runner/esp_executor_runner.cpp"]
        XNNCompilerCPP["executorch::backends::xnnpack::XNNCompiler"]
        CoreMLPreproc["executorch.backends.apple.coreml.compiler.coreml_preprocess"]
    end

    ESPRun --> ESPRunnerCPP
    XNNRun --> XNNCompilerCPP
    AppleCoreML --> CoreMLPreproc
```

Sources: [examples/espressif/executor_runner/esp_executor_runner.cpp:1-50](), [backends/xnnpack/runtime/XNNCompiler.cpp:22-50](), [backends/apple/coreml/compiler/coreml_preprocess.py:1-30]()

---

# Page: Model Export and LLM Support

# Model Export and LLM Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/test_llama_torchao_lowbit.sh](.ci/scripts/test_llama_torchao_lowbit.sh)
- [.ci/scripts/test_llava.sh](.ci/scripts/test_llava.sh)
- [backends/example/example_backend_delegate_passes/merge_to_dim_pass.py](backends/example/example_backend_delegate_passes/merge_to_dim_pass.py)
- [backends/xnnpack/partition/xnnpack_partitioner.py](backends/xnnpack/partition/xnnpack_partitioner.py)
- [examples/models/llama/CMakeLists.txt](examples/models/llama/CMakeLists.txt)
- [examples/models/llama/README.md](examples/models/llama/README.md)
- [examples/models/llama/export_llama_lib.py](examples/models/llama/export_llama_lib.py)
- [examples/models/llama/model.py](examples/models/llama/model.py)
- [examples/models/llama/source_transformation/apply_spin_quant_r1_r2.py](examples/models/llama/source_transformation/apply_spin_quant_r1_r2.py)
- [examples/models/llama/source_transformation/lora.py](examples/models/llama/source_transformation/lora.py)
- [examples/models/llama/source_transformation/pre_quantization.py](examples/models/llama/source_transformation/pre_quantization.py)
- [examples/models/llama/source_transformation/quantize.py](examples/models/llama/source_transformation/quantize.py)
- [examples/models/llama/tests/test_export_llama_lib.py](examples/models/llama/tests/test_export_llama_lib.py)
- [examples/models/llava/CMakeLists.txt](examples/models/llava/CMakeLists.txt)
- [examples/models/llava/README.md](examples/models/llava/README.md)
- [examples/models/llava/export_llava.py](examples/models/llava/export_llava.py)
- [examples/models/llava/main.cpp](examples/models/llava/main.cpp)
- [examples/models/llava/model.py](examples/models/llava/model.py)
- [examples/models/llava/targets.bzl](examples/models/llava/targets.bzl)
- [examples/models/qwen3/config/qwen3_multimethod.yaml](examples/models/qwen3/config/qwen3_multimethod.yaml)
- [examples/models/spark_x2_5/README.md](examples/models/spark_x2_5/README.md)
- [examples/models/spark_x2_5/config/spark_x2_6_1_7b_config.json](examples/models/spark_x2_5/config/spark_x2_6_1_7b_config.json)
- [examples/models/spark_x2_5/config/spark_x2_6_4b_config.json](examples/models/spark_x2_5/config/spark_x2_6_4b_config.json)
- [examples/models/spark_x2_5/test_spark_x2_5.py](examples/models/spark_x2_5/test_spark_x2_5.py)
- [exir/control_flow.py](exir/control_flow.py)
- [extension/export_util/utils.py](extension/export_util/utils.py)
- [extension/llm/export/builder.py](extension/llm/export/builder.py)
- [extension/llm/export/config/llm_config.py](extension/llm/export/config/llm_config.py)
- [extension/llm/export/partitioner_lib.py](extension/llm/export/partitioner_lib.py)
- [extension/llm/export/quantizer_lib.py](extension/llm/export/quantizer_lib.py)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This page provides a high-level overview of model-specific export utilities in ExecuTorch, with a primary focus on Large Language Models (LLMs) such as LLaMA, Phi-4, Qwen, and Gemma, as well as multimodal and audio/speech models. It covers the configuration management, quantization integration, source transformations, and backend delegation flows used to prepare models for on-device execution.

For detailed technical deep-dives, see the following child pages:
- [LLaMA Model Export](#6.1) — Detailed architecture of `llama_transformer.py`, GGUF conversion, and optimization techniques like SpinQuant and LoRA.
- [LLM Runner Framework](#6.2) — The C++ runtime framework for text and multimodal LLM inference (`TextLLMRunner`, `MultimodalRunner`, etc.).
- [Custom Operators and Extensions](#6.3) — Implementation of LLM-specific custom ops like SDPA with KV cache and quantized MoE ops.
- [Multimodal and Audio Models](#6.4) — Exporting LLaVA, SmolVLM, Parakeet, and Whisper models.

## Overview of LLM Export Architecture

The LLM export process transforms standard PyTorch models (from `torch.nn.Module` or Hugging Face checkpoints) into optimized `.pte` files. This involves source transformations, quantization, and backend-specific partitioning managed centrally via the `LLMEdgeManager` class [extension/llm/export/builder.py:74-137]().

### Model to Code Mapping
The following diagram bridges natural language concepts of model components to their concrete code entities in the repository.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ModelArch["TransformerArchitecture"]
        ExportConfig["ModelConfiguration"]
        QuantMethod["QuantizationAndSpinQuant"]
    end

    subgraph "CodeEntitySpace"
        Transformer["llama_transformer.py"]
        Args["model_args.py"]
        LlmConfig["LlmConfig (llm_config.py)"]
        EdgeManager["LLMEdgeManager (builder.py)"]
        QuantTrans["get_quant_weight_transform (quantize.py)"]
    end

    ModelArch --> Transformer
    ModelArch --> Args
    ExportConfig --> LlmConfig
    LlmConfig --> EdgeManager
    QuantMethod --> QuantTrans
    QuantTrans --> EdgeManager
```
Sources: [extension/llm/export/builder.py:74-137](), [examples/models/llama/export_llama_lib.py:62-86](), [examples/models/llama/model.py:114-128]()

## LLM Configuration and Management

ExecuTorch uses a structured configuration system to manage the complexity of LLM exports.

### LlmConfig System
The `LlmConfig` class in `extension/llm/export/config/llm_config.py` centralizes all parameters needed for export, including:
- **BaseConfig**: Model class (e.g., `llama3`, `phi_4_mini`, `qwen2_5`), checkpoint paths, and tokenizer metadata [extension/llm/export/config/llm_config.py:101-139]().
- **ModelConfig**: Runtime optimizations like `use_kv_cache`, `enable_dynamic_shape`, and `use_sdpa_with_kv_cache` [extension/llm/export/config/llm_config.py:159-188]().
- **QuantizationConfig**: Modes such as `8da4w` (8-bit dynamic activation, 4-bit weight) or `xnnpack_dynamic` [extension/llm/export/config/llm_config.py:228-255]().

### LLMEdgeManager
The `LLMEdgeManager` class acts as the primary orchestrator for the export pipeline. It facilitates:
- **DType Conversion**: Casting models to `fp32`, `fp16`, or `bf16` [extension/llm/export/builder.py:163-181]().
- **Source Transformations**: Applying architectural changes like replacing standard attention with custom SDPA ops [extension/llm/export/builder.py:183-195]().
- **PT2E Quantization**: Applying `torchao`-based quantization passes via `pt2e_quantize()` [extension/llm/export/builder.py:222-234]().

Sources: [extension/llm/export/config/llm_config.py:1-255](), [extension/llm/export/builder.py:74-250]()

## Supported Model Architectures and Modalities

The framework supports a wide range of transformer-based models and non-text modalities through unified factory methods and specialized builders. For details on specific model implementations, refer to the child pages:
- **LLaMA & Variants**: Covered in detail in [LLaMA Model Export](#6.1), including `llama_transformer.py`, static attention for CoreML, and KV cache variants.
- **Multimodal Models**: Exporting models like LLaVA, SmolVLM, and Gemma via multi-component managers (image encoder + text decoder). See [Multimodal and Audio Models](#6.4).
- **Audio and Speech Models**: Real-time ASR and speech processing (Whisper, Parakeet TDT, Sortformer). See [Multimodal and Audio Models](#6.4).

The `EXECUTORCH_DEFINED_MODELS` list identifies models leveraging the core transformer architecture, including various Qwen, Phi, SmolLM, and LiquidAI (LFM) variants [examples/models/llama/export_llama_lib.py:101-129]().

Sources: [examples/models/llama/export_llama_lib.py:101-137](), [examples/models/llava/export_llava.py:72-177]()

## Backend Delegation and Partitioning

To achieve high performance on mobile and edge devices, LLM graphs are partitioned into backend-specific subgraphs using specialized partitioners.

```mermaid
graph LR
    subgraph "GraphDialects"
        Edge["EdgeDialect"]
    end

    subgraph "Partitioners (partitioner_lib.py)"
        XNN["XnnpackDynamicallyQuantizedPartitioner"]
        QNN["get_qnn_partitioner"]
        CoreML["get_coreml_partitioner"]
        Vulkan["get_vulkan_partitioner"]
    end

    subgraph "RuntimeLibraries"
        XNN_Lib["xnnpack_backend"]
        QNN_Lib["qnn_executorch_backend"]
        CoreML_Lib["coremldelegate"]
        Vulkan_Lib["vulkan_backend"]
    end

    Edge --> XNN
    Edge --> QNN
    Edge --> CoreML
    Edge --> Vulkan

    XNN --> XNN_Lib
    QNN --> QNN_Lib
    CoreML --> CoreML_Lib
    Vulkan --> Vulkan_Lib
```
Sources: [extension/llm/export/partitioner_lib.py:11-105](), [examples/models/llama/CMakeLists.txt:162-211]()

ExecuTorch provides a library of partitioners tailored for LLM workloads:
- **XNNPACK**: Supports dynamic quantization for linear layers and KleidiAI acceleration [extension/llm/export/partitioner_lib.py:11-32]().
- **Apple CoreML / MPS**: Optimizes for iOS Neural Engine and GPU targets [extension/llm/export/partitioner_lib.py:52-69](), [extension/llm/export/partitioner_lib.py:85-105]().
- **Qualcomm QNN**: Targets Snapdragon HTP/DSP execution [extension/llm/export/partitioner_lib.py:178-185]().
- **Vulkan**: Provides cross-platform GPU acceleration [extension/llm/export/partitioner_lib.py:35-49]().

Sources: [extension/llm/export/partitioner_lib.py:11-185](), [examples/models/llama/CMakeLists.txt:147-205]()

## Quantization and Custom Operators

LLMs require specialized quantization and operator fusion to fit within memory constraints and maximize throughput.

### Specialized Quantization
ExecuTorch integrates closely with `torchao` to support advanced quantization modes:
- **8da4w**: 8-bit dynamic activation and 4-bit groupwise weight quantization, commonly paired with XNNPACK [examples/models/llama/README.md:46-47]().
- **SpinQuant**: Optimizes weights to reduce outlier saliency, improving accuracy under 4-bit quantization without retraining [examples/models/llama/README.md:52-58]().
- **Quantization Handlers**: Implemented in `examples/models/llama/source_transformation/quantize.py` to manage `int8`, `torchao:8da`, and 4-bit weight-only schemes [examples/models/llama/source_transformation/quantize.py:20-177]().

### Custom Operators
- **SDPA with KV Cache**: Combines Scaled Dot Product Attention with in-place KV cache updates into a unified custom op [examples/models/llava/export_llava.py:116-119]().
- **KV Cache Variants**: Supports standard, static, quantized, and ring KV cache source transformations [examples/models/llama/export_llama_lib.py:67-74]().

For deeper information on operator registration and custom kernel integration, see [Custom Operators and Extensions](#6.3).

Sources: [examples/models/llama/source_transformation/quantize.py:20-177](), [examples/models/llama/README.md:42-58](), [examples/models/llama/export_llama_lib.py:67-86]()

---

## Child Pages
- [LLaMA Model Export](#6.1)
- [LLM Runner Framework](#6.2)
- [Custom Operators and Extensions](#6.3)
- [Multimodal and Audio Models](#6.4)

---

# Page: LLaMA Model Export

# LLaMA Model Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/test_llama_torchao_lowbit.sh](.ci/scripts/test_llama_torchao_lowbit.sh)
- [.ci/scripts/test_llava.sh](.ci/scripts/test_llava.sh)
- [backends/arm/test/modules/test_static_cache.py](backends/arm/test/modules/test_static_cache.py)
- [backends/example/example_backend_delegate_passes/merge_to_dim_pass.py](backends/example/example_backend_delegate_passes/merge_to_dim_pass.py)
- [backends/xnnpack/partition/xnnpack_partitioner.py](backends/xnnpack/partition/xnnpack_partitioner.py)
- [examples/models/llama/CMakeLists.txt](examples/models/llama/CMakeLists.txt)
- [examples/models/llama/README.md](examples/models/llama/README.md)
- [examples/models/llama/attention.py](examples/models/llama/attention.py)
- [examples/models/llama/export_llama_lib.py](examples/models/llama/export_llama_lib.py)
- [examples/models/llama/feed_forward.py](examples/models/llama/feed_forward.py)
- [examples/models/llama/llama_transformer.py](examples/models/llama/llama_transformer.py)
- [examples/models/llama/lora.py](examples/models/llama/lora.py)
- [examples/models/llama/model.py](examples/models/llama/model.py)
- [examples/models/llama/model_args.py](examples/models/llama/model_args.py)
- [examples/models/llama/norm.py](examples/models/llama/norm.py)
- [examples/models/llama/runner/static_attention_io_manager.h](examples/models/llama/runner/static_attention_io_manager.h)
- [examples/models/llama/runner/static_attention_io_manager_test.cpp](examples/models/llama/runner/static_attention_io_manager_test.cpp)
- [examples/models/llama/runner/targets.bzl](examples/models/llama/runner/targets.bzl)
- [examples/models/llama/source_transformation/apply_spin_quant_r1_r2.py](examples/models/llama/source_transformation/apply_spin_quant_r1_r2.py)
- [examples/models/llama/source_transformation/attention.py](examples/models/llama/source_transformation/attention.py)
- [examples/models/llama/source_transformation/attention_sink.py](examples/models/llama/source_transformation/attention_sink.py)
- [examples/models/llama/source_transformation/custom_kv_cache.py](examples/models/llama/source_transformation/custom_kv_cache.py)
- [examples/models/llama/source_transformation/lora.py](examples/models/llama/source_transformation/lora.py)
- [examples/models/llama/source_transformation/pre_quantization.py](examples/models/llama/source_transformation/pre_quantization.py)
- [examples/models/llama/source_transformation/quantize.py](examples/models/llama/source_transformation/quantize.py)
- [examples/models/llama/source_transformation/sdpa.py](examples/models/llama/source_transformation/sdpa.py)
- [examples/models/llama/source_transformation/test_attention_sink.py](examples/models/llama/source_transformation/test_attention_sink.py)
- [examples/models/llama/source_transformation/test_quantized_kv_cache.py](examples/models/llama/source_transformation/test_quantized_kv_cache.py)
- [examples/models/llama/source_transformation/test_sdpa_with_quantized_kv_cache.py](examples/models/llama/source_transformation/test_sdpa_with_quantized_kv_cache.py)
- [examples/models/llama/static_attention.py](examples/models/llama/static_attention.py)
- [examples/models/llama/targets.bzl](examples/models/llama/targets.bzl)
- [examples/models/llama/tests/test_export_llama_lib.py](examples/models/llama/tests/test_export_llama_lib.py)
- [examples/models/llama/tests/test_pre_quantization_transforms.py](examples/models/llama/tests/test_pre_quantization_transforms.py)
- [examples/models/llama/tests/test_replace_kv_cache.py](examples/models/llama/tests/test_replace_kv_cache.py)
- [examples/models/llama/tests/test_ring_attention.py](examples/models/llama/tests/test_ring_attention.py)
- [examples/models/llama/tests/test_ring_kv_cache.py](examples/models/llama/tests/test_ring_kv_cache.py)
- [examples/models/llama/tests/test_simple_sdpa.py](examples/models/llama/tests/test_simple_sdpa.py)
- [examples/models/llama/tests/test_static_attention.py](examples/models/llama/tests/test_static_attention.py)
- [examples/models/llama/tests/test_transformer_block.py](examples/models/llama/tests/test_transformer_block.py)
- [examples/models/llava/CMakeLists.txt](examples/models/llava/CMakeLists.txt)
- [examples/models/llava/README.md](examples/models/llava/README.md)
- [examples/models/llava/export_llava.py](examples/models/llava/export_llava.py)
- [examples/models/llava/main.cpp](examples/models/llava/main.cpp)
- [examples/models/llava/model.py](examples/models/llava/model.py)
- [examples/models/llava/targets.bzl](examples/models/llava/targets.bzl)
- [examples/models/qwen3/config/qwen3_multimethod.yaml](examples/models/qwen3/config/qwen3_multimethod.yaml)
- [examples/models/spark_x2_5/README.md](examples/models/spark_x2_5/README.md)
- [examples/models/spark_x2_5/config/spark_x2_6_1_7b_config.json](examples/models/spark_x2_5/config/spark_x2_6_1_7b_config.json)
- [examples/models/spark_x2_5/config/spark_x2_6_4b_config.json](examples/models/spark_x2_5/config/spark_x2_6_4b_config.json)
- [examples/models/spark_x2_5/test_spark_x2_5.py](examples/models/spark_x2_5/test_spark_x2_5.py)
- [exir/control_flow.py](exir/control_flow.py)
- [extension/export_util/utils.py](extension/export_util/utils.py)
- [extension/llm/export/builder.py](extension/llm/export/builder.py)
- [extension/llm/export/config/llm_config.py](extension/llm/export/config/llm_config.py)
- [extension/llm/export/partitioner_lib.py](extension/llm/export/partitioner_lib.py)
- [extension/llm/export/quantizer_lib.py](extension/llm/export/quantizer_lib.py)
- [extension/llm/sampler/logit_processor.h](extension/llm/sampler/logit_processor.h)
- [extension/llm/sampler/targets.bzl](extension/llm/sampler/targets.bzl)
- [extension/llm/sampler/test/targets.bzl](extension/llm/sampler/test/targets.bzl)
- [extension/llm/sampler/test/test_logit_processor.cpp](extension/llm/sampler/test/test_logit_processor.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



## Purpose and Scope

This document details the LLaMA (Large Language Model Meta AI) model export infrastructure in ExecuTorch (`https://github.com/pytorch/executorch`), focusing on converting transformer-based models from eager PyTorch into ExecuTorch programs (`.pte`) ready for on-device inference. The primary coverage includes:

- LLaMA Transformer architecture integration (`llama_transformer.py`, `model_args.py`, `attention.py`, `rope.py`) [examples/models/llama/llama_transformer.py:1-24](), [examples/models/llama/model_args.py:1-50](), [examples/models/llama/attention.py:1-58](), [examples/models/llama/rope.py:1-40]().
- Export utilities and the orchestrating `LLMEdgeManager` builder (`export_llama_lib.py`, `builder.py`, `LlmConfig`) [examples/models/llama/export_llama_lib.py:12-85](), [extension/llm/export/builder.py:74-136](), [extension/llm/export/config/llm_config.py:111-150]().
- Tokenizer integration and handling [extension/llm/export/builder.py:37]().
- Static attention mechanisms for CoreML and Apple Neural Engine (ANE) (`static_attention.py`, `static_attention_io_manager.h`) [examples/models/llama/static_attention.py:34-120](), [examples/models/llama/runner/static_attention_io_manager.h:25-57]().
- KV cache variants and strategies (standard, ring buffer, quantized caches) [examples/models/llama/static_attention.py:120-173]().
- Advanced optimization and pre-quantization pipelines (SpinQuant, LoRA integration, and source transformations) [examples/models/llama/export_llama_lib.py:62-90]().

For general compiler pipeline mechanics, see **3. EXIR Core System**. For runtime execution of exported LLMs, see **6.2. LLM Runner Framework**.

Sources: [examples/models/llama/export_llama_lib.py:12-85](), [extension/llm/export/builder.py:74-136](), [examples/models/llama/static_attention.py:34-120]()

---

## LLaMA Model Architecture Integration

ExecuTorch provides a flexible, modular implementation of decoder-only transformer architectures in `examples/models/llama/llama_transformer.py`. This implementation accommodates various model families—including Llama 2, Llama 3.x, Qwen2.5/3, Phi-4-mini, and SmolLM2—controlled via configuration classes [examples/models/llama/export_llama_lib.py:100-129]().

### Key Architecture Components

| Component | Class / Symbol | File Path | Description |
|-----------|----------------|-----------|-------------|
| Transformer Root | `Transformer` | [examples/models/llama/llama_transformer.py:1-24]() | Root module managing embeddings, transformer blocks, normalization, and unembedding output. |
| Transformer Block | `TransformerBlock` | [examples/models/llama/llama_transformer.py:125-175]() | Layer containing self-attention (`Attention`), feed-forward (`FeedForward` / `MOEFeedForward`), and RMSNorm layers. |
| Attention Mechanism | `Attention` / `AttentionMHA` | [examples/models/llama/attention.py:36-58]() | Multi-head, Grouped-Query (GQA), and Multi-Query Attention implementations. |
| Rotary Embeddings | `Rope` | [examples/models/llama/rope.py:1-40]() | Rotary Position Embedding (RoPE) frequency calculation and application. |
| Normalization | `RMSNorm` / `ScalelessRMSNorm` | [examples/models/llama/norm.py:1-30]() | Root Mean Square normalization layers supporting scaling offsets. |

```mermaid
graph TB
    subgraph "ModelArgs ["model_args.py"]"
        ModelArgs["ModelArgs"]
    end

    subgraph "Transformer Root ["llama_transformer.py"]"
        Transformer["Transformer"]
        TokEmb["tok_embeddings<br/>(nn.Embedding)"]
        Layers["layers<br/>(nn.ModuleList)"]
        Norm["norm<br/>(RMSNorm)"]
        Output["output<br/>(nn.Linear)"]
    end

    subgraph "TransformerBlock Entities"
        TransformerBlock["TransformerBlock"]
        Attention["Attention<br/>(attention.py)"]
        FeedForward["FeedForward<br/>(feed_forward.py)"]
        AttnNorm["attention_norm<br/>(RMSNorm)"]
        FFNNorm["ffn_norm<br/>(RMSNorm)"]
    end

    subgraph "Attention Core ["attention.py", "rope.py"]"
        WQKV["wq, wk, wv<br/>(nn.Linear)"]
        SDPA["SDPA<br/>(F.scaled_dot_product_attention)"]
        RoPE["Rope<br/>(Rope)"]
    end

    ModelArgs --> Transformer
    Transformer --> TokEmb
    Transformer --> Layers
    Transformer --> Norm
    Transformer --> Output
    Layers --> TransformerBlock
    TransformerBlock --> AttnNorm
    TransformerBlock --> Attention
    TransformerBlock --> FFNNorm
    TransformerBlock --> FeedForward
    Attention --> WQKV
    Attention --> RoPE
    Attention --> SDPA
```
Sources: [examples/models/llama/llama_transformer.py:1-24](), [examples/models/llama/model_args.py:39-161](), [examples/models/llama/attention.py:36-58]()

---

## Export Utilities and Builder System

The entry point for exporting LLaMA models is `examples/models/llama/export_llama_lib.py`, which coordinates with the `LLMEdgeManager` builder in `extension/llm/export/builder.py` and configuration definitions in `extension/llm/export/config/llm_config.py`.

### LLMEdgeManager Compilation Pipeline

The `LLMEdgeManager` class manages the end-to-end transformation and export lifecycle:

1. **DType Conversion**: Casts weights and activations to `fp32`, `fp16`, or `bf16` via `to_dtype()` [extension/llm/export/builder.py:163-184]().
2. **Source Transformations**: Applies graph rewrites (e.g., swapping standard SDPA with custom KV-cache-updating SDPA ops or fusing layer norms) [examples/models/llama/export_llama_lib.py:62-90]().
3. **PyTorch Export**: Traces and captures the model via `torch.export.export` [extension/llm/export/builder.py:38]().
4. **PT2E Quantization**: Applies post-training quantization or quantization-aware training configurations using `torchao` primitives (`prepare_pt2e`, `convert_pt2e`) [extension/llm/export/builder.py:40-41]().
5. **Lowering & Emission**: Lowers the traced graph to Edge IR via `to_edge_transform_and_lower()` and emits a FlatBuffers serialized `.pte` binary [extension/llm/export/builder.py:24-34]().

```mermaid
graph LR
    subgraph "Configuration Space"
        LlmConfig["LlmConfig<br/>(llm_config.py)"]
        BaseConfig["BaseConfig"]
    end

    subgraph "Build Engine ["builder.py"]"
        Manager["LLMEdgeManager"]
        Transform["source_transform()"]
        Export["torch.export.export()"]
        Quant["prepare_pt2e / convert_pt2e<br/>(torchao)"]
        ToEdge["to_edge_transform_and_lower()"]
    end

    subgraph "Artifacts"
        PTE[".pte FlatBuffers Program"]
        Metadata["Model Metadata & Tokenizer"]
    end

    LlmConfig --> Manager
    BaseConfig --> Manager
    Manager --> Transform
    Transform --> Export
    Export --> Quant
    Quant --> ToEdge
    ToEdge --> PTE
    Manager --> Metadata
```
Sources: [extension/llm/export/builder.py:74-300](), [extension/llm/export/config/llm_config.py:111-150]()

---

## Tokenizer Handling

ExecuTorch interfaces with tokenizers through the `pytorch_tokenizers` library wrapper [extension/llm/export/builder.py:37](). 
- **Supported Formats**: Integrates with `tiktoken` (commonly used for Llama 3 models) and SentencePiece BPE (commonly used for Llama 2 and other instruction models).
- **Metadata Embedding**: Tokenizer configuration and special token identifiers (`bos_idx`, `eos_idx`) are packaged into the model metadata dictionary during export, enabling the C++ `TextLLMRunner` framework to correctly tokenize prompt strings and handle generation termination at runtime.

Sources: [extension/llm/export/builder.py:37](), [examples/models/llama/model_args.py:145-148]()

---

## Static Attention for CoreML and ANE

To execute efficiently on accelerators like the Apple Neural Engine (ANE) via CoreML, dynamic control flow and variable tensor shapes must be avoided. ExecuTorch implements a static attention infrastructure in `examples/models/llama/static_attention.py`.

### Static Attention Classes

- **`StaticKVCache`**: Abstract base class defining fixed-shape key and value cache management (`StaticKCache`, `StaticVCache`) [examples/models/llama/static_attention.py:34-173]().
- **`StaticAttentionMask`**: Pre-computes attention masks using specific update styles (`shift_pointer` or `smart_mask`) to support ring-buffer and fixed window attention without tensor reallocation [examples/models/llama/static_attention.py:174-190]().
- **`StaticAttentionIOManager`**: C++ helper (`examples/models/llama/runner/static_attention_io_manager.h`) that coordinates buffer pointers between the Application Processor (AP) and NPU for multi-turn prefill and decode execution [examples/models/llama/runner/static_attention_io_manager.h:35-57]().

Sources: [examples/models/llama/static_attention.py:34-190](), [examples/models/llama/runner/static_attention_io_manager.h:25-57]()

---

## KV Cache Variants

ExecuTorch supports multiple KV cache topologies optimized for different memory footprints and hardware constraints:

1. **Standard KV Cache (`KVCache`)**: Pre-allocated contiguous buffers (`[max_batch_size, n_heads, max_context_length, head_dim]`) updated via index copying (`index_copy_`) [examples/models/llama/attention.py:99-145]().
2. **Quantized KV Cache**: Replaces standard floating-point cache storage with low-bit representations (e.g., int8 or int4) to reduce memory bandwidth pressure during long-context generation [examples/models/llama/export_llama_lib.py:72]().
3. **Ring KV Cache (`StaticKVCache` with `smart_mask`)**: Implements sliding-window attention by wrapping cache indices circularly once sequence length exceeds the maximum window size [examples/models/llama/static_attention.py:97-117]().

Sources: [examples/models/llama/attention.py:99-145](), [examples/models/llama/export_llama_lib.py:68-75](), [examples/models/llama/static_attention.py:97-117]()

---

## Optimization Techniques: SpinQuant, LoRA, and Transforms

To maintain high accuracy under extreme compression, ExecuTorch integrates state-of-the-art pre-quantization and adaptation methods:

- **SpinQuant**: Preconditions model weights with orthogonal transformation matrices (`r1`, `r2`) to suppress prominent outlier channels prior to quantization [examples/models/llama/export_llama_lib.py:63-66](). This enables 4-bit groupwise weight quantization (group size 32) combined with 8-bit per-token dynamic activation quantization without significant perplexity degradation [examples/models/llama/README.md:46-56]().
- **QAT + LoRA**: Quantization-Aware Training paired with Low-Rank Adaptation (LoRA) adapters kept in `bf16` precision while backbone weights remain quantized [examples/models/llama/README.md:58-61]().
- **Pre-Quantization Source Transforms**: Automated graph passes located in `examples/models/llama/source_transformation/` that fuse layer norms (`fuse_layer_norms`), replace RoPE broadcasting (`materialze_broadcast_of_rope_freq_cis`), and substitute attention subgraphs [examples/models/llama/export_llama_lib.py:63-90]().

Sources: [examples/models/llama/export_llama_lib.py:62-90](), [examples/models/llama/README.md:40-61]()

---

# Page: LLM Runner Framework

# LLM Runner Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/docker/ci_commit_pins/optimum-executorch.txt](.ci/docker/ci_commit_pins/optimum-executorch.txt)
- [.ci/scripts/test_huggingface_optimum_model.py](.ci/scripts/test_huggingface_optimum_model.py)
- [devtools/bundled_program/schema/targets.bzl](devtools/bundled_program/schema/targets.bzl)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/llm/run-with-c-plus-plus.md](docs/source/llm/run-with-c-plus-plus.md)
- [examples/models/llama/main.cpp](examples/models/llama/main.cpp)
- [examples/models/llama/runner/runner.cpp](examples/models/llama/runner/runner.cpp)
- [examples/models/llama/runner/runner.h](examples/models/llama/runner/runner.h)
- [examples/models/llava/install_requirements.sh](examples/models/llava/install_requirements.sh)
- [examples/models/llava/test/test_llava.py](examples/models/llava/test/test_llava.py)
- [examples/models/llava/test/test_pte.py](examples/models/llava/test/test_pte.py)
- [examples/models/voxtral/multimodal.cpp](examples/models/voxtral/multimodal.cpp)
- [examples/qualcomm/qaihub_scripts/llama/CMakeLists.txt](examples/qualcomm/qaihub_scripts/llama/CMakeLists.txt)
- [examples/qualcomm/qaihub_scripts/llama/runner/runner.h](examples/qualcomm/qaihub_scripts/llama/runner/runner.h)
- [extension/aten_util/aten_bridge.cpp](extension/aten_util/aten_bridge.cpp)
- [extension/aten_util/aten_bridge.h](extension/aten_util/aten_bridge.h)
- [extension/aten_util/aten_device.h](extension/aten_util/aten_device.h)
- [extension/aten_util/targets.bzl](extension/aten_util/targets.bzl)
- [extension/aten_util/test/aten_bridge_test.cpp](extension/aten_util/test/aten_bridge_test.cpp)
- [extension/benchmark/apple/Benchmark/Benchmark.xcodeproj/project.pbxproj](extension/benchmark/apple/Benchmark/Benchmark.xcodeproj/project.pbxproj)
- [extension/llm/runner/README.md](extension/llm/runner/README.md)
- [extension/llm/runner/__init__.py](extension/llm/runner/__init__.py)
- [extension/llm/runner/_llm_runner.pyi](extension/llm/runner/_llm_runner.pyi)
- [extension/llm/runner/audio.h](extension/llm/runner/audio.h)
- [extension/llm/runner/constants.h](extension/llm/runner/constants.h)
- [extension/llm/runner/image.h](extension/llm/runner/image.h)
- [extension/llm/runner/irunner.h](extension/llm/runner/irunner.h)
- [extension/llm/runner/llm_runner_helper.cpp](extension/llm/runner/llm_runner_helper.cpp)
- [extension/llm/runner/llm_runner_helper.h](extension/llm/runner/llm_runner_helper.h)
- [extension/llm/runner/multimodal_decoder_runner.h](extension/llm/runner/multimodal_decoder_runner.h)
- [extension/llm/runner/multimodal_input.h](extension/llm/runner/multimodal_input.h)
- [extension/llm/runner/multimodal_prefiller.cpp](extension/llm/runner/multimodal_prefiller.cpp)
- [extension/llm/runner/multimodal_runner.cpp](extension/llm/runner/multimodal_runner.cpp)
- [extension/llm/runner/multimodal_runner.h](extension/llm/runner/multimodal_runner.h)
- [extension/llm/runner/pybindings.cpp](extension/llm/runner/pybindings.cpp)
- [extension/llm/runner/stats.h](extension/llm/runner/stats.h)
- [extension/llm/runner/targets.bzl](extension/llm/runner/targets.bzl)
- [extension/llm/runner/test/CMakeLists.txt](extension/llm/runner/test/CMakeLists.txt)
- [extension/llm/runner/test/targets.bzl](extension/llm/runner/test/targets.bzl)
- [extension/llm/runner/test/test_generation_config.cpp](extension/llm/runner/test/test_generation_config.cpp)
- [extension/llm/runner/test/test_multimodal_input.cpp](extension/llm/runner/test/test_multimodal_input.cpp)
- [extension/llm/runner/test/test_runner_pybindings.py](extension/llm/runner/test/test_runner_pybindings.py)
- [extension/llm/runner/test/test_text_decoder_runner.cpp](extension/llm/runner/test/test_text_decoder_runner.cpp)
- [extension/llm/runner/test/test_text_llm_runner.cpp](extension/llm/runner/test/test_text_llm_runner.cpp)
- [extension/llm/runner/test/test_text_prefiller.cpp](extension/llm/runner/test/test_text_prefiller.cpp)
- [extension/llm/runner/test/test_text_stream.cpp](extension/llm/runner/test/test_text_stream.cpp)
- [extension/llm/runner/test/test_wav_loader.cpp](extension/llm/runner/test/test_wav_loader.cpp)
- [extension/llm/runner/text_decoder_runner.cpp](extension/llm/runner/text_decoder_runner.cpp)
- [extension/llm/runner/text_decoder_runner.h](extension/llm/runner/text_decoder_runner.h)
- [extension/llm/runner/text_llm_runner.cpp](extension/llm/runner/text_llm_runner.cpp)
- [extension/llm/runner/text_llm_runner.h](extension/llm/runner/text_llm_runner.h)
- [extension/llm/runner/text_prefiller.cpp](extension/llm/runner/text_prefiller.cpp)
- [extension/llm/runner/text_prefiller.h](extension/llm/runner/text_prefiller.h)
- [extension/llm/runner/text_stream.h](extension/llm/runner/text_stream.h)
- [extension/llm/runner/text_token_generator.h](extension/llm/runner/text_token_generator.h)
- [extension/llm/runner/util.h](extension/llm/runner/util.h)
- [extension/llm/runner/wav_loader.h](extension/llm/runner/wav_loader.h)
- [extension/llm/sampler/sampler.cpp](extension/llm/sampler/sampler.cpp)
- [extension/llm/sampler/sampler.h](extension/llm/sampler/sampler.h)
- [extension/llm/sampler/test/test_sampler.cpp](extension/llm/sampler/test/test_sampler.cpp)
- [extension/llm/sampler/util.h](extension/llm/sampler/util.h)
- [extension/module/CMakeLists.txt](extension/module/CMakeLists.txt)
- [extension/module/bundled_module.cpp](extension/module/bundled_module.cpp)
- [extension/module/bundled_module.h](extension/module/bundled_module.h)
- [extension/module/module.cpp](extension/module/module.cpp)
- [extension/module/module.h](extension/module/module.h)
- [extension/module/targets.bzl](extension/module/targets.bzl)
- [extension/module/test/CMakeLists.txt](extension/module/test/CMakeLists.txt)
- [extension/module/test/bundled_module_test.cpp](extension/module/test/bundled_module_test.cpp)
- [extension/module/test/module_device_memory_test.cpp](extension/module/test/module_device_memory_test.cpp)
- [extension/module/test/module_test.cpp](extension/module/test/module_test.cpp)
- [extension/module/test/resources/README.md](extension/module/test/resources/README.md)
- [extension/module/test/resources/bundled_program.bpte](extension/module/test/resources/bundled_program.bpte)
- [extension/module/test/resources/gen_bundled_program.py](extension/module/test/resources/gen_bundled_program.py)
- [extension/module/test/targets.bzl](extension/module/test/targets.bzl)
- [extension/testing_util/targets.bzl](extension/testing_util/targets.bzl)
- [extension/training/examples/XOR/export_model.py](extension/training/examples/XOR/export_model.py)
- [extension/training/examples/XOR/targets.bzl](extension/training/examples/XOR/targets.bzl)
- [extension/training/examples/XOR/test/test_export.py](extension/training/examples/XOR/test/test_export.py)
- [extension/training/examples/XOR/train.cpp](extension/training/examples/XOR/train.cpp)
- [kernels/portable/cpu/test/scalar_utils_test.cpp](kernels/portable/cpu/test/scalar_utils_test.cpp)
- [runtime/core/array_ref.h](runtime/core/array_ref.h)
- [runtime/core/exec_aten/util/test/operator_impl_example_test.cpp](runtime/core/exec_aten/util/test/operator_impl_example_test.cpp)
- [runtime/core/exec_aten/util/test/scalar_type_util_test.cpp](runtime/core/exec_aten/util/test/scalar_type_util_test.cpp)
- [runtime/core/hierarchical_allocator.h](runtime/core/hierarchical_allocator.h)
- [runtime/core/portable_type/scalar_type.h](runtime/core/portable_type/scalar_type.h)
- [runtime/core/test/hierarchical_allocator_test.cpp](runtime/core/test/hierarchical_allocator_test.cpp)
- [runtime/core/test/mock_cuda_allocator.h](runtime/core/test/mock_cuda_allocator.h)
- [runtime/executor/memory_manager.h](runtime/executor/memory_manager.h)
- [runtime/executor/test/memory_manager_test.cpp](runtime/executor/test/memory_manager_test.cpp)
- [runtime/executor/test/tensor_parser_device_test.cpp](runtime/executor/test/tensor_parser_device_test.cpp)
- [runtime/platform/assert.h](runtime/platform/assert.h)
- [runtime/platform/test/executor_pal_death_test.cpp](runtime/platform/test/executor_pal_death_test.cpp)
- [shim_et/third-party/nlohmann-json/BUCK](shim_et/third-party/nlohmann-json/BUCK)
- [shim_et/third-party/nlohmann-json/targets.bzl](shim_et/third-party/nlohmann-json/targets.bzl)
- [shim_et/xplat/executorch/build/env_interface.bzl](shim_et/xplat/executorch/build/env_interface.bzl)
- [test/models/export_program_with_device_info.py](test/models/export_program_with_device_info.py)
- [test/utils/DeathTest.h](test/utils/DeathTest.h)

</details>



The LLM Runner Framework provides a high-level C++ infrastructure for executing Large Language Models (LLMs) on-device. It abstracts the complexities of KV-cache management, tokenization, multimodal input processing (images/audio), and autoregressive decoding loops. The framework is built on top of the `Module` extension to provide a simplified interface for text-based and multimodal inference.

---

### Core Architecture and Data Flow

The framework follows a modular design where different components handle specific stages of the LLM lifecycle. The primary entry point for developers is either `TextLLMRunner` for text-only models or `MultimodalRunner` for models like LLaVA or CLIP-based vision-language models.

#### Natural Language to Code Entity Mapping

The following diagram bridges the gap between conceptual LLM operations and the specific C++ classes that implement them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        A["User Prompt (Text/Images)"]
        B["Context Prefilling"]
        C["Autoregressive Loop"]
        D["Token Selection"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        A --> E["MultimodalInput"]
        E --> F["TextPrefiller / MultimodalPrefiller"]
        F --> G["TextDecoderRunner::step()"]
        G --> H["TextTokenGenerator::generate()"]
        H --> I["Sampler::logits_to_token()"]
        
        F -.-> B
        G -.-> C
        H -.-> C
        I -.-> D
    end

    classDef code font-family:monospace;
    class E,F,G,H,I code;
```
**Sources:** [extension/llm/runner/text_llm_runner.h](), [extension/llm/runner/multimodal_runner.h](), [extension/llm/runner/text_token_generator.h]()

---

### Key Components

#### 1. The Module Class (`extension/module`)
The `Module` class serves as a facade for the ExecuTorch runtime, handling program loading, memory allocation, and method execution. It is the foundational layer upon which all runners are built.

*   **Loading Modes:** Supports `LoadMode::File` (standard read), `LoadMode::Mmap` (memory mapping), `LoadMode::MmapUseMlock` (pinned memory), and `LoadMode::MmapUseMadvise` [extension/module/module.h:56-66](), [extension/module/module.cpp:63-122]().
*   **Memory Management:** Can share memory arenas across multiple methods (e.g., prefill and decode) via `share_memory_arenas` to minimize memory footprint and allocate tensor storage [extension/module/module.h:82-96]().
*   **Method Execution:** Provides `execute()` for running specific PTE methods and `load_method()` for demand-loading [extension/module/test/module_test.cpp:111-192](). It supports loading external weights via `DataLoader` and `NamedDataMap` [extension/module/module.h:139-164]().

**Sources:** [extension/module/module.h:48-164](), [extension/module/module.cpp:27-143](), [extension/module/test/module_test.cpp:46-119]()

#### 2. TextLLMRunner and MultimodalRunner
These classes orchestrate the interaction between tokenizers, the ExecuTorch module, and the generation logic.

*   **TextLLMRunner:** Manages the lifecycle of text-based models, handling prompt encoding via `tokenizer_` and delegating to `TextPrefiller` and `TextTokenGenerator` [extension/llm/runner/text_llm_runner.cpp:29-50](). It tracks the KV cache position via an internal `pos_` variable [extension/llm/runner/text_llm_runner.cpp:50]().
*   **MultimodalRunner:** Extends this to support `MultimodalInput` which can contain text, `Image`, or `Audio` [extension/llm/runner/multimodal_runner.cpp:28-54](). It utilizes a `MultimodalPrefiller` to process non-text modalities through encoders before starting the text decoder [extension/llm/runner/multimodal_runner.cpp:88-124]().

**Sources:** [extension/llm/runner/text_llm_runner.cpp:29-50](), [extension/llm/runner/multimodal_runner.cpp:28-54](), [extension/llm/runner/llm_runner_helper.cpp:91-155]()

#### 3. TextPrefiller, TextDecoderRunner, and TextTokenGenerator
These components manage the distinct phases of LLM inference:

*   **TextPrefiller:** Processes the initial prompt tokens. It supports chunked prefill if the prompt length exceeds the model's `max_seq_len` but fits within `max_context_len` [extension/llm/runner/text_llm_runner.cpp:142-171](). It returns the first predicted token after the prompt.
*   **TextDecoderRunner:** Executes a single model step (decoding token or prefill chunk) using `Module::execute()`, managing KV-cache update operations and returning the resulting output tensor/logits [extension/llm/runner/targets.bzl:52-65]().
*   **TextTokenGenerator:** Implements the autoregressive decoding loop. It calls `TextDecoderRunner::step()` repeatedly, samples the next token via the sampler submodule, and streams pieces until an EOS token or `max_new_tokens` limit is reached [extension/llm/runner/targets.bzl:80-91]().

**Sources:** [extension/llm/runner/text_llm_runner.cpp:142-181](), [extension/llm/runner/targets.bzl:52-91](), [extension/llm/runner/test/test_text_llm_runner.cpp:79-104]()

---

### Tokenizers Submodule and Utility Functions

The LLM runner framework integrates with the external PyTorch tokenizers library (`pytorch/tokenizers`), supporting multiple tokenizer formats via `load_tokenizer()`:

```mermaid
graph TD
    A["tokenizer_path string"] --> B{"File Suffix / Format Check"}
    B -->|tekken.json| C["tokenizers::Tekken"]
    B -->|JSON/HF| D["tokenizers::HFTokenizer"]
    B -->|Tiktoken| E["tokenizers::Tiktoken"]
    B -->|SentencePiece| F["tokenizers::SPTokenizer"]
    B -->|Llama2c| G["tokenizers::Llama2cTokenizer"]
    
    C --> H["Return Tokenizer Instance"]
    D --> H
    E --> H
    F --> H
    G --> H

    classDef code font-family:monospace;
    class C,D,E,F,G code;
```
**Sources:** [extension/llm/runner/llm_runner_helper.cpp:34-89]()

Additionally, `util.h` provides safety helpers for streaming text generation:
*   `safe_printf()`: Filters out control characters and non-printable bytes before writing to stdout [extension/llm/runner/util.h:67-84]().
*   `utf8_complete_prefix_len()`: Evaluates UTF-8 multi-byte sequences to prevent splitting characters across token stream chunks [extension/llm/runner/util.h:97-133]().

**Sources:** [extension/llm/runner/llm_runner_helper.cpp:34-89](), [extension/llm/runner/util.h:67-133]()

---

### Runner Python Bindings and Serving Stack

To facilitate Python integration, evaluation, and serving, the framework exposes C++ runner classes via pybind11 in `pybindings.cpp` and typing stubs in `_llm_runner.pyi`.

```mermaid
graph LR
    A["Python Application / llm_server"] --> B["pybind11 Layer (_llm_runner.cpp)"]
    B --> C["TextLLMRunner / MultimodalRunner"]
    C --> D["Module (C++ ExecuTorch Runtime)"]
    D --> E[".pte Program & External Weights (.ptd)"]

    classDef code font-family:monospace;
    class B,C,D code;
```
*   **Python Stubs (`_llm_runner.pyi`):** Defines types for `TextLLMRunner`, `GenerationConfig`, and `Stats` for type-checked Python model execution.
*   **Serving Stack (`llm_server`):** Utilizes the Python bindings and C++ runners to host local LLM endpoints, enabling web and application integrations to query on-device models via standard APIs.

**Sources:** [extension/llm/runner/pybindings.cpp](), [extension/llm/runner/_llm_runner.pyi]()

---

### Execution Flow: Multimodal Inference

The following diagram details the sequence of operations when a multimodal input (e.g., Image + Text) is processed.

```mermaid
sequenceDiagram
    participant App as "Application/JNI"
    participant MR as "MultimodalRunner"
    participant MP as "MultimodalPrefiller"
    participant TG as "TextTokenGenerator"
    participant MOD as "Module::execute"

    App->>MR: generate(inputs, config)
    MR->>MR: load() if needed
    MR->>MP: prefill(inputs, pos)
    loop For each input (Image/Text)
        MP->>MOD: Run "prefill" or "encode" method
    end
    MP-->>MR: return first_token
    MR->>TG: generate(first_token, pos)
    loop Until EOS or MaxTokens
        TG->>MOD: Run "decode" (step)
        MOD-->>TG: logits
        TG->>TG: sample(logits) -> next_token
        TG->>App: token_callback(string)
    end
    MR-->>App: return Status
```
**Sources:** [extension/llm/runner/multimodal_runner.cpp:88-124](), [extension/llm/runner/multimodal_runner.cpp:172-181]()

---

### Platform and Build Integration

The LLM Runner is integrated into mobile and desktop platforms through specialized build targets and frameworks.

*   **CMake / Buck2 Targets (`targets.bzl`):** Defines library targets such as `runner_lib`, `text_decoder_runner`, `text_prefiller`, and `text_token_generator` under `extension/llm/runner/` [extension/llm/runner/targets.bzl:52-172]().
*   **Apple Frameworks:** The `build_apple_frameworks.sh` script generates `.xcframework` bundles including `executorch_llm` (LLM-specific runtime) and `kernels_llm` (custom kernels) [scripts/build_apple_frameworks.sh:38-42]().
*   **Swift Package Manager:** `Package.swift` defines dependencies for `executorch_llm`, linking it with core runtime and tokenizer libraries like `libtokenizers.a` and `libsentencepiece.a`.
*   **Android/JNI:** The JNI layer provides a bridge for Java/Kotlin apps to call into the C++ `TextLLMRunner` and `MultimodalRunner` implementations.

**Sources:** [extension/llm/runner/targets.bzl:52-172](), [scripts/build_apple_frameworks.sh:38-89]()

---

# Page: Custom Operators and Extensions

# Custom Operators and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/vulkan/runtime/graph/ops/glsl/index_tensor_texture.yaml](backends/vulkan/runtime/graph/ops/glsl/index_tensor_texture.yaml)
- [backends/vulkan/runtime/vk_api/QueryPool.cpp](backends/vulkan/runtime/vk_api/QueryPool.cpp)
- [backends/vulkan/runtime/vk_api/QueryPool.h](backends/vulkan/runtime/vk_api/QueryPool.h)
- [backends/vulkan/test/op_tests/quantize_affine_test.cpp](backends/vulkan/test/op_tests/quantize_affine_test.cpp)
- [backends/vulkan/test/op_tests/utils/aten_types.py](backends/vulkan/test/op_tests/utils/aten_types.py)
- [backends/vulkan/test/op_tests/utils/gen_benchmark_vk.py](backends/vulkan/test/op_tests/utils/gen_benchmark_vk.py)
- [backends/vulkan/test/op_tests/utils/gen_computegraph.py](backends/vulkan/test/op_tests/utils/gen_computegraph.py)
- [backends/vulkan/test/op_tests/utils/gen_correctness_base.py](backends/vulkan/test/op_tests/utils/gen_correctness_base.py)
- [backends/vulkan/test/op_tests/utils/gen_correctness_vk.py](backends/vulkan/test/op_tests/utils/gen_correctness_vk.py)
- [backends/vulkan/test/op_tests/utils/test_suite.py](backends/vulkan/test/op_tests/utils/test_suite.py)
- [examples/models/llama/BUCK](examples/models/llama/BUCK)
- [examples/models/llama/source_transformation/moe.py](examples/models/llama/source_transformation/moe.py)
- [examples/models/llama/tests/test_qwen3_5_attention.py](examples/models/llama/tests/test_qwen3_5_attention.py)
- [examples/models/spark_x2_5/BUCK](examples/models/spark_x2_5/BUCK)
- [examples/models/spark_x2_5/__init__.py](examples/models/spark_x2_5/__init__.py)
- [examples/models/spark_x2_5/config/spark_x2_5_1_7b_config.json](examples/models/spark_x2_5/config/spark_x2_5_1_7b_config.json)
- [examples/models/spark_x2_5/config/spark_x2_5_4b_config.json](examples/models/spark_x2_5/config/spark_x2_5_4b_config.json)
- [exir/verification/bindings.cpp](exir/verification/bindings.cpp)
- [extension/aten_util/make_aten_functor_from_et_functor.h](extension/aten_util/make_aten_functor_from_et_functor.h)
- [extension/aten_util/test/make_aten_functor_from_et_functor_test.cpp](extension/aten_util/test/make_aten_functor_from_et_functor_test.cpp)
- [extension/llm/custom_ops/BUCK](extension/llm/custom_ops/BUCK)
- [extension/llm/custom_ops/bench_gated_delta_rule.py](extension/llm/custom_ops/bench_gated_delta_rule.py)
- [extension/llm/custom_ops/custom_ops.py](extension/llm/custom_ops/custom_ops.py)
- [extension/llm/custom_ops/op_fast_hadamard_transform_aten.cpp](extension/llm/custom_ops/op_fast_hadamard_transform_aten.cpp)
- [extension/llm/custom_ops/op_moe.cpp](extension/llm/custom_ops/op_moe.cpp)
- [extension/llm/custom_ops/op_moe.h](extension/llm/custom_ops/op_moe.h)
- [extension/llm/custom_ops/op_moe_aot.cpp](extension/llm/custom_ops/op_moe_aot.cpp)
- [extension/llm/custom_ops/op_sdpa.cpp](extension/llm/custom_ops/op_sdpa.cpp)
- [extension/llm/custom_ops/op_sdpa.h](extension/llm/custom_ops/op_sdpa.h)
- [extension/llm/custom_ops/op_sdpa_aot.cpp](extension/llm/custom_ops/op_sdpa_aot.cpp)
- [extension/llm/custom_ops/op_sdpa_impl.h](extension/llm/custom_ops/op_sdpa_impl.h)
- [extension/llm/custom_ops/op_sdpa_test.cpp](extension/llm/custom_ops/op_sdpa_test.cpp)
- [extension/llm/custom_ops/op_sdpa_with_kv_cache_test.cpp](extension/llm/custom_ops/op_sdpa_with_kv_cache_test.cpp)
- [extension/llm/custom_ops/op_tile_crop_aot.cpp](extension/llm/custom_ops/op_tile_crop_aot.cpp)
- [extension/llm/custom_ops/targets.bzl](extension/llm/custom_ops/targets.bzl)
- [extension/llm/custom_ops/test_gated_delta.py](extension/llm/custom_ops/test_gated_delta.py)
- [extension/llm/custom_ops/test_op_moe.cpp](extension/llm/custom_ops/test_op_moe.cpp)
- [extension/llm/custom_ops/test_quantized_moe.py](extension/llm/custom_ops/test_quantized_moe.py)
- [extension/llm/custom_ops/test_quantized_sdpa.py](extension/llm/custom_ops/test_quantized_sdpa.py)
- [extension/llm/custom_ops/test_sdpa_with_kv_cache.py](extension/llm/custom_ops/test_sdpa_with_kv_cache.py)
- [extension/llm/custom_ops/test_update_cache.py](extension/llm/custom_ops/test_update_cache.py)
- [extension/llm/custom_ops/test_update_cross_attn_cache.py](extension/llm/custom_ops/test_update_cross_attn_cache.py)
- [kernels/optimized/blas/BlasKernel.cpp](kernels/optimized/blas/BlasKernel.cpp)
- [kernels/optimized/blas/BlasKernel.h](kernels/optimized/blas/BlasKernel.h)
- [kernels/optimized/blas/CPUBlas.cpp](kernels/optimized/blas/CPUBlas.cpp)
- [kernels/optimized/blas/CPUBlas.h](kernels/optimized/blas/CPUBlas.h)
- [kernels/optimized/blas/KleidiBlas.cpp](kernels/optimized/blas/KleidiBlas.cpp)
- [kernels/optimized/blas/KleidiBlas.h](kernels/optimized/blas/KleidiBlas.h)
- [kernels/optimized/test/libblas_test.cpp](kernels/optimized/test/libblas_test.cpp)
- [kernels/portable/cpu/op_avg_pool2d.cpp](kernels/portable/cpu/op_avg_pool2d.cpp)
- [kernels/portable/cpu/op_bitwise_not.cpp](kernels/portable/cpu/op_bitwise_not.cpp)
- [kernels/portable/cpu/op_masked_scatter.cpp](kernels/portable/cpu/op_masked_scatter.cpp)
- [kernels/portable/cpu/op_native_batch_norm.cpp](kernels/portable/cpu/op_native_batch_norm.cpp)
- [kernels/portable/cpu/op_pdist_forward.cpp](kernels/portable/cpu/op_pdist_forward.cpp)
- [kernels/portable/test/op_div_test.cpp](kernels/portable/test/op_div_test.cpp)
- [kernels/test/op_avg_pool2d_test.cpp](kernels/test/op_avg_pool2d_test.cpp)
- [kernels/test/op_native_batch_norm_test.cpp](kernels/test/op_native_batch_norm_test.cpp)
- [kernels/test/op_pdist_forward_test.cpp](kernels/test/op_pdist_forward_test.cpp)
- [runtime/core/exec_aten/exec_aten.h](runtime/core/exec_aten/exec_aten.h)

</details>



This page documents custom operator registration methods, specialized Large Language Model (LLM) operators (such as Scaled Dot Product Attention with KV cache), quantized Mixture of Experts (MoE) operations, and their integration into ExecuTorch builds. Custom operators allow backends and applications to define specialized operations beyond standard ATen operators.

---

## 1. Custom Operator Registration Methods

ExecuTorch provides a multi-layer registration system for custom operators, combining PyTorch's `torch.library` Python API, C++ shared library loading, and static C++ compilation via YAML/codegen.

```mermaid
graph TB
    subgraph "Python Registration Space"
        PY_LIB["torch.library.Library('llama', 'DEF')<br/>[extension/llm/custom_ops/custom_ops.py:56]()"]
        META_IMPL["@impl(custom_ops_lib, 'sdpa_with_kv_cache', 'Meta')<br/>[extension/llm/custom_ops/custom_ops.py:128]()"]
        LOAD_LIB["torch.ops.load_library(libs[0])<br/>[extension/llm/custom_ops/custom_ops.py:48]()"]
    end

    subgraph "C++ AOT / ATen Layer"
        AOT_CPP["op_sdpa_aot.cpp<br/>[extension/llm/custom_ops/op_sdpa_aot.cpp:37-51]()"]
        ATEN_WRAP["WRAP_TO_ATEN Macro<br/>[extension/aten_util/make_aten_functor_from_et_functor.h]()"]
    end

    subgraph "Runtime Core Layer"
        NATIVE_CPP["op_sdpa.cpp / op_moe.cpp<br/>[extension/llm/custom_ops/op_sdpa.cpp:163-177]()"]
        REGISTRY["OperatorRegistry<br/>[runtime/kernel/operator_registry.h]()"]
    end

    PY_LIB --> META_IMPL
    LOAD_LIB --> AOT_CPP
    AOT_CPP --> ATEN_WRAP
    ATEN_WRAP --> NATIVE_CPP
    NATIVE_CPP --> REGISTRY

    style PY_LIB fill:#ffffff
    style AOT_CPP fill:#ffffff
    style NATIVE_CPP fill:#ffffff
    style REGISTRY fill:#ffffff
```

**Operator Registration Flow**: 
1. **Python API (`torch.library`)**: Custom namespaces (e.g., `llama`) and operator signatures are declared using `torch.library.Library` [extension/llm/custom_ops/custom_ops.py:56](). Meta-kernels for shape and dtype inference are registered via `@impl` [extension/llm/custom_ops/custom_ops.py:128]().
2. **C++ Shared Libraries**: For out-of-tree or OSS Python workflows, compiled shared libraries (`custom_ops_aot_lib.*`) are loaded dynamically using `torch.ops.load_library` [extension/llm/custom_ops/custom_ops.py:48]().
3. **ATen Bridge Wrappers**: Files like `op_sdpa_aot.cpp` define ATen-facing fallback signatures (`sdpa_with_kv_cache_aten`) that invoke underlying ExecuTorch native kernels (`sdpa_with_kv_cache_out`) via `WRAP_TO_ATEN` macros [extension/llm/custom_ops/op_sdpa_aot.cpp:37-51, 179-196]().

Sources: [extension/llm/custom_ops/custom_ops.py:25-56](), [extension/llm/custom_ops/op_sdpa_aot.cpp:9-120]()

---

## 2. LLM-Specific Custom Ops and KV Cache Management

ExecuTorch provides specialized operators optimized for LLMs, focusing on attention mechanisms and stateful key-value cache updates.

### Core LLM Custom Operators

| Operator Name | Source File | Description |
|---|---|---|
| `llama::sdpa_with_kv_cache` | [extension/llm/custom_ops/op_sdpa.cpp:163-177]() | Fused SDPA kernel that writes incoming K/V projections into cache and computes attention. |
| `llama::update_cache` | [extension/llm/custom_ops/op_sdpa_aot.cpp:121-131]() | Copies incoming token key/value tensors into a pre-allocated cache tensor at `start_pos`. |
| `llama::update_cache_with_indices` | [extension/llm/custom_ops/op_sdpa_aot.cpp:133-145]() | Updates cache using an explicit `indices` tensor for non-contiguous positions. |
| `llama::fast_hadamard_transform` | [extension/llm/custom_ops/op_fast_hadamard_transform_aten.cpp]() | Applies fast Hadamard transform for SpinQuant optimizations. |
| `llama::quantized_moe_ffn` | [extension/llm/custom_ops/op_moe.cpp]() | Quantized Mixture of Experts feed-forward network layer. |

### SDPA and KV Cache Implementation Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q_IN["Query Tensor Q"]
        K_IN["Key Tensor K"]
        V_IN["Value Tensor V"]
        K_CACHE["Key Cache Tensor"]
        V_CACHE["Value Cache Tensor"]
    end

    subgraph "Code Entity Space"
        VALIDATE["validate_flash_attention_args()<br/>[extension/llm/custom_ops/op_sdpa.cpp:45]"]
        UPDATE_K["update_cache_out()<br/>[extension/llm/custom_ops/op_update_cache.h]"]
        Q_GEMM["_q_at_k_gemm()<br/>[extension/llm/custom_ops/op_sdpa_impl.h:82]"]
        MAT_DATA["MaybeQuantizedMatrixData<br/>[extension/llm/custom_ops/op_sdpa_impl.h:38]"]
        TORCHAO_Q["torchao::kernels::cpu::quantized_matmul<br/>[extension/llm/custom_ops/op_sdpa_impl.h:150]"]
        CPU_BLAS["::executorch::cpublas::gemm()<br/>[extension/llm/custom_ops/op_sdpa_impl.h:201]"]
    end

    Q_IN --> VALIDATE
    K_IN --> UPDATE_K
    V_IN --> UPDATE_K
    K_CACHE --> UPDATE_K
    V_CACHE --> UPDATE_K
    
    UPDATE_K --> Q_GEMM
    Q_IN --> Q_GEMM
    Q_GEMM --> MAT_DATA
    MAT_DATA --> TORCHAO_Q
    MAT_DATA --> CPU_BLAS

    style Q_IN fill:#ffffff
    style VALIDATE fill:#ffffff
    style Q_GEMM fill:#ffffff
    style TORCHAO_Q fill:#ffffff
```

**Implementation Details**:
- **Argument Validation**: `validate_flash_attention_args` verifies 4D tensor shapes, matching head dimensions across Q, K, and V, supported scalar types (`Float`, `Half`, `BFloat16`, `Char`), and contiguous memory layouts [extension/llm/custom_ops/op_sdpa.cpp:45-106]().
- **Quantized Matrix Abstraction**: `MaybeQuantizedMatrixData` encapsulates data pointers, zero points, scales, dimensions, and strides for per-channel quantized tensors [extension/llm/custom_ops/op_sdpa_impl.h:38-63]().
- **Matrix Multiplication Dispatch**: `_q_at_k_gemm` dispatches int8 operations to `torchao::kernels::cpu::quantized_matmul` or floating-point operations to `::executorch::cpublas::gemm` [extension/llm/custom_ops/op_sdpa_impl.h:82-202]().

Sources: [extension/llm/custom_ops/op_sdpa.cpp:45-203](), [extension/llm/custom_ops/op_sdpa_impl.h:38-202]()

---

## 3. Quantized Mixture of Experts (MoE) Custom Ops

The `quantized_moe_ffn` operator (`op_moe.cpp`) implements efficient quantized Mixture of Experts layers for LLMs like Qwen and Mixtral.

### MoE Operator Structure

- **Parameters**: Takes hidden state `x`, `gate_weight`, optional `expert_bias`, packed weights `packed_w13` and `packed_w2`, along with routing configuration parameters [extension/llm/custom_ops/custom_ops.py:167-181]().
- **Backend Integration**: Leverages `torchao` shared kernels (`op_linear_8bit_act_xbit_weight`) for low-bit weight quantization (INT4/INT8) and high-performance fused expert computation [extension/llm/custom_ops/targets.bzl:35-50]().

Sources: [extension/llm/custom_ops/custom_ops.py:167-206](), [extension/llm/custom_ops/targets.bzl:25-67]()

---

## 4. Integration with ExecuTorch Builds

Custom operators are integrated into the build system through Bazel/Buck2 (`targets.bzl`, `BUCK`) and CMake.

### Build Targets and Configuration

- **`custom_ops` C++ Library**: Defined in `targets.bzl`, this target compiles core source files (`op_sdpa.cpp`, `op_moe.cpp`, `op_fast_hadamard_transform.h`, etc.) with vectorization flags and `torchao` dependencies [extension/llm/custom_ops/targets.bzl:96-134]().
- **`custom_ops_aot_lib`**: Provides ATen bindings (`op_sdpa_aot.cpp`, `op_moe_aot.cpp`, `op_fast_hadamard_transform_aten.cpp`) linked with `libtorch` and `aten_bridge` [extension/llm/custom_ops/targets.bzl:136-155]().
- **Preprocessor Flags**: Preprocessor macros such as `ENABLE_CUSTOM_QUANTIZED_SDPA` and `EXECUTORCH_QUANTIZED_MOE_USE_TORCHAO` condition compilation on availability of backend libraries [extension/llm/custom_ops/targets.bzl:19-66]().

Sources: [extension/llm/custom_ops/targets.bzl:1-181](), [extension/llm/custom_ops/BUCK:1-73]()

---

# Page: Multimodal and Audio Models

# Multimodal and Audio Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/export_model_artifact.sh](.ci/scripts/export_model_artifact.sh)
- [.ci/scripts/test_model_e2e.sh](.ci/scripts/test_model_e2e.sh)
- [.ci/scripts/test_model_e2e_windows.ps1](.ci/scripts/test_model_e2e_windows.ps1)
- [.github/workflows/build-wheels-cuda-windows.yml](.github/workflows/build-wheels-cuda-windows.yml)
- [.github/workflows/cuda-windows.yml](.github/workflows/cuda-windows.yml)
- [.github/workflows/cuda.yml](.github/workflows/cuda.yml)
- [Makefile](Makefile)
- [backends/cuda/benchmarks/benchmark_moe.py](backends/cuda/benchmarks/benchmark_moe.py)
- [backends/cuda/runtime/shims/sort.h](backends/cuda/runtime/shims/sort.h)
- [backends/cuda/tests/test_aoti_packed_int4_tensor.py](backends/cuda/tests/test_aoti_packed_int4_tensor.py)
- [backends/cuda/tests/test_coalesced_determinism.py](backends/cuda/tests/test_coalesced_determinism.py)
- [backends/cuda/tests/test_fused_moe.py](backends/cuda/tests/test_fused_moe.py)
- [backends/cuda/tests/test_int4_matmul.py](backends/cuda/tests/test_int4_matmul.py)
- [backends/cuda/tests/test_topk.py](backends/cuda/tests/test_topk.py)
- [backends/cuda/triton/kernels/__init__.py](backends/cuda/triton/kernels/__init__.py)
- [backends/cuda/triton/kernels/fused_moe.py](backends/cuda/triton/kernels/fused_moe.py)
- [backends/cuda/triton/kernels/int4_matmul.py](backends/cuda/triton/kernels/int4_matmul.py)
- [backends/cuda/triton/kernels/topk.py](backends/cuda/triton/kernels/topk.py)
- [backends/mlx/llm/sampling.py](backends/mlx/llm/sampling.py)
- [backends/mlx/test/test_sample.py](backends/mlx/test/test_sample.py)
- [examples/models/dinov2/CMakeLists.txt](examples/models/dinov2/CMakeLists.txt)
- [examples/models/gemma3/CMakePresets.json](examples/models/gemma3/CMakePresets.json)
- [examples/models/gemma3/README.md](examples/models/gemma3/README.md)
- [examples/models/llava/CMakePresets.json](examples/models/llava/CMakePresets.json)
- [examples/models/nemotron3_diarization/CMakeLists.txt](examples/models/nemotron3_diarization/CMakeLists.txt)
- [examples/models/nemotron3_diarization/CMakePresets.json](examples/models/nemotron3_diarization/CMakePresets.json)
- [examples/models/nemotron3_diarization/README.md](examples/models/nemotron3_diarization/README.md)
- [examples/models/nemotron3_diarization/__init__.py](examples/models/nemotron3_diarization/__init__.py)
- [examples/models/nemotron3_diarization/export_nemotron.py](examples/models/nemotron3_diarization/export_nemotron.py)
- [examples/models/nemotron3_diarization/main.cpp](examples/models/nemotron3_diarization/main.cpp)
- [examples/models/nemotron3_diarization/runner.cpp](examples/models/nemotron3_diarization/runner.cpp)
- [examples/models/nemotron3_diarization/runner.h](examples/models/nemotron3_diarization/runner.h)
- [examples/models/parakeet/CMakeLists.txt](examples/models/parakeet/CMakeLists.txt)
- [examples/models/parakeet/CMakePresets.json](examples/models/parakeet/CMakePresets.json)
- [examples/models/parakeet/README.md](examples/models/parakeet/README.md)
- [examples/models/parakeet/export_parakeet_tdt.py](examples/models/parakeet/export_parakeet_tdt.py)
- [examples/models/parakeet/main.cpp](examples/models/parakeet/main.cpp)
- [examples/models/parakeet/parakeet_helper.cpp](examples/models/parakeet/parakeet_helper.cpp)
- [examples/models/parakeet/parakeet_helper_protocol.cpp](examples/models/parakeet/parakeet_helper_protocol.cpp)
- [examples/models/parakeet/parakeet_helper_protocol.h](examples/models/parakeet/parakeet_helper_protocol.h)
- [examples/models/parakeet/parakeet_transcriber.cpp](examples/models/parakeet/parakeet_transcriber.cpp)
- [examples/models/parakeet/parakeet_transcriber.h](examples/models/parakeet/parakeet_transcriber.h)
- [examples/models/parakeet/quantize.py](examples/models/parakeet/quantize.py)
- [examples/models/parakeet/types.h](examples/models/parakeet/types.h)
- [examples/models/qwen3_5_moe/CMakeLists.txt](examples/models/qwen3_5_moe/CMakeLists.txt)
- [examples/models/qwen3_5_moe/CMakePresets.json](examples/models/qwen3_5_moe/CMakePresets.json)
- [examples/models/qwen3_5_moe/README.md](examples/models/qwen3_5_moe/README.md)
- [examples/models/qwen3_5_moe/export.py](examples/models/qwen3_5_moe/export.py)
- [examples/models/qwen3_5_moe/main.cpp](examples/models/qwen3_5_moe/main.cpp)
- [examples/models/qwen3_5_moe/model.py](examples/models/qwen3_5_moe/model.py)
- [examples/models/qwen3_5_moe/qwen35_moe_engine.cpp](examples/models/qwen3_5_moe/qwen35_moe_engine.cpp)
- [examples/models/qwen3_5_moe/qwen35_moe_engine.h](examples/models/qwen3_5_moe/qwen35_moe_engine.h)
- [examples/models/qwen3_5_moe/run.py](examples/models/qwen3_5_moe/run.py)
- [examples/models/qwen3_5_moe/test_chunked_prefill.py](examples/models/qwen3_5_moe/test_chunked_prefill.py)
- [examples/models/sortformer/CMakeLists.txt](examples/models/sortformer/CMakeLists.txt)
- [examples/models/voxtral/CMakeLists.txt](examples/models/voxtral/CMakeLists.txt)
- [examples/models/voxtral/CMakePresets.json](examples/models/voxtral/CMakePresets.json)
- [examples/models/voxtral/README.md](examples/models/voxtral/README.md)
- [examples/models/voxtral_realtime/CMakeLists.txt](examples/models/voxtral_realtime/CMakeLists.txt)
- [examples/models/voxtral_realtime/CMakePresets.json](examples/models/voxtral_realtime/CMakePresets.json)
- [examples/models/voxtral_realtime/README.md](examples/models/voxtral_realtime/README.md)
- [examples/models/voxtral_realtime/export_voxtral_rt.py](examples/models/voxtral_realtime/export_voxtral_rt.py)
- [examples/models/voxtral_realtime/main.cpp](examples/models/voxtral_realtime/main.cpp)
- [examples/models/voxtral_realtime/model.md](examples/models/voxtral_realtime/model.md)
- [examples/models/voxtral_realtime/model.py](examples/models/voxtral_realtime/model.py)
- [examples/models/voxtral_realtime/voxtral_realtime_runner.cpp](examples/models/voxtral_realtime/voxtral_realtime_runner.cpp)
- [examples/models/voxtral_realtime/voxtral_realtime_runner.h](examples/models/voxtral_realtime/voxtral_realtime_runner.h)
- [examples/models/whisper/CMakeLists.txt](examples/models/whisper/CMakeLists.txt)
- [examples/models/whisper/CMakePresets.json](examples/models/whisper/CMakePresets.json)
- [examples/models/whisper/README.md](examples/models/whisper/README.md)
- [examples/models/whisper/main.cpp](examples/models/whisper/main.cpp)
- [extension/asr/runner/BUCK](extension/asr/runner/BUCK)
- [extension/asr/runner/CMakeLists.txt](extension/asr/runner/CMakeLists.txt)
- [extension/asr/runner/runner.h](extension/asr/runner/runner.h)
- [extension/asr/runner/seq2seq_runner.cpp](extension/asr/runner/seq2seq_runner.cpp)
- [extension/asr/runner/seq2seq_runner.h](extension/asr/runner/seq2seq_runner.h)
- [extension/asr/runner/targets.bzl](extension/asr/runner/targets.bzl)
- [extension/asr/runner/transducer_runner.cpp](extension/asr/runner/transducer_runner.cpp)
- [extension/asr/runner/transducer_runner.h](extension/asr/runner/transducer_runner.h)

</details>



This page documents the export, quantization, and runtime infrastructure for multimodal (vision-language, audio-language) and speech/audio models within ExecuTorch. It covers integration with HuggingFace via Optimum ExecuTorch, specialized multimodal model exports (LLaVA, Gemma, Voxtral, LLaMA 3.2 Vision, SmolVLM), audio and speech architectures (Parakeet TDT, Whisper, Voxtral Realtime, Sortformer, and Nemotron diarization), Mixture-of-Experts (MoE) models (Qwen3.5-MoE), and the C++ multimodal and ASR runner frameworks.

---

## 1. Multimodal Model Export & Optimum ExecuTorch Integration

ExecuTorch supports multimodal architectures by splitting models into modular components (such as vision/audio encoders, text decoders, and embedding tables) [.ci/scripts/export_model_artifact.sh:144-175](). These components can be independently exported and orchestrated at inference time.

### 1.1. HuggingFace Integration via Optimum ExecuTorch
Many vision-language and audio-multimodal models (e.g., Voxtral, Gemma 3/4) are exported directly from HuggingFace Transformers using the **Optimum ExecuTorch** integration [examples/models/voxtral/README.md:3-7]().

*   **Optimum CLI:** Users export models via the `optimum-cli export executorch` command, specifying tasks like `multimodal-text-to-text` alongside backend recipes (`xnnpack`, `cuda`, `metal`, `mlx`) [examples/models/voxtral/README.md:24-47]().
*   **Version Pinning:** The Optimum ExecuTorch integration version is tracked in CI commit pins [.ci/docker/ci_commit_pins/optimum-executorch.txt:1]().

### 1.2. Specific Multimodal Architectures
*   **LLaVA:** Combines a CLIP-based vision encoder with a Llama language model backbone, partitioning into discrete `.pte` files for memory management [examples/models/llava/model.py:32-44]().
*   **Voxtral (Mini-3B / Mini-4B):** An audio-multimodal model mapping audio features or text embeddings through a shared decoder backbone [examples/models/voxtral/README.md:3-37]().
*   **Gemma (Gemma 3 / Gemma 4):** Exported via Optimum or custom export recipes supporting hybrid attention and specialized quantization on CUDA and MLX [Makefile:27]().
*   **LLaMA 3.2 Vision & SmolVLM:** Integrated into the `TORCHTUNE_DEFINED_MODELS` ecosystem and exported via `export_llama_lib.py` [examples/models/llama/export_llama_lib.py:120]() with vision-specific transform passes.

**System Component Diagram: Multimodal Export Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "HFCheckpoint"["HuggingFace Multimodal Checkpoint"]
    end

    subgraph "Code Entity Space (Python)"
        "OptimumCli"["optimum-cli export executorch (README.md)"]
        "ExportVoxtral"["export_voxtral_rt.py (export_voxtral_rt)"]
        "QuantizeModel"["quantize_model_ (quantize.py)"]
        "ToEdgeTransform"["to_edge_transform_and_lower (export_voxtral_rt.py)"]
        "PteEmitter"["FlatBuffers Serializer (.pte)"]

        "HFCheckpoint" --> "OptimumCli"
        "OptimumCli" --> "ExportVoxtral"
        "ExportVoxtral" --> "QuantizeModel"
        "QuantizeModel" --> "ToEdgeTransform"
        "ToEdgeTransform" --> "PteEmitter"
    end

    "PteEmitter" --> "ExportedArtifacts"["model.pte + preprocessor.pte"]
```

Sources: [.ci/scripts/export_model_artifact.sh](), [examples/models/voxtral/README.md](), [examples/models/llava/model.py](), [examples/models/llama/export_llama_lib.py]()

---

## 2. Audio and Speech Models

ExecuTorch provides robust support for Automatic Speech Recognition (ASR), speaker diarization, and realtime streaming audio models.

### 2.1. Parakeet TDT (Token-and-Duration Transducer)
Parakeet TDT predicts tokens and their durations [.ci/scripts/export_model_artifact.sh:26](). The export pipeline decomposes the model into three distinct methods: `preprocessor`, `encoder`, and `decoder_step` [examples/models/parakeet/export_parakeet_tdt.py:179-188]().
*   **Preprocessor:** Converts raw audio waveform input into Mel Spectrogram features, typically lowered using the `portable` backend [examples/models/parakeet/README.md:32]().
*   **Encoder:** Processes Mel features using accelerated hardware delegates (XNNPACK, Vulkan, Metal, CUDA, MLX) [examples/models/parakeet/README.md:28]().
*   **Decoder Step:** Executes the transducer prediction network step [examples/models/parakeet/export_parakeet_tdt.py:68-85]().

### 2.2. Whisper
The OpenAI Whisper series (`whisper-small`, `medium`, `large-v2`, `large-v3`, etc.) is supported for speech recognition [.ci/scripts/export_model_artifact.sh:23](). The encoder processes log-mel spectrogram filterbanks (feature size 80 or 128 depending on variant), and the autoregressive decoder generates text transcripts.

### 2.3. Voxtral Realtime
Voxtral Realtime (`Voxtral-Mini-4B-Realtime-2602`) supports two operational modes [.ci/scripts/export_model_artifact.sh:48-51]():
*   **Streaming Mode:** Processes live 80ms audio chunks with unlimited duration using sliding-window attention and live microphone input [examples/models/voxtral_realtime/README.md:17-18]().
*   **Offline Mode:** Encodes full audio segments prior to decoding, bounded by `--max-seq-len` [examples/models/voxtral_realtime/README.md:18-19]().

### 2.4. Sortformer and Nemotron Diarization
Speaker diarization models such as NVIDIA's `diar_streaming_sortformer_4spk-v2` [.ci/scripts/export_model_artifact.sh:25]() and Nemotron diarization workflows [Makefile:22]() track speaker turns across multi-speaker audio streams on CUDA, CPU, and XNNPACK backends.

Sources: [.ci/scripts/export_model_artifact.sh](), [examples/models/parakeet/export_parakeet_tdt.py](), [examples/models/parakeet/README.md](), [examples/models/voxtral_realtime/README.md]()

---

## 3. Mixture of Experts (MoE) Models

ExecuTorch supports large-scale Mixture of Experts models, notably **Qwen3.5-MoE** (`Qwen/Qwen3.5-35B-A3B`) [examples/models/qwen3_5_moe/export.py:7]().

### 3.1. Architecture and Quantization
Qwen3.5-MoE combines hybrid attention mechanisms (Full Attention alternating with Gated Delta Networks / linear attention layers) with top-$k$ expert routing [examples/models/qwen3_5_moe/export.py:112-145]().
*   **Expert Packing:** Fused gate-and-up expert weight matrices are packed for efficient execution via specialized CUDA kernels (such as `FusedMoEExperts` and `W4DequantLinear`) [examples/models/qwen3_5_moe/export.py:21-24]().
*   **Quantization:** TorchAO integration (`quantize_model_`) supports 4-bit and 8-bit weight-only quantization on MLX and CUDA backends [examples/models/qwen3_5_moe/export.py:60-68]().

**System Component Diagram: Qwen3.5-MoE Export and Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "QwenCheckpoint"["Qwen3.5-MoE HuggingFace Checkpoint"]
    end

    subgraph "Code Entity Space (Python / C++)"
        "LoadAndQuantize"["load_and_quantize (export.py)"]
        "PackExperts"["pack_all_switch_linears (export.py)"]
        "QwenEngine"["Qwen35MoEEngine::create (qwen35_moe_engine.cpp)"]
        "QwenSession"["Qwen35MoESession (qwen35_moe_engine.h)"]

        "QwenCheckpoint" --> "LoadAndQuantize"
        "LoadAndQuantize" --> "PackExperts"
        "PackExperts" --> "QwenEngine"
        "QwenEngine" --> "QwenSession"
    end

    "QwenSession" --> "InferenceLoop"["prefill_tokens + decode_one (main.cpp)"]
```

Sources: [examples/models/qwen3_5_moe/export.py](), [examples/models/qwen3_5_moe/model.py](), [examples/models/qwen3_5_moe/qwen35_moe_engine.cpp](), [examples/models/qwen3_5_moe/main.cpp]()

---

## 4. Multimodal and ASR Runner Framework

ExecuTorch provides dedicated C++ runner abstractions for multimodal workflows and speech recognition pipelines.

### 4.1. Multimodal Runner Framework
The `MultimodalRunner` class extends text generation runners to handle mixed modalities (text, vision, audio) [extension/llm/runner/multimodal_runner.h:78]().
*   **`MultimodalInput`:** Encapsulates multimodal data variants (text tokens, raw image arrays, or audio spectrogram chunks) [extension/llm/runner/multimodal_input.h]().
*   **`MultimodalPrefiller`:** Encodes visual or audio prompt tokens into the KV cache before autoregressive decoding begins [extension/llm/runner/multimodal_prefiller.cpp]().
*   **`TextTokenGenerator` / `TextDecoderRunner`:** Performs token generation using sampled logits [extension/llm/runner/text_llm_runner.cpp:33-36]().

### 4.2. ASR Runner Framework
The ASR runner subsystem (`AsrRunner`) manages speech-to-text execution loops, interfacing with preprocessor `.pte` modules and transducer decoders [extension/asr/runner/runner.cpp](). It integrates with the Android JNI layer (`jni_layer_asr.cpp`) to power mobile speech applications [extension/android/CMakeLists.txt:173-177]().

**System Component Diagram: Multimodal Runner Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "MultimodalPrompt"["Audio / Image / Text Prompt"]
    end

    subgraph "Code Entity Space (C++)"
        "MultimodalRunner"["MultimodalRunner (multimodal_runner.h)"]
        "MultimodalInput"["MultimodalInput (multimodal_input.h)"]
        "MultimodalPrefiller"["MultimodalPrefiller (multimodal_prefiller.cpp)"]
        "TextDecoderRunner"["TextDecoderRunner (text_decoder_runner.h)"]
        "TextTokenGenerator"["TextTokenGenerator (text_token_generator.cpp)"]

        "MultimodalPrompt" --> "MultimodalInput"
        "MultimodalInput" --> "MultimodalRunner"
        "MultimodalRunner" --> "MultimodalPrefiller"
        "MultimodalPrefiller" --> "TextDecoderRunner"
        "MultimodalRunner" --> "TextTokenGenerator"
        "TextTokenGenerator" --> "TextDecoderRunner"
    end
```

Sources: [extension/llm/runner/multimodal_runner.h](), [extension/llm/runner/multimodal_input.h](), [extension/llm/runner/multimodal_prefiller.cpp](), [extension/asr/runner/runner.cpp](), [extension/android/CMakeLists.txt]()

---

# Page: Testing and CI/CD Infrastructure

# Testing and CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/docker/common/install_openssl.sh](.ci/docker/common/install_openssl.sh)
- [.ci/scripts/gather_test_models.py](.ci/scripts/gather_test_models.py)
- [.ci/scripts/setup-windows.ps1](.ci/scripts/setup-windows.ps1)
- [.ci/scripts/test_model.ps1](.ci/scripts/test_model.ps1)
- [.ci/scripts/test_model.sh](.ci/scripts/test_model.sh)
- [.ci/scripts/tests/test_link_check_diff_selection.py](.ci/scripts/tests/test_link_check_diff_selection.py)
- [.ci/scripts/unittest-windows.ps1](.ci/scripts/unittest-windows.ps1)
- [.ci/scripts/wheel/test_base.py](.ci/scripts/wheel/test_base.py)
- [.ci/scripts/wheel/test_cuda_windows.py](.ci/scripts/wheel/test_cuda_windows.py)
- [.ci/scripts/wheel/test_linux.py](.ci/scripts/wheel/test_linux.py)
- [.ci/scripts/wheel/test_macos.py](.ci/scripts/wheel/test_macos.py)
- [.ci/scripts/wheel/test_windows.py](.ci/scripts/wheel/test_windows.py)
- [.ci/scripts/wheel/vc_env_helper.bat](.ci/scripts/wheel/vc_env_helper.bat)
- [.github/workflows/_link_check.yml](.github/workflows/_link_check.yml)
- [.github/workflows/_unittest.yml](.github/workflows/_unittest.yml)
- [.github/workflows/doc-build.yml](.github/workflows/doc-build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/periodic.yml](.github/workflows/periodic.yml)
- [.github/workflows/pull.yml](.github/workflows/pull.yml)
- [.github/workflows/trunk.yml](.github/workflows/trunk.yml)
- [docs/source/kernel-library-custom-aten-kernel.md](docs/source/kernel-library-custom-aten-kernel.md)
- [docs/source/success-stories.md](docs/source/success-stories.md)
- [examples/apple/coreml/scripts/build_executor_runner.sh](examples/apple/coreml/scripts/build_executor_runner.sh)
- [examples/models/__init__.py](examples/models/__init__.py)
- [examples/models/yolo26/requirements.txt](examples/models/yolo26/requirements.txt)
- [examples/xnnpack/__init__.py](examples/xnnpack/__init__.py)
- [examples/xnnpack/quantization/utils.py](examples/xnnpack/quantization/utils.py)
- [scripts/lint_file_size.sh](scripts/lint_file_size.sh)
- [scripts/lint_urls.sh](scripts/lint_urls.sh)
- [scripts/lint_xrefs.sh](scripts/lint_xrefs.sh)

</details>



## Purpose and Scope

This document provides a high-level overview of the testing and continuous integration/continuous deployment (CI/CD) infrastructure for ExecuTorch. The testing system ensures correctness, performance, and stability across multiple hardware backends (XNNPACK, QNN, Arm, Vulkan, CoreML, CUDA) and operating systems (Linux, macOS, Windows) by combining automated GitHub Actions pipelines, model export test harnesses, backend validation suites, and device benchmarking.

For detailed information, refer to the child pages:
- For CI/CD workflows, runners, and Docker infrastructure, see [CI/CD Workflows](#7.1).
- For model testing scripts and registries, see [Model Testing Framework](#7.2).
- For backend validation and testing harnesses, see [Backend Testing and Validation](#7.3).
- For performance benchmarking and profiling tools, see [Performance Benchmarking and Profiling](#7.4).

---

## 1. CI/CD Workflows and Infrastructure Overview

ExecuTorch uses GitHub Actions to run automated checks ranging from lightweight syntax linters to full-scale cross-platform model verification and device testing. Workflows are partitioned by event type (pull requests, nightly cron, trunk pushes, and manual dispatches).

The CI/CD orchestration layer relies on modular helper workflows such as `.github/workflows/_get-changed-files.yml` and `.github/workflows/_docker-image.yml` to minimize resource consumption and reuse pre-built Docker environments [ .github/workflows/trunk.yml:22-44 ](), [ .github/workflows/pull.yml:16-38 ]().

```mermaid
graph TB
    subgraph "Code Entity Space: Workflows"
        trunk["trunk.yml"]
        pull["pull.yml"]
        lint["lint.yml"]
        doc["doc-build.yml"]
    end
    
    subgraph "Code Entity Space: Helpers & Scripts"
        changed["_get-changed-files.yml"]
        docker["_docker-image.yml"]
        gather["gather_test_models.py"]
    end
    
    subgraph "Execution Environment"
        ci_runner["Test-Infra Linux/macOS Runners"]
        docker_img["Docker Images (ubuntu-22.04-*)"]
    end
    
    trunk --> changed
    pull --> changed
    trunk --> docker
    pull --> docker
    lint --> changed
    docker --> docker_img
    gather --> trunk
    changed --> ci_runner
```
Sources: [ .github/workflows/trunk.yml:1-44 ](), [ .github/workflows/pull.yml:1-38 ](), [ .github/workflows/lint.yml:1-35 ]()

For details on trunk gating, pull request policies, linting (`lint.yml`), documentation builds (`doc-build.yml`), and platform-specific workflows, see [CI/CD Workflows](#7.1).

---

## 2. Model Testing Framework

The model testing framework provides scripts that execute end-to-end model validation, taking models from PyTorch definitions through export, lowering, serialization to `.pte`, and execution via C++ runners.

Key components include the model test execution script [.ci/scripts/test_model.sh]() and the language model test script [.ci/scripts/test_llama.sh](). Test matrices are dynamically generated using [.ci/scripts/gather_test_models.py](), which queries the central model registry defined by `MODEL_NAME_TO_MODEL` in [examples/models/__init__.py:68-121]().

```mermaid
graph TB
    subgraph "Code Entity Space: Registry & Matrix"
        registry["examples/models/__init__.py<br/>MODEL_NAME_TO_MODEL"]
        matrix_gen["-ci/scripts/gather_test_models.py<br/>export_models_for_ci()"]
    end
    
    subgraph "Code Entity Space: Test Scripts"
        test_model[".ci/scripts/test_model.sh<br/>test_model()"]
        test_llama[".ci/scripts/test_llama.sh<br/>LLM pipeline"]
    end
    
    subgraph "Code Entity Space: Runtimes"
        runner["examples/portable/executor_runner<br/>C++ Runtime"]
    end
    
    registry --> matrix_gen
    matrix_gen --> test_model
    test_model --> runner
    test_llama --> runner
```
Sources: [ .ci/scripts/gather_test_models.py:1-125 ](), [ examples/models/__init__.py:68-121 ](), [ .ci/scripts/test_model.sh:1-138 ]()

For details on test scripts, dynamic test matrix generation, wheel test suites (`.ci/scripts/wheel/test_linux.py`), and the portable `executor_runner`, see [Model Testing Framework](#7.2).

---

## 3. Backend Testing and Validation

ExecuTorch supports multiple hardware backends, each requiring dedicated validation flows to ensure correct operator lowering, delegation tagging, and numerical parity with PyTorch. 

The shared backend testing infrastructure under [backends/test/]() coordinates test discovery, execution, and reporting. Backend-specific verification is driven by dedicated test scripts and tester classes such as `TestQNN`, `ArmTester`, `XNNPACKTester`, and Vulkan delegate test suites.

```mermaid
graph TB
    subgraph "Code Entity Space: Backend Test Harness"
        shared_test["backends/test/<br/>Shared Test Suite"]
        script_test[".ci/scripts/test_backend.sh<br/>Workflow Driver"]
    end
    
    subgraph "Code Entity Space: Backend Testers"
        xnnpack_test["XNNPACKTester<br/>XNNPACK Delegate"]
        qnn_test["TestQNN<br/>Qualcomm QNN"]
        arm_test["ArmTester<br/>Arm TOSA / Ethos-U"]
        vulkan_test["test_vulkan_delegate<br/>Vulkan GPU"]
    end
    
    script_test --> shared_test
    shared_test --> xnnpack_test
    shared_test --> qnn_test
    shared_test --> arm_test
    shared_test --> vulkan_test
```
Sources: [ .github/workflows/pull.yml:39-66 ](), [ .ci/scripts/test_model.sh:140-188 ]()

For details on backend test runners, execution flows, and numerical validation, see [Backend Testing and Validation](#7.3).

---

## 4. Performance Benchmarking and Profiling

To measure and prevent regressions in execution latency, memory footprint, and binary size, ExecuTorch integrates performance benchmarking pipelines alongside device farm execution.

The infrastructure coordinates configuration generation, AWS Device Farm integration for physical devices, workflow execution scripts (`android-perf`, `apple-perf`), and result extraction. Framework overhead ("framework tax") is analyzed using the profiler and `ETDump` parsing tools.

```mermaid
graph TB
    subgraph "Performance Pipeline"
        config["Benchmark Configuration Generator"]
        device_farm["AWS Device Farm Integration"]
        perf_wf["android-perf / apple-perf Workflows"]
    end
    
    subgraph "Profiling & Analysis"
        etdump["ETDump Parsing Tools"]
        profiler["Profiler / ETRecord"]
        db["Benchmark Database Schema"]
    end
    
    config --> device_farm
    device_farm --> perf_wf
    perf_wf --> etdump
    etdump --> profiler
    profiler --> db
```
Sources: [ .github/workflows/periodic.yml:1-100 ]()

For details on AWS Device Farm setup, performance workflows, profiling utilities, and result storage, see [Performance Benchmarking and Profiling](#7.4).

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/docker/build.sh](.ci/docker/build.sh)
- [.ci/docker/ci_commit_pins/pytorch.txt](.ci/docker/ci_commit_pins/pytorch.txt)
- [.ci/docker/common/install_cuda.sh](.ci/docker/common/install_cuda.sh)
- [.ci/docker/common/install_cuda_windows_cross_compile.sh](.ci/docker/common/install_cuda_windows_cross_compile.sh)
- [.ci/docker/common/install_openssl.sh](.ci/docker/common/install_openssl.sh)
- [.ci/docker/common/install_pytorch.sh](.ci/docker/common/install_pytorch.sh)
- [.ci/docker/ubuntu/Dockerfile](.ci/docker/ubuntu/Dockerfile)
- [.ci/scripts/cuda_benchmark_from_e2e.sh](.ci/scripts/cuda_benchmark_from_e2e.sh)
- [.ci/scripts/gather_test_models.py](.ci/scripts/gather_test_models.py)
- [.ci/scripts/setup-windows.ps1](.ci/scripts/setup-windows.ps1)
- [.ci/scripts/test_model.ps1](.ci/scripts/test_model.ps1)
- [.ci/scripts/test_model.sh](.ci/scripts/test_model.sh)
- [.ci/scripts/test_wheel_package_qnn.sh](.ci/scripts/test_wheel_package_qnn.sh)
- [.ci/scripts/tests/test_link_check_diff_selection.py](.ci/scripts/tests/test_link_check_diff_selection.py)
- [.ci/scripts/unittest-windows.ps1](.ci/scripts/unittest-windows.ps1)
- [.ci/scripts/utils.sh](.ci/scripts/utils.sh)
- [.ci/scripts/wheel/test_base.py](.ci/scripts/wheel/test_base.py)
- [.ci/scripts/wheel/test_cuda_windows.py](.ci/scripts/wheel/test_cuda_windows.py)
- [.ci/scripts/wheel/test_linux.py](.ci/scripts/wheel/test_linux.py)
- [.ci/scripts/wheel/test_macos.py](.ci/scripts/wheel/test_macos.py)
- [.ci/scripts/wheel/test_windows.py](.ci/scripts/wheel/test_windows.py)
- [.ci/scripts/wheel/vc_env_helper.bat](.ci/scripts/wheel/vc_env_helper.bat)
- [.github/pytorch-probot.yml](.github/pytorch-probot.yml)
- [.github/scripts/trigger_cuda_benchmark.sh](.github/scripts/trigger_cuda_benchmark.sh)
- [.github/workflows/_ci-run-decision.yml](.github/workflows/_ci-run-decision.yml)
- [.github/workflows/_get-changed-files.yml](.github/workflows/_get-changed-files.yml)
- [.github/workflows/_link_check.yml](.github/workflows/_link_check.yml)
- [.github/workflows/_unittest.yml](.github/workflows/_unittest.yml)
- [.github/workflows/doc-build.yml](.github/workflows/doc-build.yml)
- [.github/workflows/docker-builds.yml](.github/workflows/docker-builds.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/metal.yml](.github/workflows/metal.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/periodic.yml](.github/workflows/periodic.yml)
- [.github/workflows/promote-to-viable-strict.yml](.github/workflows/promote-to-viable-strict.yml)
- [.github/workflows/pull.yml](.github/workflows/pull.yml)
- [.github/workflows/trunk.yml](.github/workflows/trunk.yml)
- [.github/workflows/update-viablestrict.yml](.github/workflows/update-viablestrict.yml)
- [.github/workflows/viable-strict-gate.yml](.github/workflows/viable-strict-gate.yml)
- [backends/apple/metal/tests/run_metal_test.sh](backends/apple/metal/tests/run_metal_test.sh)
- [docs/source/kernel-library-custom-aten-kernel.md](docs/source/kernel-library-custom-aten-kernel.md)
- [docs/source/success-stories.md](docs/source/success-stories.md)
- [examples/apple/coreml/scripts/build_executor_runner.sh](examples/apple/coreml/scripts/build_executor_runner.sh)
- [examples/models/__init__.py](examples/models/__init__.py)
- [examples/models/moshi/mimi/install_requirements.sh](examples/models/moshi/mimi/install_requirements.sh)
- [examples/models/moshi/mimi/test_mimi.py](examples/models/moshi/mimi/test_mimi.py)
- [examples/models/yolo26/requirements.txt](examples/models/yolo26/requirements.txt)
- [examples/xnnpack/__init__.py](examples/xnnpack/__init__.py)
- [examples/xnnpack/quantization/utils.py](examples/xnnpack/quantization/utils.py)
- [install_requirements.py](install_requirements.py)
- [runtime/core/portable_type/c10/torch/headeronly/macros/Macros.h](runtime/core/portable_type/c10/torch/headeronly/macros/Macros.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/BFloat16.h](runtime/core/portable_type/c10/torch/headeronly/util/BFloat16.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/Half.h](runtime/core/portable_type/c10/torch/headeronly/util/Half.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/TypeSafeSignMath.h](runtime/core/portable_type/c10/torch/headeronly/util/TypeSafeSignMath.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/bit_cast.h](runtime/core/portable_type/c10/torch/headeronly/util/bit_cast.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/complex.h](runtime/core/portable_type/c10/torch/headeronly/util/complex.h)
- [runtime/core/portable_type/c10/torch/headeronly/util/floating_point_utils.h](runtime/core/portable_type/c10/torch/headeronly/util/floating_point_utils.h)
- [scripts/lint_file_size.sh](scripts/lint_file_size.sh)
- [scripts/lint_urls.sh](scripts/lint_urls.sh)
- [scripts/lint_xrefs.sh](scripts/lint_xrefs.sh)
- [torch_pin.py](torch_pin.py)

</details>



## Purpose and Scope

This document details the CI/CD infrastructure for ExecuTorch, explaining the implementation and data flow of GitHub Actions workflows, execution decision logic, Docker container builds, commit pinning mechanisms, code quality checks, documentation generation, and platform-specific test pipelines (CUDA, Metal, Apple, Android, and embedded targets).

---

## Core Workflow Architecture (`trunk.yml` and `pull.yml`)

ExecuTorch orchestrates its continuous integration primarily through two master workflow files: `.github/workflows/trunk.yml` and `.github/workflows/pull.yml`. 

*   **`trunk.yml`**: Executed on pushes to `main` or `release/*` branches, explicit CIFlow tags (`ciflow/trunk/*`), and scheduled triggers [.github/workflows/trunk.yml:1-15](). It acts as the rigorous testing gate for code entering the trunk or release lines.
*   **`pull.yml`**: Triggered on pull requests, pushes to main/release branches, and manual dispatch [.github/workflows/pull.yml:1-10](). It runs fast feedback checks, wheel package tests, and targeted component validations.

Both workflows enforce strict concurrency management to cancel obsolete in-progress runs when a new commit is pushed to a pull request or branch:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref_name }}-${{ github.ref_type == 'branch' && github.sha }}-${{ github.event_name == 'workflow_dispatch' }}-${{ github.event_name == 'schedule' }}
  cancel-in-progress: true
```

### Workflow Execution Data Flow

```mermaid
graph TD
    Trigger[""GitHub Event<br/>(pull_request / push)""] --> GetChanged[""Get Changed Files<br/>(_get-changed-files.yml)""]
    Trigger --> RunDecision[""CI Run Decision<br/>(_ci-run-decision.yml)""]
    Trigger --> DockerResolve[""Resolve CI Docker Image<br/>(_docker-image.yml)""]
    
    GetChanged --> PathFilters[""Path-Filtered Jobs<br/>(arduino, minimal-wheel, metal)""]
    RunDecision --> FullRunCheck[""is-full-run Evaluation""]
    DockerResolve --> MatrixJobs[""Matrix Test Jobs<br/>(linux-aarch64, macos, qnn, cuda)""]
    
    FullRunCheck --> MatrixJobs
    MatrixJobs --> Report[""GitHub Actions Status Check""]
```

**Sources:** [.github/workflows/trunk.yml:1-25](), [.github/workflows/pull.yml:1-38]()

---

## Run Decisions, Changed Files, and Viable-Strict Gating

To optimize compute resources, ExecuTorch uses shared workflow helpers to determine whether a full CI matrix or a subset of tests should execute.

### Changed Files & Run Decisions
*   **`changed-files` job**: Invokes `.github/workflows/_get-changed-files.yml` to compute the diff against the base branch on pull requests or `github.event.before` on pushes. It supports `include-push-diff: true` so path-filtered jobs can skip pushes that do not touch relevant code paths [.github/workflows/trunk.yml:32-40]().
*   **`run-decision` job**: Invokes `.github/workflows/_ci-run-decision.yml` to establish whether a full run is required based on labeling or branch context [.github/workflows/trunk.yml:41-44](). For instance, path-filtered jobs check path matches using expressions like:
    ```yaml
    contains(needs.changed-files.outputs.changed-files, 'backends/apple/metal')
    ```
    [.github/workflows/metal.yml:45-50]()

### Viable-Strict Gating
ExecuTorch utilizes strict gating workflows (`viable-strict-gate.yml`, `promote-to-viable-strict.yml`, and `update-viablestrict.yml`) to ensure that only commits passing high-bar integration tests are promoted to protected destination channels.

**Sources:** [.github/workflows/trunk.yml:32-44](), [.github/workflows/pull.yml:26-38](), [.github/workflows/metal.yml:27-50]()

---

## Docker Infrastructure, Install Scripts, and Commit Pins

ExecuTorch containerizes its build and test environments using Docker images hosted in AWS ECR (`308535385114.dkr.ecr.us-east-1.amazonaws.com/executorch/ci-image`) [.github/workflows/docker-builds.yml:26-30]().

### Docker Image Build Pipeline
The `.github/workflows/docker-builds.yml` workflow and `.ci/docker/build.sh` script manage container compilation across various compiler versions and hardware SDKs [.github/workflows/docker-builds.yml:36-64](), [.ci/docker/build.sh:10-107]().

```mermaid
graph TD
    DockerTrigger[""docker-builds.yml Trigger<br/>(Schedule / Path Push / Dispatch)""] --> Matrix[""Image Matrix<br/>(gcc11, clang12, qnn-sdk, zephyr-sdk)""]
    Matrix --> BuildScript[".ci/docker/build.sh"]
    BuildScript --> Dockerfile["ubuntu/Dockerfile"]
    Dockerfile --> Base["Base OS Setup"]
    Dockerfile --> Conda["Miniconda Installation"]
    Dockerfile --> PytorchPin["Install PyTorch from pytorch.txt pin"]
    Dockerfile --> SDKs["Install Optional SDKs<br/>(QNN, ARM, Zephyr, Android NDK)"]
    SDKs --> ECR["Push to AWS ECR"]
```

### Commit Pins and Dependency Management
*   **PyTorch Pinning**: The exact PyTorch commit hash used by the CI and Docker builds is pinned in `.ci/docker/ci_commit_pins/pytorch.txt` [.ci/docker/ci_commit_pins/pytorch.txt:1]().
*   **Buck2 Pinning**: Buck2 binary versions are pinned in `ci_commit_pins/buck2.txt` [.ci/docker/build.sh:24]().
*   **Python Dependencies**: `install_requirements.py` installs required packages alongside PyTorch nightly or pinned wheels, handling platform-specific constraints for Apple Silicon, CUDA (`cu134`), and TorchAO [install_requirements.py:28-130]().

**Sources:** [.github/workflows/docker-builds.yml:26-64](), [.ci/docker/build.sh:10-151](), [.ci/docker/ci_commit_pins/pytorch.txt:1](), [install_requirements.py:28-130]()

---

## Lint and Documentation Build Workflows

### Linting (`lint.yml`)
The lint workflow executes `lintrunner` to enforce formatting and static analysis rules across Python, C++, and CMake files [.github/workflows/lint.yml:1-136]().
*   **`lintrunner-mypy` job**: Installs Python dependencies, generates mypy stubs for C++ bindings (`extension/pybindings/pybindings.pyi`), and executes `lintrunner --take MYPY` [lint.yml:23-83]().
*   **`lintrunner` job**: Scans changed files using linters configured in `.lintrunner.toml` (such as flake8, ufmt, clang-format, cmake-format) [lint.yml:85-131]().

### Documentation Build (`doc-build.yml`)
The documentation workflow builds Sphinx documentation, Doxygen C++ API docs, and Android Javadoc artifacts [.github/workflows/doc-build.yml:1-159]().
*   **Doxygen & Sphinx**: Executes `doxygen source/Doxyfile` followed by `make html` inside the `docs/` directory [doc-build.yml:76-79]().
*   **Javadoc**: Generates Android SDK documentation via Gradle:
    ```bash
    ./gradlew :executorch_android:javaDocReleaseGeneration
    ```
    [.github/workflows/doc-build.yml:82-84]()
*   **GitHub Pages Publication**: On pushes to `main` or version tags, the `upload-gh-pages` job commits and pushes generated HTML docs to the `gh-pages` branch [doc-build.yml:112-160]().

**Sources:** [.github/workflows/lint.yml:1-136](), [.github/workflows/doc-build.yml:1-159]()

---

## Platform-Specific Workflows

ExecuTorch maintains dedicated workflows for specialized hardware accelerators and operating systems.

### Metal Backend (`metal.yml`)
Runs on macOS runners (`macos-m2-stable`) to validate Apple Metal performance, AOTInductor integration, and model modules [.github/workflows/metal.yml:37-160]().
*   **`test-metal-builds`**: Installs ExecuTorch with `EXECUTORCH_BUILD_METAL=ON` [metal.yml:62-63]().
*   **`test-metal-modules`**: Runs unit tests for Metal backend modules via `unittest` [metal.yml:66-97]().
*   **`test-metal-qwen35-moe-tiny`**: Exports a tiny Qwen 3.5 MoE model with Metal quantization (`fpa4w`), compiles the runner, and executes inference [metal.yml:99-160]().

### CUDA Backend (`cuda.yml`)
Validates CUDA delegate execution and AOTI integration on NVIDIA GPU runners (`linux.g5.4xlarge.nvidia.gpu`) [cuda.yml:1-151]().
*   Tests multi-version CUDA compatibility (CUDA 12.x / 13.0).
*   Runs model export and inference via `executor_runner` with `-DEXECUTORCH_BUILD_CUDA=ON` [.ci/scripts/test_model.sh:66-73]().

### Apple and Android Workflows
*   **Apple (`apple.yml`)**: Manages iOS framework compilation (`build_apple_frameworks.sh`), demo app signing, and AWS Device Farm execution on real iOS hardware.
*   **Android (`pull.yml` / `trunk.yml`)**: Validates Android JNI layers, builds Gradle artifacts, and executes instrumented APK tests.

**Sources:** [.github/workflows/metal.yml:1-160](), [.github/workflows/cuda.yml:1-151](), [.ci/scripts/test_model.sh:66-73]()

---

# Page: Model Testing Framework

# Model Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/docker/common/install_openssl.sh](.ci/docker/common/install_openssl.sh)
- [.ci/scripts/gather_test_models.py](.ci/scripts/gather_test_models.py)
- [.ci/scripts/setup-windows.ps1](.ci/scripts/setup-windows.ps1)
- [.ci/scripts/test_model.ps1](.ci/scripts/test_model.ps1)
- [.ci/scripts/test_model.sh](.ci/scripts/test_model.sh)
- [.ci/scripts/tests/test_link_check_diff_selection.py](.ci/scripts/tests/test_link_check_diff_selection.py)
- [.ci/scripts/unittest-windows.ps1](.ci/scripts/unittest-windows.ps1)
- [.ci/scripts/wheel/test_base.py](.ci/scripts/wheel/test_base.py)
- [.ci/scripts/wheel/test_cuda_windows.py](.ci/scripts/wheel/test_cuda_windows.py)
- [.ci/scripts/wheel/test_linux.py](.ci/scripts/wheel/test_linux.py)
- [.ci/scripts/wheel/test_macos.py](.ci/scripts/wheel/test_macos.py)
- [.ci/scripts/wheel/test_windows.py](.ci/scripts/wheel/test_windows.py)
- [.ci/scripts/wheel/vc_env_helper.bat](.ci/scripts/wheel/vc_env_helper.bat)
- [.github/workflows/_link_check.yml](.github/workflows/_link_check.yml)
- [.github/workflows/_unittest.yml](.github/workflows/_unittest.yml)
- [.github/workflows/doc-build.yml](.github/workflows/doc-build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/periodic.yml](.github/workflows/periodic.yml)
- [.github/workflows/pull.yml](.github/workflows/pull.yml)
- [.github/workflows/trunk.yml](.github/workflows/trunk.yml)
- [backends/arm/MODELS.md](backends/arm/MODELS.md)
- [backends/arm/requirements-arm-models-test.txt](backends/arm/requirements-arm-models-test.txt)
- [backends/arm/scripts/generate_neural_graphics_test_data.py](backends/arm/scripts/generate_neural_graphics_test_data.py)
- [backends/arm/scripts/install_models_for_test.sh](backends/arm/scripts/install_models_for_test.sh)
- [backends/arm/scripts/neural_graphics_test_data.py](backends/arm/scripts/neural_graphics_test_data.py)
- [backends/arm/test/models/DeepSeek_R1_Distill_Qwen/deepseek_r1_distill_qwen_test_config.py](backends/arm/test/models/DeepSeek_R1_Distill_Qwen/deepseek_r1_distill_qwen_test_config.py)
- [backends/arm/test/models/DeepSeek_R1_Distill_Qwen/test_deepseek_r1_distill_qwen_layers.py](backends/arm/test/models/DeepSeek_R1_Distill_Qwen/test_deepseek_r1_distill_qwen_layers.py)
- [backends/arm/test/models/DeepSeek_R1_Distill_Qwen/test_deepseek_r1_distill_qwen_model.py](backends/arm/test/models/DeepSeek_R1_Distill_Qwen/test_deepseek_r1_distill_qwen_model.py)
- [backends/arm/test/models/Qwen3_VL/qwen3_vl_test_config.py](backends/arm/test/models/Qwen3_VL/qwen3_vl_test_config.py)
- [backends/arm/test/models/model_test_utils.py](backends/arm/test/models/model_test_utils.py)
- [backends/arm/test/models/test_nfru.py](backends/arm/test/models/test_nfru.py)
- [backends/arm/test/models/test_nss.py](backends/arm/test/models/test_nss.py)
- [backends/arm/test/ops/test_acos.py](backends/arm/test/ops/test_acos.py)
- [backends/xnnpack/test/runtime/test_xnn_data_separation.cpp](backends/xnnpack/test/runtime/test_xnn_data_separation.cpp)
- [devtools/scripts/BUCK](devtools/scripts/BUCK)
- [devtools/scripts/benchmark_android.sh](devtools/scripts/benchmark_android.sh)
- [docs/source/kernel-library-custom-aten-kernel.md](docs/source/kernel-library-custom-aten-kernel.md)
- [docs/source/success-stories.md](docs/source/success-stories.md)
- [examples/apple/coreml/scripts/build_executor_runner.sh](examples/apple/coreml/scripts/build_executor_runner.sh)
- [examples/models/__init__.py](examples/models/__init__.py)
- [examples/models/yolo26/requirements.txt](examples/models/yolo26/requirements.txt)
- [examples/portable/executor_runner/executor_runner.cpp](examples/portable/executor_runner/executor_runner.cpp)
- [examples/portable/executor_runner/targets.bzl](examples/portable/executor_runner/targets.bzl)
- [examples/xnnpack/__init__.py](examples/xnnpack/__init__.py)
- [examples/xnnpack/quantization/utils.py](examples/xnnpack/quantization/utils.py)
- [extension/flat_tensor/CMakeLists.txt](extension/flat_tensor/CMakeLists.txt)
- [extension/flat_tensor/test/CMakeLists.txt](extension/flat_tensor/test/CMakeLists.txt)
- [extension/runner_util/inputs.cpp](extension/runner_util/inputs.cpp)
- [extension/runner_util/inputs.h](extension/runner_util/inputs.h)
- [extension/runner_util/inputs_aten.cpp](extension/runner_util/inputs_aten.cpp)
- [extension/runner_util/inputs_portable.cpp](extension/runner_util/inputs_portable.cpp)
- [extension/runner_util/test/CMakeLists.txt](extension/runner_util/test/CMakeLists.txt)
- [extension/runner_util/test/inputs_test.cpp](extension/runner_util/test/inputs_test.cpp)
- [extension/runner_util/test/targets.bzl](extension/runner_util/test/targets.bzl)
- [requirements-examples.txt](requirements-examples.txt)
- [runtime/executor/test/allocation_failure_stress_test.cpp](runtime/executor/test/allocation_failure_stress_test.cpp)
- [runtime/executor/test/backend_data_separation_test.cpp](runtime/executor/test/backend_data_separation_test.cpp)
- [runtime/executor/test/kernel_integration_test.cpp](runtime/executor/test/kernel_integration_test.cpp)
- [runtime/kernel/test/CMakeLists.txt](runtime/kernel/test/CMakeLists.txt)
- [scripts/lint_file_size.sh](scripts/lint_file_size.sh)
- [scripts/lint_urls.sh](scripts/lint_urls.sh)
- [scripts/lint_xrefs.sh](scripts/lint_xrefs.sh)

</details>



## Purpose and Scope

The Model Testing Framework provides infrastructure for end-to-end testing of model export and execution in ExecuTorch. It validates that models can be successfully exported from PyTorch through the EXIR transformation pipeline, compiled for specific backends, and executed on target platforms. The framework encompasses:

- **Model Registry**: Central mapping of model names to their corresponding PyTorch module classes in `examples/models/__init__.py`.
- **Automated Test Scripts**: `test_model.sh` and `test_llama.sh` for standardized export, build, and execution workflows.
- **Dynamic Test Matrix Generation**: `gather_test_models.py` for configuring GitHub Actions based on target OS and event types.
- **Backend-Specific Validation**: Specialized paths for Portable, XNNPACK, QNN, CoreML, MPS, and OpenVINO backends.
- **Portable Executor Runner**: A C++ reference implementation (`executor_runner.cpp`) for verifying `.pte` files on host and target devices.

## Architecture Overview

### End-to-End Test Flow

The following diagram illustrates the data flow from CI triggers to final model validation, associating system scripts with their code entities.

```mermaid
flowchart TB
    subgraph "CI Layer [.github/workflows/]"
        CI_WORKFLOW["trunk.yml"]
        GATHER_MODELS["gather_test_models.py"]
    end

    subgraph "Script Layer [.ci/scripts/]"
        TEST_MODEL_SH["test_model.sh"]
        UTILS_SH["utils.sh"]
    end

    subgraph "Export & Build"
        EXPORT_SCRIPT["examples.portable.scripts.export"]
        AOT_COMPILER["examples.xnnpack.aot_compiler"]
        CMAKE_BUILD["cmake --build cmake-out"]
    end

    subgraph "Execution [examples/portable/executor_runner/]"
        RUNNER["executor_runner.cpp"]
        INPUT_PREP["prepare_input_tensors()"]
        METHOD_EXEC["method.execute()"]
    end

    CI_WORKFLOW -->|"calls"| GATHER_MODELS
    GATHER_MODELS -->|"defines matrix"| CI_WORKFLOW
    CI_WORKFLOW -->|"invokes"| TEST_MODEL_SH
    TEST_MODEL_SH -->|"uses"| UTILS_SH
    TEST_MODEL_SH -->|"step 1: Export"| EXPORT_SCRIPT
    TEST_MODEL_SH -->|"step 2: Build"| CMAKE_BUILD
    CMAKE_BUILD -->|"produces"| RUNNER
    RUNNER -->|"step 3: Prep"| INPUT_PREP
    INPUT_PREP -->|"step 4: Run"| METHOD_EXEC
```

**Sources**: [.ci/scripts/test_model.sh:1-35]() | [.github/workflows/trunk.yml:45-86]() | [.ci/scripts/gather_test_models.py:1-18]() | [examples/portable/executor_runner/executor_runner.cpp:1-50]()

### Key Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| `Model` Enum | `examples/models/__init__.py` | Registry of supported model strings (e.g., `mv3`, `llama2`, `phi_4_mini`). |
| `MODEL_NAME_TO_MODEL` | `examples/models/__init__.py` | Mapping of model names to their module and class definitions. |
| `test_model.sh` | `.ci/scripts/test_model.sh` | Primary entry point for testing vision, audio, and toy models across backends. |
| `gather_test_models.py` | `.ci/scripts/gather_test_models.py` | Python utility to generate JSON matrix for GitHub Actions `strategy.matrix`. |
| `executor_runner.cpp` | `examples/portable/executor_runner/executor_runner.cpp` | C++ test driver that loads `.pte` files and runs inference. |

**Sources**: [examples/models/__init__.py:11-53]() | [examples/models/__init__.py:68-121]() | [.ci/scripts/test_model.sh:13-35]() | [examples/portable/executor_runner/executor_runner.cpp:10-50]()

## Model Registry and Test Generation

### Model Registry (`examples/models/__init__.py`)

The registry uses a central dictionary to map model strings to their implementation paths. This allows test scripts to dynamically import the correct model for export.

```mermaid
classDiagram
    class Model {
        <<enumeration>>
        Mul
        Linear
        Mv3
        Llama2
        Qwen25
        Phi4Mini
        Sdpa
    }
    class Registry {
        +dict MODEL_NAME_TO_MODEL
    }
    Model -- Registry : keys
```

- **Toy Models**: `mul`, `linear`, `add`, `add_mul`, `softmax`, `sdpa` [examples/models/__init__.py:11-18, 48]().
- **Vision Models**: `mv2`, `mv3`, `vit`, `resnet18`, `resnet50`, `deit_tiny` [examples/models/__init__.py:28-36, 42]().
- **LLM Models**: `llama2`, `llama`, `llava`, `phi_4_mini`, `qwen2_5_1_5b` [examples/models/__init__.py:23-40]().
- **MLPerf Tiny**: `deep_autoencoder`, `ds_cnn`, `mobilenet_v1_025`, `resnet8` [examples/models/__init__.py:42-47]().

**Sources**: [examples/models/__init__.py:11-53]() | [examples/models/__init__.py:68-121]()

### Dynamic Matrix Generation (`gather_test_models.py`)

This script determines which models run on which CI events (PR vs. Trunk) and platforms (Linux vs. macOS).

- **Event Filtering**: `model_should_run_on_event()` limits PR testing to `mv3` and `vit` to ensure fast feedback, while `push` events run a broader set [.ci/scripts/gather_test_models.py:97-109]().
- **OS Filtering**: `model_should_run_on_target_os()` disables heavy models like `llava` on macOS due to resource constraints [.ci/scripts/gather_test_models.py:111-123]().
- **Resource Allocation**: `CUSTOM_RUNNERS` maps memory-intensive models (e.g., `w2l`, `ic4`, `resnet50`, `phi_4_mini`) to specialized runners [.ci/scripts/gather_test_models.py:23-38]().

**Sources**: [.ci/scripts/gather_test_models.py:19-59]() | [.ci/scripts/gather_test_models.py:97-187]()

## Test Execution Scripts

### `test_model.sh` Logic

The script routes execution based on the `BACKEND` argument:

1.  **Portable Path**: Calls `test_model()`, which invokes `examples.portable.scripts.export` and runs the model using `run_portable_executor_runner()` [.ci/scripts/test_model.sh:96-138]().
2.  **XNNPACK Path**: Calls `test_model_with_xnnpack()`. It handles both quantization-only tests and full delegation via `examples.xnnpack.aot_compiler` [.ci/scripts/test_model.sh:140-173]().
3.  **QNN Path**: Calls `test_model_with_qnn()`. This sets up the Qualcomm SDK environment and invokes model-specific export scripts [.ci/scripts/test_model.sh:175-200]().
4.  **LLM Support**: Includes special handling for `llama2`, `qwen2_5_1_5b`, and `phi_4_mini` by invoking `extension.llm.export.export_llm` [.ci/scripts/test_model.sh:97-134]().

**Sources**: [.ci/scripts/test_model.sh:83-94]() | [.ci/scripts/test_model.sh:96-138]() | [.ci/scripts/test_model.sh:140-200]()

## Portable Executor Runner

The `executor_runner` is the standard C++ tool for verifying ExecuTorch models.

### Implementation Details
- **Memory Management**: Uses a 4MB `method_allocator_pool` and a 1MB `temp_allocator_pool` [examples/portable/executor_runner/executor_runner.cpp:60-62]().
- **Input Handling**: By default, it sets all input tensors to ones and supports loading specific input data from files via the `--inputs` flag [examples/portable/executor_runner/executor_runner.cpp:64-82]().
- **Profiling**: If `ET_EVENT_TRACER_ENABLED` is defined, it generates an `ETDump` file via the event tracer infrastructure [examples/portable/executor_runner/executor_runner.cpp:46-49, 103-105]().
- **Threadpool**: Integrates `executorch::extension::threadpool` to utilize performant CPU cores during inference [examples/portable/executor_runner/executor_runner.cpp:50-54, 106-110]().

### Build Targets (`targets.bzl`)
- `executor_runner_lib`: The core logic wrapped as a library [examples/portable/executor_runner/targets.bzl:13-33]() (referenced via build configurations).
- `executor_runner`: A binary linking the portable kernels and test backends [.ci/scripts/test_model.sh:85-94]().

**Sources**: [examples/portable/executor_runner/executor_runner.cpp:46-125]() | [.ci/scripts/test_model.sh:85-94]()

## Summary Table: Test Matrix Components

| Backend | Export Script | Runner Target | Script Function |
| :--- | :--- | :--- | :--- |
| **Portable** | `examples.portable.scripts.export` | `executor_runner` | `test_model()` |
| **XNNPACK** | `examples.xnnpack.aot_compiler` | `executor_runner` (XNN) | `test_model_with_xnnpack()` |
| **QNN** | `examples.qualcomm.scripts.*` | `executor_runner` (QNN) | `test_model_with_qnn()` |
| **LLM** | `extension.llm.export.export_llm` | `executor_runner` | `test_model()` |

**Sources**: [.ci/scripts/test_model.sh:96-200]()

---

# Page: Backend Testing and Validation

# Backend Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/test_backend.sh](.ci/scripts/test_backend.sh)
- [.github/workflows/_test_backend.yml](.github/workflows/_test_backend.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/test-backend-arm.yml](.github/workflows/test-backend-arm.yml)
- [.github/workflows/test-backend-coreml.yml](.github/workflows/test-backend-coreml.yml)
- [.github/workflows/test-backend-cpu.yml](.github/workflows/test-backend-cpu.yml)
- [.github/workflows/test-backend-nxp.yml](.github/workflows/test-backend-nxp.yml)
- [.github/workflows/test-backend-qnn.yml](.github/workflows/test-backend-qnn.yml)
- [.github/workflows/test-backend-vulkan.yml](.github/workflows/test-backend-vulkan.yml)
- [.github/workflows/test-backend-webgpu.yml](.github/workflows/test-backend-webgpu.yml)
- [.github/workflows/test-backend-xnnpack.yml](.github/workflows/test-backend-xnnpack.yml)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/addmm_converter.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/addmm_converter.py)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/mm_converter.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/mm_converter.py)
- [backends/nxp/backend/ir/converter/node_converters/ops_converters/permute_copy_converter.py](backends/nxp/backend/ir/converter/node_converters/ops_converters/permute_copy_converter.py)
- [backends/nxp/backend/neutron_compiler_manager.py](backends/nxp/backend/neutron_compiler_manager.py)
- [backends/qualcomm/_passes/decompose_threshold.py](backends/qualcomm/_passes/decompose_threshold.py)
- [backends/qualcomm/builders/op_transpose.py](backends/qualcomm/builders/op_transpose.py)
- [backends/qualcomm/tests/tester.py](backends/qualcomm/tests/tester.py)
- [backends/test/facto/__init__.py](backends/test/facto/__init__.py)
- [backends/test/facto/facto_specs.py](backends/test/facto/facto_specs.py)
- [backends/test/suite/README.md](backends/test/suite/README.md)
- [backends/test/suite/__init__.py](backends/test/suite/__init__.py)
- [backends/test/suite/conftest.py](backends/test/suite/conftest.py)
- [backends/test/suite/context.py](backends/test/suite/context.py)
- [backends/test/suite/discovery.py](backends/test/suite/discovery.py)
- [backends/test/suite/flow.py](backends/test/suite/flow.py)
- [backends/test/suite/flows/arm.py](backends/test/suite/flows/arm.py)
- [backends/test/suite/flows/nxp.py](backends/test/suite/flows/nxp.py)
- [backends/test/suite/flows/qualcomm.py](backends/test/suite/flows/qualcomm.py)
- [backends/test/suite/generate_markdown_summary.py](backends/test/suite/generate_markdown_summary.py)
- [backends/test/suite/models/__init__.py](backends/test/suite/models/__init__.py)
- [backends/test/suite/models/test_torchaudio.py](backends/test/suite/models/test_torchaudio.py)
- [backends/test/suite/models/test_torchvision.py](backends/test/suite/models/test_torchvision.py)
- [backends/test/suite/operators/__init__.py](backends/test/suite/operators/__init__.py)
- [backends/test/suite/operators/test_add.py](backends/test/suite/operators/test_add.py)
- [backends/test/suite/operators/test_embedding.py](backends/test/suite/operators/test_embedding.py)
- [backends/test/suite/operators/test_embedding_bag.py](backends/test/suite/operators/test_embedding_bag.py)
- [backends/test/suite/operators/test_sub.py](backends/test/suite/operators/test_sub.py)
- [backends/test/suite/reporting.py](backends/test/suite/reporting.py)
- [backends/test/suite/runner.py](backends/test/suite/runner.py)
- [backends/test/suite/tests/README.md](backends/test/suite/tests/README.md)
- [backends/test/suite/tests/__init__.py](backends/test/suite/tests/__init__.py)
- [backends/test/suite/tests/test_reporting.py](backends/test/suite/tests/test_reporting.py)
- [backends/vulkan/runtime/ResolveLayouts.cpp](backends/vulkan/runtime/ResolveLayouts.cpp)
- [backends/vulkan/runtime/ResolveLayouts.h](backends/vulkan/runtime/ResolveLayouts.h)
- [backends/vulkan/runtime/VulkanBackend.cpp](backends/vulkan/runtime/VulkanBackend.cpp)
- [backends/vulkan/runtime/api/Context.cpp](backends/vulkan/runtime/api/Context.cpp)
- [backends/vulkan/runtime/api/Context.h](backends/vulkan/runtime/api/Context.h)
- [backends/vulkan/runtime/api/containers/ParamsBuffer.h](backends/vulkan/runtime/api/containers/ParamsBuffer.h)
- [backends/vulkan/runtime/api/containers/Tensor.cpp](backends/vulkan/runtime/api/containers/Tensor.cpp)
- [backends/vulkan/runtime/api/containers/Tensor.h](backends/vulkan/runtime/api/containers/Tensor.h)
- [backends/vulkan/runtime/graph/ComputeGraph.cpp](backends/vulkan/runtime/graph/ComputeGraph.cpp)
- [backends/vulkan/runtime/graph/ComputeGraph.h](backends/vulkan/runtime/graph/ComputeGraph.h)
- [backends/vulkan/runtime/graph/GraphConfig.cpp](backends/vulkan/runtime/graph/GraphConfig.cpp)
- [backends/vulkan/runtime/graph/GraphConfig.h](backends/vulkan/runtime/graph/GraphConfig.h)
- [backends/vulkan/runtime/graph/Logging.cpp](backends/vulkan/runtime/graph/Logging.cpp)
- [backends/vulkan/runtime/graph/Logging.h](backends/vulkan/runtime/graph/Logging.h)
- [backends/vulkan/runtime/graph/containers/Constant.cpp](backends/vulkan/runtime/graph/containers/Constant.cpp)
- [backends/vulkan/runtime/graph/containers/Constant.h](backends/vulkan/runtime/graph/containers/Constant.h)
- [backends/vulkan/runtime/graph/containers/PushConstantData.cpp](backends/vulkan/runtime/graph/containers/PushConstantData.cpp)
- [backends/vulkan/runtime/graph/containers/PushConstantData.h](backends/vulkan/runtime/graph/containers/PushConstantData.h)
- [backends/vulkan/runtime/graph/ops/BlitNode.cpp](backends/vulkan/runtime/graph/ops/BlitNode.cpp)
- [backends/vulkan/runtime/graph/ops/DispatchNode.cpp](backends/vulkan/runtime/graph/ops/DispatchNode.cpp)
- [backends/vulkan/runtime/graph/ops/DispatchNode.h](backends/vulkan/runtime/graph/ops/DispatchNode.h)
- [backends/vulkan/runtime/graph/ops/DynamicDispatchNode.cpp](backends/vulkan/runtime/graph/ops/DynamicDispatchNode.cpp)
- [backends/vulkan/runtime/graph/ops/DynamicDispatchNode.h](backends/vulkan/runtime/graph/ops/DynamicDispatchNode.h)
- [backends/vulkan/runtime/graph/ops/ExecuteNode.cpp](backends/vulkan/runtime/graph/ops/ExecuteNode.cpp)
- [backends/vulkan/runtime/graph/ops/ExecuteNode.h](backends/vulkan/runtime/graph/ops/ExecuteNode.h)
- [backends/vulkan/runtime/graph/ops/PrepackNode.cpp](backends/vulkan/runtime/graph/ops/PrepackNode.cpp)
- [backends/vulkan/runtime/graph/ops/PrepackNode.h](backends/vulkan/runtime/graph/ops/PrepackNode.h)
- [backends/vulkan/runtime/graph/ops/glsl/gemm/linear/qw/q4gsw/q4gsw_linear_gemv_coop__w_4x8.glsl](backends/vulkan/runtime/graph/ops/glsl/gemm/linear/qw/q4gsw/q4gsw_linear_gemv_coop__w_4x8.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/gemm/linear/qw/q4gsw/q4gsw_linear_gemv_coop__w_4x8.yaml](backends/vulkan/runtime/graph/ops/glsl/gemm/linear/qw/q4gsw/q4gsw_linear_gemv_coop__w_4x8.yaml)
- [backends/vulkan/runtime/graph/ops/glsl/tan.glsl](backends/vulkan/runtime/graph/ops/glsl/tan.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/tan.yaml](backends/vulkan/runtime/graph/ops/glsl/tan.yaml)
- [backends/vulkan/runtime/graph/ops/impl/Tan.cpp](backends/vulkan/runtime/graph/ops/impl/Tan.cpp)
- [backends/vulkan/runtime/graph/ops/impl/gemm/linear/qw/q4gsw/Q4gswLinear.cpp](backends/vulkan/runtime/graph/ops/impl/gemm/linear/qw/q4gsw/Q4gswLinear.cpp)
- [backends/vulkan/runtime/utils/StorageUtils.cpp](backends/vulkan/runtime/utils/StorageUtils.cpp)
- [backends/vulkan/runtime/utils/StorageUtils.h](backends/vulkan/runtime/utils/StorageUtils.h)
- [backends/vulkan/runtime/utils/VecUtils.h](backends/vulkan/runtime/utils/VecUtils.h)
- [backends/vulkan/runtime/vk_api/Command.cpp](backends/vulkan/runtime/vk_api/Command.cpp)
- [backends/vulkan/runtime/vk_api/Command.h](backends/vulkan/runtime/vk_api/Command.h)
- [backends/vulkan/runtime/vk_api/Descriptor.cpp](backends/vulkan/runtime/vk_api/Descriptor.cpp)
- [backends/vulkan/runtime/vk_api/Descriptor.h](backends/vulkan/runtime/vk_api/Descriptor.h)
- [backends/vulkan/runtime/vk_api/Pipeline.cpp](backends/vulkan/runtime/vk_api/Pipeline.cpp)
- [backends/vulkan/runtime/vk_api/Pipeline.h](backends/vulkan/runtime/vk_api/Pipeline.h)
- [backends/vulkan/runtime/vk_api/memory/Buffer.cpp](backends/vulkan/runtime/vk_api/memory/Buffer.cpp)
- [backends/vulkan/runtime/vk_api/memory/Buffer.h](backends/vulkan/runtime/vk_api/memory/Buffer.h)
- [backends/vulkan/runtime/vk_api/memory/Image.cpp](backends/vulkan/runtime/vk_api/memory/Image.cpp)
- [backends/vulkan/runtime/vk_api/memory/Image.h](backends/vulkan/runtime/vk_api/memory/Image.h)
- [backends/vulkan/serialization/schema.fbs](backends/vulkan/serialization/schema.fbs)
- [backends/vulkan/serialization/vulkan_graph_schema.py](backends/vulkan/serialization/vulkan_graph_schema.py)
- [backends/vulkan/test/vulkan_compute_api_test.cpp](backends/vulkan/test/vulkan_compute_api_test.cpp)

</details>



## Purpose and Scope

This document details the backend-specific testing infrastructure, validation pipelines, and CI/CD integration within ExecuTorch. It covers the shared test suite harness (`backends/test/suite/`), CI test workflows (`test_backend.sh` and `_test_backend.yml`), and backend-specific test frameworks including Vulkan, Qualcomm QNN, ARM TOSA/Ethos-U, and XNNPACK.

For end-to-end model testing, see [Model Testing Framework](#7.2). For overall CI/CD pipelines, see [CI/CD Workflows](#7.1). For profiling and benchmarking, see [Performance Benchmarking and Profiling](#7.4).

## Shared Test Suite Harness and Discovery

ExecuTorch provides a unified test suite framework located under `backends/test/suite/` to execute model and operator test suites across multiple hardware backends and lowering configurations.

### Test Discovery and Flow Configuration

The test harness leverages `discover_tests()` from `backends/test/suite/discovery.py` to aggregate tests, and `TestFlow` definitions from `backends/test/suite/flow.py` to map specific backends to lowering recipes, quantization parameters, and skip or `xfail` patterns.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Discovery["discover_tests()<br/>backends/test/suite/discovery.py"]
        Flows["all_flows()<br/>backends/test/suite/flow.py"]
        Runner["run_test()<br/>backends/test/suite/runner.py"]
        Reporting["TestCaseSummary<br/>backends/test/suite/reporting.py"]
    end

    subgraph "Natural Language Space"
        ModelSuites["Model Test Suites"]
        OperatorSuites["Operator Test Suites"]
        TargetFlows["Target Backend Flows<br/>(CPU, XNNPACK, Vulkan, QNN, Arm)"]
    end

    ModelSuites --> Discovery
    OperatorSuites --> Discovery
    TargetFlows --> Flows
    Discovery --> Runner
    Flows --> Runner
    Runner --> Reporting
```

**Test Flow Structure (`TestFlow`)**
The `TestFlow` dataclass defines the configuration for a target lowering flow [backends/test/suite/flow.py:20-57]():
- `name`: Identifier of the flow (e.g., `ARM_ETHOS_U55_FLOW`, `XNNPACK_TEST_FLOW`) [backends/test/suite/flow.py:27-28]().
- `backend`: Target backend name string [backends/test/suite/flow.py:30-31]().
- `tester_factory`: Callable returning a backend `Tester` instance [backends/test/suite/flow.py:33-34]().
- `quantize`: Boolean indicating whether to run quantization [backends/test/suite/flow.py:36-37]().
- `skip_patterns` and `xfail_patterns`: Substrings used to filter or mark specific test cases [backends/test/suite/flow.py:45-51]().

Sources: [backends/test/suite/flow.py:20-216](), [backends/test/suite/runner.py:87-190]()

### Execution Engine (`run_test`)

The test runner [`backends/test/suite/runner.py`]() orchestrates the execution of individual test cases through the following stages:
1. **Eager Verification**: Executes the PyTorch `torch.nn.Module` with eager inputs to obtain baseline outputs [backends/test/suite/runner.py:126-130]().
2. **Quantization**: If `flow.quantize` is enabled, applies calibration and quantization transforms via the tester [backends/test/suite/runner.py:137-148]().
3. **Export and Lowering**: Invokes `tester.export()` and `tester.to_edge_transform_and_lower()` to generate the edge dialect program and serialized delegate artifacts [backends/test/suite/runner.py:150-166]().
4. **Delegation Statistics**: Computes counts of delegated vs. undelegated operators using `ETRecord` and `count_ops()` [backends/test/suite/runner.py:168-177]().

Sources: [backends/test/suite/runner.py:87-190](), [backends/test/suite/reporting.py:60-208]()

## CI/CD Workflows for Backend Testing

Backend test suites are automatically executed via GitHub Actions and containerized build scripts.

### CI Execution Flow

```mermaid
graph LR
    subgraph "GitHub Actions Space"
        Workflow["_test_backend.yml<br/>.github/workflows/_test_backend.yml"]
        LinuxJob["test-backend-linux"]
        MacOSJob["test-backend-macos"]
    end

    subgraph "Script Execution Space"
        TestScript["test_backend.sh<br/>.ci/scripts/test_backend.sh"]
        SetupDeps["Setup Dependencies<br/>(QNN SDK, Vulkan, Arm)"]
        PytestExec["pytest<br/>backends/test/suite/"]
    end

    Workflow --> LinuxJob
    Workflow --> MacOSJob
    LinuxJob --> TestScript
    MacOSJob --> TestScript
    TestScript --> SetupDeps
    SetupDeps --> PytestExec
```

### Script Implementation (`test_backend.sh`)
The [.ci/scripts/test_backend.sh]() script configures the target environment, compiles ExecuTorch with backend flags (`-DEXECUTORCH_BUILD_*`), and runs pytest with JSON reporting:
- **QNN Setup**: Configures `QNN_SDK_ROOT`, builds `build-x86`, and updates `LD_LIBRARY_PATH` [.ci/scripts/test_backend.sh:43-54]().
- **Vulkan/WebGPU Setup**: Installs SwiftShader or Dawn (Tint) headless dependencies [.ci/scripts/test_backend.sh:60-72]().
- **Arm Setup**: Sets up baremetal tools, Corstone FVP paths, and test runner binaries [.ci/scripts/test_backend.sh:79-96]().
- **Pytest Execution**: Executes the test suite filtered by backend flow markers [.ci/scripts/test_backend.sh:160-165]() and generates markdown step summaries [.ci/scripts/test_backend.sh:167]().

Sources: [.ci/scripts/test_backend.sh:1-167](), [.github/workflows/_test_backend.yml:1-175]()

## Backend-Specific Testers and Test Frameworks

Different backends integrate with specialized testing harnesses tailored to their compilation and runtime requirements.

### Vulkan Backend Testing (`test_vulkan_delegate.py` and `VkTestSuite`)
The Vulkan backend relies on `VkTestSuite` (`backends/vulkan/test/op_tests/utils/test_suite.py`) to generate combinations of storage types (`utils::kBuffer`, `utils::kTexture3D`), memory layouts (`utils::kWidthPacked`, `utils::kChannelsPacked`), and input shapes. Integration tests in `backends/vulkan/test/test_vulkan_delegate.py` validate partitioner compliance and numerical parity using `torch.allclose`.

Sources: [backends/vulkan/test/op_tests/cases.py:43-80](), [backends/vulkan/test/test_vulkan_delegate.py:107-206]()

### Qualcomm QNN Backend (`TestQNN`)
QNN tests use the `TestQNN` base class and `lower_module_and_test_output()` [backends/qualcomm/tests/utils.py:260-350]() to execute:
1. PT2E quantization preparation (`prepare_pt2e`) and conversion (`convert_pt2e`) [backends/qualcomm/tests/utils.py:268-287]().
2. Lowering via `to_edge_transform_and_lower_to_qnn` [backends/qualcomm/tests/utils.py:304-315]().
3. Context binary validation via `validate_context_binary()` on HTP simulation or device [backends/qualcomm/tests/utils.py:56-150]().

Sources: [backends/qualcomm/tests/test_qnn_delegate.py:102-123](), [backends/qualcomm/tests/utils.py:56-350]()

### ARM Backend (`ArmTester`)
The ARM backend utilizes `ArmTester` (`backends/arm/test/tester/arm_tester.py`) wrapped in `BasePipeline` [backends/arm/test/tester/test_pipeline.py:96-166]() to manage export, TOSA lowering, Vela compilation for Ethos-U55/U85, and execution on Corstone FVPs or VGF runtimes.

Sources: [backends/arm/test/tester/arm_tester.py:186-206](), [backends/arm/test/tester/test_pipeline.py:96-205]()

### XNNPACK CPU Backend (`XNNPACKTester`)
XNNPACK tests evaluate FP32 and quantized (per-tensor/per-channel dynamic/static int8) delegates through `XNNPACK_TEST_FLOW` and related lowering configurations defined in `backends/test/suite/flows/xnnpack.py`.

Sources: [backends/test/suite/flow.py:101-114]()

## Numerical Validation and Error Statistics

Backend validation measures numerical divergence between the reference PyTorch eager execution and the compiled ExecuTorch runtime output.

### Error Statistics and Metrics
The reporting system collects tensor-level error statistics via `ErrorStatistics` [backends/test/suite/reporting.py:11-186]() and supports logging metrics such as max absolute error (MAE), signal-to-noise ratio (SNR), and relative Frobenius norm comparison [backends/arm/test/tester/analyze_output_utils.py](). Test results are categorized into enums such as `SUCCESS`, `QUANTIZE_FAIL`, `LOWER_FAIL`, `PTE_RUN_FAIL`, and `OUTPUT_MISMATCH_FAIL` [backends/test/suite/reporting.py:60-90]().

Sources: [backends/test/suite/reporting.py:60-208](), [backends/arm/test/tester/analyze_output_utils.py]()

---

# Page: Performance Benchmarking and Profiling

# Performance Benchmarking and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bandit.yaml](.bandit.yaml)
- [.ci/scripts/wheel/test_clean_install.py](.ci/scripts/wheel/test_clean_install.py)
- [.ci/scripts/wheel/test_cpp_sdk.py](.ci/scripts/wheel/test_cpp_sdk.py)
- [.ci/scripts/wheel/test_shared_libraries.py](.ci/scripts/wheel/test_shared_libraries.py)
- [.lintrunner.toml](.lintrunner.toml)
- [.mypy.ini](.mypy.ini)
- [backends/qualcomm/CMakeLists.txt](backends/qualcomm/CMakeLists.txt)
- [devtools/CMakeLists.txt](devtools/CMakeLists.txt)
- [devtools/bundled_program/CMakeLists.txt](devtools/bundled_program/CMakeLists.txt)
- [devtools/etdump/CMakeLists.txt](devtools/etdump/CMakeLists.txt)
- [devtools/etdump/emitter.cpp](devtools/etdump/emitter.cpp)
- [devtools/etdump/etdump_filter.cpp](devtools/etdump/etdump_filter.cpp)
- [devtools/etdump/etdump_filter.h](devtools/etdump/etdump_filter.h)
- [devtools/etdump/etdump_flatcc.cpp](devtools/etdump/etdump_flatcc.cpp)
- [devtools/etdump/etdump_flatcc.h](devtools/etdump/etdump_flatcc.h)
- [devtools/etdump/targets.bzl](devtools/etdump/targets.bzl)
- [devtools/etdump/tests/BUCK](devtools/etdump/tests/BUCK)
- [devtools/etdump/tests/CMakeLists.txt](devtools/etdump/tests/CMakeLists.txt)
- [devtools/etdump/tests/etdump_device_no_allocator_test.cpp](devtools/etdump/tests/etdump_device_no_allocator_test.cpp)
- [devtools/etdump/tests/etdump_device_test.cpp](devtools/etdump/tests/etdump_device_test.cpp)
- [devtools/etdump/tests/etdump_filter_test.cpp](devtools/etdump/tests/etdump_filter_test.cpp)
- [devtools/etdump/tests/etdump_test.cpp](devtools/etdump/tests/etdump_test.cpp)
- [devtools/etdump/tests/targets.bzl](devtools/etdump/tests/targets.bzl)
- [devtools/etdump/utils.h](devtools/etdump/utils.h)
- [docs/source/using-executorch-cpp.md](docs/source/using-executorch-cpp.md)
- [examples/qualcomm/oss_scripts/mobilevit_v2.py](examples/qualcomm/oss_scripts/mobilevit_v2.py)
- [examples/qualcomm/scripts/mobilebert_fine_tune.py](examples/qualcomm/scripts/mobilebert_fine_tune.py)
- [extension/data_loader/test/CMakeLists.txt](extension/data_loader/test/CMakeLists.txt)
- [extension/evalue_util/CMakeLists.txt](extension/evalue_util/CMakeLists.txt)
- [extension/evalue_util/test/CMakeLists.txt](extension/evalue_util/test/CMakeLists.txt)
- [extension/kernel_util/test/CMakeLists.txt](extension/kernel_util/test/CMakeLists.txt)
- [extension/memory_allocator/test/CMakeLists.txt](extension/memory_allocator/test/CMakeLists.txt)
- [install_executorch.py](install_executorch.py)
- [profiler/parse_profiler_results.py](profiler/parse_profiler_results.py)
- [profiler/profiler_results_cli.py](profiler/profiler_results_cli.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-lintrunner.txt](requirements-lintrunner.txt)
- [runtime/core/event_tracer.h](runtime/core/event_tracer.h)
- [runtime/core/test/event_tracer_test.cpp](runtime/core/test/event_tracer_test.cpp)
- [setup.py](setup.py)
- [third-party/CMakeLists.txt](third-party/CMakeLists.txt)
- [third-party/flatcc-host/CMakeLists.txt](third-party/flatcc-host/CMakeLists.txt)
- [tools/cmake/executorch-wheel-config.cmake](tools/cmake/executorch-wheel-config.cmake)
- [tools/cmake/preset/pybind.cmake](tools/cmake/preset/pybind.cmake)
- [util/python_profiler.py](util/python_profiler.py)

</details>



## Purpose and Scope

This document details the performance benchmarking and profiling infrastructure for ExecuTorch. It covers the end-to-end performance measurement pipeline, including AWS Device Farm integration for physical Android and iOS devices, benchmark configuration generation, execution workflows (`android-perf.yml` and `apple-perf.yml`), result extraction via `extract_benchmark_results.py`, on-device profiling using `ETDumpGen` (`devtools/etdump/etdump_flatcc.h`), framework tax analysis utilities (`profiler/parse_profiler_results.py`), and the benchmark database schema.

For functional testing and validation without performance metrics, see [7.3](). For CI/CD workflows, see [7.1]().

---

## 1. System Overview & Architecture

The performance benchmarking and profiling architecture orchestrates model execution across heterogeneous target hardware, collects high-resolution timing and memory metrics, and processes the raw logs into a centralized database schema.

Title: Performance Benchmarking Data Flow
```mermaid
graph TB
    subgraph "Configuration Generation"
        GatherConfigs["gather_benchmark_configs.py<br/>Generate matrix"]
        BenchmarkConfigs["Benchmark Configs<br/>model+backend+device"]
    end
    
    subgraph "Device Farm Execution"
        AndroidWorkflow["android-perf.yml<br/>Android benchmarks"]
        iOSWorkflow["apple-perf.yml<br/>iOS benchmarks"]
        DeviceFarm["AWS Device Farm<br/>Real devices"]
    end
    
    subgraph "Result Collection & Profiling"
        Artifacts["Artifacts<br/>CUSTOMER_ARTIFACT<br/>TESTSPEC_OUTPUT<br/>DEVICE_LOG"]
        ExtractResults["extract_benchmark_results.py<br/>Parse artifacts"]
        ETDumpParser["parse_profiler_results.py<br/>ETDump analysis"]
    end
    
    subgraph "Storage"
        Database["Benchmark Database<br/>v3/artifacts.json"]
    end
    
    GatherConfigs --> BenchmarkConfigs
    BenchmarkConfigs --> AndroidWorkflow
    BenchmarkConfigs --> iOSWorkflow
    AndroidWorkflow --> DeviceFarm
    iOSWorkflow --> DeviceFarm
    DeviceFarm --> Artifacts
    Artifacts --> ExtractResults
    Artifacts --> ETDumpParser
    ExtractResults --> Database
    ETDumpParser --> Database
```
Sources: [.github/scripts/extract_benchmark_results.py:109-133](), [extension/benchmark/android/benchmark/android-llm-device-farm-test-spec.yml.j2:12-36]()

---

## 2. Benchmark Configuration Generation

Benchmark configurations define the matrix of models, inference backends, and target mobile hardware pools. The system generates parameterized test specifications targeting cross-platform (xplat) runners, Android devices, and iOS devices.

Title: Benchmark Configuration Space
```mermaid
graph LR
    subgraph "Configuration Types"
        Xplat["XPLAT Configs<br/>xnnpack_q8<br/>llama3_fb16"]
        Android["Android Configs<br/>qnn_q8"]
        iOS["iOS Configs<br/>coreml_fp16<br/>mps"]
    end
    
    subgraph "Device Pools"
        iPhonePools["apple_iphone_15<br/>public/private/pro"]
        S22Pools["samsung_galaxy_s22<br/>public/private/ultra"]
    end
    
    subgraph "Model Sources"
        HF["HuggingFace Models"]
        InTree["In-Tree Models"]
    end
    
    HF --> Xplat
    InTree --> Xplat
    Xplat --> iPhonePools
    Android --> S22Pools
    iOS --> iPhonePools
```
Sources: [.github/scripts/extract_benchmark_results.py:30-39](), [extension/benchmark/android/benchmark/android-llm-device-farm-test-spec.yml.j2:12-15]()

---

## 3. AWS Device Farm Integration

### Android Benchmark Implementation
The Android benchmarking harness uses `BenchmarkActivity` to manage test execution cycles [extension/benchmark/android/benchmark/app/src/main/java/org/pytorch/minibench/BenchmarkActivity.java:27-41](). It sets up the native library search paths and environment variables (such as `ADSP_LIBRARY_PATH` for Qualcomm DSP runtimes) [extension/benchmark/android/benchmark/app/src/main/java/org/pytorch/minibench/BenchmarkActivity.java:45-49](), and dispatches inference iterations for standard models or autoregressive LLM text generation [extension/benchmark/android/benchmark/app/src/main/java/org/pytorch/minibench/BenchmarkActivity.java:112-135]().

The AWS Device Farm Android test specification (Jinja2 template) manages:
1. **Asset Staging**: Pulling `.pte` model files and test vectors from S3 storage and pushing them to `/data/local/tmp/minibench/` via ADB [extension/benchmark/android/benchmark/android-llm-device-farm-test-spec.yml.j2:15-36]().
2. **Intent Triggering**: Executing `am instrument` for test instrumentation and launching `BenchmarkActivity` via `am start` with custom intent extras [extension/benchmark/android/benchmark/android-llm-device-farm-test-spec.yml.j2:52-145]().
3. **Telemetry Persistence**: Writing out structured JSON metrics (`benchmark_results.json`) into the application's external storage container [extension/benchmark/android/benchmark/app/src/main/java/org/pytorch/minibench/BenchmarkActivity.java:83-92]().

Sources: [extension/benchmark/android/benchmark/app/src/main/java/org/pytorch/minibench/BenchmarkActivity.java:27-135](), [extension/benchmark/android/benchmark/android-llm-device-farm-test-spec.yml.j2:15-145]()

---

## 4. Result Extraction Workflows

The python script `extract_benchmark_results.py` processes raw build and execution artifacts retrieved from AWS Device Farm. For Android, it extracts the `CUSTOMER_ARTIFACT` zip archive and loads the embedded JSON performance payload [.github/scripts/extract_benchmark_results.py:109-133](). For iOS, it parses `xcresult` text logs using regular expressions to map native XCTest measurements into standardized fields [.github/scripts/extract_benchmark_results.py:183-210]().

Title: Result Extraction Logic
```mermaid
graph TD
    Artifact["AWS Artifact URL"] --> Download["Download Zip/Log"]
    Download --> TypeCheck{App Type?}
    TypeCheck -- Android --> ExtractJSON["Read benchmark_results.json"]
    TypeCheck -- iOS --> RegexParse["Parse XCTest measured [metric]"]
    ExtractJSON --> Metadata["initialize_ios_metadata() / android_metadata"]
    RegexParse --> Metadata
    Metadata --> FinalJSON["Unified benchmark_results.json"]
```
Sources: [.github/scripts/extract_benchmark_results.py:109-210]()

---

## 5. ETDump Profiler and Framework Tax Analysis

### ETDump Profiling Core
`ETDumpGen` is the main C++ class responsible for runtime profiling data generation [devtools/etdump/etdump_flatcc.h:73-75](). It implements the `EventTracer` interface defined in `runtime/core/event_tracer.h` to log kernel dispatch events, record memory allocations, and capture intermediate tensors for numerical debugging [devtools/etdump/etdump_flatcc.h:79-125]().

Title: ETDump Profiling Core
```mermaid
graph LR
    subgraph "ETDumpGen (C++ Entity)"
        StartProf["start_profiling()"]
        EndProf["end_profiling()"]
        LogInt["log_intermediate_output_delegate()"]
        GetBuf["get_etdump_data()"]
    end
    
    subgraph "Data Storage"
        DataSink["DataSinkBase"]
        BufferSink["BufferDataSink"]
        FileSink["FileDataSink"]
    end
    
    StartProf --> GetBuf
    LogInt --> DataSink
    DataSink --> BufferSink
    DataSink --> FileSink
```
Sources: [devtools/etdump/etdump_flatcc.h:73-163](), [devtools/etdump/etdump_flatcc.cpp:111-143](), [runtime/core/event_tracer.h:20-50]()

### Framework Tax Analysis
Using parsing scripts such as `profiler/parse_profiler_results.py` and `profiler/profiler_results_cli.py`, engineers can analyze serialized ETDump traces to perform **framework tax analysis**. This measures the overhead introduced by the ExecuTorch runtime layer (e.g., operator dispatch, tensor metadata validation, memory planning overhead, and event tracing instrumentation) versus actual hardware computation time.

Sources: [devtools/etdump/etdump_flatcc.cpp:198-204](), [profiler/parse_profiler_results.py:1-50](), [profiler/profiler_results_cli.py:1-40]()

---

## 6. Benchmark Database Schema

Extracted performance indicators are stored according to the v3 artifacts schema (`v3/artifacts.json`). Key performance indicators (KPIs) tracked across devices and configurations include:
- `avg_inference_latency(ms)`: Average execution duration for a full model forward pass [.github/scripts/extract_benchmark_results.py:210]().
- `model_load_time(ms)`: Duration required to instantiate the `Program` and `Method` containers from `.pte` binaries [.github/scripts/extract_benchmark_results.py:199]().
- `peak_inference_mem_usage(mb)`: Peak resident set size (RSS) or physical memory consumed during inference execution [.github/scripts/extract_benchmark_results.py:214]().
- `token_per_sec`: Token generation throughput for Large Language Models.

Sources: [.github/scripts/extract_benchmark_results.py:183-220]()

---

# Page: Runtime Execution

# Runtime Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/native/extension/module/BUCK](backends/native/extension/module/BUCK)
- [backends/native/extension/module/MethodMetaBridge.cpp](backends/native/extension/module/MethodMetaBridge.cpp)
- [backends/native/extension/module/MethodMetaBridge.h](backends/native/extension/module/MethodMetaBridge.h)
- [backends/native/runtime/MethodMeta.cpp](backends/native/runtime/MethodMeta.cpp)
- [backends/native/runtime/TensorInfo.cpp](backends/native/runtime/TensorInfo.cpp)
- [backends/native/runtime/TensorInfo.h](backends/native/runtime/TensorInfo.h)
- [backends/native/runtime/test/MethodMetaTest.cpp](backends/native/runtime/test/MethodMetaTest.cpp)
- [devtools/size_analysis_tool/size_analysis_tool_test.py](devtools/size_analysis_tool/size_analysis_tool_test.py)
- [exir/passes/external_constants_pass.py](exir/passes/external_constants_pass.py)
- [extension/android/executorch_android/consumer-proguard-rules.pro](extension/android/executorch_android/consumer-proguard-rules.pro)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/Tensor.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/Tensor.kt)
- [extension/android/executorch_android/src/test/java/org/pytorch/executorch/EValueTest.kt](extension/android/executorch_android/src/test/java/org/pytorch/executorch/EValueTest.kt)
- [extension/android/executorch_android/src/test/java/org/pytorch/executorch/TensorTest.kt](extension/android/executorch_android/src/test/java/org/pytorch/executorch/TensorTest.kt)
- [runtime/backend/backend_execution_context.h](runtime/backend/backend_execution_context.h)
- [runtime/backend/backend_init_context.h](runtime/backend/backend_init_context.h)
- [runtime/backend/backend_option_context.h](runtime/backend/backend_option_context.h)
- [runtime/backend/backend_options_map.h](runtime/backend/backend_options_map.h)
- [runtime/backend/options.h](runtime/backend/options.h)
- [runtime/backend/targets.bzl](runtime/backend/targets.bzl)
- [runtime/backend/test/backend_init_context_test.cpp](runtime/backend/test/backend_init_context_test.cpp)
- [runtime/backend/test/backend_options_map_test.cpp](runtime/backend/test/backend_options_map_test.cpp)
- [runtime/backend/test/backend_options_test.cpp](runtime/backend/test/backend_options_test.cpp)
- [runtime/backend/test/targets.bzl](runtime/backend/test/targets.bzl)
- [runtime/core/portable_type/tensor_impl.h](runtime/core/portable_type/tensor_impl.h)
- [runtime/executor/method.cpp](runtime/executor/method.cpp)
- [runtime/executor/method.h](runtime/executor/method.h)
- [runtime/executor/method_meta.cpp](runtime/executor/method_meta.cpp)
- [runtime/executor/method_meta.h](runtime/executor/method_meta.h)
- [runtime/executor/test/CMakeLists.txt](runtime/executor/test/CMakeLists.txt)
- [runtime/executor/test/backend_integration_test.cpp](runtime/executor/test/backend_integration_test.cpp)
- [runtime/executor/test/method_meta_factory_test.cpp](runtime/executor/test/method_meta_factory_test.cpp)
- [runtime/executor/test/method_meta_test.cpp](runtime/executor/test/method_meta_test.cpp)
- [runtime/executor/test/method_test.cpp](runtime/executor/test/method_test.cpp)
- [runtime/executor/test/targets.bzl](runtime/executor/test/targets.bzl)
- [schema/targets.bzl](schema/targets.bzl)
- [test/end2end/exported_module.py](test/end2end/exported_module.py)
- [test/end2end/test_end2end.py](test/end2end/test_end2end.py)
- [test/models/export_delegated_program.py](test/models/export_delegated_program.py)
- [test/models/export_program.py](test/models/export_program.py)
- [test/models/generate_linear_out_bundled_program.py](test/models/generate_linear_out_bundled_program.py)
- [test/models/targets.bzl](test/models/targets.bzl)

</details>



## Purpose and Scope

The ExecuTorch runtime is a lightweight C++ library designed to execute exported PyTorch models on resource-constrained devices. It provides a consistent interface for program loading, method execution, and kernel dispatch while maintaining a minimal binary footprint through selective build and platform abstraction.

This page provides a high-level overview of the runtime execution system, which consists of:
- **Core Runtime**: The primary classes (`Program`, `Method`) that manage model lifecycle and state.
- **Vulkan Runtime**: A high-performance GPU backend implementation using a graph-based execution model.
- **Kernel Dispatch**: The mechanism for selecting and executing operator implementations via the `OperatorRegistry`.
- **Developer Tools**: Utilities for profiling (ETDump), debugging, and inspecting runtime behavior.

---

## Core Runtime Architecture

The core runtime is built around two primary entities: the `Program` and the `Method`.

### Program and Method Lifecycle

A `Program` represents a serialized ExecuTorch model loaded via a `DataLoader` [runtime/executor/method_test.cpp:48-60](). A `Method` is an executable unit within that program, corresponding to a Python function like `forward()`.

Diagram: Core Runtime Program Loading and Method Execution Flow
```mermaid
graph TD
    DataLoader["FileDataLoader::from()"] --> Program_load["Program::load()"]
    Program_load --> Method_load["Program::load_method()"]
    MemoryManager["ManagedMemoryManager"] -.-> Method_load
    Method_load --> EValue["EValue Table"]
    
    subgraph "Execution"
    Execute["Method::execute()"]
    BackendDelegate["BackendDelegate::Init()"]
    Execute --> BackendDelegate
    BackendDelegate --> BackendInterface["BackendInterface::execute()"]
    end
```
**Sources:** [runtime/executor/method.cpp:75-140](), [runtime/executor/test/method_test.cpp:45-61](), [runtime/executor/method.h:63-108]()

### Key Components

| Component | Description |
|-----------|-------------|
| `Program` | Manages the lifetime of serialized FlatBuffer data and handles segment loading. [runtime/executor/program.cpp:64-194]() |
| `Method` | Holds execution state, including the `EValue` table, instruction chains, and backend delegates. [runtime/executor/method.cpp:61-133]() |
| `BackendDelegate` | Manages runtime state and initialization for delegated subgraphs via `BackendInterface`. [runtime/executor/method.cpp:61-140]() |
| `DataLoader` | Abstract interface for reading program data (e.g., `FileDataLoader`, `BufferDataLoader`). [runtime/executor/test/backend_integration_test.cpp:168-207]() |
| `BackendInitContext` | Injects runtime information (allocator, event tracer, named data map) during delegate initialization. [runtime/backend/backend_init_context.h:35-54]() |
| `MethodMeta` | Provides access to method metadata like input/output tags and tensor shapes without loading the full method. [runtime/executor/method_meta.h:155-230]() |

For details, see [Core Runtime Architecture](#8.1).

---

## Vulkan Runtime Architecture

The Vulkan runtime provides a high-performance GPU execution path. Unlike the core runtime's instruction-based execution, the Vulkan backend uses a compute graph to represent operations as a dependency graph of GPU kernels.

Diagram: Vulkan Compute Graph and Execution Flow
```mermaid
graph LR
    subgraph "Host(CPU)"
    Input["InputTensor"]
    Staging["StagingBuffer"]
    end
    
    subgraph "Device(GPU)"
    vTensor["vTensorStorage"]
    Shader["ComputeShader"]
    Output["OutputTensor"]
    end
    
    Input -->|"memcpy"| Staging
    Staging -->|"PrepackNode"| vTensor
    vTensor -->|"ExecuteNode"| Shader
    Shader --> Output
```
**Sources:** [runtime/executor/method.cpp:167-172](), [runtime/backend/backend_init_context.h:60-71]()

### Features
- **vTensor**: Specialized tensor representation supporting Vulkan-specific memory layouts and storage types.
- **Shader Dispatch**: Uses specialized GLSL shaders for operations like NCHW-to-Image conversion and compute kernels.
- **Context Management**: Handles Vulkan instance, device, and queue management.

For details, see [Vulkan Runtime Architecture](#8.2).

---

## Kernel Registration and Dispatch

ExecuTorch uses a selective registration system to minimize binary size. Only the kernels required by a specific model are linked into the final binary via generated metadata.

### Dispatch Mechanism

When `Method::execute()` runs, it iterates through instructions that call into the operator registry.

| Entity | Role |
|--------|------|
| `OpFunction` | The C++ function signature for a kernel implementation (`void (*)(KernelRuntimeContext&, Span<EValue*>)`). [runtime/executor/method.h:53-53]() |
| `OperatorRegistry` | A registry mapping operator names (e.g., `aten::add.out`) to `OpFunction` pointers. [runtime/executor/method.cpp:29-29]() |
| `KernelRuntimeContext` | Provides kernels with access to error reporting and temporary memory allocation. [runtime/executor/method.cpp:28-28]() |

For details, see [Kernel Registration and Dispatch](#8.3).

---

## Developer Tools (DevTools)

The runtime is supported by a suite of tools for performance analysis, debugging, and model inspection.

### Observability Stack

Diagram: ETDump and Event Tracer Observability Flow
```mermaid
graph TD
    Runtime["Method::execute()"] --> EventTracer["EventTracer::record_event()"]
    EventTracer --> ETDump["etdump_flatcc.cpp"]
    ETDump -->|"Binary Log"| Inspector["Inspector Python API"]
    Inspector -->|"Dataframe"| User["Performance Analysis"]
```
**Sources:** [runtime/executor/method.cpp:19-33](), [runtime/backend/backend_init_context.h:65-71]()

### Key Tools
- **ETDump**: A lightweight binary format for recording runtime events and profiling data. [runtime/backend/backend_init_context.h:65-71]()
- **Inspector**: A Python library used to visualize ETDump logs and correlate performance with the original PyTorch model.
- **Bundled Program**: A utility for bundling test inputs and expected outputs with a `.pte` file for on-device verification. [test/models/targets.bzl:20-39]()
- **pte_tool**: Command-line utility for inspecting and validating `.pte` files.

For details, see [Developer Tools (DevTools)](#8.4).

---

## Platform Abstraction Layer (PAL)

To ensure portability across mobile, embedded, and DSP platforms, ExecuTorch abstracts OS-specific functionality through a Platform Abstraction Layer (PAL).

- **Logging**: Controlled via `ET_LOG` macros and platform-specific implementations. [runtime/executor/method.cpp:32-32]()
- **Memory**: Custom allocators like `PlatformMemoryAllocator` for specialized hardware memory pools. [runtime/executor/method.cpp:39-40]()
- **Compiler Utilities**: Macros for cross-compiler support (GCC, Clang, MSVC) and optimization hints (`ET_INLINE`, `ET_UNLIKELY`). [runtime/platform/compiler.h:27-31]()

**Sources:** [runtime/platform/compiler.h:25-35](), [runtime/executor/method.cpp:25-40]()

---

# Page: Core Runtime Architecture

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/check_c10_sync.sh](.ci/scripts/check_c10_sync.sh)
- [backends/native/extension/module/BUCK](backends/native/extension/module/BUCK)
- [backends/native/extension/module/MethodMetaBridge.cpp](backends/native/extension/module/MethodMetaBridge.cpp)
- [backends/native/extension/module/MethodMetaBridge.h](backends/native/extension/module/MethodMetaBridge.h)
- [backends/native/runtime/MethodMeta.cpp](backends/native/runtime/MethodMeta.cpp)
- [backends/native/runtime/TensorInfo.cpp](backends/native/runtime/TensorInfo.cpp)
- [backends/native/runtime/TensorInfo.h](backends/native/runtime/TensorInfo.h)
- [backends/native/runtime/test/MethodMetaTest.cpp](backends/native/runtime/test/MethodMetaTest.cpp)
- [codegen/tools/test/test_gen_oplist_real_model.py](codegen/tools/test/test_gen_oplist_real_model.py)
- [devtools/size_analysis_tool/size_analysis_tool_test.py](devtools/size_analysis_tool/size_analysis_tool_test.py)
- [exir/backend/test/demos/rpc/ExecutorBackend.cpp](exir/backend/test/demos/rpc/ExecutorBackend.cpp)
- [exir/passes/external_constants_pass.py](exir/passes/external_constants_pass.py)
- [exir/version.py](exir/version.py)
- [extension/android/executorch_android/consumer-proguard-rules.pro](extension/android/executorch_android/consumer-proguard-rules.pro)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/Tensor.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/Tensor.kt)
- [extension/android/executorch_android/src/test/java/org/pytorch/executorch/EValueTest.kt](extension/android/executorch_android/src/test/java/org/pytorch/executorch/EValueTest.kt)
- [extension/android/executorch_android/src/test/java/org/pytorch/executorch/TensorTest.kt](extension/android/executorch_android/src/test/java/org/pytorch/executorch/TensorTest.kt)
- [extension/data_loader/buffer_data_loader.h](extension/data_loader/buffer_data_loader.h)
- [extension/data_loader/file_data_loader.cpp](extension/data_loader/file_data_loader.cpp)
- [extension/data_loader/file_data_loader.h](extension/data_loader/file_data_loader.h)
- [extension/data_loader/file_descriptor_data_loader.cpp](extension/data_loader/file_descriptor_data_loader.cpp)
- [extension/data_loader/file_descriptor_data_loader.h](extension/data_loader/file_descriptor_data_loader.h)
- [extension/data_loader/shared_ptr_data_loader.h](extension/data_loader/shared_ptr_data_loader.h)
- [extension/data_loader/test/buffer_data_loader_test.cpp](extension/data_loader/test/buffer_data_loader_test.cpp)
- [extension/data_loader/test/file_data_loader_test.cpp](extension/data_loader/test/file_data_loader_test.cpp)
- [extension/data_loader/test/shared_ptr_data_loader_test.cpp](extension/data_loader/test/shared_ptr_data_loader_test.cpp)
- [extension/flat_tensor/flat_tensor_data_map.cpp](extension/flat_tensor/flat_tensor_data_map.cpp)
- [extension/flat_tensor/flat_tensor_data_map.h](extension/flat_tensor/flat_tensor_data_map.h)
- [extension/flat_tensor/serialize/flat_tensor_header.cpp](extension/flat_tensor/serialize/flat_tensor_header.cpp)
- [extension/flat_tensor/serialize/flat_tensor_header.h](extension/flat_tensor/serialize/flat_tensor_header.h)
- [extension/flat_tensor/serialize/serialize.cpp](extension/flat_tensor/serialize/serialize.cpp)
- [extension/flat_tensor/serialize/serialize.h](extension/flat_tensor/serialize/serialize.h)
- [extension/flat_tensor/serialize/targets.bzl](extension/flat_tensor/serialize/targets.bzl)
- [extension/flat_tensor/targets.bzl](extension/flat_tensor/targets.bzl)
- [extension/flat_tensor/test/flat_tensor_data_map_test.cpp](extension/flat_tensor/test/flat_tensor_data_map_test.cpp)
- [extension/flat_tensor/test/flat_tensor_header_test.cpp](extension/flat_tensor/test/flat_tensor_header_test.cpp)
- [extension/flat_tensor/test/targets.bzl](extension/flat_tensor/test/targets.bzl)
- [extension/flat_tensor/test/test_serialize.cpp](extension/flat_tensor/test/test_serialize.cpp)
- [extension/training/module/test/state_dict_util_test.cpp](extension/training/module/test/state_dict_util_test.cpp)
- [extension/training/module/test/targets.bzl](extension/training/module/test/targets.bzl)
- [kernels/optimized/lib_defs.bzl](kernels/optimized/lib_defs.bzl)
- [runtime/backend/backend_execution_context.h](runtime/backend/backend_execution_context.h)
- [runtime/backend/backend_init_context.h](runtime/backend/backend_init_context.h)
- [runtime/backend/backend_option_context.h](runtime/backend/backend_option_context.h)
- [runtime/backend/backend_options_map.h](runtime/backend/backend_options_map.h)
- [runtime/backend/options.h](runtime/backend/options.h)
- [runtime/backend/targets.bzl](runtime/backend/targets.bzl)
- [runtime/backend/test/backend_init_context_test.cpp](runtime/backend/test/backend_init_context_test.cpp)
- [runtime/backend/test/backend_options_map_test.cpp](runtime/backend/test/backend_options_map_test.cpp)
- [runtime/backend/test/backend_options_test.cpp](runtime/backend/test/backend_options_test.cpp)
- [runtime/backend/test/targets.bzl](runtime/backend/test/targets.bzl)
- [runtime/core/data_loader.h](runtime/core/data_loader.h)
- [runtime/core/freeable_buffer.h](runtime/core/freeable_buffer.h)
- [runtime/core/named_data_map.h](runtime/core/named_data_map.h)
- [runtime/core/portable_type/c10/README.md](runtime/core/portable_type/c10/README.md)
- [runtime/core/portable_type/c10/c10/macros/Export.h](runtime/core/portable_type/c10/c10/macros/Export.h)
- [runtime/core/portable_type/c10/c10/macros/Macros.h](runtime/core/portable_type/c10/c10/macros/Macros.h)
- [runtime/core/portable_type/c10/c10/targets.bzl](runtime/core/portable_type/c10/c10/targets.bzl)
- [runtime/core/portable_type/c10/c10/util/BFloat16-inl.h](runtime/core/portable_type/c10/c10/util/BFloat16-inl.h)
- [runtime/core/portable_type/c10/c10/util/BFloat16.h](runtime/core/portable_type/c10/c10/util/BFloat16.h)
- [runtime/core/portable_type/c10/c10/util/Half-inl.h](runtime/core/portable_type/c10/c10/util/Half-inl.h)
- [runtime/core/portable_type/c10/c10/util/Half.h](runtime/core/portable_type/c10/c10/util/Half.h)
- [runtime/core/portable_type/c10/c10/util/TypeSafeSignMath.h](runtime/core/portable_type/c10/c10/util/TypeSafeSignMath.h)
- [runtime/core/portable_type/c10/c10/util/bit_cast.h](runtime/core/portable_type/c10/c10/util/bit_cast.h)
- [runtime/core/portable_type/c10/c10/util/complex.h](runtime/core/portable_type/c10/c10/util/complex.h)
- [runtime/core/portable_type/c10/c10/util/floating_point_utils.h](runtime/core/portable_type/c10/c10/util/floating_point_utils.h)
- [runtime/core/portable_type/c10/c10/util/irange.h](runtime/core/portable_type/c10/c10/util/irange.h)
- [runtime/core/portable_type/c10/torch/headeronly/macros/Export.h](runtime/core/portable_type/c10/torch/headeronly/macros/Export.h)
- [runtime/core/portable_type/c10/torch/headeronly/targets.bzl](runtime/core/portable_type/c10/torch/headeronly/targets.bzl)
- [runtime/core/portable_type/tensor_impl.h](runtime/core/portable_type/tensor_impl.h)
- [runtime/core/test/freeable_buffer_test.cpp](runtime/core/test/freeable_buffer_test.cpp)
- [runtime/executor/method.cpp](runtime/executor/method.cpp)
- [runtime/executor/method.h](runtime/executor/method.h)
- [runtime/executor/method_meta.cpp](runtime/executor/method_meta.cpp)
- [runtime/executor/method_meta.h](runtime/executor/method_meta.h)
- [runtime/executor/program.cpp](runtime/executor/program.cpp)
- [runtime/executor/program.h](runtime/executor/program.h)
- [runtime/executor/pte_data_map.cpp](runtime/executor/pte_data_map.cpp)
- [runtime/executor/pte_data_map.h](runtime/executor/pte_data_map.h)
- [runtime/executor/targets.bzl](runtime/executor/targets.bzl)
- [runtime/executor/tensor_parser.h](runtime/executor/tensor_parser.h)
- [runtime/executor/tensor_parser_aten.cpp](runtime/executor/tensor_parser_aten.cpp)
- [runtime/executor/tensor_parser_exec_aten.cpp](runtime/executor/tensor_parser_exec_aten.cpp)
- [runtime/executor/tensor_parser_portable.cpp](runtime/executor/tensor_parser_portable.cpp)
- [runtime/executor/test/CMakeLists.txt](runtime/executor/test/CMakeLists.txt)
- [runtime/executor/test/backend_integration_test.cpp](runtime/executor/test/backend_integration_test.cpp)
- [runtime/executor/test/method_meta_factory_test.cpp](runtime/executor/test/method_meta_factory_test.cpp)
- [runtime/executor/test/method_meta_test.cpp](runtime/executor/test/method_meta_test.cpp)
- [runtime/executor/test/method_test.cpp](runtime/executor/test/method_test.cpp)
- [runtime/executor/test/program_test.cpp](runtime/executor/test/program_test.cpp)
- [runtime/executor/test/pte_data_map_test.cpp](runtime/executor/test/pte_data_map_test.cpp)
- [runtime/executor/test/targets.bzl](runtime/executor/test/targets.bzl)
- [runtime/executor/test/tensor_parser_aten_test.cpp](runtime/executor/test/tensor_parser_aten_test.cpp)
- [runtime/executor/test/tensor_parser_test.cpp](runtime/executor/test/tensor_parser_test.cpp)
- [runtime/executor/test/test_backend_compiler_lib.cpp](runtime/executor/test/test_backend_compiler_lib.cpp)
- [runtime/executor/test/test_backend_with_delegate_mapping.cpp](runtime/executor/test/test_backend_with_delegate_mapping.cpp)
- [runtime/platform/compat_unistd.h](runtime/platform/compat_unistd.h)
- [runtime/platform/compiler.h](runtime/platform/compiler.h)
- [runtime/platform/log.bzl](runtime/platform/log.bzl)
- [runtime/platform/targets.bzl](runtime/platform/targets.bzl)
- [schema/targets.bzl](schema/targets.bzl)
- [schema/test/test_schema.py](schema/test/test_schema.py)
- [shim_et/xplat/executorch/kernels/optimized/lib_defs.bzl](shim_et/xplat/executorch/kernels/optimized/lib_defs.bzl)
- [test/end2end/exported_module.py](test/end2end/exported_module.py)
- [test/end2end/test_end2end.py](test/end2end/test_end2end.py)
- [test/models/export_delegated_program.py](test/models/export_delegated_program.py)
- [test/models/export_program.py](test/models/export_program.py)
- [test/models/generate_linear_out_bundled_program.py](test/models/generate_linear_out_bundled_program.py)
- [test/models/targets.bzl](test/models/targets.bzl)
- [test/size_test.cpp](test/size_test.cpp)
- [tools/buck/constraints/BUCK](tools/buck/constraints/BUCK)

</details>



The ExecuTorch C++ runtime is designed for high-performance, memory-efficient inference on resource-constrained devices. It follows a layered architecture that separates program loading, memory management, instruction dispatch, and hardware-specific execution.

## 1. High-Level Execution Flow

The runtime lifecycle begins with a `.pte` file (a FlatBuffer-serialized program) and progresses through loading, method initialization, memory resolution, and iterative instruction execution.

### 1.1 Data Flow Diagram
The following diagram illustrates the transition from serialized file storage to executable runtime entities.

**Program to Method Initialization Flow**
```mermaid
graph TD
    subgraph "Storage_Space"
        PTE[".pte File (FlatBuffer)"]
    end

    subgraph "Code_Entity_Space"
        DL["DataLoader (mmap/file/buffer)"]
        PROG["Program::load()"]
        METH["Program::load_method()"]
        MM["MemoryManager"]
        HA["HierarchicalAllocator"]
        VALS["EValue Table (values_)"]
        OPS["Chain Execution"]
    end

    PTE -->|Wraps| DL
    DL -->|Provides Buffer| PROG
    PROG -->|Parses Schema| METH
    MM -->|Provides Arenas| HA
    HA -->|Backs| VALS
    METH -->|Initializes| VALS
    VALS -->|Input to| OPS
```
Sources: [runtime/executor/program.cpp:73-144](), [runtime/executor/method.cpp:68-108]()

---

## 2. Program and Method Classes

### 2.1 Program Class
The `Program` class is the primary entry point for loading ExecuTorch models. It acts as a container for the serialized model data and provides access to individual execution plans (methods).

*   **`Program::load(DataLoader*, Verification)`**: Validates the FlatBuffer header and magic identifier [runtime/executor/program.cpp:146-174](). It parses the `ExtendedHeader` to determine segment offsets for constant data and program size [runtime/executor/program.cpp:73-133]().
*   **`Program::load_method(const char* method_name, MemoryManager*, ...)`**: Instantiates a `Method` object by looking up the execution plan within the FlatBuffer schema [runtime/executor/program.cpp:56-69]().

### 2.2 Method Class
A `Method` represents an executable function (such as `forward`). It holds the runtime state required for execution, including the value table (`values_`), backend delegates, and operator chains.

*   **Value Table**: A central array of `EValue` objects representing all tensors, scalars, and lists used by the method [runtime/executor/method.h]().
*   **`set_input()` / `get_output()`**: APIs for moving data into and out of the runtime [runtime/executor/method.h]().
*   **`execute()`**: Iterates through instruction chains, calling kernel functions or backend delegates. It enforces an infinite-loop guard controlled by `ET_MAX_INSTRUCTIONS` (defaulting to 10,000,000 instructions) [runtime/executor/method.cpp:41-53]().

### 2.3 BackendDelegate Runtime State
The internal `BackendDelegate` class manages the initialization, lifetime, and execution of delegated subgraphs [runtime/executor/method.cpp:61-172](). It resolves registered backend classes via `get_backend_class()` [runtime/executor/method.cpp:84](), loads processed execution blobs, populates compile specs, and invokes the backend's `init()` and `execute()` lifecycle hooks [runtime/executor/method.cpp:104-171]().

Sources: [runtime/executor/program.h](), [runtime/executor/method.h](), [runtime/executor/program.cpp:73-174](), [runtime/executor/method.cpp:41-172]()

---

## 3. EValue and Tensor Representation

### 3.1 EValue (Executor Value)
`EValue` is a tagged union used to represent all runtime types (Tensor, Int, Double, Bool, String, and lists of these types) [runtime/core/evalue.h](). It relies on a `Tag` enum to identify the active union member [runtime/executor/method_meta.cpp:92-123]().

### 3.2 Tensor Parsing and Layout Validation
The runtime uses `tensor_parser_exec_aten.cpp` to convert FlatBuffer tensor metadata into live `Tensor` objects and validate tensor lists or layouts [runtime/executor/tensor_parser_exec_aten.cpp:47-141]().

*   **Memory Planned Tensors**: Resolved via `getMemPlannedPtr()`, which computes absolute addresses using a `HierarchicalAllocator`, memory ID, and low/high offset components [runtime/executor/tensor_parser_exec_aten.cpp:163-182]().
*   **External Data**: Tensors can point to data outside the primary FlatBuffer file (such as weights stored separately) using `NamedDataMap` or flat tensor data maps [runtime/executor/tensor_parser_exec_aten.cpp:145-152]().
*   **Layout Verification**: `validateTensorLayout()` ensures scalar type consistency, dimensionality, shape sizes, and dimension orders match expected parameters [runtime/executor/tensor_parser_exec_aten.cpp:93-140]().

Sources: [runtime/core/evalue.h](), [runtime/executor/tensor_parser_exec_aten.cpp:47-182](), [runtime/executor/method_meta.cpp:92-123]()

---

## 4. Memory Management

ExecuTorch uses a pre-allocated memory strategy to avoid runtime heap allocations.

### 4.1 MemoryManager and Allocators
*   **`MemoryManager`**: A container holding distinct memory allocators:
    1.  **Method Allocator**: Allocates runtime metadata, internal lists, and the `EValue` table [runtime/executor/tensor_parser_exec_aten.cpp:54-64]().
    2.  **Planned Memory (HierarchicalAllocator)**: Backs tensor storage whose lifetimes and offsets were pre-calculated at export time [runtime/executor/tensor_parser_exec_aten.cpp:163-182]().
    3.  **Temp Allocator**: Used for transient kernel allocations.
*   **`HierarchicalAllocator`**: Manages multiple memory arenas, resolving `(memory_id, offset)` pairs to absolute physical memory locations [runtime/executor/tensor_parser_exec_aten.cpp:163-182]().

Sources: [runtime/executor/memory_manager.h](), [runtime/executor/tensor_parser_exec_aten.cpp:54-182]()

---

## 5. DataLoader, NamedDataMap, and FlatTensor Data Maps

### 5.1 DataLoader
The `DataLoader` interface abstracts how model buffers are read from disk, memory, or mapped files.
*   **`FileDataLoader`**: Standard C++ file-based loader [runtime/executor/test/program_test.cpp:51-53]().
*   **`BufferDataLoader`**: Wraps an in-memory buffer [runtime/executor/test/program_test.cpp:198]().
*   **`MmapDataLoader`**: Uses `mmap` for zero-copy file mapping and OS demand paging.

### 5.2 NamedDataMap and FlatTensor Data Maps
External weights and constants are mapped using `NamedDataMap` or `FlatTensorDataMap`. `FlatTensorDataMap` parses serialized `.ptd` files containing named data segments, validating segment indices, boundaries, offsets, and tensor layouts against safety checks [extension/flat_tensor/flat_tensor_data_map.cpp:51-190]().

Sources: [runtime/core/data_loader.h](), [runtime/core/named_data_map.h](), [extension/flat_tensor/flat_tensor_data_map.cpp:51-190](), [runtime/executor/test/program_test.cpp:51-53]()

---

## 6. c10 / portable_type Layer and Platform Abstraction Layer (PAL)

### 6.1 c10 / portable_type Layer
ExecuTorch maintains compatibility with PyTorch data types through lightweight header libraries (`aten_headers_for_executorch`, `c10`) defined in build configurations such as `runtime/core/portable_type/c10/c10/targets.bzl` [runtime/core/portable_type/c10/c10/targets.bzl:61-100](). This layer supplies core numeric types (`Half`, `BFloat16`, complex numbers) and utility headers (`irange.h`, `safe_numerics.h`) without requiring full libtorch [runtime/core/portable_type/c10/c10/targets.bzl:102-139]().

### 6.2 Platform Abstraction Layer (PAL)
The PAL provides a unified interface for system-level services across diverse hardware targets.

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Inlining** | `ET_INLINE` | Compiler-specific force-inline macros [runtime/platform/compiler.h]() |
| **Attributes** | `ET_NODISCARD` | Standardized C++ nodiscard attribute aliases [runtime/platform/compiler.h]() |
| **Logging** | `ET_LOG` | Standardized logging macros across platforms [runtime/executor/program.cpp:130]() |
| **Profiling** | `EXECUTORCH_SCOPE_PROF` | Integration with execution profilers [runtime/executor/program.cpp:76]() |
| **Memory** | `PlatformMemoryAllocator` | Default heap memory allocator [runtime/executor/method.cpp:39]() |

Sources: [runtime/core/portable_type/c10/c10/targets.bzl:61-139](), [runtime/platform/compiler.h](), [runtime/executor/program.cpp:76-130](), [runtime/executor/method.cpp:39]()

---

## 7. BackendInterface Architecture

ExecuTorch delegates subgraphs to hardware accelerators using the `BackendInterface` [runtime/backend/interface.h]().

### 7.1 Lifecycle Hooks
1.  **`init()`**: Invoked when loading a method. Receives backend-specific compiled payloads and `CompileSpec` entries, returning a `DelegateHandle*` [runtime/executor/method.cpp:125-128]().
2.  **`execute()`**: Invoked during inference to execute the delegated subgraph with argument values [runtime/executor/method.cpp:167-172]().
3.  **`destroy()`**: Cleans up hardware resources associated with the delegate handle when the method is destroyed [runtime/executor/method.cpp:142-145]().

Sources: [runtime/backend/interface.h](), [runtime/executor/method.cpp:125-172]()

---

## 8. Code Entity Relationships

The following class diagram illustrates the primary runtime classes, data structures, and their structural relationships.

**Runtime Entity Mapping**
```mermaid
classDiagram
    class Program {
        +load(DataLoader)
        +load_method(name)
        -executorch_flatbuffer::Program* internal_program_
    }
    class Method {
        +execute()
        +set_input(EValue)
        +get_output()
        -EValue* values_
        -BackendDelegate* delegates_
    }
    class EValue {
        +Tag tag
        +union payload
    }
    class TensorImpl {
        +ScalarType type_
        +int32_t dim_
        +void* data_
    }
    class BackendInterface {
        <<interface>>
        +init()
        +execute()
        +destroy()
    }

    Program "1" *-- "many" Method : creates
    Method "1" *-- "many" EValue : owns values_ table
    EValue "1" o-- "0..1" TensorImpl : can wrap
    Method "1" *-- "many" BackendInterface : delegates via BackendDelegate
```
Sources: [runtime/executor/program.h](), [runtime/executor/method.h](), [runtime/core/evalue.h](), [runtime/core/portable_type/tensor_impl.h](), [runtime/backend/interface.h]()

---

# Page: Vulkan Runtime Architecture

# Vulkan Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/test-cuda-build.sh](.ci/scripts/test-cuda-build.sh)
- [.ci/scripts/tests/test_cuda_workflow.py](.ci/scripts/tests/test_cuda_workflow.py)
- [backends/cuda/runtime/platform/platform.cpp](backends/cuda/runtime/platform/platform.cpp)
- [backends/vulkan/CMakeLists.txt](backends/vulkan/CMakeLists.txt)
- [backends/vulkan/cmake/ShaderLibrary.cmake](backends/vulkan/cmake/ShaderLibrary.cmake)
- [backends/vulkan/runtime/ResolveLayouts.cpp](backends/vulkan/runtime/ResolveLayouts.cpp)
- [backends/vulkan/runtime/ResolveLayouts.h](backends/vulkan/runtime/ResolveLayouts.h)
- [backends/vulkan/runtime/VulkanBackend.cpp](backends/vulkan/runtime/VulkanBackend.cpp)
- [backends/vulkan/runtime/api/Context.cpp](backends/vulkan/runtime/api/Context.cpp)
- [backends/vulkan/runtime/api/Context.h](backends/vulkan/runtime/api/Context.h)
- [backends/vulkan/runtime/api/containers/ParamsBuffer.h](backends/vulkan/runtime/api/containers/ParamsBuffer.h)
- [backends/vulkan/runtime/api/containers/Tensor.cpp](backends/vulkan/runtime/api/containers/Tensor.cpp)
- [backends/vulkan/runtime/api/containers/Tensor.h](backends/vulkan/runtime/api/containers/Tensor.h)
- [backends/vulkan/runtime/gen_vulkan_spv.py](backends/vulkan/runtime/gen_vulkan_spv.py)
- [backends/vulkan/runtime/graph/ComputeGraph.cpp](backends/vulkan/runtime/graph/ComputeGraph.cpp)
- [backends/vulkan/runtime/graph/ComputeGraph.h](backends/vulkan/runtime/graph/ComputeGraph.h)
- [backends/vulkan/runtime/graph/GraphConfig.cpp](backends/vulkan/runtime/graph/GraphConfig.cpp)
- [backends/vulkan/runtime/graph/GraphConfig.h](backends/vulkan/runtime/graph/GraphConfig.h)
- [backends/vulkan/runtime/graph/Logging.cpp](backends/vulkan/runtime/graph/Logging.cpp)
- [backends/vulkan/runtime/graph/Logging.h](backends/vulkan/runtime/graph/Logging.h)
- [backends/vulkan/runtime/graph/containers/Constant.cpp](backends/vulkan/runtime/graph/containers/Constant.cpp)
- [backends/vulkan/runtime/graph/containers/Constant.h](backends/vulkan/runtime/graph/containers/Constant.h)
- [backends/vulkan/runtime/graph/containers/PushConstantData.cpp](backends/vulkan/runtime/graph/containers/PushConstantData.cpp)
- [backends/vulkan/runtime/graph/containers/PushConstantData.h](backends/vulkan/runtime/graph/containers/PushConstantData.h)
- [backends/vulkan/runtime/graph/ops/BlitNode.cpp](backends/vulkan/runtime/graph/ops/BlitNode.cpp)
- [backends/vulkan/runtime/graph/ops/DispatchNode.cpp](backends/vulkan/runtime/graph/ops/DispatchNode.cpp)
- [backends/vulkan/runtime/graph/ops/DispatchNode.h](backends/vulkan/runtime/graph/ops/DispatchNode.h)
- [backends/vulkan/runtime/graph/ops/DynamicDispatchNode.cpp](backends/vulkan/runtime/graph/ops/DynamicDispatchNode.cpp)
- [backends/vulkan/runtime/graph/ops/DynamicDispatchNode.h](backends/vulkan/runtime/graph/ops/DynamicDispatchNode.h)
- [backends/vulkan/runtime/graph/ops/ExecuteNode.cpp](backends/vulkan/runtime/graph/ops/ExecuteNode.cpp)
- [backends/vulkan/runtime/graph/ops/ExecuteNode.h](backends/vulkan/runtime/graph/ops/ExecuteNode.h)
- [backends/vulkan/runtime/graph/ops/PrepackNode.cpp](backends/vulkan/runtime/graph/ops/PrepackNode.cpp)
- [backends/vulkan/runtime/graph/ops/PrepackNode.h](backends/vulkan/runtime/graph/ops/PrepackNode.h)
- [backends/vulkan/runtime/graph/ops/glsl/gemm/linear/qw/q4gsw/q4gsw_linear_gemv_coop__w_4x8.glsl](backends/vulkan/runtime/graph/ops/glsl/gemm/linear/qw/q4gsw/q4gsw_linear_gemv_coop__w_4x8.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/gemm/linear/qw/q4gsw/q4gsw_linear_gemv_coop__w_4x8.yaml](backends/vulkan/runtime/graph/ops/glsl/gemm/linear/qw/q4gsw/q4gsw_linear_gemv_coop__w_4x8.yaml)
- [backends/vulkan/runtime/graph/ops/glsl/tan.glsl](backends/vulkan/runtime/graph/ops/glsl/tan.glsl)
- [backends/vulkan/runtime/graph/ops/glsl/tan.yaml](backends/vulkan/runtime/graph/ops/glsl/tan.yaml)
- [backends/vulkan/runtime/graph/ops/impl/Tan.cpp](backends/vulkan/runtime/graph/ops/impl/Tan.cpp)
- [backends/vulkan/runtime/graph/ops/impl/gemm/linear/qw/q4gsw/Q4gswLinear.cpp](backends/vulkan/runtime/graph/ops/impl/gemm/linear/qw/q4gsw/Q4gswLinear.cpp)
- [backends/vulkan/runtime/utils/StorageUtils.cpp](backends/vulkan/runtime/utils/StorageUtils.cpp)
- [backends/vulkan/runtime/utils/StorageUtils.h](backends/vulkan/runtime/utils/StorageUtils.h)
- [backends/vulkan/runtime/utils/VecUtils.h](backends/vulkan/runtime/utils/VecUtils.h)
- [backends/vulkan/runtime/vk_api/Adapter.cpp](backends/vulkan/runtime/vk_api/Adapter.cpp)
- [backends/vulkan/runtime/vk_api/Adapter.h](backends/vulkan/runtime/vk_api/Adapter.h)
- [backends/vulkan/runtime/vk_api/Command.cpp](backends/vulkan/runtime/vk_api/Command.cpp)
- [backends/vulkan/runtime/vk_api/Command.h](backends/vulkan/runtime/vk_api/Command.h)
- [backends/vulkan/runtime/vk_api/Descriptor.cpp](backends/vulkan/runtime/vk_api/Descriptor.cpp)
- [backends/vulkan/runtime/vk_api/Descriptor.h](backends/vulkan/runtime/vk_api/Descriptor.h)
- [backends/vulkan/runtime/vk_api/Device.cpp](backends/vulkan/runtime/vk_api/Device.cpp)
- [backends/vulkan/runtime/vk_api/Device.h](backends/vulkan/runtime/vk_api/Device.h)
- [backends/vulkan/runtime/vk_api/Exception.cpp](backends/vulkan/runtime/vk_api/Exception.cpp)
- [backends/vulkan/runtime/vk_api/Exception.h](backends/vulkan/runtime/vk_api/Exception.h)
- [backends/vulkan/runtime/vk_api/Pipeline.cpp](backends/vulkan/runtime/vk_api/Pipeline.cpp)
- [backends/vulkan/runtime/vk_api/Pipeline.h](backends/vulkan/runtime/vk_api/Pipeline.h)
- [backends/vulkan/runtime/vk_api/Runtime.cpp](backends/vulkan/runtime/vk_api/Runtime.cpp)
- [backends/vulkan/runtime/vk_api/Runtime.h](backends/vulkan/runtime/vk_api/Runtime.h)
- [backends/vulkan/runtime/vk_api/Shader.cpp](backends/vulkan/runtime/vk_api/Shader.cpp)
- [backends/vulkan/runtime/vk_api/Shader.h](backends/vulkan/runtime/vk_api/Shader.h)
- [backends/vulkan/runtime/vk_api/memory/Buffer.cpp](backends/vulkan/runtime/vk_api/memory/Buffer.cpp)
- [backends/vulkan/runtime/vk_api/memory/Buffer.h](backends/vulkan/runtime/vk_api/memory/Buffer.h)
- [backends/vulkan/runtime/vk_api/memory/Image.cpp](backends/vulkan/runtime/vk_api/memory/Image.cpp)
- [backends/vulkan/runtime/vk_api/memory/Image.h](backends/vulkan/runtime/vk_api/memory/Image.h)
- [backends/vulkan/runtime/vk_api/memory/vma_api.cpp](backends/vulkan/runtime/vk_api/memory/vma_api.cpp)
- [backends/vulkan/runtime/vk_api/memory/vma_api.h](backends/vulkan/runtime/vk_api/memory/vma_api.h)
- [backends/vulkan/serialization/schema.fbs](backends/vulkan/serialization/schema.fbs)
- [backends/vulkan/serialization/vulkan_graph_schema.py](backends/vulkan/serialization/vulkan_graph_schema.py)
- [backends/vulkan/targets.bzl](backends/vulkan/targets.bzl)
- [backends/vulkan/test/CMakeLists.txt](backends/vulkan/test/CMakeLists.txt)
- [backends/vulkan/test/compute_api_tests.bzl](backends/vulkan/test/compute_api_tests.bzl)
- [backends/vulkan/test/op_tests/CMakeLists.txt](backends/vulkan/test/op_tests/CMakeLists.txt)
- [backends/vulkan/test/op_tests/generate_op_correctness_tests.py](backends/vulkan/test/op_tests/generate_op_correctness_tests.py)
- [backends/vulkan/test/op_tests/sdpa_av_test.cpp](backends/vulkan/test/op_tests/sdpa_av_test.cpp)
- [backends/vulkan/test/scripts/test_model.sh](backends/vulkan/test/scripts/test_model.sh)
- [backends/vulkan/test/scripts/test_op.sh](backends/vulkan/test/scripts/test_op.sh)
- [backends/vulkan/test/vulkan_compute_api_test.cpp](backends/vulkan/test/vulkan_compute_api_test.cpp)
- [examples/vulkan/__init__.py](examples/vulkan/__init__.py)
- [install_utils.py](install_utils.py)
- [schema/CMakeLists.txt](schema/CMakeLists.txt)

</details>



## Purpose and Scope
This document describes the runtime execution architecture of the `executorch` Vulkan backend, detailing how compiled models are executed on GPU hardware. It covers the core `ComputeGraph` class [backends/vulkan/runtime/graph/ComputeGraph.h:166](), tensor representations (`vTensor` and `vTensorStorage`) [backends/vulkan/runtime/api/containers/Tensor.h:126](), node execution abstractions (`PrepackNode`, `ExecuteNode`, `DispatchNode`) [backends/vulkan/runtime/graph/ComputeGraph.h:190](), data staging operations, Vulkan API context management (`Context`, `Adapter`, `Device`, `Runtime`), and the SPIR-V shader compilation and dispatch system.

Sources: [backends/vulkan/runtime/graph/ComputeGraph.h:166](), [backends/vulkan/runtime/api/containers/Tensor.h:126](), [backends/vulkan/runtime/graph/ComputeGraph.h:190]()

## ComputeGraph Overview
The `ComputeGraph` class is the central orchestrator for executing Vulkan models in graph mode [backends/vulkan/runtime/graph/ComputeGraph.h:158](). Unlike eager execution where command buffers are built on every invocation, `ComputeGraph` parses operations once during initialization, pre-encodes command buffers, and reuses them across inference cycles.

### Diagram: ComputeGraph Code Entity Architecture
```mermaid
graph TB
    subgraph ComputeGraphSpace ["ComputeGraph Entity Space"]
        ComputeGraph["vkcompute::ComputeGraph"] --> Context["vkcompute::api::Context"]
        ComputeGraph --> Values["std::vector<vkcompute::Value> values_"]
        ComputeGraph --> SharedObjects["std::vector<vkcompute::SharedObject> shared_objects_"]
        ComputeGraph --> PrepackNodes["std::vector<std::unique_ptr<PrepackNode>> prepack_nodes_"]
        ComputeGraph --> ExecuteNodes["std::vector<std::unique_ptr<ExecuteNode>> execute_nodes_"]
        ComputeGraph --> Inputs["std::vector<IOValueRef> inputs_"]
        ComputeGraph --> Outputs["std::vector<IOValueRef> outputs_"]
        ComputeGraph --> ParamUBOs["std::vector<vkcompute::api::ParamsBuffer> param_ubos_"]
    end

    subgraph NodeSpace ["Node and Value Subsystems"]
        PrepackNodes --> PrepackNode["vkcompute::PrepackNode"]
        ExecuteNodes --> ExecuteNode["vkcompute::ExecuteNode"]
        ExecuteNodes --> DispatchNode["vkcompute::DispatchNode"]
        Values --> VTensor["vkcompute::api::vTensor"]
    end
```
Sources: [backends/vulkan/runtime/graph/ComputeGraph.h:166-194](), [backends/vulkan/runtime/graph/ComputeGraph.cpp:140-183]()

## Vulkan API Context and Resource Management
The runtime abstraction hierarchy follows a clean separation from physical hardware up to graph execution threads: `Runtime` manages physical devices, `Adapter` wraps physical devices and logical device states (`VkDevice`), `Device` handles device-level abstractions, and `Context` manages command buffers, descriptor sets, and query pools per execution thread.

### Diagram: Vulkan API Hierarchy Code Space
```mermaid
graph TB
    subgraph APIHierarchy ["Vulkan API Hierarchy Space"]
        Runtime["vkcompute::vkapi::Runtime"] --> Adapter["vkcompute::vkapi::Adapter"]
        Adapter --> Device["vkcompute::vkapi::DeviceHandle"]
        Adapter --> Allocator["vkcompute::vkapi::Allocator"]
        Adapter --> Caches["ShaderCache / PipelineLayoutCache / ComputePipelineCache"]
        Context["vkcompute::api::Context"] --> AdapterRef["vkapi::Adapter* adapter_p_"]
        Context --> CommandPool["vkcompute::vkapi::CommandPool"]
        Context --> DescriptorPool["vkcompute::vkapi::DescriptorPool"]
        Context --> QueryPool["vkcompute::vkapi::QueryPool"]
    end
```
Sources: [backends/vulkan/runtime/vk_api/Adapter.h:53-111](), [backends/vulkan/runtime/api/Context.h:27-65](), [backends/vulkan/runtime/api/Context.cpp:27-52]()

## Value System and Tensor Representation
Values in the graph are managed via `Value` wrappers and referenced by `ValueRef`. For tensors, the runtime uses `api::vTensor` backed by `vTensorStorage` [backends/vulkan/runtime/api/containers/Tensor.h:126]().

### vTensorStorage and PackedDimInfo
`vTensorStorage` manages underlying GPU memory as either texture images (`vkapi::VulkanImage`) or buffers (`vkapi::VulkanBuffer`) [backends/vulkan/runtime/api/containers/Tensor.h:166-167](). `PackedDimInfo` defines layout strides, block sizes, and padding [backends/vulkan/runtime/api/containers/Tensor.h:60-110]().

Sources: [backends/vulkan/runtime/api/containers/Tensor.h:60-193](), [backends/vulkan/runtime/api/containers/Tensor.cpp:17-139]()

## Node Execution System
Operations in `ComputeGraph` are represented by execution nodes:
- **`PrepackNode`**: Transfers constant weights/biases from host memory (`TensorRef`) to device memory during initialization [backends/vulkan/runtime/graph/ops/PrepackNode.h:26-59]().
- **`ExecuteNode`**: Base class for runtime execution units, managing argument groups (`args_`) and shape resizing functions (`resize_fn_`) [backends/vulkan/runtime/graph/ops/ExecuteNode.h:42-97]().
- **`DispatchNode`**: Specialized execution node responsible for dispatching compute shaders with bound descriptor sets and push constants [backends/vulkan/runtime/graph/ops/DispatchNode.h:1-50]().

Sources: [backends/vulkan/runtime/graph/ops/PrepackNode.h:26-59](), [backends/vulkan/runtime/graph/ops/ExecuteNode.h:42-97](), [backends/vulkan/runtime/graph/ops/DispatchNode.h:1-50]()

## Staging Operations and Data Flow
Staging buffers facilitate CPU-GPU data exchange. Input tensors are copied from host to staging buffers and converted via staging shaders (`nchw_to_tensor`), while outputs use inverse shaders (`tensor_to_nchw`) before host retrieval [backends/vulkan/runtime/graph/ops/impl/Staging.cpp:39-160]().

Sources: [backends/vulkan/runtime/graph/ops/impl/Staging.cpp:1-160]()

## Shader Dispatch and SPIR-V Codegen System
Shaders are written in GLSL and compiled to SPIR-V binaries via `gen_vulkan_spv.py` and `ShaderLibrary.cmake` [backends/vulkan/runtime/gen_vulkan_spv.py:1-40](), [backends/vulkan/cmake/ShaderLibrary.cmake:62-114](). At runtime, `Context::get_descriptor_set()` retrieves pipeline layouts, binds descriptors, and submits dispatches [backends/vulkan/runtime/api/Context.cpp:129-209]().

Sources: [backends/vulkan/runtime/gen_vulkan_spv.py:1-240](), [backends/vulkan/cmake/ShaderLibrary.cmake:62-114](), [backends/vulkan/runtime/api/Context.cpp:129-209]()

---

# Page: Kernel Registration and Dispatch

# Kernel Registration and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/cortex_m/test/ops/test_conv.py](backends/cortex_m/test/ops/test_conv.py)
- [configurations/CMakeLists.txt](configurations/CMakeLists.txt)
- [exir/BUCK](exir/BUCK)
- [exir/banked_memory_planning.py](exir/banked_memory_planning.py)
- [exir/emit/_emit_program.py](exir/emit/_emit_program.py)
- [exir/emit/_emitter.py](exir/emit/_emitter.py)
- [exir/emit/test/test_emit.py](exir/emit/test/test_emit.py)
- [exir/inplace_aliasing.py](exir/inplace_aliasing.py)
- [exir/memory_planning.py](exir/memory_planning.py)
- [exir/passes/executorch_prim_ops_registry.py](exir/passes/executorch_prim_ops_registry.py)
- [exir/passes/memory_planning_pass.py](exir/passes/memory_planning_pass.py)
- [exir/passes/spec_prop_pass.py](exir/passes/spec_prop_pass.py)
- [exir/tests/test_banked_memory_planning.py](exir/tests/test_banked_memory_planning.py)
- [exir/tests/test_memory_planning.py](exir/tests/test_memory_planning.py)
- [extension/kernel_util/test/make_boxed_from_unboxed_functor_test.cpp](extension/kernel_util/test/make_boxed_from_unboxed_functor_test.cpp)
- [kernels/aten/functions.yaml](kernels/aten/functions.yaml)
- [kernels/aten/targets.bzl](kernels/aten/targets.bzl)
- [kernels/optimized/CMakeLists.txt](kernels/optimized/CMakeLists.txt)
- [kernels/optimized/cpu/op_linear.cpp](kernels/optimized/cpu/op_linear.cpp)
- [kernels/optimized/cpu/op_native_layer_norm.cpp](kernels/optimized/cpu/op_native_layer_norm.cpp)
- [kernels/optimized/cpu/targets.bzl](kernels/optimized/cpu/targets.bzl)
- [kernels/optimized/optimized.yaml](kernels/optimized/optimized.yaml)
- [kernels/optimized/targets.bzl](kernels/optimized/targets.bzl)
- [kernels/optimized/test/targets.bzl](kernels/optimized/test/targets.bzl)
- [kernels/optimized/utils/math_utils.h](kernels/optimized/utils/math_utils.h)
- [kernels/portable/CMakeLists.txt](kernels/portable/CMakeLists.txt)
- [kernels/portable/cpu/op_as_strided_copy.cpp](kernels/portable/cpu/op_as_strided_copy.cpp)
- [kernels/portable/cpu/op_avg_pool1d.cpp](kernels/portable/cpu/op_avg_pool1d.cpp)
- [kernels/portable/cpu/op_convolution.cpp](kernels/portable/cpu/op_convolution.cpp)
- [kernels/portable/cpu/op_native_group_norm.cpp](kernels/portable/cpu/op_native_group_norm.cpp)
- [kernels/portable/cpu/op_native_layer_norm.cpp](kernels/portable/cpu/op_native_layer_norm.cpp)
- [kernels/portable/cpu/util/CMakeLists.txt](kernels/portable/cpu/util/CMakeLists.txt)
- [kernels/portable/cpu/util/kernel_ops_util.cpp](kernels/portable/cpu/util/kernel_ops_util.cpp)
- [kernels/portable/cpu/util/kernel_ops_util.h](kernels/portable/cpu/util/kernel_ops_util.h)
- [kernels/portable/cpu/util/normalization_ops_util.h](kernels/portable/cpu/util/normalization_ops_util.h)
- [kernels/portable/functions.yaml](kernels/portable/functions.yaml)
- [kernels/prim_ops/et_copy_index.cpp](kernels/prim_ops/et_copy_index.cpp)
- [kernels/prim_ops/et_view.cpp](kernels/prim_ops/et_view.cpp)
- [kernels/prim_ops/register_prim_ops.cpp](kernels/prim_ops/register_prim_ops.cpp)
- [kernels/prim_ops/targets.bzl](kernels/prim_ops/targets.bzl)
- [kernels/prim_ops/test/prim_ops_test.cpp](kernels/prim_ops/test/prim_ops_test.cpp)
- [kernels/quantized/CMakeLists.txt](kernels/quantized/CMakeLists.txt)
- [kernels/quantized/targets.bzl](kernels/quantized/targets.bzl)
- [kernels/test/CMakeLists.txt](kernels/test/CMakeLists.txt)
- [kernels/test/op_avg_pool1d_test.cpp](kernels/test/op_avg_pool1d_test.cpp)
- [kernels/test/op_convolution_test.cpp](kernels/test/op_convolution_test.cpp)
- [kernels/test/op_linear_test.cpp](kernels/test/op_linear_test.cpp)
- [kernels/test/op_native_group_norm_test.cpp](kernels/test/op_native_group_norm_test.cpp)
- [kernels/test/op_native_layer_norm_test.cpp](kernels/test/op_native_layer_norm_test.cpp)
- [kernels/test/targets.bzl](kernels/test/targets.bzl)
- [runtime/executor/test/executor_test.cpp](runtime/executor/test/executor_test.cpp)
- [runtime/kernel/operator_registry.cpp](runtime/kernel/operator_registry.cpp)
- [runtime/kernel/operator_registry.h](runtime/kernel/operator_registry.h)
- [runtime/kernel/test/operator_registry_test.cpp](runtime/kernel/test/operator_registry_test.cpp)
- [runtime/kernel/test/test_util.h](runtime/kernel/test/test_util.h)
- [shim_et/xplat/executorch/build/build_variables.bzl](shim_et/xplat/executorch/build/build_variables.bzl)
- [shim_et/xplat/executorch/kernels/optimized/op_registration_util.bzl](shim_et/xplat/executorch/kernels/optimized/op_registration_util.bzl)
- [shim_et/xplat/executorch/kernels/portable/op_registration_util.bzl](shim_et/xplat/executorch/kernels/portable/op_registration_util.bzl)

</details>



## Purpose and Scope

This document describes the kernel registration and dispatch system in ExecuTorch. This system enables operator implementations (kernels) to be discovered and invoked by the runtime executor. Topics covered include:

- The code generation pipeline that produces kernel registration code from YAML schemas.
- The static registration mechanism using load-time constructors.
- Kernel library organization (portable, optimized, quantized, prim ops).
- The selective build system for including only needed operators and data types.
- The implementation of primitive operations (`prim ops`) and view operations.

For information about the Vulkan runtime's shader dispatch system, see [8.2](). For the build system that orchestrates kernel compilation, see [2.2]().

---

## System Overview

The kernel registration and dispatch system connects operator implementations (kernels) with the ExecuTorch runtime through a code generation pipeline and static initialization mechanism.

### Natural Language to Code Entity Mapping: Registration Flow

The following diagram maps high-level concepts to specific code entities and files involved in the registration process.

**Kernel Registration Data Flow**

```mermaid
graph TB
    subgraph "SchemaDefinition[NaturalLanguageSpace]"
        YAML["YAMLSchemas"]
        PortYAML["kernels/portable/functions.yaml"]
        OptYAML["kernels/optimized/optimized.yaml"]
    end
    
    subgraph "CodegenEntities[CodeEntitySpace]"
        GenOps["gen_selected_ops()"]
        GenBindings["generate_bindings_for_kernels()"]
        GenMax["gen_selected_max_kernel_num()"]
    end
    
    subgraph "KernelImplementations"
        PortImpl["kernels/portable/cpu/op_add.cpp"]
        OptImpl["kernels/optimized/cpu/binary_ops.cpp"]
        PrimImpl["kernels/prim_ops/register_prim_ops.cpp"]
    end
    
    subgraph "GeneratedRegistrationCode"
        RegKernels["RegisterKernels.h"]
        NativeFunc["NativeFunctions.h"]
        MaxHeader["selected_max_kernel_num.h"]
    end
    
    subgraph "RuntimeDispatch"
        Registry["torch::executor::KernelRegistry"]
        Executor["torch::executor::Method::execute()"]
    end
    
    PortYAML --> GenOps
    OptYAML --> GenOps
    GenOps --> GenBindings
    GenOps --> GenMax
    GenBindings --> RegKernels
    GenMax --> MaxHeader
    
    PortImpl --> Registry
    OptImpl --> Registry
    RegKernels --> Registry
    
    PrimImpl --> Registry
    Registry --> Executor
```

**Sources:** [kernels/portable/functions.yaml:1-20](), [kernels/prim_ops/register_prim_ops.cpp:101-115](), [kernels/optimized/cpu/targets.bzl:47-58]()

---

## Kernel Library Organization

ExecuTorch categorizes kernels into specialized libraries to balance portability, performance, and binary size.

### Portable Kernels
Portable kernels are pure C++ implementations designed for broad compatibility. They reside in `kernels/portable/cpu/` and are defined in `kernels/portable/functions.yaml` [kernels/portable/functions.yaml:1-15]().

- **Utilities:** Extensive use of broadcasting and type promotion utilities located in `kernels/portable/cpu/util/`.
- **Implementation Pattern:** Most kernels use `ET_SWITCH_REAL_TYPES_AND` or similar macros to dispatch to the correct C++ type at runtime [kernels/prim_ops/register_prim_ops.cpp:150-158]().

### Optimized Kernels
Optimized kernels target performance using vectorization and specialized libraries like SLEEF for ARM [kernels/optimized/cpu/targets.bzl:4-7]().

- **Library Dependencies:** Often depend on `libvec` for SIMD operations and `libblas` for linear algebra [kernels/optimized/cpu/targets.bzl:54](), [shim_et/xplat/executorch/kernels/optimized/op_registration_util.bzl:154-159]().
- **Hardware Specifics:** Some implementations, like `grid_sampler_2d`, include hardware-specific variants (e.g., ARMv8.2-a+fp16) [kernels/optimized/cpu/targets.bzl:98-110]().

### Primitive Operations (Prim Ops)
Prim ops are fundamental operations (e.g., `aten::sym_size`, `aten::sym_numel`) registered manually in `kernels/prim_ops/register_prim_ops.cpp`.

- **Static Array:** Kernels are stored in a static `prim_ops[]` array [kernels/prim_ops/register_prim_ops.cpp:101-105]().
- **Manual Dispatch:** These ops often interact directly with `EValue` tags (Int, Double, Bool) via macros like `__NUMBER_ET_PRIM_OP_IMPL` [kernels/prim_ops/register_prim_ops.cpp:50-62]().
- **View Operations:** Special prim ops like `et_view` handle tensor aliasing without data copying [kernels/prim_ops/register_prim_ops.cpp:10]().

**Sources:** [kernels/optimized/cpu/targets.bzl:1-123](), [kernels/prim_ops/register_prim_ops.cpp:1-200](), [kernels/portable/functions.yaml:1-100]()

---

## Selective Build and Registration

The selective build system ensures that only necessary kernels and data types are included in the final binary.

### Selective Build Pipeline
The build system uses a Python-based codegen toolset to filter operators based on model requirements or manual lists.

1.  **`gen_selected_ops`**: Generates `selected_operators.yaml` by scanning a model file or a root operator list.
2.  **`gen_selected_max_kernel_num`**: Computes the minimum required registry size to save memory.
3.  **`gen_supported_features`**: Generates `supported_features.h` to enable/disable specific kernel features based on the target configuration [kernels/test/targets.bzl:107-113]().

### Static Registration via Linker Flags
To ensure kernels register themselves with the global registry at program startup, ExecuTorch uses static initializers. This requires the `link_whole = True` property in Buck/Bzl files or equivalent linker flags in CMake [shim_et/xplat/executorch/kernels/optimized/op_registration_util.bzl:139-142]().

| Platform | Linker Flag | Purpose |
| :--- | :--- | :--- |
| Linux/GCC | `--whole-archive` | Prevents the linker from discarding "unused" static initializers in `.a` files. |
| macOS | `-force_load` | Apple-specific equivalent for including all objects from a library. |
| Windows | `/WHOLEARCHIVE` | MSVC equivalent for static library inclusion. |

**Sources:** [shim_et/xplat/executorch/kernels/optimized/op_registration_util.bzl:139-143](), [kernels/test/targets.bzl:107-123]()

---

## Operator Dispatch Implementation

The runtime dispatches operator calls to registered kernels using a function signature that accepts `KernelRuntimeContext` and a `Span<EValue*> stack`.

### Natural Language to Code Entity Mapping: Dispatch Execution

The following diagram illustrates how the runtime dispatches a call through the registry to specific implementations.

```mermaid
graph LR
    subgraph "RuntimeStack"
        Ctx["torch::executor::KernelRuntimeContext"]
        Stack["Span<EValue*> stack"]
    end

    subgraph "PrimitiveDispatch[kernels/prim_ops/register_prim_ops.cpp]"
        SymSize["aten::sym_size.int"]
        SymNumel["aten::sym_numel"]
        Algebra["ALGEBRA_ET_PRIM_OP"]
    end

    subgraph "Registry[runtime/kernel/operator_registry.h]"
        GetOps["getOpsFn()"]
        HasOps["hasOpsFn()"]
    end

    Ctx --> GetOps
    Stack --> GetOps
    GetOps --> SymSize
    GetOps --> SymNumel
    GetOps --> Algebra
```

**Key Dispatch Entities:**
- **`KernelRuntimeContext`**: Provides the execution environment, including error reporting and memory allocation for kernels [kernels/prim_ops/register_prim_ops.cpp:107]().
- **`EValue`**: The universal value type used on the stack to pass Tensors, Scalars, and Ints [kernels/prim_ops/register_prim_ops.cpp:51-53]().
- **`ET_KERNEL_CHECK_MSG`**: Macro used within kernels to validate stack size and argument types against the context [kernels/prim_ops/register_prim_ops.cpp:108-115]().

**Sources:** [kernels/prim_ops/register_prim_ops.cpp:38-125](), [kernels/prim_ops/test/prim_ops_test.cpp:38-43]()

---

## Primitive and View Operations

Unlike standard ATen operators, primitive operations often handle non-tensor types (SymInts, Scalars) or manipulate tensor metadata without modifying underlying data.

### Prim Op Registration
Prim ops are registered using the `Kernel` class constructor, which takes an operator name and a lambda [kernels/prim_ops/register_prim_ops.cpp:105-107]().

```cpp
// kernels/prim_ops/register_prim_ops.cpp:129-131
Kernel(
    "aten::_local_scalar_dense",
    [](KernelRuntimeContext& context, Span<EValue*> stack) {
        // Implementation accessing stack[0] as Tensor and converting to Scalar
    })
```

### View Operations (`et_view`)
The `et_view` operation is a core primitive that creates a new tensor sharing the same storage as the input but with different shapes or strides. This is essential for zero-copy operations in the runtime [kernels/prim_ops/register_prim_ops.cpp:10]().

- **`et_copy_index`**: Another primitive used to copy data into specific indices of a tensor, supporting dynamic shapes [kernels/prim_ops/register_prim_ops.cpp:30]().

**Sources:** [kernels/prim_ops/register_prim_ops.cpp:101-190](), [kernels/prim_ops/test/prim_ops_test.cpp:45-210](), [kernels/prim_ops/et_view.cpp:1-20]()

---

# Page: Developer Tools (DevTools)

# Developer Tools (DevTools)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/cuda/passes/replace_int64_floordiv.py](backends/cuda/passes/replace_int64_floordiv.py)
- [backends/cuda/passes/tests/test_replace_int64_floordiv.py](backends/cuda/passes/tests/test_replace_int64_floordiv.py)
- [devtools/CMakeLists.txt](devtools/CMakeLists.txt)
- [devtools/bundled_program/CMakeLists.txt](devtools/bundled_program/CMakeLists.txt)
- [devtools/etdump/CMakeLists.txt](devtools/etdump/CMakeLists.txt)
- [devtools/etdump/emitter.cpp](devtools/etdump/emitter.cpp)
- [devtools/etdump/etdump_filter.cpp](devtools/etdump/etdump_filter.cpp)
- [devtools/etdump/etdump_filter.h](devtools/etdump/etdump_filter.h)
- [devtools/etdump/etdump_flatcc.cpp](devtools/etdump/etdump_flatcc.cpp)
- [devtools/etdump/etdump_flatcc.h](devtools/etdump/etdump_flatcc.h)
- [devtools/etdump/targets.bzl](devtools/etdump/targets.bzl)
- [devtools/etdump/tests/BUCK](devtools/etdump/tests/BUCK)
- [devtools/etdump/tests/CMakeLists.txt](devtools/etdump/tests/CMakeLists.txt)
- [devtools/etdump/tests/etdump_device_no_allocator_test.cpp](devtools/etdump/tests/etdump_device_no_allocator_test.cpp)
- [devtools/etdump/tests/etdump_device_test.cpp](devtools/etdump/tests/etdump_device_test.cpp)
- [devtools/etdump/tests/etdump_filter_test.cpp](devtools/etdump/tests/etdump_filter_test.cpp)
- [devtools/etdump/tests/etdump_test.cpp](devtools/etdump/tests/etdump_test.cpp)
- [devtools/etdump/tests/targets.bzl](devtools/etdump/tests/targets.bzl)
- [devtools/etdump/utils.h](devtools/etdump/utils.h)
- [devtools/etrecord/_etrecord.py](devtools/etrecord/_etrecord.py)
- [devtools/etrecord/tests/etrecord_test.py](devtools/etrecord/tests/etrecord_test.py)
- [devtools/inspector/_inspector.py](devtools/inspector/_inspector.py)
- [devtools/inspector/_inspector_utils.py](devtools/inspector/_inspector_utils.py)
- [devtools/inspector/_intermediate_output_capturer.py](devtools/inspector/_intermediate_output_capturer.py)
- [devtools/inspector/inspector_cli.py](devtools/inspector/inspector_cli.py)
- [devtools/inspector/numerical_comparator/__init__.py](devtools/inspector/numerical_comparator/__init__.py)
- [devtools/inspector/numerical_comparator/l1_numerical_comparator.py](devtools/inspector/numerical_comparator/l1_numerical_comparator.py)
- [devtools/inspector/numerical_comparator/mse_numerical_comparator.py](devtools/inspector/numerical_comparator/mse_numerical_comparator.py)
- [devtools/inspector/numerical_comparator/numerical_comparator_base.py](devtools/inspector/numerical_comparator/numerical_comparator_base.py)
- [devtools/inspector/numerical_comparator/snr_numerical_comparator.py](devtools/inspector/numerical_comparator/snr_numerical_comparator.py)
- [devtools/inspector/tests/inspector_test.py](devtools/inspector/tests/inspector_test.py)
- [devtools/inspector/tests/inspector_test_utils.py](devtools/inspector/tests/inspector_test_utils.py)
- [devtools/inspector/tests/inspector_utils_test.py](devtools/inspector/tests/inspector_utils_test.py)
- [devtools/inspector/tests/intermediate_output_capturer_test.py](devtools/inspector/tests/intermediate_output_capturer_test.py)
- [devtools/inspector/tests/l1_comparator_test.py](devtools/inspector/tests/l1_comparator_test.py)
- [devtools/inspector/tests/mse_comparator_test.py](devtools/inspector/tests/mse_comparator_test.py)
- [devtools/inspector/tests/snr_comparator_test.py](devtools/inspector/tests/snr_comparator_test.py)
- [exir/debug_handle_utils.py](exir/debug_handle_utils.py)
- [exir/graph_module.py](exir/graph_module.py)
- [exir/passes/debug_handle_generator_pass.py](exir/passes/debug_handle_generator_pass.py)
- [exir/tests/test_graph_module.py](exir/tests/test_graph_module.py)
- [extension/data_loader/test/CMakeLists.txt](extension/data_loader/test/CMakeLists.txt)
- [extension/evalue_util/CMakeLists.txt](extension/evalue_util/CMakeLists.txt)
- [extension/evalue_util/test/CMakeLists.txt](extension/evalue_util/test/CMakeLists.txt)
- [extension/kernel_util/test/CMakeLists.txt](extension/kernel_util/test/CMakeLists.txt)
- [extension/memory_allocator/test/CMakeLists.txt](extension/memory_allocator/test/CMakeLists.txt)
- [runtime/core/event_tracer.h](runtime/core/event_tracer.h)
- [runtime/core/test/event_tracer_test.cpp](runtime/core/test/event_tracer_test.cpp)
- [third-party/CMakeLists.txt](third-party/CMakeLists.txt)
- [third-party/flatcc-host/CMakeLists.txt](third-party/flatcc-host/CMakeLists.txt)

</details>



ExecuTorch Developer Tools (DevTools) provide a comprehensive suite for profiling, debugging, and analyzing model execution on-device and ahead-of-time (AOT). The system bridges the gap between high-level PyTorch graphs and low-level runtime execution by correlating runtime performance data with the original model structure.

### 1. ETDump (Event Tracer Dump)

ETDump is the primary telemetry format for ExecuTorch. It is a FlatBuffers-based serialization format that captures profiling events (timestamps), debug events (intermediate tensor values), and memory allocation metadata during runtime execution.

#### 1.1 ETDumpGen and EventTracer
The C++ class `ETDumpGen` implements the `EventTracer` interface [devtools/etdump/etdump_flatcc.h:73-73](). It manages the lifecycle of event collection and serialization using the `flatcc` builder.

*   **Event Blocks**: Events are grouped into blocks (e.g., "Method::execute") using `create_event_block(const char* name)` [devtools/etdump/etdump_flatcc.cpp:164-180]().
*   **Profiling**: High-resolution timestamps are captured via `start_profiling` and `end_profiling` [devtools/etdump/etdump_flatcc.h:80-85](). Delegate-specific profiling is supported through `start_profiling_delegate` and `log_profiling_delegate` [devtools/etdump/etdump_flatcc.h:86-99]().
*   **Data Sinks**: ETDump can stream data to different destinations via `DataSinkBase`, such as `BufferDataSink` (memory) or `FileDataSink` (disk) [devtools/etdump/etdump_flatcc.h:158-161]().
*   **Intermediate Logging**: Tensors and scalars can be logged during execution using `log_intermediate_output_delegate` [devtools/etdump/etdump_flatcc.cpp:113-126](). This supports `executorch::aten::Tensor`, `ArrayRef<Tensor>`, `int`, `bool`, and `double` [devtools/etdump/etdump_flatcc.h:113-150]().

#### 1.2 ETDump Filtering
To minimize performance overhead and file size, `ETDumpFilter` allows developers to selectively log events based on regex patterns or specific `DebugHandle` ranges [devtools/etdump/etdump_filter.h:20-35](). The filter is applied via `set_delegation_intermediate_output_filter` [devtools/etdump/etdump_flatcc.h:154-155]().

**Runtime Event Collection Flow**
```mermaid
graph TD
    subgraph "ExecuTorch Runtime"
        A["Method::execute()"] --> B["ETDumpGen::start_profiling()"]
        B --> C["Kernel/Delegate Execution"]
        C --> D["ETDumpGen::log_intermediate_output_delegate()"]
        D --> E["ETDumpGen::end_profiling()"]
    end
    subgraph "ETDumpGen (Implementation)"
        B -.-> F["flatcc_builder_t"]
        D -.-> G["DataSinkBase"]
        E -.-> F
    end
    F --> H[".etdump File"]
```
Sources: [devtools/etdump/etdump_flatcc.cpp:164-194](), [runtime/core/event_tracer.h:20-100](), [devtools/etdump/etdump_flatcc.h:73-163](), [devtools/etdump/etdump_filter.h:20-35]()

---

### 2. ETRecord

`ETRecord` is a versioned artifact created during the AOT export process. It acts as a "debug symbol" file, containing the original `ExportedProgram`, the Edge Dialect graph, and mappings between runtime instruction IDs and the original source code.

#### 2.1 Key Components
*   **Graph Map**: Stores various stages of the model (ATen, Edge, ExecuTorch) for cross-dialect correlation [devtools/etrecord/_etrecord.py:60-68]().
*   **Debug Handle Map**: Maps runtime instruction IDs to `DebugHandle` identifiers used in the graph [devtools/etrecord/_etrecord.py:69-75]().
*   **Representative Inputs**: Stores sample inputs used during export for later numerical verification [devtools/etrecord/_etrecord.py:77-78]().
*   **Reference Outputs**: Stores the expected outputs from the reference PyTorch execution [devtools/etrecord/_etrecord.py:79-80]().

#### 2.2 Generation and Storage
ETRecord is typically generated by setting `generate_etrecord=True` in the `to_edge` or `to_executorch` APIs [devtools/etrecord/tests/etrecord_test.py:112-117](). It is saved as a ZIP archive containing serialized programs and JSON metadata [devtools/etrecord/_etrecord.py:167-175]().

Sources: [devtools/etrecord/_etrecord.py:60-129](), [devtools/etrecord/tests/etrecord_test.py:20-30]()

---

### 3. The Inspector

The `Inspector` is the central Python API for analyzing execution results. It consumes an `ETDump` (runtime data) and an `ETRecord` (AOT data) to provide a unified view of performance and numerical accuracy.

#### 3.1 Data Aggregation
The Inspector correlates `ProfileEvent` and `DebugEvent` objects from ETDump with `OperatorNode` objects from the ETRecord graph using `DebugHandle` as the join key [devtools/inspector/_inspector.py:108-141]().

#### 3.2 Key Classes
*   **Inspector**: The main entry point that loads data via `gen_etdump_object` and `parse_etrecord` [devtools/inspector/_inspector.py:113-127]().
*   **EventBlock**: Represents a collection of events (e.g., an inference run). It can export data to a `pd.DataFrame` using `to_dataframe()` [devtools/inspector/tests/inspector_test.py:102-105]().
*   **PerfData**: A wrapper for performance metrics, providing statistics like `p50` [devtools/inspector/tests/inspector_test.py:95-101]().
*   **InstructionEvent**: Aggregates `ProfileEvent` and `DebugEvent` for a single instruction ID [devtools/inspector/_inspector.py:96-102]().

#### 3.3 Numerical Comparison
The Inspector supports comparing runtime outputs against PyTorch reference results using several comparators defined in `numerical_comparator`:
*   `L1Comparator`: Mean Absolute Error [devtools/inspector/numerical_comparator/l1_numerical_comparator.py:15-20]().
*   `MSEComparator`: Mean Squared Error [devtools/inspector/numerical_comparator/mse_numerical_comparator.py:15-20]().
*   `SNRComparator`: Signal-to-Noise Ratio [devtools/inspector/numerical_comparator/snr_numerical_comparator.py:15-20]().

**Inspector Data Correlation Architecture**
```mermaid
graph LR
    subgraph "Input Artifacts"
        ETD[".etdump (Runtime)"]
        ETR[".etrecord (AOT)"]
    end

    subgraph "Inspector Core"
        direction TB
        LOAD["Inspector.__init__"]
        MAP["create_debug_handle_to_op_node_mapping"]
        COR["InstructionEvent.gen_from_events"]
        INF["inflate_runtime_output"]
    end

    ETD --> LOAD
    ETR --> LOAD
    LOAD --> MAP
    MAP --> COR
    COR --> INF
    INF --> DF["pandas.DataFrame"]
```
Sources: [devtools/inspector/_inspector.py:41-107](), [devtools/inspector/_inspector_utils.py:47-69](), [devtools/inspector/_inspector_utils.py:215-230](), [devtools/inspector/numerical_comparator/numerical_comparator_base.py:15-25]()

---

### 4. Bundled Program

The `BundledProgram` utility is used for I/O verification. It bundles an ExecuTorch program (.pte) with specific test cases (inputs and expected outputs) into a single file. This allows for "one-click" verification on-device.

*   **MethodTestSuite**: Contains multiple `MethodTestCase` objects [devtools/etrecord/tests/etrecord_test.py:125-135]().
*   **BundledProgram Class**: Wraps the `.pte` data with the test suites [devtools/etrecord/tests/etrecord_test.py:137-137]().
*   **Verification**: The runtime can load a `BundledProgram`, execute the model with the embedded inputs, and compare the results against the embedded `expected_outputs` [devtools/etrecord/tests/etrecord_test.py:130-132]().

Sources: [devtools/etrecord/tests/etrecord_test.py:18-20](), [devtools/etrecord/tests/etrecord_test.py:120-139]()

---

### 5. Serialization Utilities

ExecuTorch uses a specialized serialization pipeline to handle metadata like `debug_handle` and `from_node` during export.

*   **GraphModuleSerializer**: Extends the base PyTorch serializer to handle `EdgeOpOverload` and `executorch_call_delegate` [exir/serde/serialize.py:49-113]().
*   **Metadata Serialization**: Captures `debug_handle` and `from_node` (source code tracking) in the node metadata [exir/serde/serialize.py:141-153]().
*   **ScalarType Mapping**: Maps PyTorch dtypes to ExecuTorch `ScalarType` enums for serialization [exir/serde/export_serialize.py:138-153]().

Sources: [exir/serde/serialize.py:49-153](), [exir/serde/export_serialize.py:138-153]()

---

### 6. Summary of Developer Utilities

| Tool | Implementation | Primary Purpose |
| :--- | :--- | :--- |
| **ETDump** | `etdump_flatcc.cpp` | On-device event and tensor logging via `ETDumpGen`. |
| **ETRecord** | `_etrecord.py` | AOT metadata preservation (graphs, debug handles). |
| **Inspector** | `_inspector.py` | Post-execution performance and accuracy analysis. |
| **Numerical Comparators** | `numerical_comparator/` | Accuracy validation (MSE, SNR, L1). |
| **Bundled Program** | `bundled_program/` | Self-contained I/O verification for `.pte` files. |
| **Size Analysis Tool** | `devtools/` | Analyzes memory footprint of `.pte` files. |

Sources: [devtools/inspector/_inspector.py:1-45](), [devtools/etdump/etdump_flatcc.h:73-100](), [devtools/etrecord/_etrecord.py:47-58]()

---

# Page: Mobile and Platform Extensions

# Mobile and Platform Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extension/android/BUCK](extension/android/BUCK)
- [extension/android/CMakeLists.txt](extension/android/CMakeLists.txt)
- [extension/android/executorch_android/src/androidTest/AndroidManifest.xml](extension/android/executorch_android/src/androidTest/AndroidManifest.xml)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/LlmModuleInstrumentationTest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/LlmModuleInstrumentationTest.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/ModuleE2ETest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/ModuleE2ETest.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/ModuleInstrumentationTest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/ModuleInstrumentationTest.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/RuntimeInstrumentationTest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/RuntimeInstrumentationTest.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/TestFileUtils.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/TestFileUtils.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/training/TrainingModuleE2ETest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/training/TrainingModuleE2ETest.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/BackendOptionsMap.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/BackendOptionsMap.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/Module.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/Module.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrCallback.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrCallback.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrModule.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrModule.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrTranscribeConfig.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrTranscribeConfig.kt)
- [extension/android/jni/BUCK](extension/android/jni/BUCK)
- [extension/android/jni/build_defs.bzl](extension/android/jni/build_defs.bzl)
- [extension/android/jni/jni_helper.cpp](extension/android/jni/jni_helper.cpp)
- [extension/android/jni/jni_helper.h](extension/android/jni/jni_helper.h)
- [extension/android/jni/jni_layer.cpp](extension/android/jni/jni_layer.cpp)
- [extension/android/jni/jni_layer_asr.cpp](extension/android/jni/jni_layer_asr.cpp)
- [extension/android/jni/jni_layer_llama.cpp](extension/android/jni/jni_layer_llama.cpp)
- [extension/android/jni/jni_layer_training.cpp](extension/android/jni/jni_layer_training.cpp)
- [extension/android/jni/selective_jni.buck.bzl](extension/android/jni/selective_jni.buck.bzl)
- [extension/apple/CMakeLists.txt](extension/apple/CMakeLists.txt)
- [extension/apple/ExecuTorch/Exported/ExecuTorch+Module.swift](extension/apple/ExecuTorch/Exported/ExecuTorch+Module.swift)
- [extension/apple/ExecuTorch/Exported/ExecuTorch+Tensor.swift](extension/apple/ExecuTorch/Exported/ExecuTorch+Tensor.swift)
- [extension/apple/ExecuTorch/Exported/ExecuTorch+Value.swift](extension/apple/ExecuTorch/Exported/ExecuTorch+Value.swift)
- [extension/apple/ExecuTorch/Exported/ExecuTorch.h](extension/apple/ExecuTorch/Exported/ExecuTorch.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchError.h](extension/apple/ExecuTorch/Exported/ExecuTorchError.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchError.m](extension/apple/ExecuTorch/Exported/ExecuTorchError.m)
- [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h](extension/apple/ExecuTorch/Exported/ExecuTorchModule.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm](extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm)
- [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h](extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.mm](extension/apple/ExecuTorch/Exported/ExecuTorchTensor.mm)
- [extension/apple/ExecuTorch/Exported/ExecuTorchValue.h](extension/apple/ExecuTorch/Exported/ExecuTorchValue.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchValue.mm](extension/apple/ExecuTorch/Exported/ExecuTorchValue.mm)
- [extension/apple/ExecuTorch/Internal/ExecuTorchUtils.h](extension/apple/ExecuTorch/Internal/ExecuTorchUtils.h)
- [extension/apple/ExecuTorch/Internal/ExecuTorchUtils.mm](extension/apple/ExecuTorch/Internal/ExecuTorchUtils.mm)
- [extension/apple/ExecuTorch/__tests__/ModuleTest.swift](extension/apple/ExecuTorch/__tests__/ModuleTest.swift)
- [extension/apple/ExecuTorch/__tests__/ObjC/ModuleTestObjC.m](extension/apple/ExecuTorch/__tests__/ObjC/ModuleTestObjC.m)
- [extension/apple/ExecuTorch/__tests__/TensorTest.swift](extension/apple/ExecuTorch/__tests__/TensorTest.swift)
- [extension/apple/ExecuTorch/__tests__/ValueTest.swift](extension/apple/ExecuTorch/__tests__/ValueTest.swift)
- [runtime/core/span.h](runtime/core/span.h)
- [runtime/core/test/span_test.cpp](runtime/core/test/span_test.cpp)
- [scripts/create_frameworks.sh](scripts/create_frameworks.sh)

</details>



This section provides an overview of the platform-specific extensions provided by ExecuTorch to facilitate deployment on mobile, edge, and embedded devices. These extensions bridge the gap between the core C++ runtime and high-level platform languages like Java/Kotlin for Android and Swift/Objective-C for Apple platforms, while also supporting specialized targets like Zephyr RTOS, microcontrollers, and WebAssembly.

The extensions include idiomatic API wrappers, JNI layers for Android, and specialized runners for Large Language Models (LLMs), Multimodal models, and On-Device Training.

### Platform Architecture Overview

The following diagram illustrates how the platform extensions interface with the core ExecuTorch runtime and hardware backends, bridging natural language concepts to specific C++ and Java code entities.

**Platform Integration Flow**
```mermaid
graph TD
    subgraph "Java/Kotlin Space"
        A["Module.java"] -- "JNI" --> B["jni_layer.cpp"]
        LLM_A["LlmModule.kt"] -- "JNI" --> LLM_B["jni_layer_llama.cpp"]
    end

    subgraph "Swift/ObjC Space"
        C["ExecuTorch+Module.swift"] -- "ObjC++" --> D["ExecuTorchModule.mm"]
        E["ExecuTorch+Tensor.swift"] -- "ObjC++" --> F["ExecuTorchTensor.mm"]
    end

    subgraph "C++ Core Space"
        G["executorch::extension::Module"]
        H["executorch::runtime::Method"]
        I["executorch::extension::llm::IRunner"]
    end

    B --> G
    LLM_B --> I
    D --> G
    F --> G
    G --> H
```
Sources: [extension/android/jni/jni_layer.cpp:48-55](), [extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm:14-23](), [extension/android/jni/jni_layer_llama.cpp:84-96]()

---

## Android Extension

The Android extension provides a Java/Kotlin-friendly interface for loading and executing ExecuTorch programs. It utilizes `fbjni` to manage the bridge between the JVM and the C++ runtime.

- **JNI Layer**: The core JNI bridge is implemented in `jni_layer.cpp` [extension/android/jni/jni_layer.cpp:9-11](). It handles the conversion of Java `Tensor` and `EValue` objects into their C++ counterparts via `TensorHybrid` [extension/android/jni/jni_layer.cpp:52-124]() and JNI helpers.
- **Java API**: The `org.pytorch.executorch.Module` class serves as the primary entry point, offering methods for loading models and executing forward passes.
- **LLM Support**: Specialized support for Llama and Multimodal models is provided via `LlmModule.java` and its corresponding JNI implementation `jni_layer_llama.cpp` [extension/android/jni/jni_layer_llama.cpp:84-123](), which interfaces with `llm::IRunner` [extension/android/jni/jni_layer_llama.cpp:91-92]().

For details, see [Android Extension](#9.1).

**Sources**: [extension/android/jni/jni_layer.cpp:52-124](), [extension/android/jni/jni_layer_llama.cpp:84-123]()

---

## Apple iOS/macOS Extension

The Apple extension provides a native Swift and Objective-C experience for iOS and macOS development. It wraps the C++ runtime in Objective-C++ classes exposed to Swift.

- **Swift/ObjC API**: Core classes include `ExecuTorchModule` [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h:128-130]() for program management and `ExecuTorchTensor` [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h:90-92]() for data handling.
- **Value Handling**: `ExecuTorchValue` encapsulates dynamic types such as tensors, strings, and scalars [extension/apple/ExecuTorch/Exported/ExecuTorchValue.h:40-47](), mapping them to `EValue` [extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm:25-44]().
- **Metadata**: `ExecuTorchMethodMetadata` provides introspection into loaded methods, including `inputValueTags`, `outputValueTags`, and `memoryPlannedBufferSizes` [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h:51-94]().

For details, see [Apple iOS/macOS Extension](#9.2).

**Sources**: [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h:51-130](), [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h:90-92](), [extension/apple/ExecuTorch/Exported/ExecuTorchValue.h:40-47](), [extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm:25-44]()

---

## On-Device Training (Experimental)

ExecuTorch includes experimental support for on-device training, enabling fine-tuning directly on edge devices.

- **Infrastructure**: The extension supports joint graph capture for forward and backward passes.
- **Optimizers**: Includes C++ implementations of optimizers like SGD for parameter updates.
- **Training Module**: A specialized `TrainingModule` handles gradient outputs and the training loop lifecycle.

For details, see [On-Device Training](#9.3).

---

## Embedded and Web Targets

ExecuTorch is designed to scale down to highly constrained environments and out to the web.

- **Zephyr RTOS**: Integration for microcontrollers using the Zephyr real-time operating system.
- **WebAssembly (WASM)**: A C++ to WASM bridge allows ExecuTorch to run in browser environments using WASM bindings.
- **Microcontrollers**: Support for platforms like the Raspberry Pi Pico2, Arduino, and ARM Corstone FVP.

For details, see [Embedded and Web Targets](#9.4).

---

## Data Type and Error Mapping

The platform extensions maintain strict mapping between high-level platform types and the underlying ExecuTorch C++ core.

**Type and Error Mapping Architecture**
```mermaid
graph LR
    subgraph "Android Code Space"
        AJ["ExecutorchRuntimeException"]
        AT["TensorHybrid"]
    end

    subgraph "Apple Code Space"
        AE["ExecuTorchError"]
        AD["ExecuTorchDataType"]
    end

    subgraph "C++ Core Code Space"
        CE["executorch::runtime::Error"]
        CS["executorch::aten::ScalarType"]
    end

    AJ -- "matches" --> CE
    AE -- "matches" --> CE
    AT -- "maps to" --> CS
    AD -- "matches" --> CS
```
Sources: [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h:18-51](), [extension/android/jni/jni_layer.cpp:63-72]()

| Feature | Android | Apple |
| :--- | :--- | :--- |
| **Primary Module** | `org.pytorch.executorch.Module` | `ExecuTorchModule` |
| **Tensor Wrapper** | `org.pytorch.executorch.Tensor` | `ExecuTorchTensor` |
| **LLM Support** | `LlmModule` | `LLAMARunner` |
| **Error Handling** | `ExecutorchRuntimeException` | `ExecuTorchError` |

**Sources**: [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h:128-130](), [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h:18-51]()

---

# Page: Android Extension

# Android Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/test_llama.sh](.ci/scripts/test_llama.sh)
- [.github/workflows/_android.yml](.github/workflows/_android.yml)
- [.github/workflows/android-release-artifacts.yml](.github/workflows/android-release-artifacts.yml)
- [backends/qualcomm/scripts/download_qnn_sdk.py](backends/qualcomm/scripts/download_qnn_sdk.py)
- [backends/qualcomm/scripts/qnn_config.sh](backends/qualcomm/scripts/qnn_config.sh)
- [docs/source/backends-qualcomm.md](docs/source/backends-qualcomm.md)
- [docs/source/using-executorch-android.md](docs/source/using-executorch-android.md)
- [examples/qualcomm/README.md](examples/qualcomm/README.md)
- [examples/qualcomm/custom_op/README.md](examples/qualcomm/custom_op/README.md)
- [extension/android/BUCK](extension/android/BUCK)
- [extension/android/CMakeLists.txt](extension/android/CMakeLists.txt)
- [extension/android/build.gradle](extension/android/build.gradle)
- [extension/android/executorch_android/android_test_setup.sh](extension/android/executorch_android/android_test_setup.sh)
- [extension/android/executorch_android/build.gradle](extension/android/executorch_android/build.gradle)
- [extension/android/executorch_android/src/androidTest/AndroidManifest.xml](extension/android/executorch_android/src/androidTest/AndroidManifest.xml)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/LlmModuleInstrumentationTest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/LlmModuleInstrumentationTest.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/ModuleE2ETest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/ModuleE2ETest.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/ModuleInstrumentationTest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/ModuleInstrumentationTest.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/RuntimeInstrumentationTest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/RuntimeInstrumentationTest.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/TestFileUtils.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/TestFileUtils.kt)
- [extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/training/TrainingModuleE2ETest.kt](extension/android/executorch_android/src/androidTest/java/org/pytorch/executorch/training/TrainingModuleE2ETest.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/BackendOptionsMap.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/BackendOptionsMap.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/Module.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/Module.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrCallback.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrCallback.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrModule.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrModule.kt)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrTranscribeConfig.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/extension/asr/AsrTranscribeConfig.kt)
- [extension/android/jni/BUCK](extension/android/jni/BUCK)
- [extension/android/jni/build_defs.bzl](extension/android/jni/build_defs.bzl)
- [extension/android/jni/jni_helper.cpp](extension/android/jni/jni_helper.cpp)
- [extension/android/jni/jni_helper.h](extension/android/jni/jni_helper.h)
- [extension/android/jni/jni_layer.cpp](extension/android/jni/jni_layer.cpp)
- [extension/android/jni/jni_layer_asr.cpp](extension/android/jni/jni_layer_asr.cpp)
- [extension/android/jni/jni_layer_llama.cpp](extension/android/jni/jni_layer_llama.cpp)
- [extension/android/jni/jni_layer_training.cpp](extension/android/jni/jni_layer_training.cpp)
- [extension/android/jni/selective_jni.buck.bzl](extension/android/jni/selective_jni.buck.bzl)
- [scripts/build_android_library.sh](scripts/build_android_library.sh)
- [scripts/run_android_emulator.sh](scripts/run_android_emulator.sh)
- [shim_et/xplat/executorch/backends/qualcomm/qnn_version.bzl](shim_et/xplat/executorch/backends/qualcomm/qnn_version.bzl)

</details>



The Android Extension provides a high-level Java/Kotlin interface and a robust JNI (Java Native Interface) layer for integrating ExecuTorch into Android applications. It encapsulates model loading, memory management, and execution, allowing developers to run both general-purpose models and specialized Large Language Models (LLMs) and Automatic Speech Recognition (ASR) models with optimized hardware backends like QNN, XNNPACK, and Vulkan [docs/source/using-executorch-android.md:2-40](), [extension/android/CMakeLists.txt:180-186]().

## Architecture Overview

The Android extension bridges the Java/Kotlin application space with the C++ ExecuTorch runtime using `fbjni` for efficient object mapping and memory management [extension/android/CMakeLists.txt:29-65](), [extension/android/executorch_android/build.gradle:65]().

### System Architecture Diagram
The following diagram illustrates the flow from the Android application layer down to the native hardware backends.

```mermaid
graph TD
    subgraph "Java/Kotlin Layer"
        [AppCode] --> [LlmModule_Module]
        [LlmModule_Module] --> [Tensor_EValue]
    end

    subgraph "JNI Layer (fbjni)"
        [LlmModule_Module] --> [ExecuTorchLlmJni_ExecuTorchModuleJni]
        [Tensor_EValue] --> [TensorHybrid_JEValue]
    end

    subgraph "C++ Extension Layer"
        [ExecuTorchLlmJni_ExecuTorchModuleJni] --> [extension_Module]
        [ExecuTorchLlmJni_ExecuTorchModuleJni] --> [llm_IRunner]
        [extension_Module] --> [Runtime_Method_execute]
    end

    subgraph "Native Backends"
        [Runtime_Method_execute] --> [XNNPACK]
        [Runtime_Method_execute] --> [Vulkan]
        [Runtime_Method_execute] --> [QNN_Qualcomm]
        [Runtime_Method_execute] --> [Neuron_MediaTek]
    end
```
**Sources:** `extension/android/executorch_android/src/main/java/org/pytorch/executorch/Module.kt` [1-50](), `extension/android/jni/jni_layer.cpp` [47-124](), `extension/android/jni/jni_layer_llama.cpp` [85-150]()

## Java and Kotlin API

The primary entry points for Android developers are the `Module`, `LlmModule`, and `AsrModule` classes, which wrap native pointers using `HybridData` [extension/android/BUCK:13-20](), [extension/android/BUCK:50-57]().

### General Purpose Module
The `org.pytorch.executorch.Module` class manages the lifecycle of a standard `.pte` model file [extension/android/BUCK:13-20]().
*   **Loading:** Supports multiple loading modes including file and memory-mapped variants (`LOAD_MODE_FILE`, `LOAD_MODE_MMAP`, `LOAD_MODE_MMAP_USE_MLOCK`) [extension/android/jni/jni_layer_llama.cpp:126-141]().
*   **Execution:** The `forward()` and `execute()` methods take input `EValue` arrays and return execution results [extension/android/jni/jni_layer.cpp:53-124]().
*   **Threading:** Allows configuring performant core counts and threadpools during initialization [extension/android/jni/jni_layer_llama.cpp:156-166]().

### LLM and ASR Modules
*   **`org.pytorch.executorch.extension.llm.LlmModule`**: Specialized wrapper for text generation and multimodal models, handling tokenization, streaming generation callbacks (`LlmCallback`), and stats reporting [extension/android/jni/jni_layer_llama.cpp:53-83](), [extension/android/jni/jni_layer_llama.cpp:85-124]().
*   **`org.pytorch.executorch.extension.asr.AsrModule`**: Specialized wrapper for Automatic Speech Recognition workflows via `AsrCallback` and `AsrTranscribeConfig` [extension/android/CMakeLists.txt:181-186]().

### Data Types
*   **Tensor**: Wraps native tensor metadata and uses direct `ByteBuffer` allocation to achieve zero-copy data sharing between Java and C++ [extension/android/jni/jni_layer.cpp:54-124]().
*   **EValue**: Represents ExecuTorch runtime values (tensors, scalars, strings, lists) [extension/android/BUCK:13]().

**Sources:** `extension/android/BUCK` [13-57](), `extension/android/jni/jni_layer.cpp` [54-124](), `extension/android/jni/jni_layer_llama.cpp` [53-124]()

## JNI Layer Implementation

The JNI layer bridges Java objects and C++ runtime entities utilizing `fbjni` [extension/android/CMakeLists.txt:29-71]().

### Code Entity Association Diagram
This diagram maps the Java API classes to their corresponding C++ JNI hybrid implementation classes.

```mermaid
classDiagram
    class "org.pytorch.executorch.Module" {
        +initHybrid()
        +executeNative()
    }
    class "executorch_jni::ExecuTorchModuleJni" {
        +initHybrid()
        +executeNative()
    }
    class "org.pytorch.executorch.extension.llm.LlmModule" {
        +initHybrid()
        +generate()
    }
    class "executorch_jni::ExecuTorchLlmJni" {
        +initHybrid()
        +generate()
    }
    class "org.pytorch.executorch.Tensor" {
        +nativeNewTensor()
    }
    class "executorch::extension::TensorHybrid" {
        +newJTensorFromTensor()
        +newTensorFromJTensor()
    }

    "org.pytorch.executorch.Module" ..> "executorch_jni::ExecuTorchModuleJni" : HybridClass
    "org.pytorch.executorch.extension.llm.LlmModule" ..> "executorch_jni::ExecuTorchLlmJni" : HybridClass
    "org.pytorch.executorch.Tensor" ..> "executorch::extension::TensorHybrid" : HybridClass
```
**Sources:** `extension/android/jni/jni_layer.cpp` [54-124](), `extension/android/jni/jni_layer_llama.cpp` [85-98](), `extension/android/BUCK` [13-57]()

### Key JNI Source Files
1.  **`jni_layer.cpp`**: Implements general module management and `TensorHybrid` for tensor wrapping and buffer sharing [extension/android/jni/jni_layer.cpp:54-180]().
2.  **`jni_layer_llama.cpp`**: Implements `ExecuTorchLlmJni` and `ExecuTorchLlmCallbackJni` to manage `llm::IRunner` instances, multimodal inputs, streaming text tokens via `onResult`, and performance statistics via `onStats` [extension/android/jni/jni_layer_llama.cpp:53-192]().
3.  **`jni_layer_asr.cpp`**: Provides JNI bindings for ASR transcription runners [extension/android/CMakeLists.txt:183]().

**Sources:** `extension/android/jni/jni_layer.cpp` [54-180](), `extension/android/jni/jni_layer_llama.cpp` [53-192](), `extension/android/CMakeLists.txt` [181-186]()

## Build System and CMake Configuration

The Android extension build combines CMake for compiling native shared libraries against the Android NDK and Gradle for packaging Java sources and native binaries into an Android Archive (`.aar`) [extension/android/CMakeLists.txt:7-132](), [scripts/build_android_library.sh:15-98](), [extension/android/executorch_android/build.gradle:10-58]().

### Native Build (CMake)
The root CMake configuration for Android (`extension/android/CMakeLists.txt`) handles dependency acquisition (such as downloading `fbjni` from Maven if not present) and configures native target libraries [extension/android/CMakeLists.txt:35-71]().
*   **Backend Flags**: Toggles hardware delegates via CMake options like `EXECUTORCH_BUILD_QNN`, `EXECUTORCH_BUILD_VULKAN`, and `EXECUTORCH_BUILD_LLAMA_JNI` [scripts/build_android_library.sh:38-56]().
*   **Target Architectures**: Typically compiles for `arm64-v8a` and `x86_64` ABIs [scripts/build_android_library.sh:101-105]().

### AAR Packaging (Gradle)
The `scripts/build_android_library.sh` build script orchestrates the end-to-end compilation:
1. Runs CMake configuration and builds native targets for each ABI [scripts/build_android_library.sh:38-66]().
2. Optionally strips debug symbols from `.so` libraries using `llvm-strip` for release builds [scripts/build_android_library.sh:86-89]().
3. Invokes `./gradlew build` inside `extension/android/` to generate `executorch.aar` [scripts/build_android_library.sh:90-97]().

**Sources:** `extension/android/CMakeLists.txt` [7-132](), `scripts/build_android_library.sh` [15-98](), `extension/android/executorch_android/build.gradle` [10-58]()

## Instrumentation Tests

ExecuTorch includes comprehensive Android instrumentation tests executed via Gradle and Android emulators [scripts/build_android_library.sh:93](), [.github/workflows/_android.yml:49-117]().
*   **`ModuleInstrumentationTest.kt`**: Validates basic module loading, input execution, and tensor operations.
*   **`LlmModuleInstrumentationTest.kt`**: Tests end-to-end text generation workflows using `LlmModule`.
*   **`RuntimeInstrumentationTest.kt`**: Verifies low-level runtime error conditions and method metadata parsing.

**Sources:** `.github/workflows/_android.yml` [49-55](), `extension/android/executorch_android/build.gradle` [37](), `extension/android/executorch_android/build.gradle` [71-76]()

## Android Release Artifact Workflow

Automated CI workflows build and publish Android release artifacts on GitHub Actions [.github/workflows/android-release-artifacts.yml:1-50]().

### Release Pipeline Flow
1.  **Docker Environment**: Resolves the appropriate CI container image (`executorch-ubuntu-22.04-clang12-android`) [.github/workflows/android-release-artifacts.yml:52-55](), [.github/workflows/android-release-artifacts.yml:110]().
2.  **Artifact Verification**: Checks S3 storage to see if an AAR with the requested version and flavor (`xnnpack`, `vulkan`, `qnn`, `all`) already exists [.github/workflows/android-release-artifacts.yml:56-97]().
3.  **Build Execution**: Configures NDK environment variables, downloads backend SDK dependencies (such as the QNN SDK when `EXECUTORCH_BUILD_QNN=ON`), and compiles the library [.github/workflows/android-release-artifacts.yml:116-176]().
4.  **Maven Publishing**: Signs and uploads artifacts to Maven Central via the `vanniktech.maven.publish` Gradle plugin when requested [.github/workflows/android-release-artifacts.yml:109](), [extension/android/executorch_android/build.gradle:14](), [extension/android/executorch_android/build.gradle:81-83]().

**Sources:** `.github/workflows/android-release-artifacts.yml` [1-176](), [extension/android/executorch_android/build.gradle:14-83]()

---

# Page: Apple iOS/macOS Extension

# Apple iOS/macOS Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/test_ios_ci.sh](.ci/scripts/test_ios_ci.sh)
- [.github/workflows/apple.yml](.github/workflows/apple.yml)
- [.github/workflows/build-presets.yml](.github/workflows/build-presets.yml)
- [CMakePresets.json](CMakePresets.json)
- [Package.swift](Package.swift)
- [backends/apple/coreml/BUCK](backends/apple/coreml/BUCK)
- [backends/apple/coreml/CMakeLists.txt](backends/apple/coreml/CMakeLists.txt)
- [backends/apple/coreml/runtime/delegate/ETCoreMLModel.h](backends/apple/coreml/runtime/delegate/ETCoreMLModel.h)
- [backends/apple/coreml/runtime/delegate/ETCoreMLModel.mm](backends/apple/coreml/runtime/delegate/ETCoreMLModel.mm)
- [backends/apple/coreml/runtime/delegate/ETCoreMLModelCache.h](backends/apple/coreml/runtime/delegate/ETCoreMLModelCache.h)
- [backends/apple/coreml/runtime/delegate/ETCoreMLModelCache.mm](backends/apple/coreml/runtime/delegate/ETCoreMLModelCache.mm)
- [backends/apple/coreml/runtime/delegate/ETCoreMLModelManager.mm](backends/apple/coreml/runtime/delegate/ETCoreMLModelManager.mm)
- [backends/apple/coreml/runtime/test/ETCoreMLModelCacheTests.mm](backends/apple/coreml/runtime/test/ETCoreMLModelCacheTests.mm)
- [backends/apple/coreml/runtime/test/pixel_buffer_binding_test.mm](backends/apple/coreml/runtime/test/pixel_buffer_binding_test.mm)
- [backends/apple/coreml/runtime/workspace/executorchcoreml.xcodeproj/project.pbxproj](backends/apple/coreml/runtime/workspace/executorchcoreml.xcodeproj/project.pbxproj)
- [backends/apple/coreml/runtime/workspace/executorchcoreml.xcodeproj/xcshareddata/xcschemes/executorchcoreml_tests.xcscheme](backends/apple/coreml/runtime/workspace/executorchcoreml.xcodeproj/xcshareddata/xcschemes/executorchcoreml_tests.xcscheme)
- [backends/apple/coreml/targets.bzl](backends/apple/coreml/targets.bzl)
- [docs/source/_static/img/swiftpm_xcode.mp4](docs/source/_static/img/swiftpm_xcode.mp4)
- [docs/source/_static/img/swiftpm_xcode.png](docs/source/_static/img/swiftpm_xcode.png)
- [docs/source/_static/img/swiftpm_xcode1.png](docs/source/_static/img/swiftpm_xcode1.png)
- [docs/source/_static/img/swiftpm_xcode2.png](docs/source/_static/img/swiftpm_xcode2.png)
- [docs/source/using-executorch-ios.md](docs/source/using-executorch-ios.md)
- [examples/apple/coreml/executor_runner/coreml_executor_runner.xcodeproj/project.pbxproj](examples/apple/coreml/executor_runner/coreml_executor_runner.xcodeproj/project.pbxproj)
- [extension/apple/CMakeLists.txt](extension/apple/CMakeLists.txt)
- [extension/apple/ExecuTorch/Exported/ExecuTorch+Module.swift](extension/apple/ExecuTorch/Exported/ExecuTorch+Module.swift)
- [extension/apple/ExecuTorch/Exported/ExecuTorch+Tensor.swift](extension/apple/ExecuTorch/Exported/ExecuTorch+Tensor.swift)
- [extension/apple/ExecuTorch/Exported/ExecuTorch+Value.swift](extension/apple/ExecuTorch/Exported/ExecuTorch+Value.swift)
- [extension/apple/ExecuTorch/Exported/ExecuTorch.h](extension/apple/ExecuTorch/Exported/ExecuTorch.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchError.h](extension/apple/ExecuTorch/Exported/ExecuTorchError.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchError.m](extension/apple/ExecuTorch/Exported/ExecuTorchError.m)
- [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h](extension/apple/ExecuTorch/Exported/ExecuTorchModule.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm](extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm)
- [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h](extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.mm](extension/apple/ExecuTorch/Exported/ExecuTorchTensor.mm)
- [extension/apple/ExecuTorch/Exported/ExecuTorchValue.h](extension/apple/ExecuTorch/Exported/ExecuTorchValue.h)
- [extension/apple/ExecuTorch/Exported/ExecuTorchValue.mm](extension/apple/ExecuTorch/Exported/ExecuTorchValue.mm)
- [extension/apple/ExecuTorch/Internal/ExecuTorchUtils.h](extension/apple/ExecuTorch/Internal/ExecuTorchUtils.h)
- [extension/apple/ExecuTorch/Internal/ExecuTorchUtils.mm](extension/apple/ExecuTorch/Internal/ExecuTorchUtils.mm)
- [extension/apple/ExecuTorch/__tests__/ModuleTest.swift](extension/apple/ExecuTorch/__tests__/ModuleTest.swift)
- [extension/apple/ExecuTorch/__tests__/ObjC/ModuleTestObjC.m](extension/apple/ExecuTorch/__tests__/ObjC/ModuleTestObjC.m)
- [extension/apple/ExecuTorch/__tests__/TensorTest.swift](extension/apple/ExecuTorch/__tests__/TensorTest.swift)
- [extension/apple/ExecuTorch/__tests__/ValueTest.swift](extension/apple/ExecuTorch/__tests__/ValueTest.swift)
- [extension/llm/apple/CMakeLists.txt](extension/llm/apple/CMakeLists.txt)
- [runtime/core/span.h](runtime/core/span.h)
- [runtime/core/test/span_test.cpp](runtime/core/test/span_test.cpp)
- [scripts/build_apple_frameworks.sh](scripts/build_apple_frameworks.sh)
- [scripts/build_apple_llm_demo.sh](scripts/build_apple_llm_demo.sh)
- [scripts/create_frameworks.sh](scripts/create_frameworks.sh)
- [scripts/test_ios.sh](scripts/test_ios.sh)
- [tools/cmake/preset/README.md](tools/cmake/preset/README.md)
- [tools/cmake/preset/apple_common.cmake](tools/cmake/preset/apple_common.cmake)
- [tools/cmake/preset/linux.cmake](tools/cmake/preset/linux.cmake)
- [tools/cmake/preset/llm.cmake](tools/cmake/preset/llm.cmake)
- [tools/cmake/preset/macos.cmake](tools/cmake/preset/macos.cmake)
- [tools/cmake/preset/windows.cmake](tools/cmake/preset/windows.cmake)

</details>



The Apple iOS/macOS Extension provides a high-level Swift and Objective-C interface for ExecuTorch, enabling seamless integration of PyTorch models into Apple ecosystem applications. It abstracts the underlying C++ runtime into idiomatic Apple frameworks and provides automated tooling for building optimized binaries for iPhone, iPad, and Mac.

## Architecture Overview

The Apple extension is structured as a layered system that bridges the C++ `executorch::extension::Module` and `executorch::runtime::Tensor` classes to the Swift/ObjC `Module` and `AnyTensor` classes.

### Data Flow and Entity Mapping

The following diagram illustrates how high-level Swift entities map to the underlying C++ implementation and the physical `.pte` (ExecuTorch Program) files.

**Entity Mapping: Swift to C++ Runtime**

```mermaid
graph TD
    subgraph "Swift/ObjC Layer (Natural Language Space)"
        A["Module (ExecuTorchModule)"]
        B["AnyTensor (ExecuTorchTensor)"]
        C["Value (ExecuTorchValue)"]
        D["MethodMetadata"]
    end

    subgraph "C++ Extension Layer (Code Entity Space)"
        E["executorch::extension::Module"]
        F["executorch::extension::TensorPtr"]
        G["executorch::runtime::EValue"]
        H["executorch::runtime::MethodMeta"]
    end

    subgraph "Storage/Hardware"
        I[".pte File"]
        J[".ptd External Data"]
        K["Metal/MPS/CoreML Backend"]
    end

    A -- "wraps" --> E
    B -- "wraps" --> F
    C -- "wraps" --> G
    D -- "wraps" --> H

    E -- "loads via DataLoader" --> I
    E -- "references" --> J
    E -- "dispatches to" --> K
```
Sources: [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h:128-129](), [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h:90-92](), [extension/apple/ExecuTorch/Exported/ExecuTorchValue.h:58-60](), [extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm:17-18]()

---

## Core API Components

### 1. ExecuTorchModule
The `ExecuTorchModule` class acts as the primary entry point for model lifecycle management. It handles loading the program from disk and managing the execution of specific methods.

*   **Initialization**: Supports multiple loading modes including standard file I/O and `mmap` for reduced memory overhead [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h:132-145]().
*   **Verification**: Provides verification levels (`Minimal`, `InternalConsistency`) to ensure the integrity of the loaded Flatbuffer program [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h:118-121]().
*   **Method Execution**: Methods are executed by passing an array of `ExecuTorchValue` objects and receiving results back in the same format [extension/apple/ExecuTorch/Exported/ExecuTorchModule.mm:229-254]().
*   **Metadata**: Exposes `ExecuTorchMethodMetadata` which includes input/output tags, tensor metadata, and memory-planned buffer sizes [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h:51-94]().

### 2. ExecuTorchTensor (AnyTensor)
This class encapsulates the native `TensorPtr` and provides a Swift-friendly way to interact with multidimensional data.

*   **Metadata Access**: Exposes `shape`, `strides`, `dimensionOrder`, and `dataType` [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h:106-127]().
*   **Memory Management**: Supports `bytesNoCopy` initializers to allow the runtime to point directly at existing Swift/Data memory buffers, avoiding expensive copies [extension/apple/ExecuTorch/__tests__/TensorTest.swift:57-61]().
*   **Resizing**: Allows dynamic resizing of tensors via `resizeToShape:error:` if the model was exported with dynamic shape support [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.mm:223-236]().

### 3. ExecuTorchValue
A wrapper for `executorch::runtime::EValue`, representing the variant type used for inputs and outputs. Supported types include Tensors, Strings, Doubles, Integers, and Booleans [extension/apple/ExecuTorch/Exported/ExecuTorchValue.h:18-25](), [extension/apple/ExecuTorch/Exported/ExecuTorchValue.h:58-80]().

### 4. ExecuTorchError
Maps underlying C++ execution errors and error codes into standard Apple `NSError` domains and codes, ensuring idiomatic error handling in Swift and Objective-C try/catch blocks [extension/apple/ExecuTorch/Exported/ExecuTorchError.h:1-50]().

Sources: [extension/apple/ExecuTorch/Exported/ExecuTorchModule.h:106-129](), [extension/apple/ExecuTorch/Exported/ExecuTorchTensor.h:18-62](), [extension/apple/ExecuTorch/Exported/ExecuTorchValue.h:18-80](), [extension/apple/ExecuTorch/Exported/ExecuTorchError.h:1-50]()

---

## Build System, Framework Structure, and Package.swift

ExecuTorch uses a specialized pipeline to package C++ static libraries into Apple `.xcframework` bundles. This allows developers to include ExecuTorch via Swift Package Manager (SPM).

### Build Pipeline and Presets (`build_apple_frameworks.sh` & `CMakePresets.json`)
The script `scripts/build_apple_frameworks.sh` automates cross-compilation using CMake presets (`apple-framework-ios`, `apple-framework-ios-simulator`, and `apple-framework-macos`) defined in `CMakePresets.json` [scripts/build_apple_frameworks.sh:10-14](), [CMakePresets.json:101-114]().

**Framework Composition**
The script groups static libraries into logical frameworks:
*   **executorch.xcframework**: Contains the core runtime (`libexecutorch.a`), memory management, and extensions [scripts/build_apple_frameworks.sh:23-37]().
*   **executorch_dump.xcframework**: Profiles execution using `libetdump.a` and `libextension_etdump_apple.a` [scripts/build_apple_frameworks.sh:92-100]().
*   **backend_coreml.xcframework**: Includes the CoreML delegate for hardware acceleration [scripts/build_apple_frameworks.sh:112-116]().
*   **kernels_optimized.xcframework**: Contains accelerated CPU kernels using the Accelerate framework [scripts/build_apple_frameworks.sh:134-140]().

### Swift Package Manager Integration (`Package.swift`)
The `Package.swift` file defines the dependency graph and uses a `deliverables` helper function to generate standard and `_debug` variants of products and targets [Package.swift:25-44](). It links required system frameworks like `CoreML`, `Metal`, and `Accelerate`.

**Framework Dependencies Diagram**

```mermaid
graph TD
    subgraph "Swift Package Targets"
        SPM_ET["executorch_with_dependencies"]
        SPM_LLM["executorch_llm_with_dependencies"]
        SPM_OPT["kernels_optimized_with_dependencies"]
    end

    subgraph "XCFramework Binaries (cmake-out/)"
        BIN_CORE["executorch.xcframework"]
        BIN_LLM["executorch_llm.xcframework"]
        BIN_KERN["kernels_optimized.xcframework"]
    end

    subgraph "System Frameworks"
        SF_ACC["Accelerate.framework"]
        SF_ML["CoreML.framework"]
        SF_MTL["Metal.framework"]
    end

    SPM_ET --> BIN_CORE
    SPM_LLM --> BIN_LLM
    SPM_LLM --> SPM_ET
    SPM_OPT --> BIN_KERN
    SPM_OPT --> SF_ACC
```
Sources: [scripts/build_apple_frameworks.sh:10-140](), [CMakePresets.json:101-114](), [Package.swift:25-110]()

---

## CI/CD Pipeline (`apple.yml`)

The Apple platform integration is continuously validated via GitHub Actions in `.github/workflows/apple.yml`. 

*   **Triggers**: Runs on pushes to `main` or release branches, daily schedules, and pull requests touching Apple-specific paths (`backends/apple/**`, `extension/apple/**`, `Package.swift`, `scripts/build_apple_frameworks.sh`) [.github/workflows/apple.yml:1-33]().
*   **Jobs**: 
    *   `set-version`: Determines the semantic version based on `version.txt` and guards against duplicate S3 uploads for swiftpm tags [.github/workflows/apple.yml:40-90]().
    *   `build-demo-ios`: Runs on macOS runners (`macos-15-xlarge`), sets up the iOS signing certificate and provisioning profile via `.ci/scripts/setup-ios.sh`, configures macOS dependencies, and builds/tests the iOS demo app [.github/workflows/apple.yml:92-132]().
    *   `upload-demo-ios`: Publishes test artifacts to S3 using AWS OpenID Connect credentials [.github/workflows/apple.yml:134-171]().

Sources: [.github/workflows/apple.yml:1-171]()

---

## Dump Extension and Benchmarking

ExecuTorch provides profiling and debugging capabilities on Apple devices via the dump extension and the Apple benchmark app.

*   **ETDump Integration**: The `executorch_dump` framework embeds `libetdump.a` and `libextension_etdump_apple.a` to collect invocation metrics, operator timings, and memory stats [scripts/build_apple_frameworks.sh:92-100]().
*   **Apple Benchmark Framework**: Utilizes a native Xcode project (`Benchmark.xcodeproj`) to measure inference latency and power usage on physical Apple devices [docs/source/using-executorch-ios.md:144-162]().
*   **Linkage Requirements**: To guarantee static initializers for kernels and backends are properly registered at app startup, developers must include the `-all_load` or `-force_load` linker flags in Xcode settings [docs/source/using-executorch-ios.md:20-23]().

Sources: [scripts/build_apple_frameworks.sh:92-100](), [docs/source/using-executorch-ios.md:20-25]()

---

# Page: On-Device Training

# On-Device Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/test-native.sh](.ci/scripts/test-native.sh)
- [.ci/scripts/test_native_llm_runner.py](.ci/scripts/test_native_llm_runner.py)
- [.ci/scripts/tests/test_torch_cpu_library_cmake.py](.ci/scripts/tests/test_torch_cpu_library_cmake.py)
- [.ci/scripts/wheel/test_cuda_linux.py](.ci/scripts/wheel/test_cuda_linux.py)
- [.github/workflows/test-native.yml](.github/workflows/test-native.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [backends/native/README.md](backends/native/README.md)
- [backends/native/examples/CMakeLists.txt](backends/native/examples/CMakeLists.txt)
- [backends/native/examples/hf_llm/runtime/CMakeLists.txt](backends/native/examples/hf_llm/runtime/CMakeLists.txt)
- [backends/native/examples/vision/BUCK](backends/native/examples/vision/BUCK)
- [backends/native/examples/vision/CMakeLists.txt](backends/native/examples/vision/CMakeLists.txt)
- [backends/native/examples/vision/ClassificationRunner.cpp](backends/native/examples/vision/ClassificationRunner.cpp)
- [backends/native/examples/vision/ClassificationRunner.h](backends/native/examples/vision/ClassificationRunner.h)
- [backends/native/examples/vision/run_classification.cpp](backends/native/examples/vision/run_classification.cpp)
- [backends/native/examples/vision/run_classification_cpu.cpp](backends/native/examples/vision/run_classification_cpu.cpp)
- [backends/native/examples/vision/run_classification_ggml_cpu.cpp](backends/native/examples/vision/run_classification_ggml_cpu.cpp)
- [codegen/tools/CMakeLists.txt](codegen/tools/CMakeLists.txt)
- [codegen/tools/selective_build.cpp](codegen/tools/selective_build.cpp)
- [codegen/tools/selective_build.pyi](codegen/tools/selective_build.pyi)
- [examples/qualcomm/qaihub_scripts/llama/CMakeLists.txt](examples/qualcomm/qaihub_scripts/llama/CMakeLists.txt)
- [extension/aten_util/aten_bridge.cpp](extension/aten_util/aten_bridge.cpp)
- [extension/aten_util/aten_bridge.h](extension/aten_util/aten_bridge.h)
- [extension/aten_util/aten_device.h](extension/aten_util/aten_device.h)
- [extension/aten_util/targets.bzl](extension/aten_util/targets.bzl)
- [extension/aten_util/test/aten_bridge_test.cpp](extension/aten_util/test/aten_bridge_test.cpp)
- [extension/benchmark/apple/Benchmark/Benchmark.xcodeproj/project.pbxproj](extension/benchmark/apple/Benchmark/Benchmark.xcodeproj/project.pbxproj)
- [extension/llm/custom_ops/CMakeLists.txt](extension/llm/custom_ops/CMakeLists.txt)
- [extension/llm/runner/CMakeLists.txt](extension/llm/runner/CMakeLists.txt)
- [extension/training/CMakeLists.txt](extension/training/CMakeLists.txt)
- [extension/training/examples/XOR/export_model.py](extension/training/examples/XOR/export_model.py)
- [extension/training/examples/XOR/targets.bzl](extension/training/examples/XOR/targets.bzl)
- [extension/training/examples/XOR/test/test_export.py](extension/training/examples/XOR/test/test_export.py)
- [extension/training/examples/XOR/train.cpp](extension/training/examples/XOR/train.cpp)
- [kernels/portable/cpu/test/scalar_utils_test.cpp](kernels/portable/cpu/test/scalar_utils_test.cpp)
- [runtime/core/array_ref.h](runtime/core/array_ref.h)
- [runtime/core/exec_aten/util/test/operator_impl_example_test.cpp](runtime/core/exec_aten/util/test/operator_impl_example_test.cpp)
- [runtime/core/exec_aten/util/test/scalar_type_util_test.cpp](runtime/core/exec_aten/util/test/scalar_type_util_test.cpp)
- [runtime/core/hierarchical_allocator.h](runtime/core/hierarchical_allocator.h)
- [runtime/core/portable_type/scalar_type.h](runtime/core/portable_type/scalar_type.h)
- [runtime/core/test/hierarchical_allocator_test.cpp](runtime/core/test/hierarchical_allocator_test.cpp)
- [runtime/executor/memory_manager.h](runtime/executor/memory_manager.h)
- [runtime/executor/test/memory_manager_test.cpp](runtime/executor/test/memory_manager_test.cpp)
- [runtime/platform/assert.h](runtime/platform/assert.h)
- [runtime/platform/test/executor_pal_death_test.cpp](runtime/platform/test/executor_pal_death_test.cpp)
- [shim_et/third-party/nlohmann-json/BUCK](shim_et/third-party/nlohmann-json/BUCK)
- [shim_et/third-party/nlohmann-json/targets.bzl](shim_et/third-party/nlohmann-json/targets.bzl)
- [shim_et/xplat/executorch/build/env_interface.bzl](shim_et/xplat/executorch/build/env_interface.bzl)
- [tools/cmake/Codegen.cmake](tools/cmake/Codegen.cmake)
- [tools/cmake/Utils.cmake](tools/cmake/Utils.cmake)
- [tools/cmake/executorch-config.cmake](tools/cmake/executorch-config.cmake)
- [tools/cmake/preset/default.cmake](tools/cmake/preset/default.cmake)

</details>



The on-device training infrastructure in ExecuTorch (`extension/training/`) provides experimental capabilities for executing model fine-tuning and adaptation directly on edge devices. Unlike standard inference workflows, on-device training requires joint graph capture for forward and backward passes, mutable weight management, gradient computation, and in-place parameter updates via optimization algorithms like SGD.

---

## 1. Architecture and Compilation Pipeline

Enabling training on edge devices requires capturing both the forward computation graph and the gradient-generating backward pass into a single execution artifact. ExecuTorch accomplishes this via PyTorch's experimental joint graph capture utilities.

### Joint Graph Capture and EXIR Transformation
During model export, the training pipeline utilizes PyTorch export mechanisms to generate a joint graph combining the forward pass and its corresponding backward pass [extension/training/examples/XOR/export_model.py:18-28](). This joint graph is lowered through `to_edge()` into an `EdgeProgramManager` and subsequently serialized via `to_executorch()` with `external_mutable_weights=True` to ensure model parameters and optimizer states reside in writable memory segments rather than read-only read-only constants [extension/training/examples/XOR/export_model.py:33-35]().

**Training Export Architecture**
```mermaid
graph TD
    subgraph "PyTorch Export Space"
        A[nn.Module] -->|torch.export.export| B[ExportedProgram]
        B -->|_export_forward_backward| C[JointExportedProgram]
    end

    subgraph "EXIR Transformation Space"
        C -->|to_edge| D[EdgeProgramManager]
        D -->|to_executorch| E[ExecutorchProgramManager]
    end

    subgraph "Serialization Space"
        E -->|write_tensor_data_to_file| F[PTE Binary .pte]
    end

    subgraph "Runtime Execution Space"
        F -->|DataLoader| G[TrainingModule]
        G -->|Method::execute| H[Gradient Tensors]
        H -->|SGD::step| I[Updated Weights]
    end
```
Sources: [extension/training/examples/XOR/export_model.py:18-35](), [extension/training/CMakeLists.txt:21-35]()

---

## 2. TrainingModule, State Dict, and Pybindings

The runtime infrastructure for training is anchored by the `TrainingModule` class and its corresponding Python and Java bindings, which manage program lifecycle, parameter buffers, and execution state.

### C++ and Java Runtime Wrappers
* **`TrainingModule`**: Defined in `extension/training/module/`, this C++ class manages the loaded training program, input/output tensors, state dictionaries, and execution of individual methods (such as `forward_backward`). It links against `executorch_core`, `extension_data_loader`, `extension_module_static`, `extension_tensor`, and `extension_flat_tensor` [extension/training/CMakeLists.txt:21-35]().
* **Python Bindings (`_training_lib`)**: The pybind11 module defined at `extension/training/pybindings/_training_lib.cpp` exposes training capabilities to Python [extension/training/CMakeLists.txt:83-84](). It links against `${TORCH_PYTHON_LIBRARY}`, `etdump`, `aten_bridge`, and `extension_training` [extension/training/CMakeLists.txt:59-67]().
* **Android Java API**: The `TrainingModule` and `SGD` Java wrappers in `org.pytorch.executorch.training` interface with the native C++ layer via JNI (`jni_layer_training.cpp`) [extension/android/jni/jni_layer_training.cpp:76-80](), enabling mobile applications to inspect and update model weights.

**Code Entity Mapping: Training Runtime Components**
```mermaid
graph LR
    subgraph "Python / Java Space"
        JTM["org.pytorch.executorch.training.TrainingModule"]
        JSGD["org.pytorch.executorch.training.SGD"]
    end

    subgraph "JNI Bridge Space"
        JNI["jni_layer_training.cpp"]
    end

    subgraph "C++ Code Entity Space"
        TM["executorch::extension::training::TrainingModule"]
        SGD_CPP["executorch::extension::training::optimizer::SGD"]
        M["executorch::runtime::Method"]
        DL["executorch::extension::DataLoader"]
    end

    JTM -->|JNI Calls| JNI
    JSGD -->|JNI Calls| JNI
    JNI --> TM
    JNI --> SGD_CPP
    TM -->|loads via| DL
    TM -->|invokes| M
```
Sources: [extension/training/CMakeLists.txt:83-84](), [extension/android/jni/jni_layer_training.cpp:76-80]()

---

## 3. SGD Optimizer and Runtime Execution

Once the joint graph executes `forward_backward`, the resulting gradient tensors are made available to on-device optimization routines.

### Stochastic Gradient Descent (SGD) Implementation
The experimental SGD optimizer (`extension/training/optimizer/`) processes parameter gradients and applies in-place weight updates during the training loop.
* **Update Step**: The optimizer iterates over registered mutable weight tensors, applying gradient scaling and weight decay according to configured hyperparameters.
* **Native & Managed Integration**: Native optimizer structures are bridged to Android via `_training_lib` and Java `SGD` classes [extension/android/executorch_android/src/main/java/org/pytorch/executorch/training/SGD.java:17-36]().

Sources: [extension/training/CMakeLists.txt:153-158](), [extension/android/executorch_android/src/main/java/org/pytorch/executorch/training/SGD.java:17-36]()

---

## 4. XOR Training Example

The XOR example (`extension/training/examples/XOR/`) provides a complete reference implementation demonstrating end-to-end model export, compilation, and on-device training.

### Components of the XOR Example
1. **Export Script (`export_model.py`)**: Captures the joint forward-backward graph for a simple multi-layer perceptron trained on the XOR logical function, configuring external mutable weights and serializing to `xor.pte` [extension/training/examples/XOR/export_model.py:18-35]().
2. **C++ Executable (`train.cpp`)**: A standalone binary target `train_xor` defined in CMake, linking against `extension_training`, `portable_ops_lib`, `extension_tensor`, and `program_schema` to execute the training loop natively [extension/training/CMakeLists.txt:37-49]().
3. **Verification Tests (`test_export.py`)**: Validates that joint graph export and execution produce correct gradient trajectories and loss reduction [extension/training/examples/XOR/test/test_export.py]().

Sources: [extension/training/CMakeLists.txt:37-49](), [extension/training/examples/XOR/export_model.py:18-35]()

---

# Page: Embedded and Web Targets

# Embedded and Web Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/setup-webgpu-linux-deps.sh](.ci/scripts/setup-webgpu-linux-deps.sh)
- [.ci/scripts/test_espressif.sh](.ci/scripts/test_espressif.sh)
- [.claude/skills/cortex-m/SKILL.md](.claude/skills/cortex-m/SKILL.md)
- [.github/workflows/test-espressif.yml](.github/workflows/test-espressif.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [backends/arm/cmsis_pack/README.md](backends/arm/cmsis_pack/README.md)
- [backends/arm/cmsis_pack/test/all_ops/generate_test_models.py](backends/arm/cmsis_pack/test/all_ops/generate_test_models.py)
- [backends/arm/scripts/aot_arm_compiler.py](backends/arm/scripts/aot_arm_compiler.py)
- [backends/arm/test/assets/export_memory_planning_mem_id_3.py](backends/arm/test/assets/export_memory_planning_mem_id_3.py)
- [backends/cortex_m/README.md](backends/cortex_m/README.md)
- [backends/cortex_m/library/__init__.py](backends/cortex_m/library/__init__.py)
- [backends/cortex_m/passes/cortex_m_pass.py](backends/cortex_m/passes/cortex_m_pass.py)
- [backends/cortex_m/target_config.py](backends/cortex_m/target_config.py)
- [backends/cortex_m/test/misc/test_quantization.py](backends/cortex_m/test/misc/test_quantization.py)
- [backends/cortex_m/test/misc/test_target_config.py](backends/cortex_m/test/misc/test_target_config.py)
- [backends/cortex_m/test/models/__init__.py](backends/cortex_m/test/models/__init__.py)
- [backends/cortex_m/test/models/test_deep_autoencoder.py](backends/cortex_m/test/models/test_deep_autoencoder.py)
- [backends/cortex_m/test/models/test_ds_cnn.py](backends/cortex_m/test/models/test_ds_cnn.py)
- [backends/cortex_m/test/models/test_mobilenet_v1_025.py](backends/cortex_m/test/models/test_mobilenet_v1_025.py)
- [backends/cortex_m/test/models/test_mobilenet_v2.py](backends/cortex_m/test/models/test_mobilenet_v2.py)
- [backends/cortex_m/test/models/test_mobilenet_v3.py](backends/cortex_m/test/models/test_mobilenet_v3.py)
- [backends/cortex_m/test/models/test_nn_functional.py](backends/cortex_m/test/models/test_nn_functional.py)
- [backends/cortex_m/test/models/test_nn_modules.py](backends/cortex_m/test/models/test_nn_modules.py)
- [backends/cortex_m/test/models/test_resnet8.py](backends/cortex_m/test/models/test_resnet8.py)
- [backends/cortex_m/test/models/test_silero_vad.py](backends/cortex_m/test/models/test_silero_vad.py)
- [backends/cortex_m/test/models/test_torch_functions.py](backends/cortex_m/test/models/test_torch_functions.py)
- [backends/cortex_m/test/models/test_wav2letter.py](backends/cortex_m/test/models/test_wav2letter.py)
- [backends/cortex_m/test/models/test_yolo11.py](backends/cortex_m/test/models/test_yolo11.py)
- [backends/cortex_m/test/test_explicit_layout.py](backends/cortex_m/test/test_explicit_layout.py)
- [backends/espressif/README.md](backends/espressif/README.md)
- [backends/espressif/__init__.py](backends/espressif/__init__.py)
- [backends/espressif/espnn_preprocess.py](backends/espressif/espnn_preprocess.py)
- [backends/espressif/espnn_runtime/CMakeLists.txt](backends/espressif/espnn_runtime/CMakeLists.txt)
- [backends/espressif/espnn_runtime/Kconfig](backends/espressif/espnn_runtime/Kconfig)
- [backends/espressif/espnn_runtime/idf_component.yml](backends/espressif/espnn_runtime/idf_component.yml)
- [backends/espressif/espnn_runtime/include/espnn/espnn_backend.h](backends/espressif/espnn_runtime/include/espnn/espnn_backend.h)
- [backends/espressif/espnn_runtime/include/espnn/int8_interpreter.h](backends/espressif/espnn_runtime/include/espnn/int8_interpreter.h)
- [backends/espressif/espnn_runtime/include/espnn/xts3_graph.h](backends/espressif/espnn_runtime/include/espnn/xts3_graph.h)
- [backends/test/suite/flows/webgpu.py](backends/test/suite/flows/webgpu.py)
- [backends/webgpu/CMakeLists.txt](backends/webgpu/CMakeLists.txt)
- [backends/webgpu/__init__.py](backends/webgpu/__init__.py)
- [backends/webgpu/partitioner/partitioner.py](backends/webgpu/partitioner/partitioner.py)
- [backends/webgpu/runtime/WebGPUBackend.cpp](backends/webgpu/runtime/WebGPUBackend.cpp)
- [backends/webgpu/runtime/WebGPUCompat.h](backends/webgpu/runtime/WebGPUCompat.h)
- [backends/webgpu/runtime/WebGPUDevice.cpp](backends/webgpu/runtime/WebGPUDevice.cpp)
- [backends/webgpu/runtime/WebGPUDevice.h](backends/webgpu/runtime/WebGPUDevice.h)
- [backends/webgpu/runtime/WebGPUGraph.cpp](backends/webgpu/runtime/WebGPUGraph.cpp)
- [backends/webgpu/runtime/WebGPUGraph.h](backends/webgpu/runtime/WebGPUGraph.h)
- [backends/webgpu/runtime/WebGPUQueryPool.cpp](backends/webgpu/runtime/WebGPUQueryPool.cpp)
- [backends/webgpu/runtime/WebGPUQueryPool.h](backends/webgpu/runtime/WebGPUQueryPool.h)
- [backends/webgpu/runtime/ops/arange/Arange.cpp](backends/webgpu/runtime/ops/arange/Arange.cpp)
- [backends/webgpu/runtime/ops/arange/arange.wgsl](backends/webgpu/runtime/ops/arange/arange.wgsl)
- [backends/webgpu/runtime/ops/arange/arange_int.wgsl](backends/webgpu/runtime/ops/arange/arange_int.wgsl)
- [backends/webgpu/runtime/ops/arange/arange_int_wgsl.h](backends/webgpu/runtime/ops/arange/arange_int_wgsl.h)
- [backends/webgpu/runtime/ops/arange/arange_wgsl.h](backends/webgpu/runtime/ops/arange/arange_wgsl.h)
- [backends/webgpu/runtime/ops/select_as_symint/SelectAsSymint.cpp](backends/webgpu/runtime/ops/select_as_symint/SelectAsSymint.cpp)
- [backends/webgpu/runtime/ops/to_copy/ToCopy.cpp](backends/webgpu/runtime/ops/to_copy/ToCopy.cpp)
- [backends/webgpu/scripts/test_webgpu_native_ci.sh](backends/webgpu/scripts/test_webgpu_native_ci.sh)
- [backends/webgpu/test/native/test_compute_dispatch.cpp](backends/webgpu/test/native/test_compute_dispatch.cpp)
- [backends/webgpu/test/ops/test_arange.py](backends/webgpu/test/ops/test_arange.py)
- [backends/webgpu/test/test_build_webgpu.sh](backends/webgpu/test/test_build_webgpu.sh)
- [backends/webgpu/test/test_webgpu_native.cpp](backends/webgpu/test/test_webgpu_native.cpp)
- [backends/webgpu/test/test_webgpu_partitioner.py](backends/webgpu/test/test_webgpu_partitioner.py)
- [backends/webgpu/test/tester.py](backends/webgpu/test/tester.py)
- [docs/README.md](docs/README.md)
- [docs/source/android-vulkan.md](docs/source/android-vulkan.md)
- [docs/source/backends/arm-cortex-m/arm-cortex-m-overview.md](docs/source/backends/arm-cortex-m/arm-cortex-m-overview.md)
- [docs/source/backends/coreml/coreml-overview.md](docs/source/backends/coreml/coreml-overview.md)
- [docs/source/desktop-section.md](docs/source/desktop-section.md)
- [docs/source/edge-platforms-section.md](docs/source/edge-platforms-section.md)
- [docs/source/embedded-section.md](docs/source/embedded-section.md)
- [docs/source/getting-started.md](docs/source/getting-started.md)
- [docs/source/pico2_tutorial.md](docs/source/pico2_tutorial.md)
- [docs/source/raspberry_pi_llama_tutorial.md](docs/source/raspberry_pi_llama_tutorial.md)
- [docs/source/using-executorch-building-from-source.md](docs/source/using-executorch-building-from-source.md)
- [docs/source/using-executorch-export.md](docs/source/using-executorch-export.md)
- [examples/README.md](examples/README.md)
- [examples/arduino/export_model.py](examples/arduino/export_model.py)
- [examples/arm/cortex_m_mv2_example.ipynb](examples/arm/cortex_m_mv2_example.ipynb)
- [examples/arm/ethos-u-porting-guide.md](examples/arm/ethos-u-porting-guide.md)
- [examples/arm/ethos_u_cmsis_nn_fallback_example.ipynb](examples/arm/ethos_u_cmsis_nn_fallback_example.ipynb)
- [examples/arm/ethos_u_minimal_example.ipynb](examples/arm/ethos_u_minimal_example.ipynb)
- [examples/arm/image_classification_example_ethos_u/runtime/README.md](examples/arm/image_classification_example_ethos_u/runtime/README.md)
- [examples/arm/pruning_minimal_example.ipynb](examples/arm/pruning_minimal_example.ipynb)
- [examples/espressif/README.md](examples/espressif/README.md)
- [examples/espressif/build.sh](examples/espressif/build.sh)
- [examples/espressif/camera_stream/main/CMakeLists.txt](examples/espressif/camera_stream/main/CMakeLists.txt)
- [examples/espressif/executor_runner/CMakeLists.txt](examples/espressif/executor_runner/CMakeLists.txt)
- [examples/espressif/executor_runner/esp_executor_runner.cpp](examples/espressif/executor_runner/esp_executor_runner.cpp)
- [examples/espressif/executor_runner/esp_executor_runner.h](examples/espressif/executor_runner/esp_executor_runner.h)
- [examples/espressif/executor_runner/esp_perf_monitor.cpp](examples/espressif/executor_runner/esp_perf_monitor.cpp)
- [examples/espressif/executor_runner/esp_perf_monitor.h](examples/espressif/executor_runner/esp_perf_monitor.h)
- [examples/espressif/export_smoke_model.py](examples/espressif/export_smoke_model.py)
- [examples/espressif/platform/esp_pal.cpp](examples/espressif/platform/esp_pal.cpp)
- [examples/espressif/setup.sh](examples/espressif/setup.sh)
- [examples/espressif/test_emulator.py](examples/espressif/test_emulator.py)
- [examples/raspberry_pi/pico2/CMakeLists.txt](examples/raspberry_pi/pico2/CMakeLists.txt)
- [examples/raspberry_pi/pico2/README.md](examples/raspberry_pi/pico2/README.md)
- [examples/raspberry_pi/pico2/build_firmware_pico.sh](examples/raspberry_pi/pico2/build_firmware_pico.sh)
- [examples/raspberry_pi/pico2/export_mlp_mnist.py](examples/raspberry_pi/pico2/export_mlp_mnist.py)
- [examples/raspberry_pi/pico2/export_mlp_mnist_cmsis.py](examples/raspberry_pi/pico2/export_mlp_mnist_cmsis.py)
- [examples/raspberry_pi/pico2/main.cpp](examples/raspberry_pi/pico2/main.cpp)
- [examples/raspberry_pi/pico2/model_pte.c](examples/raspberry_pi/pico2/model_pte.c)
- [examples/raspberry_pi/pico2/model_pte.h](examples/raspberry_pi/pico2/model_pte.h)
- [examples/raspberry_pi/pico2/pte_to_array.py](examples/raspberry_pi/pico2/pte_to_array.py)
- [examples/raspberry_pi/setup.sh](examples/raspberry_pi/setup.sh)

</details>



ExecuTorch provides robust portability beyond traditional mobile and server hardware, scaling down to resource-constrained microcontrollers (MCUs) via Zephyr RTOS, Arm Cortex-M, Espressif ESP32, and Raspberry Pi Pico 2, while scaling out to browser environments through WebAssembly (Wasm) and the WebGPU backend (`backends/webgpu/`). This page details the implementation, data flows, runner frameworks, and build configurations for these embedded and web targets.

---

## 1. Zephyr RTOS and Arm Baremetal Integration

ExecuTorch integrates with the Zephyr RTOS and baremetal environments primarily through the `backends/arm` module, targeting Arm Cortex-M CPUs and Ethos-U NPUs [docs/source/backends/arm-cortex-m/arm-cortex-m-overview.md:1-8]().

### Build Infrastructure and West Manifest
*   **Toolchain and Environment Setup**: The `examples/arm/setup.sh` script automates the retrieval of baremetal cross-compilers (e.g., `arm-none-eabi-gcc`), Zephyr SDK components, and Fixed Virtual Platforms (FVPs) [docs/source/backends/arm-cortex-m/arm-cortex-m-overview.md:64-74]().
*   **West Manifest Integration**: Zephyr workspaces utilize a manifest file (`west.yml`) to pull ExecuTorch as an external module, linking the Ethos-U driver and CMSIS-NN kernel libraries into the RTOS build tree [docs/source/backends/arm-cortex-m/arm-cortex-m-overview.md:7-8]().
*   **Compilation Specs**: Ahead-of-time (AOT) compilation uses `EthosUCompileSpec` and `CortexMQuantizer` to target specific instruction set architectures such as MVE (Helium), DSP extensions, or pure scalar C [docs/source/backends/arm-cortex-m/arm-cortex-m-overview.md:13-21]().

### Corstone FVP and Ethos-U Runtime
*   **EthosUBackend**: The runtime delegate `EthosUBackend` implements the `BackendInterface` to load and execute precompiled command streams on the NPU [examples/arm/ethos_u_minimal_example.ipynb:125-135]().
*   **Vela BinStream Parsing**: Models are compiled via the Arm Vela compiler into a binary stream format parsed at runtime by `VelaBinStream` to manage command queues and weight layouts [backends/arm/scripts/aot_arm_compiler.py:25-35]().
*   **Performance Monitoring**: Hardware performance counters and simulator-specific PMUs are accessed via `arm_perf_monitor.cpp` to profile cycle counts [examples/espressif/executor_runner/esp_executor_runner.cpp:70-76]().

```mermaid
graph TD
    A["torch.nn.Module"] --> B["aot_arm_compiler.py"]
    B --> C["TOSA Lowering"]
    C --> D["Vela Compiler"]
    D --> E[".pte File"]
    E --> F["arm_executor_runner.cpp"]
    F --> G["MemoryManager"]
    G --> H["EthosUBackend"]
    H --> I["Ethos-U NPU Hardware"]
```
Sources: `backends/arm/scripts/aot_arm_compiler.py:25-55`, `examples/espressif/executor_runner/esp_executor_runner.cpp:70-76`, `docs/source/backends/arm-cortex-m/arm-cortex-m-overview.md:76-110`.

---

## 2. Espressif ESP32 Runner

The Espressif integration (`examples/espressif/`) provides an ExecuTorch runner optimized for ESP32 and ESP32-S3 microcontrollers [examples/espressif/executor_runner/esp_executor_runner.cpp:8-10]().

### Memory Architecture and Allocator Pools
*   **SRAM vs. PSRAM**: ESP32 chips feature ~520KB of internal SRAM, with optional external PSRAM (4–8MB on ESP32, up to 32MB octal on ESP32-S3) [examples/espressif/executor_runner/esp_executor_runner.cpp:40-44](). Large models require external PSRAM, where memory pools are placed using `EXT_RAM_BSS_ATTR` [examples/espressif/executor_runner/esp_executor_runner.cpp:43-44]().
*   **Method Allocator Configuration**: The macro `ET_ESP_METHOD_ALLOCATOR_POOL_SIZE` configures the static memory block used during program initialization. When PSRAM is enabled via `CONFIG_SPIRAM`, this pool expands to accommodate larger weights and activations [examples/espressif/executor_runner/esp_executor_runner.cpp:155-163]().
*   **Scratch Allocator**: `ET_ESP_SCRATCH_TEMP_ALLOCATOR_POOL_SIZE` defines the temporary memory buffer used during inference execution [examples/espressif/executor_runner/esp_executor_runner.cpp:165-171]().

### Model Loading Modes
*   **Compiled-in C Array**: By default, the `.pte` model file is converted into a byte array header (`model_pte.h`) and linked directly into the firmware binary [examples/espressif/executor_runner/esp_executor_runner.cpp:108-113]().
*   **Filesystem Loading**: When `FILESYSTEM_LOAD` is defined, the runner loads the model file dynamically from an on-device filesystem (SPIFFS, LittleFS, or SD card) using ESP-IDF file APIs [examples/espressif/executor_runner/esp_executor_runner.cpp:48-52]().

Sources: `examples/espressif/executor_runner/esp_executor_runner.cpp:8-171`.

---

## 3. Raspberry Pi Pico 2 and Arduino Examples

ExecuTorch supports extremely constrained microcontrollers like the Raspberry Pi Pico 2 (Cortex-M33) and Arduino boards through specialized build scripts and selective kernel compilation.

*   **XIP (Execute-in-Place) and Flash Placement**: On memory-limited microcontrollers, the `.pte` model file can be placed directly in flash memory or compiled into the ELF binary to preserve precious SRAM [docs/source/pico2_tutorial.md:1-10]().
*   **Selective Kernel Build**: To fit within small flash and RAM limits, the build system uses the selective build configuration (via YAML operator lists or model-based analysis) to compile only the required ATen and portable operator kernels [README.md:63-66]().
*   **CMSIS-NN Acceleration**: Quantized models leverage CMSIS-NN operator kernels (`arm_convolve`, `arm_fully_connected`, etc.) to achieve hardware-accelerated inference without dedicated NPU coprocessors [docs/source/backends/arm-cortex-m/arm-cortex-m-overview.md:7-13]().

Sources: `docs/source/pico2_tutorial.md:1-15`, `README.md:63-66`, `docs/source/backends/arm-cortex-m/arm-cortex-m-overview.md:7-13`.

---

## 4. WebAssembly Extension and WebGPU Playground

ExecuTorch enables browser-based inference through WebAssembly bindings (`extension/wasm/`) and the hardware-accelerated WebGPU backend (`backends/webgpu/`).

### WebAssembly Extension (`extension/wasm/`)
*   **C++ to JS Bindings**: Located in `extension/wasm/wasm_bindings.cpp`, this component exposes the core `Program`, `Method`, and `EValue` APIs to JavaScript environments via Emscripten.
*   **Linear Heap Management**: Memory is allocated within the Wasm linear heap, allowing efficient zero-copy tensor passing when pre-allocated typed arrays are provided from JavaScript.

### WebGPU Backend (`backends/webgpu/`)
*   **Shader Infrastructure**: Operations are implemented using WebGPU Shading Language (WGSL) shaders. The build system enforces synchronization by checking that embedded WGSL headers match their source files via `backends/webgpu/scripts/gen_wgsl_headers.py` [backends/webgpu/CMakeLists.txt:49-57]().
*   **Runtime Execution**: `WebGPUGraph` coordinates command buffer recording, tensor memory binding, and pipeline dispatch across `WebGPUDevice` and `WebGPUQueryPool` [backends/webgpu/CMakeLists.txt:28-38]().
*   **Emscripten vs. Native Linking**: When compiled with Emscripten (`EMSCRIPTEN`), the backend links against `emdawnwebgpu`. For native test environments, it links against the Dawn library (`dawn::webgpu_dawn`) and platform graphics frameworks (Metal on macOS, `dl`/`pthread` on Linux) [backends/webgpu/CMakeLists.txt:68-87]().

```mermaid
graph TD
    A["JavaScript/Browser App"] --> B["Wasm Module (wasm_bindings.cpp)"]
    B --> C["ExecuTorch Core Runtime"]
    C --> D["WebGPUBackend (webgpu_backend)"]
    D --> E["WebGPUGraph"]
    E --> F["WGSL Shaders (*_wgsl.h)"]
    F --> G["Dawn / emdawnwebgpu"]
    G --> H["Browser WebGPU Driver"]
```
Sources: `backends/webgpu/CMakeLists.txt:28-87`, `backends/webgpu/runtime/WebGPUGraph.cpp:9-21`.

---

## 5. System Mappings: Code Entities to Target Components

The following diagrams map conceptual embedded and web targets to their concrete codebase implementations.

### Embedded System Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["Ethos-U NPU Delegate"]
        NL2["ESP32 Firmware Runner"]
        NL3["Memory Pool Allocator"]
    end

    subgraph "Code Entity Space"
        CE1["EthosUBackend"]
        CE2["esp_executor_runner.cpp"]
        CE3["HierarchicalAllocator"]
    end

    NL1 -- "implemented by" --> CE1
    NL2 -- "defined in" --> CE2
    NL3 -- "managed by" --> CE3
```
Sources: `backends/arm/runtime/EthosUBackend.cpp:72-110`, `examples/espressif/executor_runner/esp_executor_runner.cpp:115-130`, `docs/source/backends/arm-cortex-m/arm-cortex-m-overview.md:105-125`.

### Web System Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL4["WebGPU Graph Dispatch"]
        NL5["Wasm Runtime Bindings"]
        NL6["WGSL Shader Registry"]
    end

    subgraph "Code Entity Space"
        CE4["WebGPUGraph"]
        CE5["wasm_bindings.cpp"]
        CE6["WebGPUShaderRegistry"]
    end

    NL4 -- "executed by" --> CE4
    NL5 -- "exposed via" --> CE5
    NL6 -- "managed by" --> CE6
```
Sources: `backends/webgpu/CMakeLists.txt:28-38`, `backends/webgpu/runtime/WebGPUGraph.cpp:9-12`, `extension/wasm/wasm_bindings.cpp:1-20`.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/test-native.sh](.ci/scripts/test-native.sh)
- [.ci/scripts/test_native_llm_runner.py](.ci/scripts/test_native_llm_runner.py)
- [.ci/scripts/tests/test_torch_cpu_library_cmake.py](.ci/scripts/tests/test_torch_cpu_library_cmake.py)
- [.ci/scripts/wheel/test_cuda_linux.py](.ci/scripts/wheel/test_cuda_linux.py)
- [.github/workflows/test-native.yml](.github/workflows/test-native.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [backends/apple/coreml/compiler/torch_ops.py](backends/apple/coreml/compiler/torch_ops.py)
- [backends/apple/coreml/test/test_torch_ops.py](backends/apple/coreml/test/test_torch_ops.py)
- [backends/arm/_passes/__init__.py](backends/arm/_passes/__init__.py)
- [backends/arm/_passes/arm_pass_manager.py](backends/arm/_passes/arm_pass_manager.py)
- [backends/arm/_passes/arm_pass_utils.py](backends/arm/_passes/arm_pass_utils.py)
- [backends/arm/_passes/broadcast_args_pass.py](backends/arm/_passes/broadcast_args_pass.py)
- [backends/arm/_passes/cast_int64_pass.py](backends/arm/_passes/cast_int64_pass.py)
- [backends/arm/_passes/cast_to_int32_pass.py](backends/arm/_passes/cast_to_int32_pass.py)
- [backends/arm/_passes/convert_split_to_slice.py](backends/arm/_passes/convert_split_to_slice.py)
- [backends/arm/_passes/decompose_batch_norm_no_stats.py](backends/arm/_passes/decompose_batch_norm_no_stats.py)
- [backends/arm/_passes/decompose_linear_pass.py](backends/arm/_passes/decompose_linear_pass.py)
- [backends/arm/_passes/decompose_select.py](backends/arm/_passes/decompose_select.py)
- [backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py](backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py)
- [backends/arm/_passes/fuse_batch_norm2d_pass.py](backends/arm/_passes/fuse_batch_norm2d_pass.py)
- [backends/arm/_passes/fuse_constant_ops_pass.py](backends/arm/_passes/fuse_constant_ops_pass.py)
- [backends/arm/_passes/insert_rescales_pass.py](backends/arm/_passes/insert_rescales_pass.py)
- [backends/arm/_passes/insert_table_ops.py](backends/arm/_passes/insert_table_ops.py)
- [backends/arm/_passes/match_arg_ranks_pass.py](backends/arm/_passes/match_arg_ranks_pass.py)
- [backends/arm/_passes/replace_scalar_with_tensor_pass.py](backends/arm/_passes/replace_scalar_with_tensor_pass.py)
- [backends/arm/_passes/scalars_to_attribute_pass.py](backends/arm/_passes/scalars_to_attribute_pass.py)
- [backends/arm/_passes/unsqueeze_scalar_placeholders_pass.py](backends/arm/_passes/unsqueeze_scalar_placeholders_pass.py)
- [backends/arm/operator_support/__init__.py](backends/arm/operator_support/__init__.py)
- [backends/arm/operator_support/clone_dim_order_support.py](backends/arm/operator_support/clone_dim_order_support.py)
- [backends/arm/operator_support/ethos_u55_support.py](backends/arm/operator_support/ethos_u55_support.py)
- [backends/arm/operator_support/tosa_profile_supported_op_lists.py](backends/arm/operator_support/tosa_profile_supported_op_lists.py)
- [backends/arm/operator_support/tosa_supported_operators.py](backends/arm/operator_support/tosa_supported_operators.py)
- [backends/arm/operators/__init__.py](backends/arm/operators/__init__.py)
- [backends/arm/quantizer/quantization_annotator.py](backends/arm/quantizer/quantization_annotator.py)
- [backends/arm/test/misc/test_partition_decomposed_quantized_ops.py](backends/arm/test/misc/test_partition_decomposed_quantized_ops.py)
- [backends/arm/test/ops/test_batch_norm.py](backends/arm/test/ops/test_batch_norm.py)
- [backends/arm/test/ops/test_scalars.py](backends/arm/test/ops/test_scalars.py)
- [backends/arm/test/passes/test_cast_int64_pass.py](backends/arm/test/passes/test_cast_int64_pass.py)
- [backends/arm/test/passes/test_decompose_linear_pass.py](backends/arm/test/passes/test_decompose_linear_pass.py)
- [backends/arm/test/passes/test_decompose_select_pass.py](backends/arm/test/passes/test_decompose_select_pass.py)
- [backends/arm/test/passes/test_fold_qdq_pass.py](backends/arm/test/passes/test_fold_qdq_pass.py)
- [backends/arm/test/passes/test_fuse_batchnorm_pass.py](backends/arm/test/passes/test_fuse_batchnorm_pass.py)
- [backends/arm/test/passes/test_fuse_constant_ops_pass.py](backends/arm/test/passes/test_fuse_constant_ops_pass.py)
- [backends/arm/test/passes/test_insert_rescale_i32_pass.py](backends/arm/test/passes/test_insert_rescale_i32_pass.py)
- [backends/arm/test/passes/test_insert_table_ops_pass.py](backends/arm/test/passes/test_insert_table_ops_pass.py)
- [backends/arm/test/passes/test_ioquantization_pass.py](backends/arm/test/passes/test_ioquantization_pass.py)
- [backends/arm/test/passes/test_remove_clone_pass.py](backends/arm/test/passes/test_remove_clone_pass.py)
- [backends/arm/test/passes/test_rescale_pass.py](backends/arm/test/passes/test_rescale_pass.py)
- [backends/arm/test/passes/test_unsqueeze_before_repeat_pass.py](backends/arm/test/passes/test_unsqueeze_before_repeat_pass.py)
- [backends/arm/tosa/dialect/__init__.py](backends/arm/tosa/dialect/__init__.py)
- [backends/cuda/tests/test_device_placement.py](backends/cuda/tests/test_device_placement.py)
- [backends/native/README.md](backends/native/README.md)
- [backends/native/examples/CMakeLists.txt](backends/native/examples/CMakeLists.txt)
- [backends/native/examples/hf_llm/runtime/CMakeLists.txt](backends/native/examples/hf_llm/runtime/CMakeLists.txt)
- [backends/native/examples/vision/BUCK](backends/native/examples/vision/BUCK)
- [backends/native/examples/vision/CMakeLists.txt](backends/native/examples/vision/CMakeLists.txt)
- [backends/native/examples/vision/ClassificationRunner.cpp](backends/native/examples/vision/ClassificationRunner.cpp)
- [backends/native/examples/vision/ClassificationRunner.h](backends/native/examples/vision/ClassificationRunner.h)
- [backends/native/examples/vision/run_classification.cpp](backends/native/examples/vision/run_classification.cpp)
- [backends/native/examples/vision/run_classification_cpu.cpp](backends/native/examples/vision/run_classification_cpu.cpp)
- [backends/native/examples/vision/run_classification_ggml_cpu.cpp](backends/native/examples/vision/run_classification_ggml_cpu.cpp)
- [backends/transforms/replace_scalar_with_tensor.py](backends/transforms/replace_scalar_with_tensor.py)
- [codegen/tools/CMakeLists.txt](codegen/tools/CMakeLists.txt)
- [codegen/tools/selective_build.cpp](codegen/tools/selective_build.cpp)
- [codegen/tools/selective_build.pyi](codegen/tools/selective_build.pyi)
- [docs/source/backends-overview.md](docs/source/backends-overview.md)
- [docs/source/backends/cuda/cuda-overview.md](docs/source/backends/cuda/cuda-overview.md)
- [docs/source/backends/tensorrt/tensorrt-overview.md](docs/source/backends/tensorrt/tensorrt-overview.md)
- [exir/backend/canonical_partitioners/group_partitioner.py](exir/backend/canonical_partitioners/group_partitioner.py)
- [exir/backend/test/test_group_partitioner.py](exir/backend/test/test_group_partitioner.py)
- [exir/capture/_config.py](exir/capture/_config.py)
- [exir/passes/BUCK](exir/passes/BUCK)
- [exir/passes/__init__.py](exir/passes/__init__.py)
- [exir/passes/constant_prop_pass.py](exir/passes/constant_prop_pass.py)
- [exir/passes/convert_constant_dim_order_pass.py](exir/passes/convert_constant_dim_order_pass.py)
- [exir/passes/dim_order_ops_registry.py](exir/passes/dim_order_ops_registry.py)
- [exir/passes/legalize_portable_dim_order_pass.py](exir/passes/legalize_portable_dim_order_pass.py)
- [exir/passes/memory_format_ops_pass.py](exir/passes/memory_format_ops_pass.py)
- [exir/passes/propagate_device_config.py](exir/passes/propagate_device_config.py)
- [exir/passes/propagate_device_pass.py](exir/passes/propagate_device_pass.py)
- [exir/passes/scalar_to_tensor_pass.py](exir/passes/scalar_to_tensor_pass.py)
- [exir/program/_program.py](exir/program/_program.py)
- [exir/tests/targets.bzl](exir/tests/targets.bzl)
- [exir/tests/test_legalize_portable_dim_order_pass.py](exir/tests/test_legalize_portable_dim_order_pass.py)
- [exir/tests/test_memory_format_ops_pass.py](exir/tests/test_memory_format_ops_pass.py)
- [exir/tests/test_memory_format_ops_pass_utils.py](exir/tests/test_memory_format_ops_pass_utils.py)
- [exir/tests/test_passes.py](exir/tests/test_passes.py)
- [exir/tests/test_propagate_device_pass.py](exir/tests/test_propagate_device_pass.py)
- [exir/tracer.py](exir/tracer.py)
- [extension/llm/custom_ops/CMakeLists.txt](extension/llm/custom_ops/CMakeLists.txt)
- [extension/llm/runner/CMakeLists.txt](extension/llm/runner/CMakeLists.txt)
- [extension/training/CMakeLists.txt](extension/training/CMakeLists.txt)
- [tools/cmake/Codegen.cmake](tools/cmake/Codegen.cmake)
- [tools/cmake/Utils.cmake](tools/cmake/Utils.cmake)
- [tools/cmake/executorch-config.cmake](tools/cmake/executorch-config.cmake)
- [tools/cmake/preset/default.cmake](tools/cmake/preset/default.cmake)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the ExecuTorch project. It is intended to help onboarding engineers navigate the transition from high-level PyTorch concepts to low-level on-device execution.

---

## Core Compilation Concepts

### EXIR (ExecuTorch Intermediate Representation)
The intermediate representation used by ExecuTorch, built on top of `torch.export`. It consists of two primary dialects:
*   **ATen Dialect**: A high-level representation using the standard ATen operator set.
*   **Edge Dialect**: A lowered representation where operators are specialized for mobile/embedded execution (e.g., specific dtypes, normalized memory formats).

**Code Entities:**
*   `ExirExportedProgram`: The container for the graph and metadata during the EXIR lifecycle `[exir/program/_program.py:168-168]()`.
*   `to_edge`: The transformation function that converts an `ExportedProgram` to the Edge dialect `[exir/program/_program.py:63-63]()`.
*   `EdgeCompileConfig`: Configuration for the Edge lowering process, such as skipping dim order checks `[exir/capture/_config.py:32-32]()`.
*   `aten_to_edge`: The specific pass that performs dialect conversion `[exir/program/_program.py:70-70]()`.

### .pte (Program Table ExecuTorch)
The serialized format of an ExecuTorch program, based on FlatBuffers. It contains the execution plan, operator registry, and tensor data (or pointers to external data).

**Code Entities:**
*   `serialize_for_executorch`: The core function that converts an `ExirExportedProgram` into a binary blob `[exir/program/_program.py:24-24]()`.
*   `Program`: The root FlatBuffer schema class used for serialization `[exir/program/_program.py:84-84]()`.

### .ptn (Native Runtime Package Format)
A package format used by the engine-independent native runtime (`backends/native`) to bundle execution graphs, weights, and runtime engine configurations (CPU, Vulkan, GGML).

**Code Entities:**
*   `EXECUTORCH_BUILD_NATIVE`: CMake option enabling the native runtime engine infrastructure `[tools/cmake/preset/default.cmake:186-188]()`.
*   Engine Host/Context interfaces supporting `.ptn` container loading and execution `[backends/native/README.md:1-50]()`.

Sources: `[exir/program/_program.py:24-84]`, `[exir/capture/_config.py:32]`, `[tools/cmake/preset/default.cmake:186-188]`, `[backends/native/README.md:1-50]`

---

## Backend Delegation, Partitioning & Formats

### Delegation
The process of offloading a portion of the model graph to a specialized hardware backend (e.g., Arm Ethos-U, Vulkan GPU, Qualcomm QNN, XNNPACK).

### Partitioner
A component that identifies subgraphs within an EXIR graph that can be executed by a specific backend.

**Code Entities:**
*   `Partitioner`: Base class for defining partitioning logic `[exir/program/_program.py:30-30]()`.
*   `CapabilityBasedPartitioner`: A standard utility for partitioning based on operator support `[backends/vulkan/partitioner/vulkan_partitioner.py:44-44]()`.
*   `VulkanPartitioner`: Implementation for Vulkan-specific partitioning `[backends/vulkan/partitioner/vulkan_partitioner.py:16-16]()`.
*   `QnnPartitioner`: Implementation for Qualcomm QNN partitioning `[backends/qualcomm/utils/utils.py:30-30]()`.

### OpFeatures
A metadata structure used by backends (specifically Vulkan) to define the constraints of an operator implementation, such as supported dtypes, storage types (Buffer vs. Texture), and dimensionality.

**Code Entities:**
*   `OpFeatures`: Class defining backend operator capabilities `[backends/vulkan/op_registry.py:27-27]()`.
*   `vulkan_supported_ops`: Registry of operators compatible with the Vulkan backend `[backends/vulkan/op_registry.py:129-129]()`.

### VGF (Vulkan Graph Format / VGF Runtime)
A graph representation and runtime execution structure used for zero-copy execution and performance tracking in Vulkan/accelerator flows.

**Code Entities:**
*   `VGFBackend`: Backend runtime implementation for processing VGF representations `[backends/arm/operators/__init__.py:1-82]()`.
*   `VgfRepr`: Graph representation structure for Vulkan/Arm runtimes `[backends/arm/operators/__init__.py:1-82]()`.

### LPBQ & Q4GSW (Low-Precision Block Quantization & Group-wise 4-bit Weights)
Advanced quantization formats used for large language models (LLMs) and efficient tensor core execution, where weights are grouped into blocks or channels with shared scales and zero-points (e.g., 4-bit block-scaled quantization).

**Code Entities:**
*   `op_tosa_cast_to_block_scaled`: Operator visitor handling block-scaled low-precision casts `[backends/arm/operators/__init__.py:24-24]()`.
*   `op_tosa_conv2d_block_scaled`: Operator visitor for block-scaled convolutions `[backends/arm/operators/__init__.py:30-30]()`.
*   `op_tosa_matmul_t_block_scaled`: Operator visitor for block-scaled matrix multiplications `[backends/arm/operators/__init__.py:47-47]()`.

### Diagram: Natural Language Space to Code Entity Space (Delegation & Partitioning)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Model Export & Partitioning"] --> B["Backend Delegation"]
        B --> C["Block-Scaled Quantization (LPBQ/Q4GSW)"]
    end

    subgraph "CodeEntitySpace"
        D["Partitioner (exir/backend/partitioner.py)"] --> E["CapabilityBasedPartitioner"]
        E --> F["VulkanPartitioner / QnnPartitioner"]
        F --> G["op_tosa_cast_to_block_scaled / op_tosa_matmul_t_block_scaled"]
    end

    A -.-> D
    B -.-> F
    C -.-> G
```
Sources: `[exir/program/_program.py:27-31]`, `[backends/vulkan/partitioner/vulkan_partitioner.py:16-44]`, `[backends/arm/operators/__init__.py:24-47]`, `[backends/vulkan/op_registry.py:27-129]`

---

## Pass System & Transformations

### Pass
A transformation applied to the FX graph. Passes are used for optimization (constant folding), decomposition (breaking complex ops into simpler ones), or backend-specific lowering.

**Code Entities:**
*   `PassManager`: Orchestrates the execution of multiple passes `[exir/program/_program.py:41-41]()`.
*   `ExportPass` / `PassBase`: Base classes for implementing graph transformations `[exir/program/_program.py:40-42]()`.
*   `ArmPassManager`: A specialized manager for Arm-specific transformations `[backends/arm/_passes/arm_pass_manager.py:213-213]()`.
*   `QnnPassManager`: Manages passes for the Qualcomm QNN backend `[backends/qualcomm/_passes/qnn_pass_manager.py:20-20]()`.

### Common Passes:
*   **Constant Folding**: Pre-calculating operations with constant inputs at compile time `[backends/arm/_passes/arm_pass_manager.py:23-23]()`.
*   **Decomposition**: Replacing high-level ops (like `LayerNorm`) with a sequence of primitive ops `[backends/arm/_passes/arm_pass_manager.py:78-78]()`.
*   **Memory Planning**: Assigning offsets in a shared memory pool to reduce peak memory usage `[exir/tests/test_passes.py:50-50]()`.
*   **DCE (Dead Code Elimination)**: Removing nodes whose results are never used `[exir/program/_program.py:49-49]()`.

Sources: `[exir/program/_program.py:41-49]`, `[backends/arm/_passes/arm_pass_manager.py:23-78]`, `[exir/tests/test_passes.py:50]`

---

## Quantization Vocabulary

### QDQ (Quantize - Dequantize)
A pattern in the graph where a high-precision tensor is converted to low-precision (Quantize) and then back to high-precision (Dequantize).

**Code Entities:**
*   `Q_OPS` / `DQ_OPS`: Sets of quantization and dequantization operator targets `[backends/arm/constants.py:52-52]()`.
*   `DecomposeQuantNodesPass`: A pass that breaks down complex quantization nodes into primitives `[backends/arm/_passes/arm_pass_manager.py:96-96]()`.
*   `FoldAndAnnotateQParamsPass`: A pass that folds and annotates quantization parameters `[backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py:98-98]()`.

### QSpec (Quantization Specification)
A description of how a tensor should be quantized, including the `dtype`, `scale`, `zero_point`, and `qscheme`.

**Code Entities:**
*   `QuantizationSpec`: Class defining quantization parameters `[backends/arm/quantizer/quantization_annotator.py:38-38]()`.
*   `FixedQParamsQuantizationSpec`: Used when quantization parameters are known at compile time `[backends/arm/quantizer/quantization_annotator.py:37-37]()`.
*   `prepare_pt2e` / `convert_pt2e`: TorchAO PyTorch 2 Export quantization APIs `[exir/tests/test_passes.py:105-105]()`.

Sources: `[backends/arm/constants.py:52]`, `[backends/arm/_passes/arm_pass_manager.py:96]`, `[backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py:98]`, `[backends/arm/quantizer/quantization_annotator.py:37-38]`, `[exir/tests/test_passes.py:105]`

---

## Runtime & Serialization Entities

### ETDump
A debug format used to capture performance profiles and execution traces from the device.

**Code Entities:**
*   `etdump_flatcc.cpp`: C++ implementation for trace serialization `[devtools/etdump/etdump_flatcc.cpp:1-20]()` (referenced via `EXECUTORCH_BUILD_DEVTOOLS` in `[tools/cmake/preset/default.cmake:164-165]()`).

### EValue
The core data type used in the ExecuTorch runtime to represent any value (Tensor, Int, Float, Bool, etc.).

**Code Entities:**
*   `EValue`: The runtime value union/variant class `[runtime/executor/method.cpp:148-148]()`.

### Method
A single executable function within an ExecuTorch `Program` (e.g., the `forward` method).

**Code Entities:**
*   `Method`: The runtime class responsible for executing a plan `[runtime/executor/method.cpp:9-9]()`.
*   `BackendDelegate`: Runtime state for a backend delegate during method execution `[runtime/executor/method.cpp:61-61]()`.

### Diagram: Natural Language Space to Code Entity Space (Runtime & Execution)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Runtime Program Execution"] --> B["Value Management"]
        B --> C["Performance Profiling & Tracing"]
    end

    subgraph "CodeEntitySpace"
        D["Method (runtime/executor/method.cpp)"] --> E["EValue"]
        E --> F["BackendDelegate"]
        D --> G["ETDump (devtools/etdump/etdump_flatcc.cpp)"]
    end

    A -.-> D
    B -.-> E
    C -.-> G
```
Sources: `[runtime/executor/method.cpp:9-148]`, `[tools/cmake/preset/default.cmake:164-165]`

---

## Backend-Specific Jargon

### TOSA (Tensor Operator Set Architecture)
An open-standard operator set from Arm. The Arm backend often lowers EXIR graphs to TOSA.
*   `TosaSpecification`: Defines the version and profile of TOSA being targeted `[backends/arm/tosa/specification.py:206-206]`.
*   `TosaLoweringContext`: Context for lowering EXIR ops to TOSA `[backends/arm/tosa/specification.py:205-205]`.

### NodeVisitor
A pattern used in backends (like Arm and Qualcomm) to traverse the FX graph and convert nodes into backend-specific representations.
*   `NodeVisitor`: Base implementation for converting nodes to backend ops `[backends/arm/operators/node_visitor.py:1-30]()`.

### HTP (Hexagon Tensor Processor)
The AI accelerator hardware in Qualcomm Snapdragon chips, targeted by the QNN backend.
*   `generate_htp_compiler_spec`: Utility to create HTP-specific options `[backends/qualcomm/utils/utils.py:64-64]()`.

Sources: `[backends/arm/tosa/specification.py:205-206]`, `[backends/arm/operators/node_visitor.py:1-30]`, `[backends/qualcomm/utils/utils.py:64]`