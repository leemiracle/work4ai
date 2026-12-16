<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · page 7 Inference Runtime: NativeRT and AOTInductor · fetched 2026-11-19 -->

# Inference Runtime: NativeRT and AOTInductor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/export/test_package.py](test/export/test_package.py)
- [torch/_C/_aoti.pyi](torch/_C/_aoti.pyi)
- [torch/_inductor/codegen/aoti_runtime/interface.cpp](torch/_inductor/codegen/aoti_runtime/interface.cpp)
- [torch/_inductor/package/package.py](torch/_inductor/package/package.py)
- [torch/csrc/inductor/aoti_package/model_package_loader.cpp](torch/csrc/inductor/aoti_package/model_package_loader.cpp)
- [torch/csrc/inductor/aoti_package/model_package_loader.h](torch/csrc/inductor/aoti_package/model_package_loader.h)
- [torch/csrc/inductor/aoti_package/pybind.cpp](torch/csrc/inductor/aoti_package/pybind.cpp)
- [torch/csrc/inductor/aoti_runner/model_container_observer.h](torch/csrc/inductor/aoti_runner/model_container_observer.h)
- [torch/csrc/inductor/aoti_runner/model_container_runner.cpp](torch/csrc/inductor/aoti_runner/model_container_runner.cpp)
- [torch/csrc/inductor/aoti_runner/model_container_runner.h](torch/csrc/inductor/aoti_runner/model_container_runner.h)
- [torch/csrc/inductor/aoti_runtime/interface.h](torch/csrc/inductor/aoti_runtime/interface.h)
- [torch/csrc/inductor/aoti_runtime/model_base.h](torch/csrc/inductor/aoti_runtime/model_base.h)
- [torch/csrc/inductor/aoti_runtime/model_container.h](torch/csrc/inductor/aoti_runtime/model_container.h)
- [torch/csrc/inductor/aoti_torch/tensor_converter.cpp](torch/csrc/inductor/aoti_torch/tensor_converter.cpp)
- [torch/csrc/inductor/aoti_torch/tensor_converter.h](torch/csrc/inductor/aoti_torch/tensor_converter.h)
- [torch/export/pt2_archive/_package.py](torch/export/pt2_archive/_package.py)

</details>



## Purpose and Scope
This page provides a high-level overview of PyTorch's inference runtimes designed for deploying exported models outside of standard Python environments: **NativeRT** for C++ execution of graph IR and **AOTInductor (AOTI)** for ahead-of-time compiled shared libraries. 

As a parent page, this document outlines the high-level architecture and points to detailed sub-topics:
- For NativeRT internals, see [NativeRT Architecture](#7.1).
- For archive packaging and serialization, see [ExportedProgram Serialization and PT2 Archives](#7.2).

---

## Overview of Runtimes

PyTorch provides two distinct paths for native inference deployments:

| Feature | NativeRT | AOTInductor (AOTI) |
| :--- | :--- | :--- |
| **Primary Goal** | Flexible C++ execution of `ExportedProgram` | Ahead-of-time compiled deployment via `.so` / `.dll` |
| **Artifact** | `.pt2` archive (Thrift-based serialization) | Shared Library (`.so` / `.dll`) + packaging weights |
| **Execution Model** | Graph-centric C++ Interpreter (`Graph`/`Node`) | Direct compiled kernels via `AOTInductorModel` |
| **Customization** | High (supports dynamic graph manipulation) | Low (optimized for a fixed compiled graph) |
| **Dependency** | `libtorch`, NativeRT runtime components | Minimal C runtime shim (`interface.h`) |

Sources: [torch/csrc/inductor/aoti_runner/model_container_runner.h:20-40](), [torch/csrc/inductor/aoti_runtime/interface.h:1-50]()

### Deployment Flow and Code Entities

The following diagram bridges natural language deployment stages to the core code entities handling execution and packaging.

**Deployment Architecture and Code Entities**
```mermaid
graph TD
    subgraph "Python Development"
        A["nn.Module"] -- "torch.export.export()" --> B["ExportedProgram"]
    end

    subgraph "NativeRT Path"
        B -- "torch.export.save()" --> C["PT2ArchiveWriter"]
        C -- "ModelRunner::load()" --> D["Graph"]
        D -- "OpKernel Dispatch" --> E["Native Inference"]
    end

    subgraph "AOTInductor Path"
        B -- "package_aoti()" --> F["PT2Archive"]
        F -- "AOTIModelPackageLoader" --> G["AOTIModelContainerRunner"]
        G -- "AOTInductorModelContainerCreateWithDevice" --> H["AOTInductorModelContainer"]
        H -- "AOTInductorModel" --> I["Optimized Kernels"]
    end

    style C stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
Sources: [torch/export/pt2_archive/_package.py:93-194](), [torch/csrc/inductor/aoti_runner/model_container_runner.h:20-21](), [torch/csrc/inductor/aoti_runtime/model_container.h:97-122](), [torch/csrc/inductor/aoti_runtime/interface.h:102-106]()

---

## NativeRT: Graph-Centric C++ Inference

NativeRT is a C++ inference engine that consumes a serialized `ExportedProgram` and reconstructs a native `Graph` IR consisting of `Node` and `Value` primitives. It relies on the `ModelRunner` abstraction to coordinate operator dispatch and memory planning.

For a deep dive into the runtime architecture, memory planning, and op-kernel dispatch, see [NativeRT Architecture](#7.1).

Sources: [torch/csrc/inductor/aoti_runner/model_container_runner.h:20-21]()

---

## AOTInductor: Ahead-of-Time Compiled Deployment

AOTInductor compiles PyTorch models into standalone shared libraries (`.so` or `.dll`) that communicate with the host application via a stable C ABI defined in `interface.h` [torch/csrc/inductor/aoti_runtime/interface.h:1-50]().

### Model Containers and Runners
The runtime manages execution concurrency via `AOTInductorModelContainer`, which instantiates multiple `AOTInductorModel` objects and handles constant folding states (`ConstantState::FOLDED`) [torch/csrc/inductor/aoti_runtime/model_container.h:29-122](). On the host side, `AOTIModelContainerRunner` loads the library dynamically and exposes `run()` and `boxed_run()` methods [torch/csrc/inductor/aoti_runner/model_container_runner.h:20-37]().

**AOTI Execution Flow and Code Entities**
```mermaid
graph LR
    subgraph "Host Application"
        A["AOTIModelPackageLoader"] -->|instantiates| B["AOTIModelContainerRunner"]
        B -->|dlopen and symbols| C["AOTInductorModelContainer"]
    end
    
    subgraph "Compiled Shared Library"
        C -->|owns multiple| D["AOTInductorModel"]
        D -->|executes| E["Generated Kernels"]
    end

    subgraph "C ABI Interface Layer"
        B -- "AOTInductorModelContainerCreateWithDevice" --> F["interface.h"]
        B -- "AOTInductorModelContainerRun" --> F
    end
```
Sources: [torch/csrc/inductor/aoti_runner/model_container_runner.h:20-21](), [torch/csrc/inductor/aoti_runtime/model_container.h:97-122](), [torch/csrc/inductor/aoti_runtime/interface.h:102-106](), [torch/csrc/inductor/aoti_runtime/interface.h:146-157]()

Sources for AOTInductor section: [torch/csrc/inductor/aoti_runtime/interface.h:1-50](), [torch/csrc/inductor/aoti_runtime/model_container.h:29-122](), [torch/csrc/inductor/aoti_runner/model_container_runner.h:20-37]()

---

## ExportedProgram Serialization and PT2 Archives

Both NativeRT and AOTInductor rely on structured packaging formats to bundle weights, code assets, and graph metadata. The **PT2 Archive** format uses a zip-based structure managed by `PT2ArchiveWriter` and `PT2ArchiveReader` [torch/export/pt2_archive/_package.py:93-201]().

For complete details on schema versioning, unlifting, and archive packaging, see [ExportedProgram Serialization and PT2 Archives](#7.2).

Sources: [torch/export/pt2_archive/_package.py:93-201]()

---

