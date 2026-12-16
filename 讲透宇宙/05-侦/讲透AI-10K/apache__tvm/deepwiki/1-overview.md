<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.asf.yaml](.asf.yaml)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/ios_rpc/README.md](apps/ios_rpc/README.md)
- [apps/ios_rpc/tvmrpc/RPCServer.mm](apps/ios_rpc/tvmrpc/RPCServer.mm)
- [docs/_static/img/e2e_fashionmnist_mlp_model.png](docs/_static/img/e2e_fashionmnist_mlp_model.png)
- [docs/arch/external_library_dispatch.rst](docs/arch/external_library_dispatch.rst)
- [docs/arch/fusion.rst](docs/arch/fusion.rst)
- [docs/arch/index.rst](docs/arch/index.rst)
- [docs/arch/pass_infra.rst](docs/arch/pass_infra.rst)
- [docs/arch/relax_vm.rst](docs/arch/relax_vm.rst)
- [docs/arch/runtime.rst](docs/arch/runtime.rst)
- [docs/arch/runtimes/vulkan.rst](docs/arch/runtimes/vulkan.rst)
- [docs/contribute/error_handling.rst](docs/contribute/error_handling.rst)
- [docs/deep_dive/tensor_ir/index.rst](docs/deep_dive/tensor_ir/index.rst)
- [docs/deep_dive/tensor_ir/tutorials/dlight_gpu_scheduling.py](docs/deep_dive/tensor_ir/tutorials/dlight_gpu_scheduling.py)
- [docs/deep_dive/tensor_ir/tutorials/meta_schedule.py](docs/deep_dive/tensor_ir/tutorials/meta_schedule.py)
- [docs/errors.rst](docs/errors.rst)
- [docs/get_started/overview.rst](docs/get_started/overview.rst)
- [docs/how_to/tutorials/import_model.py](docs/how_to/tutorials/import_model.py)
- [docs/index.rst](docs/index.rst)
- [jvm/core/src/test/scripts/prepare_test_libs.py](jvm/core/src/test/scripts/prepare_test_libs.py)
- [python/tvm/runtime/vm/vm.py](python/tvm/runtime/vm/vm.py)
- [python/tvm/s_tir/meta_schedule/builder/local_builder.py](python/tvm/s_tir/meta_schedule/builder/local_builder.py)
- [src/runtime/timer.cc](src/runtime/timer.cc)

</details>



## Purpose and Scope

Apache TVM is an open-source machine learning compilation framework designed to optimize and deploy neural network models across diverse hardware backends, from cloud GPUs and CPUs to mobile and embedded accelerators. TVM follows a **Python-first development** philosophy to enable quick customization of compiler pipelines while ensuring **universal deployment** to minimal executable modules [README.md:18-30](), [docs/get_started/overview.rst:21-33]().

The framework provides a cross-level design that jointly optimizes computational graphs (via Relax), tensor programs (via schedulable TIR `s_tir` and the `tvm-tirx` core kernel DSL), operator libraries (TOPI), codegen backends, and runtimes [README.md:60-65](), [docs/arch/index.rst:102-106](), [docs/deep_dive/tensor_ir/index.rst:22-30]().

For detailed information about specific architectural layers, setup, and build entry points, refer to the child pages:
- [Architecture Overview](#1.1) — Detail the layered architecture: frontends -> Relax IR -> legalization -> S-TIR -> codegen -> runtime/VM, plus the library split.
- [Getting Started](#1.2) — Installation from source or PyPI, build configuration, docker-based setup, and first compilation examples/tutorials.
- [Compilation Pipeline and Build Entry Points](#1.3) — Document `tvm.compile`/`relax.build`, the default pipeline, `vm_build`, and the s_tir lowering pipeline.

**Sources**: [README.md:18-65](), [.asf.yaml:18-35](), [docs/get_started/overview.rst:21-41](), [docs/deep_dive/tensor_ir/index.rst:22-30]()

## System Architecture and Core Components

TVM transforms machine learning models through progressively lower levels of abstraction, bridging the gap between high-level frameworks and low-level hardware primitives. The compilation flow generally involves **Model Creation**, **Transformation**, **Target Translation**, and **Runtime Execution** [docs/arch/index.rst:37-47]().

### Logical Architecture Layers

```mermaid
graph TB
    subgraph "Frontend_Layer"
        PyTorch["PyTorch Frontend"]
        ONNX["ONNX Frontend"]
        NNModule["Relax nn.Module"]
    end
    
    subgraph "High_Level_IR_Relax"
        RelaxIR["Relax IRModule"]
        RelaxOps["Relax Operators"]
    end
    
    subgraph "Low_Level_IR_TIR"
        STIR["Schedulable TIR (s_tir)"]
        TIRx["TIRx Core (apache-tvm-tirx)"]
        TOPI["TOPI Operator Inventory"]
    end
    
    subgraph "Code_Generation_Backends"
        Target["Target System"]
        LLVM["LLVM Backend"]
        CUDA["CUDA / ROCm / Vulkan"]
        External["BYOC / CUTLASS"]
    end
    
    subgraph "Runtime_Execution"
        VM["Relax Virtual Machine"]
        Disco["Disco Distributed Runtime"]
        RPC["RPC System"]
    end
    
    PyTorch --> RelaxIR
    ONNX --> RelaxIR
    NNModule --> RelaxIR
    
    RelaxIR --> STIR
    TIRx --> STIR
    TOPI -.-> STIR
    
    STIR --> Target
    Target --> LLVM
    Target --> CUDA
    Target --> External
    
    LLVM --> VM
    CUDA --> VM
    VM --> Disco
    VM --> RPC
```

For a comprehensive breakdown of how these layers interact during compilation and execution, see [Architecture Overview](#1.1).

**Sources**: [docs/arch/index.rst:34-110](), [README.md:60-65](), [docs/deep_dive/tensor_ir/index.rst:22-34]()

## Compilation Pipeline and Build Entry Points

TVM's compilation pipeline is orchestrated via Python-first APIs and pass infrastructures. High-level graphs in Relax undergo operator fusion, legalization, and memory planning before lowering to tensor-level representations [docs/arch/relax_vm.rst:40-58](). 

- **Build Entry Points**: Users invoke compilation through `tvm.compile()` or `relax.build()`, which coordinates graph optimization passes and delegates bytecode generation to `CodeGenVM` [docs/arch/relax_vm.rst:63-93]().
- **Default Pipelines**: The standard transformation pipeline is defined in Python and applied uniformly under a `PassContext` [docs/arch/pass_infra.rst:23-30]().

For detailed documentation on compilation flags, pipeline configuration, and lowering steps, see [Compilation Pipeline and Build Entry Points](#1.3).

**Sources**: [docs/arch/relax_vm.rst:60-93](), [docs/arch/pass_infra.rst:20-30]()

## Getting Started and Installation

TVM supports installation via PyPI pre-built packages or building from source with customizable CMake options (such as LLVM, CUDA, and OpenCL support) [docs/errors.rst:33-44](). Docker-based development containers are also provided for isolated GPU/CPU testing environments.

For step-by-step instructions on setting up your environment, configuring CMake, and running quick-start tutorials, see [Getting Started](#1.2).

**Sources**: [docs/errors.rst:33-44](), [docs/index.rst:31-40]()

## Code Entity Map: From Framework to Runtime

The following diagram bridges natural language concepts to specific code entities and identifiers used across the codebase.

```mermaid
graph LR
    subgraph "Compilation_Entry"
        PassCtx["PassContext::Create()<br/>docs/arch/pass_infra.rst:138"]
    end

    subgraph "IR_Entities"
        IRMod["IRModule<br/>docs/arch/index.rst:61"]
        PrimFunc["tirx::PrimFunc<br/>docs/arch/index.rst:67"]
        RelaxFunc["relax::Function<br/>docs/arch/index.rst:64"]
    end

    subgraph "Transformation_Entities"
        FuseOps["relax.FuseOps<br/>docs/arch/index.rst:108"]
        Legalize["relax.LegalizeOps<br/>docs/arch/index.rst:107"]
        MetaSch["MetaSchedule<br/>docs/arch/index.rst:91"]
    end

    subgraph "Runtime_Entities"
        RTMod["runtime.Module<br/>docs/arch/index.rst:45"]
        LibInfo["org.apache.tvm.LibInfo<br/>jvm/native/osx-x86_64/pom.xml:71"]
        PackedFunc["TVM PackedFunc<br/>docs/arch/index.rst:70"]
    end

    PassCtx --> IRMod
    IRMod --> RelaxFunc
    IRMod --> PrimFunc
    
    RelaxFunc --> Legalize
    Legalize --> FuseOps
    PrimFunc --> MetaSch
    
    FuseOps --> RTMod
    MetaSch --> RTMod
    RTMod --> PackedFunc
    LibInfo --> PackedFunc
```

**Sources**: [docs/arch/index.rst:37-110](), [docs/arch/pass_infra.rst:126-144](), [jvm/native/osx-x86_64/pom.xml:70-74]()

## Project Governance and History

TVM started as a research project at the University of Washington and is now an **Apache Software Foundation** top-level project [README.md:47-50](), [NOTICE:1-3](). It is governed under the Apache meritocracy model [CONTRIBUTORS.md:20-23]().

The framework incorporates core design principles and optimizations inspired by:
- **Halide**: TIR arithmetic simplification and lowering strategies [README.md:51-52]().
- **Loopy**: Integer set analysis and loop transformation primitives [README.md:53]().
- **Theano**: Symbolic scan operators for recurrence [README.md:54]().

**Sources**: [README.md:1-65](), [CONTRIBUTORS.md:18-30](), [NOTICE:1-5]()

---

