<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/executorch · page 1 Overview · fetched 2026-11-17 -->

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

