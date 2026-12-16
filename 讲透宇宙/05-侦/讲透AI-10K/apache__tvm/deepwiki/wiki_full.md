# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [docs/_static/img/e2e_fashionmnist_mlp_model.png](docs/_static/img/e2e_fashionmnist_mlp_model.png)
- [docs/arch/external_library_dispatch.rst](docs/arch/external_library_dispatch.rst)
- [docs/arch/fusion.rst](docs/arch/fusion.rst)
- [docs/arch/index.rst](docs/arch/index.rst)
- [docs/arch/pass_infra.rst](docs/arch/pass_infra.rst)
- [docs/arch/relax_vm.rst](docs/arch/relax_vm.rst)
- [docs/arch/runtime.rst](docs/arch/runtime.rst)
- [docs/contribute/error_handling.rst](docs/contribute/error_handling.rst)
- [docs/get_started/overview.rst](docs/get_started/overview.rst)
- [docs/get_started/tutorials/ir_module.py](docs/get_started/tutorials/ir_module.py)
- [docs/how_to/tutorials/customize_opt.py](docs/how_to/tutorials/customize_opt.py)
- [docs/how_to/tutorials/e2e_opt_model.py](docs/how_to/tutorials/e2e_opt_model.py)
- [docs/tirx/api/cuda_compile.rst](docs/tirx/api/cuda_compile.rst)
- [docs/tirx/native_basics/cuda/compiling.rst](docs/tirx/native_basics/cuda/compiling.rst)
- [jvm/core/src/test/scripts/prepare_test_libs.py](jvm/core/src/test/scripts/prepare_test_libs.py)
- [pyproject.toml](pyproject.toml)
- [python/tvm/base.py](python/tvm/base.py)
- [python/tvm/driver/build_module.py](python/tvm/driver/build_module.py)
- [python/tvm/libinfo.py](python/tvm/libinfo.py)
- [python/tvm/relax/__init__.py](python/tvm/relax/__init__.py)
- [python/tvm/relax/pipeline.py](python/tvm/relax/pipeline.py)
- [python/tvm/relax/vm_build.py](python/tvm/relax/vm_build.py)
- [python/tvm/runtime/vm/vm.py](python/tvm/runtime/vm/vm.py)
- [python/tvm/s_tir/meta_schedule/builder/local_builder.py](python/tvm/s_tir/meta_schedule/builder/local_builder.py)
- [src/relax/transform/rewrite_cuda_graph.cc](src/relax/transform/rewrite_cuda_graph.cc)
- [src/runtime/timer.cc](src/runtime/timer.cc)
- [tests/python/disco/test_nvshmem.py](tests/python/disco/test_nvshmem.py)
- [tests/python/relax/test_transform_rewrite_cuda_graph.py](tests/python/relax/test_transform_rewrite_cuda_graph.py)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/webgpu.ts](web/src/webgpu.ts)

</details>



## Purpose and Scope

This document details the layered architecture of Apache TVM, mapping the progression of deep learning workloads from high-level frontends through the Relax graph intermediate representation (IR), legalization, schedulable TensorIR (S-TIR), code generation, and finally to the virtual machine and runtime execution environments. Furthermore, it explains the structural split between the core `apache-tvm-tirx` library and the higher-level TVM compilation and runtime extension libraries (such as `libtvm_runtime_extra.so`).

TVM follows a modular design centered around the `IRModule` container [python/tvm/driver/build_module.py:26-26](), holding high-level `relax::Function` nodes [python/tvm/driver/build_module.py:35-35]() and low-level TensorIR functions [docs/arch/index.rst:68-68]().

**Sources:**
- [python/tvm/driver/build_module.py:26-38]()
- [docs/arch/index.rst:34-72]()

---

## Layered Architecture and Data Flow

The compilation stack transforms an end-to-end model through six major architectural boundaries: Frontends, Relax IR, Legalization, S-TIR, Code Generation, and the Runtime/Virtual Machine [python/tvm/driver/build_module.py:40-79]().

```mermaid
graph TD
    subgraph FrontendSpace["Frontend & Import Layer"]
        PyTorch["from_exported_program<br/>python/tvm/relax/frontend/torch/"]
        ONNX["from_onnx<br/>python/tvm/relax/frontend/onnx/"]
        NNModule["nn.Module<br/>python/tvm/relax/frontend/nn/"]
    end

    subgraph RelaxSpace["Graph IR Layer (Relax)"]
        IRMod["IRModule<br/>python/tvm_tirx/ir/module.py"]
        RelaxFunc["relax::Function<br/>python/tvm/relax/expr.py"]
        BlockBuilder["relax.BlockBuilder<br/>python/tvm/relax/block_builder.py"]
    end

    subgraph LegalizationSpace["Legalization Layer"]
        LegalizeOps["LegalizeOps Pass<br/>src/relax/transform/legalize_ops.cc"]
        CallTir["relax.call_tir<br/>python/tvm/relax/op/base.py"]
    end

    subgraph STIRSpace["Schedulable TensorIR (S-TIR)"]
        STIRFunc["tirx::Function / PrimFunc<br/>python/tvm_tirx/tirx/"]
        MetaSchedule["MetaSchedule / DLight<br/>python/tvm/s_tir/meta_schedule/"]
    end

    subgraph CodegenSpace["Target Translation (Codegen)"]
        VMBuild["tvm.relax.build<br/>python/tvm/relax/vm_build.py"]
        VMCodeGen["_ffi_api.VMCodeGen<br/>src/relax/backend/vm/vm_codegen.cc"]
    end

    subgraph RuntimeSpace["Runtime & VM Layer"]
        VirtualMachine["VirtualMachine<br/>python/tvm/runtime/vm/vm.py"]
        Exec["ExecBuilder / Executable<br/>python/tvm/relax/exec_builder.py"]
    end

    PyTorch --> IRMod
    ONNX --> IRMod
    NNModule --> IRMod
    IRMod --> RelaxFunc
    RelaxFunc --> BlockBuilder
    BlockBuilder --> LegalizeOps
    LegalizeOps --> CallTir
    CallTir --> STIRFunc
    STIRFunc --> MetaSchedule
    MetaSchedule --> VMBuild
    VMBuild --> VMCodeGen
    VMCodeGen --> Exec
    Exec --> VirtualMachine
```

**Sources:**
- [python/tvm/driver/build_module.py:40-79]()
- [python/tvm/relax/__init__.py:69-78]()
- [python/tvm/relax/vm_build.py:31-74]()

### Data Flow Execution Path
1. **Frontends**: Models are imported from frameworks (PyTorch, ONNX) or constructed via native `nn.Module` definitions [docs/arch/index.rst:39-40]().
2. **Relax IR**: Expresses computational graphs, supporting both symbolic tensor shapes and control flow through `relax::Function` nodes [docs/arch/index.rst:62-66]().
3. **Legalization**: High-level Relax operators are lowered into primitive tensor operations via `call_tir` bindings that reference TensorIR functions [docs/arch/index.rst:70-72]().
4. **S-TIR (Schedulable TensorIR)**: Low-level tensor operators represented as `tirx::Function` undergo loop transformations, scheduling, and auto-tuning [docs/arch/index.rst:67-69]().
5. **Codegen**: Target-specific compilers and `tvm.relax.build` compile the module into host/device shared libraries and VM bytecode [python/tvm/relax/vm_build.py:166-203]().
6. **Runtime/VM**: The `VirtualMachine` loads the executable package and dispatches tensor operations via packed functions [python/tvm/relax/vm_build.py:31-51]().

**Sources:**
- [docs/arch/index.rst:39-72]()
- [python/tvm/relax/vm_build.py:31-51]()
- [python/tvm/relax/vm_build.py:166-203]()

---

## Core Libraries and Package Split: `apache-tvm-tirx` vs `tvm`

TVM's modular architecture separates foundational compiler core primitives and FFI utilities from runtime extensions and high-level compiler passes.

```mermaid
graph TD
    subgraph PyPIPackages["Python Package Ecosystem"]
        ApacheTVMTirx["apache-tvm-tirx (Core Package)<br/>3rdparty/tvm-tirx/"]
        ApacheTVM["apache-tvm (Compiler & Runtime)<br/>pyproject.toml"]
    end

    subgraph NativeLibraries["Native Shared Libraries"]
        TVMFFI["tvm_ffi shared library"]
        TIRXRuntime["tvm_runtime_<backend><br/>CMakeLists.txt"]
        TVMRuntimeExtra["libtvm_runtime_extra.so<br/>python/tvm/libinfo.py"]
    end

    ApacheTVM --> ApacheTVMTirx
    ApacheTVMTirx --> TVMFFI
    ApacheTVMTirx --> TIRXRuntime
    ApacheTVM --> TVMRuntimeExtra
```

### Component Breakdown
| Library / Package | Role & Responsibility | Key Code References |
| :--- | :--- | :--- |
| **`apache-tvm-tirx`** | Core kernel DSL, S-TIR infrastructure, FFI bindings, and basic target runtimes. | [pyproject.toml:23-23](), [CMakeLists.txt:85-110]() |
| **`tvm` (`apache-tvm`)** | High-level graph IR (Relax), frontends, optimization passes, MetaSchedule, and VM. | [pyproject.toml:28-36]() |
| **`libtvm_runtime_extra.so`** | Extended runtime modules, VM executors, contrib modules, and hardware dispatchers. | [python/tvm/libinfo.py:59-78]() |

**Sources:**
- [pyproject.toml:18-53]()
- [CMakeLists.txt:85-144]()
- [python/tvm/libinfo.py:37-78]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ci/README.md](ci/README.md)
- [ci/jenkins/generated/common.groovy](ci/jenkins/generated/common.groovy)
- [cmake/utils/CCache.cmake](cmake/utils/CCache.cmake)
- [docker/README.md](docker/README.md)
- [docker/bash.sh](docker/bash.sh)
- [docker/build.sh](docker/build.sh)
- [docker/dev_common.sh](docker/dev_common.sh)
- [docker/install/ubuntu_install_rocm.sh](docker/install/ubuntu_install_rocm.sh)
- [docker/with_the_same_user](docker/with_the_same_user)
- [docs/contribute/ci.rst](docs/contribute/ci.rst)
- [docs/contribute/code_guide.rst](docs/contribute/code_guide.rst)
- [docs/contribute/document.rst](docs/contribute/document.rst)
- [docs/contribute/pull_request.rst](docs/contribute/pull_request.rst)
- [docs/how_to/tutorials/bring_your_own_codegen.py](docs/how_to/tutorials/bring_your_own_codegen.py)
- [docs/install/docker.rst](docs/install/docker.rst)
- [docs/install/from_source.rst](docs/install/from_source.rst)
- [docs/install/index.rst](docs/install/index.rst)
- [docs/install/pypi.rst](docs/install/pypi.rst)
- [docs/tirx/install.rst](docs/tirx/install.rst)
- [python/tvm/relax/backend/contrib/example_npu/README.md](python/tvm/relax/backend/contrib/example_npu/README.md)
- [src/runtime/extra/contrib/example_npu/example_npu_runtime.cc](src/runtime/extra/contrib/example_npu/example_npu_runtime.cc)

</details>



## Purpose and Scope
This page details the procedures for acquiring, building, configuring, and validating Apache TVM. It covers installation from PyPI via pre-built wheels, building from source with the standalone `tvm-tirx` submodule dependency, utilizing containerized environments via the Docker infrastructure, and running foundational validation checks.

---

## 1. Installation from PyPI
For rapid evaluation and deployment without compiling C++ binaries, TVM provides pre-built Python distributions via PyPI. The core compiler infrastructure and the next-generation kernel DSL (`tvm.tirx`) are packaged together under the `apache-tvm` distribution [docs/tirx/install.rst:23-45]().

### Package Components
* **`tvm`**: The core graph IR (`Relax`), scheduling layers (`S-TIR`), operator inventories (`TOPI`), and compiler frontends.
* **`tvm.tirx`**: The standalone kernel DSL (`apache-tvm-tirx`) residing in `3rdparty/tvm-tirx`, handling low-level hardware-native tiling and primitive dispatch [docs/tirx/install.rst:23-28]().
* **`tvm-ffi`**: The underlying Foreign Function Interface layer required for C++ and Python interoperation [docs/install/from_source.rst:153-154]().

Installation is performed via pip:
```bash
pip install apache-tvm
```
For CUDA-specific operator workflows, optional bindings can be requested using the extras specifier:
```bash
pip install "apache-tvm[cuda]"
```

```mermaid
graph TD
    A["PyPI Registry"] -->|"pip install apache-tvm"| B["tvm Core Package"]
    A -->|"pip install apache-tvm[cuda]"| C["tvm[cuda] Extra Bindings"]
    B --> D["tvm.relax Graph IR"]
    B --> E["tvm.s_tir Schedulable TensorIR"]
    B --> F["tvm.tirx Kernel DSL"]
    F --> G["3rdparty/tvm-tirx"]
    
    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: PyPI Installation and Module Hierarchy linking package installation targets to python modules (`tvm.relax`, `tvm.s_tir`, `tvm.tirx`).*

**Sources:** `docs/tirx/install.rst:23-50`, `docs/install/from_source.rst:153-154`

---

## 2. Building and Installing from Source
Building from source is required for custom C++ extension development, target-specific hardware integration, or modifying compiler passes.

### Prerequisites
Apache TVM requires the following build-time toolchains and libraries [docs/install/from_source.rst:33-48]():
* **CMake** $\ge$ 3.24.0 (Recommended $\ge$ 3.26)
* **LLVM** (Recommended $\ge$ 15) for codegen and optimization
* **Git** (with submodule support)
* **C++ Compiler** supporting C++20 (GCC 10+, Clang 10+, Apple Clang 14+, Visual Studio 2022)
* **Python** $\ge$ 3.10

### Repository Cloning
TVM pins the standalone `tvm-tirx` compiler and core runtime as a Git submodule under `3rdparty/tvm-tirx` [docs/install/from_source.rst:95-98](). Cloning must be recursive:
```bash
git clone --recursive https://github.com/apache/tvm tvm
cd tvm
```
If the repository was cloned without recursion, submodules must be initialized manually:
```bash
git submodule update --init --recursive
```

### Configure and Build Steps
Configure the build directory using CMake, explicitly disabling unused vendor SDKs to accelerate compilation times [docs/install/from_source.rst:113-124]():
```bash
cmake -S . -B build \
    -DCMAKE_BUILD_TYPE=RelWithDebInfo \
    -DTVM_TIRX_USE_LLVM="llvm-config --ignore-libllvm --link-static" \
    -DTVM_HIDE_PRIVATE_SYMBOLS=ON \
    -DTVM_TIRX_USE_CUDA=OFF \
    -DTVM_TIRX_USE_METAL=OFF \
    -DTVM_TIRX_USE_VULKAN=OFF \
    -DTVM_TIRX_USE_OPENCL=OFF \
    -DTVM_USE_CUBLAS=OFF \
    -DTVM_USE_CUDNN=OFF \
    -DTVM_USE_CUTLASS=OFF
```

Compile the generated targets using all available processor cores [docs/install/from_source.rst:146]():
```bash
cmake --build build --parallel $(nproc)
```

Finally, install the dependent foreign function interface (`tvm-ffi`) and the Python package:
```bash
pip install ./3rdparty/tvm-tirx/3rdparty/tvm-ffi
pip install --no-build-isolation .
```

```mermaid
graph TD
    A["Git Repository Root"] -->|"git clone --recursive"| B["3rdparty/tvm-tirx Submodule"]
    B --> C["CMake Configuration (-S . -B build)"]
    C --> D["build/lib/ Compiler & Runtime Libraries"]
    D --> E["pip install tvm-ffi"]
    D --> F["pip install . (scikit-build-core)"]
    
    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Source Build Pipeline linking repository setup steps to artifact generation in `build/lib/` and Python package binding via `scikit-build-core`.*

**Sources:** `docs/install/from_source.rst:33-181`

---

## 3. Docker-Based Development Setup
To ensure reproducible development and CI environments, TVM provides containerized infrastructure scripts under the `docker/` directory [docker/README.md:18-21]().

### Using `docker/build.sh`
The build script constructs container images defined by `docker/Dockerfile.*` specifications [docker/build.sh:70]():
```bash
./docker/build.sh ci_cpu bash
```
For GPU-enabled development environments, nvidia-docker integration is automatically resolved if available [docker/build.sh:163-174]():
```bash
./docker/build.sh ci_gpu bash
```

### Using `docker/bash.sh`
To mount the host TVM repository into an existing container while preserving user UID/GID permissions, execute the interactive wrapper [docker/README.md:25-39]() [docker/with_the_same_user:53-56]():
```bash
./docker/bash.sh ci_cpu
```
This script performs the following operations:
1. Resolves `REPO_MOUNT_POINT` to bind-mount the workspace [docker/bash.sh:64-68]().
2. Recreates the host user inside the container context via `docker/with_the_same_user` [docker/with_the_same_user:20-56]().
3. Exposes host network interfaces (`--net=host`) when requested [docker/bash.sh:49]().

```mermaid
graph TD
    A["Host Environment"] -->|"docker/build.sh ci_cpu"| B["Dockerfile.ci_cpu"]
    B --> C["tvm.ci_cpu Image Build"]
    C -->|"docker/bash.sh ci_cpu"| D["Interactive Container Session"]
    D --> E["docker/with_the_same_user UID/GID Mapping"]
    E --> F["Mounted REPO_DIR Workspace"]
    
    classDef default stroke:#000,fill:#fff;
```
*Diagram 3: Containerization Workflow associating `docker/build.sh` and `docker/bash.sh` execution paths with `docker/with_the_same_user` permission mapping.*

**Sources:** `docker/build.sh:62-174`, `docker/bash.sh:40-68`, `docker/with_the_same_user:20-82`, `docker/README.md:18-79`

---

## 4. Build Configuration and CMake Options
CMake configuration options control the activation of backend toolchains, symbol visibility, and link-time optimizations. Options are cached in `build/CMakeCache.txt` [docs/install/from_source.rst:125-128]().

| CMake Flag | Scope | Default | Description |
| :--- | :--- | :--- | :--- |
| `CMAKE_BUILD_TYPE` | Global | `RelWithDebInfo` | Controls optimization level (`Debug` for `-O0 -g`, `RelWithDebInfo` for `-O2 -g -DNDEBUG`, `Release` for `-O3`) [docs/install/from_source.rst:136-140](). |
| `TVM_HIDE_PRIVATE_SYMBOLS` | Core | `OFF` | Enables `-fvisibility=hidden` to prevent symbol collisions with external frameworks like PyTorch [docs/install/from_source.rst:116,131-134](). |
| `TVM_TIRX_USE_LLVM` | TIRx / LLVM | `ON` | Links LLVM for code generation and target lowering via `llvm-config` [docs/tirx/install.rst:110-113](). |
| `TVM_TIRX_USE_CUDA` | Hardware SDK | `OFF` | Enables CUDA compilation support within `tvm.tirx` [docs/install/from_source.rst:117](). |

**Sources:** `docs/install/from_source.rst:113-141`, `docs/tirx/install.rst:110-118`

---

## 5. First Compilation Example and Validation
To validate that the Python bindings, `tvm-ffi`, and core shared libraries are correctly linked, execute the verification probe [docs/tirx/install.rst:52-57]():

```bash
python -c "import tvm, tvm.tirx; print(tvm.__version__)"
```

### Testing Conventions
TVM utilizes `pytest` for unit testing under the `tests/` directory [docs/contribute/code_guide.rst:130-131](). Hardware-accelerated tests are parametrized over targets and marked with pytest decorators [docs/contribute/code_guide.rst:135-146]():

```python
import pytest
import tvm
import tvm.tirx

@pytest.mark.parametrize("target", ["llvm", pytest.param("cuda", marks=pytest.mark.gpu)])
def test_tvm_availability(target):
    if not tvm.testing.device_enabled(target):
        pytest.skip(f"{target} device not enabled")
    dev = tvm.device(target, 0)
    assert dev.exist
```

**Sources:** `docs/tirx/install.rst:52-57`, `docs/contribute/code_guide.rst:130-146`

---

# Page: Compilation Pipeline and Build Entry Points

# Compilation Pipeline and Build Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/get_started/tutorials/ir_module.py](docs/get_started/tutorials/ir_module.py)
- [docs/how_to/tutorials/customize_opt.py](docs/how_to/tutorials/customize_opt.py)
- [docs/how_to/tutorials/e2e_opt_model.py](docs/how_to/tutorials/e2e_opt_model.py)
- [docs/tirx/api/cuda_compile.rst](docs/tirx/api/cuda_compile.rst)
- [docs/tirx/native_basics/cuda/compiling.rst](docs/tirx/native_basics/cuda/compiling.rst)
- [include/tvm/s_tir/stmt.h](include/tvm/s_tir/stmt.h)
- [include/tvm/s_tir/transform.h](include/tvm/s_tir/transform.h)
- [python/tvm/driver/build_module.py](python/tvm/driver/build_module.py)
- [python/tvm/relax/__init__.py](python/tvm/relax/__init__.py)
- [python/tvm/relax/pipeline.py](python/tvm/relax/pipeline.py)
- [python/tvm/relax/vm_build.py](python/tvm/relax/vm_build.py)
- [python/tvm/s_tir/backend/adreno/pipeline.py](python/tvm/s_tir/backend/adreno/pipeline.py)
- [python/tvm/s_tir/pipeline.py](python/tvm/s_tir/pipeline.py)
- [python/tvm/s_tir/transform/transform.py](python/tvm/s_tir/transform/transform.py)
- [src/relax/backend/vm/codegen_vm.cc](src/relax/backend/vm/codegen_vm.cc)
- [src/relax/transform/rewrite_cuda_graph.cc](src/relax/transform/rewrite_cuda_graph.cc)
- [tests/python/disco/test_nvshmem.py](tests/python/disco/test_nvshmem.py)
- [tests/python/relax/test_transform.py](tests/python/relax/test_transform.py)
- [tests/python/relax/test_transform_rewrite_cuda_graph.py](tests/python/relax/test_transform_rewrite_cuda_graph.py)
- [tests/python/relax/test_vm_alloc_storage_with_scope.py](tests/python/relax/test_vm_alloc_storage_with_scope.py)
- [tests/python/relax/test_vm_build.py](tests/python/relax/test_vm_build.py)
- [tests/python/relax/test_vm_codegen_only.py](tests/python/relax/test_vm_codegen_only.py)
- [tests/python/relax/test_vm_cuda_graph.py](tests/python/relax/test_vm_cuda_graph.py)
- [tests/python/relax/test_vm_execbuilder.py](tests/python/relax/test_vm_execbuilder.py)
- [tests/python/s_tir/transform/test_s_tir_transform_inject_software_pipeline.py](tests/python/s_tir/transform/test_s_tir_transform_inject_software_pipeline.py)
- [tests/python/s_tir/transform/test_s_tir_transform_loop_partition.py](tests/python/s_tir/transform/test_s_tir_transform_loop_partition.py)
- [tests/python/s_tir/transform/test_s_tir_transform_thread_sync.py](tests/python/s_tir/transform/test_s_tir_transform_thread_sync.py)

</details>



## Purpose and Scope
This document details TVM's compilation pipeline and build entry points, focusing on how high-level Relax graphs and schedulable TensorIR (S-TIR) modules are lowered, optimized, and packaged into runtime executables. It covers the unified compilation driver (`tvm.compile`), the Relax virtual machine build infrastructure (`relax.build`), pre-defined Relax pass pipelines (`python/tvm/relax/pipeline.py`), and the S-TIR lowering pipeline (`python/tvm/s_tir/pipeline.py`).

---

## Unified Compile Entry Points (`tvm.compile` and `relax.build`)

TVM provides unified compilation entry points that automatically detect whether an input `IRModule` contains high-level Relax functions or lower-level tensor expressions, routing them to the appropriate compiler backends [python/tvm/driver/build_module.py:40-79]().

The top-level `compile` function in `python/tvm/driver/build_module.py` inspects the input module using `_contains_relax`:

```python
def compile(
    mod: Function | IRModule,
    target: Target | None = None,
    *,
    relax_pipeline: tvm_tirx.ir.transform.Pass | Callable | str | None = "default",
    tir_pipeline: tvm_tirx.ir.transform.Pass | Callable | str | None = "default",
) -> Executable:
    if _contains_relax(mod):
        return tvm.relax.build(
            mod,
            target,
            relax_pipeline=relax_pipeline,
            tir_pipeline=tir_pipeline,
        )
    return tvm_tirx.tirx.compile(mod, target, pipeline=tir_pipeline)
```
*Cited from [python/tvm/driver/build_module.py:40-79]().*

For Relax modules, `relax.build` (implemented in `python/tvm/relax/vm_build.py`) orchestrates the VM build process [python/tvm/relax/vm_build.py:166-203](). It accepts an `IRModule`, a target specification, input parameters, and pass pipeline identifiers.

### Diagram: Compilation Entry Points and Dispatch
```mermaid
graph TD
    subcode["python/tvm/driver/build_module.py"]
    submod["python/tvm/relax/vm_build.py"]
    subtir["python/tvm/s_tir/pipeline.py"]

    A["compile(mod, target)"] --> B{"_contains_relax(mod)"}
    B -- "True" --> C["relax.build(mod, target)"]
    B -- "False" --> D["tirx.compile(mod, target)"]
    
    C --> E["relax.pipeline.default_build_pipeline()"]
    E --> F["_vmcodegen(builder, mod)"]
    F --> G["_vmlink(builder, target, tir_mod, ...)"]
    G --> H["VMExecutable"]
```
*Sources: [python/tvm/driver/build_module.py:31-79](), [python/tvm/relax/vm_build.py:166-203]()*

---

## Relax Compilation Pipeline (`python/tvm/relax/pipeline.py`)

The default Relax compilation pipeline (`default_build_pipeline`) transforms a high-level Relax `IRModule` into a form ready for VM codegen and TIR compilation [python/tvm/relax/pipeline.py:82-111](). 

### Pass Sequence Table

| Pass Name | Function / Class | Description |
| :--- | :--- | :--- |
| **DispatchSampling** | `backend.DispatchSampling()` | Dispatches sampling operators to backend-specific implementations [python/tvm/relax/pipeline.py:91]() |
| **DispatchSortScan** | `backend.DispatchSortScan()` | Dispatches sort and scan operators [python/tvm/relax/pipeline.py:92]() |
| **LegalizeOps** | `transform.LegalizeOps()` | Lowers high-level Relax operators to `call_tir` with TOPI/TE implementations [python/tvm/relax/pipeline.py:93]() |
| **RewriteDataflowReshape** | `transform.RewriteDataflowReshape()` | Rewrites dataflow reshape operations [python/tvm/relax/pipeline.py:94]() |
| **ToNonDataflow** | `transform.ToNonDataflow()` | Converts dataflow blocks into normal binding blocks [python/tvm/relax/pipeline.py:95]() |
| **RemovePurityChecking** | `transform.RemovePurityChecking()` | Strips purity assertions for execution optimization [python/tvm/relax/pipeline.py:96]() |
| **CallTIRRewrite** | `transform.CallTIRRewrite()` | Rewrites `call_tir` nodes into explicit buffer allocations and primitive function calls [python/tvm/relax/pipeline.py:97]() |
| **StaticPlanBlockMemory** | `transform.StaticPlanBlockMemory()` | Plans static tensor and storage allocations [python/tvm/relax/pipeline.py:98]() |
| **RewriteCUDAGraph** | `transform.RewriteCUDAGraph()` | Identifies static execution regions and lifts them for CUDA graph capture [src/relax/transform/rewrite_cuda_graph.cc:20-51](), [python/tvm/relax/pipeline.py:99]() |
| **LowerAllocTensor** | `transform.LowerAllocTensor()` | Lowers allocation operations to runtime builtins [python/tvm/relax/pipeline.py:100]() |
| **KillAfterLastUse** | `transform.KillAfterLastUse()` | Inserts explicit memory deallocation markers (`kill_tensor`, `kill_storage`) [python/tvm/relax/pipeline.py:101]() |
| **LowerRuntimeBuiltin** | `transform.LowerRuntimeBuiltin()` | Lowers runtime builtin calls [python/tvm/relax/pipeline.py:102]() |
| **ComputePrimValue** | `transform.ComputePrimValue()` | Computes primitive values and shapes [python/tvm/relax/pipeline.py:103]() |
| **VMShapeLower** | `transform.VMShapeLower()` | Lowers shapes for the Virtual Machine [python/tvm/relax/pipeline.py:104]() |
| **AttachGlobalSymbol** | `transform.AttachGlobalSymbol()` | Attaches global symbol attributes to functions [python/tvm/relax/pipeline.py:105]() |

*Sources: [python/tvm/relax/pipeline.py:82-111]()*

---

## Virtual Machine Codegen and Linking (`vm_build` & `codegen_vm.cc`)

Once the Relax pass pipeline executes, the module is converted into VM bytecode via `_vmcodegen` and linked via `_vmlink` [python/tvm/relax/vm_build.py:53-164]().

### C++ VM Codegen (`CodeGenVM`)
The C++ class `CodeGenVM` (`src/relax/backend/vm/codegen_vm.cc`) traverses Relax expressions (`ExprFunctor`) to emit Virtual Machine instructions [src/relax/backend/vm/codegen_vm.cc:54-71]() via `relax::ExecBuilder`.

```cpp
class CodeGenVM : public ExprFunctor<Instruction::Arg(const Expr&)> {
 public:
  explicit CodeGenVM(relax::ExecBuilder builder, IRModule ctx_mod)
      : builder_(builder), ctx_mod_(ctx_mod) {}

  static IRModule Run(relax::ExecBuilder builder, IRModule mod) {
    IRModule res_mod = mod;
    res_mod.CopyOnWrite();
    CodeGenVM codegen(builder, mod);
    for (const auto& [gvar, f] : mod->functions) {
      if (auto* func = f.as<FunctionObj>()) {
        codegen.Codegen(ffi::GetRef<Function>(func));
        res_mod->Remove(gvar);
      }
    }
    return res_mod;
  }
};
```
*Cited from [src/relax/backend/vm/codegen_vm.cc:54-71]().*

`VMExecutable` wraps the resulting runtime module and exposes statistics, text disassembly (`as_text()`), and Python code generation (`as_python()`) [python/tvm/relax/vm_build.py:31-51]().

---

## S-TIR Lowering Pipeline (`python/tvm/s_tir/pipeline.py`)

Schedulable TensorIR (S-TIR) functions within an `IRModule` are processed by `default_s_tir_pipeline` [python/tvm/python/s_tir/pipeline.py:31-33]() (implemented in `python/tvm/s_tir/pipeline.py`).

### S-TIR Lowering Phases

1. **Dialect Partitioning**: `_partition_dialects` separates S-TIR functions (`script.namespace == "s_tir"`) from native TIR functions [python/tvm/s_tir/pipeline.py:124-134]().
2. **Scheduled Lowering (`_lower_s_tir`)**: Applies canonicalization, loop lowering, block lowering, thread binding lifts, and buffer compacting [python/tvm/s_tir/pipeline.py:36-62]().
3. **Target Binding**: Binds compilation targets (`_bind_target`) to enable target-specific attributes [python/tvm/s_tir/pipeline.py:152]().
4. **Tail Lowering (`_lower_s_tir_tail`)**: Executes hardware-specific vectorization, storage rewrite, loop unrolling, VTCM allocation (for accelerators), synchronization injection, and shared memory allocation merging [python/tvm/s_tir/pipeline.py:65-121]().

### Diagram: S-TIR Lowering Architecture
```mermaid
graph TD
    subpipeline["python/tvm/s_tir/pipeline.py"]
    strans["include/tvm/s_tir/transform.h"]

    A["IRModule"] --> B["_partition_dialects(mod)"]
    B --> C["_lower_s_tir()"]
    C --> D["s_tir.transform.CanonicalizeLoop()"]
    D --> E["s_tir.transform.PlanAndUpdateTensorAllocationLocation()"]
    E --> F["s_tir.transform.CompactTensorAllocation()"]
    F --> G["s_tir.transform.LowerOpaqueBlock()"]
    G --> H["_lower_s_tir_tail()"]
    H --> I["tirx.transform.StorageRewrite()"]
    I --> J["s_tir.transform.MergeSharedMemoryAllocations()"]
    J --> K["Target Executable Module"]
```
*Sources: [python/tvm/s_tir/pipeline.py:31-121](), [include/tvm/s_tir/transform.h:42-194]()*

---

# Page: Core IRs and Languages

# Core IRs and Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/relax/expr.h](include/tvm/relax/expr.h)
- [include/tvm/s_tir/stmt.h](include/tvm/s_tir/stmt.h)
- [include/tvm/s_tir/transform.h](include/tvm/s_tir/transform.h)
- [python/tvm/relax/expr.py](python/tvm/relax/expr.py)
- [python/tvm/s_tir/backend/adreno/pipeline.py](python/tvm/s_tir/backend/adreno/pipeline.py)
- [python/tvm/s_tir/pipeline.py](python/tvm/s_tir/pipeline.py)
- [python/tvm/s_tir/transform/transform.py](python/tvm/s_tir/transform/transform.py)
- [src/relax/distributed/type.cc](src/relax/distributed/type.cc)
- [src/relax/ir/dependent_type.cc](src/relax/ir/dependent_type.cc)
- [src/relax/ir/expr.cc](src/relax/ir/expr.cc)
- [tests/python/relax/test_expr.py](tests/python/relax/test_expr.py)
- [tests/python/relax/test_utils.py](tests/python/relax/test_utils.py)
- [tests/python/s_tir/transform/test_s_tir_transform_inject_software_pipeline.py](tests/python/s_tir/transform/test_s_tir_transform_inject_software_pipeline.py)
- [tests/python/s_tir/transform/test_s_tir_transform_loop_partition.py](tests/python/s_tir/transform/test_s_tir_transform_loop_partition.py)
- [tests/python/s_tir/transform/test_s_tir_transform_thread_sync.py](tests/python/s_tir/transform/test_s_tir_transform_thread_sync.py)

</details>



## Purpose and Scope
TVM implements a multi-level IR architecture designed for deep learning compilation, gradually lowering high-level neural network constructs down to hardware-specific execution code. This page provides a high-level overview of TVM's core intermediate representations and domain-specific languages, covering Relax IR, Schedulable TensorIR (S-TIR), TVMScript, and TIRx.

As a parent page, this section introduces each sub-topic concisely and links to dedicated child pages for deep technical details.

Sources:
- [include/tvm/relax/expr.h:19-45]()
- [python/tvm/relax/expr.py:41-43]()

## Core IR Layers and Relationships

```mermaid
graph TB
    subgraph "Relax_Layer[Relax Graph IR Layer]"
        RelaxFunc["relax::Function<br/>include/tvm/relax/expr.h"]
        DataflowBlock["relax::DataflowBlock<br/>include/tvm/relax/expr.h"]
        RelaxCall["relax::Call<br/>include/tvm/relax/expr.h"]
    end
    
    subgraph "STIR_Layer[Schedulable TIR Layer]"
        SBlock["s_tir::SBlock<br/>include/tvm/s_tir/stmt.h"]
        ScheduleTransform["s_tir::transform<br/>include/tvm/s_tir/transform.h"]
    end
    
    subgraph "TIRx_Layer[TIRx Kernel DSL Layer]"
        TirxFunc["tirx::Function<br/>python/tvm/s_tir/pipeline.py"]
        TirxPipeline["tirx::transform<br/>python/tvm/s_tir/pipeline.py"]
    end
    
    subgraph "Script_Layer[TVMScript DSL]"
        IRBuilder["ir_builder<br/>python/tvm/script/ir_builder"]
    end
    
    IRBuilder -.emits.-> RelaxFunc
    IRBuilder -.emits.-> SBlock
    RelaxFunc --> DataflowBlock
    DataflowBlock --> RelaxCall
    RelaxCall -.call_tir.-> SBlock
    SBlock --> ScheduleTransform
    ScheduleTransform -.lowers.-> TirxFunc
    TirxFunc --> TirxPipeline
```

Sources:
- [include/tvm/relax/expr.h:19-45]()
- [include/tvm/s_tir/stmt.h:20-158]()
- [include/tvm/s_tir/transform.h:20-50]()
- [python/tvm/s_tir/pipeline.py:19-95]()

## 2.1. Relax IR
Relax IR is TVM's high-level functional graph intermediate representation designed for modern machine learning workloads, including large language models and dynamic-shape networks [include/tvm/relax/expr.h:19-30](). It models programs as collections of first-class functions containing dataflow blocks, explicit variable bindings, conditional control flow, and operator calls [include/tvm/relax/expr.h:425-440](), [src/relax/ir/expr.cc:30-45]().

For detailed coverage of the node hierarchy (`Expr`, `Var`, `Call`, `DataflowBlock`), struct info typing, normalization, and expression functors, see [Relax IR](#2.1).

### 2.1.1. BlockBuilder and IR Construction
`relax::BlockBuilder` provides the programmatic infrastructure for building Relax IR nodes, handling scope management, binding emission via `emit`, integration with Tensor Expression (TE) via `emit_te`, and structural normalization [src/relax/ir/expr.cc:90-97](). For details, see [Relax IR](#2.1).

### 2.1.2. Relax Analysis and Well-Formedness
TVM provides comprehensive analysis passes for Relax IR, including well-formedness checking, use-def chain extraction, variable-to-value tracking (`var2value`), TIR operator pattern annotations, and structural equality/hashing [src/relax/ir/expr.cc:22](), [tests/python/relax/test_expr.py:32-45](). For details, see [Relax IR](#2.1).

Sources:
- [include/tvm/relax/expr.h:19-120]()
- [src/relax/ir/expr.cc:22-45]()
- [python/tvm/relax/expr.py:41-160]()

## 2.2. S-TIR — Schedulable TensorIR
`tvm.s_tir` provides schedulable, block-based TensorIR (S-TIR) extending the core TIR infrastructure with explicit block scopes (`SBlock`), iterators, read/write region annotations, and schedule primitives [include/tvm/s_tir/stmt.h:20-35](). S-TIR bridges high-level tensor operators and hardware kernels by enabling loop transformations, multi-level memory planning, and transformation passes before lowering to the `tvm-tirx` core TIR [include/tvm/s_tir/transform.h:20-35](), [python/tvm/s_tir/pipeline.py:19-35]().

For detailed coverage of schedule primitives, statement/sblock scope structures, and lowering pipelines, see [S-TIR — Schedulable TensorIR](#2.2).

Sources:
- [include/tvm/s_tir/stmt.h:20-158]()
- [include/tvm/s_tir/transform.h:20-50]()
- [python/tvm/s_tir/pipeline.py:19-62]()

## 2.3. TVMScript
TVMScript is a Python-embedded domain-specific language and IRBuilder suite that allows developers to author, inspect, and round-trip Relax IR, S-TIR, and TIRx programs using native Python syntax with decorators like `@R.function` and `@Ts.function` [tests/python/relax/test_utils.py:25-35](), [tests/python/s_tir/transform/test_s_tir_transform_thread_sync.py:23-28](). Printers and parsers enable seamless round-tripping between script text and internal IR structures.

For detailed coverage of the IRBuilder, parser infrastructure, and printers, see [TVMScript](#2.3).

Sources:
- [tests/python/relax/test_utils.py:25-35]()
- [tests/python/s_tir/transform/test_s_tir_transform_thread_sync.py:23-28]()

## 2.4. TIRx — Next-Generation Kernel DSL
`tirx` (`apache-tvm-tirx`) is TVM's hardware-native core TIR and kernel DSL dependency, providing low-level primitives, vectorization, storage rewrite rules, and hardware target compilation pipelines [python/tvm/s_tir/pipeline.py:23-35](). It handles low-level loop unrolling, synchronization insertion, and register-level optimizations.

For details on tile primitives, the core lowering pipeline, and tile dispatch, see [TIRx — Next-Generation Kernel DSL](#2.4).

Sources:
- [python/tvm/s_tir/pipeline.py:23-95]()

---

# Page: Relax IR

# Relax IR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/relax/expr.h](include/tvm/relax/expr.h)
- [include/tvm/relax/expr_functor.h](include/tvm/relax/expr_functor.h)
- [include/tvm/relax/type.h](include/tvm/relax/type.h)
- [include/tvm/relax/type_functor.h](include/tvm/relax/type_functor.h)
- [include/tvm/relax/utils.h](include/tvm/relax/utils.h)
- [include/tvm/te/operation.h](include/tvm/te/operation.h)
- [include/tvm/te/tensor.h](include/tvm/te/tensor.h)
- [python/tvm/relax/expr.py](python/tvm/relax/expr.py)
- [python/tvm/relax/expr_functor.py](python/tvm/relax/expr_functor.py)
- [python/tvm/relax/testing/__init__.py](python/tvm/relax/testing/__init__.py)
- [python/tvm/relax/testing/ast_printer.py](python/tvm/relax/testing/ast_printer.py)
- [python/tvm/relax/ty.py](python/tvm/relax/ty.py)
- [src/relax/distributed/type.cc](src/relax/distributed/type.cc)
- [src/relax/ir/dependent_type.cc](src/relax/ir/dependent_type.cc)
- [src/relax/ir/expr.cc](src/relax/ir/expr.cc)
- [src/relax/ir/expr_functor.cc](src/relax/ir/expr_functor.cc)
- [src/relax/ir/py_expr_functor.cc](src/relax/ir/py_expr_functor.cc)
- [src/relax/utils.cc](src/relax/utils.cc)
- [src/te/operation/extern_op.cc](src/te/operation/extern_op.cc)
- [src/te/operation/scan_op.cc](src/te/operation/scan_op.cc)
- [src/te/tensor.cc](src/te/tensor.cc)
- [tests/python/relax/test_ast_printer.py](tests/python/relax/test_ast_printer.py)
- [tests/python/relax/test_bind_symbolic_vars.py](tests/python/relax/test_bind_symbolic_vars.py)
- [tests/python/relax/test_expr.py](tests/python/relax/test_expr.py)
- [tests/python/relax/test_expr_functor.py](tests/python/relax/test_expr_functor.py)
- [tests/python/relax/test_utils.py](tests/python/relax/test_utils.py)

</details>



Relax IR is TVM's high-level intermediate representation designed specifically for neural network computation, dataflow representation, and control flow. It sits above TensorIR (TIR) in TVM's compilation stack and handles tensor manipulations, operator graphs, and model-level optimizations before lowering to hardware-specific implementations.

For programmatic IR construction, see [BlockBuilder and IR Construction](#2.1.1). For analysis utilities, well-formedness checks, and use-def chains, see [Relax Analysis and Well-Formedness](#2.1.2).

## Expr/Var/Call/DataflowBlock Node Hierarchy

The Relax expression and statement hierarchy models programs as directed acyclic graphs of expressions (`Expr`), variables (`Var`), calls (`Call`), and blocks (`BindingBlock`, `DataflowBlock`). 

The node hierarchy begins with `ffi::Object` [include/tvm/relax/expr.h:101]() and branches into values, variables, and containers:
- **`Expr`**: The base class for all Relax expressions, including constants (`GenericConst`), shapes (`ShapeExpr`), tuples (`Tuple`), and functions (`Function`) [python/tvm/relax/expr.py:33](), [include/tvm/relax/expr.h:50]().
- **`Var` & `DataflowVar`**: Variables represent binding targets. `DataflowVar` is a specialized sub-type restricted to `DataflowBlock` scopes to isolate SSA dataflow regions for aggressive optimizations [include/tvm/relax/expr.h:74]().
- **`Call`**: Represents operator invocations, calling primitive TIR functions (`call_tir`), external functions, or other Relax callables [include/tvm/relax/expr.h]() (see also [python/tvm/relax/expr.py]() references).
- **`Binding` & `BindingBlock`**: Bindings associate variables with expressions (`VarBinding` or `MatchCast`). They are grouped into `BindingBlock` or `DataflowBlock` structures [python/tvm/relax/expr.py]() and evaluated sequentially inside a `SeqExpr` [tests/python/relax/test_ast_printer.py:183]().

### Relax Node Hierarchy Architecture

```mermaid
graph TB
    subgraph "Object Hierarchy"
        Object["ffi::Object<br/>include/tvm/relax/expr.h:101"]
        Expr["Expr<br/>python/tvm/relax/expr.py:42"]
        Binding["Binding<br/>include/tvm/relax/expr.h:123"]
        BindingBlock["BindingBlock<br/>tests/python/relax/test_ast_printer.py:155"]
    end

    subgraph "Expression Subtypes"
        Var["Var<br/>include/tvm/relax/expr.h:74"]
        DataflowVar["DataflowVar<br/>include/tvm/relax/expr.h:74"]
        Call["Call<br/>include/tvm/relax/expr.h"]
        ShapeExpr["ShapeExpr<br/>include/tvm/relax/expr.h:50"]
        Tuple["Tuple<br/>include/tvm/relax/expr.h:43"]
    end

    subgraph "Binding Subtypes"
        VarBinding["VarBinding<br/>include/tvm/relax/expr.h:180"]
        MatchCast["MatchCast<br/>include/tvm/relax/expr.h:146"]
    end

    subgraph "Block Subtypes"
        DataflowBlock["DataflowBlock<br/>include/tvm/relax/expr.h"]
    end

    Object --> Expr
    Object --> Binding
    Object --> BindingBlock
    
    Expr --> Var
    Var --> DataflowVar
    Expr --> Call
    Expr --> ShapeExpr
    Expr --> Tuple

    Binding --> VarBinding
    Binding --> MatchCast

    BindingBlock --> DataflowBlock
```

**Sources:** [include/tvm/relax/expr.h:50-180](), [python/tvm/relax/expr.py:33-45](), [tests/python/relax/test_ast_printer.py:155-183]()

---

## Struct Info and Type/Shape Representation

Relax uses Structural Info (`StructInfo`) and dependent types to track tensor shapes, dtypes, and symbolic dimensions at compile time. Unlike traditional static type systems, Relax types can depend on runtime shape values through TIR primitive expressions (`PrimExpr`) [include/tvm/relax/type.h]().

Key struct info abstractions include:
- **`TensorStructInfo`**: Tracks the shape, dtype, and virtual device (`VDevice`) of tensor values, supporting both fully static shapes and dynamic symbolic shapes (e.g., `Tensor((m, 16), "float32")`) [src/relax/ir/dependent_type.cc:75]().
- **`ShapeStructInfo`**: Represents shape-level tuples containing primitive expressions [src/relax/ir/dependent_type.cc:39]().
- **`FuncStructInfo`**: Represents function signatures including parameter struct infos and return struct infos [src/relax/ir/dependent_type.cc:132]().

---

## Normalization and Administrative Normal Form (ANF)

Relax IR enforces a strict Administrative Normal Form (ANF) through its normalization infrastructure [src/relax/ir/block_builder.cc:60](). Normalization ensures that:
1. Complex nested expressions are flattened into explicit variable bindings within `BindingBlock` or `DataflowBlock` structures [tests/python/relax/test_expr.py:82]().
2. Leaf nodes (such as variables, constants, and shape expressions) can appear inline without bindings, while all operation outputs and intermediate computations are bound to variables [src/relax/utils.h:108]().
3. Type and struct info fields are populated and inferred consistently across the AST [tests/python/relax/test_expr.py:82]().

For details on programmatic binding normalization and building IR with `BlockBuilder`, see [BlockBuilder and IR Construction](#2.1.1).

---

## Expression Functor and Mutator Infrastructure

To traverse and transform Relax ASTs, TVM provides `ExprVisitor` and `ExprMutator` (along with their Python-bound equivalents `PyExprVisitor` and `PyExprMutator`) [src/relax/ir/expr_functor.cc:86](), [tests/python/relax/test_expr_functor.py:24]().

- **`ExprVisitor`**: Recursively visits expressions, bindings, and blocks without modifying the AST. It supports custom dispatch vtables for handling specific expression and binding types [src/relax/ir/expr_functor.cc:86]().
- **`ExprMutator`**: Implements functional AST updates with memoization and self-return optimization to amortize the cost of structural transformations [src/relax/ir/expr_functor.cc:20](). It allows passes to rewrite expressions and re-emit bindings while maintaining SSA properties and variable remapping tables.

**Sources:** [src/relax/ir/expr_functor.cc:20-1075](), [tests/python/relax/test_expr_functor.py:20-224]()

---

## Child Pages

- [BlockBuilder and IR Construction](#2.1.1)
- [Relax Analysis and Well-Formedness](#2.1.2)

---

# Page: BlockBuilder and IR Construction

# BlockBuilder and IR Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/relax/block_builder.h](include/tvm/relax/block_builder.h)
- [python/tvm/__init__.py](python/tvm/__init__.py)
- [python/tvm/relax/block_builder.py](python/tvm/relax/block_builder.py)
- [python/tvm/relax/op/base.py](python/tvm/relax/op/base.py)
- [python/tvm/relax/script/ir_builder/op.py](python/tvm/relax/script/ir_builder/op.py)
- [python/tvm/relax/utils.py](python/tvm/relax/utils.py)
- [python/tvm/runtime/__init__.py](python/tvm/runtime/__init__.py)
- [python/tvm/s_tir/script/ir_builder/ir.py](python/tvm/s_tir/script/ir_builder/ir.py)
- [python/tvm/te/__init__.py](python/tvm/te/__init__.py)
- [python/tvm/te/operation.py](python/tvm/te/operation.py)
- [python/tvm/te/tensor.py](python/tvm/te/tensor.py)
- [src/relax/ir/block_builder.cc](src/relax/ir/block_builder.cc)
- [src/relax/op/op.cc](src/relax/op/op.cc)
- [tests/python/relax/test_blockbuilder_core.py](tests/python/relax/test_blockbuilder_core.py)
- [tests/python/relax/test_blockbuilder_emit_te.py](tests/python/relax/test_blockbuilder_emit_te.py)
- [tests/python/relax/test_op_misc.py](tests/python/relax/test_op_misc.py)
- [tests/python/te/test_te_tensor.py](tests/python/te/test_te_tensor.py)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details of `relax.BlockBuilder`, binding emission, expression normalization, and Tensor Expression (TE) integration within TVM's Relax graph IR. The `BlockBuilder` provides the programmatic infrastructure for constructing Relax ASTs, managing lexical/dataflow scoping, normalizing bindings, and integrating low-level schedulable TIR computations via `emit_te` and `call_tir`.

---

## 1. `BlockBuilder` Architecture and Scope Management

The Relax `BlockBuilder` is implemented across a C++ core backend (`[src/relax/ir/block_builder.cc:62-184]()`, `[include/tvm/relax/block_builder.h]()`) and a Python developer-facing wrapper (`[python/tvm/relax/block_builder.py:38-153]()`). 

The C++ implementation splits responsibilities into two internal classes:
- **`BlockBuilderImpl`**: Manages global context (`IRModule`), scope stacks, variable definition tables, and block state with no normalization logic (`[src/relax/ir/block_builder.cc:62-184]()`).
- **`BlockBuilderImplWithNormalize`**: Subclasses `BlockBuilderImpl` to handle automatic type inference, struct info derivation, and variable normalization upon binding emission.

### Scope and Context Stack

The builder maintains two primary stacks during IR construction:
1. **Function Stack (`_func_stack`)**: Tracks active functions being constructed, their parameters, attributes, and collected binding blocks (`[python/tvm/relax/block_builder.py:38-60]()`).
2. **Block and Scope Stack (`block_stack_`, `scope_stack_`)**: Manages nested binding blocks (regular vs. dataflow) and lexical variable visibility (`[src/relax/ir/block_builder.cc:152-192]()`).

| Scope Class / Method | Role & Description |
| :--- | :--- |
| `rx.BlockBuilder` | Main entry object holding the target `IRModule` and building state (`[python/tvm/relax/block_builder.py:106-153]()`). |
| `FunctionScope` | Context manager that initializes parameters and finalizes function emission (`[python/tvm/relax/block_builder.py:38-60]()`). |
| `DataflowScope` | Context manager that opens a `DataflowBlock` where intermediate non-global bindings reside (`[python/tvm/relax/block_builder.py:64-80]()`). |
| `begin_scope()` / `end_scope()` | Manages lexical variables and shape parameters (`[src/relax/ir/block_builder.cc:162-176]()`). |

Title: BlockBuilder Scope Stack and Execution Flow
```mermaid
graph TD
    BB[BlockBuilder] --> FS["FunctionScope (with bb.function)"]
    FS --> BS["begin_scope(params)"]
    BS --> BB_Block["_begin_binding_block()"]
    BB_Block --> DF["DataflowScope (with bb.dataflow)"]
    DF --> Emit["bb.emit(...) / bb.emit_output(...)"]
    Emit --> EndDF["_end_block() -> DataflowBlock"]
    EndDF --> EmitOut["bb.emit_func_output(...)"]
    EmitOut --> Finalize["bb.finalize() -> IRModule"]
```
Sources: `[src/relax/ir/block_builder.cc:62-184](), [python/tvm/relax/block_builder.py:38-153]()`

---

## 2. Emitting Bindings and Expression Normalization

When expressions are constructed programmatically, they must be wrapped into bindings (`VarBinding`) inside a `BindingBlock` or `DataflowBlock`. The `emit()` method takes a Relax expression, normalizes it, assigns a unique variable name (`lv`, `lv1`, `gv`, etc.), and appends it to the active block (`[python/tvm/relax/block_builder.py:172-197]()`, `[tests/python/relax/test_blockbuilder_core.py:46-70]()`).

### Normalization Pipeline

Normalization enforces the following invariants:
1. **Struct Info Inference**: Every emitted expression is evaluated to compute its `StructInfo` (e.g., `TensorStructInfo`, `ShapeStructInfo`, `TupleStructInfo`).
2. **Variable Uniqueness**: All bound variables are registered in the current scope to prevent shadowing or duplicate bindings.
3. **Dataflow Restrictions**: Within a `DataflowBlock`, bindings can reference local variables (`lv`) freely, but global variables or function outputs crossing out of the block must be explicitly emitted using `emit_output()`.

| Operation | Target Block Type | Variable Prefix | Purpose |
| :--- | :--- | :--- | :--- |
| `bb.emit(expr)` | Any active block | `lv` (local variable) | Emits an intermediate computation. |
| `bb.emit_output(expr)` | `DataflowBlock` | `gv` or `lv` | Exposes a dataflow result outside the block. |
| `bb.emit_func_output(expr)` | Function body | N/A | Sets the return value of the `relax.Function`. |

Sources: `[python/tvm/relax/block_builder.py:172-197](), [tests/python/relax/test_blockbuilder_core.py:46-111]()`

---

## 3. Tensor Expression (TE) Integration and `emit_te`

To bridge high-level Relax operators with low-level Tensor Expression (TE) kernels, `BlockBuilder` provides `emit_te`. This utility allows users to write compute declarations using `tvm.te` and automatically lowers them into a destination-passing `relax.call_tir` invocation (`[python/tvm/relax/utils.py:137-192](), [python/tvm/te/operation.py:63-144]()`).

### Data Flow of `emit_te`

When `emit_te(te_func, *args, **kwargs)` is invoked:
1. **Argument Translation**: Relax expressions and symbolic shapes in `args` are translated into TE tensors and TIR variables via `gen_call_tir_inputs` (`[python/tvm/relax/utils.py:137-192]`).
2. **TE Computation**: The user-supplied `te_func` runs, producing one or more `te.Tensor` objects (`[python/tvm/te/operation.py:63-144]()`).
3. **TIR Function Generation**: TVM generates a schedulable TIR `tvm_tirx.tirx.Function` corresponding to the TE compute graph (`[python/tvm/relax/utils.py:137-192]()`).
4. **Module Registration**: The generated TIR function is added to the active `IRModule` using `BlockBuilder.add_func()`.
5. **Call Emission**: A `relax.call_tir` node referencing the new TIR `GlobalVar` is emitted into the active block (`[python/tvm/relax/op/base.py:124-142]()`).

Title: emit_te and TIR Lowering Pipeline
```mermaid
graph TD
    EmitTE["emit_te(te_add, x, y)"] --> GenInputs["gen_call_tir_inputs(x, y)"]
    GenInputs --> TECompute["te_add(tensor_x, tensor_y) -> te.Tensor"]
    TECompute --> CreateFunc["create_function(te_tensors) -> tirx.Function"]
    CreateFunc --> AddFunc["bb.add_func(tir_func, name_hint) -> GlobalVar"]
    AddFunc --> EmitCall["relax.call_tir(gvar, [x, y], ty_args=...)"]
    EmitCall --> FinalBlock["Emitted VarBinding in BindingBlock"]
```
Sources: `[python/tvm/relax/utils.py:137-192](), [python/tvm/te/operation.py:63-144](), [python/tvm/relax/op/base.py:124-142]()`

---

## 4. Programmatic IR Construction Workflow

Below is an end-to-end programmatic construction example demonstrating `BlockBuilder`, dataflow blocks, `emit`, and `emit_func_output` without relying on TVMScript (`[tests/python/relax/test_blockbuilder_core.py:87-111]()`).

```python
import tvm
from tvm import relax as rx
from tvm import te, topi
from tvm_tirx.script import tirx as T

def test_programmatic_construction():
    m = T.dynamic("m", "int64")
    n = T.dynamic("n", "int64")
    x = rx.Var("x", rx.TensorType([m, n], "float16"))
    y = rx.Var("y", rx.TensorType([n], "float16"))
    bb = rx.BlockBuilder()

    with bb.function("func", [x, y]):
        with bb.dataflow():
            lv0 = bb.emit(rx.op.add(x, y))
            lv1 = bb.emit(rx.op.multiply(lv0, y))
            gv0 = bb.emit_output(lv1)
        bb.emit_func_output(gv0)

    mod = bb.finalize()
```

Sources: `[tests/python/relax/test_blockbuilder_core.py:87-111]()`

---

# Page: Relax Analysis and Well-Formedness

# Relax Analysis and Well-Formedness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/relax/analysis.h](include/tvm/relax/analysis.h)
- [include/tvm/relax/binding_rewrite.h](include/tvm/relax/binding_rewrite.h)
- [python/tvm/relax/analysis/__init__.py](python/tvm/relax/analysis/__init__.py)
- [python/tvm/relax/analysis/analysis.py](python/tvm/relax/analysis/analysis.py)
- [python/tvm/relax/ir/instrument.py](python/tvm/relax/ir/instrument.py)
- [python/tvm/relax/training/setup_trainer.py](python/tvm/relax/training/setup_trainer.py)
- [src/relax/analysis/analysis.cc](src/relax/analysis/analysis.cc)
- [src/relax/analysis/tir_op_pattern_kind.cc](src/relax/analysis/tir_op_pattern_kind.cc)
- [src/relax/analysis/udchain.cc](src/relax/analysis/udchain.cc)
- [src/relax/analysis/well_formed.cc](src/relax/analysis/well_formed.cc)
- [src/relax/ir/binding_rewrite.cc](src/relax/ir/binding_rewrite.cc)
- [src/relax/transform/annotate_tir_op_pattern.cc](src/relax/transform/annotate_tir_op_pattern.cc)
- [src/relax/transform/fold_constant.cc](src/relax/transform/fold_constant.cc)
- [src/relax/transform/kill_after_last_use.cc](src/relax/transform/kill_after_last_use.cc)
- [src/relax/transform/lambda_lift.cc](src/relax/transform/lambda_lift.cc)
- [src/relax/transform/rewrite_dataflow_reshape.cc](src/relax/transform/rewrite_dataflow_reshape.cc)
- [src/runtime/extra/contrib/vllm/cache_kernels.cu](src/runtime/extra/contrib/vllm/cache_kernels.cu)
- [tests/python/relax/test_analysis.py](tests/python/relax/test_analysis.py)
- [tests/python/relax/test_analysis_well_formed.py](tests/python/relax/test_analysis_well_formed.py)
- [tests/python/relax/test_kill_after_last_use.py](tests/python/relax/test_kill_after_last_use.py)
- [tests/python/relax/test_transform_annotate_tir_op_pattern.py](tests/python/relax/test_transform_annotate_tir_op_pattern.py)
- [tests/python/relax/test_transform_fold_constant.py](tests/python/relax/test_transform_fold_constant.py)
- [tests/python/relax/test_transform_lambda_lift.py](tests/python/relax/test_transform_lambda_lift.py)
- [tests/python/relax/test_transform_legalize_ops_create_datatype.py](tests/python/relax/test_transform_legalize_ops_create_datatype.py)
- [tests/python/relax/test_transform_normalize_global_var.py](tests/python/relax/test_transform_normalize_global_var.py)
- [tests/python/relax/test_transform_operator_specific_normalization.py](tests/python/relax/test_transform_operator_specific_normalization.py)
- [tests/python/relax/test_transform_rewrite_dataflow_reshape.py](tests/python/relax/test_transform_rewrite_dataflow_reshape.py)

</details>



## Purpose and Scope

The Relax analysis infrastructure provides a suite of static analysis utilities and validation passes for the Relax graph intermediate representation (IR) and its associated TensorIR (TIR) blocks. This page documents the core analysis tools implemented in the codebase: structural well-formedness checking, use-def (UD) chain analysis, variable-to-value tracking, TIR operator pattern kind annotation, and structural equality utilities. These components ensure that Relax IR modules conform to Administrative Normal Form (ANF), respect scoping rules, and expose structural metadata required by optimization and code generation passes.

Sources: `src/relax/analysis/well_formed.cc` [src/relax/analysis/well_formed.cc:20-65](), `include/tvm/relax/analysis.h` [include/tvm/relax/analysis.h:20-35]()

---

## 1. Well-Formedness Checking (`check_well_formed`)

The well-formedness check validates that a Relax `IRModule` or `Function` adheres to all structural, typing, scoping, and Administrative Normal Form (ANF) invariants. It is implemented by the `WellFormedChecker` visitor class in `src/relax/analysis/well_formed.cc` [src/relax/analysis/well_formed.cc:94-118]().

### Core Validation Rules

The checker enforces a strict set of invariants, throwing an `ffi::Error` on the first violation with an attached error context pointing to the offending node:
1. **Type Population**: Every expression must have its `ty` field populated when `check_ty` is enabled (`src/relax/analysis/well_formed.cc:28-29`()).
2. **Global Variable Uniqueness & Resolution**: `GlobalVar` nodes must be defined before use and have unique names across the `IRModule` (`src/relax/analysis/well_formed.cc:30-31`()).
3. **Global Symbol Consistency**: When a function has both a `GlobalVar` and a `global_symbol` attribute, their names must match (`src/relax/analysis/well_formed.cc:32-33`()).
4. **Parameter Uniqueness**: Variables cannot be reused as parameters across different functions in the same `IRModule` (`src/relax/analysis/well_formed.cc:34`()).
5. **Lexical Scoping**: Variables (including those in type/shape positions) must be defined before use and defined exactly once (`src/relax/analysis/well_formed.cc:35-36`()).
6. **Dataflow Block Constraints**: `DataflowVar` definitions cannot occur outside a `DataflowBlock` (`src/relax/analysis/well_formed.cc:37`()), nor can `DataflowVar` instances be used outside their enclosing block or across normal binding blocks (`tests/python/relax/test_analysis_well_formed.py:97-116`()). Furthermore, `DataflowBlocks` cannot contain `IfExpr` nodes or impure operations (`src/relax/analysis/well_formed.cc:58-60`()).
7. **Administrative Normal Form (ANF)**: Complex expressions cannot be nested. Only leaf expressions (`Var`, `DataflowVar`, `GlobalVar`, `GenericConst`, `ShapeExpr`, `Op`, `Tuple`) may appear as arguments to calls, tuple fields, or conditional predicates (`src/relax/analysis/well_formed.cc:42-55`()).

```mermaid
graph TD
    sub5["IRModule/Function Input"] --> check["WellFormedChecker::Check"]
    check --> rule1["Type Field Verification"]
    check --> rule2["GlobalVar & Scope Verification"]
    check --> rule3["ANF Flattening Verification"]
    check --> rule4["Dataflow Purity Checks"]
    rule1 --> pass["Well-Formed (Returns Normal)"]
    rule2 --> pass
    rule3 --> pass
    rule4 --> pass
    rule3 -->|"Nesting Violation"| err["Throw ffi::Error"]
    rule4 -->|"Impure in Dataflow"| err
```
*Diagram 1: Well-Formedness checking data flow mapping high-level validation rules to the C++ verification visitor pipeline.*

Sources: `src/relax/analysis/well_formed.cc` [src/relax/analysis/well_formed.cc:20-118](), `tests/python/relax/test_analysis_well_formed.py` [tests/python/relax/test_analysis_well_formed.py:50-116]()

---

## 2. Use-Def Chains and Variable Usage Analysis

Use-def (UD) chain analysis tracks how variables are produced and consumed across expressions and dataflow blocks. It provides downstream analyses and transformation passes with downstream usage lists and bound expressions.

### Key Functions and Data Structures

- `UDChain::Collect(const Expr& expr)`: Traverses an expression to construct a `VarUsageInfo` structure containing bound values, downstream variable use-def maps, and module/block outputs (`src/relax/analysis/udchain.cc:44-56`()).
- `FunctionUseDef(const Expr& fn)`: Extracts downstream usage mappings and function outputs for a Relax function (`src/relax/analysis/udchain.cc:115-118`()).
- `DataflowBlockUseDef(const DataflowBlock& dfb)`: Computes the use-def mapping restricted to a single dataflow block (`src/relax/analysis/udchain.cc:120-123`()).
- `GetUsedVars(const Expr& expr)`: Collects all variable references within an expression, omitting dependent types if requested (`src/relax/analysis/udchain.cc:141-150`()).

| Analysis Function | Return Type | Description |
| :--- | :--- | :--- |
| `udchain(dfb)` | `Dict[Var, List[Var]]` | Maps each variable to the list of subsequent variable bindings consuming it (`tests/python/relax/test_analysis.py:46-65`()). |
| `used_vars(expr)` | `Set[Var]` | Returns all variables referenced within an expression (`tests/python/relax/test_analysis.py:76-86`()). |
| `remove_all_unused` | `Function` | Eliminates bindings whose variables are never used and lack side effects (`tests/python/relax/test_analysis.py:88-118`()). |

Sources: `include/tvm/relax/analysis.h` [include/tvm/relax/analysis.h:20-35](), `src/relax/analysis/udchain.cc` [src/relax/analysis/udchain.cc:42-150](), `tests/python/relax/test_analysis.py` [tests/python/relax/test_analysis.py:46-65]()

---

## 3. Variable-to-Value Mapping (`var2value`)

The mapping between Relax variables and their defining expressions is maintained during traversal via binding collection passes. 

- **`bound_values` Map**: Within `UDChain`, every `VarBinding` populates the `bound_values` dictionary mapping the bound `Var` to its right-hand-side `Expr` (`src/relax/analysis/udchain.cc:67-70`()).
- **`name_to_binding`**: Exposes Python-side mapping utilities to look up binding declarations by name within a scope (`tests/python/relax/test_analysis.py:26-36`()).

Sources: `src/relax/analysis/udchain.cc` [src/relax/analysis/udchain.cc:67-76](), `python/tvm/relax/analysis/analysis.py` [python/tvm/relax/analysis/analysis.py:20-36]()

---

## 4. TIR Op Pattern Kind Annotation

During operator fusion and scheduling lowerings, Relax analyzes S-TIR blocks to classify their computation patterns (`OpPatternKind`). The `PatternKindAnalyzer` visitor inspects tensor loads, tensor stores, block iterators, and loop bodies in `src/relax/analysis/tir_op_pattern_kind.cc` [src/relax/analysis/tir_op_pattern_kind.cc:42-169]().

### Pattern Classification Categories

| Pattern Kind | Enum Symbol | Description |
| :--- | :--- | :--- |
| **Injective** | `kInjective` | 1-to-1 element mapping where output indices map directly to input indices (e.g., `reshape`, `cast`) (`src/relax/analysis/tir_op_pattern_kind.cc:115-116`()). |
| **Elementwise** | `kElemWise` | Identical index access across all inputs and outputs (`src/relax/analysis/tir_op_pattern_kind.cc:110-111`()). |
| **Broadcast** | `kBroadcast` | Operations expanding dimensions without altering core coordinate mappings (`src/relax/analysis/tir_op_pattern_kind.cc:113-114`()). |
| **Commutative Reduction** | `kCommReduce` | Reduction loops over reduction axes (e.g., `sum`, `max`) (`src/relax/analysis/tir_op_pattern_kind.cc:139-164`()). |
| **Output-Fusable** | `kOutEWiseFusable` | Fusable patterns combining reductions with elementwise tails (e.g., `matmul`, `softmax` via reduction + injective) (`src/relax/analysis/tir_op_pattern_kind.cc:130-134`()). |
| **Opaque** | `kOpaque` | Complex or arbitrary memory access patterns that cannot be fused automatically (`src/relax/analysis/tir_op_pattern_kind.cc:66-68`()). |

```mermaid
graph TD
    sub6["tirx::Function Input"] --> analyzer["PatternKindAnalyzer"]
    analyzer --> visitBlock["Visit_(const s_tir::SBlockObj*)"]
    visitBlock --> checkStore["Inspect TensorStore / Reads / Writes"]
    checkStore --> checkIndex["Analyze Load/Store Index Patterns"]
    checkIndex -->|"Elemwise / Injective"| setInjective["Classify kElemWise / kInjective"]
    checkIndex -->|"Reduction Axes"| checkReduce["Check CommReduce & FMA"]
    checkReduce -->|"FMA / Matmul"| setFusable["Classify kOutEWiseFusable"]
    checkReduce -->|"Pure Reduce"| setReduce["Classify kCommReduce"]
    checkIndex -->|"Complex / Multiple Stores"| setOpaque["Classify kOpaque"]
```
*Diagram 2: TIR operator pattern kind annotation pipeline mapping S-TIR function structures to compiler-recognized optimization patterns.*

Sources: `src/relax/analysis/tir_op_pattern_kind.cc` [src/relax/analysis/tir_op_pattern_kind.cc:42-169]()

---

## 5. Structural Equality and Type Analysis

Relax leverages TVM's core infrastructure for structural comparison and type derivation:
- **Structural Equality (`ffi::StructuralEqual`)**: Compares IR nodes recursively, ignoring cosmetic naming differences while enforcing identical AST structure. Used extensively in test verification (`tests/python/relax/test_analysis.py:117`()).
- **Shape Expression Analysis (`CanProveShapeEqual`)**: Utilizes symbolic analyzers (`sym::Analyzer`) to evaluate whether two symbolic shape expressions or arrays are equivalent under current scope constraints (`include/tvm/relax/analysis.h:58-72`()).
- **Type Erase (`EraseToWellDefined`)**: Erases type dependencies on variables not defined in a target scope, preventing scoping violations when returning types across function or block boundaries (`include/tvm/relax/analysis.h:114-162`()).

Sources: `include/tvm/relax/analysis.h` [include/tvm/relax/analysis.h:58-162](), `tests/python/relax/test_analysis.py` [tests/python/relax/test_analysis.py:117]()

---

# Page: S-TIR — Schedulable TensorIR

# S-TIR — Schedulable TensorIR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/s_tir/stmt.h](include/tvm/s_tir/stmt.h)
- [include/tvm/s_tir/transform.h](include/tvm/s_tir/transform.h)
- [python/tvm/s_tir/__init__.py](python/tvm/s_tir/__init__.py)
- [python/tvm/s_tir/backend/adreno/pipeline.py](python/tvm/s_tir/backend/adreno/pipeline.py)
- [python/tvm/s_tir/pipeline.py](python/tvm/s_tir/pipeline.py)
- [python/tvm/s_tir/transform/transform.py](python/tvm/s_tir/transform/transform.py)
- [src/s_tir/schedule/primitive/blockize_tensorize.cc](src/s_tir/schedule/primitive/blockize_tensorize.cc)
- [src/s_tir/schedule/primitive/cache_read_write.cc](src/s_tir/schedule/primitive/cache_read_write.cc)
- [src/s_tir/schedule/primitive/compute_at.cc](src/s_tir/schedule/primitive/compute_at.cc)
- [src/s_tir/schedule/primitive/compute_inline.cc](src/s_tir/schedule/primitive/compute_inline.cc)
- [src/s_tir/schedule/primitive/decompose_padding.cc](src/s_tir/schedule/primitive/decompose_padding.cc)
- [src/s_tir/schedule/primitive/layout_transformation.cc](src/s_tir/schedule/primitive/layout_transformation.cc)
- [src/s_tir/schedule/primitive/loop_transformation.cc](src/s_tir/schedule/primitive/loop_transformation.cc)
- [src/s_tir/schedule/primitive/reduction.cc](src/s_tir/schedule/primitive/reduction.cc)
- [src/s_tir/schedule/primitive/rolling_buffer.cc](src/s_tir/schedule/primitive/rolling_buffer.cc)
- [src/s_tir/schedule/transform.cc](src/s_tir/schedule/transform.cc)
- [src/s_tir/schedule/transform.h](src/s_tir/schedule/transform.h)
- [src/s_tir/transform/memhammer_tensorcore_rewrite.cc](src/s_tir/transform/memhammer_tensorcore_rewrite.cc)
- [tests/python/relax/script/test_relax_script_dynamic_shape.py](tests/python/relax/script/test_relax_script_dynamic_shape.py)
- [tests/python/relax/script/test_relax_script_error_handling.py](tests/python/relax/script/test_relax_script_error_handling.py)
- [tests/python/relax/test_transform_error_enrichment.py](tests/python/relax/test_transform_error_enrichment.py)
- [tests/python/s_tir/analysis/test_s_tir_analysis_verify_block_scope.py](tests/python/s_tir/analysis/test_s_tir_analysis_verify_block_scope.py)
- [tests/python/s_tir/schedule/test_tir_schedule_cache_read_write.py](tests/python/s_tir/schedule/test_tir_schedule_cache_read_write.py)
- [tests/python/s_tir/schedule/test_tir_schedule_reduction.py](tests/python/s_tir/schedule/test_tir_schedule_reduction.py)
- [tests/python/s_tir/schedule/test_tir_schedule_rfactor.py](tests/python/s_tir/schedule/test_tir_schedule_rfactor.py)
- [tests/python/s_tir/transform/test_s_tir_transform_inject_software_pipeline.py](tests/python/s_tir/transform/test_s_tir_transform_inject_software_pipeline.py)
- [tests/python/s_tir/transform/test_s_tir_transform_loop_partition.py](tests/python/s_tir/transform/test_s_tir_transform_loop_partition.py)
- [tests/python/s_tir/transform/test_s_tir_transform_memhammer_lower_auto_copy.py](tests/python/s_tir/transform/test_s_tir_transform_memhammer_lower_auto_copy.py)
- [tests/python/s_tir/transform/test_s_tir_transform_mma_tensor_layout.py](tests/python/s_tir/transform/test_s_tir_transform_mma_tensor_layout.py)
- [tests/python/s_tir/transform/test_s_tir_transform_thread_sync.py](tests/python/s_tir/transform/test_s_tir_transform_thread_sync.py)

</details>



S-TIR (Schedulable TensorIR) is TVM's block-based schedulable intermediate representation layer (`tvm.s_tir`). It extends the base, imperative loop-level TIR (`tvm-tirx`) with structured computation blocks (`SBlock`), explicit data access regions (`reads`, `writes`), and high-level scheduling primitives [include/tvm/s_tir/stmt.h:20-35](). S-TIR bridges high-level operator specifications from Relax and low-level hardware target generation by enabling sophisticated loop transformations, memory caching, thread binding, and auto-scheduling via MetaSchedule before lowering into raw TIR statements [python/tvm/s_tir/pipeline.py:19-62]().

---

## 1. Core S-TIR Data Structures

S-TIR represents tensor computations as hierarchical blocks rather than flat statement sequences. The fundamental unit of scheduling and computation is the `SBlock`, which encapsulates iteration variables, data region footprints, local allocations, and update semantics [include/tvm/s_tir/stmt.h:92-111]().

```mermaid
graph TB
    subgraph "S-TIR Node Space"
        SBlockObj["SBlockObj<br/>tvm::s_tir::SBlockObj"]
        SBlockRealizeObj["SBlockRealizeObj<br/>tvm::s_tir::SBlockRealizeObj"]
        MatchTensorRegionObj["MatchTensorRegionObj<br/>tvm::s_tir::MatchTensorRegionObj"]
        TensorRegion["TensorRegion<br/>tvm_tirx::TensorRegion"]
        IterVar["IterVar<br/>tvm::s_tir::IterVar"]
    end
    
    SBlockObj --> |"iter_vars"| IterVar
    SBlockObj --> |"reads/writes"| TensorRegion
    SBlockObj --> |"match_tensors"| MatchTensorRegionObj
    SBlockRealizeObj --> |"block"| SBlockObj
    MatchTensorRegionObj --> |"source"| TensorRegion

    style SBlockObj fill:#f9f9f9
    style SBlockRealizeObj fill:#f9f9f9
```
Sources: [include/tvm/s_tir/stmt.h:50-142]()

### SBlock and SBlockRealize Components

| Component | Type | Description |
|-----------|------|-------------|
| `iter_vars` | `Array<IterVar>` | Iteration domain variables parameterized by type (`kDataPar`, `kCommReduce`, etc.) [include/tvm/s_tir/stmt.h:118-119]() |
| `reads` / `writes` | `Array<TensorRegion>` | Explicit tensor regions accessed by the block, defining dependencies [include/tvm/s_tir/stmt.h:120-123]() |
| `alloc_tensors` | `Array<TensorVar>` | Tensors allocated locally within the scope of the block [include/tvm/s_tir/stmt.h:126-127]() |
| `match_tensors` | `Array<MatchTensorRegion>` | Slices or layout remappings binding external tensors to local views [include/tvm/s_tir/stmt.h:50-71](), [include/tvm/s_tir/stmt.h:128-129]() |
| `init` | `Optional<SeqStmt>` | Optional initialization statement executed during the first iteration of a reduction [include/tvm/s_tir/stmt.h:133-139]() |

Sources: [include/tvm/s_tir/stmt.h:112-142]()

---

## 2. Relationship between S-TIR and Core TIR (`tvm-tirx`)

S-TIR is decoupled from core TIR via namespace partitioning and dialect management. While `tvm-tirx` handles target-independent scalar/vector loops, expressions, and memory intrinsics, `tvm.s_tir` manages the block scopes required for scheduling [python/tvm/s_tir/pipeline.py:124-135](). During compilation, the pipeline partitions functions by namespace, lowering S-TIR constructs into opaque blocks and raw hardware primitives before final codegen [python/tvm/s_tir/pipeline.py:141-170]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        Pipeline["S-TIR Pipeline Entry"]
        DialectPartition["Dialect Partitioning"]
        LowerOpaque["Opaque Block Lowering"]
    end

    subgraph "Code Entity Space"
        DefaultPipeline["default_s_tir_pipeline<br/>python/tvm/s_tir/pipeline.py"]
        PartitionFn["_partition_dialects<br/>python/tvm/s_tir/pipeline.py"]
        LowerSFunc["_lower_s_tir<br/>python/tvm/s_tir/pipeline.py"]
        LowerTail["_lower_s_tir_tail<br/>python/tvm/s_tir/pipeline.py"]
        TIRXPipeline["tirx_pipeline<br/>tvm_tirx::tirx::compilation_pipeline"]
    end

    Pipeline --> DefaultPipeline
    DefaultPipeline --> PartitionFn
    PartitionFn --> LowerSFunc
    LowerSFunc --> LowerTail
    LowerTail --> TIRXPipeline

    style DefaultPipeline fill:#f9f9f9
    style PartitionFn fill:#f9f9f9
    style LowerSFunc fill:#f9f9f9
```
Sources: [python/tvm/s_tir/pipeline.py:31-62](), [python/tvm/s_tir/pipeline.py:124-170]()

---

## 3. S-TIR Transformation Passes

S-TIR defines specialized lowering and optimization passes that operate on `SBlock` structures before removing block annotations via `LowerOpaqueBlock` [include/tvm/s_tir/transform.h:46-166]().

### Key Transformation Passes

| Pass Name | Description |
|-----------|-------------|
| `CanonicalizeLoop` | Normalizes all loop structures to start from zero with trivial steps [include/tvm/s_tir/transform.h:53-57]() |
| `PlanAndUpdateTensorAllocationLocation` | Locates tensor allocations at the Lowest Common Ancestor (LCA) of their access sites [include/tvm/s_tir/transform.h:70-78]() |
| `CompactTensorAllocation` | Narrows tensor shapes based on actual accessed regions within the block [include/tvm/s_tir/transform.h:97-132]() |
| `InjectSoftwarePipeline` | Transforms annotated loops into pipelined stages to overlap producers and consumers [include/tvm/s_tir/transform.h:170-184]() |
| `LowerOpaqueBlock` | Removes block structures, converting schedulable TIR into non-schedulable raw TIR [include/tvm/s_tir/transform.h:152-157]() |

Sources: [include/tvm/s_tir/transform.h:46-194](), [python/tvm/s_tir/transform/transform.py:27-228]()

---

## 4. Schedule Primitives and Verification

S-TIR maintains internal schedule state via `ScheduleState` to execute structural modifications such as tiling, reordering, caching (`cache_read`, `cache_write`), and compute inlining [src/s_tir/schedule/primitive/compute_inline.cc:98-128](), [src/s_tir/schedule/primitive/cache_read_write.cc:79-100](). Analysis routines verify well-formedness, ensuring that all tensor loads/stores within blocks reference valid declarations and respect loop scoping rules [tests/python/s_tir/analysis/test_s_tir_analysis_verify_block_scope.py:121-160]().

Sources: [src/s_tir/schedule/primitive/compute_inline.cc:43-128](), [src/s_tir/schedule/primitive/cache_read_write.cc:79-112]()

---

# Page: TVMScript

# TVMScript

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/arch/tvmscript.rst](docs/arch/tvmscript.rst)
- [docs/reference/api/python/script/ir_builder.rst](docs/reference/api/python/script/ir_builder.rst)
- [docs/reference/api/python/script/parser.rst](docs/reference/api/python/script/parser.rst)
- [docs/reference/api/python/script/script.rst](docs/reference/api/python/script/script.rst)
- [python/tvm/relax/script/__init__.py](python/tvm/relax/script/__init__.py)
- [python/tvm/relax/script/ir_builder/ir.py](python/tvm/relax/script/ir_builder/ir.py)
- [src/relax/script/printer/binding.cc](src/relax/script/printer/binding.cc)
- [src/relax/script/printer/dependent_type.cc](src/relax/script/printer/dependent_type.cc)
- [src/relax/script/printer/distributed.cc](src/relax/script/printer/distributed.cc)
- [src/relax/script/printer/expr.cc](src/relax/script/printer/expr.cc)
- [src/relax/script/printer/function.cc](src/relax/script/printer/function.cc)
- [src/relax/script/printer/global_info.cc](src/relax/script/printer/global_info.cc)
- [src/relax/script/printer/utils.h](src/relax/script/printer/utils.h)
- [src/s_tir/script/printer/expr.cc](src/s_tir/script/printer/expr.cc)
- [tests/python/s_tir/analysis/test_sblock_access_region.py](tests/python/s_tir/analysis/test_sblock_access_region.py)
- [tests/python/s_tir/schedule/test_tir_schedule_transform_layout.py](tests/python/s_tir/schedule/test_tir_schedule_transform_layout.py)
- [tests/python/s_tir/script/test_s_tir_script_basic_usage.py](tests/python/s_tir/script/test_s_tir_script_basic_usage.py)
- [tests/python/s_tir/script/test_s_tir_script_blocks.py](tests/python/s_tir/script/test_s_tir_script_blocks.py)
- [tests/python/s_tir/script/test_s_tir_script_dynamic_shape.py](tests/python/s_tir/script/test_s_tir_script_dynamic_shape.py)
- [tests/python/s_tir/script/test_s_tir_script_error_handling.py](tests/python/s_tir/script/test_s_tir_script_error_handling.py)
- [tests/python/s_tir/script/test_s_tir_script_ir_builder.py](tests/python/s_tir/script/test_s_tir_script_ir_builder.py)
- [tests/python/s_tir/script/test_s_tir_script_meta_programming.py](tests/python/s_tir/script/test_s_tir_script_meta_programming.py)
- [tests/python/s_tir/script/test_s_tir_script_namespace.py](tests/python/s_tir/script/test_s_tir_script_namespace.py)
- [tests/python/s_tir/script/test_s_tir_script_printer.py](tests/python/s_tir/script/test_s_tir_script_printer.py)
- [tests/python/s_tir/script/test_script_constructor_contracts.py](tests/python/s_tir/script/test_script_constructor_contracts.py)
- [tests/python/s_tir/test_s_tir_renew_defs.py](tests/python/s_tir/test_s_tir_renew_defs.py)
- [tests/python/s_tir/transform/test_s_tir_transform_inject_ptx_async_copy.py](tests/python/s_tir/transform/test_s_tir_transform_inject_ptx_async_copy.py)
- [tests/python/s_tir/transform/test_s_tir_transform_lower_thread_binding.py](tests/python/s_tir/transform/test_s_tir_transform_lower_thread_binding.py)

</details>



## Purpose and Scope

TVMScript is TVM's Python-embedded domain-specific language (DSL) that allows expressing TVM intermediate representations—specifically **Relax IR**, schedulable tensor programs (**S-TIR**), and the next-generation kernel DSL (**TIRx**, `apache-tvm-tirx`)—as executable Python code [docs/arch/tvmscript.rst:20-26](). It provides a human-readable and writable syntax for defining low-level hardware kernels, scheduling primitives, and high-level computational graphs using Python syntax with decorators and context managers.

TVMScript works via two primary directions: **Parsing** (converting Python source code via AST manipulation and IRBuilders into TVM IR) and **Printing** (translating TVM IR back into valid, parseable Python text) [docs/arch/tvmscript.rst:23-25]().

---

## Core Architecture: Parser and IRBuilder

The TVMScript parser system accepts Python functions, classes, and source strings through public decorators, `tvm.script.parse`, and `tvm.script.from_source` [docs/arch/tvmscript.rst:37-41]().

### The Parser and IRBuilder Framework

```mermaid
graph TD
    subgraph "Python AST Space"
        PySource["Python Source Code [docs/arch/tvmscript.rst:37]"]
        AST["Python AST [docs/arch/tvmscript.rst:87]"]
        Transpiler["Syntax Transpiler [docs/arch/tvmscript.rst:30]"]
    end

    subgraph "Parser & Protocol Registry [python/tvm/relax/script/ir_builder/ir.py]"
        ProtocolRegistry["protocol_registry [docs/arch/tvmscript.rst:101]"]
        NamespaceResolver["Namespace Aliases (R, T, Ts, I) [docs/arch/tvmscript.rst:101-105]"]
    end

    subgraph "IRBuilder & Frames [tests/python/s_tir/script/test_s_tir_script_ir_builder.py]"
        IRBuilder["IRBuilder [tests/python/s_tir/script/test_s_tir_script_printer.py:30]"]
        FrameStack["Frame Stack & Scoping"]
    end

    PySource --> AST
    AST --> Transpiler
    Transpiler --> ProtocolRegistry
    ProtocolRegistry --> NamespaceResolver
    NamespaceResolver --> IRBuilder
    IRBuilder --> FrameStack
```

*Sources: [docs/arch/tvmscript.rst:23-114](), [python/tvm/relax/script/ir_builder/ir.py:1-67]()*

**Key Architectural Details:**
- **Source Capture**: The frontend acquires source code and location data, captures definition globals and closure bindings, and composes the generated callable with that environment [docs/arch/tvmscript.rst:38-41]().
- **Protocol Registry**: `tvm.script.parser.protocol_registry` records syntax policies under registered canonical namespace paths rooted at `tirx`, `relax`, `ir`, and `s_tir` [docs/arch/tvmscript.rst:100-105]().
- **GeneratedBuilder**: Records connect generated body helpers to original functions and identify bindings preserved during recomposition [docs/arch/tvmscript.rst:55-60]().

---

## TVMScript Printer and Round-Trip Support

The TVMScript printer transforms C++ IR objects (such as `relax::FunctionObj`, `relax::ShapeTypeObj`, `relax::TensorTypeObj`) back into readable TVMScript code using doc translation and registration blocks.

### Printer Architecture

```mermaid
graph LR
    subgraph "Code Entity Space [src/relax/script/printer]"
        RelaxFunc["relax::FunctionObj [src/relax/script/printer/function.cc:43]"]
        ShapeType["relax::ShapeTypeObj [src/relax/script/printer/dependent_type.cc:38]"]
        TensorType["relax::TensorTypeObj [src/relax/script/printer/dependent_type.cc:57]"]
        GenericConst["GenericConstObj [src/relax/script/printer/expr.cc:45]"]
    end

    subgraph "Doc Translator"
        DocTranslator["DocTranslatorObj [src/relax/script/printer/dependent_type.cc:35]"]
        TypeAttr["TypeAttrDef & FDocTranslate [src/relax/script/printer/dependent_type.cc:48-52]"]
    end

    subgraph "Output Representation"
        ExprDoc["ExprDoc / StmtDoc"]
        PythonText["Python Script String"]
    end

    RelaxFunc --> DocTranslator
    ShapeType --> TypeAttr
    TensorType --> TypeAttr
    GenericConst --> TypeAttr
    TypeAttr --> DocTranslator
    DocTranslator --> ExprDoc
    ExprDoc --> PythonText
```

*Sources: [src/relax/script/printer/dependent_type.cc:35-130](), [src/relax/script/printer/expr.cc:40-110](), [src/relax/script/printer/function.cc:40-152]()*

---

## Dialect Support: Relax, S-TIR, and TIRx

TVMScript supports multiple independent dialects and namespaces:
- **Relax (`R`)**: High-level graph operators, `relax.Function`, `relax.BlockBuilder`, and struct info annotations [src/relax/script/printer/function.cc:84-125]().
- **S-TIR (`Ts`)**: Schedulable TensorIR blocks (`Ts.sblock`), index remapping (`Ts.axis.remap`), and tensor region matching (`Ts.match_tensor`) [tests/python/s_tir/script/test_s_tir_script_printer.py:38-166]().
- **TIRx (`T`)**: Low-level kernel primitives, loop unrolling/vectorization, thread launching, and tensor types (`T.Tensor`, `T.serial`) [tests/python/s_tir/script/test_s_tir_script_namespace.py:35-60]().

*Sources: [tests/python/s_tir/script/test_s_tir_script_printer.py:38-166](), [tests/python/s_tir/script/test_s_tir_script_namespace.py:35-95](), [src/relax/script/printer/function.cc:40-152]()*

---

## Advanced Features: Macros, Symbolic Shapes, and Metadata

- **Symbolic Shapes**: Managed via `I.dynamic()` or `T.dynamic()`, defaulting to `int32` unless explicitly annotated as `int64` for Relax compatibility [docs/arch/tvmscript.rst:66-74]().
- **Well-Formed Checking**: Controlled via function decorator parameters like `check_well_formed=False` or explicit module verification using `analysis.check_well_formed(module)` [docs/arch/tvmscript.rst:93-99]().
- **Definition Renewal**: Utilities such as `tvm_tirx.tirx.renew_def` allow deep copying and renaming of IR functions, blocks, and tensor allocations while maintaining structural equality [tests/python/s_tir/test_s_tir_renew_defs.py:29-70]().

*Sources: [docs/arch/tvmscript.rst:66-114](), [tests/python/s_tir/test_s_tir_renew_defs.py:29-115]()*

---

# Page: TIRx — Next-Generation Kernel DSL

# 2.4 TIRx — Next-Generation Kernel DSL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how_to/tutorials/bring_your_own_codegen.py](docs/how_to/tutorials/bring_your_own_codegen.py)
- [docs/install/docker.rst](docs/install/docker.rst)
- [docs/install/index.rst](docs/install/index.rst)
- [docs/install/pypi.rst](docs/install/pypi.rst)
- [docs/tirx/api/layout.rst](docs/tirx/api/layout.rst)
- [docs/tirx/api/tile_dispatch.rst](docs/tirx/api/tile_dispatch.rst)
- [docs/tirx/arch/lowering_pipeline.rst](docs/tirx/arch/lowering_pipeline.rst)
- [docs/tirx/arch/tile_dispatch.rst](docs/tirx/arch/tile_dispatch.rst)
- [docs/tirx/install.rst](docs/tirx/install.rst)
- [docs/tirx/native_basics/cuda/functions.rst](docs/tirx/native_basics/cuda/functions.rst)
- [docs/tirx/native_basics/cuda/tensors.rst](docs/tirx/native_basics/cuda/tensors.rst)
- [python/tvm/relax/backend/contrib/example_npu/README.md](python/tvm/relax/backend/contrib/example_npu/README.md)
- [src/runtime/extra/contrib/example_npu/example_npu_runtime.cc](src/runtime/extra/contrib/example_npu/example_npu_runtime.cc)

</details>



## Purpose and Scope

The TIRx subsystem (`apache-tvm-tirx` / `tvm.tirx`) is the hardware-native Domain-Specific Language (DSL) and compiler framework in Apache TVM specialized for expressing, optimizing, and lowering machine learning kernels targeting modern GPUs (such as NVIDIA Hopper and Blackwell) and AI accelerators [docs/tirx/install.rst:23-35](). TIRx provides fine-grained control over low-level hardware constructs, explicit thread binding, memory hierarchy management, and tile-based operations via a Python-embedded and C++ reflected IR.

---

## 1. Overview and Installation

TIRx is distributed across two primary packages: the TIRx compiler framework (`tvm.tirx` inside Apache TVM) and an optional standalone kernel library (`tirx-kernels`) [docs/tirx/install.rst:23-28]().

### Installation Architecture

- **Python Core:** Install via PyPI or source [docs/tirx/install.rst:40-44]():
  ```bash
  pip install apache-tvm apache-tvm-tirx apache-tvm-ffi
  ```
- **CMake Source Build:** Built independently or as part of TVM using CMake 3.26+ with target options prefixed by `TVM_TIRX_USE_` (e.g., `TVM_TIRX_USE_CUDA=ON`, `TVM_TIRX_USE_LLVM=ON`) [docs/tirx/install.rst:95-108]().

Sources: [docs/tirx/install.rst:23-115]()

---

## 2. Kernel Authoring and Tensor Abstractions

TIRx kernels are authored as Python functions decorated with `@Tx.function` or `@Tx.jit` for compile-time parameterization [docs/tirx/native_basics/cuda/functions.rst:18-24]().

### Tensor Parameters and Memory Scopes

Tensor declarations use `Tx.Tensor` to specify shape, dtype, strides, offsets, layout, and storage scope [docs/tirx/native_basics/cuda/tensors.rst:18-23](). 

- **Allocation Helpers:**
  - `Tx.alloc_tensor(...)`: Allocates new storage in a specified scope (e.g., `Tx.alloc_shared`, `Tx.alloc_local`) [docs/tirx/native_basics/cuda/tensors.rst:33-35]().
  - `Tx.decl_tensor(...)`: Declares a view over an existing pointer without allocating storage [docs/tirx/native_basics/cuda/tensors.rst:36-38]().
  - `Tx.cuda.decl_tmem(...)`: Declares a tensor over Blackwell tensor memory (TMEM) [docs/tirx/native_basics/cuda/tensors.rst:39-41]().

- **Memory Scopes:**
  - `\"global\"`: Device global memory [docs/tirx/native_basics/cuda/tensors.rst:74-76]()
  - `\"shared\"`: Static shared memory (`__shared__`) [docs/tirx/native_basics/cuda/tensors.rst:77-79]()
  - `\"shared.dyn\"`: Dynamic shared memory pool [docs/tirx/native_basics/cuda/tensors.rst:80-82]()
  - `\"local\"`: Per-thread register storage [docs/tirx/native_basics/cuda/tensors.rst:83-85]()
  - `\"tmem\"`: Blackwell tensor memory [docs/tirx/native_basics/cuda/tensors.rst:86-88]()

### Symbolic Shapes
Dynamic dimensions are declared using free symbolic extents via `Tx.int32()`, whose concrete runtime values are automatically inferred from passed tensor arguments [docs/tirx/native_basics/cuda/functions.rst:87-92]().

Sources: [docs/tirx/native_basics/cuda/functions.rst:18-112](), [docs/tirx/native_basics/cuda/tensors.rst:18-105]()

---

## 3. Tile Primitives and Instruction Dispatch

Backend tensor operations are represented as `tvm.ir.Call` nodes carrying backend-specific dispatch contracts [docs/tirx/arch/tile_dispatch.rst:21-25]().

### Tile Dispatch Architecture

The following diagram maps the structural components responsible for lowering hardware-native tile instructions from the natural language and Python authoring space down to C++ dispatch and code generation entities.

**Tile Dispatch and Instruction Lowering Flow**
```mermaid
flowchart TB
  subgraph "Python Authoring Space"
    Tx_Function["@Tx.function"]
    TensorCall["TensorCall view"]
  end

  subgraph "C++ Dispatch & Reflection Space"
    FTileOpDispatch["FTileOpDispatch attribute"]
    DispatchContext["tile::DispatchContext"]
    ThreadScope["tirx::ThreadScope"]
  end

  subgraph "Backend Lowering & Codegen"
    InstructionLowerer["Instruction Lowerer"]
    CodeGenCUDA["CodeGenCUDA"]
  end

  Tx_Function --> TensorCall
  TensorCall --> FTileOpDispatch
  FTileOpDispatch --> DispatchContext
  DispatchContext --> ThreadScope
  ThreadScope --> InstructionLowerer
  InstructionLowerer --> CodeGenCUDA
```
Sources: [docs/tirx/arch/tile_dispatch.rst:21-48](), [docs/tirx/api/tile_dispatch.rst:34-48]()

### Instruction Registration and Dispatch Mechanics
- **`FTileOpDispatch`**: Registered as an operation attribute (`(tvm.ir.Call, DispatchContext) -> tvm.ir.Stmt`) that identifies tile ops and invokes the instruction's registered lowerer [docs/tirx/arch/tile_dispatch.rst:44-51](), [docs/tirx/api/tile_dispatch.rst:39-42]().
- **`DispatchContext`**: Manages allocation callbacks, initialization, and scope resolution [docs/tirx/arch/tile_dispatch.rst:34-48]().
- **`ThreadScope`**: Backend-qualified enum tags (e.g., `"warp"`, `"thread"`) defining execution hierarchies [docs/tirx/arch/tile_dispatch.rst:31-33](), [docs/tirx/api/tile_dispatch.rst:64-70]().

Sources: [docs/tirx/arch/tile_dispatch.rst:21-70](), [docs/tirx/api/tile_dispatch.rst:18-71]()

---

## 4. Lowering Pipeline and Host-Device Splitting

`tvm.compile(mod, target, tir_pipeline="tirx")` routes modules through an ordered sequence of transformation passes defined in `python/tvm/tirx/compilation_pipeline.py` [docs/tirx/arch/lowering_pipeline.rst:21-27]().

### Compilation Pipeline Flow

The following diagram illustrates the transformation phases of the TIRx pipeline, separating host and device execution paths and invoking lowering passes.

**TIRx Lowering Pipeline Architecture**
```mermaid
flowchart TB
  subgraph "Input TIRx Module"
    AuthoredTIRx["Authored TIRx Module"]
  end

  subgraph "Core Dispatch & Layout Passes"
    TileDispatch["TileDispatch"]
    LowerTensorLayouts["LowerTensorLayouts"]
  end

  subgraph "Optimization & Legalization Passes"
    StmtSimplify["StmtSimplify / CSE"]
    FlattenTensor["FlattenTensor"]
    VectorizeLoop["VectorizeLoop / UnrollLoop"]
  end

  subgraph "Host-Device Splitting"
    SplitHostDevice["SplitHostDevice"]
    MakePackedAPI["MakePackedAPI"]
  end

  subgraph "Code Generation Backends"
    CUDA_CodeGen["CUDA Code Generator"]
    LLVM_CodeGen["LLVM Host Code Generator"]
  end

  AuthoredTIRx --> TileDispatch
  TileDispatch --> LowerTensorLayouts
  LowerTensorLayouts --> StmtSimplify
  StmtSimplify --> FlattenTensor
  FlattenTensor --> VectorizeLoop
  VectorizeLoop --> SplitHostDevice
  SplitHostDevice --> MakePackedAPI
  MakePackedAPI --> CUDA_CodeGen
  MakePackedAPI --> LLVM_CodeGen
```
Sources: [docs/tirx/arch/lowering_pipeline.rst:21-119]()

### Lowering Pass Order

1. **`TileDispatch` & `LowerTensorLayouts`**: Replaces tile operations with instruction lowerers and resolves `TileLayout`-typed tensors into explicit physical address arithmetic (`addr = data + layout.apply(coord)["m"]`) [docs/tirx/arch/lowering_pipeline.rst:64-67](), [docs/tirx/arch/lowering_pipeline.rst:136-145]().
2. **Arithmetic & Simplification**: `StmtSimplify`, `FlattenTensor`, `BF16ComputeLegalize`, `NarrowDataType`, `VectorizeLoop`, `UnrollLoop`, `CommonSubexprElim` [docs/tirx/arch/lowering_pipeline.rst:68-93]().
3. **Host-Device Separation**: `VerifyMemory`, `AnnotateEntryFunc`, `SplitHostDevice`, `LowerIket`, `MakePackedAPI` [docs/tirx/arch/lowering_pipeline.rst:97-113]().
4. **Finalization**: Target-specific builtin and intrinsic lowering for host and device functions [docs/tirx/arch/lowering_pipeline.rst:120-126]().

Sources: [docs/tirx/arch/lowering_pipeline.rst:18-156]()

---

## 5. Summary of Key Classes and Functions

| Entity | Location | Role |
| :--- | :--- | :--- |
| `DispatchContext` | `include/tvm/tirx/tile/context.h` | Manages allocation and initialization callbacks during tile dispatch. |
| `ThreadScope` | `include/tvm/tirx/tile/thread_scope.h` | Defines backend-qualified execution hierarchy tags (e.g., warp, thread). |
| `TileLayout` | `include/tvm/tirx/layout.h` | Represents physical tensor memory mapping and strides. |
| `TileDispatch` | `python/tvm/tirx/compilation_pipeline.py` | Pass expanding tile instruction calls via registered lowerers. |
| `SplitHostDevice` | `src/tirx/transform/split_host_device.cc` | Extracts device-side compute regions into separate kernel functions. |
| `CodeGenCUDA` | `src/backend/cuda/codegen/codegen_cuda.cc` | Translates lowered TIRx functions into CUDA C++ and inline PTX. |

Sources: [docs/tirx/arch/lowering_pipeline.rst:21-27](), [docs/tirx/arch/tile_dispatch.rst:27-40](), [src/tirx/transform/split_host_device.cc:21-45]()

---

# Page: Operator Libraries

# Operator Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/topi/transform.h](include/tvm/topi/transform.h)
- [python/tvm/__init__.py](python/tvm/__init__.py)
- [python/tvm/relax/op/base.py](python/tvm/relax/op/base.py)
- [python/tvm/relax/op/index.py](python/tvm/relax/op/index.py)
- [python/tvm/relax/script/ir_builder/op.py](python/tvm/relax/script/ir_builder/op.py)
- [python/tvm/relax/transform/legalize_ops/index.py](python/tvm/relax/transform/legalize_ops/index.py)
- [python/tvm/runtime/__init__.py](python/tvm/runtime/__init__.py)
- [python/tvm/s_tir/script/ir_builder/ir.py](python/tvm/s_tir/script/ir_builder/ir.py)
- [python/tvm/te/tensor.py](python/tvm/te/tensor.py)
- [python/tvm/topi/transform.py](python/tvm/topi/transform.py)
- [src/relax/op/op.cc](src/relax/op/op.cc)
- [src/relax/op/tensor/index.cc](src/relax/op/tensor/index.cc)
- [src/relax/op/tensor/index.h](src/relax/op/tensor/index.h)
- [src/topi/transform.cc](src/topi/transform.cc)
- [tests/python/relax/test_e2e_op_dynamic.py](tests/python/relax/test_e2e_op_dynamic.py)
- [tests/python/relax/test_op_index.py](tests/python/relax/test_op_index.py)
- [tests/python/relax/test_op_misc.py](tests/python/relax/test_op_misc.py)
- [tests/python/relax/test_op_take.py](tests/python/relax/test_op_take.py)
- [tests/python/relax/test_transform_legalize_ops_index_linear_algebra.py](tests/python/relax/test_transform_legalize_ops_index_linear_algebra.py)
- [tests/python/te/test_te_tensor.py](tests/python/te/test_te_tensor.py)

</details>



## Purpose and Scope

Operator libraries in TVM provide reusable implementations of computational operations, high-level operator semantics, and hardware-optimized schedules. This document provides a high-level overview of TVM's operator library architecture and the primary operator families, linking to dedicated child pages for deep technical details.

For details on specific operator families and lowering mechanisms, see:
- [Tensor Manipulation and Indexing Ops](#3.1)
- [Elementwise, Reduction and Linear Algebra Ops](#3.2)
- [Neural Network Operators](#3.3)
- [Image and Vision Operators](#3.4)
- [TOPI — TVM Operator Inventory](#3.5)
- [Legalization of Relax Ops](#3.6)

Sources: [include/tvm/topi/transform.h:20-23](), [python/tvm/topi/transform.py:18-32]()

## Operator Library Architecture

TVM organizes operator logic into a multi-layered compilation stack. High-level Relax operators (`relax.op`) manage IR-level semantics and compile-time type inference. During compilation, these high-level nodes are lowered via legalization passes into TensorCompute (TE) / TOPI compute declarations (`topi`) and ultimately compiled into schedulable TensorIR (S-TIR) primitives.

Diagram: Operator Execution and Lowering Stack
```mermaid
graph TB
    subgraph "Relax IR Space"
        RelaxOp["relax.op.take<br/>python/tvm/relax/op/index.py"]
        InferType["InferTypeTake<br/>src/relax/op/tensor/index.cc"]
    end
    
    subgraph "Legalization Space"
        Legalize["LegalizeOps Pass<br/>python/tvm/relax/transform/legalize_ops/index.py"]
    end
    
    subgraph "TOPI Space"
        TOPICompute["topi.take<br/>include/tvm/topi/transform.h"]
        TOPIReg["topi.take FFI Binding<br/>src/topi/transform.cc"]
    end
    
    RelaxOp --> InferType
    InferType --> Legalize
    Legalize --> TOPIReg
    TOPIReg --> TOPICompute
```
Sources: [src/relax/op/tensor/index.cc:68-83](), [include/tvm/topi/transform.h:114-141](), [src/topi/transform.cc:40-47]()

Diagram: Entity to File Mapping for Operators
```mermaid
graph LR
    subgraph "Entity Space"
        TakeOp["Op: relax.take"]
        TakeAttrs["TakeAttrs"]
        InferFunc["InferTypeTake()"]
    end

    subgraph "File Space"
        ImplCC["src/relax/op/tensor/index.cc"]
    end

    TakeOp -- "uses" --> TakeAttrs
    TakeOp -- "registered in" --> ImplCC
    InferFunc -- "implemented in" --> ImplCC
    TakeOp -- "uses" --> InferFunc
```
Sources: [src/relax/op/tensor/index.cc:45-66](), [src/relax/op/tensor/index.cc:84-150]()

## Tensor Manipulation and Indexing Ops

Tensor manipulation and indexing operators handle shape adjustments, transpositions, slicing, and embedding lookups. Key primitives include `reshape`, `transpose`, `concat`, `expand_dims`, `take`, and `strided_slice`. These operators perform structural info inference at compile time and lower into injective or index-based TOPI operations.

For details, see [Tensor Manipulation and Indexing Ops](#3.1).
Sources: [include/tvm/topi/transform.h:75-141](), [python/tvm/topi/transform.py:32-48](), [src/relax/op/tensor/index.cc:21-25]()

## Elementwise, Reduction and Linear Algebra Ops

This family encompasses unary and binary elementwise mathematical operations, statistical reduction operators (such as sum, mean, variance, and argmax), and matrix multiplication (`matmul`). These operations implement automatic broadcasting rules, dtype coercion, and reduction axis management.

For details, see [Elementwise, Reduction and Linear Algebra Ops](#3.2).
Sources: [python/tvm/relax/op/base.py:1-35](), [tests/python/relax/test_op_misc.py:70-115]()

## Neural Network Operators

The `relax.op.nn` namespace provides deep learning primitives including convolutions (`conv2d`), pooling layers (`max_pool2d`), normalization primitives (`batch_norm`, `layer_norm`), and attention mechanisms. These operators rely on C++ type inference routines and legalize directly to hardware-tuned TOPI implementations.

For details, see [Neural Network Operators](#3.3).
Sources: [src/relax/op/op.cc:108-126]()

## Image and Vision Operators

Image and vision operators provide spatial transformation and object detection routines such as `resize2d`/`3d`, `grid_sample`, `affine_grid`, Non-Maximum Suppression (NMS), multibox transform location, and ROI pooling. They build directly on specialized TOPI vision implementations.

For details, see [Image and Vision Operators](#3.4).
Sources: [include/tvm/topi/transform.h:58-141]()

## TOPI — TVM Operator Inventory

TOPI (TVM Operator Inventory) serves as the core library of compute declarations and hardware-specific schedules. It provides generic reference implementations alongside optimized schedules for accelerators, covering sorting, scanning, searchsorted, scatter/gather routines, and reference test checks.

For details, see [TOPI — TVM Operator Inventory](#3.5).
Sources: [src/topi/transform.cc:20-28](), [include/tvm/topi/transform.h:20-25]()

## Legalization of Relax Ops

The legalization infrastructure bridges high-level Relax operators and low-level TensorIR functions. Using the `LegalizeOps` pass and the `legalize_ops` registry, high-level operator expressions are rewritten into `call_tir` nodes invoking TE or TOPI compute implementations.

For details, see [Legalization of Relax Ops](#3.6).
Sources: [tests/python/relax/test_transform_legalize_ops_index_linear_algebra.py:31-60]()

---

# Page: Tensor Manipulation and Indexing Ops

# Tensor Manipulation and Indexing Ops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/topi/transform.h](include/tvm/topi/transform.h)
- [python/tvm/relax/op/__init__.py](python/tvm/relax/op/__init__.py)
- [python/tvm/relax/op/create.py](python/tvm/relax/op/create.py)
- [python/tvm/relax/op/index.py](python/tvm/relax/op/index.py)
- [python/tvm/relax/op/manipulate.py](python/tvm/relax/op/manipulate.py)
- [python/tvm/relax/transform/legalize_ops/create.py](python/tvm/relax/transform/legalize_ops/create.py)
- [python/tvm/relax/transform/legalize_ops/index.py](python/tvm/relax/transform/legalize_ops/index.py)
- [python/tvm/relax/transform/legalize_ops/manipulate.py](python/tvm/relax/transform/legalize_ops/manipulate.py)
- [python/tvm/topi/transform.py](python/tvm/topi/transform.py)
- [src/relax/op/tensor/create.cc](src/relax/op/tensor/create.cc)
- [src/relax/op/tensor/create.h](src/relax/op/tensor/create.h)
- [src/relax/op/tensor/index.cc](src/relax/op/tensor/index.cc)
- [src/relax/op/tensor/index.h](src/relax/op/tensor/index.h)
- [src/relax/op/tensor/manipulate.cc](src/relax/op/tensor/manipulate.cc)
- [src/relax/op/tensor/manipulate.h](src/relax/op/tensor/manipulate.h)
- [src/topi/transform.cc](src/topi/transform.cc)
- [tests/python/relax/test_e2e_op_dynamic.py](tests/python/relax/test_e2e_op_dynamic.py)
- [tests/python/relax/test_op_create.py](tests/python/relax/test_op_create.py)
- [tests/python/relax/test_op_index.py](tests/python/relax/test_op_index.py)
- [tests/python/relax/test_op_manipulate.py](tests/python/relax/test_op_manipulate.py)
- [tests/python/relax/test_op_take.py](tests/python/relax/test_op_take.py)
- [tests/python/relax/test_transform_legalize_ops_index_linear_algebra.py](tests/python/relax/test_transform_legalize_ops_index_linear_algebra.py)
- [tests/python/relax/test_transform_legalize_ops_manipulate.py](tests/python/relax/test_transform_legalize_ops_manipulate.py)

</details>



## Purpose and Scope

Tensor Manipulation and Indexing Ops provide the foundational primitives in TVM's operator library for reshaping, slicing, reordering, concatenating, and expanding tensors without performing complex mathematical computations. These operations are utilized extensively by model import frontends (such as PyTorch, ONNX, and TFLite) to lower framework-specific tensor mutations into TVM's Relax intermediate representation, where they undergo struct info inference and legalization into TensorIR (`S-TIR`) via TOPI (TVM Operator Inventory).

**Sources:** [python/tvm/relax/op/__init__.py:119-164](), [include/tvm/topi/transform.h:20-23](), [src/relax/op/tensor/manipulate.cc:20-23]()

## Overview and Transformation Architecture

Transform operations restructure data layout and dimensions while preserving underlying contents. In the Relax framework, these are represented as first-class operators with strict type and struct info inference rules. During optimization and lowering, the `LegalizeOps` pass maps high-level Relax operations into TensorIR implementations backed by TOPI compute definitions.

```mermaid
graph TB
    subgraph "Frontend Layer"
        ONNX["ONNX Frontend"]
        PyTorch["PyTorch Frontend"]
        TFLite["TFLite Frontend"]
    end
    
    subgraph "Relax Operator Layer (relax.op)"
        RelaxManip["Manipulation Ops<br/>relax.reshape, relax.concat<br/>relax.permute_dims"]
        RelaxIndex["Indexing Ops<br/>relax.take, relax.strided_slice"]
    end
    
    subgraph "Legalization (relax.transform.legalize_ops)"
        Legalize["LegalizeOps Pass<br/>Maps Relax Ops to TOPI"]
    end

    subgraph "TOPI Layer (topi.transform)"
        TOPIShape["Shape Manipulation<br/>topi.reshape, topi.transpose<br/>topi.expand_dims"]
        TOPISlice["Slicing & Indexing<br/>topi.strided_slice, topi.take"]
    end
    
    ONNX --> RelaxManip
    PyTorch --> RelaxIndex
    RelaxManip --> Legalize
    RelaxIndex --> Legalize
    Legalize --> TOPIShape
    Legalize --> TOPISlice
```

**Sources:** [src/relax/op/tensor/manipulate.cc:43-63](), [python/tvm/relax/transform/legalize_ops/manipulate.py:48-56](), [include/tvm/topi/transform.h:53-58]()

## Core Transform and Indexing Operations

### Shape Manipulation Operations

Shape manipulation operators adjust dimensionality without changing element count or layout order.

- **`expand_dims`**: Inserts new axes of length 1 at specified positions.
  - Relax API: `relax.op.expand_dims(x, axis)` [python/tvm/relax/op/manipulate.py:105-131]()
  - TOPI API: `topi.expand_dims(a, axis, num_newaxis=1)` [python/tvm/topi/transform.py:32-47]()
  - Legalization: Handled via `_expand_dims` generating a custom `te.compute` [python/tvm/relax/transform/legalize_ops/manipulate.py:78-98]().

- **`reshape` & `broadcast_to`**: Changes tensor shapes or broadcasts dimensions.
  - Relax API: `relax.op.reshape(x, shape)`, `relax.op.broadcast_to(x, shape)` [python/tvm/relax/op/manipulate.py:37-58]()
  - Legalization: Uses the `_reshape` helper mapping to `topi.reshape` and `topi.broadcast_to` [python/tvm/relax/transform/legalize_ops/manipulate.py:35-57]().

- **`permute_dims`**: Reorders tensor dimensions.
  - Relax API: `relax.op.permute_dims(x, axes=None)` [python/tvm/relax/op/manipulate.py:217-224]()
  - Legalization: Maps directly to `topi.transpose` [python/tvm/relax/transform/legalize_ops/manipulate.py:106-109]().

**Sources:** [python/tvm/relax/op/manipulate.py:37-224](), [python/tvm/relax/transform/legalize_ops/manipulate.py:35-109]()

### Slicing and Indexing Operations

Indexing operations extract subtensors or sparse elements based on coordinate vectors or index expressions.

- **`take`**: Extracts elements along a specified axis using indices.
  - Relax API: `relax.op.take(x, indices, axis=None, mode="fast")` [src/relax/op/tensor/index.cc:70-77]()
  - Type Inference: `InferTypeTake` validates index dtypes (integer) and computes output shapes dynamically [src/relax/op/tensor/index.cc:84-150]().
  - Legalization: Maps to `topi.gather` or `topi.take` [python/tvm/relax/transform/legalize_ops/manipulate.py:187-190]().

- **`strided_slice`**: Extracts slices with begin, end, and stride attributes.
  - Relax API: `relax.op.strided_slice(x, axes, begin, end, strides=None, assume_inbound=True)` [src/relax/op/tensor/index.cc:163-164]()
  - Attributes: `StridedSliceAttrs` records `assume_inbound` [src/relax/op/tensor/index.cc:54-61]().

**Sources:** [src/relax/op/tensor/index.cc:45-164](), [python/tvm/relax/transform/legalize_ops/manipulate.py:187-190]()

### Combining Tensors

- **`concat`**: Concatenates multiple tensors along an existing axis.
  - Relax API: `relax.op.concat(tensors, axis=0)` [python/tvm/relax/op/manipulate.py:65-98]()
  - Legalization: Extracts tuple fields and calls `topi.concatenate` [python/tvm/relax/transform/legalize_ops/manipulate.py:59-75]().

- **`stack`**: Stacks tensors along a newly created dimension.
  - Relax API: `relax.op.stack(tensors, axis=0)`
  - Legalization: Resolves tuple variables via bindings and calls `topi.stack` [python/tvm/relax/transform/legalize_ops/manipulate.py:125-145]().

**Sources:** [python/tvm/relax/op/manipulate.py:65-98](), [python/tvm/relax/transform/legalize_ops/manipulate.py:59-145]()

## Struct Info Inference and Type Checking

Relax operators perform compile-time type and struct info inference via native functions registered in C++. For instance, `relax.take` runs `InferTypeTake`, which inspects argument types, confirms integer constraints on indices, and deduces output shape dimensions [src/relax/op/tensor/index.cc:84-150]().

```mermaid
sequenceDiagram
    participant Call as relax.Call
    participant Inf as InferTypeTake
    participant Data as TensorType (data)
    participant Idx as TensorType (indices)
    
    Call->>Inf: CallNode pointer
    Inf->>Data: GetInputTensorType(call, 0)
    Inf->>Idx: Validate and extract indices shape/dtype
    Note over Inf: Check integer dtype and axis bounds
    Inf->>Call: Return inferred TensorType (output_shape, dtype)
```

**Sources:** [src/relax/op/tensor/index.cc:84-150]()

## Legalization Flow to TOPI and TIR

The `LegalizeOps` transformation pass translates high-level Relax operators into `call_tir` invoking low-level TensorIR `PrimFunc` implementations generated by TOPI.

```mermaid
sequenceDiagram
    participant User as User Module
    participant Pass as LegalizeOps Pass
    participant Leg as legalize_ops/manipulate.py
    participant TOPI as topi.transform
    participant TIR as TensorIR PrimFunc

    User->>Pass: IRModule with relax.reshape / relax.concat
    Pass->>Leg: Lookup operator in registry
    Leg->>TOPI: Invoke topi.reshape / topi.concatenate
    TOPI->>Pass: te.compute / schedule representation
    Pass->>TIR: Emit call_tir with generated S-TIR PrimFunc
```

**Sources:** [python/tvm/relax/transform/legalize_ops/manipulate.py:35-75](), [tests/python/relax/test_transform_legalize_ops_manipulate.py:34-63]()

## System Integration: Code Entity Mapping

The following diagrams map high-level manipulation concepts to their corresponding Python and C++ source code entities.

### Shape and Indexing Operators Mapping

```mermaid
graph LR
    subgraph "Python Relax API"
        PyConcat["relax.op.concat"]
        PyReshape["relax.op.reshape"]
        PyTake["relax.op.take"]
    end

    subgraph "C++ Attributes & Ops"
        CppConcatAttrs["ConcatAttrs<br/>src/relax/op/tensor/manipulate.cc"]
        CppTakeOp["relax.take<br/>src/relax/op/tensor/index.cc"]
    end

    subgraph "TOPI Kernels"
        TopiConcat["topi.concatenate<br/>include/tvm/topi/transform.h"]
        TopiReshape["topi.reshape<br/>src/topi/transform.cc"]
    end

    PyConcat --> CppConcatAttrs
    PyTake --> CppTakeOp
    CppConcatAttrs --> TopiConcat
    PyReshape --> TopiReshape
```

**Sources:** [src/relax/op/tensor/manipulate.cc:45-51](), [src/relax/op/tensor/index.cc:153-159](), [src/topi/transform.cc:66-83]()

### Legalization Registry Mapping

```mermaid
graph LR
    subgraph "Legalization Registry"
        RegConcat["_concat()<br/>python/tvm/relax/transform/legalize_ops/manipulate.py"]
        RegReshape["_reshape()<br/>python/tvm/relax/transform/legalize_ops/manipulate.py"]
        RegTake["_gather_elements()<br/>python/tvm/relax/transform/legalize_ops/manipulate.py"]
    end

    subgraph "TOPI Transforms"
        TopiConcat["topi.concatenate"]
        TopiReshape["topi.reshape"]
        TopiGather["topi.gather"]
    end

    RegConcat --> TopiConcat
    RegReshape --> TopiReshape
    RegTake --> TopiGather
```

**Sources:** [python/tvm/relax/transform/legalize_ops/manipulate.py:35-75](), [python/tvm/relax/transform/legalize_ops/manipulate.py:187-190]()

## Utility Functions and Helpers

| Function / Class | Purpose | File Pointer |
|----------------|---------|--------------|
| `NormalizeAxis` | Normalizes negative axis offsets to range `[0, ndim)` | [src/relax/op/tensor/index.cc:133]() |
| `CheckNumArguments` | Validates argument counts in operator calls | [src/relax/op/tensor/index.cc:87]() |
| `GetInputTensorType` | Extracts tensor type properties from call arguments | [src/relax/op/tensor/index.cc:88]() |
| `InferTypeTake` | Type inference implementation for `relax.take` | [src/relax/op/tensor/index.cc:84-150]() |
| `LayoutTransformAttrs` | Attributes storing `index_map` and padding values | [src/relax/op/tensor/manipulate.cc:62-71]() |

**Sources:** [src/relax/op/tensor/index.cc:84-150](), [src/relax/op/tensor/manipulate.cc:62-71]()

---

# Page: Elementwise, Reduction and Linear Algebra Ops

# Elementwise, Reduction and Linear Algebra Ops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/topi/broadcast.h](include/tvm/topi/broadcast.h)
- [include/tvm/topi/nn.h](include/tvm/topi/nn.h)
- [include/tvm/topi/reduction.h](include/tvm/topi/reduction.h)
- [python/tvm/relax/op/binary.py](python/tvm/relax/op/binary.py)
- [python/tvm/relax/op/unary.py](python/tvm/relax/op/unary.py)
- [python/tvm/relax/transform/legalize_ops/binary.py](python/tvm/relax/transform/legalize_ops/binary.py)
- [python/tvm/relax/transform/legalize_ops/unary.py](python/tvm/relax/transform/legalize_ops/unary.py)
- [python/tvm/topi/broadcast.py](python/tvm/topi/broadcast.py)
- [python/tvm/topi/math.py](python/tvm/topi/math.py)
- [python/tvm/topi/reduction.py](python/tvm/topi/reduction.py)
- [src/relax/op/tensor/binary.cc](src/relax/op/tensor/binary.cc)
- [src/relax/op/tensor/binary.h](src/relax/op/tensor/binary.h)
- [src/relax/op/tensor/unary.cc](src/relax/op/tensor/unary.cc)
- [src/relax/op/tensor/unary.h](src/relax/op/tensor/unary.h)
- [src/topi/broadcast.cc](src/topi/broadcast.cc)
- [src/topi/reduction.cc](src/topi/reduction.cc)
- [tests/python/relax/test_op_binary.py](tests/python/relax/test_op_binary.py)
- [tests/python/relax/test_op_unary.py](tests/python/relax/test_op_unary.py)
- [tests/python/relax/test_transform_legalize_ops_binary.py](tests/python/relax/test_transform_legalize_ops_binary.py)
- [tests/python/relax/test_transform_legalize_ops_unary.py](tests/python/relax/test_transform_legalize_ops_unary.py)

</details>



This page documents the implementation, structural analysis, broadcast semantics, and legalization pathways for unary elementwise, binary elementwise, statistical reduction, and linear algebra operators within Apache TVM's Relax IR and TOPI (TVM Operator Inventory) layers.

---

## 1. Unary Elementwise Operators

Unary operators take a single input tensor and apply a mathematical, logical, or bitwise operation element-by-element. In Relax, these are defined as high-level operator nodes [src/relax/op/tensor/unary.cc:43](), exposed via Python namespaces [python/tvm/relax/op/unary.py:29](), and subsequently lowered to Tensor Expression (TE) and TOPI during operator legalization [python/tvm/relax/transform/legalize_ops/unary.py:29]().

### Implementation and Registration
Relax unary operators are registered in C++ via `OpDef` builders, which attach attributes such as layout inference (`InferLayoutUnaryEwise`), purity (`kPurity = true`), and context-free type inference [src/relax/op/tensor/unary.cc:198-208](). For example, `relax.abs`, `relax.exp`, and `relax.sqrt` require input tensors and return tensors of identical shape and corresponding floating-point or integer types.

Mathematical operations that depend on floating-point inputs (such as `acos`, `acosh`, `asin`, `asinh`, `atan`, `atanh`, `cos`, `cosh`, `sin`, `sinh`, `tan`, `tanh`) enforce type constraints via helper checks like `_require_float_tensor` in TOPI [python/tvm/topi/math.py:29-32]().

### Legalization to TOPI
During compilation, the `LegalizeOps` pass transforms high-level Relax unary operator calls into `call_tir` invoking TOPI implementations [python/tvm/relax/transform/legalize_ops/unary.py:29-60](). For instance, `relax.abs` maps to `topi.abs`, and `relax.square` maps to a multiplication lambda `lambda x: topi.multiply(x, x)` [python/tvm/relax/transform/legalize_ops/unary.py:54](). 

```mermaid
graph TD
    A["relax.abs(x)"] --> B["LegalizeOps Pass"]
    B --> C["_call_topi_without_attr(topi.abs, \"tir_abs\")"]
    C --> D["BlockBuilder.call_te(topi.abs, x)"]
    D --> E["TIR PrimFunc with topi.abs"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 1: Unary Operator Legalization Pipeline.*

Sources: [python/tvm/relax/op/unary.py](), [src/relax/op/tensor/unary.cc](), [python/tvm/relax/transform/legalize_ops/unary.py](), [python/tvm/topi/math.py]()

---

## 2. Binary Elementwise and Broadcast Operators

Binary operators (arithmetic, comparison, logical, and bitwise) accept two inputs and perform elementwise operations with NumPy-style broadcasting support.

### Operator Categories and Registration
Binary operators are generated using convenience macros like `RELAX_REGISTER_BINARY_BROADCAST_OP_AND_IMPL` and `RELAX_REGISTER_CMP_OP_AND_IMPL` in C++ [src/relax/op/tensor/binary.h:52-59](). These macros register the global functions, populate operator signatures [src/relax/op/tensor/binary.h:42-46](), and register type inference builders (`InferTypeBroadcastArith` and `InferTypeBroadcastCMP`) [src/relax/op/tensor/binary.cc:129-140]().

- **Arithmetic**: `add`, `subtract`, `multiply`, `divide`, `floor_divide`, `mod`, `floor_mod`, `power`, `atan2`, `log_add_exp` [src/relax/op/tensor/binary.h:63-90]()
- **Comparison**: `equal`, `greater`, `greater_equal`, `less`, `less_equal`, `not_equal` [src/relax/op/tensor/binary.h:95-110]()
- **Logical & Bitwise**: `logical_and`, `logical_or`, `logical_xor`, `bitwise_and`, `bitwise_or`, `bitwise_xor`, `left_shift`, `right_shift` [src/relax/op/tensor/binary.h:123-146]()

### Broadcast Semantics and Type Inference
Type inference for binary broadcast operations is handled by `InferTypeBroadcast` [src/relax/op/tensor/binary.cc:37-127](). It performs the following validation steps:
1. Validates that both LHS and RHS types are either `PrimTypeObj` or `TensorTypeObj` [src/relax/op/tensor/binary.cc:43-48]().
2. Resolves output data types via operator-specific callbacks (`InferBinaryArithOpOutDtype` or boolean for comparisons) [src/relax/op/tensor/binary.cc:51, 131-139]().
3. Computes output dimensions (`output_ndim = std::max(lhs_ndim, rhs_ndim)`) [src/relax/op/tensor/binary.cc:72-80]().
4. Invokes `InferBinaryBroadcastShape` to align broadcastable dimensions symbolically or statically [src/relax/op/tensor/binary.cc:99-100]().

```mermaid
graph TD
    InputCheck["Get LHS and RHS Types"] --> TypeValid{"Are Types Tensor/Prim?"}
    TypeValid -->|No| RaiseTypeError["Raise TypeError"]
    TypeValid -->|Yes| InferDtype["Infer Output Dtype"]
    InferDtype --> InferShape["InferBinaryBroadcastShape"]
    InferShape --> BuildTensorType["Construct TensorType / PrimType"]
    
    style InputCheck fill:#fff,stroke:#333,stroke-width:2px
    style TypeValid fill:#fff,stroke:#333,stroke-width:2px
    style RaiseTypeError fill:#fff,stroke:#333,stroke-width:2px
    style InferDtype fill:#fff,stroke:#333,stroke-width:2px
    style InferShape fill:#fff,stroke:#333,stroke-width:2px
    style BuildTensorType fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 2: Binary Broadcasting Type Inference Flow.*

Sources: [src/relax/op/tensor/binary.cc](), [src/relax/op/tensor/binary.h](), [python/tvm/relax/op/binary.py]()

---

## 3. Statistical and Reduction Operations

Reduction operators collapse one or more axes of a tensor using associative and commutative reduction functions (e.g., sum, mean, max, min, prod). 

### Core Reduction Utilities in TOPI
Reduction logic is implemented in C++ header `include/tvm/topi/reduction.h` [include/tvm/topi/reduction.h:21-23]() and exposed to Python [python/tvm/topi/reduction.py](). Key helper routines include:
- `GetRealAxis`: Normalizes axis parameters, handling negative indexing (Python-style offsets) and default `None` (reducing all dimensions) [include/tvm/topi/reduction.h:64-85]().
- `MakeReduceAxes`: Generates `IterVar` reduction axes prefixed with `k` (e.g., `k0`, `k1`) [include/tvm/topi/reduction.h:88-95]().
- `MakeReduceTargetShape`: Computes the output tensor shape, accounting for `keepdims` and `atleast1d` constraints [include/tvm/topi/reduction.h:98-124]().
- `DoCommReduce`: Constructs the underlying `tvm.te.compute` operation using `kCommReduce` tagging [include/tvm/topi/reduction.h:139-168]().

Sources: [include/tvm/topi/reduction.h](), [python/tvm/topi/reduction.py]()

---

## 4. Linear Algebra Operators

Linear algebra operators—predominantly matrix multiplication (`matmul`) and fully-connected dense layers—are fundamental primitives for neural network execution.

### Matrix Multiplication and Dense Integration
Matrix multiplication operators in Relax (`relax.op.matmul`) and TOPI bridge high-level tensor contractions down to schedulable TensorIR primitives. 
- **Input Alignment**: `matmul` handles batched and 2D matrix multiplications, automatically inserting necessary transpose or reshape operations during lowering.
- **Legalization**: Matrix multiplication expressions are legalized into `call_tir` invoking TOPI matrix multiplication or dense schedules (`topi.nn.matmul` / `topi.nn.dense`), which are subsequently optimized via MetaSchedule or DLight schedule rules [5.4]().

Sources: [include/tvm/topi/nn.h]()

---

## 5. Dtype Promotion and Broadcast Rules

When executing arithmetic or comparison operations between operands of differing data types or shapes, TVM enforces strict coercion rules.

### Type Promotion Mechanics
- **Mixed Precision Policies**: Binary operations specify `MixedPrecisionPolicyKind::kFollow` or similar policies [src/relax/op/tensor/binary.h:48](), ensuring consistent promotion between integer and floating-point types or across varying bit-widths (e.g., `float16` to `float32`).
- **PrimValue Integration**: Binary operators support mixing `Tensor` types with `PrimType` (scalar values), promoting scalar inputs automatically via `InferTypeBroadcast` [src/relax/op/tensor/binary.cc:37-56]().

Sources: [src/relax/op/tensor/binary.cc](), [include/tvm/topi/reduction.h]()

---

# Page: Neural Network Operators

# Neural Network Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/op/nn/__init__.py](python/tvm/relax/op/nn/__init__.py)
- [python/tvm/relax/op/nn/nn.py](python/tvm/relax/op/nn/nn.py)
- [python/tvm/relax/transform/legalize_ops/nn.py](python/tvm/relax/transform/legalize_ops/nn.py)
- [python/tvm/topi/nn/conv2d.py](python/tvm/topi/nn/conv2d.py)
- [src/relax/op/nn/convolution.cc](src/relax/op/nn/convolution.cc)
- [src/relax/op/nn/convolution.h](src/relax/op/nn/convolution.h)
- [src/relax/op/nn/nn.cc](src/relax/op/nn/nn.cc)
- [src/relax/op/nn/nn.h](src/relax/op/nn/nn.h)
- [src/relax/op/nn/pooling.cc](src/relax/op/nn/pooling.cc)
- [src/relax/op/op_common.cc](src/relax/op/op_common.cc)
- [src/relax/op/op_common.h](src/relax/op/op_common.h)
- [tests/python/relax/test_op_nn.py](tests/python/relax/test_op_nn.py)
- [tests/python/relax/test_op_nn_convolution.py](tests/python/relax/test_op_nn_convolution.py)
- [tests/python/relax/test_op_nn_pooling.py](tests/python/relax/test_op_nn_pooling.py)
- [tests/python/relax/test_transform_legalize_ops_nn.py](tests/python/relax/test_transform_legalize_ops_nn.py)

</details>



## Purpose and Scope

This page documents the high-level neural network operators available in `relax.op.nn`, including convolutions, pooling layers, normalizations, activations, attention mechanisms, and losses. It covers their Python operator creation APIs [python/tvm/relax/op/nn/nn.py](), C++ attribute reflection and type inference infrastructure [src/relax/op/nn/nn.cc](), and their subsequent legalization and lowering to TOPI tensor primitives and S-TIR `call_tir` nodes [python/tvm/relax/transform/legalize_ops/nn.py]().

## Relax Neural Network Operator Catalog

The `relax.op.nn` namespace provides framework-agnostic high-level representations for common deep learning neural network layers. These operators handle layout transformations, attribute validation, and shape/type inference before lowering.

### Convolutions
Convolutions support arbitrary layouts (e.g., `NCW`, `NCHW`, `NCDHW`, `NWC`, `NHWC`, `NDHWC`), custom strides, padding, dilations, and grouped convolutions.
- `conv1d`, `conv2d`, `conv3d`: Standard forward convolutions [python/tvm/relax/op/nn/nn.py:36](), [src/relax/op/nn/convolution.cc:38]()
- `conv1d_transpose`, `conv2d_transpose`, `conv3d_transpose`: Transposed (deconvolution) operators [python/tvm/relax/op/nn/__init__.py:59]()

### Pooling
Pooling operations aggregate spatial dimensions using max or average calculations.
- `max_pool1d`, `max_pool2d`, `max_pool3d` [python/tvm/relax/op/nn/__init__.py:73]()
- `avg_pool1d`, `avg_pool2d`, `avg_pool3d` [python/tvm/relax/op/nn/__init__.py:53]()
- `adaptive_avg_pool1d`, `adaptive_avg_pool2d`, `adaptive_avg_pool3d` [python/tvm/relax/op/nn/__init__.py:47]()

### Normalization
Normalization layers stabilize training and inference by scaling tensor statistics.
- `batch_norm`: Batch normalization with moving mean/variance updates [src/relax/op/nn/nn.cc:65]()
- `layer_norm`: Layer normalization across specified axes [src/relax/op/nn/nn.cc:82]()
- `group_norm`: Group normalization separating channels into groups [src/relax/op/nn/nn.cc:96]()
- `instance_norm`: Instance normalization [src/relax/op/nn/nn.cc:115]()
- `rms_norm`: Root Mean Square normalization [src/relax/op/nn/nn.cc:131]()

### Activation and Losses
- Elementwise activations: `relu`, `relu6`, `leakyrelu`, `gelu`, `gelu_tanh`, `silu`, `selu`, `softplus`, `prelu`, `softmax`, `log_softmax` [python/tvm/relax/op/nn/__init__.py:40-87]()
- Regularization and Loss: `dropout`, `cross_entropy_with_logits`, `nll_loss` [src/relax/op/nn/nn.cc:141-152]()

Sources: [python/tvm/relax/op/nn/nn.py:36-174](), [src/relax/op/nn/nn.cc:34-152](), [src/relax/op/nn/convolution.cc:38-135](), [src/relax/op/nn/pooling.cc:34-130]()

---

## C++ Inference and Attribute Reflection

Operators in `relax.op.nn` define structured attributes using TVM's reflection and object system. For instance, `Conv1DAttrs`, `Conv2DAttrs`, `Pool2DAttrs`, and `BatchNormAttrs` subclass `Attrs` and register their fields via `RegisterReflection()` [src/relax/op/nn/nn.cc:34-114](), [src/relax/op/nn/convolution.cc:38-114](), [src/relax/op/nn/pooling.cc:34-65]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PythonAPI["relax.op.nn.conv2d(data, weight, ...)"]
        AttrsPy["Conv2DAttrs"]
    end

    subgraph "CodeEntitySpace"
        CC_Attrs["Conv2DAttrs::RegisterReflection()"]
        CppOp["relax::conv2d(...)"]
        Infer["FInferType"]
    end

    PythonAPI --> AttrsPy
    AttrsPy --> CC_Attrs
    CC_Attrs --> CppOp
    CppOp --> Infer
```

**Diagram: Natural Language to Code Entity Mapping for Conv2D Attributes**

Sources: [src/relax/op/nn/nn.cc:65-114](), [src/relax/op/nn/convolution.cc:76-114](), [python/tvm/relax/op/nn/nn.py:154-174]()

---

## Legalization to TOPI and TIR Lowering

High-level Relax NN operators are lowered to low-level S-TIR implementations via the `LegalizeOps` transformation pass [tests/python/relax/test_transform_legalize_ops_nn.py:69](). The legalization registry maps operators like `relax.nn.conv2d` to corresponding TVM Operator Inventory (`topi`) routines wrapped inside `BlockBuilder.call_te` [python/tvm/relax/transform/legalize_ops/nn.py:62-88]().

```mermaid
graph LR
    subgraph "RelaxOperator"
        R_Conv["R.nn.conv2d(x, w)"]
    end

    subgraph "LegalizeRegistry"
        RegConv["_nn_conv2d(bb, call)"]
    end

    subgraph "TOPIConversion"
        TopiConv["topi.nn.conv(...)"]
        CallTE["bb.call_te(...)"]
    end

    subgraph "LoweredTIR"
        CallTIR["R.call_tir(Expected.conv2d, ...)"]
        PrimFunc["Ts.function conv2d(...)"]
    end

    R_Conv --> RegConv
    RegConv --> TopiConv
    TopiConv --> CallTE
    CallTE --> CallTIR
    CallTIR --> PrimFunc
```

**Diagram: Legalization and Lowering Data Flow for Neural Network Convolutions**

### Legalization Example
When `LegalizeOps` encounters `R.nn.conv1d`, it invokes `_nn_conv1d` [python/tvm/relax/transform/legalize_ops/nn.py:33-59]():
1. Validates that `out_layout` matches `data_layout` [python/tvm/relax/transform/legalize_ops/nn.py:35]().
2. Checks that data and kernel dimensions do not have unsupported channel chunks [python/tvm/relax/transform/legalize_ops/nn.py:41]().
3. Dispatches to `bb.call_te(topi.nn.conv1d, ...)` which builds the tensor expression and creates a `call_tir` primitive [python/tvm/relax/transform/legalize_ops/nn.py:47]().

Sources: [python/tvm/relax/transform/legalize_ops/nn.py:33-117](), [tests/python/relax/test_transform_legalize_ops_nn.py:33-71](), [python/tvm/topi/nn/conv2d.py:61-100]()

---

## Code Entity Mapping

| System Concept | Code Symbol / Class | File Location |
| :--- | :--- | :--- |
| Python Conv2D Op | `relax.op.nn.conv2d` | [python/tvm/relax/op/nn/nn.py:159]() |
| C++ Conv2D Attributes | `Conv2DAttrs` | [src/relax/op/nn/convolution.cc:76]() |
| Legalization Handler | `_nn_conv2d` | [python/tvm/relax/transform/legalize_ops/nn.py:62]() |
| TOPI Conv2D Implementation | `topi.nn.conv2d` | [python/tvm/topi/nn/conv2d.py:61]() |
| Normalization Attributes | `BatchNormAttrs`, `LayerNormAttrs` | [src/relax/op/nn/nn.cc:65-82]() |
| Legalization Test | `test_conv1d` | [tests/python/relax/test_transform_legalize_ops_nn.py:33]() |

Sources: [python/tvm/relax/op/nn/nn.py:159-174](), [src/relax/op/nn/convolution.cc:76-114](), [python/tvm/relax/transform/legalize_ops/nn.py:62-88](), [python/tvm/topi/nn/conv2d.py:61-100](), [tests/python/relax/test_transform_legalize_ops_nn.py:33-71]()

---

# Page: Image and Vision Operators

# Image and Vision Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how_to/tutorials/mix_python_and_tvm_with_pymodule.py](docs/how_to/tutorials/mix_python_and_tvm_with_pymodule.py)
- [python/tvm/relax/frontend/onnx/onnx_frontend.py](python/tvm/relax/frontend/onnx/onnx_frontend.py)
- [python/tvm/relax/frontend/tflite/__init__.py](python/tvm/relax/frontend/tflite/__init__.py)
- [python/tvm/relax/frontend/tflite/tflite_flexbuffer.py](python/tvm/relax/frontend/tflite/tflite_flexbuffer.py)
- [python/tvm/relax/frontend/tflite/tflite_frontend.py](python/tvm/relax/frontend/tflite/tflite_frontend.py)
- [python/tvm/relax/op/image/__init__.py](python/tvm/relax/op/image/__init__.py)
- [python/tvm/relax/op/image/image.py](python/tvm/relax/op/image/image.py)
- [python/tvm/relax/op/vision/__init__.py](python/tvm/relax/op/vision/__init__.py)
- [python/tvm/relax/op/vision/multibox_transform_loc.py](python/tvm/relax/op/vision/multibox_transform_loc.py)
- [python/tvm/relax/op/vision/nms.py](python/tvm/relax/op/vision/nms.py)
- [python/tvm/relax/op/vision/roi_pool.py](python/tvm/relax/op/vision/roi_pool.py)
- [python/tvm/relax/transform/legalize_ops/grad.py](python/tvm/relax/transform/legalize_ops/grad.py)
- [python/tvm/relax/transform/legalize_ops/image.py](python/tvm/relax/transform/legalize_ops/image.py)
- [python/tvm/relax/transform/legalize_ops/vision.py](python/tvm/relax/transform/legalize_ops/vision.py)
- [python/tvm/topi/gpu/scatter_elements.py](python/tvm/topi/gpu/scatter_elements.py)
- [python/tvm/topi/gpu/scatter_nd.py](python/tvm/topi/gpu/scatter_nd.py)
- [python/tvm/topi/index_put.py](python/tvm/topi/index_put.py)
- [python/tvm/topi/scatter.py](python/tvm/topi/scatter.py)
- [python/tvm/topi/scatter_elements.py](python/tvm/topi/scatter_elements.py)
- [python/tvm/topi/sparse_reshape.py](python/tvm/topi/sparse_reshape.py)
- [python/tvm/topi/testing/nms_python.py](python/tvm/topi/testing/nms_python.py)
- [python/tvm/topi/vision/__init__.py](python/tvm/topi/vision/__init__.py)
- [python/tvm/topi/vision/multibox_transform_loc.py](python/tvm/topi/vision/multibox_transform_loc.py)
- [python/tvm/topi/vision/nms.py](python/tvm/topi/vision/nms.py)
- [src/relax/op/image/resize.cc](src/relax/op/image/resize.cc)
- [src/relax/op/image/resize.h](src/relax/op/image/resize.h)
- [src/relax/op/vision/multibox_transform_loc.cc](src/relax/op/vision/multibox_transform_loc.cc)
- [src/relax/op/vision/multibox_transform_loc.h](src/relax/op/vision/multibox_transform_loc.h)
- [src/relax/op/vision/nms.cc](src/relax/op/vision/nms.cc)
- [src/relax/op/vision/nms.h](src/relax/op/vision/nms.h)
- [tests/python/relax/test_frontend_onnx.py](tests/python/relax/test_frontend_onnx.py)
- [tests/python/relax/test_frontend_onnx_backend.py](tests/python/relax/test_frontend_onnx_backend.py)
- [tests/python/relax/test_frontend_tflite.py](tests/python/relax/test_frontend_tflite.py)
- [tests/python/relax/test_op_image.py](tests/python/relax/test_op_image.py)
- [tests/python/relax/test_op_vision.py](tests/python/relax/test_op_vision.py)
- [tests/python/relax/test_transform_legalize_ops_image.py](tests/python/relax/test_transform_legalize_ops_image.py)

</details>



## Purpose and Scope
This document covers the technical design, attributes, frontend representations, legalization passes, and TOPI (TVM Operator Inventory) implementations of image and vision operators in Apache TVM's Relax IR. Image operators include `resize2d`, `resize3d`, `grid_sample`, and `affine_grid`. Vision operators encompass Non-Maximum Suppression (`non_max_suppression`, `all_class_non_max_suppression`, `get_valid_counts`), multi-box transformation (`multibox_transform_loc`), and Region of Interest pooling (`roi_pool` and `roi_align`).

---

## 1. Image Operators: Resize and Grid Sampling

Image resizing and spatial sampling operators in Relax are defined in the image operator namespace. They accept high-level tensor expressions and encapsulate parameters such as scaling methods, coordinate transformation modes, clipping bounds, and padding configurations.

### Attributes and Operator Definitions
Image resize operators support 2D and 3D spatial dimensions. Their attributes are registered via reflection objects in C++ and exposed in Python:
- `Resize2DAttrs` and `Resize3DAttrs` configure scaling methods (`linear`, `nearest_neighbor`, `cubic`), layout order (e.g., `NCHW`, `NHWC`, `NCDHW`), coordinate transformation modes (`half_pixel`, `align_corners`, `asymmetric`), rounding methods, spline coefficients (`cubic_alpha`), and regions of interest (`roi`) [python/tvm/relax/op/image/image.py:35-196](), [src/relax/op/image/resize.cc:38-118]().
- `GridSampleAttrs` manages grid-based spatial sampling with methods like `bilinear` or `bicubic`, padding modes (`zeros`, `border`, `reflection`), and corner alignment [src/relax/op/image/resize.cc:120-135]().

```mermaid
graph TD
    A["resize2d / resize3d"] --> B["Resize2DAttrs / Resize3DAttrs"]
    B --> C["Coordinate Transformation Mode"]
    B --> D["Interpolation Method"]
    B --> E["Layout & ROI Bounds"]
    F["grid_sample"] --> G["GridSampleAttrs"]
    G --> H["Padding Mode"]
    G --> I["Align Corners Flag"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
**Sources:** `python/tvm/relax/op/image/image.py:35-196()`, `src/relax/op/image/resize.cc:38-135()`

### Legalization and TOPI Lowering
High-level image operators are legalized into low-level tensor expressions (`te.compute`) via the Relax legalization registry. The lowering passes map `relax.image.resize2d` and `relax.image.resize3d` to their respective TOPI tensor primitives.

---

## 2. Vision Operators: NMS, Bounding Box, and RoI

Vision operators process object detection and computer vision workloads. They include bounding box utilities, non-maximum suppression algorithms, multibox location transforms, and region-of-interest pooling.

### Non-Maximum Suppression (NMS) and Valid Counts
NMS variants filter and suppress redundant bounding boxes based on Intersection-over-Union (IoU) thresholds and score confidence thresholds.
- `get_valid_counts`: Scans anchor boxes against a `score_threshold`, filters valid boxes, and compacts them to the top of the tensor while tracking valid indices [python/tvm/topi/vision/nms.py:88-168]().
- `all_class_non_max_suppression` and `non_max_suppression`: Perform class-wise or global NMS suppression. During Relax legalization, dynamic output trimming is applied using `dynamic_strided_slice` to remove padding and retain only valid detections [python/tvm/relax/transform/legalize_ops/vision.py:29-114]().

### Multibox Transform and RoI Operations
- `multibox_transform_loc`: Decodes raw location predictions and anchor boxes using variances, clip bounds, and confidence thresholds [python/tvm/relax/transform/legalize_ops/vision.py:175-187]().
- `roi_pool` and `roi_align`: Extract fixed-size feature maps from regions of interest defined by bounding box coordinates [python/tvm/relax/transform/legalize_ops/vision.py:116-173]().

```mermaid
graph TD
    A["relax.vision.all_class_non_max_suppression"] --> B["topi.vision.all_class_non_max_suppression"]
    B --> C["TupleGetItem (indices, count)"]
    C --> D["relax.op.dynamic_strided_slice"]
    D --> E["Trimmed Detection Output"]
    
    F["relax.vision.get_valid_counts"] --> G["topi.vision.get_valid_counts"]
    H["relax.vision.roi_pool"] --> I["topi.vision.roi_pool"]
    J["relax.vision.multibox_transform_loc"] --> K["topi.vision.multibox_transform_loc"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
**Sources:** `python/tvm/relax/transform/legalize_ops/vision.py:29-187()`, `python/tvm/topi/vision/nms.py:88-168()`

---

## 3. TOPI Vision and Image Tensor Expressions

TOPI provides schedulable tensor expressions for image and vision routines, making use of `IRBuilder`, parallel loops (`T.parallel`), serial sweeps (`T.serial`), and explicit tensor stores (`T.tensor_store`) [python/tvm/topi/vision/nms.py:40-86]().

### Integration Pipeline Diagram
The following diagram connects natural language operator concepts to their corresponding code entities in the TVM codebase:

```mermaid
graph TD
    NL_Resize[""Image Resize (2D/3D)""] --> Entity_ResizePy[""python/tvm/relax/op/image/image.py:resize2d""]
    NL_Resize --> Entity_ResizeCC[""src/relax/op/image/resize.cc:Resize2DAttrs""]
    
    NL_NMS[""Non-Maximum Suppression""] --> Entity_NMSLegal[""python/tvm/relax/transform/legalize_ops/vision.py:_all_class_non_max_suppression""]
    NL_NMS --> Entity_NMSCore[""python/tvm/topi/vision/nms.py:get_valid_counts""]

    NL_ROI[""Region of Interest Pool""] --> Entity_ROILegal[""python/tvm/relax/transform/legalize_ops/vision.py:_roi_pool""]
    
    Entity_ResizePy --> Entity_Legalize[""relax.transform.LegalizeOps""]
    Entity_NMSLegal --> Entity_Legalize

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
**Sources:** `python/tvm/relax/op/image/image.py:40-150()`, `src/relax/op/image/resize.cc:38-77()`, `python/tvm/relax/transform/legalize_ops/vision.py:29-114()`, `python/tvm/topi/vision/nms.py:88-168()`

---

# Page: TOPI — TVM Operator Inventory

# TOPI — TVM Operator Inventory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/topi/nn/rms_norm.h](include/tvm/topi/nn/rms_norm.h)
- [python/tvm/relax/transform/legalize_ops/grad.py](python/tvm/relax/transform/legalize_ops/grad.py)
- [python/tvm/topi/gpu/scan.py](python/tvm/topi/gpu/scan.py)
- [python/tvm/topi/gpu/scatter_elements.py](python/tvm/topi/gpu/scatter_elements.py)
- [python/tvm/topi/gpu/scatter_nd.py](python/tvm/topi/gpu/scatter_nd.py)
- [python/tvm/topi/gpu/sort.py](python/tvm/topi/gpu/sort.py)
- [python/tvm/topi/index_put.py](python/tvm/topi/index_put.py)
- [python/tvm/topi/nn/__init__.py](python/tvm/topi/nn/__init__.py)
- [python/tvm/topi/nn/rms_norm.py](python/tvm/topi/nn/rms_norm.py)
- [python/tvm/topi/scan.py](python/tvm/topi/scan.py)
- [python/tvm/topi/scatter.py](python/tvm/topi/scatter.py)
- [python/tvm/topi/scatter_elements.py](python/tvm/topi/scatter_elements.py)
- [python/tvm/topi/searchsorted.py](python/tvm/topi/searchsorted.py)
- [python/tvm/topi/signal.py](python/tvm/topi/signal.py)
- [python/tvm/topi/sparse_reshape.py](python/tvm/topi/sparse_reshape.py)
- [python/tvm/topi/testing/__init__.py](python/tvm/topi/testing/__init__.py)
- [python/tvm/topi/testing/rms_norm_python.py](python/tvm/topi/testing/rms_norm_python.py)
- [python/tvm/topi/vision/nms.py](python/tvm/topi/vision/nms.py)
- [python/tvm/topi/vision/nms_util.py](python/tvm/topi/vision/nms_util.py)
- [src/topi/nn.cc](src/topi/nn.cc)

</details>



## Purpose and Scope

TOPI (TVM Operator Inventory) is TVM's comprehensive operator library that provides reusable compute declarations and optimized schedules for common operations in machine learning and tensor computation. TOPI sits between high-level operator APIs and low-level code generation, offering both generic implementations and hardware-specific optimizations.

This document covers:
- TOPI's package organization, distinguishing between generic schedules and backend-specific schedules (CPU, GPU).
- Specialized tensor operators including sort, scan, searchsorted, scatter, gather, and index_put.
- Vision operators such as non-maximum suppression (NMS) and ROI pooling utilities.
- Testing and reference implementations used to verify correctness.

Sources: [python/tvm/topi/__init__.py:1-63](), [python/tvm/topi/nn/__init__.py:1-57]()

## Architecture Overview & Generic vs Backend-Specific Schedules

TOPI follows a layered design where compute declarations are completely decoupled from schedule implementations. This allows a single compute description (written via Tensor Expression or TIRx builders) to be mapped to multiple hardware targets using different schedule strategies.

### Generic vs Backend-Specific Organization

- **Generic Schedules (`topi/` root):** Provide portable fallback implementations using standard loops, serial blocks, or basic parallel constructs that can run on any backend supporting TIR lowering.
- **Backend-Specific Schedules (`topi/gpu/`, `topi/x86/`, `topi/arm_cpu/`):** Implement target-specific optimizations such as thread-level synchronization, shared memory staging, warp-level reductions, and hardware intrinsic mappings.

Title: TOPI Architecture and Schedule Dispatch Flow
```mermaid
graph TB
    subgraph "Operator Entry"
        TopLevel["topi.compute<br/>python/tvm/topi/"]
    end
    
    subgraph "Schedule Selection"
        GenericSched["Generic Schedule<br/>python/topi/gpu/scan.py"]
        GPUSched["GPU Specific Schedule<br/>python/tvm/topi/gpu/sort.py"]
    end
    
    subgraph "IR & Code Generation"
        IRBuild["IRBuilder / TIRx<br/>tvm_tirx.script.ir_builder"]
        Lower["Lower to PrimFunc<br/>src/te/operation/create_primfunc.cc"]
    end
    
    TopLevel --> GenericSched
    TopLevel --> GPUSched
    GenericSched --> IRBuild
    GPUSched --> IRBuild
    IRBuild --> Lower
```

Sources: [python/tvm/topi/gpu/sort.py:44-80](), [python/tvm/topi/gpu/scan.py:58-82](), [src/te/operation/create_primfunc.cc:48-93]()

## Sort, Scan, and Searchsorted Operators

TOPI provides complex algorithmic tensor primitives that require parallel prefix sweeps, sorting networks, or binary search routines.

### GPU Sort Implementation
The GPU sort implementation uses multi-threaded entry points and odd-even sorting routines over shared memory blocks. `_sort_init` initializes output buffers and coordinates thread blocks across axes [python/tvm/topi/gpu/sort.py:44-80](), while `_odd_even_sort` executes parallel sorting phases utilizing local/shared scratch pads [python/tvm/topi/gpu/sort.py:89-178]().

### Parallel Scan
The scan module provides parallel prefix scan operations (such as exclusive prefix sum). `exclusive_scan_ir` builds low-level IR for 2D inputs along the innermost axis, handling up-sweep parallel reduction phases using thread-level synchronization [python/tvm/topi/gpu/scan.py:58-162]().

### Searchsorted
`searchsorted` performs binary search across sorted tensors to locate insertion points, utilizing helper routines like `binary_search` [python/tvm/topi/searchsorted.py:1-77]().

Title: Natural Language to Code Entity Mapping for Sort and Scan
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        C1["GPU Odd-Even Sort"]
        C2["Exclusive Prefix Scan"]
        C3["Binary Search Insertion"]
    end

    subgraph "Code Entities (Python)"
        E1["topi.gpu.sort._odd_even_sort<br/>python/tvm/topi/gpu/sort.py"]
        E2["topi.gpu.scan.exclusive_scan_ir<br/>python/tvm/topi/gpu/scan.py"]
        E3["topi.searchsorted.binary_search<br/>python/tvm/topi/searchsorted.py"]
    end

    C1 --> E1
    C2 --> E2
    C3 --> E3
```

Sources: [python/tvm/topi/gpu/sort.py:44-178](), [python/tvm/topi/gpu/scan.py:58-162](), [python/tvm/topi/searchsorted.py:1-77]()

## Scatter, Gather, and Index Manipulation Operators

Index manipulation and sparse operations are critical for embedding lookups and dynamic tensor updates.

### Scatter and ScatterElements
- **`scatter_nd`**: Scatters updates into a base tensor given multi-dimensional indices according to a specified `mode` (`update`, `add`, `mul`, `min`, `max`) [python/tvm/topi/scatter.py:57-166]().
- **`scatter_elements`**: Scatters elements along a specific `axis`, mapping input indices to output storage using reduction functions [python/tvm/topi/scatter_elements.py:28-184]().

### IndexPut
`index_put` modifies a tensor at specified index tensors, supporting broadcasting rules and an `accumulate` flag for additive updates [python/tvm/topi/index_put.py:28-169]().

Title: Natural Language to Code Entity Mapping for Scatter and Index Ops
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        C1["Scatter ND Multidimensional"]
        C2["Scatter Elements Along Axis"]
        C3["Index Put with Accumulation"]
    end

    subgraph "Code Entities (Python)"
        E1["topi.scatter_nd<br/>python/tvm/topi/scatter.py"]
        E2["topi.scatter_elements<br/>python/tvm/topi/scatter_elements.py"]
        E3["topi.index_put<br/>python/tvm/topi/index_put.py"]
    end

    C1 --> E1
    C2 --> E2
    C3 --> E3
```

Sources: [python/tvm/topi/scatter.py:57-166](), [python/tvm/topi/scatter_elements.py:28-184](), [python/tvm/topi/index_put.py:28-169]()

## Vision Operators and NMS Utilities

The `topi.vision` package implements specialized computer vision kernels such as Non-Maximum Suppression (NMS), ROI pooling, and bounding box validation.

### Valid Counts and NMS
- **`get_valid_counts`**: Filters bounding boxes using a score threshold and compacts valid boxes to the top of the tensor [python/tvm/topi/vision/nms.py:40-88]().
- **`calculate_overlap` & `binary_search`**: Helper functions in `nms_util.py` compute intersection-over-union (IoU) overlap ratios and binary search thresholds for object detection pipelines [python/tvm/topi/vision/nms_util.py:48-86]().

Sources: [python/tvm/topi/vision/nms.py:40-88](), [python/tvm/topi/vision/nms_util.py:48-86]()

## Testing and Reference Implementations

TOPI includes a comprehensive testing subpackage (`tvm.topi.testing`) providing pure Python and NumPy-based reference implementations for operators. These reference functions are used across unit tests to validate the correctness of TE compute declarations and compiled TIR kernels.

### Key Reference Modules
| Reference Utility | Source File | Purpose |
|----------------|-------------|---------|
| `conv2d_nchw_python` | `python/tvm/topi/testing/conv2d_nchw_python.py` | Reference NCHW 2D convolution |
| `softmax_python` | `python/tvm/topi/testing/softmax_python.py` | Reference softmax and log-softmax |
| `gather_python` | `python/tvm/topi/testing/gather_python.py` | Reference tensor gathering |
| `non_max_suppression_python` | `python/tvm/topi/testing/nms_python.py` | Reference NMS object detection |
| `attention_python` | `python/tvm/topi/testing/attention_python.py` | Reference attention mechanism |

Sources: [python/tvm/topi/testing/__init__.py:24-80]()

---

# Page: Legalization of Relax Ops

# Legalization of Relax Ops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/op/linear_algebra.py](python/tvm/relax/op/linear_algebra.py)
- [python/tvm/relax/op/unary.py](python/tvm/relax/op/unary.py)
- [python/tvm/relax/transform/legalize_ops/__init__.py](python/tvm/relax/transform/legalize_ops/__init__.py)
- [python/tvm/relax/transform/legalize_ops/common.py](python/tvm/relax/transform/legalize_ops/common.py)
- [python/tvm/relax/transform/legalize_ops/datatype.py](python/tvm/relax/transform/legalize_ops/datatype.py)
- [python/tvm/relax/transform/legalize_ops/linear_algebra.py](python/tvm/relax/transform/legalize_ops/linear_algebra.py)
- [python/tvm/relax/transform/legalize_ops/statistical.py](python/tvm/relax/transform/legalize_ops/statistical.py)
- [python/tvm/relax/transform/legalize_ops/unary.py](python/tvm/relax/transform/legalize_ops/unary.py)
- [src/relax/op/tensor/linear_algebra.h](src/relax/op/tensor/linear_algebra.h)
- [src/relax/op/tensor/unary.cc](src/relax/op/tensor/unary.cc)
- [src/relax/op/tensor/unary.h](src/relax/op/tensor/unary.h)
- [src/relax/transform/legalize_ops.cc](src/relax/transform/legalize_ops.cc)
- [tests/python/relax/test_op_linear_algebra.py](tests/python/relax/test_op_linear_algebra.py)
- [tests/python/relax/test_op_unary.py](tests/python/relax/test_op_unary.py)
- [tests/python/relax/test_transform_legalize_ops.py](tests/python/relax/test_transform_legalize_ops.py)
- [tests/python/relax/test_transform_legalize_ops_search_statistical.py](tests/python/relax/test_transform_legalize_ops_search_statistical.py)
- [tests/python/relax/test_transform_legalize_ops_unary.py](tests/python/relax/test_transform_legalize_ops_unary.py)

</details>



## Purpose and Scope
Operator legalization in TVM serves as a critical transformation phase bridging high-level, semantic Relax operators (`relax.op`, such as `R.add`, `R.matmul`, or `R.sum`) and low-level schedulable TensorIR (`s_tir` / `tirx`) functions. High-level Relax operators describe computations declaratively with abstract shapes and types. The legalization pass (`LegalizeOps`) converts these abstract operator calls into explicit `relax.call_tir` expressions invoking generated, private low-level tensor-level functions that utilize TVM Operator Inventory (`TOPI`) and Tensor Expression (`TE`) implementations [src/relax/transform/legalize_ops.cc:20-24]().

---

## 1. The `LegalizeOps` C++ Pass and `LegalizeMutator`
The core logic of operator legalization is implemented in C++ within the Relax transformation subsystem. The primary pass entry point is `LegalizeOps`, which orchestrates expression tree rewriting via `LegalizeMutator` [src/relax/transform/legalize_ops.cc:72-113]().

### Key Data Structures and Functions
* `tvm::relax::transform::LegalizeOps`: The pass constructor accepts a map of custom legalization overrides, skipped operator names, and warning toggles.
* `LegalizeMutator`: Inherits from `ExprMutator` [src/relax/transform/legalize_ops.cc:72()] to traverse all Relax functions in an `IRModule` [src/relax/transform/legalize_ops.cc:89-96](). It queries operator attributes (specifically `FLegalize`) registered in the FFI registry.
* `KnowAllShapeValues(const Type& ty)`: Validates whether a tensor, shape, or tuple type contains fully-known static or symbolically evaluated shape dimensions before attempting legalization [src/relax/transform/legalize_ops.cc:57-70]().
* `WrapPureCondition` & `WrapPureCall`: Manages function purity semantics [src/relax/transform/legalize_ops.cc:118-156](). If an original high-level operator is pure (`relax.op_attr::kPurity`), but its legalized counterpart lowers into a form that might violate dataflow block purity rules, the mutator wraps the resulting expression inside a `relax.call_pure_packed` or appropriate pure wrapper [src/relax/transform/legalize_ops.cc:141-156]().

```mermaid
graph TD
    A["IRModule"] --> B["LegalizeOps"]
    B --> C["LegalizeMutator::Transform"]
    C --> D["ExprMutator::VisitExpr"]
    D --> E{"Has FLegalize attr?"}
    E -->|Yes| F["Invoke Python Legalize Func"]
    E -->|No| G["Keep Original Call"]
    F --> H["Emit call_tir + TIR Function"]
    H --> I["DeadCodeElimination & ConvertSSA"]
    I --> J["Legalized IRModule"]

    subgraph Sources
        S1["src/relax/transform/legalize_ops.cc:72-113"]
    end
```
Sources: [src/relax/transform/legalize_ops.cc:72-113]()

---

## 2. Python Legalization Registry and Module Organization
While the pass driver is implemented in C++, the mapping rules from Relax operators to TOPI/TE expressions reside in Python under `python/tvm/relax/transform/legalize_ops/` [python/tvm/relax/transform/legalize_ops/__init__.py:1-39](). 

The package is partitioned into functional operator families:
* `unary.py`: Element-wise arithmetic, trigonometric, and activation functions (e.g., `relax.abs`, `relax.exp`, `relax.erf`) [python/tvm/relax/transform/legalize_ops/unary.py:1-72]().
* `binary.py`: Element-wise binary operations with broadcast handling.
* `linear_algebra.py`: Matrix multiplication (`relax.matmul`), einsum, and tensor outer products [python/tvm/relax/transform/legalize_ops/linear_algebra.py:30-160]().
* `statistical.py`: Reductions and statistical aggregations (`relax.sum`, `relax.mean`, `relax.variance`, `relax.std`, `relax.median`) [python/tvm/relax/transform/legalize_ops/statistical.py:1-181]().
* Other families cover `nn`, `image`, `index`, `manipulate`, `qdq`, and `vision`.

### Registration Mechanism
Operators are registered using the `register_legalize` utility [python/tvm/relax/transform/legalize_ops/common.py](), which binds an FFI operator name (e.g., `"relax.matmul"`) to a callback taking a `BlockBuilder` and a `Call` expression [python/tvm/relax/transform/legalize_ops/linear_algebra.py:30-31]().

```mermaid
graph TD
    K["relax.op.matmul"] --> L["register_legalize relax.matmul"]
    L --> M["_matmul BlockBuilder, Call"]
    M --> N["te_matmul TE Compute Function"]
    N --> O["bb.call_te topi/te"]
    O --> P["Generated S-TIR Function & call_tir"]

    subgraph Sources
        S2["python/tvm/relax/transform/legalize_ops/linear_algebra.py:30-125"]
    end
```
Sources: [python/tvm/relax/transform/legalize_ops/linear_algebra.py:30-125]()

---

## 3. Operator Family Legalization Details

### 3.1 Unary Operators
Unary operators are typically mapped using `_call_topi_without_attr` or customized TE builders [python/tvm/relax/transform/legalize_ops/unary.py:25-72](). For instance, `relax.erf` handles precision-specific casting for `float16` by casting to `float32` before invoking `topi.erf`:

```python
@register_legalize("relax.erf")
def _erf(bb: BlockBuilder, call: Call) -> Expr:
    def te_erf(x: te.Tensor):
        dtype = x.dtype
        if dtype == "float16":
            erf = topi.math.cast(topi.erf(topi.math.cast(x, "float32")), "float16")
        else:
            erf = topi.erf(x)
        return erf
    return bb.call_te(te_erf, call.args[0], function_name_hint="erf")
```
*(Reference: [python/tvm/relax/transform/legalize_ops/unary.py:62-72]())*

Sources: [python/tvm/relax/transform/legalize_ops/unary.py:1-72]()

### 3.2 Linear Algebra Operators (`relax.matmul`)
Matrix multiplication handles multidimensional broadcasting, dynamic shapes, and scalar reductions through custom TE compute blocks [python/tvm/relax/transform/legalize_ops/linear_algebra.py:30-125](). If input shapes have zero dimension, it short-circuits to a constant tensor [python/tvm/relax/transform/legalize_ops/linear_algebra.py:59-64](); otherwise, it constructs a reduction axis `k` over the inner contraction dimension [python/tvm/relax/transform/legalize_ops/linear_algebra.py:66-103]().

Sources: [python/tvm/relax/transform/legalize_ops/linear_algebra.py:30-125]()

### 3.3 Statistical and Reduction Operators
Statistical operations like `relax.mean`, `relax.variance`, and `relax.sum` normalize reduction axes and handle zero-dimensional reduction identity values [python/tvm/relax/transform/legalize_ops/statistical.py:32-76](). For example, `relax.sum` registers an identity of `0` [python/tvm/relax/transform/legalize_ops/statistical.py:181](), whereas `relax.prod` handles boolean versus numeric types [python/tvm/relax/transform/legalize_ops/statistical.py:177-180]().

Sources: [python/tvm/relax/transform/legalize_ops/statistical.py:32-181]()

---

## 4. Transformation Example (Before and After)

Below is an illustration of how a Relax module containing `R.where` is transformed by `LegalizeOps` into a `relax.call_tir` referencing a low-level schedulable TensorIR block (`Ts.sblock`) [tests/python/relax/test_transform_legalize_ops_search_statistical.py:31-60]().

### Before Legalization
```python
@tvm_tirx.script.ir_module
class Where:
    @R.function
    def main(condition: R.Tensor((3, 2, 1), "bool"), x: R.Tensor((2, 3), "float32"), y: R.Tensor((2, 1), "float32")) -> R.Tensor((3, 2, 3), "float32"):
        gv: R.Tensor((3, 2, 3), "float32") = R.where(condition, x, y)
        return gv
```
*(Reference: [tests/python/relax/test_transform_legalize_ops_search_statistical.py:31-39]())*

### After Legalization
```python
@tvm_tirx.script.ir_module
class Expected:
    @R.function
    def main(condition: R.Tensor((3, 2, 1), "bool"), x: R.Tensor((2, 3), "float32"), y: R.Tensor((2, 1), "float32")) -> R.Tensor((3, 2, 3), "float32"):
        gv = R.call_tir(Expected.where, (condition, x, y), ty_args=[R.Tensor((3, 2, 3), dtype="float32")])
        return gv

    @Ts.function(private=True)
    def where(rxplaceholder: T.Tensor((3, 2, 1), "bool"), rxplaceholder_1: T.Tensor((2, 3), "float32"), rxplaceholder_2: T.Tensor((2, 1), "float32"), T_where: T.Tensor((3, 2, 3), "float32")):
        T.func_attr({"tirx.noalias": True})
        for i0, i1, i2 in T.grid(3, 2, 3):
            with Ts.sblock("T_where"):
                ax0, ax1, ax2 = Ts.axis.remap("SSS", [i0, i1, i2])
                Ts.reads(rxplaceholder[ax0, ax1, 0], rxplaceholder_1[ax1, ax2], rxplaceholder_2[ax1, 0])
                Ts.writes(T_where[ax0, ax1, ax2])
                T_where[ax0, ax1, ax2] = T.Select(0 < T.Cast("int64", rxplaceholder[ax0, ax1, 0]), rxplaceholder_1[ax1, ax2], rxplaceholder_2[ax1, 0])
```
*(Reference: [tests/python/relax/test_transform_legalize_ops_search_statistical.py:40-56]())*

Sources: [tests/python/relax/test_transform_legalize_ops_search_statistical.py:31-60]()

---

# Page: Frontend Systems

# Frontend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/frontend/__init__.py](python/tvm/relax/frontend/__init__.py)
- [python/tvm/relax/frontend/common.py](python/tvm/relax/frontend/common.py)
- [python/tvm/relax/frontend/nn/_tensor_op.py](python/tvm/relax/frontend/nn/_tensor_op.py)
- [python/tvm/relax/frontend/torch/dynamo.py](python/tvm/relax/frontend/torch/dynamo.py)
- [python/tvm/topi/nn/pad.py](python/tvm/topi/nn/pad.py)
- [python/tvm/topi/utils.py](python/tvm/topi/utils.py)
- [tests/python/relax/test_frontend_common.py](tests/python/relax/test_frontend_common.py)
- [tests/python/relax/test_frontend_dynamo.py](tests/python/relax/test_frontend_dynamo.py)
- [tests/python/relax/test_frontend_nn_tensor.py](tests/python/relax/test_frontend_nn_tensor.py)
- [tests/python/relax/test_vm_builtin.py](tests/python/relax/test_vm_builtin.py)

</details>



This page provides a high-level overview of TVM's frontend systems responsible for importing models from various deep learning frameworks into TVM's intermediate representations, primarily Relax IR. Frontends are the initial stage of the TVM compilation pipeline, translating framework-specific model formats and operators into TVM's IR form for subsequent optimization and code generation.

## Overview

Frontend systems bridge external machine learning frameworks such as PyTorch, ONNX, TensorFlow, TFLite, and native Python definitions with TVM's internal IR. They parse model definitions, extract and convert parameters, and map framework-specific operators to TVM operators, enabling a unified compilation and optimization flow within TVM.

The frontends aim to support rich model constructs, dynamic shapes, control flow, and symbolic dimension handling, ensuring faithful model representation in Relax IR.

### Diagram: High-Level Frontend Flow Linking External Models to Relax IR

```mermaid
flowchart TB
    subgraph "ExternalFrameworks"
        "PyTorchModel"["PyTorch Model"]
        "ONNXModel"["ONNX Model"]
        "TFLiteModel"["TFLite Model"]
        "StableHLOModel"["StableHLO Model"]
    end

    subgraph "FrontendEntryPoints"
        "from_fx"["from_fx()"]
        "from_exported_program"["from_exported_program()"]
        "relax_dynamo"["relax_dynamo()"]
        "from_onnx"["from_onnx()"]
        "from_tflite"["from_tflite()"]
        "nn_Module"["nn.Module Frontend"]
    end

    subgraph "IR"
        "RelaxIR"["Relax Intermediate Representation"]
        "TensorIR"["Tensor IR (TIR)"]
    end

    "PyTorchModel" --> "from_fx"
    "PyTorchModel" --> "from_exported_program"
    "PyTorchModel" --> "relax_dynamo"
    "ONNXModel" --> "from_onnx"
    "TFLiteModel" --> "from_tflite"
    "nn_Module" --> "RelaxIR"

    "from_fx" --> "RelaxIR"
    "from_exported_program" --> "RelaxIR"
    "relax_dynamo" --> "RelaxIR"
    "from_onnx" --> "RelaxIR"
    "from_tflite" --> "RelaxIR"

    "RelaxIR" --> "TensorIR"
```

Sources: [python/tvm/relax/frontend/torch/fx_translator.py:20-32](), [python/tvm/relax/frontend/torch/dynamo.py:41-110](), [python/tvm/relax/frontend/onnx/onnx_frontend.py:18-37]()

## Subsystems and Their Relationships

TVM provides several specialized frontends tailored for different model formats and frameworks. Most convert models to Relax IR, serving as a common graphical IR for subsequent compilation passes.

Below is an outline mapping system names to specific code entities across the codebase:

### Diagram: Key Frontend Systems Mapped to Code Entities

```mermaid
graph TD
    "TorchFXImporter"["TorchFXImporter\npython/tvm/relax/frontend/torch/fx_translator.py"]
    "ExportedProgramImporter"["ExportedProgramImporter\npython/tvm/relax/frontend/torch/exported_program_translator.py"]
    "RelaxDynamo"["relax_dynamo\npython/tvm/relax/frontend/torch/dynamo.py"]
    "OnnxFrontend"["OnnxFrontend\npython/tvm/relax/frontend/onnx/onnx_frontend.py"]
    "NNModuleFrontend"["nn.Module\npython/tvm/relax/frontend/nn"]
    "CommonFrontend"["Frontend Common\npython/tvm/relax/frontend/common.py"]

    "TorchFXImporter" -->|Imports via FX trace| "RelaxIR"["Relax IR Module"]
    "ExportedProgramImporter" -->|Imports via ExportedProgram| "RelaxIR"
    "RelaxDynamo" -->|Captures subgraphs via torch.compile| "RelaxIR"
    "OnnxFrontend" -->|Imports ONNX ModelProto| "RelaxIR"
    "NNModuleFrontend" -->|Direct Python model API| "RelaxIR"
    "CommonFrontend" -->|Provides autopad and detach_params| "RelaxIR"
```

Sources: [python/tvm/relax/frontend/torch/fx_translator.py:31-40](), [python/tvm/relax/frontend/torch/dynamo.py:41-150](), [python/tvm/relax/frontend/onnx/onnx_frontend.py:22-37](), [python/tvm/relax/frontend/common.py:26-129]()

---

## Frontend Modules Overview

### PyTorch Frontend

TVM supports PyTorch model import through multiple mechanisms:
- **FX Importer (`from_fx`)**: Translates PyTorch models symbolically traced with `torch.fx` into Relax IR [python/tvm/relax/frontend/torch/fx_translator.py:31-32]().
- **ExportedProgram Importer (`from_exported_program`)**: Handles models exported via the PyTorch `torch.export` API.
- **Dynamo Backend (`relax_dynamo`)**: Integrates with PyTorch's `torch.compile` infrastructure to capture and compile subgraphs dynamically [python/tvm/relax/frontend/torch/dynamo.py:41-150]().

For detailed design and usage, see [PyTorch Frontend](#4.1).

### ONNX Frontend

The ONNX frontend parses ONNX `ModelProto` objects and converts them into equivalent Relax functions using `from_onnx` [python/tvm/relax/frontend/onnx/onnx_frontend.py:22-37](). It utilizes versioned operator converters and parses symbolic dimension names into `tvm_tirx.tirx.Var` [python/tvm/relax/frontend/onnx/onnx_frontend.py:162-177]().

For comprehensive details, see [ONNX Frontend](#4.2).

### TFLite and Other Frontends

TVM provides importers for TensorFlow Lite (`from_tflite`), parsing operator converters, handling flexbuffer decoding, and managing quantization parameters. It also includes support for StableHLO and shared frontend utilities [python/tvm/relax/frontend/common.py:1-129]().

Refer to [TFLite and Other Frontends](#4.3) for implementation details.

### nn.Module Frontend

The Relax `nn.Module` frontend (`relax.frontend.nn`) allows defining models directly in TVM using a PyTorch-like Python API with `Tensor`, `Parameter`, and built-in layers [tests/python/relax/test_frontend_nn_tensor.py:26-36](). It also supports advanced LLM modules and paged KV cache implementations.

Details on this frontend's API can be found in [nn.Module Frontend](#4.4).

### Hybrid Python Modules (BasePyModule)

TVM supports mixing Python functions with TIR/Relax functions via `BasePyModule` and the `relax_to_pyfunc` converter, allowing seamless embedding of custom Python execution logic within compiled Relax graphs.

For details, see [Hybrid Python Modules (BasePyModule)](#4.5).

---

## Common Frontend Themes and Concepts

### BlockBuilder-based Construction
All Relax frontends use the `relax.BlockBuilder` API to incrementally build IR modules, ensuring structural validity and dataflow block emission [tests/python/relax/test_frontend_common.py:47-66]().

### Operator Conversion Maps
Importers maintain conversion dictionaries mapping framework operators to Relax/TOPI equivalents, handling data type promotions and special cases [python/tvm/relax/frontend/torch/dynamo.py:41-110]().

### Parameter Management
Utilities such as `detach_params` enable separating model graphs from parameter tensors so they can be bound as constants or constants-as-inputs [python/tvm/relax/frontend/common.py:26-57]().

### Autopadding and Layout Handling
Shared helpers like `autopad` compute dynamic input padding based on kernel shape, strides, and dilations, lowering directly to `topi.nn.pad` or mirror/replicate padding [python/tvm/relax/frontend/common.py:60-129]().

---

## Available Child Pages

- [PyTorch Frontend](#4.1) — Document from_exported_program, from_fx, the shared BaseFXGraphImporter, convert maps, and the Dynamo backend.
- [ONNX Frontend](#4.2) — Document from_onnx: the OnnxOpConverter versioned converter system, dynamic shape handling, and operator coverage.
- [TFLite and Other Frontends](#4.3) — Document from_tflite (OperatorConverter, flexbuffer decoding, quantization) and the stablehlo frontend, plus shared frontend/common utilities.
- [nn.Module Frontend](#4.4) — Document relax.frontend.nn: Module/Tensor/Parameter abstractions, built-in layers, ModuleSpec, Exporter, extern modules and JIT.
- [Hybrid Python Modules (BasePyModule)](#4.5) — Document BasePyModule and the mixing of Python functions with TIR/Relax functions including the relax_to_pyfunc converter.

---

# Sources
- [python/tvm/relax/frontend/torch/fx_translator.py:20-40]()
- [python/tvm/relax/frontend/torch/dynamo.py:41-150]()
- [python/tvm/relax/frontend/onnx/onnx_frontend.py:18-37]()
- [python/tvm/relax/frontend/common.py:26-129]()
- [tests/python/relax/test_frontend_common.py:47-66]()
- [tests/python/relax/test_frontend_nn_tensor.py:26-36]()

---

# Page: PyTorch Frontend

# PyTorch Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/frontend/__init__.py](python/tvm/relax/frontend/__init__.py)
- [python/tvm/relax/frontend/common.py](python/tvm/relax/frontend/common.py)
- [python/tvm/relax/frontend/nn/_tensor_op.py](python/tvm/relax/frontend/nn/_tensor_op.py)
- [python/tvm/relax/frontend/torch/base_fx_graph_translator.py](python/tvm/relax/frontend/torch/base_fx_graph_translator.py)
- [python/tvm/relax/frontend/torch/dynamo.py](python/tvm/relax/frontend/torch/dynamo.py)
- [python/tvm/relax/frontend/torch/exported_program_translator.py](python/tvm/relax/frontend/torch/exported_program_translator.py)
- [python/tvm/relax/frontend/torch/fx_translator.py](python/tvm/relax/frontend/torch/fx_translator.py)
- [python/tvm/topi/nn/pad.py](python/tvm/topi/nn/pad.py)
- [python/tvm/topi/utils.py](python/tvm/topi/utils.py)
- [tests/python/relax/test_frontend_common.py](tests/python/relax/test_frontend_common.py)
- [tests/python/relax/test_frontend_dynamo.py](tests/python/relax/test_frontend_dynamo.py)
- [tests/python/relax/test_frontend_from_exported_program.py](tests/python/relax/test_frontend_from_exported_program.py)
- [tests/python/relax/test_frontend_from_fx.py](tests/python/relax/test_frontend_from_fx.py)
- [tests/python/relax/test_frontend_nn_tensor.py](tests/python/relax/test_frontend_nn_tensor.py)
- [tests/python/relax/test_vm_builtin.py](tests/python/relax/test_vm_builtin.py)

</details>



## Purpose and Scope

The PyTorch Frontend provides comprehensive functionality to import PyTorch models into TVM's Relax intermediate representation (IR) for compilation, optimization, and code generation. This page documents the core translation pipeline from PyTorch graph representations—specifically `torch.export` (`ExportedProgram`) and PyTorch FX graphs (`fx.GraphModule`)—to Relax IR via `from_exported_program()` [python/tvm/relax/frontend/torch/exported_program_translator.py]() and `from_fx()` [python/tvm/relax/frontend/torch/fx_translator.py](), the shared `BaseFXGraphImporter` class [python/tvm/relax/frontend/torch/base_fx_graph_translator.py](), convert maps, and the `relax_dynamo` backend integration for `torch.compile` [python/tvm/relax/frontend/torch/dynamo.py]().

## Architecture Overview and Importer Class Hierarchy

The PyTorch frontend relies on an inheritance hierarchy rooted in `BaseFXGraphImporter`, which standardizes environment tracking, parameter management, shape resolution, and block building across different PyTorch graph representations.

Title: "PyTorch Frontend Importer Class Hierarchy and Code Entities"
```mermaid
classDiagram
    class BaseFXGraphImporter {
        +dict env
        +dict params
        +relax.BlockBuilder block_builder
        +dict convert_map
        +__init__()
        +update_convert_map()
        +_convert_data_type()
        +shape_of()
    }
    class ExportedProgramImporter {
        +_convert_pytorch_tensor_to_tvm()
        +_batch_norm()
        +_sqrt()
    }
    class TorchFXImporter {
        +dict named_modules
        +str default_image_layout
        +_fetch_attr()
        +_conv2d_module()
    }
    BaseFXGraphImporter <|-- ExportedProgramImporter : "python/tvm/relax/frontend/torch/exported_program_translator.py"
    BaseFXGraphImporter <|-- TorchFXImporter : "python/tvm/relax/frontend/torch/fx_translator.py"
```
Sources: [python/tvm/relax/frontend/torch/base_fx_graph_translator.py:61-77](), [python/tvm/relax/frontend/torch/exported_program_translator.py:44-45](), [python/tvm/relax/frontend/torch/fx_translator.py:31-32]()

## Import Entry Points: `from_exported_program` and `from_fx`

The frontend exposes two primary user-facing entry points that convert PyTorch graph structures into Relax IRModules:

1. **`from_exported_program`**: Takes a PyTorch `ExportedProgram` (produced by `torch.export.export()`) and translates its functional ATen operators into Relax instructions via `ExportedProgramImporter` [tests/python/relax/test_frontend_from_exported_program.py:52-60]().
2. **`from_fx`**: Takes an `torch.fx.GraphModule` (produced by `torch.fx.symbolic_trace` or custom transformations) and translates it via `TorchFXImporter` [python/tvm/relax/frontend/torch/fx_translator.py:31-32](), [tests/python/relax/test_frontend_from_fx.py:37-39]().

Title: "Data Flow from PyTorch Graph Representations to Relax IR"
```mermaid
graph TD
    PT["PyTorch Model nn.Module"] -->|torch.export.export()| EP["ExportedProgram"]
    PT -->|fx.symbolic_trace()| FX["torch.fx.GraphModule"]
    
    EP -->|from_exported_program()| EPI["ExportedProgramImporter<br/>python/tvm/relax/frontend/torch/exported_program_translator.py"]
    FX -->|from_fx()| FXI["TorchFXImporter<br/>python/tvm/relax/frontend/torch/fx_translator.py"]
    
    EPI -->|Shared Logic| BFGI["BaseFXGraphImporter<br/>python/tvm/relax/frontend/torch/base_fx_graph_translator.py"]
    FXI -->|Shared Logic| BFGI
    
    BFGI --> BB["relax.BlockBuilder"]
    BB --> RM["tvm_tirx.IRModule (Relax)"]
```
Sources: [python/tvm/relax/frontend/torch/exported_program_translator.py:44-46](), [python/tvm/relax/frontend/torch/fx_translator.py:31-33](), [python/tvm/relax/frontend/torch/base_fx_graph_translator.py:61-77]()

## Shared `BaseFXGraphImporter` and Translation Infrastructure

The `BaseFXGraphImporter` base class provides foundational utilities for translating nodes in an FX graph to Relax expressions:

- **`self.env`**: A dictionary mapping `torch.fx.Node` instances to translated `relax.Expr` variables within the block builder context [python/tvm/relax/frontend/torch/base_fx_graph_translator.py:71-71]().
- **`self.params`**: A dictionary mapping PyTorch model parameters (`torch.Tensor`) to their Relax representations [python/tvm/relax/frontend/torch/base_fx_graph_translator.py:72-72]().
- **`self.block_builder`**: An instance of `relax.BlockBuilder` used to emit dataflow blocks, variables, and function definitions [python/tvm/relax/frontend/torch/base_fx_graph_translator.py:73-73]().
- **`self.convert_map`**: A mapping from operator targets or module types to conversion callables (`Callable[[fx.Node], relax.Var]`) [python/tvm/relax/frontend/torch/base_fx_graph_translator.py:74-76]().
- **`_convert_data_type()`**: Converts PyTorch scalar types (e.g., `torch.float32`, `torch.int64`, string equivalents) to TVM dtype strings (`"float32"`, `"int64"`, etc.) [python/tvm/relax/frontend/torch/base_fx_graph_translator.py:92-135]().

Sources: [python/tvm/relax/frontend/torch/base_fx_graph_translator.py:61-142]()

## Convert Maps and Operator Translation

Operators are translated by looking up the FX node target in `self.convert_map`. The mapping connects PyTorch ATen operators and modules to Relax operators (`relax.op.*`).

| PyTorch Operator Category | PyTorch Target Example | Relax Equivalent | Source / Implementation |
| :--- | :--- | :--- | :--- |
| Unary Elementwise | `torch.abs`, `torch.ops.aten.abs` | `R.abs` | [tests/python/relax/test_frontend_from_exported_program.py:98-127]() |
| Activation | `torch.ops.aten.gelu` | `R.nn.gelu` | [tests/python/relax/test_frontend_from_exported_program.py:113-113]() |
| Square Root | `torch.ops.aten.sqrt` | `R.sqrt` (with integer-to-float promotion) | [python/tvm/relax/frontend/torch/exported_program_translator.py:107-115]() |
| Convolution | `torch.nn.Conv1d` / `conv1d` | `R.nn.conv1d` | [tests/python/relax/test_frontend_from_fx.py:73-83]() |
| Batch Normalization | `_native_batch_norm_legit_no_training` | `R.nn.batch_norm` | [python/tvm/relax/frontend/torch/exported_program_translator.py:134-172]() |

Sources: [python/tvm/relax/frontend/torch/exported_program_translator.py:77-172](), [python/tvm/relax/frontend/torch/fx_translator.py:65-155](), [tests/python/relax/test_frontend_from_exported_program.py:98-127]()

## PyTorch Dynamo Backend (`relax_dynamo`)

TVM integrates directly with PyTorch's `torch.compile` infrastructure via the `relax_dynamo` backend [python/tvm/relax/frontend/torch/dynamo.py:41-53](). This backend intercepts compiled subgraphs, converts them via `from_fx`, optimizes them using Relax pass pipelines, builds them via `relax.build()`, and executes them through the Relax Virtual Machine.

Title: "Dynamo Backend Compilation and Execution Flow"
```mermaid
graph TD
    TC["torch.compile(model, backend=relax_dynamo())"] --> Dyn["Torch Dynamo Graph Capture"]
    Dyn --> GM["torch.fx.GraphModule & FakeTensors"]
    GM --> FXTrans["from_fx() in python/tvm/relax/frontend/torch/fx_translator.py"]
    FXTrans --> Mod["IRModule"]
    Mod --> Seq["tvm.relax.get_pipeline() Pass Pipeline"]
    Seq --> Build["relax.build() / relax_build"]
    Build --> VM["relax.VirtualMachine"]
    VM --> Exec["Execution & Return to PyTorch via FFI"]
```
Sources: [python/tvm/relax/frontend/torch/dynamo.py:41-149](), [tests/python/relax/test_frontend_dynamo.py:124-126]()

- **`relax_dynamo(pipeline=None)`**: Creates the backend callable [python/tvm/relax/frontend/torch/dynamo.py:41-53](). Accepts an optional custom optimization pass pipeline or uses the default Relax pipeline [python/tvm/relax/frontend/torch/dynamo.py:119-126]().
- **Dynamic Shape Support**: Extracts `torch.SymInt` instances from fake inputs and maps them to TVM `tir.Var` objects for dynamic shape compilation [python/tvm/relax/frontend/torch/dynamo.py:101-106]().
- **Subgraph Capture Utilities**: `dynamo_capture_subgraphs()` captures PyTorch models into standalone Relax `IRModule` instances with parameter detachment utilities (`detach_params`) [python/tvm/relax/frontend/torch/dynamo.py:153-174](), [python/tvm/relax/frontend/common.py:26-57]().

Sources: [python/tvm/relax/frontend/torch/dynamo.py:41-196](), [python/tvm/relax/frontend/common.py:26-57](), [tests/python/relax/test_frontend_dynamo.py:152-163]()

Sources: [tests/python/relax/test_frontend_from_exported_program.py](), [python/tvm/relax/frontend/torch/exported_program_translator.py](), [python/tvm/relax/frontend/torch/fx_translator.py](), [tests/python/relax/test_frontend_from_fx.py](), [python/tvm/relax/frontend/torch/base_fx_graph_translator.py](), [tests/python/relax/test_frontend_dynamo.py](), [python/tvm/relax/frontend/torch/dynamo.py](), [python/tvm/relax/frontend/common.py]()

---

# Page: ONNX Frontend

# ONNX Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/frontend/onnx/onnx_frontend.py](python/tvm/relax/frontend/onnx/onnx_frontend.py)
- [python/tvm/relax/op/image/__init__.py](python/tvm/relax/op/image/__init__.py)
- [python/tvm/relax/op/image/image.py](python/tvm/relax/op/image/image.py)
- [python/tvm/relax/transform/legalize_ops/image.py](python/tvm/relax/transform/legalize_ops/image.py)
- [src/relax/op/image/resize.cc](src/relax/op/image/resize.cc)
- [src/relax/op/image/resize.h](src/relax/op/image/resize.h)
- [tests/python/relax/test_frontend_onnx.py](tests/python/relax/test_frontend_onnx.py)
- [tests/python/relax/test_frontend_onnx_backend.py](tests/python/relax/test_frontend_onnx_backend.py)
- [tests/python/relax/test_op_image.py](tests/python/relax/test_op_image.py)
- [tests/python/relax/test_transform_legalize_ops_image.py](tests/python/relax/test_transform_legalize_ops_image.py)

</details>



## Purpose and Scope

This page documents the ONNX to Relax frontend importer implemented in `python/tvm/relax/frontend/onnx/onnx_frontend.py` [python/tvm/relax/frontend/onnx/onnx_frontend.py:18-37](). The ONNX frontend converts ONNX (Open Neural Network Exchange) models into TVM's Relax IR, providing first-class functions and symbolic shape handling. 

The importer provides a flexible operator conversion system with opset versioning support, dynamic shape parsing, constant folding, and parameter separation. By default, the importer retains dynamic shapes from ONNX models and resolves them to static shapes at compile time when possible.

**Sources:** [python/tvm/relax/frontend/onnx/onnx_frontend.py:18-37]()

## Architecture Overview

The following diagram bridges the natural language description of the ONNX import pipeline to the underlying code entities in `python/tvm/relax/frontend/onnx/onnx_frontend.py` [python/tvm/relax/frontend/onnx/onnx_frontend.py:20-37]() and `tests/python/relax/test_frontend_onnx.py` [tests/python/relax/test_frontend_onnx.py:148-155]().

```mermaid
graph TB
    subgraph "Code Entity Space: Importer Core"
        ModelProto["onnx.ModelProto"] --> FromOnnx["from_onnx()"]
        FromOnnx --> GraphBuilder["Graph Building & Initializer Parsing"]
        GraphBuilder --> ConverterMap["_get_converter_map()"]
        ConverterMap --> OpConverter["OnnxOpConverter._impl()"]
    end

    subgraph "Code Entity Space: Utilities"
        OpConverter --> GetType["get_type()"]
        OpConverter --> ParseShape["parse_shape_name()"]
        OpConverter --> GetConst["get_constant()"]
    end

    subgraph "Code Entity Space: IR Output"
        GraphBuilder --> RelaxIR["relax.IRModule"]
        RelaxIR --> RelaxFunc["relax.Function"]
        RelaxFunc --> Params["params attribute"]
    end
```

**Sources:** [python/tvm/relax/frontend/onnx/onnx_frontend.py:20-37](), [tests/python/relax/test_frontend_onnx.py:148-155]()

## Entry Point: `from_onnx` Function

The primary entry point for ONNX import is the `from_onnx` function defined in `python/tvm/relax/frontend/onnx/onnx_frontend.py`. It orchestrates the parsing of the ONNX protobuf model, constructs Relax graph nodes, manages weight initializers, and outputs an `IRModule`.

Key configuration arguments for `from_onnx`:
* `opset`: The ONNX opset version to target during operator conversion.
* `keep_params_in_input`: Whether model parameters are retained as explicit function arguments or separated into a parameter dictionary.

**Sources:** [python/tvm/relax/frontend/onnx/onnx_frontend.py:21-33](), [tests/python/relax/test_frontend_onnx.py:148-155]()

## Operator Conversion System and Opset Versioning

### `OnnxOpConverter` Base Class

Operator conversion is organized around the `OnnxOpConverter` class hierarchy [python/tvm/relax/frontend/onnx/onnx_frontend.py:24-30](). Each ONNX operator maps to a subclass implementing `_impl` or version-specific methods (e.g., `_impl_v13`).

```mermaid
graph TB
    subgraph "Converter Registry"
        Registry["_get_converter_map()"] --> Select["get_converter(opset)"]
    end

    subgraph "OnnxOpConverter Implementations"
        Select --> Base["OnnxOpConverter"]
        Base --> Binary["Binary Operators (Add, Sub, Mul)"]
        Base --> Image["Image Operators (Resize, GridSample)"]
        Base --> NN["Neural Network (MatMul, Softmax)"]
        Base --> Tensor["Tensor Ops (Transpose, Reshape, Concat)"]
    end
```

**Sources:** [python/tvm/relax/frontend/onnx/onnx_frontend.py:24-30]()

## Type, Shape, and Constant Utilities

### Type Conversion: `get_type`
Converts ONNX tensor data types into NumPy/Relax data type strings using `onnx.helper.tensor_dtype_to_np_dtype` [python/tvm/relax/frontend/onnx/onnx_frontend.py:83-97]().

### Symbolic Shape Handling: `parse_shape_name`
Symbolic dimensions in ONNX models (e.g., `batch + 1`) are parsed via `parse_shape_name` into `tvm_tirx.tirx.Var` and prim expressions [python/tvm/relax/frontend/onnx/onnx_frontend.py:162-210](). Arithmetic operators such as `+`, `-`, `*`, and integer division are mapped directly to Python operator equivalents.

### Constant Handling: `get_constant`
The `get_constant` helper function converts a `relax.Var` into a `relax.Constant` if its name is registered within the model parameters dictionary, enabling constant folding [python/tvm/relax/frontend/onnx/onnx_frontend.py:100-134]().

**Sources:** [python/tvm/relax/frontend/onnx/onnx_frontend.py:83-134](), [python/tvm/relax/frontend/onnx/onnx_frontend.py:162-210]()

## Operator Coverage and Backend Validation

The ONNX frontend is systematically verified using the official ONNX Backend Test Suite (`onnx.backend.test`) as implemented in `tests/python/relax/test_frontend_onnx_backend.py` [tests/python/relax/test_frontend_onnx_backend.py:19-30](). 

The `_INCLUDE_OPS` list explicitly enumerates fully supported node-level operators validated across test variants:

| Operator Category | Covered Operators in `_INCLUDE_OPS` |
| :--- | :--- |
| **Elementwise & Arithmetic** | `add`, `sub`, `mul`, `div`, `mod`, `abs`, `neg`, `reciprocal`, `sqrt`, `exp`, `erf` |
| **Trigonometric & Math** | `sin`, `cos`, `tan`, `sinh`, `cosh`, `tanh`, `asin`, `acos`, `asinh`, `acosh` |
| **Logical & Bitwise** | `and`, `or`, `not`, `xor`, `bitwise_and`, `bitwise_or`, `bitwise_xor`, `bitwise_not`, `bitshift` |
| **Comparison & Reduction** | `greater`, `greater_equal`, `less`, `less_equal`, `argmax`, `argmin`, `mean`, `sum`, `min` |
| **Tensor Manipulation** | `concat`, `flatten`, `reshape`, `slice`, `squeeze`, `unsqueeze`, `transpose`, `tile`, `gathernd`, `scatternd` |
| **Neural Network & Vision** | `conv`, `gemm`, `matmul`, `matmulinteger`, `relu`, `sigmoid`, `softmax`, `logsoftmax`, `averagepool`, `globalaveragepool`, `globalmaxpool` |

**Sources:** [tests/python/relax/test_frontend_onnx_backend.py:19-30](), [tests/python/relax/test_frontend_onnx_backend.py:132-210]()

## Image Operators and Legalization

Relax provides specialized operators for image processing, such as `resize2d`, `resize3d`, `grid_sample`, and `affine_grid`, defined in `python/tvm/relax/op/image/image.py` [python/tvm/relax/op/image/image.py:40-168]() and backed by C++ attributes in `src/relax/op/image/resize.cc` [src/relax/op/image/resize.cc:38-118]().

During the `LegalizeOps` pass, image operator calls in Relax are lowered to high-performance TOPI implementations (`topi.image`) [python/tvm/relax/transform/legalize_ops/image.py:29-89]().

```mermaid
graph LR
    RelaxOp["relax.image.resize2d"] --> Legalize["LegalizeOps Pass"]
    Legalize --> TOPIOp["topi.image.resize2d"]
    TOPIOp --> TIR["TIR PrimFunc (Schedulable TIR)"]
```

**Sources:** [src/relax/op/image/resize.cc:38-118](), [python/tvm/relax/op/image/image.py:40-168](), [python/tvm/relax/transform/legalize_ops/image.py:29-89]()

## Correctness Verification Pipeline

Correctness testing against `onnxruntime` follows the pipeline established in `tests/python/relax/test_frontend_onnx.py` [tests/python/relax/test_frontend_onnx.py:106-196]():

```mermaid
graph TB
    subgraph "Verification Flow"
        Model["ONNX ModelProto"] --> GenInputs["generate_random_inputs()"]
        GenInputs --> ORTRun["onnxruntime.InferenceSession.run()"]
        Model --> FromONNX["from_onnx()"]
        FromONNX --> Decompose["relax.transform.DecomposeOpsForInference()"]
        Decompose --> Legalize["relax.transform.LegalizeOps()"]
        Legalize --> Compile["tvm.compile(target='llvm')"]
        Compile --> VM["relax.VirtualMachine"]
        VM --> Compare["tvm.testing.assert_allclose()"]
        ORTRun --> Compare
    end
```

**Sources:** [tests/python/relax/test_frontend_onnx.py:106-196]()

---

# Page: TFLite and Other Frontends

# TFLite and Other Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how_to/tutorials/mix_python_and_tvm_with_pymodule.py](docs/how_to/tutorials/mix_python_and_tvm_with_pymodule.py)
- [python/tvm/relax/frontend/__init__.py](python/tvm/relax/frontend/__init__.py)
- [python/tvm/relax/frontend/common.py](python/tvm/relax/frontend/common.py)
- [python/tvm/relax/frontend/nn/_tensor_op.py](python/tvm/relax/frontend/nn/_tensor_op.py)
- [python/tvm/relax/frontend/tflite/__init__.py](python/tvm/relax/frontend/tflite/__init__.py)
- [python/tvm/relax/frontend/tflite/tflite_flexbuffer.py](python/tvm/relax/frontend/tflite/tflite_flexbuffer.py)
- [python/tvm/relax/frontend/tflite/tflite_frontend.py](python/tvm/relax/frontend/tflite/tflite_frontend.py)
- [python/tvm/relax/frontend/torch/dynamo.py](python/tvm/relax/frontend/torch/dynamo.py)
- [python/tvm/relax/op/vision/__init__.py](python/tvm/relax/op/vision/__init__.py)
- [python/tvm/relax/op/vision/multibox_transform_loc.py](python/tvm/relax/op/vision/multibox_transform_loc.py)
- [python/tvm/relax/op/vision/nms.py](python/tvm/relax/op/vision/nms.py)
- [python/tvm/relax/op/vision/roi_pool.py](python/tvm/relax/op/vision/roi_pool.py)
- [python/tvm/relax/transform/legalize_ops/vision.py](python/tvm/relax/transform/legalize_ops/vision.py)
- [python/tvm/topi/nn/pad.py](python/tvm/topi/nn/pad.py)
- [python/tvm/topi/testing/nms_python.py](python/tvm/topi/testing/nms_python.py)
- [python/tvm/topi/utils.py](python/tvm/topi/utils.py)
- [python/tvm/topi/vision/__init__.py](python/tvm/topi/vision/__init__.py)
- [python/tvm/topi/vision/multibox_transform_loc.py](python/tvm/topi/vision/multibox_transform_loc.py)
- [src/relax/op/vision/multibox_transform_loc.cc](src/relax/op/vision/multibox_transform_loc.cc)
- [src/relax/op/vision/multibox_transform_loc.h](src/relax/op/vision/multibox_transform_loc.h)
- [src/relax/op/vision/nms.cc](src/relax/op/vision/nms.cc)
- [src/relax/op/vision/nms.h](src/relax/op/vision/nms.h)
- [tests/python/relax/test_frontend_common.py](tests/python/relax/test_frontend_common.py)
- [tests/python/relax/test_frontend_dynamo.py](tests/python/relax/test_frontend_dynamo.py)
- [tests/python/relax/test_frontend_nn_tensor.py](tests/python/relax/test_frontend_nn_tensor.py)
- [tests/python/relax/test_frontend_tflite.py](tests/python/relax/test_frontend_tflite.py)
- [tests/python/relax/test_op_vision.py](tests/python/relax/test_op_vision.py)
- [tests/python/relax/test_vm_builtin.py](tests/python/relax/test_vm_builtin.py)

</details>



## Purpose and Scope

This document details TVM's model import frontends for alternative deep learning frameworks, focusing primarily on the TensorFlow Lite (TFLite) frontend and the StableHLO frontend. These importers translate serialized model formats—such as TFLite FlatBuffers and JAX/XLA StableHLO bytecode—into TVM's Relax intermediate representation (IR). Additionally, this page covers shared frontend infrastructure and common utilities like parameter detachment and dynamic auto-padding.

For ONNX model import, see [PyTorch Frontend](#4.1). For PyTorch model import, see [ONNX Frontend](#4.2). For details on the Relax IR and its BlockBuilder infrastructure, see [Relax IR](#2.1).

---

## Frontend Architecture Overview

TVM's frontends ingest framework-specific graph formats and translate them into executable Relax IR modules. The architecture centers around helper classes that track tensor expressions, decode custom options, and emit Relax operators or `call_tir` nodes.

### Importer Data Flow and Architecture

The following diagram bridges the natural language space of external framework models to the code entity space within TVM's frontend codebase.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        TFLiteModel["TFLite Model<br/>.tflite FlatBuffer"]
        StableHLOModel["StableHLO Model<br/>JAX/XLA Bytecode"]
    end
    
    subgraph "Code_Entity_Space"
        FromTFLite["from_tflite<br/>tflite_frontend.py"]
        OpConv["OperatorConverter<br/>tflite_frontend.py"]
        ETab["ExprTable<br/>tflite_frontend.py"]
        FlexDec["FlexBufferDecoder<br/>tflite_flexbuffer.py"]
        CommonUtils["detach_params / autopad<br/>common.py"]
    end
    
    subgraph "Target_IR"
        RelaxIR["IRModule<br/>Relax IR / call_tir"]
    end
    
    TFLiteModel --> FromTFLite
    FromTFLite --> OpConv
    FromTFLite --> ETab
    OpConv --> ETab
    OpConv --> FlexDec
    ETab --> RelaxIR
    StableHLOModel --> RelaxIR
    CommonUtils --> RelaxIR
```

**Diagram: Frontend Architecture and Data Flow**

Sources: [python/tvm/relax/frontend/tflite/tflite_frontend.py:31-88](), [python/tvm/relax/frontend/common.py:26-129]()

---

## TensorFlow Lite (TFLite) Frontend

The TFLite frontend parses `.tflite` model files (serialized using Google FlatBuffers) and lowers operations into Relax expressions [python/tvm/relax/frontend/tflite/tflite_frontend.py:22-61]().

### Core Components and Data Structures

- **`ExprTable`**: Manages Relax expressions and constants indexed by tensor names [python/tvm/relax/frontend/tflite/tflite_frontend.py:54-88]().
- **`TensorWrapper`**: Wraps TFLite tensor metadata, including tensor index, backing buffer reference, and quantization parameters (`qnn_params`) [python/tvm/relax/frontend/tflite/tflite_frontend.py:90-98]().
- **`OperatorConverter`**: The core translation class maintaining `convert_map` and a frozen set of supported quantized operations (`_SUPPORTED_QUANTIZED_OPS`) [python/tvm/relax/frontend/tflite/tflite_frontend.py:100-204]().
- **`FlexBufferDecoder`**: Decodes complex custom options stored via FlatBuffers FlexBuffers [python/tvm/relax/frontend/tflite/tflite_flexbuffer.py:68-161]().

### Conversion Pipeline and Quantization

1. **Entry Point (`from_tflite`)**: Accepts a root `tflite.Model.Model` object, initializes `ExprTable`, and instantiates `OperatorConverter` for each subgraph [python/tvm/relax/frontend/tflite/tflite_frontend.py:36-60]().
2. **Parameter Storing**: Weights and constant tensors are registered in `ExprTable` using `new_const()`, producing `relax.const` expressions [python/tvm/relax/frontend/tflite/tflite_frontend.py:63-70]().
3. **Operator Translation**: `OperatorConverter` maps TFLite builtin opcodes (such as `ADD`, `CONV_2D`, `AVERAGE_POOL_2D`) via its `convert_map` to Relax primitives (`relax.op.add`, `relax.op.nn.conv2d`) [python/tvm/relax/frontend/tflite/tflite_frontend.py:100-204]().
4. **Quantization Handling**: TFLite models with quantized weights and activations are processed through quantized operator variants registered in `_SUPPORTED_QUANTIZED_OPS`, preserving scale and zero-point metadata [python/tvm/relax/frontend/tflite/tflite_frontend.py:103-161]().

### TFLite Conversion Entity Mapping

```mermaid
graph LR
    subgraph "Natural_Language_TFLite"
        TFLiteTensor["tflite.Tensor"]
        TFLiteOp["tflite.Operator"]
        TFLiteBuffer["tflite.Buffer"]
    end
    
    subgraph "Code_Entity_Space"
        TensorWrap["TensorWrapper<br/>tflite_frontend.py"]
        OpConverter["OperatorConverter<br/>tflite_frontend.py"]
        ExpressionTable["ExprTable<br/>tflite_frontend.py"]
    end
    
    subgraph "Relax_Output"
        RelaxVar["relax.Var / relax.const"]
        RelaxCall["relax.Call"]
    end
    
    TFLiteTensor --> TensorWrap
    TFLiteBuffer --> ExpressionTable
    TFLiteOp --> OpConverter
    TensorWrap --> ExpressionTable
    ExpressionTable --> RelaxVar
    OpConverter --> RelaxCall
```

**Diagram: TFLite to Relax Entity Mapping**

Sources: [python/tvm/relax/frontend/tflite/tflite_frontend.py:54-204]()

### Testing and Validation

TFLite importer correctness is verified against reference TensorFlow implementations using `verify()` and `_get_mod_from_cfunc()` [tests/python/relax/test_frontend_tflite.py:47-104]().

Sources: [python/tvm/relax/frontend/tflite/tflite_frontend.py:22-204](), [python/tvm/relax/frontend/tflite/tflite_flexbuffer.py:68-161](), [tests/python/relax/test_frontend_tflite.py:47-154]()

---

## StableHLO Frontend

StableHLO serves as a stable intermediate representation designed for interoperability across machine learning frameworks like JAX and TensorFlow XLA.

### Characteristics and Lowering

- **Direct Lowering**: StableHLO operations map directly into Relax operators and first-class functions, preserving control flow and dynamic shape semantics.
- **Operator Coverage**: Key primitives such as `dot_general`, `convolution`, `reduce_window`, `broadcast_in_dim`, `reshape`, and `transpose` are translated into their Relax counterparts.
- **Dynamic Shapes**: Leverages Relax's first-class shape variables to handle JAX's compile-time shape polymorphism without recompilation.

Sources: Project architecture design and Relax IR specification.

---

## Shared Frontend and Common Utilities

Frontends share common infrastructure for handling model parameters, input padding, and shape manipulation.

### Parameter Detaching

- **`detach_params`**: Extracts the `"params"` attribute from functions in an `IRModule` and returns a cleaned IRModule alongside a dictionary of runtime tensor weights [python/tvm/relax/frontend/common.py:26-57]().

```python
# Example usage pattern for detach_params
detached_mod, detached_params = detach_params(mod)
```

Sources: [python/tvm/relax/frontend/common.py:26-57](), [tests/python/relax/test_frontend_common.py:28-43]()

### Automatic Padding (`autopad`)

- **`autopad`**: Calculates dynamic padding widths (such as `SAME_UPPER`, `SAME_LOWER`) for convolutional layers with arbitrary input shapes and emits TOPI-backed padding operators (`topi.nn.pad`, `topi.nn.mirror_pad`, or `topi.nn.replicate_pad`) [python/tvm/relax/frontend/common.py:60-129]().

Sources: [python/tvm/relax/frontend/common.py:60-129](), [tests/python/relax/test_frontend_common.py:45-164]()

---

# Page: nn.Module Frontend

# nn.Module Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/frontend/nn/__init__.py](python/tvm/relax/frontend/nn/__init__.py)
- [python/tvm/relax/frontend/nn/core.py](python/tvm/relax/frontend/nn/core.py)
- [python/tvm/relax/frontend/nn/exporter.py](python/tvm/relax/frontend/nn/exporter.py)
- [python/tvm/relax/frontend/nn/modules.py](python/tvm/relax/frontend/nn/modules.py)
- [python/tvm/relax/frontend/nn/op.py](python/tvm/relax/frontend/nn/op.py)
- [python/tvm/relax/frontend/nn/spec.py](python/tvm/relax/frontend/nn/spec.py)
- [tests/python/relax/test_frontend_nn_exporter.py](tests/python/relax/test_frontend_nn_exporter.py)
- [tests/python/relax/test_frontend_nn_extern_module.py](tests/python/relax/test_frontend_nn_extern_module.py)
- [tests/python/relax/test_frontend_nn_modules.py](tests/python/relax/test_frontend_nn_modules.py)
- [tests/python/relax/test_frontend_nn_op.py](tests/python/relax/test_frontend_nn_op.py)
- [tests/python/relax/test_frontend_nn_packing.py](tests/python/relax/test_frontend_nn_packing.py)
- [tests/python/relax/test_frontend_nn_subroutines.py](tests/python/relax/test_frontend_nn_subroutines.py)

</details>



The `nn.Module` frontend provides a Python-native, PyTorch-like API for defining and composing neural network models directly within TVM Relax. It abstracts low-level IR generation by offering high-level abstractions for tensors, learnable parameters, container modules, and built-in operator libraries, bridging user-defined Python architectures to schedulable Relax IRModules.

---

## 1. Core Abstractions: Module, Tensor, and Parameter

The frontend is built upon core Python classes that represent state and symbolic tensor expressions during model tracing:
- `Module`: The base container class for parameters and submodules, supporting parameter registration and a hierarchical PyTorch-style API [python/tvm/relax/frontend/nn/core.py:22]().
- `Tensor`: A symbolic wrapper over `relax.Expr` constrained to a `TensorType`, providing eager shape and dtype inference without holding concrete numerical data [python/tvm/relax/frontend/nn/core.py:90-95]().
- `Parameter`: A specialized subclass of `Tensor` representing learnable model weights that can be bound to concrete tensor data or compiled as function parameters [python/tvm/relax/frontend/nn/core.py:21-22]().

Sources: [python/tvm/relax/frontend/nn/core.py:17-25]()

```mermaid
graph TD
    subgraph "Python Abstractions"
        ModuleClass["Module (python/tvm/relax/frontend/nn/core.py)"]
        ParameterClass["Parameter (python/tvm/relax/frontend/nn/core.py)"]
        TensorClass["Tensor (python/tvm/relax/frontend/nn/core.py)"]
    end

    subgraph "Relax IR Representation"
        RxExpr["rx.Expr"]
        TensorType["TensorType"]
        RxVar["rx.Var"]
    end

    ModuleClass -- "contains" --> ParameterClass
    ParameterClass -- "extends" --> TensorClass
    TensorClass -- "wraps" --> RxExpr
    RxExpr -- "has type" --> TensorType
    TensorClass -- "backed by" --> RxVar
```
*Figure 1: Relationship between frontend object abstractions and Relax IR components.*

Sources: [python/tvm/relax/frontend/nn/core.py:17-25, 90-95]()

---

## 2. Built-in Operators and Neural Network Layers

The `nn.op` and `nn.modules` subpackages supply standard operators and parameterized network layers that lower directly into Relax operators and `call_tir` primfuncs:
- Operators (`nn.op`): Elementwise arithmetic (`add`, `multiply`), reductions (`sum`, `max`), shape manipulation (`unsqueeze`, `concat`, `chunk`), and linear algebra (`matmul`) [python/tvm/relax/frontend/nn/op.py:41-305]().
- Built-in Modules (`nn.modules`): Parameterized layers including `Linear`, `Conv1D`, `Conv2D`, `Embedding`, and normalization components like `LayerNorm` and `RMSNorm` [python/tvm/relax/frontend/nn/modules.py:58-345]().

Sources: [python/tvm/relax/frontend/nn/modules.py:58-345](), [python/tvm/relax/frontend/nn/op.py:41-305]()

---

## 3. ModuleSpec, Exporter, and Compilation

To compile an `nn.Module` into a Relax `IRModule`, the user provides a compilation specification via `spec.ModuleSpec` and `spec.MethodSpec` [python/tvm/relax/frontend/nn/spec.py:87-195]().
- `MethodSpec`: Describes method signatures, input tensor dimensions, dtypes, and execution modes (`plain`, `packed`, or `none`) [python/tvm/relax/frontend/nn/spec.py:87-113]().
- `Exporter`: Uses threading-local context managers to intercept tensor operations during method execution, emitting Relax dataflow blocks via `BlockBuilder` and returning a well-formed `IRModule` along with extracted model parameters [python/tvm/relax/frontend/nn/exporter.py:47-145]().

Sources: [python/tvm/relax/frontend/nn/exporter.py:47-145](), [python/tvm/relax/frontend/nn/spec.py:87-195]()

```mermaid
graph TD
    subgraph "Export Pipeline"
        NNModule["nn.Module"]
        MethodSpec["MethodSpec (python/tvm/relax/frontend/nn/spec.py)"]
        Exporter["Exporter (python/tvm/relax/frontend/nn/exporter.py)"]
        BlockBuilder["BlockBuilder"]
        IRModule["IRModule"]
    end

    NNModule -- "export_tvm()" --> Exporter
    MethodSpec -- "defines signature" --> Exporter
    Exporter -- "uses" --> BlockBuilder
    BlockBuilder -- "builds" --> IRModule
```
*Figure 2: Export pipeline transforming an nn.Module into a Relax IRModule.*

Sources: [python/tvm/relax/frontend/nn/exporter.py:47-145](), [python/tvm/relax/frontend/nn/spec.py:87-195]()

---

## 4. External Modules and JIT Integration

The frontend supports interfacing with external C/C++ libraries and pre-compiled kernels through `ExternModule` wrappers:
- `ObjectModule` and `SourceModule`: Encapsulate external compiled object files or source strings with symbol mapping tables [python/tvm/relax/frontend/nn/extern.py]().
- `add_extern()`: Registers external modules during export, generating `call_dps_packed` instructions linked via `AttachExternModules` [python/tvm/relax/frontend/nn/exporter.py:36-45]().

Sources: [python/tvm/relax/frontend/nn/exporter.py:36-45](), [python/tvm/relax/frontend/nn/extern.py]()

---

## 5. LLM Modules and Paged KV Cache

Specialized modules and kernel primitives support autoregressive Large Language Models (LLMs), including paged attention KV caches (`PagedKVCache`), position embedding operators (RoPE variants), and runtime memory managers.

For details, see [LLM Modules and Paged KV Cache](#4.4.1).

Sources: [python/tvm/relax/frontend/nn/llm/kv_cache.py:119-159](), [python/tvm/relax/frontend/nn/llm/position_embedding.py:32-203]()

---

# Page: LLM Modules and Paged KV Cache

# LLM Modules and Paged KV Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/modules/contrib/CLML.cmake](cmake/modules/contrib/CLML.cmake)
- [docs/how_to/tutorials/optimize_llm.py](docs/how_to/tutorials/optimize_llm.py)
- [python/tvm/relax/backend/cuda/flashinfer.py](python/tvm/relax/backend/cuda/flashinfer.py)
- [python/tvm/relax/frontend/nn/llm/__init__.py](python/tvm/relax/frontend/nn/llm/__init__.py)
- [python/tvm/relax/frontend/nn/llm/_decode_kernels.py](python/tvm/relax/frontend/nn/llm/_decode_kernels.py)
- [python/tvm/relax/frontend/nn/llm/_kernel_common.py](python/tvm/relax/frontend/nn/llm/_kernel_common.py)
- [python/tvm/relax/frontend/nn/llm/_page_kernels.py](python/tvm/relax/frontend/nn/llm/_page_kernels.py)
- [python/tvm/relax/frontend/nn/llm/_prefill_kernels.py](python/tvm/relax/frontend/nn/llm/_prefill_kernels.py)
- [python/tvm/relax/frontend/nn/llm/kv_cache.py](python/tvm/relax/frontend/nn/llm/kv_cache.py)
- [python/tvm/relax/frontend/nn/llm/position_embedding.py](python/tvm/relax/frontend/nn/llm/position_embedding.py)
- [python/tvm/relax/frontend/nn/llm/tree_attn.py](python/tvm/relax/frontend/nn/llm/tree_attn.py)
- [src/runtime/extra/disco/distributed/socket_session.cc](src/runtime/extra/disco/distributed/socket_session.cc)
- [src/runtime/vm/attn_backend.cc](src/runtime/vm/attn_backend.cc)
- [src/runtime/vm/attn_backend.h](src/runtime/vm/attn_backend.h)
- [src/runtime/vm/attn_utils.h](src/runtime/vm/attn_utils.h)
- [src/runtime/vm/cuda/cuda_graph_builtin.cc](src/runtime/vm/cuda/cuda_graph_builtin.cc)
- [src/runtime/vm/kv_state.cc](src/runtime/vm/kv_state.cc)
- [src/runtime/vm/kv_state.h](src/runtime/vm/kv_state.h)
- [src/runtime/vm/paged_kv_cache.cc](src/runtime/vm/paged_kv_cache.cc)
- [tests/cpp/runtime/attn_aux_data_test.cc](tests/cpp/runtime/attn_aux_data_test.cc)
- [tests/python/relax/nvshmem/test_runtime_builtin_kv_cache_transfer.py](tests/python/relax/nvshmem/test_runtime_builtin_kv_cache_transfer.py)
- [tests/python/relax/test_frontend_nn_llm_kernel_config.py](tests/python/relax/test_frontend_nn_llm_kernel_config.py)
- [tests/python/relax/test_frontend_nn_llm_sequence_prefill_masked.py](tests/python/relax/test_frontend_nn_llm_sequence_prefill_masked.py)
- [tests/python/relax/test_group_gemm_flashinfer.py](tests/python/relax/test_group_gemm_flashinfer.py)
- [tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_cpu.py](tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_cpu.py)
- [tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_flashinfer.py](tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_flashinfer.py)
- [tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_metadata.py](tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_metadata.py)
- [tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_mla_flashinfer.py](tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_mla_flashinfer.py)
- [tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_tir.py](tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_tir.py)
- [tests/python/relax/test_runtime_sampling_flashinfer.py](tests/python/relax/test_runtime_sampling_flashinfer.py)
- [tests/scripts/task_jvm_build.sh](tests/scripts/task_jvm_build.sh)

</details>



This page documents the `tvm.relax.frontend.nn.llm` module and its underlying runtime implementation in TVM. It covers paged attention KV cache management, rotary position embeddings (RoPE), tree attention, specialized prefill/decode kernel generation, and the C++ runtime `kv_state` execution engine.

---

## 1. Runtime KV Cache Architecture and State Management (`kv_state`)

TVM implements sequence batching and memory management for large language models through the paged KV cache runtime (`src/runtime/vm/paged_kv_cache.cc` [src/runtime/vm/paged_kv_cache.cc:1-22]()). The cache manages key-value tensors by paging them along the sequence-length dimension into fixed-size blocks (`Page`), avoiding memory fragmentation and enabling efficient prefix sharing across multiple decoding sequences [src/runtime/vm/attn_utils.h:117-168]().

### Key Runtime Data Structures

The runtime uses several core C++ structures defined in `src/runtime/vm/attn_utils.h`:
* `Block`: Represents a contiguous span of pages holding cached KV tokens. It tracks `page_ids`, `seq_length`, `start_pos`, `sink_length`, `sliding_window_offset`, `parent_idx`, and an `external_ref_cnt` to support common prefixes [src/runtime/vm/attn_utils.h:117-168]().
* `Sequence`: Manages active generation sequences, pointing to the last `Block` and tracking total sequence lengths and state flags [src/runtime/vm/attn_utils.h:177-193]().
* `AttnKind`: Enum distinguishing multi-head attention (`kMHA`), multi-head latent attention (`kMLA`), linear attention (`kLinearAttn`), and sliding-window attention (`kMHASliding`) [src/runtime/vm/attn_utils.h:82-87]().
* `RoPEMode`: Enum dictating how rotary position embeddings are applied (`kNone`, `kNormal`, or `kInline`) [python/tvm/relax/frontend/nn/llm/_kernel_common.py:101-110]().

### Runtime Sequence Lifecycle Diagram

```mermaid
graph TD
    A["Client Request"] --> B["vm.builtin.paged_attention_kv_cache_create"]
    B --> C["PagedAttentionKVCacheObj"]
    C --> D["vm.builtin.kv_state_add_sequence"]
    D --> E["vm.builtin.kv_state_begin_forward"]
    E --> F["vm.builtin.attention_kv_cache_attention_with_fused_qkv"]
    F --> G["vm.builtin.kv_state_end_forward"]
    G --> H["vm.builtin.kv_state_remove_sequence"]

    subspan ["C++ Runtime State Machine"]
        C
        D
        E
        F
        G
        H
    end
```
*Sources: `src/runtime/vm/paged_kv_cache.cc:131-300` [src/runtime/vm/paged_kv_cache.cc:131-300](), `src/runtime/vm/attn_utils.h:45-168` [src/runtime/vm/attn_utils.h:45-168]()*

---

## 2. Kernel Factories and Specialized Attention Kernels

The `tvm.relax.frontend.nn.llm` package contains Python kernel factories that generate specialized TensorIR (`s_tir`) functions for hardware backends (CUDA, Metal, WebGPU, and CPU). These are partitioned across modular submodule files:
* `_kernel_common.py`: Shared enums, tile allocators, causal mask builders, RoPE helpers, and the online-softmax macro bundle (`_make_prefill_macros`) [python/tvm/relax/frontend/nn/llm/_kernel_common.py:20-33]().
* `_page_kernels.py`: Page management routines including `_kv_cache_transpose_append`, `_copy_single_page`, and `_compact_kv_copy` [python/tvm/relax/frontend/nn/llm/kv_cache.py:28-34]().
* `_prefill_kernels.py`: Online-softmax prefill attention kernels supporting paged, ragged, dense, and MLA storage layouts (`_attention_prefill`, `_attention_prefill_ragged`, `_attention_prefill_mla`) [python/tvm/relax/frontend/nn/llm/_prefill_kernels.py:20-27]().
* `_decode_kernels.py`: Token decode attention kernels and state-merge helpers (`_attention_decode`, `_merge_state_inplace`) [python/tvm/relax/frontend/nn/llm/kv_cache.py:30-30]().

### Kernel Generation and Dispatch Flow

```mermaid
graph TD
    subspan ["Python Frontend Layer"]
        A["PagedKVCache"] --> B["_attention_prefill"]
        A --> C["_attention_decode"]
        A --> D["_kv_cache_transpose_append"]
    end
    subspan ["TensorIR Generation"]
        B --> E["_make_prefill_macros"]
        C --> F["_merge_state_inplace"]
        D --> G["S-TIR IRModule"]
    end
    subspan ["Target Compilation"]
        G --> H["tvm_tirx.tirx.compile"]
        H --> I["Compiled GPU/CPU Kernel"]
    end
```
*Sources: `python/tvm/relax/frontend/nn/llm/kv_cache.py:20-120` [python/tvm/relax/frontend/nn/llm/kv_cache.py:20-120](), `python/tvm/relax/frontend/nn/llm/_kernel_common.py:20-50` [python/tvm/relax/frontend/nn/llm/_kernel_common.py:20-50]()*

---

## 3. Rotary Position Embeddings (RoPE)

Positional encodings such as LLaMA-style RoPE, GPT-J RoPE, and extended scaling variants (LLaMA-3, LLaMA-4, LongRoPE) are implemented in `python/tvm/relax/frontend/nn/llm/position_embedding.py` [python/tvm/relax/frontend/nn/llm/position_embedding.py:18-20]().

### Supported RoPE Scaling Rules

| Function Name | Description | Key Parameters |
| :--- | :--- | :--- |
| `rope_freq_default` | Standard inverse frequency computation | `theta`, `d_range` [python/tvm/relax/frontend/nn/llm/position_embedding.py:33-68]() |
| `rope_freq_gptj` | GPT-J style strided dimension frequency | `theta`, `d_range` [python/tvm/relax/frontend/nn/llm/position_embedding.py:71-78]() |
| `rope_freq_llama3` | LLaMA-3 smoothed low/high frequency scaling | `factor`, `low_freq_factor`, `high_freq_factor` [python/tvm/relax/frontend/nn/llm/position_embedding.py:131-163]() |
| `rope_freq_longrope` | LongRoPE scaling with external factors | `max_position_embeddings`, `ext_factors` [python/tvm/relax/frontend/nn/llm/position_embedding.py:165-189]() |

*Sources: `python/tvm/relax/frontend/nn/llm/position_embedding.py:33-189` [python/tvm/relax/frontend/nn/llm/position_embedding.py:33-189]()*

---

## 4. Tree Attention

Tree attention (implemented in `python/tvm/relax/frontend/nn/llm/tree_attn.py`) optimizes speculative decoding by computing attention over tree-structured candidate token verification graphs [python/tvm/relax/frontend/nn/llm/tree_attn.py:20-22]().

### Tree Attention Checking Logic

The kernel validates tree relationships using parent-child index arrays passed alongside the query and key-value buffers [python/tvm/relax/frontend/nn/llm/tree_attn.py:49-66]():
```python
def _check_tree_order(tree_order_indptr, tree_order, batch, row, col, kv_len, qo_len):
    tree_order_len = tree_order_indptr[batch + 1] - tree_order_indptr[batch]
    tree_start = kv_len - tree_order_len
    child_idx_in_tree = row + tree_order_len - qo_len
    parent_idx_in_tree = col - tree_start
    return tirx.all(
        col < kv_len,
        tirx.any(
            col < tree_start,
            tirx.all(
                tree_order[tree_order_indptr[batch] + child_idx_in_tree, 0]
                >= tree_order[tree_order_indptr[batch] + parent_idx_in_tree, 0],
                tree_order[tree_order_indptr[batch] + child_idx_in_tree, 0]
                < tree_order[tree_order_indptr[batch] + parent_idx_in_tree, 1],
            ),
        ),
    )
```
*Sources: `python/tvm/relax/frontend/nn/llm/tree_attn.py:49-66` [python/tvm/relax/frontend/nn/llm/tree_attn.py:49-66]()*

---

## 5. Frontend Abstractions and Python Bindings (`PagedKVCache`)

The `PagedKVCache` class exposed in `python/tvm/relax/frontend/nn/llm/kv_cache.py` provides high-level Relax `nn.Module` abstractions used when compiling end-to-end language models [python/tvm/relax/frontend/nn/llm/kv_cache.py:122-124]().

### Methods of `PagedKVCache`
* `attention_with_fused_qkv(layer_id, qkv, num_qo_heads, sm_scale)`: Computes attention with fused QKV input tensors, applying inline rotary position embeddings and updating the cache [python/tvm/relax/frontend/nn/llm/kv_cache.py:127-162]().
* `self_attention(layer_id, q, k, v, sm_scale)`: Fine-grained ragged self-attention computation API [python/tvm/relax/frontend/nn/llm/kv_cache.py:164-185]().

*Sources: `python/tvm/relax/frontend/nn/llm/kv_cache.py:122-185` [python/tvm/relax/frontend/nn/llm/kv_cache.py:122-185]()*

---

# Page: Hybrid Python Modules (BasePyModule)

# Hybrid Python Modules (BasePyModule)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/base_py_module.py](python/tvm/relax/base_py_module.py)
- [python/tvm/relax/script/printer.py](python/tvm/relax/script/printer.py)
- [python/tvm/s_tir/meta_schedule/testing/space_generation.py](python/tvm/s_tir/meta_schedule/testing/space_generation.py)
- [python/tvm/s_tir/schedule/schedule.py](python/tvm/s_tir/schedule/schedule.py)
- [python/tvm/s_tir/schedule/trace.py](python/tvm/s_tir/schedule/trace.py)
- [src/runtime/vm/builtin.cc](src/runtime/vm/builtin.cc)
- [tests/python/relax/script/test_relax_script_basic_usage.py](tests/python/relax/script/test_relax_script_basic_usage.py)
- [tests/python/relax/script/test_relax_script_meta_programming.py](tests/python/relax/script/test_relax_script_meta_programming.py)
- [tests/python/relax/script/test_relax_script_printer.py](tests/python/relax/script/test_relax_script_printer.py)
- [tests/python/relax/test_base_py_module_printer.py](tests/python/relax/test_base_py_module_printer.py)
- [tests/python/relax/test_relax_operators.py](tests/python/relax/test_relax_operators.py)

</details>



## Purpose and Scope

`BasePyModule` provides the infrastructure for embedding native Python functions directly inside TVM intermediate representation modules (`IRModule`) alongside schedulable TensorIR (`S-TIR`) and Relax graph functions [python/tvm/relax/base_py_module.py:55-66](). It enables hybrid execution pipelines where Python control flow, frontend tensor libraries (such as PyTorch), and compiled high-performance TVM kernels (`call_tir`, Relax virtual machine graphs) interoperate seamlessly through zero-copy DLPack tensor conversion and JIT compilation.

Sources: [python/tvm/relax/base_py_module.py:55-66]()

---

## Architecture of BasePyModule

The `BasePyModule` base class wraps an underlying `IRModule` and coordinates its runtime execution state, compilation targets, and global function tables [python/tvm/relax/base_py_module.py:95-151](). When a user decorates an `IRModule` subclass with `@R.py_module`, the module gains an executable runtime interface that handles initialization, function name collection, and JIT compilation [python/tvm/relax/base_py_module.py:55-66]().

```mermaid
graph TD
    UserClass["BasePyModule Subclass"] -->|Wraps| IRMod["IRModule"]
    IRMod -->|Contains| RelaxFunc["relax.Function"]
    IRMod -->|Contains| TIRFunc["tirx.Function"]
    UserClass -->|Collects Names| NameColl["_collect_function_names"]
    NameColl -->|Compiles via JIT| CompFunc["_compile_functions"]
    CompFunc -->|Wraps TIR| WrapTIR["_wrap_tir_functions"]
    CompFunc -->|Wraps Relax| WrapRelax["_wrap_relax_functions"]
    UserClass -->|Registers PyFuncs| RegFunc["_register_python_functions"]

    subgraph "Code Entity Space"
      UserClass
      IRMod
      RelaxFunc
      TIRFunc
      NameColl
      CompFunc
      WrapTIR
      WrapRelax
      RegFunc
    end
```
*Diagram 1: Natural Language to Code Entity Space mapping for `BasePyModule` initialization and JIT compilation lifecycle.*

Sources: [python/tvm/relax/base_py_module.py:55-151](), [tests/python/relax/test_base_py_module_printer.py:32-43]()

---

## Initialization and Function Collection

During instantiation (`__init__`), `BasePyModule` accepts an `IRModule`, a target execution `Device`, and an optional `Target` specification [python/tvm/relax/base_py_module.py:95-100](). It extracts attributes and item access methods directly from the inner `IRModule` (`self.functions`, `self.attrs`, `self.__getitem__`, etc.) to preserve standard IRModule semantics [python/tvm/relax/base_py_module.py:105-115]().

It partitions the functions defined inside the module into distinct collections by inspecting their runtime types:
1. `tirx.Function` instances are identified and their name hints are added to `self.tir_func_names` [python/tvm/relax/base_py_module.py:152-156]().
2. `relax.Function` instances are collected into `self.relax_func_names` [python/tvm/relax/base_py_module.py:157-158]().
3. Python-defined functions (`@I.pyfunc`) are exposed via attribute lookup in `self.pyfuncs` [python/tvm/relax/base_py_module.py:116-138]().

Sources: [python/tvm/relax/base_py_module.py:95-159]()

---

## Python Function Registration and Lifecycle Management

To manage global registration of Python functions across multiple instances and avoid dangling symbol references during teardown, `BasePyModule` maintains a module-level ownership tracker dictionary, `_PY_FUNC_OWNERS` [python/tvm/relax/base_py_module.py:50-52](). 

When a python function is registered:
- Ownership of the registered name is assigned to `id(self)` in `_PY_FUNC_OWNERS` [python/tvm/relax/base_py_module.py:50-52]().
- In the destructor (`__del__`), the module checks which registered functions it still owns before unregistering them via the runtime packed function `vm.builtin.unregister_py_func` [python/tvm/relax/base_py_module.py:72-93]().
- If Python interpreter finalization is active (`sys.is_finalizing()`), unregistration is safely bypassed to prevent null-dereference faults [python/tvm/relax/base_py_module.py:84-86]().

```mermaid
graph TD
    DelCall["BasePyModule.__del__"] --> CheckReg["Check _registered_py_funcs"]
    CheckReg --> FilterOwned["Filter names where _PY_FUNC_OWNERS == id(self)"]
    FilterOwned --> CheckFinal{"sys.is_finalizing()?"}
    CheckFinal -->|Yes| Exit["Return Early"]
    CheckFinal -->|No| GetUnreg["tvm_ffi.get_global_func('vm.builtin.unregister_py_func')"]
    GetUnreg --> InvokeUnreg["Invoke unregister_py_func(name)"]
    InvokeUnreg --> Cleanup["Delete from _PY_FUNC_OWNERS"]

    subgraph "Code Entity Space"
      DelCall
      CheckReg
      FilterOwned
      CheckFinal
      GetUnreg
      InvokeUnreg
      Cleanup
    end
```
*Diagram 2: Natural Language to Code Entity Space mapping for `BasePyModule` destruction and global symbol cleanup.*

Sources: [python/tvm/relax/base_py_module.py:50-93](), [src/runtime/vm/builtin.cc:45-52]()

---

## Tensor Interoperability and DLPack Conversion

`BasePyModule` provides helper routines to bridge external deep learning tensor formats (such as PyTorch tensors) with TVM native runtime tensors (`tvm_tirx.runtime.Tensor`) without unnecessary data copying [python/tvm/relax/base_py_module.py:55-66](). 

It attempts to load an accelerated C-DLPack extension (`_FASTER_DLPACK_EXTENSION`) via `tvm_ffi` [python/tvm/relax/base_py_module.py:42-47](). If unavailable, it falls back to legacy PyTorch DLPack mechanisms (`to_dlpack_legacy`) [python/tvm/relax/base_py_module.py:37-40](). Inside hybrid `@I.pyfunc` implementations, tensors are converted prior to invoking compiled `call_tir` kernels and converted back before returning results to Python frameworks [tests/python/relax/test_base_py_module_printer.py:36-50]().

Sources: [python/tvm/relax/base_py_module.py:37-48](), [tests/python/relax/test_base_py_module_printer.py:32-72]()

---

## Integration with Relax Virtual Machine and TIR

Relax functions within a `BasePyModule` are compiled into executable bytecode using `relax.VirtualMachine` [python/tvm/relax/base_py_module.py:137](). When a compiled Relax function or TIR kernel is invoked via attribute access (`__getattr__`), `BasePyModule` delegates execution either to the loaded virtual machine instance (`self.relax_vm[name]`) or to compiled TIR wrapper functions (`self.compiled_tir_funcs[name]`), enabling unified execution of high-level graph logic and low-level scheduled tensor kernels [python/tvm/relax/base_py_module.py:116-133]().

Sources: [python/tvm/relax/base_py_module.py:116-149]()

---

# Page: Compiler Transformations

# Compiler Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/relax/transform.h](include/tvm/relax/transform.h)
- [python/tvm/relax/transform/__init__.py](python/tvm/relax/transform/__init__.py)
- [python/tvm/relax/transform/fuse_transpose_matmul.py](python/tvm/relax/transform/fuse_transpose_matmul.py)
- [python/tvm/relax/transform/transform.py](python/tvm/relax/transform/transform.py)
- [src/relax/transform/eliminate_common_subexpr.cc](src/relax/transform/eliminate_common_subexpr.cc)
- [src/relax/transform/meta_schedule.cc](src/relax/transform/meta_schedule.cc)
- [tests/python/relax/test_transform_cse.py](tests/python/relax/test_transform_cse.py)
- [tests/python/relax/test_transform_fuse_transpose_matmul.py](tests/python/relax/test_transform_fuse_transpose_matmul.py)
- [tests/python/relax/test_transform_meta_schedule_apply_database.py](tests/python/relax/test_transform_meta_schedule_apply_database.py)
- [tests/python/relax/test_transform_meta_schedule_tuning.py](tests/python/relax/test_transform_meta_schedule_tuning.py)

</details>



This page provides an overview of optimization and transformation passes in TVM across the Relax high-level functional IR and the S-TIR schedulable tensor program layer. Compiler transformations are organized as modular passes operating on `IRModule` instances, managed through pass contexts and execution pipelines.

For detailed information on specific subsystems, see the child pages:
- [Relax Transformations](#5.1) — Document the Relax pass catalog: normalization, canonicalization, CSE, dead code elimination, constant folding, lift/bundle transform params, lazy params.
- [Dataflow Pattern Language](#5.2) — Document the Relax DPL: pattern nodes, the dataflow matcher, rewrite API and pattern contexts used by fusion and BYOC.
- [S-TIR Transformations](#5.3) — Document S-TIR passes: lower_opaque_block, loop partition, software pipelining, storage access/shared memory merging, cross-thread reduction, tensorcore rewrites.
- [MetaSchedule and DLight Auto-Tuning](#5.4) — Document the MetaSchedule search framework, databases/trace application, and the DLight default GPU schedule rules (gemv, matmul, low-batch gemv).
- [Automatic Differentiation and Training](#5.5) — Document the Gradient pass, op gradient registry, grad ops, optimizers and the Trainer/SetupTrainer utilities.

Sources: [python/tvm/relax/transform/transform.py:19-55](), [include/tvm/relax/transform.h:20-58]()

---

## Transformation Architecture Overview

TVM structures compiler optimizations into hierarchical pass types: `ModulePass`, `FunctionPass`, and `DataflowBlockPass` [python/tvm/relax/transform/transform.py:44-54](). These passes communicate via shared IR structures and are controlled by pass contexts.

```mermaid
graph TB
    subgraph "Relax Infrastructure"
        FP[FunctionPass]
        DBP[DataflowBlockPass]
        CSE[EliminateCommonSubexpr]
        FTP[FuseTransposeMatmul]
    end

    subgraph "MetaSchedule & S-TIR"
        MSAD[MetaScheduleApplyDatabase]
        MST[MetaScheduleTuner]
    end

    FP --> CSE
    FP --> FTP
    DBP -.operates.-> RelaxIR["Relax IRModule"]
    RelaxIR --> MSAD
    RelaxIR --> MST
```
Sources: [python/tvm/relax/transform/transform.py:44-54](), [python/tvm/relax/transform/__init__.py:40-91](), [src/relax/transform/eliminate_common_subexpr.cc:93-110]()

---

## 5.1 Relax Transformations

Relax transformations operate on the high-level functional graph IR. Passes include structural cleanup, common subexpression elimination, constant folding, operator fusion, layout transformations, and memory planning [include/tvm/relax/transform.h:100-191]().

For detailed documentation, see [Relax Transformations](#5.1).

Sources: [include/tvm/relax/transform.h:21-193](), [python/tvm/relax/transform/__init__.py:20-88]()

---

## 5.2 Dataflow Pattern Language (DPL)

The Relax Dataflow Pattern Language provides pattern nodes and matching infrastructure (`DFPattern`, dataflow matcher) to perform graph rewrites, operator fusion, and bring-your-own-codegen (BYOC) pattern matching [python/tvm/relax/transform/transform.py:34-34]().

For detailed documentation, see [Dataflow Pattern Language](#5.2).

Sources: [python/tvm/relax/transform/transform.py:34-34](), [python/tvm/relax/transform/fuse_transpose_matmul.py:28-78]()

---

## 5.3 S-TIR Transformations

S-TIR transformations optimize schedulable block-based TensorIR programs (`tvm.s_tir`). This layer handles block lowering, loop transformations, software pipelining, and hardware-specific rewrites.

For detailed documentation, see [S-TIR Transformations](#5.3).

Sources: [src/relax/transform/meta_schedule.cc:28-35](), [tests/python/relax/test_transform_meta_schedule_tuning.py:40-50]()

---

## 5.4 MetaSchedule and DLight Auto-Tuning

MetaSchedule and DLight provide automated search frameworks and default GPU scheduling rules (such as for `gemv`, `matmul`, and low-batch `gemv`). They interface with IR modules through tuning passes and database applications [src/relax/transform/meta_schedule.cc:39-150]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        MetaScheduleTuner["MetaScheduleTuner"]
        MetaScheduleApplyDatabase["MetaScheduleApplyDatabase"]
        JSONDatabase["s_tir::meta_schedule::Database"]
    end

    MetaScheduleTuner -->|"tunes and commits"| JSONDatabase
    JSONDatabase -->|"queries and applies trace"| MetaScheduleApplyDatabase
```
Sources: [src/relax/transform/meta_schedule.cc:39-150](), [tests/python/relax/test_transform_meta_schedule_apply_database.py:74-84]()

For detailed documentation, see [MetaSchedule and DLight Auto-Tuning](#5.4).

Sources: [src/relax/transform/meta_schedule.cc:20-151](), [tests/python/relax/test_transform_meta_schedule_tuning.py:94-169]()

---

## 5.5 Automatic Differentiation and Training

Automatic differentiation in Relax is implemented via the `Gradient` pass, which performs reverse-mode differentiation on Relax functions with dataflow blocks, generating corresponding adjoint functions for training workflows [python/tvm/relax/transform/transform.py:56-108]().

For detailed documentation, see [Automatic Differentiation and Training](#5.5).

Sources: [python/tvm/relax/transform/transform.py:56-108]()

---

# Page: Relax Transformations

# Relax Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/relax/transform.h](include/tvm/relax/transform.h)
- [python/tvm/relax/transform/__init__.py](python/tvm/relax/transform/__init__.py)
- [python/tvm/relax/transform/fuse_transpose_matmul.py](python/tvm/relax/transform/fuse_transpose_matmul.py)
- [python/tvm/relax/transform/lazy_transform_params.py](python/tvm/relax/transform/lazy_transform_params.py)
- [python/tvm/relax/transform/transform.py](python/tvm/relax/transform/transform.py)
- [src/relax/transform/bundle_model_params.cc](src/relax/transform/bundle_model_params.cc)
- [src/relax/transform/canonicalize_bindings.cc](src/relax/transform/canonicalize_bindings.cc)
- [src/relax/transform/convert_dataflow.cc](src/relax/transform/convert_dataflow.cc)
- [src/relax/transform/dead_code_elimination.cc](src/relax/transform/dead_code_elimination.cc)
- [src/relax/transform/eliminate_common_subexpr.cc](src/relax/transform/eliminate_common_subexpr.cc)
- [src/relax/transform/lazy_transform_params.cc](src/relax/transform/lazy_transform_params.cc)
- [src/relax/transform/lift_transform_params.cc](src/relax/transform/lift_transform_params.cc)
- [src/relax/transform/meta_schedule.cc](src/relax/transform/meta_schedule.cc)
- [src/relax/transform/utils.cc](src/relax/transform/utils.cc)
- [src/relax/transform/utils.h](src/relax/transform/utils.h)
- [tests/python/relax/conftest.py](tests/python/relax/conftest.py)
- [tests/python/relax/test_transform_bundle_model_params.py](tests/python/relax/test_transform_bundle_model_params.py)
- [tests/python/relax/test_transform_canonicalize_bindings.py](tests/python/relax/test_transform_canonicalize_bindings.py)
- [tests/python/relax/test_transform_convert_dataflow.py](tests/python/relax/test_transform_convert_dataflow.py)
- [tests/python/relax/test_transform_cse.py](tests/python/relax/test_transform_cse.py)
- [tests/python/relax/test_transform_dead_code_elimination.py](tests/python/relax/test_transform_dead_code_elimination.py)
- [tests/python/relax/test_transform_fuse_transpose_matmul.py](tests/python/relax/test_transform_fuse_transpose_matmul.py)
- [tests/python/relax/test_transform_lazy_transform_params.py](tests/python/relax/test_transform_lazy_transform_params.py)
- [tests/python/relax/test_transform_lift_transform_params.py](tests/python/relax/test_transform_lift_transform_params.py)
- [tests/python/relax/test_transform_meta_schedule_apply_database.py](tests/python/relax/test_transform_meta_schedule_apply_database.py)
- [tests/python/relax/test_transform_meta_schedule_tuning.py](tests/python/relax/test_transform_meta_schedule_tuning.py)

</details>



**Purpose**: This document provides an overview of the optimization and transformation passes operating on the Relax IR catalog. It covers core normalization, canonicalization, graph simplifications, dead code elimination, constant folding, parameter lifting/bundling, and lazy parameter transformations. 

For detailed information on operator fusion, see [Operator Fusion](#5.1.1). For memory planning and allocation, see [Memory Planning and Allocation](#5.1.2). For layout and precision conversions, see [Layout and Precision Transformations](#5.1.3).

## Pass Infrastructure and Granularity

Relax transformations execute as passes derived from the base module and function pass classes [python/tvm/relax/transform/transform.py:44-53](). Passes operate at different granularities within an `IRModule`:

* **Module-level passes**: Modify global module structures, global functions, and cross-function symbols.
* **`FunctionPass`**: Optimizes individual `relax.Function` instances [python/tvm/relax/transform/transform.py:44-48]().
* **`DataflowBlockPass`**: Focuses optimizations inside specific `relax.DataflowBlock` scopes [python/tvm/relax/transform/transform.py:51-54]().

Title: "PassGranularityHierarchy"
```mermaid
graph TB
    subgraph "Code Entity Space"
        IRMod["tvm.ir.IRModule"]
        FuncPass["relax.FunctionPass"]
        DFPass["relax.DataflowBlockPass"]
    end
    
    IRMod -->|"Applies to Functions"| FuncPass
    FuncPass -->|"Applies to DataflowBlocks"| DFPass
```
Sources: [python/tvm/relax/transform/transform.py:44-54](), [include/tvm/relax/transform.h:46-71]()

## Normalization, Canonicalization, and CSE

To maintain structural invariants, Relax modules undergo normalization, binding canonicalization, and common subexpression elimination (CSE):

* **`Normalize`**: Transforms Relax AST to A-normal form (ANF) and populates expression types [include/tvm/relax/transform.h:154-160]().
* **`CanonicalizeBindings`**: Folds trivial variable bindings (e.g., `y = x`) and match-shape nodes to simplify use-def chains [include/tvm/relax/transform.h:170-182]().
* **`EliminateCommonSubexpr`**: Detects and merges identical subexpression evaluations within a scope. It supports a `call_only` flag to restrict de-duplication exclusively to `Call` nodes [include/tvm/relax/transform.h:185-191](), implemented via `CommonSubexprEliminator` [src/relax/transform/eliminate_common_subexpr.cc:93-95]().

Title: "OptimizationPassCatalog"
```mermaid
graph LR
    subgraph "Code Entity Space"
        Norm["relax.transform.Normalize"]
        Canon["relax.transform.CanonicalizeBindings"]
        CSE["relax.transform.EliminateCommonSubexpr"]
    end
    
    Norm -->|"Enforces ANF"| Canon
    Canon -->|"Folds Aliases"| CSE
```
Sources: [include/tvm/relax/transform.h:154-191](), [src/relax/transform/eliminate_common_subexpr.cc:93-95]()

## Dead Code Elimination and Constant Folding

Graph cleaning passes remove unreachable code structures and pre-evaluate compile-time constants:

* **`DeadCodeElimination`**: Scans dataflow blocks in reverse order to remove unused `DataflowVar` bindings and sweeps unreferenced global functions from the module [src/relax/transform/utils.h:125-125]().
* **`FoldConstant`**: Evaluates expressions computable at compile time and binds them directly to constant tensors [python/tvm/relax/transform/__init__.py:43-43]().

Sources: [src/relax/transform/utils.h:125-125](), [python/tvm/relax/transform/__init__.py:43-43]()

## Parameter Lifting and Lazy Transformation

Parameter management passes separate static model weights from runtime inputs, enabling pre-processing and lazy memory loading:

* **`LiftTransformParams`**: Identifies parameter pre-processing computations (such as layout conversions) and lifts them into a separate compile-time initialization function [src/relax/transform/lift_transform_params.cc:21-23]().
* **`BundleModelParams`**: Packs multiple parameter tensors into structured tuples for efficient initialization [python/tvm/relax/transform/__init__.py:28-28]().
* **`LazyTransformParams`**: Rewrites parameter loading logic so individual weights are fetched, transformed, and released incrementally via runtime hooks rather than resident all at once [python/tvm/relax/transform/lazy_transform_params.py:19-19]().

Title: "ParameterTransformationFlow"
```mermaid
graph TB
    subgraph "Code Entity Space"
        Lift["relax.transform.LiftTransformParams"]
        Bundle["relax.transform.BundleModelParams"]
        Lazy["relax.transform.LazyTransformParams"]
    end
    
    Lift -->|"Extracts Preprocessing"| Bundle
    Bundle -->|"Packs Parameters"| Lazy
```
Sources: [src/relax/transform/lift_transform_params.cc:21-23](), [python/tvm/relax/transform/__init__.py:28-28](), [python/tvm/relax/transform/lazy_transform_params.py:19-19]()

## Operator Fusion

Operator fusion groups high-level operations into fused kernels to reduce memory overhead. Key passes include `FuseOps`, `FuseTIR`, `FuseOpsByPattern`, `MergeCompositeFunctions`, and `fuse_transpose_matmul` [python/tvm/relax/transform/__init__.py:45-47,59]().

For detailed documentation, see [Operator Fusion](#5.1.1).

Sources: [python/tvm/relax/transform/__init__.py:45-59]()

## Memory Planning and Allocation

Memory planning optimizes tensor lifetime and workspace allocation. Key passes include `StaticPlanBlockMemory`, `CallTIRRewrite`, `LowerAllocTensor`, `KillAfterLastUse`, workspace allocation, and CUDA graph rewriting [python/tvm/relax/transform/__init__.py:21,29,51,57,72,77]().

For detailed documentation, see [Memory Planning and Allocation](#5.1.2).

Sources: [python/tvm/relax/transform/__init__.py:21-77]()

## Layout and Precision Transformations

Layout and precision passes adapt tensors for hardware requirements. Key passes include `ConvertLayout`, `AlterOpImpl`, `ToMixedPrecision`, layout transformation analysis, and redundant reshape removal [python/tvm/relax/transform/__init__.py:22,33,78]().

For detailed documentation, see [Layout and Precision Transformations](#5.1.3).

Sources: [python/tvm/relax/transform/__init__.py:22-97]()

---

# Page: Operator Fusion

# Operator Fusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/dpl/__init__.py](python/tvm/relax/dpl/__init__.py)
- [python/tvm/relax/dpl/_ffi.py](python/tvm/relax/dpl/_ffi.py)
- [python/tvm/relax/dpl/context.py](python/tvm/relax/dpl/context.py)
- [python/tvm/relax/dpl/rewrite.py](python/tvm/relax/dpl/rewrite.py)
- [src/relax/analysis/var2value.cc](src/relax/analysis/var2value.cc)
- [src/relax/transform/combine_parallel_matmul.cc](src/relax/transform/combine_parallel_matmul.cc)
- [src/relax/transform/fuse_ops.cc](src/relax/transform/fuse_ops.cc)
- [src/relax/transform/fuse_tir.cc](src/relax/transform/fuse_tir.cc)
- [src/relax/transform/merge_composite_functions.cc](src/relax/transform/merge_composite_functions.cc)
- [tests/python/relax/test_transform_combine_parallel_matmul.py](tests/python/relax/test_transform_combine_parallel_matmul.py)
- [tests/python/relax/test_transform_fuse_ops.py](tests/python/relax/test_transform_fuse_ops.py)
- [tests/python/relax/test_transform_fuse_ops_by_pattern.py](tests/python/relax/test_transform_fuse_ops_by_pattern.py)
- [tests/python/relax/test_transform_fuse_tir.py](tests/python/relax/test_transform_fuse_tir.py)
- [tests/python/relax/test_transform_merge_composite_functions.py](tests/python/relax/test_transform_merge_composite_functions.py)

</details>



## Purpose and Scope
Operator fusion is a critical optimization phase within the Apache TVM Relax graph intermediate representation (IR) compilation pipeline. Its primary goals are to reduce memory bandwidth overhead by eliminating intermediate global tensor allocations, maximize cache locality, and lower high-level tensor operations into unified, schedulable low-level kernels. 

This wiki page documents the core operator fusion passes and related infrastructure implemented in TVM:
- **`FuseOps`**: Graph-level partitioning and fusion via post-dominator analysis [src/relax/transform/fuse_ops.cc:68-105]().
- **`FuseTIR`**: Lowering and merging grouped primitive Relax functions into unified TIR/TIRx kernels [src/relax/transform/fuse_tir.cc:37-45]().
- **`FuseOpsByPattern`**: Structural pattern-based fusion utilizing the Dataflow Pattern Language (DPL).
- **`MergeCompositeFunctions`**: Merging subgraphs annotated by pattern fusion for external accelerator codegen (BYOC) [src/relax/transform/merge_composite_functions.cc:20-35]().
- **`CombineParallelMatmul`**: Specialized tensor-level fusion combining parallel matrix multiplication branches [src/relax/transform/combine_parallel_matmul.cc:48-75]().

---

## 1. Graph Partitioning and Fusion (`FuseOps`)

The `FuseOps` pass groups dataflow bindings inside Relax functions into new, fine-grained primitive functions [src/relax/transform/fuse_ops.cc:21-28](). The main algorithmic challenge in general operator fusion is handling diamond-shaped branches (e.g., where a single tensor output fans out to multiple operators that later reconverge at an elementwise addition). 

### Implementation Details
`FuseOps` solves this by computing post-dominators on a directed acyclic graph (DAG) representation of the dataflow block:
1. **Graph Creation**: `GraphCreator::Create` inspects the `IRModule` and extracts a dataflow dependency graph (`IndexedForwardGraph`) [src/relax/transform/fuse_ops.cc:124-150]().
2. **Post-Dominator Tree**: Computes the immediate post-dominator for each node via a Lowest Common Ancestor (LCA) algorithm optimized for DAGs [src/relax/transform/fuse_ops.cc:90-95]().
3. **Fusion Decision & Union-Find**: Traverses each node and evaluates whether paths to its immediate post-dominator satisfy fusion criteria (`CheckPath`), then commits groups using an Union-Find data structure (`CommitFuse`) [src/relax/transform/fuse_ops.cc:97-104]().

```mermaid
graph TD
    subgraph "Code Entity Space: Graph Construction"
        GC["GraphCreator::Create"] --> IFG["IndexedForwardGraph"]
        IFG --> EV["ExprVisitor::VisitExpr_"]
    end
    subgraph "Code Entity Space: Analysis & Grouping"
        IFG --> PDA["Post-Dominator LCA Analysis"]
        PDA --> UF["Union-Find Grouping Structure"]
        UF --> FP["Primitive Function Extraction"]
    end
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Bridging natural language operator fusion concepts to `GraphCreator` and `IndexedForwardGraph` entities in C++.*

Sources: `src/relax/transform/fuse_ops.cc:68-150]()`

---

## 2. Kernel Lowering and Merging (`FuseTIR`)

Once `FuseOps` annotates groups of operators as private primitive functions (with `attrs={"Primitive": True}`), the **`FuseTIR`** pass lowers and fuses them into schedulable TensorIR (S-TIR) functions.

### Implementation Details
- `FuseTIR` traverses the Relax module, detects calls to primitive functions, and merges their constituent TE/TOPI operations into a single cohesive TIR body [tests/python/relax/test_transform_fuse_tir.py:38-78]().
- **`SymbolicMatcher`**: When parameterized expressions and symbolic shapes must align across fused boundaries, `SymbolicMatcher` resolves symbolic variables against concrete arguments, updating shape remappings (`var_remap`) and proving constraints via the analytical engine [src/relax/transform/fuse_tir.cc:45-66]().

Sources: `src/relax/transform/fuse_tir.cc:37-164()`, `tests/python/relax/test_transform_fuse_tir.py:38-78()`

---

## 3. Pattern-Based Fusion (`FuseOpsByPattern`)

While `FuseOps` relies on general heuristics and op-pattern kinds (e.g., elementwise, broadcast, reduction, opaque), **`FuseOpsByPattern`** enables target-specific or library-specific fusion rules (such as for TensorRT, DNNL, cuBLAS, or CUTLASS) via the Dataflow Pattern Language (DPL).

### Mechanisms
- **`PatternContext` & `DFPattern`**: Users define structural subgraphs (e.g., `is_op("relax.nn.conv2d")` followed by `is_op("relax.nn.relu")`) [tests/python/relax/test_transform_fuse_ops_by_pattern.py:40-100]().
- **Annotation**: Matches are annotated with `"Composite"` and `"Codegen"` attributes, turning matched subgraphs into specialized composite functions ready for external lowering or code generation [tests/python/relax/test_transform_fuse_ops_by_pattern.py:70-90]().

Sources: `tests/python/relax/test_transform_fuse_ops_by_pattern.py:40-150]()`, `python/tvm/relax/dpl/rewrite.py:32-152()`

---

## 4. Merging Composite Functions (`MergeCompositeFunctions`)

When multiple composite subgraphs are identified via `FuseOpsByPattern`, they sometimes need to be merged into larger offloadable units for external runtimes. The **`MergeCompositeFunctions`** pass handles this grouping.

### Implementation Details
- **`CompositeGroupsBuilder`**: Implements a `MemoizedExprTranslator` that assigns a `GraphPartitioner::Group` to each subexpression according to dataflow order [src/relax/transform/merge_composite_functions.cc:80-112]().
- **Transitive Dependency Tracking**: Prevents cyclic dependencies when merging child composite nodes into parent groups by propagating direct and indirect dependency relations [src/relax/transform/merge_composite_functions.cc:28-55]().

```mermaid
graph TD
    subgraph "Code Entity Space: Composite Grouping"
        CGB["CompositeGroupsBuilder::Run"] --> CVU["CollectVarUsage"]
        CVU --> VE["VisitExpr_ (SeqExpr/Call/Tuple)"]
        VE --> G["GraphPartitioner::Group"]
    end
    subgraph "Code Entity Space: Dependency Resolution"
        G --> MG["MergeGroup / FindRoot"]
        MG --> UGD["UpdateGroupDependencies"]
        UGD --> AN["Annotate kCodegen & kGlobalSymbol"]
    end
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Mapping composite function merging logic to `CompositeGroupsBuilder` and `GraphPartitioner::Group` C++ classes.*

Sources: `src/relax/transform/merge_composite_functions.cc:74-176()`

---

## 5. Specialized Tensor Fusions (`CombineParallelMatmul`)

In transformer architectures and multi-head attention blocks, multiple parallel matrix multiplications are frequently invoked independently. The **`CombineParallelMatmul`** pass identifies these parallel branches and fuses them into a single wide matrix multiplication followed by `concat` and `split` operations [src/relax/transform/combine_parallel_matmul.cc:48-80](), [tests/python/relax/test_transform_combine_parallel_matmul.cc:84-130]().

### Workflow
1. **Pattern Matching**: Uses `Patterns` and `PatternContext` to locate parallel `relax.matmul` calls sharing the same left-hand side (LHS) input tensor [src/relax/transform/combine_parallel_matmul.cc:65-116]().
2. **Shape Grouping**: Groups Right-Hand Side (RHS) matrices by rank and verifies batch-dimension compatibility using `sym::Analyzer` [src/relax/transform/combine_parallel_matmul.cc:48-55](), [src/relax/transform/combine_parallel_matmul.cc:121-134]().
3. **Rewriting**: Concatenates RHS weights along the reduction/column axis, executes a single batched `relax.matmul`, adds optional biases, and splits the resulting tensor back into the expected separate branches [tests/python/relax/test_transform_combine_parallel_matmul.cc:90-157]().

Sources: `src/relax/transform/combine_parallel_matmul.cc:39-181()`, `tests/python/relax/test_transform_combine_parallel_matmul.cc:78-188()`

---

# Page: Memory Planning and Allocation

# Memory Planning and Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/get_started/tutorials/ir_module.py](docs/get_started/tutorials/ir_module.py)
- [docs/how_to/tutorials/customize_opt.py](docs/how_to/tutorials/customize_opt.py)
- [docs/how_to/tutorials/e2e_opt_model.py](docs/how_to/tutorials/e2e_opt_model.py)
- [docs/tirx/api/cuda_compile.rst](docs/tirx/api/cuda_compile.rst)
- [docs/tirx/native_basics/cuda/compiling.rst](docs/tirx/native_basics/cuda/compiling.rst)
- [python/tvm/driver/build_module.py](python/tvm/driver/build_module.py)
- [python/tvm/relax/__init__.py](python/tvm/relax/__init__.py)
- [python/tvm/relax/op/builtin/builtin.py](python/tvm/relax/op/builtin/builtin.py)
- [python/tvm/relax/op/memory/memory.py](python/tvm/relax/op/memory/memory.py)
- [python/tvm/relax/op/vm/vm.py](python/tvm/relax/op/vm/vm.py)
- [python/tvm/relax/pipeline.py](python/tvm/relax/pipeline.py)
- [python/tvm/relax/vm_build.py](python/tvm/relax/vm_build.py)
- [src/relax/transform/call_tir_rewrite.cc](src/relax/transform/call_tir_rewrite.cc)
- [src/relax/transform/lower_alloc_tensor.cc](src/relax/transform/lower_alloc_tensor.cc)
- [src/relax/transform/rewrite_cuda_graph.cc](src/relax/transform/rewrite_cuda_graph.cc)
- [src/relax/transform/static_plan_block_memory.cc](src/relax/transform/static_plan_block_memory.cc)
- [tests/python/disco/test_nvshmem.py](tests/python/disco/test_nvshmem.py)
- [tests/python/relax/test_transform_rewrite_cuda_graph.py](tests/python/relax/test_transform_rewrite_cuda_graph.py)
- [tests/python/relax/test_transform_static_plan_block_memory.py](tests/python/relax/test_transform_static_plan_block_memory.py)

</details>



## Purpose and Scope
This document details the memory planning, tensor allocation, and execution graph rewriting infrastructure in Apache TVM's Relax IR. It covers the end-to-end memory pipeline spanning explicit tensor allocation (`CallTIRRewrite`), static storage reuse (`StaticPlanBlockMemory`), CUDA graph capturing (`RewriteCUDAGraph`), and lifetime management (`LowerAllocTensor` and `KillAfterLastUse`).

---

## 1. The Memory Planning Pipeline & Pass Ordering

Memory planning in Relax operates as a sequence of compiler transformations within the default build pipeline defined in `python/tvm/relax/pipeline.py:82-110` [python/tvm/relax/pipeline.py:82-110](). These passes transition high-level tensor operations into explicitly managed memory scopes and low-level runtime VM instructions.

```mermaid
graph TD
    sub0[""Input Relax IRModule""] --> pass1[""CallTIRRewrite (src/relax/transform/call_tir_rewrite.cc)""]
    pass1 --> pass2[""StaticPlanBlockMemory (src/relax/transform/static_plan_block_memory.cc)""]
    pass2 --> pass3[""RewriteCUDAGraph (src/relax/transform/rewrite_cuda_graph.cc)""]
    pass3 --> pass4[""LowerAllocTensor (src/relax/transform/lower_alloc_tensor.cc)""]
    pass4 --> pass5[""KillAfterLastUse""]
    pass5 --> out[""Lowered IRModule ready for VM Codegen""]
```
*Sources: `python/tvm/relax/pipeline.py`, `src/relax/transform/call_tir_rewrite.cc`, `src/relax/transform/static_plan_block_memory.cc`, `src/relax/transform/rewrite_cuda_graph.cc`*

---

## 2. Explicit Allocation with CallTIRRewrite

The `CallTIRRewrite` pass converts implicit output allocations in `call_tir`, `call_tir_inplace`, and `call_dps_packed` primitives into explicit `relax.builtin.alloc_tensor` calls followed by `call_tir_packed` invocations [src/relax/transform/call_tir_rewrite.cc:20-48]().

### Key Implementation: `CallTIRMutator`
The C++ class `CallTIRMutator` (`src/relax/transform/call_tir_rewrite.cc:49`) traverses Relax functions in post-order, inspecting `CallObj` nodes:
- For single-tensor outputs, it emits a `relax.builtin.alloc_tensor` using `AllocateOutputTensor` [src/relax/transform/call_tir_rewrite.cc:80-84]().
- For tuple outputs, it flattens and allocates individual output tensors [src/relax/transform/call_tir_rewrite.cc:93-121]().
- It rewrites the invocation into a `call_tir_packed` referencing the allocated buffer [src/relax/transform/call_tir_rewrite.cc:141-158]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Concept"]
        A["Explicit Tensor Allocation Rewrite"]
    end
    subgraph CodeSpace["Code Entity Space"]
        B["tvm::relax::CallTIRMutator"] --> C["src/relax/transform/call_tir_rewrite.cc"]
        C --> D["relax.builtin.alloc_tensor"]
        C --> E["relax.call_tir_packed"]
    end
    NaturalLanguage --> CodeSpace
```
*Sources: `src/relax/transform/call_tir_rewrite.cc`*

---

## 3. Static Memory Planning: StaticPlanBlockMemory

`StaticPlanBlockMemory` (`src/relax/transform/static_plan_block_memory.cc:20`) performs static analysis and reuse planning at the `BindingBlock` level. It eliminates redundant allocations by sharing memory buffers among tensors with non-overlapping lifetimes.

### Core Data Structure: `StorageTokenObj`
Reusable memory blocks are represented by `StorageTokenObj` (`src/relax/transform/static_plan_block_memory.cc:105`), which tracks:
- `ref_counter`: Reference count across usage sites [src/relax/transform/static_plan_block_memory.cc:110].
- `bytes`: Symbolic or constant size expression (`PrimExpr`) [src/relax/transform/static_plan_block_memory.cc:113].
- `dtype`: Data type (`DLDataType`) [src/relax/transform/static_plan_block_memory.cc:115].
- `storage_scope`: Memory scope (e.g., `global`) [src/relax/transform/static_plan_block_memory.cc:117].

### Three Stages of Planning
1. **Initialization**: Creates a `StorageToken` for each `alloc_tensor` that qualifies for memory sharing [src/relax/transform/static_plan_block_memory.cc:28-31] (excluding function parameters, return values, cross-block tensors, or conditional expressions).
2. **Allocation Planning**: Maintains a pool of available storage tokens. Checks if an existing token can satisfy a new allocation request under sizing criteria; otherwise, allocates a new storage block [src/relax/transform/static_plan_block_memory.cc:33-38].
3. **IR Rewrite**: Inserts `memory.alloc_storage` at the first usage site of each storage token and replaces `builtin.alloc_tensor` with `memory.alloc_tensor` [src/relax/transform/static_plan_block_memory.cc:41-48].

### Dynamic Shape Support via Upper Bounds
Dynamic shapes are supported via the `tir_var_upper_bound` function attribute [src/relax/transform/static_plan_block_memory.cc:55-66]. For example:
```python
R.func_attr({"tir_var_upper_bound": {"n": 1024}})
```
This specifies the upper bound for TIR variable `n`, allowing the pass to statically compute maximum buffer requirements [src/relax/transform/static_plan_block_memory.cc:55-66].

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Static Memory Planning Pass"]
    end
    subgraph CodeSpace["Code Entity Space"]
        B["tvm::relax::StorageTokenObj"] --> C["src/relax/transform/static_plan_block_memory.cc"]
        D["tvm::relax::StorageToken"] --> C
        E["R.memory.alloc_storage"] --> F["python/tvm/relax/op/vm/vm.py"]
        G["R.memory.alloc_tensor"] --> F
    end
    NaturalLanguage --> CodeSpace
```
*Sources: `src/relax/transform/static_plan_block_memory.cc`, `python/tvm/relax/op/vm/vm.py`*

---

## 4. CUDA Graph Rewriting and Capture

The `RewriteCUDAGraph` pass (`src/relax/transform/rewrite_cuda_graph.cc:21`) captures sequences of static CUDA kernel launches into executable CUDA graphs to reduce launch overhead.

### Planning and Lifting (`CUDAGraphRewritePlanner`)
- **Static Regions**: Identified as subgraphs depending strictly on internally allocated storage (`R.memory.alloc_storage`) with constant shapes and no control flow [src/relax/transform/rewrite_cuda_graph.cc:33-36].
- **Function Lifting**: `FuncBuilder` groups `alloc_storage` calls into a dedicated allocation function (e.g., `cuda_graph_alloc`) and lifts computational regions into separate capture functions (e.g., `main_cuda_graph_capture`) [src/relax/transform/rewrite_cuda_graph.cc:100-165, tests/python/relax/test_transform_rewrite_cuda_graph.py:97-120]().
- **Activation**: Enabled via PassContext configuration `relax.backend.use_cuda_graph` [src/relax/transform/rewrite_cuda_graph.cc:72-74, tests/python/relax/test_transform_rewrite_cuda_graph.py:31-36]().

*Sources: `src/relax/transform/rewrite_cuda_graph.cc`, `tests/python/relax/test_transform_rewrite_cuda_graph.py`*

---

## 5. Lowering and Lifetime Management: LowerAllocTensor and KillAfterLastUse

Following static planning and graph rewriting:
- **`LowerAllocTensor`**: Converts high-level memory primitives into concrete runtime operations.
- **`KillAfterLastUse`**: Inserts explicit `memory.kill_tensor` and `memory.kill_storage` instructions immediately following the last referenced use of each buffer [src/relax/transform/static_plan_block_memory.cc:49-54, tests/python/relax/test_transform_rewrite_cuda_graph.py:64-77](). This ensures prompt memory reclamation in the Relax Virtual Machine without requiring complex dynamic tracking.

*Sources: `src/relax/transform/static_plan_block_memory.cc`, `python/tvm/relax/pipeline.py`*

---

# Page: Layout and Precision Transformations

# Layout and Precision Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/transform/optimize_layout_transform.py](python/tvm/relax/transform/optimize_layout_transform.py)
- [python/tvm/relax/transform/remove_redundant_reshape.py](python/tvm/relax/transform/remove_redundant_reshape.py)
- [src/relax/analysis/layout_transformation.cc](src/relax/analysis/layout_transformation.cc)
- [src/relax/op/tensor/statistical.cc](src/relax/op/tensor/statistical.cc)
- [src/relax/transform/alter_op_impl.cc](src/relax/transform/alter_op_impl.cc)
- [src/relax/transform/convert_layout.cc](src/relax/transform/convert_layout.cc)
- [src/relax/transform/infer_amp_utils.cc](src/relax/transform/infer_amp_utils.cc)
- [src/relax/transform/infer_layout_utils.cc](src/relax/transform/infer_layout_utils.cc)
- [src/relax/transform/to_mixed_precision.cc](src/relax/transform/to_mixed_precision.cc)
- [tests/python/relax/test_analysis_suggest_layout_transforms.py](tests/python/relax/test_analysis_suggest_layout_transforms.py)
- [tests/python/relax/test_optimize_layout_transform.py](tests/python/relax/test_optimize_layout_transform.py)
- [tests/python/relax/test_remove_redundant_reshape.py](tests/python/relax/test_remove_redundant_reshape.py)
- [tests/python/relax/test_transform_alter_op_impl.py](tests/python/relax/test_transform_alter_op_impl.py)
- [tests/python/relax/test_transform_convert_layout.py](tests/python/relax/test_transform_convert_layout.py)
- [tests/python/relax/test_transform_to_mixed_precision.py](tests/python/relax/test_transform_to_mixed_precision.py)

</details>



This page documents the compilation passes and analysis tools in Apache TVM's Relax IR responsible for layout transformations, operator implementation alterations, automatic mixed precision casting, layout analysis, and redundant reshape elimination. These passes optimize tensor memory layouts and arithmetic precisions to target hardware-specific accelerators (such as TensorCores) efficiently.

---

## 1. Automatic Layout Conversion (`ConvertLayout`)

The `ConvertLayout` pass automatically rewrites tensor layouts in a Relax IRModule (e.g., transitioning convolutional layers from NCHW to NHWC format). It operates via a single forward pass implemented by `LayoutConvertMutator` [src/relax/transform/convert_layout.cc:81-85] that queries registered layout inference functions (`FRelaxInferLayout`) for each operator.

```mermaid
graph TD
    A["Input IRModule"] --> B["LayoutConvertMutator"]
    B --> C["InferLayout Function"]
    C --> D["LayoutConvertAttrs / IndexMap"]
    D --> E["RewriteExpr & Insert permute_dims"]
    E --> F["Converted IRModule"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Code-Entity Mapping for `ConvertLayout` Dataflow.*
Sources: `src/relax/transform/convert_layout.cc`

The rewriter computes index mappings using `tirx::SBijectiveLayout` [src/relax/transform/convert_layout.cc:98] and inserts `relax.permute_dims` or `relax.layout_transform` nodes when layout transitions occur between operators.

Sources: `src/relax/transform/convert_layout.cc`, `tests/python/relax/test_transform_convert_layout.py`

---

## 2. Operator Implementation Alteration (`AlterOpImpl`)

The `AlterOpImpl` pass replaces standard `call_tir` invocations with backend-optimized implementations based on operator attributes (specifically `kOperatorName`) [src/relax/transform/alter_op_impl.cc:21-25]. Managed by `AlterOpImplMutator` [src/relax/transform/alter_op_impl.cc:83-91], this pass maps high-level operators to specialized TensorIR functions and adjusts input/output tensor layouts.

```mermaid
graph TD
    A["AlterOpImplMutator"] --> B["VisitExpr_ CallObj"]
    B --> C["Lookup kOperatorName attribute"]
    C --> D{"Match op_impl_map?"}
    D -- Yes --> E["Get replacement tirx::Function"]
    D -- No --> F["Return original call"]
    E --> G["UpdateInputs with tensor_transforms"]
    G --> H["Construct updated Call with GlobalVar"]
    H --> I["TransformOutputs back to original layout"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Code-Entity Mapping for `AlterOpImplMutator` Execution Path.*
Sources: `src/relax/transform/alter_op_impl.cc`

Before replacement, the pass checks whether shape transformations are bijective using `IsTransformBijective` [src/relax/transform/alter_op_impl.cc:68-76].

Sources: `src/relax/transform/alter_op_impl.cc`, `tests/python/relax/test_transform_alter_op_impl.py`

---

## 3. Layout Transformation Analysis and Optimization

Layout transformation analysis (`src/relax/analysis/layout_transformation.cc`) inspects `tirx::Function` blocks to suggest consistent layout transformations across tensor definitions and usages.

### Spatial Layout Analysis
The analyzer extracts spatial access patterns using `IndexAnalyzer` [src/relax/analysis/layout_transformation.cc:64-97] and `GetSpatialLayout` [src/relax/analysis/layout_transformation.cc:115-133], mapping iterators from block iteration domains to tensor dimensions.

### Redundant Transform Cleanup (`OptimizeLayoutTransform`)
Chained layout transformations introduced by optimization passes are cleaned up by `OptimizeLayoutTransform` [python/tvm/relax/transform/optimize_layout_transform.py:30-48], which pattern-matches redundant `layout_transform` pairs and eliminates them when input and output shapes match [python/tvm/relax/transform/optimize_layout_transform.py:81-84].

Sources: `src/relax/analysis/layout_transformation.cc`, `python/tvm/relax/transform/optimize_layout_transform.py`, `tests/python/relax/test_optimize_layout_transform.py`

---

## 4. Automatic Mixed Precision (`ToMixedPrecision`)

The `ToMixedPrecision` pass automatically casts single-precision (`float32`) floating-point operations to lower-precision formats (`float16` or `bfloat16`) to exploit hardware acceleration features like TensorCores [src/relax/transform/to_mixed_precision.cc:53-70].

### Mixed Precision Policies
Operators are categorized under three policies defined in `GetMixedPrecisionInfo` [src/relax/transform/to_mixed_precision.cc:43-51]:
1. `kAlways`: Always cast arguments to lower precision (e.g., GEMM, convolutions) [src/relax/transform/to_mixed_precision.cc:67-70].
2. `kFollow`: Follow the argument precision type.
3. `kNever`: Retain high precision (`float32`) to prevent numerical instability (e.g., softmax) [src/relax/transform/to_mixed_precision.cc:73-76].

### DType Decision Collector
`DTypeDecisionCollector` uses a backward analysis pass operating over a semi-lattice (Unknown, Float16, Float32) to determine which variables can safely reside in `float16` storage without triggering unnecessary conversions [src/relax/transform/to_mixed_precision.cc:81-92].

Sources: `src/relax/transform/to_mixed_precision.cc`, `tests/python/relax/test_transform_to_mixed_precision.py`

---

## 5. Redundant Reshape Removal (`RemoveRedundantReshape`)

The `RemoveRedundantReshape` pass eliminates consecutive or no-op `relax.reshape` operations within Relax dataflow blocks [python/tvm/relax/transform/remove_redundant_reshape.py:53-65].

```mermaid
graph TD
    A["RemoveRedundantReshape"] --> B["Pattern Match: repeated_reshape / no_op_reshape"]
    B --> C["Check _can_reparent for zero/dynamic dims"]
    C --> D{"Safe to collapse?"}
    D -- Yes --> E["Rewrite call with combined target shape"]
    D -- No --> F["Keep original expression"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 3: Redundant Reshape Elimination Flow.*
Sources: `python/tvm/relax/transform/remove_redundant_reshape.py`

To handle symbolic dimensions and literal zeros (which mean "copy the corresponding input dimension"), `_can_reparent` dynamically re-resolves target shapes against input tensors before safely merging reshape operators [python/tvm/relax/transform/remove_redundant_reshape.py:31-49].

Sources: `python/tvm/relax/transform/remove_redundant_reshape.py`, `tests/python/relax/test_remove_redundant_reshape.py`

---

# Page: Dataflow Pattern Language

# Dataflow Pattern Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/relax/dataflow_matcher.h](include/tvm/relax/dataflow_matcher.h)
- [include/tvm/relax/dataflow_pattern.h](include/tvm/relax/dataflow_pattern.h)
- [include/tvm/relax/dataflow_pattern_functor.h](include/tvm/relax/dataflow_pattern_functor.h)
- [python/tvm/relax/dpl/__init__.py](python/tvm/relax/dpl/__init__.py)
- [python/tvm/relax/dpl/_ffi.py](python/tvm/relax/dpl/_ffi.py)
- [python/tvm/relax/dpl/context.py](python/tvm/relax/dpl/context.py)
- [python/tvm/relax/dpl/pattern.py](python/tvm/relax/dpl/pattern.py)
- [python/tvm/relax/dpl/rewrite.py](python/tvm/relax/dpl/rewrite.py)
- [src/relax/analysis/var2value.cc](src/relax/analysis/var2value.cc)
- [src/relax/ir/dataflow_matcher.cc](src/relax/ir/dataflow_matcher.cc)
- [src/relax/ir/dataflow_pattern.cc](src/relax/ir/dataflow_pattern.cc)
- [src/relax/ir/dataflow_pattern_functor.cc](src/relax/ir/dataflow_pattern_functor.cc)
- [src/relax/transform/combine_parallel_matmul.cc](src/relax/transform/combine_parallel_matmul.cc)
- [src/s_tir/meta_schedule/arg_info.cc](src/s_tir/meta_schedule/arg_info.cc)
- [tests/python/relax/test_dataflow_pattern.py](tests/python/relax/test_dataflow_pattern.py)
- [tests/python/relax/test_fuse_pytorch_conv2d_bias_pattern.py](tests/python/relax/test_fuse_pytorch_conv2d_bias_pattern.py)
- [tests/python/relax/test_transform_combine_parallel_matmul.py](tests/python/relax/test_transform_combine_parallel_matmul.py)

</details>



The Relax Dataflow Pattern Language (DPL) is a declarative toolset used for structural pattern matching and graph rewriting within Relax IR. It provides a mechanism to identify specific subgraphs of operations—such as fused kernels or hardware-specific patterns—and replace them with optimized equivalents or external function calls. DPL is a core component for passes like `FuseOpsByPattern` and Bring Your Own Codegen (BYOC) backends.

## Overview and Purpose

DPL allows developers to express complex IR structures using a set of pattern primitives. These patterns are matched against Relax expressions or entire `DataflowBlock` structures.

Key use cases include:
*   **Fusion**: Identifying patterns like `conv2d -> add -> relu` to create composite functions [tests/python/relax/test_fuse_pytorch_conv2d_bias_pattern.py:46-53]().
*   **BYOC**: Offloading matched subgraphs to external engines (e.g., TensorRT, CUTLASS).
*   **Graph Rewriting**: Performing algebraic simplifications or structural transformations like combining parallel matmuls [src/relax/transform/combine_parallel_matmul.cc:64-74]().

Sources: [tests/python/relax/test_fuse_pytorch_conv2d_bias_pattern.py:46-53](), [src/relax/transform/combine_parallel_matmul.cc:64-74]()

## Core Pattern Types

The language consists of several `DFPattern` subclasses, each targeting a specific Relax IR construct.

### Node-wise Patterns
These patterns match individual Relax expressions based on their type or attributes.

| Pattern Class | Purpose | Python Constructor |
| :--- | :--- | :--- |
| `VarPattern` | Matches a Relax `Var` by name hint [src/relax/ir/dataflow_pattern.cc:101-105]() | `is_var(name)` |
| `DataflowVarPattern` | Matches a `DataflowVar` [src/relax/ir/dataflow_pattern.cc:120-124]() | `is_dfv(name)` |
| `ConstantPattern` | Matches any `relax.Constant` [src/relax/ir/dataflow_pattern.cc:154-160]() | `is_const()` |
| `WildcardPattern` | Matches any expression [python/tvm/relax/dpl/pattern.py:456-463]() | `wildcard()` |
| `CallPattern` | Matches a function call (Op or GlobalVar) [src/relax/ir/dataflow_pattern.cc:164-168]() | `is_op("name")(*args)` |
| `FunctionPattern` | Matches a Relax Function [src/relax/ir/dataflow_pattern.cc:184-188]() | `FunctionPattern(params, body)` |
| `UnorderedTuplePattern` | Matches a `relax.Tuple` regardless of element order [src/relax/ir/dataflow_pattern.cc:209-214]() | `is_tuple(fields, unordered=True)` |

Sources: [src/relax/ir/dataflow_pattern.cc:101-214](), [python/tvm/relax/dpl/pattern.py:456-463]()

### Logic and Constraint Patterns
Patterns can be composed using logical operators:
*   **OrPattern (`|`)**: Matches if either the left or right pattern matches [python/tvm/relax/dpl/pattern.py:67-81]().
*   **AndPattern (`&`)**: Matches if both patterns match the same expression [python/tvm/relax/dpl/pattern.py:83-97]().
*   **NotPattern (`~`)**: Rejects the match if the underlying pattern succeeds [python/tvm/relax/dpl/pattern.py:99-108]().
*   **AttrPattern**: Matches based on operation or call attributes [python/tvm/relax/dpl/pattern.py:110-124]().
*   **ShapePattern**: Matches based on the tensor shape [python/tvm/relax/dpl/pattern.py:144-165]().

Sources: [python/tvm/relax/dpl/pattern.py:67-165]()

### Data Flow Relationship Diagram
The following diagram illustrates how the DPL system bridges high-level Python pattern definitions to the underlying C++ matching engine.

**DPL System Architecture: Pattern to Matcher**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserDef["Match_a_Conv2D_followed_by_a_ReLU"]
    end

    subgraph "Python_API_Space_tvm.relax.dpl"
        PyPattern["tvm.relax.dpl.DFPattern"]
        PyOp["tvm.relax.dpl.is_op"]
        PyCall["tvm.relax.dpl.CallPattern"]
        PyMatch["tvm.relax.dpl.DFPattern.match"]
    end

    subgraph "C++_Implementation_Space_src/relax/ir/"
        CPattern["tvm::relax::DFPattern"]
        CMatcher["tvm::relax::DFPatternMatcher"]
        CFunctor["tvm::relax::DFPatternFunctor"]
    end

    UserDef --> PyOp
    PyOp --> PyCall
    PyCall -- "ffi.match_expr" --> CMatcher
    PyMatch -- "Calls" --> CMatcher
    CMatcher -- "Dispatches via" --> CFunctor
    CFunctor -- "Visits" --> CPattern
```
Sources: [python/tvm/relax/dpl/pattern.py:53-65](), [src/relax/ir/dataflow_matcher.cc:108-112](), [include/tvm/relax/dataflow_pattern_functor.h:57-84]()

## Matching and Rewriting

### Expression Matching
The `DFPatternMatcher` performs a recursive traversal of the Relax expression to check for structural equality against the pattern [src/relax/ir/dataflow_matcher.cc:110-114]().

**Matching Flow**
```mermaid
sequenceDiagram
    participant User as User Code
    participant PM as tvm::relax::DFPatternMatcher
    participant Functor as tvm::relax::DFPatternFunctor
    participant Expr as Relax Expr

    User->>PM: Match(pattern, expr)
    PM->>PM: UnwrapBindings(expr)
    Note over PM: Resolve Var to its bound Expr
    PM->>Functor: VisitDFPattern(pattern, expr)
    Functor->>PM: VisitDFPattern_(CallPatternObj, ...)
    PM->>Expr: Check Op and Args
    Expr-->>PM: Result (bool)
    PM-->>User: Final Match Result
```
Sources: [src/relax/ir/dataflow_matcher.cc:108-112](), [src/relax/ir/dataflow_matcher.cc:114-141](), [src/relax/ir/dataflow_matcher.cc:150-169]()

### Graph Matching Context
For matching across multiple bindings in a `DataflowBlock`, DPL uses `PatternContext`. This allows defining topological constraints like `UsedBy` (`^`) or `OnlyUsedBy` (`>>`) [include/tvm/relax/dataflow_pattern.h:64-86]().

**Example Graph Pattern:**
```python
with PatternContext() as ctx:
    p1 = is_op("relax.matmul")(wildcard(), wildcard())
    p2 = is_op("relax.nn.relu")(p1)
    # Ensure p1 is ONLY used by p2
    ctx.add_constraint(p1, p2, PairCons(PairCons.kOnlyUsedBy))
    matched = ctx.match_dfb(dataflow_block)
```
Sources: [python/tvm/relax/dpl/context.py:27-49](), [src/relax/transform/combine_parallel_matmul.cc:83-114]()

## Pattern-Based Rewriting

DPL provides high-level APIs for transforming Relax IR using matched patterns.

### Rewrite Mechanisms
*   **`rewrite_call`**: Performs expression-level replacement. It takes a pattern and a rewriter function that returns a new expression [python/tvm/relax/dpl/rewrite.py:205-234]().
*   **`RewriteBindings`**: Performs block-level replacement within a function, allowing simultaneous replacement and more complex graph modifications [include/tvm/relax/dataflow_matcher.h:72-75]().
*   **`PatternMatchingRewriter`**: A class-based rewriter that can be constructed from an `IRModule` containing `pattern` and `replacement` functions [python/tvm/relax/dpl/rewrite.py:72-132]().

Sources: [python/tvm/relax/dpl/rewrite.py:72-234](), [include/tvm/relax/dataflow_matcher.h:72-75]()

### Composition of Rewriters
Rewriters can be composed using the OR operator (`|`), allowing multiple rewrite rules to be applied in a single transformation pass [python/tvm/relax/dpl/rewrite.py:153-172]().

Sources: [python/tvm/relax/dpl/rewrite.py:153-172]()

## Implementation Details

### Key Classes and Files

| Entity | Location | Description |
| :--- | :--- | :--- |
| `DFPattern` | `include/tvm/relax/dataflow_pattern.h` | Base class for all patterns [include/tvm/relax/dataflow_pattern.h:102-134]() |
| `DFPatternMatcher` | `src/relax/ir/dataflow_matcher.cc` | The engine that executes the matching logic [src/relax/ir/dataflow_matcher.cc:108]() |
| `DFPatternFunctor` | `include/tvm/relax/dataflow_pattern_functor.h` | Visitor pattern implementation for DPL nodes [include/tvm/relax/dataflow_pattern_functor.h:57]() |
| `RewriteCall` | `src/relax/ir/dataflow_matcher.h` | API for expression-level replacement [include/tvm/relax/dataflow_matcher.h:100-102]() |
| `RewriteBindings` | `src/relax/ir/dataflow_matcher.h` | API for block-level replacement [include/tvm/relax/dataflow_matcher.h:72-75]() |

Sources: [include/tvm/relax/dataflow_pattern.h:102-134](), [src/relax/ir/dataflow_matcher.cc:108](), [include/tvm/relax/dataflow_pattern_functor.h:57](), [include/tvm/relax/dataflow_matcher.h:72-102]()

### Attribute Matching
The matcher can inspect `DictAttrs` or reflected fields of an operation. It uses `ffi::StructuralEqual` to compare the expected attribute value in the pattern with the actual value in the IR [src/relax/ir/dataflow_matcher.cc:66-81]().

Sources: [src/relax/ir/dataflow_matcher.cc:66-81]()

### Variable Unwrapping
A critical feature of the Relax DPL is `UnwrapBindings`. Because Relax functions often consist of fragmented bindings (e.g., `lv0 = add(x, y); lv1 = relu(lv0)`), the matcher automatically follows variable assignments to find the underlying expression when a `var2val` map is provided [src/relax/ir/dataflow_matcher.cc:114-141]().

Sources: [src/relax/ir/dataflow_matcher.cc:114-141]()

---

# Page: S-TIR Transformations

# S-TIR Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/s_tir/analysis/is_pure_function.cc](src/s_tir/analysis/is_pure_function.cc)
- [src/s_tir/backend/adreno/inject_texture_alloc.cc](src/s_tir/backend/adreno/inject_texture_alloc.cc)
- [src/s_tir/backend/adreno/texture_flatten.cc](src/s_tir/backend/adreno/texture_flatten.cc)
- [src/s_tir/meta_schedule/feature_extractor/per_store_feature.cc](src/s_tir/meta_schedule/feature_extractor/per_store_feature.cc)
- [src/s_tir/meta_schedule/schedule/cuda/thread_bind.cc](src/s_tir/meta_schedule/schedule/cuda/thread_bind.cc)
- [src/s_tir/schedule/analysis/analysis.cc](src/s_tir/schedule/analysis/analysis.cc)
- [src/s_tir/schedule/ir_comparator.cc](src/s_tir/schedule/ir_comparator.cc)
- [src/s_tir/schedule/primitive/for_kind.cc](src/s_tir/schedule/primitive/for_kind.cc)
- [src/s_tir/schedule/primitive/pad_einsum.cc](src/s_tir/schedule/primitive/pad_einsum.cc)
- [src/s_tir/schedule/utils.h](src/s_tir/schedule/utils.h)
- [src/s_tir/transform/annotate_irregular_loop.cc](src/s_tir/transform/annotate_irregular_loop.cc)
- [src/s_tir/transform/compact_tensor_region.cc](src/s_tir/transform/compact_tensor_region.cc)
- [src/s_tir/transform/default_gpu_schedule.cc](src/s_tir/transform/default_gpu_schedule.cc)
- [src/s_tir/transform/inject_permuted_layout.cc](src/s_tir/transform/inject_permuted_layout.cc)
- [src/s_tir/transform/inject_ptx_async_copy.cc](src/s_tir/transform/inject_ptx_async_copy.cc)
- [src/s_tir/transform/inject_software_pipeline.cc](src/s_tir/transform/inject_software_pipeline.cc)
- [src/s_tir/transform/inject_virtual_thread.cc](src/s_tir/transform/inject_virtual_thread.cc)
- [src/s_tir/transform/ir_utils.cc](src/s_tir/transform/ir_utils.cc)
- [src/s_tir/transform/ir_utils.h](src/s_tir/transform/ir_utils.h)
- [src/s_tir/transform/lift_thread_binding.cc](src/s_tir/transform/lift_thread_binding.cc)
- [src/s_tir/transform/loop_partition.cc](src/s_tir/transform/loop_partition.cc)
- [src/s_tir/transform/lower_cross_thread_reduction.cc](src/s_tir/transform/lower_cross_thread_reduction.cc)
- [src/s_tir/transform/lower_opaque_block.cc](src/s_tir/transform/lower_opaque_block.cc)
- [src/s_tir/transform/lower_vtcm_alloc.cc](src/s_tir/transform/lower_vtcm_alloc.cc)
- [src/s_tir/transform/memhammer_intermediate_stage.cc](src/s_tir/transform/memhammer_intermediate_stage.cc)
- [src/s_tir/transform/merge_shared_memory_allocations.cc](src/s_tir/transform/merge_shared_memory_allocations.cc)
- [src/s_tir/transform/replace_selected_expr.cc](src/s_tir/transform/replace_selected_expr.cc)
- [src/s_tir/transform/replace_selected_expr.h](src/s_tir/transform/replace_selected_expr.h)
- [src/s_tir/transform/rewrite_unsafe_select.cc](src/s_tir/transform/rewrite_unsafe_select.cc)
- [src/s_tir/transform/storage_access.cc](src/s_tir/transform/storage_access.cc)
- [src/s_tir/transform/tensorcore_infer_fragment.cc](src/s_tir/transform/tensorcore_infer_fragment.cc)
- [tests/python/s_tir/transform/test_s_tir_transform_default_gpu_schedule.py](tests/python/s_tir/transform/test_s_tir_transform_default_gpu_schedule.py)
- [tests/python/s_tir/transform/test_s_tir_transform_lower_opaque_block.py](tests/python/s_tir/transform/test_s_tir_transform_lower_opaque_block.py)

</details>



## Purpose and Scope

S-TIR transformations (`tvm.s_tir`) represent the automated compiler passes operating on Schedulable TensorIR. S-TIR bridges high-level block structures, loop schedules, and hardware-specific optimizations before lowering into target-agnostic or target-specific core TIR (`tvm.tirx`). 

This page documents key S-TIR transformation passes including opaque block lowering, loop partitioning, software pipelining, storage access analysis, shared memory merging, cross-thread reductions, and TensorCore rewrites.

---

## 1. Opaque Block Lowering (`lower_opaque_block`)

The `lower_opaque_block` pass removes `SBlock` and `SBlockRealize` scopes, converting schedulable blocks into standard variable bindings and statement sequences so that the TIR can no longer be scheduled interactively.

### Implementation and Data Flow

The pass is implemented via `OpaqueBlockLower`, which inherits from `StmtExprMutator`. It traverses `SBlockRealizeObj` nodes, checks that non-opaque blocks have already been flattened or converted, extracts tensor allocation annotations (`TensorAllocatedAddresses`), and inserts explicit allocation declarations using `alloc_tensor_op`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        OpaqueLowering["Opaque Block Lowering Pass"]
        BlockRemoval["Remove SBlock/SBlockRealize Scopes"]
        AllocInjection["Inject Tensor Allocations"]
    end
    
    subgraph "CodeEntitySpace"
        PassEntry["tvm::s_tir::transform::LowerOpaqueBlock"] --> MutatorClass["tvm::s_tir::OpaqueBlockLower"]
        MutatorClass --> RewriteMethod["tvm::s_tir::OpaqueBlockLower::Rewrite"]
        RewriteMethod --> MutateRealize["tvm::s_tir::OpaqueBlockLower::Mutate_(const SBlockRealizeObj*, InplaceMode)"]
        MutateRealize --> AllocOp["tvm::tirx::alloc_tensor_op"]
    end
    
    OpaqueLowering -.-> PassEntry
    BlockRemoval -.-> MutateRealize
    AllocInjection -.-> AllocOp
```

Sources: `[src/s_tir/transform/lower_opaque_block.cc:46-109]()`, `[tests/python/s_tir/transform/test_s_tir_transform_lower_opaque_block.py:27-36]()`

---

## 2. Loop Partitioning (`loop_partition`)

The `loop_partition` pass splits or partitions loops based on conditions and ranges proven by the symbolic analyzer (`sym::Analyzer`). It handles conditional boundaries, unroll hints, and constant loop splitting.

### Key Components

- **`LoopPartitionConfigObj`**: Configuration object defining rules for constant loop partitioning, unrolling extent-one loops, and handling partition hints.
- **`NormalizePartitionHints`**: Normalizes expression-valued partition hints before cloning or re-indexing loops.
- **`CandidateSelector`**: Scans the IR to select candidate loops whose ranges are non-constant or touched by scoped conditions.

Sources: `[src/s_tir/transform/loop_partition.cc:54-176]()`

---

## 3. Software Pipelining (`inject_software_pipeline`)

The software pipelining pass transforms annotated loops into pipelined versions that overlap execution between producer and consumer stages.

### Key Functions and Rewriters

- **`MakeSBlock`**: Infers access regions for block bodies during pipelining construction `[src/s_tir/transform/inject_software_pipeline.cc:78-93]()`.
- **`PipelineOpaqueAccessRewriter`**: Rewrites intrinsic operations such as `gpu_load_matrix_sync`, `gpu_store_matrix_sync`, and `gpu_mma_sync` to target multi-versioned tensor buffers created by the pipeline transformation `[src/s_tir/transform/inject_software_pipeline.cc:105-163]()`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SoftwarePipeline["Software Pipelining Pass"]
        AccessRegionInference["Infer Access Regions"]
        IntrinsicRewriting["Rewrite WMMA/MMA Intrinsics"]
    end
    
    subgraph "CodeEntitySpace"
        PipelinePass["tvm::s_tir::transform::InjectSoftwarePipeline"] --> MakeBlock["tvm::s_tir::software_pipeline::MakeSBlock"]
        MakeBlock --> AccessRewriter["tvm::s_tir::software_pipeline::PipelineOpaqueAccessRewriter"]
        AccessRewriter --> RewriteCall["tvm::s_tir::software_pipeline::PipelineOpaqueAccessRewriter::Rewrite(const Call&)"]
    end
    
    SoftwarePipeline -.-> PipelinePass
    AccessRegionInference -.-> MakeBlock
    IntrinsicRewriting -.-> AccessRewriter
```

Sources: `[src/s_tir/transform/inject_software_pipeline.cc:78-163]()`

---

## 4. Storage Access Analysis and Shared Memory Merging

Efficient memory management in GPU kernels requires analyzing access patterns and merging shared memory allocations to respect hardware limits (e.g., single dynamic/static shared memory allocation per kernel).

### Storage Access Analysis (`storage_access.cc`)
`StorageAccessVisitor` visits `TensorLoadObj`, `TensorStoreObj`, `EvaluateObj`, and `BindObj` nodes to build `AccessEntry` structures that track buffer scopes, threads, data types, and touched regions.

### Shared Memory Allocation Merging (`merge_shared_memory_allocations.cc`)
`AllocateCollector` traverses the IR subtree to locate all shared memory allocation statements (`alloc_tensor_op` with `shared` or `shared.dyn` memory scopes) and consolidates them into a single unified allocation.

Sources: `[src/s_tir/transform/storage_access.cc:66-160]()`, `[src/s_tir/transform/merge_shared_memory_allocations.cc:90-183]()`

---

## 5. Cross-Thread Reduction (`lower_cross_thread_reduction`)

Reductions distributed across GPU threads (`threadIdx.x/y/z`) require specialized handling to generate warp-level primitives, shared memory scratchpads, and synchronization barriers.

### Key Analytical Checks

- **`IsBoundToThreadIdx`**: Verifies whether a loop is bound to a thread index tag (`threadIdx.x/y/z`) `[src/s_tir/transform/lower_cross_thread_reduction.cc:71-77]()`.
- **`IsDominantBlock`**: Checks whether a block is the sole writer of its output and dominates all reader sites `[src/s_tir/transform/lower_cross_thread_reduction.cc:86-105]()`.
- **`IsReductionBlock`**: Validates block structures containing init statements, affine bindings, and valid iteration types `[src/s_tir/transform/lower_cross_thread_reduction.cc:118-141]()`.
- **`MakeScratchpads`**: Instantiates local scratchpad tensors in the `local` memory scope for intermediate thread results `[src/s_tir/transform/lower_cross_thread_reduction.cc:150-164]()`.

Sources: `[src/s_tir/transform/lower_cross_thread_reduction.cc:71-164]()`

---

## 6. TensorCore Rewrites and Fragment Inference (`tensorcore_infer_fragment`)

TensorCore transforms identify hardware-specific matrix multiply-accumulate intrinsics and infer layout metadata for tensor fragments.

### Key Classes

- **`FragmentGetter`**: Scans the IR to discover fragment initialization and synchronization intrinsics (`gpu_load_matrix_sync`, `gpu_store_matrix_sync`, `gpu_fill_fragment`), collecting shape `(m, n, k)` and layout properties into `FragmentInfo` structures `[src/s_tir/transform/tensorcore_infer_fragment.cc:58-143]()`.
- **`FragmentChecker`**: Validates matrix shapes against hardware constraints during `gpu_mma_sync` and `cuda.bmma_sync` evaluations `[src/s_tir/transform/tensorcore_infer_fragment.cc:152-164]()`.

Sources: `[src/s_tir/transform/tensorcore_infer_fragment.cc:58-164]()`

---

# Page: MetaSchedule and DLight Auto-Tuning

# MetaSchedule and DLight Auto-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tirx/api/cuda.rst](docs/tirx/api/cuda.rst)
- [include/tvm/relax/transform.h](include/tvm/relax/transform.h)
- [python/tvm/relax/transform/__init__.py](python/tvm/relax/transform/__init__.py)
- [python/tvm/relax/transform/fuse_transpose_matmul.py](python/tvm/relax/transform/fuse_transpose_matmul.py)
- [python/tvm/relax/transform/transform.py](python/tvm/relax/transform/transform.py)
- [python/tvm/s_tir/dlight/analysis/__init__.py](python/tvm/s_tir/dlight/analysis/__init__.py)
- [python/tvm/s_tir/dlight/analysis/common_analysis.py](python/tvm/s_tir/dlight/analysis/common_analysis.py)
- [python/tvm/s_tir/dlight/analysis/gemv.py](python/tvm/s_tir/dlight/analysis/gemv.py)
- [python/tvm/s_tir/dlight/gpu/gemv.py](python/tvm/s_tir/dlight/gpu/gemv.py)
- [python/tvm/s_tir/dlight/gpu/low_batch_gemv.py](python/tvm/s_tir/dlight/gpu/low_batch_gemv.py)
- [python/tvm/s_tir/dlight/gpu/matmul.py](python/tvm/s_tir/dlight/gpu/matmul.py)
- [src/relax/transform/eliminate_common_subexpr.cc](src/relax/transform/eliminate_common_subexpr.cc)
- [src/relax/transform/meta_schedule.cc](src/relax/transform/meta_schedule.cc)
- [src/s_tir/meta_schedule/schedule_rule/schedule_rule.cc](src/s_tir/meta_schedule/schedule_rule/schedule_rule.cc)
- [tests/python/relax/test_transform_cse.py](tests/python/relax/test_transform_cse.py)
- [tests/python/relax/test_transform_fuse_transpose_matmul.py](tests/python/relax/test_transform_fuse_transpose_matmul.py)
- [tests/python/relax/test_transform_meta_schedule_apply_database.py](tests/python/relax/test_transform_meta_schedule_apply_database.py)
- [tests/python/relax/test_transform_meta_schedule_tuning.py](tests/python/relax/test_transform_meta_schedule_tuning.py)
- [tests/python/s_tir/dlight/test_benchmark.py](tests/python/s_tir/dlight/test_benchmark.py)
- [tests/python/s_tir/dlight/test_gpu_gemv.py](tests/python/s_tir/dlight/test_gpu_gemv.py)
- [tests/python/s_tir/dlight/test_gpu_low_batch_gemv.py](tests/python/s_tir/dlight/test_gpu_low_batch_gemv.py)
- [tests/python/s_tir/dlight/test_gpu_matmul.py](tests/python/s_tir/dlight/test_gpu_matmul.py)
- [tests/python/s_tir/dlight/test_gpu_matmul_tensorize.py](tests/python/s_tir/dlight/test_gpu_matmul_tensorize.py)
- [tests/python/s_tir/meta_schedule/test_meta_schedule_postproc_verify_gpu_code.py](tests/python/s_tir/meta_schedule/test_meta_schedule_postproc_verify_gpu_code.py)
- [tests/python/s_tir/meta_schedule/test_meta_schedule_postproc_verify_vtcm_limit.py](tests/python/s_tir/meta_schedule/test_meta_schedule_postproc_verify_vtcm_limit.py)
- [tests/python/s_tir/meta_schedule/test_meta_schedule_trace_apply.py](tests/python/s_tir/meta_schedule/test_meta_schedule_trace_apply.py)
- [tests/python/s_tir/schedule/test_tir_schedule_analysis.py](tests/python/s_tir/schedule/test_tir_schedule_analysis.py)

</details>



This page documents TVM's auto-tuning infrastructure, focusing on the MetaSchedule search framework and the DLight default GPU scheduling rules. MetaSchedule provides an extensible search framework for optimizing TensorIR (TIR) blocks through trial tuning and trace application, while DLight offers lightweight, rule-based default scheduling rules for rapid deployment of common operators (such as GEMV, matmul, and low-batch GEMV) on GPUs.

---

## 1. MetaSchedule Architecture and Pipeline

MetaSchedule integrates into the Relax compilation pipeline by providing transformation passes that identify tunable TIR functions, run or query tuning records from a persistent database, and apply optimized traces back to the `IRModule`.

The `MetaScheduleTuner` C++ class orchestrates tuning tasks via global FFI entry points, while `MetaScheduleApplyDatabase` applies pre-tuned records during compilation [src/relax/transform/meta_schedule.cc:39-150]().

**MetaSchedule Compilation and Tuning Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "RelaxModule"["Relax IRModule"]
        "TuningPass"["MetaScheduleTuneIRMod Pass"]
        "Database"["JSON Database Storage"]
        "ApplyPass"["MetaScheduleApplyDatabase Pass"]
    end

    subgraph "CodeEntitySpace [src/relax/transform/meta_schedule.cc]"
        "TunerClass"["MetaScheduleTuner::TuneIRMod"]
        "ApplyFunc"["MetaScheduleApplyDatabase (Pass Function)"]
        "QueryFunc"["database->QueryTuningRecord"]
        "ApplyTrace"["trace->ApplyToSchedule / ScheduleUsingAnchorTrace"]
    end

    "RelaxModule" --> "TuningPass"
    "TuningPass" --> "TunerClass"
    "TunerClass" -->|"tvm.s_tir.meta_schedule.tune_relax"| "Database"
    "Database" --> "ApplyPass"
    "ApplyPass" --> "ApplyFunc"
    "ApplyFunc" --> "QueryFunc"
    "QueryFunc" --> "ApplyTrace"
    "ApplyTrace" --> "RelaxModule"
```
**Sources:** [src/relax/transform/meta_schedule.cc:39-150](), [python/tvm/relax/transform/__init__.py:61-63]()

---

## 2. Databases and Trace Application

When tuning records are absent or when compiling with pre-generated artifacts, `MetaScheduleApplyDatabase` initializes or loads a `JSONDatabase` using workload and tuning record paths [src/relax/transform/meta_schedule.cc:80-100]().

### Key Database Mechanics
* **Workload Matching:** The module equality checker `ModuleEquality::Create("ignore-tensor")` determines whether the query TIR module structurally matches the recorded workload `[src/relax/transform/meta_schedule.cc:103-114]().`
* **Trace Application:** If structural equality holds, the recorded trace is applied directly using `record->trace->ApplyToSchedule` [src/relax/transform/meta_schedule.cc:124-124](). Otherwise, `ScheduleUsingAnchorTrace` adapts the trace to the query module based on anchor blocks [src/relax/transform/meta_schedule.cc:118-122]().

**Database Query and Trace Application Pipeline**
```mermaid
graph LR
    subgraph "CodeEntitySpace [src/relax/transform/meta_schedule.cc]"
        "InitDB"["JSONDatabase::JSONDatabase"]
        "QueryRec"["database->QueryTuningRecord"]
        "CheckEq"["ModuleEquality::Create"]
        "ApplySch"["ScheduleUsingAnchorTrace"]
    end

    "InitDB" --> "QueryRec"
    "QueryRec" --> "CheckEq"
    "CheckEq" -->|"Mismatch"| "ApplySch"
    "CheckEq" -->|"Match"| "ApplySch"
```
**Sources:** [src/relax/transform/meta_schedule.cc:80-150]()

---

## 3. DLight Default GPU Schedule Rules

DLight provides fast, rule-based schedules for GPUs without requiring the overhead of active search trials. It analyzes tensor shapes, reduction axes, and data access patterns to construct optimized TensorIR schedules.

### 3.1 GEMV and Decode-GEMV Rules
The `GEMV` rule `[python/tvm/s_tir/dlight/gpu/gemv.py:40-90]()` matches operations characterized by matrix-vector or batched matrix-vector multiplication patterns. 

1. **Normalization:** `normalize(sch, block_info)` normalizes the block and classifies loops into spatial and reduction axes [python/tvm/s_tir/dlight/gpu/gemv.py:75-76]().
2. **Detection:** `is_gemv(sch, block_info)` verifies read/write footprints, reduction expressions, and point-access restrictions [python/tvm/s_tir/dlight/gpu/gemv.py:71-73]().
3. **Scheduling Strategy:** Depending on whether the reduction is inner or outer, `sch_inner_reduction` or `sch_outer_reduction` applies thread bindings (`blockIdx.x`, `threadIdx.x`), `rfactor`, `cache_read` into shared/local memory, and vectorization [python/tvm/s_tir/dlight/gpu/gemv.py:79-89]().

### 3.2 Low-Batch GEMV Rules
Specialized for low-batch GEMM and decode-GEMM workloads (common in LLM generation phases), `low_batch_gemv.py` detects pattern attributes where batch dimensions are small and reduction dimensions are large [python/tvm/s_tir/dlight/gpu/low_batch_gemv.py:18-42](). It detects reduction expressions of the form $Y = X[...] + Y$ and applies specialized padding and multi-level tiling [python/tvm/s_tir/dlight/gpu/low_batch_gemv.py:44-70]().

**DLight Rule Application Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "InputTIR"["Unscheduled TIR PrimFunc"]
        "DLightApply"["ApplyDefaultSchedule"]
    end

    subgraph "CodeEntitySpace [python/tvm/s_tir/dlight/gpu/]"
        "GEMVRule"["GEMV.apply"]
        "IsGEMV"["is_gemv"]
        "Normalize"["normalize"]
        "InnerRed"["sch_inner_reduction"]
        "OuterRed"["sch_outer_reduction"]
        "LowBatch"["low_batch_gemv.py"]
    end

    "InputTIR" --> "DLightApply"
    "DLightApply" --> "GEMVRule"
    "GEMVRule" --> "IsGEMV"
    "IsGEMV" -->|"Valid GEMV"| "Normalize"
    "Normalize" --> "InnerRed"
    "Normalize" --> "OuterRed"
    "GEMVRule" -->|"Low-Batch"| "LowBatch"
```
**Sources:** [python/tvm/s_tir/dlight/gpu/gemv.py:40-90](), [python/tvm/s_tir/dlight/gpu/low_batch_gemv.py:18-42]()

---

## 4. Summary of Key Classes and Functions

| Component | Type | Role & Description | File Path |
| :--- | :--- | :--- | :--- |
| `MetaScheduleTuner` | C++ Class | Encapsulates parameters and triggers IRModule or TIR function tuning. | `[src/relax/transform/meta_schedule.cc:39-78]()` |
| `MetaScheduleApplyDatabase` | Pass | Queries tuning database and applies recorded schedules to IRModule functions. | `[src/relax/transform/meta_schedule.cc:79-150]()` |
| `JSONDatabase` | Database | Persistent file-based store for workloads and tuning records (`database_*.json`). | `[src/relax/transform/meta_schedule.cc:93-99]()` |
| `GEMV` | Python Class | DLight schedule rule implementing inner/outer reduction optimizations for GEMV. | `[python/tvm/s_tir/dlight/gpu/gemv.py:40-90]()` |
| `is_gemv` | Python Function | Analyzes block iterators and tensor regions to detect GEMV-compatible structures. | `[python/tvm/s_tir/dlight/gpu/gemv.py:73-132]()` |
| `low_batch_gemv` | Python Module | Rule set optimized for decode-GEMM and low-batch matrix multiplications. | `[python/tvm/s_tir/dlight/gpu/low_batch_gemv.py:18-42]()` |

**Sources:** [src/relax/transform/meta_schedule.cc:39-150](), [python/tvm/s_tir/dlight/gpu/gemv.py:40-132](), [python/tvm/s_tir/dlight/gpu/low_batch_gemv.py:18-42]()

---

# Page: Automatic Differentiation and Training

# Automatic Differentiation and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/op/_op_gradient.py](python/tvm/relax/op/_op_gradient.py)
- [python/tvm/relax/op/grad/grad.py](python/tvm/relax/op/grad/grad.py)
- [python/tvm/relax/training/trainer.py](python/tvm/relax/training/trainer.py)
- [src/relax/op/tensor/grad.cc](src/relax/op/tensor/grad.cc)
- [src/relax/op/tensor/grad.h](src/relax/op/tensor/grad.h)
- [src/relax/transform/gradient.cc](src/relax/transform/gradient.cc)
- [tests/python/relax/test_op_grad.py](tests/python/relax/test_op_grad.py)
- [tests/python/relax/test_op_gradient_numeric.py](tests/python/relax/test_op_gradient_numeric.py)
- [tests/python/relax/test_training_optimizer_numeric.py](tests/python/relax/test_training_optimizer_numeric.py)
- [tests/python/relax/test_training_setup_trainer.py](tests/python/relax/test_training_setup_trainer.py)
- [tests/python/relax/test_training_trainer_numeric.py](tests/python/relax/test_training_trainer_numeric.py)
- [tests/python/relax/test_transform_gradient.py](tests/python/relax/test_transform_gradient.py)
- [tests/python/relax/test_transform_gradient_numeric.py](tests/python/relax/test_transform_gradient_numeric.py)
- [tests/python/relax/test_transform_gradient_te_register.py](tests/python/relax/test_transform_gradient_te_register.py)
- [tests/python/relax/test_transform_legalize_ops_grad.py](tests/python/relax/test_transform_legalize_ops_grad.py)

</details>



This document details TVM's reverse-mode automatic differentiation (AD) infrastructure within the Relax graph IR. It covers the `Gradient` transformation pass, the operator gradient registry, primitive gradient operators in the `relax.grad` namespace, training optimizers, and the `SetupTrainer` utility for end-to-end model training preparation.

---

## 1. The Relax Gradient Pass

The automatic differentiation engine in TVM Relax operates at the graph level via the `Gradient` pass (`tvm.relax.transform.Gradient`). Given an IRModule and a target function (typically computing a scalar loss), the pass performs reverse-mode automatic differentiation to construct an adjoint function that computes both the forward output and the gradients with respect to specified function parameters.

The core implementation resides in `[src/relax/transform/gradient.cc]().` Key components include:
- **`CheckpointCollector`**: Collects activation variables that need to be checkpointed by inspecting `relax.grad.start_checkpoint` and `relax.grad.end_checkpoint` annotations [src/relax/transform/gradient.cc:99-118](). It determines whether an intermediate value must be preserved or recomputed during the backward pass.
- **`CallTIRWithGradEliminator`**: Lowers `call_tir_with_grad` nodes back to standard `call_tir` nodes with registered custom backward TE functions during gradient lowering [src/relax/transform/gradient.cc:60-84]().

### Gradient Pass Architecture

The following diagram illustrates the transformation pipeline from a forward Relax IR function to the generated adjoint function.

```mermaid
graph TD
    A["Before: IRModule (Forward function)"] --> B["Gradient Pass: relax.transform.Gradient"]
    B --> C["CheckpointCollector: src/relax/transform/gradient.cc"]
    B --> D["CallTIRWithGradEliminator: src/relax/transform/gradient.cc"]
    C --> E["Adjoint IRModule (main + main_adjoint)"]
    D --> E
    E --> F["Expected: tests/python/relax/test_transform_gradient.py"]
```
*Sources: `src/relax/transform/gradient.cc:56-118`, `tests/python/relax/test_transform_gradient.py:31-64`*

---

## 2. Operator Gradient Registry and Grad Ops

Relax maintains a registry of backward gradient functions for high-level operators using the `@register_gradient` decorator (`[python/tvm/relax/op/_op_gradient.py:30]().`)

When differentiating an operator call, the registry maps the forward operator (e.g., `relax.add`, `relax.multiply`, `relax.matmul`) to its corresponding gradient builder function. These builders emit backward operations and use helper utilities like `_fit_shape` (`[python/tvm/relax/op/_op_gradient.py:89-114]()`) to handle broadcasting and reduction sums.

### The `relax.grad` Operator Namespace

Primitive operators specific to gradient computation and gradient checkpointing are defined under the `relax.grad` namespace (`[python/tvm/relax/op/grad/grad.py]().`) C++ bindings and type inference rules are implemented in `[src/relax/op/tensor/grad.cc]()` and declared in `[src/relax/op/tensor/grad.h]()`.

Key operators in this namespace include:
- `relax.grad.no_grad`: Dummy operator marking tensors that do not require gradient propagation (`[python/tvm/relax/op/grad/grad.py:33-46]()`, `[src/relax/op/tensor/grad.cc:37-65]()`).
- `relax.grad.start_checkpoint` / `relax.grad.end_checkpoint`: Delimiters for activation checkpointing, avoiding storage of intermediate tensors by forcing recomputation during backward evaluation (`[python/tvm/relax/op/grad/grad.py:49-109]()`, `[src/relax/op/tensor/grad.cc:67-117]()`).
- Backward operators such as `nll_loss_backward` and `max_pool2d_backward` (`[python/tvm/relax/op/grad/grad.py:112-200]()`, `[src/relax/op/tensor/grad.cc:119-183]()`).
- Custom Tensor Expression (TE) gradient registration via `register_te_gradient` and `call_tir_with_grad` (`[tests/python/relax/test_transform_gradient_te_register.py:38-63]()`).

### Operator Gradient Mapping

```mermaid
graph TD
    A["Forward Op: relax.add"] -->|registry lookup| B["add_grad: python/tvm/relax/op/_op_gradient.py"]
    B --> C["Adjoint Expressions"]
    C --> D["_fit_shape: python/tvm/relax/op/_op_gradient.py"]
    
    E["Checkpoint Op: relax.grad.start_checkpoint"] --> F["src/relax/op/tensor/grad.cc"]
    F --> G["InferTypeStartCheckpoint"]
    
    H["Loss Backward: relax.grad.nll_loss_backward"] --> I["python/tvm/relax/op/grad/grad.py"]
    I --> J["Legalization: tests/python/relax/test_transform_legalize_ops_grad.py"]
```
*Sources: `python/tvm/relax/op/_op_gradient.py:128-146`, `src/relax/op/tensor/grad.cc:37-117`, `python/tvm/relax/op/grad/grad.py:33-145`, `tests/python/relax/test_transform_legalize_ops_grad.py:28-89`*

---

## 3. Training Optimizers

TVM Relax provides built-in parameter optimization algorithms located in the training optimizer module (`tvm.relax.training.optimizer`). Tested numerically in `[tests/python/relax/test_training_optimizer_numeric.py]()`, these optimizers take model parameters, computed gradients, and optimizer states, producing updated parameters and new states.

Supported optimizers include:
- **`SGD`**: Stochastic Gradient Descent with optional weight decay (`[tests/python/relax/test_training_optimizer_numeric.py:93-106]()`).
- **`MomentumSGD`**: SGD with momentum, dampening, weight decay, and Nesterov acceleration (`[tests/python/relax/test_training_optimizer_numeric.py:118-141]()`).
- **`Adam`**: Adaptive Moment Estimation implementing bias-corrected first and second moment updates (`[tests/python/relax/test_training_optimizer_numeric.py:152-182]()`).

*Sources: `tests/python/relax/test_training_optimizer_numeric.py:29-182`*

---

## 4. Trainer and SetupTrainer Utilities

The `SetupTrainer` utility (`tvm.relax.training.SetupTrainer`) coordinates loss functions, gradient computation, and parameter optimization into a unified training workflow (`[tests/python/relax/test_training_setup_trainer.py:24-25]().`)

Given a backbone model module, a loss function (such as `MSELoss`), and an optimizer (such as `SGD`), `SetupTrainer` automatically generates:
1. The forward backbone function (`backbone`).
2. The loss computation wrapper (`backbone_loss`).
3. The gradient/adjoint function (`backbone_loss_adjoint`).
4. The parameter update optimizer function (`optimizer`).

### SetupTrainer Data Flow

```mermaid
graph TD
    A["Backbone Model: IRModule"] --> B["SetupTrainer: tvm.relax.training.SetupTrainer"]
    C["Loss Function: MSELoss"] --> B
    D["Optimizer: SGD"] --> B
    B --> E["backbone: Forward IR"]
    B --> F["backbone_loss: Loss IR"]
    B --> G["backbone_loss_adjoint: Gradient IR"]
    B --> H["optimizer: Parameter Update IR"]
    E --> I["Expected Module: tests/python/relax/test_training_setup_trainer.py"]
    F --> I
    G --> I
    H --> I
```
*Sources: `tests/python/relax/test_training_setup_trainer.py:24-100`*

---

# Page: Code Generation and Backends

# Code Generation and Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/relax/transform/decompose_ops.cc](src/relax/transform/decompose_ops.cc)
- [src/relax/transform/run_codegen.cc](src/relax/transform/run_codegen.cc)
- [tests/python/relax/test_transform_codegen_pass.py](tests/python/relax/test_transform_codegen_pass.py)
- [tests/python/relax/test_transform_decompose_ops.py](tests/python/relax/test_transform_decompose_ops.py)

</details>



This page provides an overview of TVM's code generation systems, compilation backends, and external library integrations. The code generation infrastructure translates high-level Relax expressions and optimized TensorIR (S-TIR) programs into executable VM bytecode, target-specific machine code, or source representations for hardware accelerators, CPUs, and web environments.

For deeper technical details, refer to the child pages linked throughout this document.

## VM Codegen and Shape Lowering

The Virtual Machine (VM) code generation path bridges high-level Relax programs with runtime execution by lowering dynamic shapes, lowering tensor metadata, and emitting VM bytecode instructions. Passes like `VMShapeLower` and functions handling `ComputePrimValue` transform symbolic expressions into concrete runtime operations, packaging them into an executable format handled by `codegen_vm`.

For details, see [VM Codegen and Shape Lowering](#6.1).

```mermaid
graph TB
    RelaxModule["Relax IRModule"]
    VMShapeLower["VMShapeLower<br/>src/relax/transform/vm_shape_lower.cc"]
    ComputePrimValue["ComputePrimValue<br/>src/relax/transform/compute_prim_value.cc"]
    CodegenVM["CodeGenVM<br/>src/relax/backend/vm/codegen_vm.cc"]
    VMExecutable["VM Executable<br/>Bytecode & Constants"]

    RelaxModule --> VMShapeLower
    VMShapeLower --> ComputePrimValue
    ComputePrimValue --> CodegenVM
    CodegenVM --> VMExecutable
```
Sources: [src/relax/transform/run_codegen.cc:44-109]()

## BYOC Framework

The Bring-Your-Own-Codegen (BYOC) framework allows entire subgraphs or composite operations to be offloaded to external hardware vendor compilers and specialized runtimes. Using `RunCodegen`, composite function annotations, and decomposition passes like `DecomposeOps`, the compiler identifies patterned blocks, routes them to external codegen plugins, and replaces them with packed function invocation nodes.

For details, see [BYOC Framework](#6.2).

```mermaid
graph TB
    AnnotatedModule["IRModule with annotated functions<br/>src/relax/transform/run_codegen.cc"]
    DecomposeOps["DecomposeOps<br/>src/relax/transform/decompose_ops.cc"]
    RunCodegen["RunCodegenPass<br/>CodeGenRunner"]
    ExternalModule["External Runtime Module<br/>& CallDPSPacked"]

    AnnotatedModule --> DecomposeOps
    DecomposeOps --> RunCodegen
    RunCodegen --> ExternalModule
```
Sources: [src/relax/transform/run_codegen.cc:44-169](), [src/relax/transform/decompose_ops.cc:58-83]()

## CUTLASS Integration

TVM integrates with NVIDIA CUTLASS to provide highly optimized, template-instantiated kernels for operations such as GEMM, convolutions, and multi-head attention. The partitioner (`partition_for_cutlass`) analyzes operator graphs, matches compatible patterns, and invokes CUTLASS profiling and code generation pipelines to emit high-performance CUDA extensions.

For details, see [CUTLASS Integration](#6.3).

Sources: [tests/python/relax/test_transform_codegen_pass.py:1-63]()

## Vendor Library Backends

Beyond native code generation, TVM interfaces with prominent vendor acceleration libraries including cuBLAS, cuDNN, TensorRT, oneDNN (DNNL), CLML, vLLM, and FlashInfer. These integrations are wired through CMake contribution modules and runtime registration layers that allow smooth fallback between TVM-compiled kernels and highly tuned vendor primitives.

For details, see [Vendor Library Backends](#6.4).

Sources: [tests/python/relax/test_transform_codegen_pass.py:41-51]()

## Backend Dispatch and GPU Generic Kernels

For operations whose optimal implementation depends heavily on runtime tensor dimensions or target features, TVM utilizes runtime backend dispatch mechanisms such as `DispatchSortScan` and `DispatchSampling`. These routines select appropriate GPU generic kernel variants—such as custom cumulative sum or sampling implementations—ensuring high performance across diverse hardware configurations.

For details, see [Backend Dispatch and GPU Generic Kernels](#6.5).

Sources: [tests/python/relax/test_transform_codegen_pass.py:89-130]()

## WebGPU and WebAssembly Codegen

To support browser-based and edge deployments, TVM includes code generators and build toolchains targeting WebAssembly via `emcc` and WebGPU via specialized shader translation passes. The web build pipeline packages compiled shaders and runtime components into artifacts compatible with JavaScript and TypeScript execution environments.

For details, see [WebGPU and WebAssembly Codegen](#6.6).

Sources: [tests/python/relax/test_transform_codegen_pass.py:71-87]()

---

# Page: VM Codegen and Shape Lowering

# VM Codegen and Scale Lowering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/relax/backend/vm/codegen_vm.cc](src/relax/backend/vm/codegen_vm.cc)
- [src/relax/backend/vm/vm_shape_lower.cc](src/relax/backend/vm/vm_shape_lower.cc)
- [src/relax/distributed/transform/lower_global_view_to_local_view.cc](src/relax/distributed/transform/lower_global_view_to_local_view.cc)
- [src/relax/transform/compute_prim_value.cc](src/relax/transform/compute_prim_value.cc)
- [src/relax/transform/split_call_tir_by_pattern.cc](src/relax/transform/split_call_tir_by_pattern.cc)
- [src/relax/transform/split_layout_rewrite_preproc.cc](src/relax/transform/split_layout_rewrite_preproc.cc)
- [tests/python/relax/test_backend_transform_shape_lower.py](tests/python/relax/test_backend_transform_shape_lower.py)
- [tests/python/relax/test_transform.py](tests/python/relax/test_transform.py)
- [tests/python/relax/test_transform_compute_prim_value.py](tests/python/relax/test_transform_compute_prim_value.py)
- [tests/python/relax/test_transform_split_layout_rewrite_preproc.py](tests/python/relax/test_transform_split_layout_rewrite_preproc.py)
- [tests/python/relax/test_vm_alloc_storage_with_scope.py](tests/python/relax/test_vm_alloc_storage_with_scope.py)
- [tests/python/relax/test_vm_build.py](tests/python/relax/test_vm_build.py)
- [tests/python/relax/test_vm_codegen_only.py](tests/python/relax/test_vm_codegen_only.py)
- [tests/python/relax/test_vm_cuda_graph.py](tests/python/relax/test_vm_cuda_graph.py)
- [tests/python/relax/test_vm_execbuilder.py](tests/python/relax/test_vm_execbuilder.py)

</details>



## Purpose and Scope

This document details the compilation and lowering pipeline that transforms high-level Apache TVM Relax programs into executable Virtual Machine (VM) bytecode. Specifically, it covers the implementation and data flow of `VMShapeLower` [src/relax/backend/vm/vm_shape_lower.cc:1-22](), `ComputePrimValue` [src/relax/transform/compute_prim_value.cc:1-163](), `codegen_vm` [src/relax/backend/vm/codegen_vm.cc:1-71](), and the underlying executable builder interfaces (`ExecBuilder`) [tests/python/relax/test_vm_execbuilder.py:31-36]().

---

## 1. Shape Lowering and Primitive Value Extraction

Before bytecode generation, symbolic shapes and high-level tensor/shape expressions must be lowered into explicit VM-compatible runtime checks and heap allocations. This phase is handled by two main transformation passes: `ComputePrimValue` and `VMShapeLower`.

### `ComputePrimValue` Pass

The `ComputePrimValue` pass identifies symbolic primitive expressions (`PrimExpr`) or tensor loads that cannot be handled natively by Relax operations and lifts them into host-callable TIR functions (`tirx::Function`). 

- **Key Class**: `PrimExprComputeInjector` (`src/relax/transform/compute_prim_value.cc:49`) inherits from `ExprMutator`.
- **Behavior**: It intercepts operators like `TensorLoadObj`, arithmetic ops (`AddObj`, `MulObj`, etc.), and casts, wrapping them into standalone host TIR functions (`compute_symbolic_expr`) and emitting `relax.call_pure_packed` or `relax.call_tir_packed` bridges [src/relax/transform/compute_prim_value.cc:56-134]().

### `VMShapeLower` Pass

The `VMShapeLower` pass lowers function-boundary type checks, dynamic shape match casts, and symbolic shape computations into explicit bytecode-supported builtins (`vm.builtin.check_shape_info`, `vm.builtin.match_shape`, and `vm.builtin.alloc_shape_heap`) [src/relax/backend/vm/vm_shape_lower.cc:20-22]().

- **Analysis**: Uses `PrimExprSlotCollector` to analyze shape usage, track live variables, and allocate heap slots for symbolic variables (`src/relax/backend/vm/vm_shape_lower.cc:100-189`).
- **Match Shapes**: Emits match shape verification codes (`MatchShapeCode`) such as `ASSERT_EQUAL_TO_IMM` or `STORE_TO_HEAP` [tests/python/relax/test_backend_transform_shape_lower.py:32-177]().

```mermaid
graph TD
    A["RelaxIRModule"] --> B["ComputePrimValue"]
    B --> C["LiftedPrimExprTIR"]
    C --> D["VMShapeLower"]
    D --> E["LoweredModuleWithBuiltins"]

    sub:Sources_1["Sources: src/relax/transform/compute_prim_value.cc:140-163, src/relax/backend/vm/vm_shape_lower.cc:1-22"]
```
Sources: [src/relax/transform/compute_prim_value.cc:140-163](), [src/relax/backend/vm/vm_shape_lower.cc:1-22]()

---

## 2. VM Codegen Infrastructure (`codegen_vm`)

The `codegen_vm` backend converts a lowered Relax `IRModule` into VM bytecode via `CodeGenVM`, which traverses expressions and emits instructions into an `ExecBuilder` [src/relax/backend/vm/codegen_vm.cc:51-71]().

### Key Classes and Methods

- **`CodeGenVM`**: Subclass of `ExprFunctor<Instruction::Arg(const Expr&)>` [src/relax/backend/vm/codegen_vm.cc:54]().
- **`CodeGenVM::Run`**: Iterates over all global functions in the `IRModule`, compiling `FunctionObj` definitions and stripping them from the IR module while retaining TIR primitives [src/relax/backend/vm/codegen_vm.cc:59-71]().
- **`CodeGenVM::Codegen(const Function& func)`**: Emits function headers, parameter registers (`NewRegister()`), visits the function body, and emits a final return instruction (`builder_->EmitRet`) [src/relax/backend/vm/codegen_vm.cc:87-111]().
- **`CodeGenVM::VisitExpr_(const SeqExprObj* op)`**: Iterates through blocks and bindings, allocating register bindings and handling copy semantics (`vm.builtin.copy`) [src/relax/backend/vm/codegen_vm.cc:113-136]().
- **`CodeGenVM::VisitExpr_(const CallObj* call_node)`**: Translates specialized low-level calls (`alloc_storage`, `alloc_tensor`, `call_tir_packed`, and builtins) into corresponding VM instructions [src/relax/backend/vm/codegen_vm.cc:138-176]().

```mermaid
graph TD
    subgraph CodeEntitySpace
        VMRun["CodeGenVM::Run"]
        CodegenFunc["CodeGenVM::Codegen"]
        VisitSeq["CodeGenVM::VisitExpr_(const SeqExprObj*)"]
        VisitCall["CodeGenVM::VisitExpr_(const CallObj*)"]
        ExecBuilder["relax::ExecBuilder"]
    end

    VMRun -->|IterateIRModule| CodegenFunc
    CodegenFunc -->|EmitFunction| ExecBuilder
    CodegenFunc -->|VisitBody| VisitSeq
    VisitSeq -->|VisitBindings| VisitCall
    VisitCall -->|EmitInstructions| ExecBuilder

    sub:Sources_2["Sources: src/relax/backend/vm/codegen_vm.cc:51-176"]
```
Sources: [src/relax/backend/vm/codegen_vm.cc:51-176]()

---

## 3. Executable Building Path from Relax to VM Bytecode

The full compilation pathway from high-level Relax operators down to a serialized, executable binary involves python-facing bindings and low-level bytecode linkage (`relax.build`) [tests/python/relax/test_vm_codegen_only.py:38-41]().

### Compilation Pipeline Steps

1. **Model Import & Legalization**: High-level frontend models are parsed into Relax and legalized via `LegalizeOps` [tests/python/relax/test_vm_build.py:103-108]().
2. **Shape Lowering & Rewriting**: `CallTIRRewrite` and `VMShapeLower` transform high-level `call_tir` and symbolic shapes into explicit allocation and match shape calls [tests/python/relax/test_backend_transform_shape_lower.py:75](), [tests/python/relax/test_transform.py:176]().
3. **VM Codegen (`_vmcodegen`)**: The `_vmcodegen` internal API invokes `CodeGenVM` to emit bytecode instructions and register usage into an `ExecBuilder` instance [tests/python/relax/test_vm_codegen_only.py:39-40]().
4. **Linking (`_vmlink`)**: Combines the emitted bytecode with remaining compiled TIR kernel libraries (produced via LLVM, CUDA, etc.) to construct a `tvm.runtime.vm.Executable` [tests/python/relax/test_vm_codegen_only.py:41]().
5. **Runtime Execution**: The executable is loaded into `tvm.relax.VirtualMachine` for execution [tests/python/relax/test_vm_codegen_only.py:57-58]().

```mermaid
sequenceDiagram
    participant Python as "relax.build"
    participant Codegen as "CodeGenVM"
    participant Builder as "ExecBuilder"
    participant Linker as "_vmlink"
    participant VM as "VirtualMachine"

    Python->>Codegen: Run(builder, mod)
    Codegen->>Builder: EmitFunction() & EmitCall()
    Builder-->>Codegen: Executable Bytecode
    Codegen->>Linker: (builder, target, tir_mod)
    Linker-->>Python: tvm.runtime.vm.Executable
    Python->>VM: VirtualMachine(ex, device)
    VM-->>Python: Execution Ready

    sub:Sources_3["Sources: tests/python/relax/test_vm_codegen_only.py:38-41, src/relax/backend/vm/codegen_vm.cc:51-71"]
```
Sources: [tests/python/relax/test_vm_codegen_only.py:38-41](), [src/relax/backend/vm/codegen_vm.cc:51-71]()

---

## 4. Summary of VM Instruction Handling

The following table summarizes key Relax operations and their corresponding VM lowering mechanisms:

| Relax Construct | Lowered Form / Builtin | Codegen Handler |
| :--- | :--- | :--- |
| `R.match_cast` / Shape constraint | `vm.builtin.match_shape` | `CodeGenVM` / `VMShapeLower` [src/relax/backend/vm/vm_shape_lower.cc:53-66]() |
| `R.vm.alloc_storage` | `vm.builtin.alloc_storage` | `EmitAllocStorage` [src/relax/backend/vm/codegen_vm.cc:162-163]() |
| `R.vm.alloc_tensor` | `vm.builtin.alloc_tensor` | `EmitAllocTensor` [src/relax/backend/vm/codegen_vm.cc:164-165]() |
| `R.call_tir` | `relax.call_tir_packed` + TIR kernel | `CodeGenVM` (Calls packed TIR function) [src/relax/backend/vm/codegen_vm.cc:166-168]() |
| Symbolic `PrimExpr` | `relax.call_pure_packed` (`compute_symbolic_expr`) | `PrimExprComputeInjector` [src/relax/transform/compute_prim_value.cc:110-134]() |

Sources: [src/relax/backend/vm/vm_shape_lower.cc:53-66](), [src/relax/backend/vm/codegen_vm.cc:162-168](), [src/relax/transform/compute_prim_value.cc:110-134]()

---

# Page: BYOC Framework

# BYOC Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how_to/tutorials/bring_your_own_codegen.py](docs/how_to/tutorials/bring_your_own_codegen.py)
- [docs/install/docker.rst](docs/install/docker.rst)
- [docs/install/index.rst](docs/install/index.rst)
- [docs/install/pypi.rst](docs/install/pypi.rst)
- [docs/tirx/install.rst](docs/tirx/install.rst)
- [python/tvm/relax/backend/contrib/example_npu/README.md](python/tvm/relax/backend/contrib/example_npu/README.md)
- [src/relax/transform/decompose_ops.cc](src/relax/transform/decompose_ops.cc)
- [src/relax/transform/run_codegen.cc](src/relax/transform/run_codegen.cc)
- [src/runtime/extra/contrib/example_npu/example_npu_runtime.cc](src/runtime/extra/contrib/example_npu/example_npu_runtime.cc)
- [tests/python/relax/test_transform_codegen_pass.py](tests/python/relax/test_transform_codegen_pass.py)
- [tests/python/relax/test_transform_decompose_ops.py](tests/python/relax/test_transform_decompose_ops.py)

</details>



## Purpose and Scope

The **Bring Your Own Codegen (BYOC)** framework in TVM allows the compilation and execution of specific subgraphs on external hardware accelerators, vendor libraries, or custom authoring targets. TVM acts as a high-level orchestrator, partitioning a computational graph so that subgraphs matching registered patterns are offloaded to custom codegen backends (such as **NVIDIA TensorRT** or the educational **Example NPU**), while TVM compiles the remainder of the graph using standard Relax/TIR pipelines [docs/how_to/tutorials/bring_your_own_codegen.py:24-32](). 

This page details the core components of the BYOC pipeline, including `RunCodegen`, composite function annotation, operator decomposition via `DecomposeOps`, and the general Bring-Your-Own-Codegen workflow anchored by the `example_npu` integration.

Sources: [docs/how_to/tutorials/bring_your_own_codegen.py:24-32]()

---

## BYOC Workflow and Architecture

The BYOC pipeline in Relax consists of four primary stages: pattern registration, graph partitioning, external code generation, and runtime execution [docs/how_to/tutorials/bring_your_own_codegen.py:56-64]().

### 1. Pattern Registration
Backends register their capabilities using the Relax Dataflow Pattern Language (DPL). These patterns describe sequences of Relax operations (e.g., `conv2d + relu`) that the backend can handle as a single unit [python/tvm/relax/backend/contrib/example_npu/README.md:35-40]().

### 2. Graph Partitioning and Merging
*   **`FuseOpsByPattern`**: Groups matched ops into composite functions based on registered patterns [tests/python/relax/test_transform_codegen_pass.py:156-161]().
*   **`MergeCompositeFunctions`**: Consolidates adjacent composite functions bound for the same backend into a single external call to minimize overhead [docs/how_to/tutorials/bring_your_own_codegen.py:128-140]().

### 3. External Codegen
The `RunCodegen` pass (`src/relax/transform/run_codegen.cc`) identifies functions marked with the `tvm::relax::attr::kCodegen` attribute, invokes the corresponding backend serializer, and replaces the Relax function body with a `runtime::Module` containing backend-specific artifacts [src/relax/transform/run_codegen.cc:68-85]().

### 4. Runtime Execution
At runtime, the TVM Virtual Machine (VM) encounters the external function and dispatches execution to the backend's runtime module (e.g., `TensorRTRuntimeModule` or `ExampleNPUJSONRuntime`) [docs/how_to/tutorials/bring_your_own_codegen.py:91-93]().

### Diagram: Relax BYOC Pipeline (Natural Language to Code Entities)

```mermaid
graph TD
    subgraph "Relax IR Space"
        M1["IRModule (Standard Relax Ops)"]
        M2["IRModule (Composite Functions)"]
        M3["IRModule (Extern Calls)"]
    end

    subgraph "Transformation Passes"
        P1["relax.transform.FuseOpsByPattern"]
        P2["relax.transform.MergeCompositeFunctions"]
        P3["relax.transform.RunCodegen"]
    end

    subgraph "Backend Codegen Entities"
        C1["TensorRTJSONSerializer"]
        C2["InvokeCodegen (src/relax/transform/run_codegen.cc)"]
    end

    M1 --> P1
    P1 --> M2
    M2 --> P2
    P2 --> P3
    P3 -- "Codegen: 'tensorrt'" --> C1
    P3 -- "Codegen: 'example_npu'" --> C2
    
    C1 --> R1["JSON Runtime Module"]
    C2 --> R2["ExampleNPUJSONRuntimeCreate"]
```
Sources: [docs/how_to/tutorials/bring_your_own_codegen.py:56-64](), [src/relax/transform/run_codegen.cc:44-85]()

---

## Composite Function Annotation and DecomposeOps

### Composite Function Annotation
When partitioning a graph, `FuseOpsByPattern` and `MergeCompositeFunctions` wrap subgraphs into `Function` objects annotated with string attributes like `Codegen` (`tvm::relax::attr::kCodegen`) and `GlobalSymbol` [src/relax/transform/run_codegen.cc:66-70](). 

The `CodeGenRunner` class (implemented in `src/relax/transform/run_codegen.cc`) visits each function in the module, detects functions possessing the `kCodegen` attribute, invokes backend code generation via `InvokeCodegen`, and rewrites regular calls to these composite functions into `relax.call_dps_packed` invocations targeting the generated external symbols [src/relax/transform/run_codegen.cc:44-145]().

### Operator Decomposition (`DecomposeOps`)
Before partitioning or compiling for specialized hardware, high-level composite or complex operators may need to be decomposed into simpler primitive Relax operations. The `DecomposeOps` passes (such as `DecomposeOpsForInference` or training decompositions in `src/relax/transform/decompose_ops.cc`) break down layers like `batch_norm` and `layer_norm` into explicit elementwise operations (`add`, `subtract`, `multiply`, `sqrt`, `mean`, `variance`) and tensor manipulations (`expand_dims`) [src/relax/transform/decompose_ops.cc:58-145]().

Sources: [src/relax/transform/run_codegen.cc:44-145](), [src/relax/transform/decompose_ops.cc:58-145]()

---

## Example NPU Integration

The "Example NPU" serves as an educational template and testing stub for hardware vendors integrating custom accelerators into TVM [python/tvm/relax/backend/contrib/example_npu/README.md:18-40](). It demonstrates memory hierarchy management, automatic tiling, quantization, and operator fusion without requiring physical hardware [python/tvm/relax/backend/contrib/example_npu/README.md:30-40]().

### Architectural Components
1.  **Pattern Definitions**: Registered via `get_patterns_with_prefix("example_npu")` in `python/tvm/relax/backend/contrib/example_npu/` [docs/how_to/tutorials/bring_your_own_codegen.py:145-146]().
2.  **C++ Codegen**: Lowers partitioned subgraphs into JSON representations.
3.  **JSON Runtime**: Implemented in `src/runtime/extra/contrib/example_npu/example_npu_runtime.cc`, modeling multi-level memory tiers (`MemoryTier`), power modes (`PowerMode`), execution engines (`ExecutionEngine`), and tiling algorithms (`NPUTilingEngine`) [src/runtime/extra/contrib/example_npu/example_npu_runtime.cc:60-204]().

### Diagram: BYOC Backend Code Structure (Natural Language to Code Entities)

```mermaid
classDiagram
    class CodeGenRunner {
        <<src/relax/transform/run_codegen.cc>>
        +Run()
        +VisitExpr_(CallObj*)
        +VisitExpr_(FunctionObj*)
    }
    class NPUTilingEngine {
        <<src/runtime/extra/contrib/example_npu/example_npu_runtime.cc>>
        +CalculateTiling()
    }
    class NPUMemoryManager {
        <<src/runtime/extra/contrib/example_npu/example_npu_runtime.cc>>
        +AllocateMemory()
        +GetMemoryAccessCost()
    }
    class JSONRuntime {
        <<src/runtime/extra/json/json_runtime.h>>
        +Init()
        +Run()
    }

    CodeGenRunner --> CodeGenRunner : "Invokes InvokeCodegen"
    NPUMemoryManager <-- NPUTilingEngine : "Uses memory bounds"
    JSONRuntime <|-- ExampleNPUJSONRuntime : "Specialized by NPU"
```
Sources: [src/relax/transform/run_codegen.cc:44-85](), [src/runtime/extra/contrib/example_npu/example_npu_runtime.cc:60-204]()

---

# Page: CUTLASS Integration

# CUTLASS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/modules/contrib/CUTLASS.cmake](cmake/modules/contrib/CUTLASS.cmake)
- [python/tvm/contrib/cutlass/attention_operation.py](python/tvm/contrib/cutlass/attention_operation.py)
- [python/tvm/contrib/cutlass/build.py](python/tvm/contrib/cutlass/build.py)
- [python/tvm/contrib/cutlass/conv2d_operation.py](python/tvm/contrib/cutlass/conv2d_operation.py)
- [python/tvm/contrib/cutlass/conv2d_profiler.py](python/tvm/contrib/cutlass/conv2d_profiler.py)
- [python/tvm/contrib/cutlass/gemm_operation.py](python/tvm/contrib/cutlass/gemm_operation.py)
- [python/tvm/contrib/cutlass/gen_conv2d.py](python/tvm/contrib/cutlass/gen_conv2d.py)
- [python/tvm/contrib/cutlass/gen_gemm.py](python/tvm/contrib/cutlass/gen_gemm.py)
- [python/tvm/contrib/cutlass/gen_tensor_op.py](python/tvm/contrib/cutlass/gen_tensor_op.py)
- [python/tvm/contrib/cutlass/layer_norm_operation.py](python/tvm/contrib/cutlass/layer_norm_operation.py)
- [python/tvm/contrib/cutlass/library.py](python/tvm/contrib/cutlass/library.py)
- [python/tvm/contrib/cutlass/rms_norm_operation.py](python/tvm/contrib/cutlass/rms_norm_operation.py)
- [python/tvm/relax/backend/patterns.py](python/tvm/relax/backend/patterns.py)
- [src/relax/op/nn/attention.cc](src/relax/op/nn/attention.cc)
- [src/relax/op/nn/attention.h](src/relax/op/nn/attention.h)
- [tests/python/relax/test_codegen_cutlass.py](tests/python/relax/test_codegen_cutlass.py)

</details>



## Purpose and Scope

The CUTLASS Integration provides a backend for offloading matrix multiplication (GEMM), convolution (Conv2D), attention, and normalization operations to NVIDIA's CUTLASS library for optimized execution on NVIDIA GPUs. This integration enables TVM to leverage CUTLASS's highly optimized tensor core kernels for deep learning workloads.

For general information about code generation backends, see [Code Generation and Backends](#6). For target configuration, see [VM Codegen and Shape Lowering](#6.1).

Sources: [python/tvm/contrib/cutlass/build.py:19-48]()

## Architecture Overview

The CUTLASS integration operates as a specialized code generation backend within TVM's compilation pipeline. It identifies suitable operation patterns in Relax IR, partitions them into composite functions, profiles CUTLASS kernel candidates, and generates C++ host code that dispatches to the selected CUTLASS kernels.

### Integration in Compilation Pipeline

```mermaid
graph TB
    RelaxIR["relax.IRModule"]
    Partitioning["partition_for_cutlass()"]
    Annotation["RunCodegen transform"]
    Profiling["Kernel Profiling<br/>CutlassGemmProfiler<br/>CutlassConv2DProfiler"]
    Codegen["RunCodegen transform"]
    Template["instantiate_template()"]
    Compilation["NVCC Compilation"]
    Runtime["relax.VirtualMachine"]
    
    RelaxIR --> Partitioning
    Partitioning --> Annotation
    Annotation --> Profiling
    Profiling --> Codegen
    Codegen --> Template
    Template --> Compilation
    Compilation --> Runtime
```

**Integration Flow**

Sources: [python/tvm/contrib/cutlass/build.py:19-138](), [tests/python/relax/test_codegen_cutlass.py:122-132]()

## Supported Operations

The CUTLASS integration supports the following operation categories, each with specific fusion patterns and epilogue options:

| Operation | Epilogue Options | Residual Support | Pattern Function |
|-----------|------------------|------------------|------------------|
| GEMM/MatMul | bias, relu, gelu, silu | add, multiply | `make_matmul_pattern` |
| Conv2D | bias, relu, gelu, silu, sigmoid, hardswish | add, multiply | `make_conv2d_pattern` |
| Attention | bias, causal mask, variable length | No | `make_attention_pattern` |
| Layer Norm | - | No | `make_layer_norm_pattern` |
| RMS Norm | - | No | `make_rms_norm_pattern` |

### Operation Pattern Definitions

```mermaid
graph LR
    subgraph "MatMul Pattern [make_matmul_pattern]"
        MM_LHS["lhs"]
        MM_RHS["rhs"]
        MM_OP["relax.matmul"]
        MM_BIAS["relax.add (bias)"]
        MM_ACT["activation (relu/silu/etc)"]
        MM_RES["residual block"]
        
        MM_LHS --> MM_OP
        MM_RHS --> MM_OP
        MM_OP --> MM_BIAS
        MM_BIAS --> MM_ACT
        MM_ACT --> MM_RES
    end
    
    subgraph "Conv2D Pattern [make_conv2d_pattern]"
        C_DATA["data"]
        C_WEIGHT["weight"]
        C_OP["relax.nn.conv2d"]
        C_BIAS["relax.add (bias)"]
        C_ACT["activation"]
        C_RES["residual block"]
        
        C_DATA --> C_OP
        C_WEIGHT --> C_OP
        C_OP --> C_BIAS
        C_BIAS --> C_ACT
        C_ACT --> C_RES
    end
    
    subgraph "Attention Pattern [attention]"
        A_Q["query"]
        A_K["key"]
        A_V["value"]
        A_B["bias"]
        A_OP["relax.nn.attention"]
        
        A_Q --> A_OP
        A_K --> A_OP
        A_V --> A_OP
        A_B --> A_OP
    end
```

**Supported Pattern Types**

Sources: [python/tvm/relax/backend/patterns.py:140-217](), [src/relax/op/nn/attention.cc:33-48]()

## Pattern Matching and Partitioning

The partitioning process uses dataflow pattern matching to identify operations that can be offloaded to CUTLASS. The `partition_for_cutlass` function orchestrates this process.

### Partition Flow

```mermaid
graph TB
    Input["relax.IRModule"]
    Patterns["Pattern Registration<br/>make_matmul_pattern()<br/>make_conv2d_pattern()"]
    Match["FuseOpsByPattern"]
    Check["is_shape_valid_for_cutlass_matmul()"]
    Composite["'Composite' Attribute"]
    Annotate["'Codegen' Attribute"]
    Output["Partitioned IRModule"]
    
    Input --> Patterns
    Patterns --> Match
    Match --> Check
    Check --> Composite
    Composite --> Annotate
    Annotate --> Output
```

**Partitioning Process**

The partitioning identifies fusible patterns and creates composite functions with appropriate attributes. Each pattern has an associated partition check function to validate shape and dtype constraints.

Sources: [python/tvm/contrib/cutlass/build.py:33-34](), [python/tvm/relax/backend/patterns.py:56-92]()

### Key Pattern Functions

The pattern matching system uses the following core functions from `tvm.relax.backend.patterns`:

- **`make_matmul_pattern(with_bias, activation, transposed_rhs)`**: Creates patterns for matrix multiplication with optional bias addition, activation, and transposed right-hand side [python/tvm/relax/backend/patterns.py:176-217]().
- **`make_conv2d_pattern(with_bias, activation)`**: Creates patterns for 2D convolution with optional bias and activation [python/tvm/relax/backend/patterns.py:140-174]().
- **`make_residual_block_pattern(node_output, binary_op, activation)`**: Creates patterns for residual connections with binary operations (add/multiply) and activation [python/tvm/relax/backend/patterns.py:94-138]().

Sources: [python/tvm/relax/backend/patterns.py:94-217]()

## Kernel Selection and Profiling

After partitioning, the CUTLASS integration profiles candidate kernels to select the optimal implementation for each operation. This process uses architecture-specific kernel generators and a profiling engine.

### Profiler Architecture

```mermaid
graph TB
    subgraph "Profiler Entities"
        GemmProf["CutlassGemmProfiler"]
        Conv2DProf["CutlassConv2DProfiler"]
        Engine["ProfilerEngine"]
    end
    
    subgraph "Kernel Generation Logic"
        GenFunc["GENERATOR_FUNC_TABLE"]
        EnumerateGemm["enumerate_gemm_operators()"]
        EnumerateConv["enumerate_conv2d_operators()"]
        TileDesc["TileDescription"]
    end
    
    GemmProf --> GenFunc
    Conv2DProf --> GenFunc
    GenFunc --> EnumerateGemm
    GenFunc --> EnumerateConv
    EnumerateGemm --> TileDesc
    EnumerateConv --> TileDesc
    TileDesc --> Engine
```

**Kernel Selection Workflow**

Sources: [python/tvm/contrib/cutlass/gen_gemm.py:112-172](), [python/tvm/contrib/cutlass/gen_conv2d.py:115-181](), [python/tvm/contrib/cutlass/gen_tensor_op.py:66-84]()

### Kernel Configuration

The profiler generates kernels based on several configuration parameters:

| Parameter | Description | Values |
|-----------|-------------|--------|
| `sm` | Compute capability | 75 (Turing), 80 (Ampere), 90 (Hopper) |
| `tile_description` | Threadblock/warp/instruction shapes | Architecture-specific [python/tvm/contrib/cutlass/gen_tensor_op.py:106-123]() |
| `alignment` | Memory alignment requirement | 1, 2, 4, 8, 16 (element count) |
| `use_3xtf32` | Use 3xTF32 for FP32 accumulation | true/false |
| `split_k_slices` | Split-K parallelism factor | [1, 2, 4, ...] |

Sources: [python/tvm/contrib/cutlass/build.py:61-94](), [python/tvm/contrib/cutlass/gen_tensor_op.py:128-195]()

### Shape Validation

For GEMM operations, shape validation is performed via helpers such as `is_shape_valid_for_cutlass_matmul` to verify that input shapes are compatible with CUTLASS's stride-based batch matmul and dense implementations.

Sources: [python/tvm/contrib/cutlass/build.py:33-33]()

## Code Generation

Once kernels are selected and functions are annotated, the code generation process instantiates CUTLASS C++ templates with the chosen kernel configurations.

### Code Generation Components

```mermaid
graph TB
    subgraph "Annotation Logic"
        HandleConv["handle_conv2d()"]
        HandleMatmul["handle_dense() / handle_batch_matmul()"]
        HandleAttn["instantiate_attention_template()"]
    end
    
    subgraph "Instantiation Templates"
        GemmTmpl["EmitGemmInstance"]
        Conv2dTmpl["EmitConv2dInstance"]
        AttnTmpl["attention_operation.py"]
    end
    
    HandleConv --> Conv2dTmpl
    HandleMatmul --> GemmTmpl
    HandleAttn --> AttnTmpl
```

**Code Generation Pipeline**

Sources: [python/tvm/contrib/cutlass/build.py:141-220](), [python/tvm/contrib/cutlass/gen_gemm.py:103-109](), [python/tvm/contrib/cutlass/gen_conv2d.py:105-112]()

### Template System

The template instantiation process uses Python string substitution to fill in kernel-specific parameters.

**Key Template Functions:**
- **`instantiate_gemm_template`**: Generates host code for GEMM operations with support for batching, bias, and residual connections [python/tvm/contrib/cutlass/gemm_operation.py:149-188]().
- **`instantiate_conv2d_template`**: Generates host code for Conv2D operations with epilogue fusion [python/tvm/contrib/cutlass/conv2d_operation.py:138-191]().
- **`instantiate_attention_template`**: Generates host code for fused multi-head attention using CUTLASS's attention kernels [python/tvm/contrib/cutlass/attention_operation.py:24-171]().
- **`instantiate_flash_attention_template`**: Generates host code for flash attention implementation [python/tvm/contrib/cutlass/attention_operation.py:173-192]().

Sources: [python/tvm/contrib/cutlass/attention_operation.py:24-192](), [python/tvm/contrib/cutlass/gemm_operation.py:149-188]()

### Epilogue Fusion

The CUTLASS integration supports various epilogue operations fused into the kernel, managed via epilogue functors mapped from high-level operators.

Sources: [python/tvm/contrib/cutlass/library.py:167-187](), [python/tvm/contrib/cutlass/gemm_operation.py:34-46]()

## Compilation and Runtime Integration

### Module Compilation

The compiled C++ code is built via CMake modules using NVCC and target compiler flags configured through `_get_cutlass_compile_options`.

Sources: [python/tvm/contrib/cutlass/build.py:61-94](), [cmake/modules/contrib/CUTLASS.cmake:18-85]()

### Runtime Execution

At runtime, compiled CUTLASS modules are loaded and executed through TVM's Virtual Machine via standard device execution paths.

Sources: [tests/python/relax/test_codegen_cutlass.py:97-120]()

## Attention Kernel Support

The CUTLASS integration provides specialized support for fused multi-head attention (FMHA) operations.

### Attention Variants

- **Standard Attention**: Mapped via `relax.nn.attention` [src/relax/op/nn/attention.cc:33-48]().
- **Variable Length Attention**: Mapped via `relax.nn.attention_var_len` [src/relax/op/nn/attention.cc:50-61]().

Sources: [src/relax/op/nn/attention.cc:33-61]()

## Performance Considerations

### Kernel Caching

Both gemm and conv2d profilers utilize memoization or local persistent caching to avoid redundant profiling across compilation sessions.

Sources: [python/tvm/contrib/cutlass/build.py:34-34]()

---

# Page: Vendor Library Backends

# Vendor Library Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/modules/contrib/BLAS.cmake](cmake/modules/contrib/BLAS.cmake)
- [cmake/modules/contrib/CoreML.cmake](cmake/modules/contrib/CoreML.cmake)
- [cmake/modules/contrib/DNNL.cmake](cmake/modules/contrib/DNNL.cmake)
- [cmake/modules/contrib/ExampleNPU.cmake](cmake/modules/contrib/ExampleNPU.cmake)
- [cmake/modules/contrib/NNAPI.cmake](cmake/modules/contrib/NNAPI.cmake)
- [cmake/modules/contrib/Random.cmake](cmake/modules/contrib/Random.cmake)
- [cmake/modules/contrib/Sort.cmake](cmake/modules/contrib/Sort.cmake)
- [cmake/modules/contrib/TensorRT.cmake](cmake/modules/contrib/TensorRT.cmake)
- [docs/how_to/tutorials/optimize_llm.py](docs/how_to/tutorials/optimize_llm.py)
- [licenses/LICENSE.vllm.txt](licenses/LICENSE.vllm.txt)
- [python/tvm/relax/backend/contrib/tensorrt.py](python/tvm/relax/backend/contrib/tensorrt.py)
- [python/tvm/relax/backend/cuda/cudnn.py](python/tvm/relax/backend/cuda/cudnn.py)
- [python/tvm/relax/backend/cuda/cutlass.py](python/tvm/relax/backend/cuda/cutlass.py)
- [python/tvm/relax/backend/cuda/flashinfer.py](python/tvm/relax/backend/cuda/flashinfer.py)
- [python/tvm/relax/backend/metal/__init__.py](python/tvm/relax/backend/metal/__init__.py)
- [python/tvm/relax/backend/rocm/__init__.py](python/tvm/relax/backend/rocm/__init__.py)
- [python/tvm/relax/testing/attention.py](python/tvm/relax/testing/attention.py)
- [python/tvm/relax/testing/matmul.py](python/tvm/relax/testing/matmul.py)
- [src/relax/backend/contrib/cublas/codegen.cc](src/relax/backend/contrib/cublas/codegen.cc)
- [src/relax/backend/contrib/dnnl/codegen.cc](src/relax/backend/contrib/dnnl/codegen.cc)
- [src/relax/backend/contrib/tensorrt/codegen.cc](src/relax/backend/contrib/tensorrt/codegen.cc)
- [src/relax/backend/contrib/utils.h](src/relax/backend/contrib/utils.h)
- [src/relax/transform/allocate_workspace.cc](src/relax/transform/allocate_workspace.cc)
- [src/runtime/extra/contrib/clml/clml_runtime.cc](src/runtime/extra/contrib/clml/clml_runtime.cc)
- [src/runtime/extra/contrib/cudnn/cudnn_json_runtime.cc](src/runtime/extra/contrib/cudnn/cudnn_json_runtime.cc)
- [src/runtime/extra/contrib/json/json_node.h](src/runtime/extra/contrib/json/json_node.h)
- [src/runtime/extra/contrib/tensorrt/tensorrt_builder.cc](src/runtime/extra/contrib/tensorrt/tensorrt_builder.cc)
- [src/runtime/extra/contrib/tensorrt/tensorrt_builder.h](src/runtime/extra/contrib/tensorrt/tensorrt_builder.h)
- [src/runtime/extra/contrib/tensorrt/tensorrt_calibrator.h](src/runtime/extra/contrib/tensorrt/tensorrt_calibrator.h)
- [src/runtime/extra/contrib/tensorrt/tensorrt_logger.h](src/runtime/extra/contrib/tensorrt/tensorrt_logger.h)
- [src/runtime/extra/contrib/tensorrt/tensorrt_ops.cc](src/runtime/extra/contrib/tensorrt/tensorrt_ops.cc)
- [src/runtime/extra/contrib/tensorrt/tensorrt_ops.h](src/runtime/extra/contrib/tensorrt/tensorrt_ops.h)
- [src/runtime/extra/contrib/tensorrt/tensorrt_runtime.cc](src/runtime/extra/contrib/tensorrt/tensorrt_runtime.cc)
- [src/runtime/extra/contrib/tensorrt/tensorrt_utils.h](src/runtime/extra/contrib/tensorrt/tensorrt_utils.h)
- [src/runtime/vm/attn_backend.cc](src/runtime/vm/attn_backend.cc)
- [src/runtime/vm/attn_backend.h](src/runtime/vm/attn_backend.h)
- [src/runtime/vm/cuda/cuda_graph_builtin.cc](src/runtime/vm/cuda/cuda_graph_builtin.cc)
- [tests/python/relax/nvshmem/test_runtime_builtin_kv_cache_transfer.py](tests/python/relax/nvshmem/test_runtime_builtin_kv_cache_transfer.py)
- [tests/python/relax/test_backend_tensorrt.py](tests/python/relax/test_backend_tensorrt.py)
- [tests/python/relax/test_codegen_cublas.py](tests/python/relax/test_codegen_cublas.py)
- [tests/python/relax/test_codegen_cudnn.py](tests/python/relax/test_codegen_cudnn.py)
- [tests/python/relax/test_codegen_dnnl.py](tests/python/relax/test_codegen_dnnl.py)
- [tests/python/relax/test_codegen_tensorrt.py](tests/python/relax/test_codegen_tensorrt.py)
- [tests/python/relax/test_contrib_vllm.py](tests/python/relax/test_contrib_vllm.py)
- [tests/python/relax/test_group_gemm_flashinfer.py](tests/python/relax/test_group_gemm_flashinfer.py)
- [tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_flashinfer.py](tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_flashinfer.py)
- [tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_mla_flashinfer.py](tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_mla_flashinfer.py)
- [tests/python/relax/test_runtime_sampling_flashinfer.py](tests/python/relax/test_runtime_sampling_flashinfer.py)
- [tests/python/relax/test_tensorrt_engine_serialization.py](tests/python/relax/test_tensorrt_engine_serialization.py)
- [tests/python/relax/test_transform_allocate_workspace.py](tests/python/relax/test_transform_allocate_workspace.py)

</details>



This document covers TVM's integrations with vendor-supplied high-performance operator libraries and acceleration runtimes, including cuBLAS, cuDNN, TensorRT, oneDNN (DNNL), CLML, vLLM, and FlashInfer. It details how Relax subgraphs are partitioned, serialized, or JIT-compiled to invoke vendor kernels, alongside their corresponding build-time CMake configuration modules.

---

## 1. NVIDIA cuBLAS and cuDNN Backends

The cuBLAS and cuDNN integrations allow TVM to offload matrix multiplications, convolutions, normalizations, and fused activation/residual patterns to NVIDIA's native libraries.

### Partitioning and Code Generation
The Python frontends for cuBLAS and cuDNN provide partitioning functions—such as `partition_for_cublas` [tests/python/relax/test_codegen_cublas.py:32-32]() and `partition_for_cudnn` [tests/python/relax/test_codegen_cudnn.py:32-32]—that inspect the Relax IR graph. They match specific operator sequences (e.g., `matmul` followed by `dequantize` or elementwise scaling, or `conv2d` combined with bias, activation, and residual additions) and wrap them into composite functions marked for external codegen [tests/python/relax/test_codegen_cublas.py:81-86](), [tests/python/relax/test_codegen_cudnn.py:108-111]().

During compilation, PassContext flags such as `relax.backend.use_cuda_graph` can be enabled to capture execution sequences into CUDA graphs for lower kernel launch overhead [tests/python/relax/test_codegen_cublas.py:54-60](), [tests/python/relax/test_codegen_cudnn.py:114-120]().

```mermaid
graph TD
    A["RelaxIRModule"] --> B["partition_for_cublas_or_cudnn"]
    B --> C["FuseOpsByPattern"]
    C --> D["RunCodegen"]
    D --> E["CUDAExecutable"]

    subsources ["Sources: tests/python/relax/test_codegen_cublas.py:81-86, tests/python/relax/test_codegen_cudnn.py:108-111"]
    style subsources fill:none,stroke:none
```
Sources: [tests/python/relax/test_codegen_cublas.py:81-86](), [tests/python/relax/test_codegen_cudnn.py:108-111]()

---

## 2. NVIDIA TensorRT Integration and JSON Runtime

TensorRT integration enables end-to-end or subgraph offloading to NVIDIA TensorRT via a JSON-based serializer and runtime graph executor.

### Compiler Configuration and Serialization
The TensorRT backend defines `TensorRTCompilerConfigObj` in C++ [src/relax/backend/contrib/tensorrt/codegen.cc:58-90](), which manages compilation options:
- `tensorrt_version`: Target TensorRT version tuple `(major, minor, patch)` [src/relax/backend/contrib/tensorrt/codegen.cc:59-72]().
- `use_implicit_batch`: Controls legacy implicit batch mode (deprecated in TensorRT 10) [src/relax/backend/contrib/tensorrt/codegen.cc:60-75]().
- `max_workspace_size`: Maximum workspace memory allocated for TensorRT engines [src/relax/backend/contrib/tensorrt/codegen.cc:61-77]().
- `build_at_compile_time`: Determines whether TensorRT engines are built and embedded directly during code generation [src/relax/backend/contrib/tensorrt/codegen.cc:65-86]().

The serializer traverses composite function bodies using `CollectFromCompositeFunctionBody`, extracting operator attributes, non-tensor scalar arguments, shape expressions, and reduction axes into JSON graph nodes [src/relax/backend/contrib/tensorrt/codegen.cc:114-160]().

### CMake Build Module
The CMake module `cmake/modules/contrib/TensorRT.cmake` supports decoupled codegen and runtime builds [cmake/modules/contrib/TensorRT.cmake:18-21](). It defines `TVM_USE_TENSORRT_CODEGEN` and `TVM_USE_TENSORRT_RUNTIME` [cmake/modules/contrib/TensorRT.cmake:24-40](). When TensorRT is enabled, `tvm_tensorrt_objs` is linked into `tvm_runtime_extra`, defining `TVM_GRAPH_EXECUTOR_TENSORRT` and linking against `nvinfer` [cmake/modules/contrib/TensorRT.cmake:40-64]().

```mermaid
graph TD
    A["TensorRTCompilerConfigObj"] --> B["CollectFromCompositeFunctionBody"]
    B --> C["JSONSerializer"]
    C --> D["tensorrt_runtime.cc"]
    D --> E["NvInferEngineExecution"]

    subsources ["Sources: src/relax/backend/contrib/tensorrt/codegen.cc:58-90, cmake/modules/contrib/TensorRT.cmake:40-64"]
    style subsources fill:none,stroke:none
```
Sources: [src/relax/backend/contrib/tensorrt/codegen.cc:58-90](), [cmake/modules/contrib/TensorRT.cmake:40-64]()

---

## 3. oneDNN (DNNL) Backend and JSON/C-Source Infrastructure

The oneDNN integration provides optimized CPU primitives for Intel architectures.

### CMake Build Options
The CMake module `cmake/modules/contrib/DNNL.cmake` supports multiple configuration modes via `TVM_USE_DNNL`:
- `ON` / `JSON`: Builds with the JSON graph runtime (`dnnl_json_runtime.cc`), compiling object files into `tvm_dnnl_objs` and linking `dnnl` [cmake/modules/contrib/DNNL.cmake:38-52]().
- `C_SRC`: Compiles direct C-source bindings (`dnnl.cc`, `dnnl_utils.cc`, `dnnl_blas.cc`) [cmake/modules/contrib/DNNL.cmake:53-62]().
- Directory path: Locates custom header and library paths under the specified root directory [cmake/modules/contrib/DNNL.cmake:18-37]().

Sources: [cmake/modules/contrib/DNNL.cmake:1-67]()

---

## 4. OpenCL Machine Learning (CLML) Backend

The CLML (OpenCL Machine Learning) integration provides acceleration for mobile and edge GPUs supporting the Arm/Qualcomm CLML extensions. It integrates via runtime extra contrib modules (`src/runtime/extra/contrib/clml/clml_runtime.cc`) to dispatch graph subgraphs to the CLML runtime.

Sources: [src/runtime/extra/contrib/clml/clml_runtime.cc:1-1]()

---

## 5. vLLM and FlashInfer Integrations for Large Language Models

TVM provides high-performance custom integrations for Large Language Model (LLM) serving workloads through vLLM runtime hooks and FlashInfer attention kernels.

### FlashInfer JIT Compilation Pipeline
The FlashInfer integration (`python/tvm/relax/backend/cuda/flashinfer.py`) generates customized JIT prefill and decode modules [python/tvm/relax/backend/cuda/flashinfer.py:60-153](). 
- `gen_flashinfer_prefill_module`: Constructs customized batch prefill modules with support for different query/key/value datatypes, head dimensions, and inline rotary positional embedding (`enable_inline_rope`) [python/tvm/relax/backend/cuda/flashinfer.py:60-152]().
- `gen_flashinfer_decode_module`: Generates batch decode execution modules [python/tvm/relax/backend/cuda/flashinfer.py:155-186]().
- Symbol renaming utilities (`_rename_exported_func_names`) adjust exported FFI function symbols to avoid naming collisions across multiple compiled variants [python/tvm/relax/backend/cuda/flashinfer.py:29-51]().

### Zero-Copy Tensor Re-basing in VM Attention Backends
FlashInfer kernels require contiguous memory and do not honor DLPack `byte_offset` fields. The runtime helpers defined in `src/runtime/vm/attn_backend.h` handle this by re-basing index and cache tensors zero-copy:
- `ZeroByteOffsetView`: Re-bases tensors with non-zero offsets into new views with `byte_offset == 0` [src/runtime/vm/attn_backend.h:63-90]().
- `PagedKVCacheView`: Builds strided zero-copy views selecting key or value components from combined paged KV tensors of shape `(num_pages, 2, num_heads, page_size, head_dim)` [src/runtime/vm/attn_backend.h:100-131]().
- `SliceLastDimView`: Extracts sub-slices along the last dimension (e.g., separating query components like `q_nope` and `q_pe`) [src/runtime/vm/attn_backend.h:143-174]().

```mermaid
graph TD
    A["gen_flashinfer_prefill_module"] --> B["_rename_exported_func_names"]
    B --> C["flashinfer_prefill_mod"]
    C --> D["ZeroByteOffsetView"]
    D --> E["PagedKVCacheView"]
    E --> F["fattention_prefill_run"]

    subsources ["Sources: python/tvm/relax/backend/cuda/flashinfer.py:60-152, src/runtime/vm/attn_backend.h:63-131"]
    style subsources fill:none,stroke:none
```
Sources: [python/tvm/relax/backend/cuda/flashinfer.py:60-152](), [src/runtime/vm/attn_backend.h:63-131](), [tests/python/relax/test_runtime_builtin_paged_attention_kv_cache_flashinfer.py:113-136]()

---

## 6. Vendor Library CMake Contrib Modules Summary

The following table summarizes the CMake modules corresponding to each vendor library integration:

| Vendor / Library | CMake Module Path | Key Build Options / Flags |
| :--- | :--- | :--- |
| **TensorRT** | `cmake/modules/contrib/TensorRT.cmake` | `TVM_USE_TENSORRT_CODEGEN`, `TVM_USE_TENSORRT_RUNTIME` |
| **oneDNN (DNNL)** | `cmake/modules/contrib/DNNL.cmake` | `TVM_USE_DNNL` (`ON`, `JSON`, `C_SRC`, path) |
| **BLAS / MKL** | `cmake/modules/contrib/BLAS.cmake` | `TVM_USE_BLAS`, `TVM_USE_MKL` |
| **CoreML** | `cmake/modules/contrib/CoreML.cmake` | `TVM_USE_COREML` |
| **Random & Sort** | `cmake/modules/contrib/Random.cmake` / `Sort.cmake` | Runtime contributions |

Sources: [cmake/modules/contrib/TensorRT.cmake:1-64](), [cmake/modules/contrib/DNNL.cmake:1-67](), [cmake/modules/contrib/BLAS.cmake:1-72]()

---

# Page: Backend Dispatch and GPU Generic Kernels

# Backend Dispatch and GPU Generic Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/backend/dispatch_sampling.py](python/tvm/relax/backend/dispatch_sampling.py)
- [python/tvm/relax/backend/dispatch_sort_scan.py](python/tvm/relax/backend/dispatch_sort_scan.py)
- [python/tvm/relax/backend/gpu_generic/__init__.py](python/tvm/relax/backend/gpu_generic/__init__.py)
- [python/tvm/relax/backend/gpu_generic/cumsum.py](python/tvm/relax/backend/gpu_generic/cumsum.py)
- [python/tvm/relax/backend/gpu_generic/sampling.py](python/tvm/relax/backend/gpu_generic/sampling.py)
- [tests/python/relax/test_backend_dispatch_sampling.py](tests/python/relax/test_backend_dispatch_sampling.py)
- [tests/python/relax/test_backend_dispatch_sort_scan.py](tests/python/relax/test_backend_dispatch_sort_scan.py)

</details>



## Purpose and Scope

This page documents the backend dispatch mechanism and GPU generic kernel implementations in TVM's Relax framework. Specifically, it covers the `DispatchSortScan` (`[python/tvm/relax/backend/dispatch_sort_scan.py:37-164]()`) and `DispatchSampling` (`[python/tvm/relax/backend/dispatch_sampling.py:30-79]()`) compiler passes, which inspect high-level operations (`relax.sort`, `relax.argsort`, `relax.topk`, `relax.cumsum`, `relax.cumprod`, `relax.bucketize`, and `relax.multinomial_from_uniform`) and route them to target-specific TOPI operators, external vendor libraries (such as NVIDIA Thrust), or custom high-performance S-TIR GPU generic kernels (`[python/tvm/relax/backend/gpu_generic/cumsum.py:41-155]()`, `[python/tvm/relax/backend/gpu_generic/sampling.py:34-129]()`).

---

## 1. Backend Dispatch Architecture

TVM's backend dispatch layer sits between high-level Relax graph transformations and hardware-specific code generation. When lowering operations that require sophisticated parallel reduction, scanning, or sorting algorithms (which do not map cleanly to simple elementwise/broadcast templates), the compiler invokes graph-level mutators built on top of `BackendDispatcher` (`[python/tvm/relax/backend/dispatch_sort_scan.py:37()](python/tvm/relax/backend/dispatch_sort_scan.py)`, `[python/tvm/relax/backend/dispatch_sampling.py:30()](python/tvm/relax/backend/dispatch_sampling.py)`).

```mermaid
graph TD
    A["Relax IRModule (Before Dispatch)"] --> B["DispatchSortScan Pass"]
    A --> C["DispatchSampling Pass"]
    B --> D["SortScanDispatcher visit_call_"]
    C --> E["SamplingDispatcher visit_call_s"]
    D --> F{Is GPU Target?}
    E --> G{Is GPU Target?}
    F -- Yes --> H["Thrust / topi.gpu / gpu_2d_continuous_cumsum"]
    F -- No --> I["TOPI CPU Implementations"]
    G -- Yes --> J["gpu_multinomial_from_uniform"]
    G -- No --> K["cumsum + generic_get_sample_index"]
    H --> L["Optimized IRModule"]
    I --> L
    J --> L
    K --> L

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `[python/tvm/relax/backend/dispatch_sort_scan.py:37-164](), [python/tvm/relax/backend/dispatch_sampling.py:30-79]()`*

---

## 2. Sort and Scan Operators Dispatch (`DispatchSortScan`)

The `DispatchSortScan` pass handles operators like sorting, argsorting, top-k selection, and cumulative sums/products (`[python/tvm/relax/backend/dispatch_sort_scan.py:37-164]()`). It inspects the target capabilities (e.g., whether NVIDIA Thrust is available via `can_use_thrust`) and rewrites high-level Relax calls into `call_te` expressions pointing to TOPI or GPU-specific tensor expressions.

### Key Operations Handled
* **`relax.bucketize`**: Lowers to `topi.searchsorted` on CPU or `topi.gpu.searchsorted` on GPU (`[python/tvm/relax/backend/dispatch_sort_scan.py:82-92]()`).
* **`relax.sort` / `relax.argsort`**: Checks for Thrust support (`can_use_thrust`), falling back to `topi.gpu.sort` / `topi.gpu.argsort` or generic TOPI implementations (`[python/tvm/relax/backend/dispatch_sort_scan.py:93-123]()`). Workspace allocations are explicitly handled when using Thrust.
* **`relax.topk`**: Dispatches to `topi.gpu.topk_thrust`, `topi.gpu.topk`, or standard `topi.topk` (`[python/tvm/relax/backend/dispatch_sort_scan.py:124-144]()`).
* **`relax.cumsum` / `relax.cumprod`**: Evaluates axis dimensions and device types. Continuous 2D/3D GPU scans are dispatched to specialized GPU generic kernels when conditions permit (`[python/tvm/relax/backend/dispatch_sort_scan.py:145-164]()`).

```mermaid
graph TD
    Sub["visit_call_ (relax.sort)"] --> CheckThrust{"can_use_thrust(tgt)"}
    CheckThrust -- Yes --> UseThrust["topi.gpu.sort_thrust + allocate_workspace"]
    CheckThrust -- No --> CheckGPU{"is_gpu_target(tgt)"}
    CheckGPU -- Yes --> UseGPUSort["topi.gpu.sort"]
    CheckGPU -- No --> UseCPUSort["topi.sort"]
    UseThrust --> Emit["builder_.call_te"]
    UseGPUSort --> Emit
    UseCPUSort --> Emit

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `[python/tvm/relax/backend/dispatch_sort_scan.py:78-123]()`*

---

## 3. Sampling Operators Dispatch (`DispatchSampling`)

The `DispatchSampling` module pass handles multinomial and probabilistic sampling operators, specifically `relax.multinomial_from_uniform` (`[python/tvm/relax/backend/dispatch_sampling.py:30-93]()`).

### Implementation Strategy
1. **GPU Targets**: When targeting a GPU device, `SamplingDispatcher` invokes `gpu_multinomial_from_uniform` from `python/tvm/relax/backend/gpu_generic/sampling.py` (`[python/tvm/relax/backend/gpu_generic/sampling.py:34-43]()`), generating an integrated parallel sampling kernel bound to CUDA/GPU block and thread indices (`[python/tvm/relax/backend/dispatch_sampling.py:56-67]()`).
2. **CPU / Generic Targets**: On non-GPU targets, it decomposes the sampling operation into an explicit `relax.op.cumsum` on the probability tensor, followed by a `call_tir` invoking `generic_get_sample_index` (`[python/tvm/relax/backend/dispatch_sampling.py:68-78]()`).

*Sources: `[python/tvm/relax/backend/dispatch_sampling.py:30-93]()`*

---

## 4. GPU Generic Kernels (`gpu_generic`)

TVM provides a collection of parameterized GPU generic kernels written using S-TIR (`tvm.s_tir`) and TVMScript (`tvm_tirx.script`). These kernels provide optimized implementations without requiring auto-tuning frameworks for standard primitives.

### Continuous Cumulative Sum (`gpu_2d_continuous_cumsum`)
Located in `[python/tvm/relax/backend/gpu_generic/cumsum.py:41-155]()`, `gpu_2d_continuous_cumsum` implements a parallel scan across the innermost axis (axis -1) of a 2D tensor.

* **Thread Hierarchy**: Configured via `ty_len` (`threadIdx.y`), `tx_len` (`threadIdx.x`), and `thread_elem` elements processed per thread (`[python/tvm/relax/backend/gpu_generic/cumsum.py:41-83]()`).
* **Scan Phases**:
  1. **Thread-local inclusive scan**: Sequential accumulation within registers (`[python/tvm/relax/backend/gpu_generic/cumsum.py:127-129]()`).
  2. **Warp-level scan**: Bit-shift tree reduction across threads in a warp using shared memory (`[python/tvm/relax/backend/gpu_generic/cumsum.py:133-140]()`).
  3. **Block-level scan**: Inter-warp accumulation across `threadIdx.y` (`[python/tvm/relax/backend/gpu_generic/cumsum.py:141-146]()`).

```mermaid
graph TD
    Start["gpu_2d_continuous_cumsum"] --> Load["Load elements from global memory to local_buf"]
    Load --> ThreadScan["Inclusive scan inside thread (unroll N)"]
    ThreadScan --> SharedStore["Store local results to shared_buf"]
    SharedStore --> WarpScan["Inclusive scan inside warp (LOG_TX shifts)"]
    WarpScan --> BlockScan["Inclusive scan across warps in block (TY)"]
    BlockScan --> GlobalWrite["Write scheduled sums and block totals to global memory"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `[python/tvm/relax/backend/gpu_generic/cumsum.py:41-155]()`*

### Multinomial Sampling from Uniform (`gpu_multinomial_from_uniform`)
Located in `[python/tvm/relax/backend/gpu_generic/sampling.py:34-129]()`, this kernel implements parallel multinomial sampling.

* **Macros**: Includes sub-routines such as `block_cumsum` (`[python/tvm/relax/backend/gpu_generic/sampling.py:102-129]()`), `block_adjacent_difference_left` (`[python/tvm/relax/backend/gpu_generic/sampling.py:135-153]()`), and `block_reduce_with_mask` (`[python/tvm/relax/backend/gpu_generic/sampling.py:160-189]`).
* **Execution Flow**: Each thread block handles a batch sample, iteratively scanning probability chunks in shared memory to locate the vocabulary index exceeding the uniform random threshold `u` (`[python/tvm/relax/backend/test_backend_dispatch_sampling.py:91-125]()`).

*Sources: `[python/tvm/relax/backend/gpu_generic/sampling.py:34-189]()`, `[tests/python/relax/test_backend_dispatch_sampling.py:83-125]()`*

---

# Page: WebGPU and WebAssembly Codegen

# WebGPU and WebAssembly Codegen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [python/tvm/base.py](python/tvm/base.py)
- [python/tvm/contrib/emcc.py](python/tvm/contrib/emcc.py)
- [python/tvm/libinfo.py](python/tvm/libinfo.py)
- [web/Makefile](web/Makefile)
- [web/apps/node/example.js](web/apps/node/example.js)
- [web/emcc/decorate_as_wasi.py](web/emcc/decorate_as_wasi.py)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/webgpu.ts](web/src/webgpu.ts)
- [web/tests/node/test_packed_func.js](web/tests/node/test_packed_func.js)

</details>



## Purpose and Scope

The WebGPU and WebAssembly codegen pipeline enables Apache TVM to compile deep learning models and compute kernels into native WebGPU shading language (WGSL) shaders and execute them within web browsers using a WebAssembly runtime. This page documents the Emscripten (`emcc`) toolchain integration (`python/tvm/contrib/emcc.py`), the WebGPU shader generation pipeline (`CodeGenWebGPU`), and the web build pipeline (`web/Makefile`).

For general code generation concepts, see [Code Generation and Backends](#6). For LLVM-based CPU/GPU backends, see [BYOC Framework](#6.2). For details on the WebAssembly runtime execution environment, see [Web and WebAssembly Runtime](#7.2).

## Architecture Overview

The WebGPU and web execution architecture integrates a C++ compiler backend that targets WGSL, an Emscripten-based WebAssembly compilation pipeline for the runtime library, and a TypeScript/WebGPU runtime environment that manages device buffers and dispatches compute pipelines.

### System Components and Code Entities

```mermaid
graph TB
    subgraph "Compilation & Codegen (C++)"
        TIR["TIR PrimFunc"]
        CodeGenWebGPU["CodeGenWebGPU"]
        WGSL["WGSL Shader Code"]
    end
    
    subgraph "Emscripten Toolchain & Build"
        EmccScript["python/tvm/contrib/emcc.py:<br/>create_wasm()"]
        WebMakefile["web/Makefile:<br/>tvmjs_runtime.wasm"]
        BitcodeFiles["wasm_runtime.bc<br/>tvmjs_support.bc<br/>webgpu_runtime.bc"]
    end
    
    subgraph "Runtime Bridge & TypeScript"
        WebGPUDeviceAPI["WebGPUDeviceAPI<br/>(webgpu_runtime.cc)"]
        WebGPUContext["WebGPUContext<br/>(webgpu.ts)"]
        GPUDevice["GPUDevice"]
    end
    
    TIR --> CodeGenWebGPU
    CodeGenWebGPU --> WGSL
    BitcodeFiles --> EmccScript
    EmccScript --> WebMakefile
    WebMakefile --> WebGPUDeviceAPI
    WebGPUDeviceAPI --> WebGPUContext
    WebGPUContext --> GPUDevice
```

**Sources:** `[python/tvm/contrib/emcc.py:65-144]()`, `[web/Makefile:1-46]`, `[web/src/webgpu.ts:398-442]`

### Device Initialization and Limits Detection Flow

```mermaid
sequenceDiagram
    participant TS as tvmjs (Instance)
    participant Detect as detectGPUDevice()
    participant Nav as navigator.gpu
    participant Adapter as GPUAdapter
    participant Device as GPUDevice
    participant Ctx as WebGPUContext

    TS->>Detect: detectGPUDevice("high-performance")
    Detect->>Nav: requestAdapter()
    Nav-->>Adapter: GPUAdapter
    Detect->>Adapter: Check limits (maxBufferSize, maxStorageBufferBindingSize)
    Note over Detect,Adapter: Fallback to 256MB/128MB if 1GB limit exceeded
    Detect->>Adapter: requestDevice(requiredFeatures)
    Adapter-->>Device: GPUDevice
    Detect-->>TS: GPUDeviceDetectOutput
    TS->>Ctx: new WebGPUContext(memory, device)
```

**Sources:** `[web/src/webgpu.ts:53-151]()`

---

## Emscripten Toolchain and Web Build Pipeline

The compilation of TVM runtime components to WebAssembly relies on the Emscripten compiler wrapper (`emcc`) and custom build scripts.

### Emscripten Wrapper (`python/tvm/contrib/emcc.py`)

The Python utility `python/tvm/contrib/emcc.py` provides functions to locate prebuilt WASM assets and invoke `emcc` to produce deployable WebAssembly modules:

- `find_wasm_lib(name, optional)`: Searches for WebAssembly bitcode or support assets (`.bc`, `.js`) under `web/dist/wasm` and `web/dist`, anchored on `TVM_HOME` or the TVM source root `[python/tvm/contrib/emcc.py:27-62]()`.
- `create_wasm(output, objects, options, cc, libs)`: Invokes the Emscripten compiler (`emcc`) with preconfigured optimization flags (`-O3`), WebAssembly features (`-s WASM_BIGINT=1`, `-s STANDALONE_WASM=1`, `-s ALLOW_MEMORY_GROWTH=1`), and links essential runtime components including `wasm_runtime.bc`, `tvmjs_support.bc`, and `webgpu_runtime.bc` `[python/tvm/contrib/emcc.py:65-144]()`.

### Web Build Pipeline (`web/Makefile` and `package.json`)

The `web/Makefile` coordinates building the WebAssembly runtime target `dist/wasm/tvmjs_runtime.wasm` `[web/Makefile:27-46]()`:

- **Include Flags**: Links headers from the TVM root, `include/`, `3rdparty/tvm-tirx/include`, `tvm-ffi`, `dlpack`, and `compiler-rt` `[web/Makefile:20-23]()`.
- **Bitcode Generation**: Compiles C++ source files under `web/emcc/` (such as `wasm_runtime.cc`, `tvmjs_support.cc`, and `webgpu_runtime.cc`) into LLVM bitcode targets (`.bc`) using `-emit-llvm -c` `[web/Makefile:37-40]()`.
- **Linking Flags**: Uses Emscripten link flags including `--no-entry`, `-s WASM_BIGINT=1`, `-s ALLOW_MEMORY_GROWTH=1`, `-s STANDALONE_WASM=1`, `-s ASYNCIFY=1`, and pre-js decorations `[web/Makefile:33-35]()`.
- **WASI Decoration**: Decorates the generated WebAssembly module into CommonJS and ES module wrappers via `emcc/decorate_as_wasi.py` `[web/Makefile:47-51]()`.

**Sources:** `[python/tvm/contrib/emcc.py:27-144]()`, `[web/Makefile:1-56]()`, `[web/package.json:21-31]()`

---

## WebGPU Shader Generation

The WebGPU codegen backend translates schedulable TensorIR into WebGPU Shading Language (WGSL) compute shaders.

### WGSL Emission and Translation

| TVM Construct | WGSL Output / Target Syntax | Role / Implementation |
|--------------|------------------------------|------------------------|
| Storage Buffers | `@group(0) @binding(N) var<storage, read_write>` | Maps tensor buffer parameters to storage bindings `[src/backend/webgpu/codegen/codegen_webgpu.cc:28-42]()`. |
| Uniforms / POD | `struct PODArgs { ... }` with `@group(0) @binding(M) var<uniform>` | Passes scalar parameters and grid dimensions `[src/backend/webgpu/codegen/codegen_webgpu.cc:211-230]()`. |
| Workgroup Size | `@compute @workgroup_size(x, y, z)` | Configures compute shader thread block dimensions based on thread extents `[src/backend/webgpu/codegen/codegen_webgpu.cc:130-149]()`. |
| Thread Indices | `@builtin(workgroup_id)`, `@builtin(local_invocation_id)` | Maps thread identification to WGSL built-ins `[src/backend/webgpu/codegen/codegen_webgpu.cc:202-205]()`. |
| Data Types | `i32`, `u32`, `f32`, `f16` | Native scalar types (with `enable f16;` for half-precision floating point) `[src/backend/webgpu/codegen/codegen_webgpu.cc:158-161]()`. |

**Sources:** `[src/backend/webgpu/codegen/codegen_webgpu.cc:28-230]()`, `[web/src/webgpu.ts:635-748]()`

### Grid Dimension Packing for Large Sizes

Because WebGPU imposes strict limits on the X-dimension of compute workgroups (typically capped at 65,535), the runtime and codegen handle large grids by packing extra dimensions into `blockIdx.z` and remapping indices via uniform parameters `[web/src/webgpu.ts:726-748]()`.

**Sources:** `[src/backend/webgpu/codegen/codegen_webgpu.cc:1-250]()`, `[web/src/webgpu.ts:635-748]()`

---

## Runtime System and C++ Bridge

The browser runtime executes compiled models through interaction between TypeScript (`WebGPUContext`), the WebAssembly module, and the C++ bridge layer (`WebGPUDeviceAPI`).

### Runtime Architecture and Command Batching

```mermaid
graph TB
    subgraph "TypeScript Layer (webgpu.ts)"
        Context["WebGPUContext"]
        BufferTable["bufferTable<br/>(Storage Buffers)"]
        UniformPool["uniformBufferPool"]
        Encoder["pendingEncoder<br/>(Command Encoder)"]
    end
    
    subgraph "C++ Bridge Layer (webgpu_runtime.cc)"
        DeviceAPI["WebGPUDeviceAPI"]
        AllocDataSpace["AllocDataSpace()"]
        CopyData["CopyDataFromTo()"]
    end
    
    DeviceAPI -->|"FFI: alloc_space_"| Context
    Context --> BufferTable
    DeviceAPI -->|"FFI: copy_to_gpu_"| Context
    Context --> UniformPool
    Context --> Encoder
```

**Sources:** `[web/emcc/webgpu_runtime.cc:59-149]()`, `[web/src/webgpu.ts:398-442]()`

### Buffer Management and Synchronization
- **Buffers**: The `WebGPUContext` manages storage buffers (`bufferTable`), uniform buffer pools (`uniformBufferPool`), and staging read-back buffers (`readStagingBufferPool`) `[web/src/webgpu.ts:405-422]()`.
- **Command Batching**: Compute passes accumulate in `pendingEncoder` without immediate submission, and are flushed via `flushCommands()` prior to synchronization or readback `[web/src/webgpu.ts:414-463]()`.
- **Synchronization**: The `sync()` method utilizes a fast path for asynchronous GPU-to-CPU copies or a slow path awaiting `queue.onSubmittedWorkDone()` `[web/src/webgpu.ts:461-500]()`.

**Sources:** `[web/emcc/webgpu_runtime.cc:59-149]()`, `[web/src/webgpu.ts:398-895]()`

---

## Sources

- `[CMakeLists.txt:1-144]()`
- `[python/tvm/contrib/emcc.py:27-146]()`
- `[web/Makefile:1-56]()`
- `[web/package.json:1-52]()`
- `[web/src/webgpu.ts:36-151]()`, `[web/src/webgpu.ts:398-895]()`
- `[web/tests/node/test_packed_func.js:1-221]()`

---

# Page: Runtime Systems

# Runtime Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/runtime/vm/executable.h](include/tvm/runtime/vm/executable.h)
- [include/tvm/runtime/vm/vm.h](include/tvm/runtime/vm/vm.h)
- [src/runtime/vm/executable.cc](src/runtime/vm/executable.cc)
- [src/runtime/vm/vm.cc](src/runtime/vm/vm.cc)

</details>



## Purpose and Scope

This overview page introduces TVM's runtime execution environments that run compiled models on target devices. TVM provides several specialized runtime systems optimized for different deployment scenarios:

- **[Relax Virtual Machine](#7.1)**: Native bytecode interpreter for Relax-based execution on CPU/GPU (`src/runtime/vm/vm.cc` [src/runtime/vm/vm.cc:1-191](), `include/tvm/runtime/vm/vm.h` [include/tvm/runtime/vm/vm.h:1-199]()).
- **[Web and WebAssembly Runtime](#7.2)**: Browser and Node.js execution with WebGPU acceleration and TypeScript bindings (`web/` modules).
- **[RPC and Remote Execution](#7.3)**: Infrastructure for cross-compilation and remote device execution (`python/tvm/rpc/`).
- **[Disco Distributed Runtime](#7.4)**: Multi-GPU and multi-node distributed execution framework (`python/tvm/runtime/disco`).
- **[Java Runtime (TVM4J)](#7.5)**: Java frontend and JNI bindings for TVM execution (`jvm/` module).
- **[Runtime Contrib Modules](#7.6)**: Extra runtime contrib modules such as random number generators, sorting, and JSON dispatch (`src/runtime/contrib/`).

For details on code generation that produces runtime artifacts, see [Code Generation and Backends](#6). For compiler transformations that lower models to runtime formats, see [Compiler Transformations](#5).

Sources: [src/runtime/vm/vm.cc:1-191](), [include/tvm/runtime/vm/vm.h:1-199]()

---

## Overview

The TVM runtime system executes compiled models after the compilation pipeline produces executable artifacts. The runtime provides:

- **Bytecode execution** via the `VirtualMachineImpl` interpreter for dynamic models [src/runtime/vm/vm.cc:190-200]().
- **Distributed execution** via Disco for large-scale model inference and multi-GPU management.
- **Device abstraction** for heterogeneous hardware (CPU, CUDA, ROCm, Metal, OpenCL, Vulkan, WebGPU) via `DeviceAPI` [include/tvm/runtime/device_api.h]() and `MemoryManager`.
- **Memory management** with device-specific allocators and tensor memory pools `TensorMemoryPool` [src/runtime/vm/vm.cc:89-99]().
- **Language bindings** for Python, C++, JavaScript, and Java.
- **RPC support** for remote execution, cross-compilation, and benchmarking.

Sources: [src/runtime/vm/vm.cc:89-200](), [include/tvm/runtime/vm/vm.h:1-199]()

---

## Runtime System Architecture

The following diagram bridges high-level execution environments to their underlying C++ code entities in the codebase.

### Diagram: Runtime Component Mapping
```mermaid
graph TB
    subgraph "Execution Environments"
        VM["VirtualMachineImpl<br/>(src/runtime/vm/vm.cc)"]
        Disco["Disco Session<br/>(python/tvm/runtime/disco)"]
        WasmInst["Wasm Instance<br/>(web/src/runtime.ts)"]
    end
    
    subgraph "Device Abstraction Layer"
        DAPI["DeviceAPI<br/>(include/tvm/runtime/device_api.h)"]
        CPUDAPI["CPUDeviceAPI<br/>(src/runtime/cpu_device_api.cc)"]
        CUDADAPI["CUDADeviceAPI<br/>(src/runtime/cuda/cuda_device_api.cc)"]
    end
    
    subgraph "Memory Management"
        MMgr["TensorMemoryPool<br/>(src/runtime/vm/vm.cc)"]
        Alloc["Allocator<br/>(Naive/Pooled)"]
    end

    VM --> DAPI
    Disco --> DAPI
    WasmInst --> DAPI
    
    DAPI --> CPUDAPI
    DAPI --> CUDADAPI
    
    MMgr --> Alloc
    VM --> MMgr
```
Sources: [src/runtime/vm/vm.cc:89-200](), [include/tvm/runtime/vm/vm.h:40-46]()

---

## Runtime Sub-Topics

### 7.1 Relax Virtual Machine
The Virtual Machine is TVM's primary runtime for executing `VMExecutable` bytecode generated from Relax IR. It supports dynamic shapes, control flow, and closure execution through `VMClosureObj` [src/runtime/vm/vm.cc:43-48]().
- **Key classes**: `VirtualMachineImpl`, `VMExecutable`, `VMClosure`, and `VMFrame` [src/runtime/vm/vm.cc:163-190](), [include/tvm/runtime/vm/executable.h:89-162]().
- **Formats**: Serialized bytecode format `kTVMVMBytecodeMagicV2` [src/runtime/vm/executable.cc:43-44]().
- For details, see **[Relax Virtual Machine](#7.1)**.

Sources: [src/runtime/vm/vm.cc:43-190](), [src/runtime/vm/executable.cc:43-44](), [include/tvm/runtime/vm/executable.h:89-162]()

### 7.2 Web and WebAssembly Runtime
The WebAssembly runtime enables TVM execution in browsers and Node.js. It leverages WebGPU for GPU compute and provides a TypeScript/JavaScript interface (`tvmjs`) for model interaction, tensor management, and artifact caching.
- For details, see **[Web and WebAssembly Runtime](#7.2)**.

### 7.3 RPC and Remote Execution
The RPC infrastructure allows a client to execute code on a remote server, supporting cross-compilation, device testing, and benchmark execution. It includes `RPCServer`, `RPCTracker`, `RPCProxy`, and associated protocol message handlers.
- For details, see **[RPC and Remote Execution](#7.3)**.

### 7.4 Disco Distributed Runtime
Disco is TVM's framework for multi-GPU and multi-node execution. It manages worker process pools, collective communication backends (NCCL, NVSHMEM), CCL operations, and IPC allreduce rewrites.
- For details, see **[Disco Distributed Runtime](#7.4)**.

### 7.5 Java Runtime (TVM4J)
The `jvm/` module provides Java bindings for TVM runtime operations, wrapping native modules and tensors via JNI (`Java_org_apache_tvm_*`), along with maven assembly targets and a Java-based RPC server.
- For details, see **[Java Runtime (TVM4J)](#7.5)**.

### 7.6 Runtime Contrib Modules
TVM provides auxiliary contrib modules under `src/runtime/contrib/` offering random number generators, sorting routines, JSON runtime infrastructure, and specialized library dispatch helpers.
- For details, see **[Runtime Contrib Modules](#7.6)**.

---

## Core Runtime Data Structures

The runtime relies on core C++ structures to manage execution state, function tables, instructions, and register files.

### Diagram: Object and Function Interaction
```mermaid
graph LR
    subgraph "Python Frontend"
        PyModule["runtime.Module<br/>(python/tvm/runtime/module.py)"]
        PyVM["VirtualMachine<br/>(python/tvm/runtime/vm.py)"]
    end

    subgraph "C++ FFI Layer"
        FFIMod["ffi::Module<br/>(src/target/codegen.cc)"]
        FFIExec["VMExecutable<br/>(src/runtime/vm/executable.cc)"]
    end

    subgraph "Runtime Objects"
        RTObj["ffi::Object"]
        VMClosure["VMClosureObj<br/>(src/runtime/vm/vm.cc)"]
        RegType["RegType (ffi::Any)<br/>(src/runtime/vm/vm.cc)"]
    end

    PyModule --> FFIMod
    PyVM --> FFIExec
    FFIMod --> RTObj
    FFIExec --> VMClosure
    VMClosure --> RegType
```
Sources: [src/runtime/vm/vm.cc:43-155](), [src/runtime/vm/executable.cc:50-145](), [include/tvm/runtime/vm/executable.h:89-162]()

---

## Compiled Artifact Formats

Runtime systems consume different executable formats depending on the compilation target:

| Format | Description | Target Runtime |
| :--- | :--- | :--- |
| `VMExecutable` | Bytecode instructions + Constant Pool | Virtual Machine [src/runtime/vm/executable.cc:183-203]() |
| `Shared Library` | Compiled `.so` or `.dll` via `export_library` | Native Runtime [python/tvm/runtime/module.py:108-180]() |
| `Binary Bytes` | Serialized module state via `SaveToBytes` | Remote/RPC Runtime [src/runtime/vm/executable.cc:183-203]() |

Sources: [src/runtime/vm/executable.cc:183-203](), [python/tvm/runtime/module.py:108-180]()

---

# Page: Relax Virtual Machine

# Relax Virtual Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/img/e2e_fashionmnist_mlp_model.png](docs/_static/img/e2e_fashionmnist_mlp_model.png)
- [docs/arch/external_library_dispatch.rst](docs/arch/external_library_dispatch.rst)
- [docs/arch/fusion.rst](docs/arch/fusion.rst)
- [docs/arch/index.rst](docs/arch/index.rst)
- [docs/arch/pass_infra.rst](docs/arch/pass_infra.rst)
- [docs/arch/relax_vm.rst](docs/arch/relax_vm.rst)
- [docs/arch/runtime.rst](docs/arch/runtime.rst)
- [docs/contribute/error_handling.rst](docs/contribute/error_handling.rst)
- [docs/get_started/overview.rst](docs/get_started/overview.rst)
- [include/tvm/runtime/vm/executable.h](include/tvm/runtime/vm/executable.h)
- [include/tvm/runtime/vm/vm.h](include/tvm/runtime/vm/vm.h)
- [jvm/core/src/test/scripts/prepare_test_libs.py](jvm/core/src/test/scripts/prepare_test_libs.py)
- [python/tvm/relax/base_py_module.py](python/tvm/relax/base_py_module.py)
- [python/tvm/relax/script/printer.py](python/tvm/relax/script/printer.py)
- [python/tvm/runtime/vm/vm.py](python/tvm/runtime/vm/vm.py)
- [python/tvm/s_tir/meta_schedule/builder/local_builder.py](python/tvm/s_tir/meta_schedule/builder/local_builder.py)
- [python/tvm/s_tir/meta_schedule/testing/space_generation.py](python/tvm/s_tir/meta_schedule/testing/space_generation.py)
- [python/tvm/s_tir/schedule/schedule.py](python/tvm/s_tir/schedule/schedule.py)
- [python/tvm/s_tir/schedule/trace.py](python/tvm/s_tir/schedule/trace.py)
- [src/runtime/timer.cc](src/runtime/timer.cc)
- [src/runtime/vm/builtin.cc](src/runtime/vm/builtin.cc)
- [src/runtime/vm/executable.cc](src/runtime/vm/executable.cc)
- [src/runtime/vm/vm.cc](src/runtime/vm/vm.cc)
- [tests/python/relax/script/test_relax_script_basic_usage.py](tests/python/relax/script/test_relax_script_basic_usage.py)
- [tests/python/relax/script/test_relax_script_meta_programming.py](tests/python/relax/script/test_relax_script_meta_programming.py)
- [tests/python/relax/script/test_relax_script_printer.py](tests/python/relax/script/test_relax_script_printer.py)
- [tests/python/relax/test_base_py_module_printer.py](tests/python/relax/test_base_py_module_printer.py)
- [tests/python/relax/test_relax_operators.py](tests/python/relax/test_relax_operators.py)

</details>



The TVM Virtual Machine (VM) is a bytecode interpreter that executes compiled Relax programs. It serves as the primary runtime execution backend for TVM, interpreting bytecode instructions generated by the compiler to run deep learning models across different hardware targets.

## Purpose and Architecture

The Virtual Machine provides a flexible, portable execution environment for compiled TVM programs. It operates on a register-based bytecode instruction set and manages function calls, memory allocation, and device coordination. The VM architecture separates the compiled executable (bytecode and metadata) from the runtime interpreter, enabling serialization, deployment, and execution across different devices [include/tvm/runtime/vm/vm.h:120-188](), [src/runtime/vm/executable.cc:84-149]().

**Key Responsibilities:**
- Interpreting register-based bytecode instructions.
- Managing register files and stack frames (`VMFrame`) [src/runtime/vm/vm.cc:163-188]().
- Coordinating device memory allocation and device placement conversion (`ConvertTensorToDevice`, `ConvertArgToDevice`) [src/runtime/vm/vm.cc:89-146]().
- Dispatching to compiled kernels (`PrimFuncs`) and packed functions via `ffi::Function` [src/runtime/vm/vm.cc:43-65]().
- Supporting profiling, tracing, and instrumentation via `SetInstrument` [include/tvm/runtime/vm/vm.h:165-165]().

Sources: [include/tvm/runtime/vm/vm.h:120-199](), [src/runtime/vm/vm.cc:43-146](), [src/runtime/vm/executable.cc:84-149]()

## Core Components

The following diagram maps the logical components of the VM to their corresponding code entities in the codebase.

**Diagram: Virtual Machine Component Structure**

```mermaid
graph TB
    subgraph "Executable Container [VMExecutable]"
        VMExec["VMExecutable<br/>(src/runtime/vm/executable.cc)"]
        FuncTable["func_table<br/>VMFuncInfo[]"]
        ConstPool["constants<br/>ffi::Any[]"]
        InstrData["instr_data<br/>std::vector<ExecWord>"]
        FuncMap["func_map<br/>name → index"]
    end
    
    subgraph "Runtime Interpreter [VirtualMachineImpl]"
        VM["VirtualMachineImpl<br/>(src/runtime/vm/vm.cc)"]
        Frames["frames_<br/>VMFrame stack"]
        RegFile["register_file<br/>std::vector<RegType>"]
        PC["pc_<br/>program counter"]
        FuncPool["func_pool_<br/>cached VMClosure"]
    end
    
    subgraph "Execution Context"
        Allocators["allocators<br/>TensorMemoryPool[]"]
        Devices["devices<br/>std::vector<Device>"]
    end
    
    VMExec --> VM
    FuncTable --> VMExec
    ConstPool --> VMExec
    InstrData --> VMExec
    FuncMap --> VMExec
    
    VM --> Frames
    VM --> FuncPool
    VM --> PC
    Frames --> RegFile
    
    VM --> Allocators
    VM --> Devices
```

Sources: [include/tvm/runtime/vm/vm.h:120-199](), [include/tvm/runtime/vm/executable.h:89-164](), [src/runtime/vm/vm.cc:163-191]()

### VirtualMachine Class
The `VirtualMachine` class is the core interpreter interface inheriting from `ffi::ModuleObj` [include/tvm/runtime/vm/vm.h:120-120]().

| Component | Type | Purpose |
|-----------|------|---------|
| `devices` | `std::vector<Device>` | Target execution devices. |
| `memory_pools` | `std::vector<std::unique_ptr<TensorMemoryPool>>` | Per-device memory pools for tensor allocation [src/runtime/vm/builtin.cc:74-74](). |
| `extensions` | `std::unordered_map<uint32_t, ffi::Any>` | Storage for target-specific `VMExtension` instances [include/tvm/runtime/vm/vm.h:167-185](). |

Sources: [include/tvm/runtime/vm/vm.h:120-199](), [src/runtime/vm/builtin.cc:63-76]()

### VMExecutable Class
The `VMExecutable` represents the compiled program in serializable form, containing function tables, constant pools, and bytecode words [include/tvm/runtime/vm/executable.h:89-164]().

| Component | Type | Purpose |
|-----------|------|---------|
| `func_table` | `std::vector<VMFuncInfo>` | Metadata for each function (arity, registers, instructions) [include/tvm/runtime/vm/executable.h:55-81](). |
| `constants` | `std::vector<ffi::Any>` | Global constant pool holding Tensors, Shapes, strings, and dtypes [src/runtime/vm/executable.cc:71-108](). |
| `instr_offset` | `std::vector<Index>` | Starting byte offset of each instruction. |
| `instr_data` | `std::vector<ExecWord>` | Flat array of bytecode instruction words [include/tvm/runtime/vm/executable.h:160-162](). |

Sources: [include/tvm/runtime/vm/executable.h:89-164](), [src/runtime/vm/executable.cc:64-122]()

## VM Instruction Set

The VM uses a compact instruction set defined in `tvm/runtime/vm/bytecode.h` and parsed in `VMExecutable::GetInstruction` [src/runtime/vm/executable.cc:131-160]().

**Diagram: VM Instruction Set and Dispatch**

```mermaid
graph TB
    subgraph "Opcode [src/runtime/vm/executable.cc]"
        Call["Opcode::Call<br/>dst, func_idx, args[]"]
        Ret["Opcode::Ret<br/>result"]
        Goto["Opcode::Goto<br/>pc_offset"]
        If["Opcode::If<br/>cond, false_offset"]
    end
    
    subgraph "Instruction Arguments"
        Reg["Register<br/>dst / src"]
        ConstIdx["Constant Index"]
        FuncIdx["Function Index"]
    end
    
    Call --> Reg
    Call --> FuncIdx
    Ret --> Reg
    If --> Reg
```

Sources: [src/runtime/vm/executable.cc:131-160]()

### Instruction Details

| Opcode | Description |
|--------|-------------|
| `Call` | Invokes a function (VM function, TIR kernel, or PackedFunc) using specified argument registers and stores the output in `dst` [src/runtime/vm/executable.cc:135-141](). |
| `Ret` | Returns the value from the result register to the caller frame [src/runtime/vm/executable.cc:142-145](). |
| `Goto` | Unconditional jump by a given program counter offset [src/runtime/vm/executable.cc:146-149](). |
| `If` | Conditional branch that jumps to `false_offset` if the condition register evaluates to false/zero [src/runtime/vm/executable.cc:150-154](). |

Sources: [src/runtime/vm/executable.cc:131-160]()

## Executable Format and Serialization

`VMExecutable` supports binary serialization and deserialization via `SaveToBytes` and `LoadFromBytes` [include/tvm/runtime/vm/executable.h:127-133]().

- **Magic Numbers**: The binary stream starts with a header magic (`kTVMVMBytecodeMagic` or `kTVMVMBytecodeMagicV2 = 0xD225DE2F4214151E`) followed by the VM version string (`VM_VERSION`, e.g., `"0.14"`) [src/runtime/vm/executable.cc:43-44](), [src/runtime/vm/executable.cc:162-181]().
- **Sections**:
  1. **Global Section**: Metadata for all global functions (`VMFuncInfo`) [include/tvm/runtime/vm/executable.h:55-81]().
  2. **Memory Scope Section**: Map of memory scopes for virtual devices [include/tvm/runtime/vm/executable.h:157-158]().
  3. **Constant Section**: Pre-allocated constants (tensors, shapes, strings, scalar values) [src/runtime/vm/executable.cc:71-111]().
  4. **Code Section**: Instruction offsets and bytecode data (`instr_offset`, `instr_data`) [include/tvm/runtime/vm/executable.h:159-162]().

Sources: [src/runtime/vm/executable.cc:43-203](), [include/tvm/runtime/vm/executable.h:55-162]()

## Builtin Packed Functions

The VM registers several internal packed functions in the global registry during static initialization to support runtime operations, shape allocation, and match-casting [src/runtime/vm/builtin.cc:45-52]().

| Builtin Name | C++ Function | Purpose |
|--------------|--------------|---------|
| `vm.builtin.initialize_default` | Lambda wrapper | Initializes module execution states on a given device [src/runtime/vm/builtin.cc:47-51](). |
| `vm.builtin.alloc_shape_heap` | `AllocShapeHeap` | Allocates a host tensor heap for dynamic shapes (`R.Prim`) [src/runtime/vm/builtin.cc:63-76](). |
| `vm.builtin.match_prim_value` | `MatchPrimValue` | Validates or stores symbolic shape PrimExpr variables (`MatchShapeCode`) [src/runtime/vm/builtin.cc:101-125](). |

Sources: [src/runtime/vm/builtin.cc:45-125]()

## VM Profiling and Instrumentation

The virtual machine provides hook mechanisms for instrumentation and performance profiling via `SetInstrument` [include/tvm/runtime/vm/vm.h:165-165]().

- **Instrument Callback Signature**: A function invoked before and after each `Call` instruction:
  ```python
  bool instrument(func, func_symbol, before_run, args...)
  ```
  - `func`: Union of `VMClosure` or `ffi::Function` being invoked [include/tvm/runtime/vm/vm.h:154-154]().
  - `before_run`: Boolean flag indicating pre-call (`True`) or post-call (`False`) [include/tvm/runtime/vm/vm.h:156-156]().
- **Instrument Return Actions**: The instrument callback can return an integer corresponding to `VMInstrumentReturnKind`:
  - `kNoOp` (`0`): Normal execution proceeds [include/tvm/runtime/vm/vm.h:47-47]().
  - `kSkipRun` (`1`): Skips the invocation (valid only in pre-run) [include/tvm/runtime/vm/vm.h:48-49]().

Sources: [include/tvm/runtime/vm/vm.h:45-51](), [include/tvm/runtime/vm/vm.h:148-165]()

Sources: [include/tvm/runtime/vm/vm.h:45-199](), [src/runtime/vm/vm.cc:43-146](), [src/runtime/vm/executable.cc:43-203](), [src/runtime/vm/builtin.cc:45-125]()

---

# Page: Web and WebAssembly Runtime

# Web and WebAssembly Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android_rpc/app/src/main/jni/Application.mk](apps/android_rpc/app/src/main/jni/Application.mk)
- [apps/android_rpc/app/src/main/jni/make/config.mk](apps/android_rpc/app/src/main/jni/make/config.mk)
- [apps/android_rpc/app/src/main/jni/tvm_runtime.h](apps/android_rpc/app/src/main/jni/tvm_runtime.h)
- [apps/ios_rpc/tvmrpc.xcodeproj/project.pbxproj](apps/ios_rpc/tvmrpc.xcodeproj/project.pbxproj)
- [apps/ios_rpc/tvmrpc/TVMRuntime.mm](apps/ios_rpc/tvmrpc/TVMRuntime.mm)
- [python/tvm/contrib/tvmjs.py](python/tvm/contrib/tvmjs.py)
- [python/tvm/exec/rpc_proxy.py](python/tvm/exec/rpc_proxy.py)
- [tests/python/contrib/test_tvmjs.py](tests/python/contrib/test_tvmjs.py)
- [tests/python/relax/test_pipeline.py](tests/python/relax/test_pipeline.py)
- [tests/python/relax/test_runtime_builtin.py](tests/python/relax/test_runtime_builtin.py)
- [web/README.md](web/README.md)
- [web/apps/browser/rpc_server.html](web/apps/browser/rpc_server.html)
- [web/emcc/wasm_runtime.cc](web/emcc/wasm_runtime.cc)
- [web/emcc/webgpu_runtime.cc](web/emcc/webgpu_runtime.cc)
- [web/jest.config.js](web/jest.config.js)
- [web/src/artifact_cache.ts](web/src/artifact_cache.ts)
- [web/src/asyncify.ts](web/src/asyncify.ts)
- [web/src/cache_state.ts](web/src/cache_state.ts)
- [web/src/ctypes.ts](web/src/ctypes.ts)
- [web/src/index.ts](web/src/index.ts)
- [web/src/memory.ts](web/src/memory.ts)
- [web/src/opfs_store.ts](web/src/opfs_store.ts)
- [web/src/rpc_server.ts](web/src/rpc_server.ts)
- [web/src/runtime.ts](web/src/runtime.ts)
- [web/src/support.ts](web/src/support.ts)
- [web/src/tvmjs_runtime_wasi.d.ts](web/src/tvmjs_runtime_wasi.d.ts)
- [web/tests/node/test_bf16_decode.js](web/tests/node/test_bf16_decode.js)
- [web/tests/node/test_ffi_bytes.js](web/tests/node/test_ffi_bytes.js)
- [web/tests/node/test_memory.js](web/tests/node/test_memory.js)
- [web/tests/node/test_module_load.js](web/tests/node/test_module_load.js)
- [web/tests/node/test_object.js](web/tests/node/test_object.js)
- [web/tests/node/test_random_generator.js](web/tests/node/test_random_generator.js)
- [web/tests/node/test_tensor.js](web/tests/node/test_tensor.js)
- [web/tests/node/test_tensor_cache.js](web/tests/node/test_tensor_cache.js)
- [web/tests/node/test_tensor_cache_webgpu.js](web/tests/node/test_tensor_cache_webgpu.js)
- [web/tests/node/test_webgpu.js](web/tests/node/test_webgpu.js)
- [web/tests/typescript_transformer.cjs](web/tests/typescript_transformer.cjs)
- [web/tsconfig.json](web/tsconfig.json)
- [web/typedoc.json](web/typedoc.json)

</details>



The WebAssembly Runtime enables TVM to execute compiled deep learning models in web browsers and Node.js environments through WebAssembly (WASM) and WebGPU. It provides a JavaScript/TypeScript API (`tvmjs`) for loading models, managing memory, executing computations, and leveraging WebGPU for hardware-accelerated tensor operations. This runtime allows machine learning models to run entirely client-side without server infrastructure.

For information about the Virtual Machine bytecode executor that runs on top of this runtime, see [Virtual Machine](7.1). For WebGPU code generation and targets, see [WebGPU and WebAssembly Codegen](6.6).

## Architecture Overview

The WebAssembly Runtime consists of three primary layers: a JavaScript/TypeScript frontend (`tvmjs`) defined in `web/src/runtime.ts`, a WebAssembly binary compiled from C++ (`wasm_runtime.cc`), and optional WebGPU compute support (`webgpu_runtime.cc`). The system bridges JavaScript and compiled TVM code through a Foreign Function Interface (FFI) layer.

```mermaid
graph TB
    subgraph "JavaScript/TypeScript Layer [web/src/index.ts]"
        Instance["Instance<br/>(web/src/runtime.ts:856)"]
        PackedFunc["PackedFunc<br/>Function wrapper"]
        Tensor["Tensor<br/>N-dimensional array"]
        Module["Module<br/>Runtime module"]
    end
    
    subgraph "FFI Bridge"
        FFILibrary["FFILibrary<br/>(web/src/runtime.ts:65)"]
        Memory["Memory<br/>(web/src/memory.ts:59)"]
        CachedCallStack["CachedCallStack<br/>Argument marshalling"]
    end
    
    subgraph "WebAssembly Module"
        WasmExports["WASM Exports<br/>TVMFFIWasmGetLastError<br/>TVMWasmAllocSpace"]
        WasmRuntime["wasm_runtime.cc<br/>(web/emcc/wasm_runtime.cc:1)"]
        TVMJSInterop["TVM FFI & Runtime support"]
    end
    
    subgraph "Hardware Acceleration"
        WebGPUContext["WebGPUContext<br/>(web/src/webgpu.ts:398)"]
        GPUDevice["GPUDevice<br/>Browser WebGPU API"]
        GPUBuffers["GPU Buffers<br/>Storage arrays"]
    end
    
    Instance --> FFILibrary
    Instance --> Memory
    PackedFunc --> FFILibrary
    Tensor --> Memory
    Module --> FFILibrary
    
    FFILibrary --> WasmExports
    Memory --> WasmExports
    CachedCallStack --> WasmExports
    
    WasmExports --> WasmRuntime
    WasmExports --> TVMJSInterop
    
    WebGPUContext --> GPUDevice
    WebGPUContext --> GPUBuffers
    Tensor -.GPU acceleration.-> WebGPUContext
    
    FFILibrary --> WebGPUContext
```

Sources: [web/src/runtime.ts:65-856](), [web/emcc/wasm_runtime.cc:1-84](), [web/src/webgpu.ts:398-450](), [web/src/memory.ts:31-100](), [web/src/index.ts:20-26]()

---

## FFILibrary and Instance Initialization

The `FFILibrary` class is an internal wrapper that maintains runtime states, WASM function exports, and linear memory wrappers [web/src/runtime.ts:63-158](). It validates required exports (`TVMWasmAllocSpace`, `TVMWasmFreeSpace`) and manages a pool of `CachedCallStack` instances to marshal arguments between JavaScript and WebAssembly without frequent heap allocations [web/src/runtime.ts:71-125]().

The `Instance` class serves as the top-level entry point that initializes the WASM environment, registers global packed functions, and provides scope-based resource disposal.

```mermaid
graph LR
    subgraph "Initialization Flow"
        Constructor["instantiate()<br/>(web/src/runtime.ts:1140)"]
        LoadWasm["Load WASM instance"]
        CreateEnv["Environment.start()<br/>WASI setup"]
        InitFFI["FFILibrary constructor<br/>(web/src/runtime.ts:73)"]
        RegisterFuncs["RuntimeContext setup<br/>(web/src/runtime.ts:196)"]
    end
    
    Constructor --> LoadWasm
    LoadWasm --> CreateEnv
    CreateEnv --> InitFFI
    InitFFI --> RegisterFuncs
    
    subgraph "Core Runtime State"
        FFILib["FFILibrary<br/>exports + memory"]
        RuntimeCtx["RuntimeContext<br/>PackedFunc cache"]
    end
    
    InitFFI --> FFILib
    RegisterFuncs --> RuntimeCtx
```

Sources: [web/src/runtime.ts:63-158](), [web/src/runtime.ts:196-306](), [web/src/runtime.ts:1140-1160]()

---

## Tensor and Module Abstractions

The `Tensor` and `Module` classes expose TVM's native runtime objects to TypeScript.

- **Tensor**: Represents an $N$-dimensional array backed by a `DLTensor` structure in Wasm memory. Tensors support efficient zero-copy data views and conversions to/from JavaScript `TypedArray` objects using `tensorCopyFromJSBytes` and `tensorCopyToJSBytes` [web/src/runtime.ts:206-207]().
- **Module**: Wraps compiled TVM runtime modules (`ModuleObj`), allowing dynamic lookup and invocation of compiled functions via `moduleGetFunction` [web/src/runtime.ts:202]().

Specialized decoding functions such as `ArrayDecodeStorage` handle packed binary formats like `f32-to-bf16` [web/emcc/wasm_runtime.cc:155-181](), reducing memory bandwidth requirements for large language models. Sharded parameter files are generated using Python utilities in `tvmjs.py` [python/tvm/contrib/tvmjs.py:78-199]().

Sources: [web/src/runtime.ts:202-207](), [web/emcc/wasm_runtime.cc:155-181](), [python/tvm/contrib/tvmjs.py:78-199]()

---

## Memory Management

The `Memory` class wraps `WebAssembly.Memory` to provide typed views (`Uint8Array`, `Int32Array`, `Float32Array`, etc.) and handle 32-bit or 64-bit pointer arithmetic [web/src/memory.ts:59-80](). When WebAssembly linear memory grows, view references are automatically updated.

```mermaid
graph TB
    Memory["Memory<br/>(web/src/memory.ts:59)"]
    WasmMemory["WebAssembly.Memory<br/>Linear memory buffer"]
    
    subgraph "Typed Views"
        ViewU8["viewU8: Uint8Array"]
        ViewI32["viewI32: Int32Array"]
        ViewF32["viewF32: Float32Array"]
        ViewF64["viewF64: Float64Array"]
    end
    
    subgraph "Memory Operations"
        LoadInt["loadI32 / loadI64<br/>(web/src/memory.ts:102)"]
        LoadFloat["loadF32 / loadF64"]
        LoadPtr["loadPointer<br/>Handle 32/64-bit"]
        LoadStr["loadCString<br/>UTF-8 decode"]
    end
    
    subgraph "Call Stack & Allocation"
        CachedCallStack["CachedCallStack<br/>Argument marshalling"]
        AllocSpace["TVMWasmAllocSpace<br/>(web/src/runtime.ts:113)"]
        FreeSpace["TVMWasmFreeSpace<br/>(web/src/runtime.ts:114)"]
    end
    
    Memory --> WasmMemory
    WasmMemory --> ViewU8
    WasmMemory --> ViewI32
    WasmMemory --> ViewF32
    WasmMemory --> ViewF64
    
    LoadInt --> ViewI32
    LoadFloat --> ViewF32
    LoadPtr --> ViewU8
    LoadStr --> ViewU8
    
    CachedCallStack --> AllocSpace
    CachedCallStack --> FreeSpace
    AllocSpace --> Memory
```

Sources: [web/src/memory.ts:31-150](), [web/src/runtime.ts:107-115]()

---

## Artifact Caches and Storage

The `artifact_cache.ts` module provides robust caching strategies for persisting compiled modules, weights, and model shards across browser sessions.

| Cache Type | Class / Interface | Description |
|------------|-------------------|-------------|
| `cache` | `ArtifactCache` | Uses the standard browser Cache API. |
| `indexeddb` | `ArtifactIndexedDBCache` | Uses IndexedDB for structured object persistence. |
| `opfs` | `ArtifactOPFSCache` | Uses the Origin Private File System (OPFS) for high-performance file I/O. |
| `cross-origin` | `ArtifactCrossOriginStorageCache` | Content-addressable storage for sharing artifacts across domains. |

Tensors are organized into shard entries (`TensorShardEntry`) validated with MD5 checksums to optimize network transfer and load times [web/src/artifact_cache.ts:33-38](), [python/tvm/contrib/tvmjs.py:190-195]().

Sources: [web/src/artifact_cache.ts:24-126](), [python/tvm/contrib/tvmjs.py:78-199]()

---

## WebGPU Context and Integration

The WebGPU runtime integration (`webgpu_runtime.cc` and `web/src/webgpu.ts`) enables GPU-accelerated tensor computations in browsers supporting WebGPU.

```mermaid
graph TB
    subgraph "C++ Device API Layer"
        WebGPUDeviceAPI["WebGPUDeviceAPI<br/>(web/emcc/webgpu_runtime.cc:47)"]
        AllocDataSpace["AllocDataSpace<br/>Allocate GPU buffer"]
        CopyDataFromTo["CopyDataFromTo<br/>GPU/CPU transfers"]
    end
    
    subgraph "TypeScript WebGPU Context"
        WebGPUContext["WebGPUContext<br/>(web/src/webgpu.ts:398)"]
        CommandEncoder["GPUCommandEncoder<br/>Batched dispatches"]
        UniformPool["Uniform Buffer Pool<br/>Parameter reuse"]
    end
    
    WebGPUDeviceAPI -->|Calls via FFI| WebGPUContext
    WebGPUContext --> CommandEncoder
    WebGPUContext --> UniformPool
```

- **Command Batching**: Compute dispatches are accumulated into a single `GPUCommandEncoder` (`pendingEncoder`) and submitted together upon `flushCommands()`, minimizing overhead [web/src/webgpu.ts:454-463]().
- **Uniform Buffer Pool**: Maintains reusable uniform buffers per dispatch since `queue.writeBuffer()` executes immediately while compute passes are deferred [web/src/webgpu.ts:610-625]().

Sources: [web/emcc/webgpu_runtime.cc:47-154](), [web/src/webgpu.ts:398-625]()

---

## Node Tests and Validation

The runtime package includes comprehensive test suites under `web/tests/node/` covering memory management (`test_memory.js`), object handling (`test_object.js`), tensor operations (`test_tensor.js`), tensor caching (`test_tensor_cache.js`), and WebGPU execution (`test_webgpu.js`, `test_tensor_cache_webgpu.js`). These tests run in Node.js via Jest to ensure stability across releases.

Sources: [web/src/index.ts:20-46](), [tests/python/relax/test_runtime_builtin.py:174-203]()

---

# Page: RPC and Remote Execution

# RPC and Remote Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android_rpc/tests/android_rpc_test.py](apps/android_rpc/tests/android_rpc_test.py)
- [apps/cpp_rpc/main.cc](apps/cpp_rpc/main.cc)
- [apps/cpp_rpc/rpc_env.cc](apps/cpp_rpc/rpc_env.cc)
- [apps/cpp_rpc/rpc_env.h](apps/cpp_rpc/rpc_env.h)
- [apps/cpp_rpc/rpc_server.cc](apps/cpp_rpc/rpc_server.cc)
- [apps/cpp_rpc/rpc_server.h](apps/cpp_rpc/rpc_server.h)
- [apps/cpp_rpc/rpc_tracker_client.h](apps/cpp_rpc/rpc_tracker_client.h)
- [apps/cpp_rpc/win32_process.h](apps/cpp_rpc/win32_process.h)
- [apps/ios_rpc/CMakeLists.txt](apps/ios_rpc/CMakeLists.txt)
- [apps/ios_rpc/tests/ios_rpc_test.py](apps/ios_rpc/tests/ios_rpc_test.py)
- [apps/ios_rpc/tvmrpc/ViewController.mm](apps/ios_rpc/tvmrpc/ViewController.mm)
- [ci/jenkins/artifacts.py](ci/jenkins/artifacts.py)
- [docs/arch/introduction_to_module_serialization.rst](docs/arch/introduction_to_module_serialization.rst)
- [docs/deep_dive/tensor_ir/tutorials/tir_transformation.py](docs/deep_dive/tensor_ir/tutorials/tir_transformation.py)
- [docs/how_to/tutorials/cross_compilation_and_rpc.py](docs/how_to/tutorials/cross_compilation_and_rpc.py)
- [docs/how_to/tutorials/export_and_load_executable.py](docs/how_to/tutorials/export_and_load_executable.py)
- [docs/reference/api/python/rpc.rst](docs/reference/api/python/rpc.rst)
- [python/tvm/exec/query_rpc_tracker.py](python/tvm/exec/query_rpc_tracker.py)
- [python/tvm/exec/rpc_tracker.py](python/tvm/exec/rpc_tracker.py)
- [python/tvm/rpc/__init__.py](python/tvm/rpc/__init__.py)
- [python/tvm/rpc/base.py](python/tvm/rpc/base.py)
- [python/tvm/rpc/client.py](python/tvm/rpc/client.py)
- [python/tvm/rpc/proxy.py](python/tvm/rpc/proxy.py)
- [python/tvm/rpc/remote.py](python/tvm/rpc/remote.py)
- [python/tvm/rpc/server.py](python/tvm/rpc/server.py)
- [python/tvm/rpc/server_ios_launcher.py](python/tvm/rpc/server_ios_launcher.py)
- [python/tvm/rpc/testing.py](python/tvm/rpc/testing.py)
- [python/tvm/rpc/tracker.py](python/tvm/rpc/tracker.py)
- [python/tvm/s_tir/meta_schedule/runner/utils.py](python/tvm/s_tir/meta_schedule/runner/utils.py)
- [python/tvm/s_tir/meta_schedule/testing/custom_builder_runner.py](python/tvm/s_tir/meta_schedule/testing/custom_builder_runner.py)
- [python/tvm/s_tir/meta_schedule/testing/validate_database.py](python/tvm/s_tir/meta_schedule/testing/validate_database.py)
- [src/runtime/rpc/minrpc/minrpc_server.h](src/runtime/rpc/minrpc/minrpc_server.h)
- [src/runtime/rpc/rpc_device_api.cc](src/runtime/rpc/rpc_device_api.cc)
- [src/runtime/rpc/rpc_endpoint.cc](src/runtime/rpc/rpc_endpoint.cc)
- [src/runtime/rpc/rpc_endpoint.h](src/runtime/rpc/rpc_endpoint.h)
- [src/runtime/rpc/rpc_local_session.cc](src/runtime/rpc/rpc_local_session.cc)
- [src/runtime/rpc/rpc_local_session.h](src/runtime/rpc/rpc_local_session.h)
- [src/runtime/rpc/rpc_module.cc](src/runtime/rpc/rpc_module.cc)
- [src/runtime/rpc/rpc_session.cc](src/runtime/rpc/rpc_session.cc)
- [src/runtime/rpc/rpc_session.h](src/runtime/rpc/rpc_session.h)
- [src/runtime/rpc/rpc_socket_impl.cc](src/runtime/rpc/rpc_socket_impl.cc)
- [src/support/errno_handling.h](src/support/errno_handling.h)
- [src/support/pipe.h](src/support/pipe.h)
- [src/support/socket.h](src/support/socket.h)
- [tests/python/driver/test_compile.py](tests/python/driver/test_compile.py)
- [web/emcc/tvmjs_support.cc](web/emcc/tvmjs_support.cc)
- [web/tests/python/prepare_test_libs.py](web/tests/python/prepare_test_libs.py)
- [web/tests/python/relax_rpc_test.py](web/tests/python/relax_rpc_test.py)
- [web/tests/python/webgpu_rpc_test.py](web/tests/python/webgpu_rpc_test.py)

</details>



The purpose of this page is to document TVM's Remote Procedure Call (RPC) infrastructure, which enables cross-compilation and remote execution by allowing a host machine (client) to control a remote device (server). This covers the RPC endpoint/session protocol, Python server/client/tracker/proxy implementations, the C++ RPC app, and mobile RPC integrations.

---

## System Architecture and Protocol

The TVM RPC architecture consists of three core distributed entities: the **Client**, the **Tracker**, and the **Server**. They communicate over TCP using a custom magic number handshake and message protocol [python/tvm/rpc/server.py:22-27]().

### Communication Protocol
- **Initial Handshake**: The peer sends `[RPC_MAGIC, keysize(int32), key-bytes]` [python/tvm/rpc/server.py:24]() where the key format is `{server|client}:device-type[:random-key] [-timeout=timeout]` [python/tvm/rpc/server.py:26]().
- **Tracker Protocol**: TCP-based REST-like API utilizing `RPC_TRACKER_MAGIC` followed by length-prefixed JSON payloads for `PING`, `PUT`, and `REQUEST` operations [python/tvm/rpc/tracker.py:23-41]().

### Diagram: System Components and Code Mapping
```mermaid
graph TD
    Client["RPCSession (python/tvm/rpc/client.py)"] -- "connect/upload" --> Proxy["TCPHandler (python/tvm/rpc/proxy.py)"]
    Client -- "request resource" --> Tracker["TCPEventHandler (python/tvm/rpc/tracker.py)"]
    Tracker -- "PriorityScheduler" --> Server["RPCServer (apps/cpp_rpc/rpc_server.cc)"]
    Server -- "ServerLoop" --> Endpoint["RPCEndpoint (src/runtime/rpc/rpc_endpoint.cc)"]
    Endpoint -- "RPCModuleObj" --> Mod["load_module (apps/cpp_rpc/rpc_env.cc)"]
```
Sources: [python/tvm/rpc/client.py:36-45](), [python/tvm/rpc/tracker.py:132-180](), [python/tvm/rpc/proxy.py:146-156](), [apps/cpp_rpc/rpc_server.cc:88-102](), [src/runtime/rpc/rpc_endpoint.cc:58-66](), [src/runtime/rpc/rpc_module.cc:135-168](), [apps/cpp_rpc/rpc_env.cc:125-146]()

---

## Python Server, Client, Tracker, and Proxy

TVM provides a complete Python control plane for managing remote devices.

### Python Server and Environment
The server environment is implemented in `python/tvm/rpc/server.py`. It establishes working directories, registers global functions like `tvm.rpc.server.workpath` and `tvm.rpc.server.load_module`, and forks worker processes via `multiprocessing.Process` inside `_serving()` [python/tvm/rpc/server.py:77-145](). Timeout expiration triggers session termination and cleanup via `psutil` or process termination [python/tvm/rpc/server.py:149-168]().

### RPC Client (`RPCSession`)
The `RPCSession` class in `python/tvm/rpc/client.py` wraps remote function handles and provides high-level APIs:
- `upload(data, target)`: Transfers files into the remote runtime temporary folder [python/tvm/rpc/client.py:97-119]().
- `download(path)`: Retrieves files from the remote temp folder [python/tvm/rpc/client.py:121-136]().
- `load_module(path)`: Loads a compiled runtime module on the remote side via `_ffi_api.LoadRemoteModule` [python/tvm/rpc/client.py:167-180]().
- `device(dev_type, dev_id)`: Constructs a session-owned remote device handle [python/tvm/rpc/client.py:77-91]().

### Tracker (`RPCTracker`)
The tracker server (`python/tvm/rpc/tracker.py`) uses Tornado (`ioloop`, `TCPHandler`) to coordinate resources [python/tvm/rpc/tracker.py:56-63, 172-180](). The `PriorityScheduler` implements priority-based FIFO scheduling for matching available server resources (`put`) with pending client requests (`request`) [python/tvm/rpc/tracker.py:132-170]().

### Proxy (`RPCProxy`)
When direct routing is blocked by firewalls or private subnets, `python/tvm/rpc/proxy.py` relays traffic between clients and servers. Both ends connect to the proxy using `TCPHandler` or `WebSocketHandler`, and bindings are maintained through `ForwardHandler` which pairs the matching `match_key` extracted from the RPC initialization key [python/tvm/rpc/proxy.py:53-101, 146-200]().

Sources: [python/tvm/rpc/server.py:77-178](), [python/tvm/rpc/client.py:37-181](), [python/tvm/rpc/tracker.py:56-170](), [python/tvm/rpc/proxy.py:53-200]()

---

## C++ RPC App and Mobile Runtime

For edge deployments, TVM supplies a high-performance C++ RPC daemon (`apps/cpp_rpc`) and mobile application runtimes.

### C++ RPC Daemon
- **`RPCServer`**: Manages socket binding across a port range (`port_search_start` to `port_search_end`) and runs a listening loop (`ListenLoopProc`) [apps/cpp_rpc/rpc_server.cc:93-133]().
- **`TrackerClient`**: Connects the server to an RPC tracker, reporting availability and port metadata [apps/cpp_rpc/rpc_server.cc:140]() (referencing `apps/cpp_rpc/rpc_tracker_client.h`).
- **`RPCEnv`**: Sets up the local `.cache/rpc` or `/data/local/tmp/rpc` working directory, granting permissions and registering global packed functions (`tvm.rpc.server.workpath`, `tvm.rpc.server.load_module`, `tvm.rpc.server.download_linked_module`) [apps/cpp_rpc/rpc_env.cc:84-163]().

### Mobile RPC Apps (Android & iOS)
- **Android RPC**: Bridges Java UI events with the C++ runtime via JNI (`apps/android_rpc`). It overrides logging to pipe runtime diagnostics directly into Android `logcat`.
- **iOS RPC**: Implements native view controllers (`ViewController.mm`) linking the TVM C++ runtime and executing tests (`ios_rpc_test.py`).

Sources: [apps/cpp_rpc/rpc_server.cc:93-214](), [apps/cpp_rpc/rpc_env.cc:84-163](), [apps/ios_rpc/tvmrpc/ViewController.mm]()

---

## Endpoint State Machine and Data Flow

Remote execution is orchestrated by `RPCEndpoint` and its event handler (`EventHandler`) in `src/runtime/rpc/rpc_endpoint.cc`, which implements an event-driven state machine over `RingBuffer` streams [src/runtime/rpc/rpc_endpoint.cc:51-74]().

### Key Event Handler States
- `kInitHeader`: Parses the initial magic number and session key [src/runtime/rpc/rpc_endpoint.cc:69-73]().
- `kRecvPacketNumBytes`: Awaits the packet length header [src/runtime/rpc/rpc_endpoint.cc:129-138]().
- `kProcessPacket`: Dispatches incoming `RPCCode` requests (such as function calls, tensor copying, or exceptions) [src/runtime/rpc/rpc_endpoint.cc:140-143]().

### Diagram: Remote Function Call Data Flow
```mermaid
sequenceDiagram
    participant Client as RPCSession (python/tvm/rpc/client.py)
    participant Module as RPCModuleObj (src/runtime/rpc/rpc_module.cc)
    participant Endpoint as EventHandler (src/runtime/rpc/rpc_endpoint.cc)
    participant Server as ServerLoop (python/tvm/rpc/server.py)

    Client->>Module: GetFunction("main")
    Module->>Endpoint: CallFunc(handle, args)
    Endpoint->>Server: RPCCode::kCallFunc + Serialized Packets
    Server->>Server: TVMBackendGetFuncFromEnv / Exec
    Server-->>Endpoint: RPCCode::kReturn + Return Value
    Endpoint-->>Module: WrapRemoteReturnToValue
    Module-->>Client: Result Object
```
Sources: [python/tvm/rpc/client.py:62-75](), [src/runtime/rpc/rpc_module.cc:49-112, 155-167](), [src/runtime/rpc/rpc_endpoint.cc:117-164](), [python/tvm/rpc/server.py:124-126]()

---

---

# Page: Disco Distributed Runtime

# Disco Distributed Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/tensorrt_llm/custom_allreduce_kernels.h](3rdparty/tensorrt_llm/custom_allreduce_kernels.h)
- [include/tvm/runtime/disco/builtin.h](include/tvm/runtime/disco/builtin.h)
- [include/tvm/runtime/disco/cuda_ipc_memory.h](include/tvm/runtime/disco/cuda_ipc_memory.h)
- [include/tvm/runtime/disco/disco_worker.h](include/tvm/runtime/disco/disco_worker.h)
- [include/tvm/runtime/disco/session.h](include/tvm/runtime/disco/session.h)
- [licenses/LICENSE.tensorrt_llm.txt](licenses/LICENSE.tensorrt_llm.txt)
- [python/tvm/exec/disco_remote_socket_session.py](python/tvm/exec/disco_remote_socket_session.py)
- [python/tvm/relax/op/ccl/ccl.py](python/tvm/relax/op/ccl/ccl.py)
- [python/tvm/relax/transform/ipc_allreduce_rewrite.py](python/tvm/relax/transform/ipc_allreduce_rewrite.py)
- [python/tvm/relax/transform/legalize_ops/ccl.py](python/tvm/relax/transform/legalize_ops/ccl.py)
- [python/tvm/relax/transform/lower_gpu_ipc_alloc_storage.py](python/tvm/relax/transform/lower_gpu_ipc_alloc_storage.py)
- [python/tvm/runtime/disco/__init__.py](python/tvm/runtime/disco/__init__.py)
- [python/tvm/runtime/disco/process_pool.py](python/tvm/runtime/disco/process_pool.py)
- [python/tvm/runtime/disco/session.py](python/tvm/runtime/disco/session.py)
- [src/relax/op/ccl/ccl.cc](src/relax/op/ccl/ccl.cc)
- [src/relax/op/ccl/ccl.h](src/relax/op/ccl/ccl.h)
- [src/runtime/extra/contrib/dnnl/dnnl_kernel.h](src/runtime/extra/contrib/dnnl/dnnl_kernel.h)
- [src/runtime/extra/contrib/nvshmem/dist_gemm.cu](src/runtime/extra/contrib/nvshmem/dist_gemm.cu)
- [src/runtime/extra/disco/builtin.cc](src/runtime/extra/disco/builtin.cc)
- [src/runtime/extra/disco/disco_worker.cc](src/runtime/extra/disco/disco_worker.cc)
- [tests/python/disco/test_ccl.py](tests/python/disco/test_ccl.py)
- [tests/python/disco/test_custom_allreduce.py](tests/python/disco/test_custom_allreduce.py)
- [tests/python/disco/test_loader.py](tests/python/disco/test_loader.py)
- [tests/python/disco/test_session.py](tests/python/disco/test_session.py)
- [tests/python/relax/test_op_ccl.py](tests/python/relax/test_op_ccl.py)
- [tests/python/relax/test_transform_ipc_allreduce_rewrite.py](tests/python/relax/test_transform_ipc_allreduce_rewrite.py)
- [tests/python/relax/test_transform_legalize_ops_ccl.py](tests/python/relax/test_transform_legalize_ops_ccl.py)
- [tests/python/relax/test_transform_lower_gpu_ipc_alloc_storage.py](tests/python/relax/test_transform_lower_gpu_ipc_alloc_storage.py)

</details>



Disco is TVM's distributed runtime framework designed for multi-GPU and multi-node execution. It follows a **Single-Program-Multiple-Data (SPMD)** model where a controller process manages a cluster of workers by broadcasting execution commands and configuration actions [include/tvm/runtime/disco/session.h:24-35](). Each worker maintains its own register file, executing identical instructions concurrently across different data shards [include/tvm/runtime/disco/session.h:29-35]().

## Architecture Overview and Worker Loop

Disco decouples the control plane (running in the controller process or thread) from the data plane (executing on the worker cluster). The controller broadcasts control signals encapsulated as `DiscoAction` enums and PackedFunc invocations over bidirectional communication channels [include/tvm/runtime/disco/session.h:53-72]().

### System Entity Mapping
The diagram below bridges high-level Disco architecture concepts to their concrete C++ and Python classes in the codebase.

**Disco Entity Mapping**
```mermaid
graph TD
    subgraph "Controller Space (Python)"
        Session["Session (python/tvm/runtime/disco/session.py)"]
        DRef["DRef (runtime.disco.DRefObj)"]
        DModule["DModule"]
        DPackedFunc["DPackedFunc"]
    end

    subgraph "Worker Space (C++)"
        Worker["DiscoWorker (include/tvm/runtime/disco/disco_worker.h)"]
        RegFile["Register File (std::vector<ffi::Any>)"]
        MainLoop["MainLoop() (src/runtime/extra/disco/disco_worker.cc)"]
    end

    Session -- "Broadcasts DiscoAction" --> MainLoop
    DRef -- "Refers to register ID" --> RegFile
    DPackedFunc -- "Triggers kCallPacked" --> Worker
    MainLoop -- "Executes via ffi::Function" --> Worker
```
*Sources: `[python/tvm/runtime/disco/session.py:38-110]`, `[include/tvm/runtime/disco/session.h:104-116]`, `[include/tvm/runtime/disco/disco_worker.h:42-100]()`*

Every worker runs a `DiscoWorker` instance whose main loop (`DiscoWorker::MainLoop`) continuously polls the channel for `DiscoAction` commands [include/tvm/runtime/disco/disco_worker.h:64-65](). Supported actions include shutting down (`kShutDown`), killing a register (`kKillReg`), retrieving a global function (`kGetGlobalFunc`), calling a packed function (`kCallPacked`), synchronizing workers (`kSyncWorker`), and copying data between worker-0 and the controller (`kCopyFromWorker0`, `kCopyToWorker0`) [include/tvm/runtime/disco/session.h:106-116]().

*Sources: `[include/tvm/runtime/disco/session.h:24-72]`, `[include/tvm/runtime/disco/disco_worker.h:37-100]()`*

---

## Session Management and Worker Process Pools

The `Session` class is the primary user-facing interface for interacting with Disco [python/tvm/runtime/disco/session.py:110-113](). It manages the command queue, worker counts, global function lookup, and python module imports [python/tvm/runtime/disco/session.py:170-194]().

### Session Variations and Process Pools
Disco provides multiple session backends depending on the execution environment:
*   **ThreadedSession**: Executes workers in separate threads within the same process (ideal for single-node multi-GPU debugging and low-overhead execution).
*   **ProcessSession**: Spawns independent worker subprocesses for process isolation [python/tvm/runtime/disco/process_pool.py:180-193]().
*   **SocketSession**: Connects local and remote nodes across a TCP network using a server-client protocol [tests/python/disco/test_session.py:58-107]().

Subprocess worker management is handled by `DiscoPopenWorker` in `python/tvm/runtime/disco/process_pool.py`, which sets up bi-directional pipes (`os.pipe`) and spawns worker entrypoints (`tvm.exec.disco_worker`) [python/tvm/runtime/disco/process_pool.py:27-155]().

### Distributed References (`DRef`)
A `DRef` represents an object distributed across all worker register files [python/tvm/runtime/disco/session.py:38-42]().
*   **Worker-0 Special Role**: Worker-0 is co-located with the controller, allowing direct synchronization and host-to-device staging [include/tvm/runtime/disco/session.h:46-52]().
*   **Debugging Helpers**: `DRef.debug_get_from_remote(worker_id)` and `DRef.debug_copy_from(worker_id, value)` inspect or populate worker registers directly from the controller [python/tvm/runtime/disco/session.py:44-76]().

*Sources: `[python/tvm/runtime/disco/session.py:38-194]`, `[include/tvm/runtime/disco/session.h:38-72]`, `[python/tvm/runtime/disco/process_pool.py:27-193]()`*

---

## Collective Communication (CCL) and Operators

Disco provides a unified data-plane API for collective communication operations, backed by NCCL (NVIDIA GPUs), RCCL (AMD GPUs), or NVSHMEM [include/tvm/runtime/disco/session.h:59-63]().

### Core CCL Builtins
The C++ runtime defines collective communication primitives in `include/tvm/runtime/disco/builtin.h`:
*   `AllReduce`: Performs reductions (`ReduceKind::kSum`, `kProd`, `kMin`, `kMax`, `kAvg`) across workers [include/tvm/runtime/disco/builtin.h:35-84]().
*   `AllGather`: Gathers and concatenates tensor slices from all workers [include/tvm/runtime/disco/builtin.h:86-91]().
*   `BroadcastFromWorker0`: Broadcasts data from worker-0 to all participants [include/tvm/runtime/disco/builtin.h:93-98]().
*   `ScatterFromWorker0` / `GatherToWorker0`: Splits or collects tensor shards along a specified axis [include/tvm/runtime/disco/builtin.h:100-117]().
*   Group-level primitives (`SendToNextGroup`, `RecvFromPrevGroup`, `SendToWorker`, `RecvFromWorker`) enable multi-group communication topologies [include/tvm/runtime/disco/builtin.h:119-146]().

### Relax CCL Operators and Legalization
At the Relax IR level, high-level distributed operators are defined in `src/relax/op/ccl/ccl.cc` (e.g., `relax.ccl.allreduce`, `relax.ccl.allgather`, `relax.ccl.broadcast_from_worker0`, `relax.ccl.scatter_from_worker0`) [src/relax/op/ccl/ccl.cc:34-181](). 

During compilation, the `LegalizeOps` pass translates these high-level Relax operations into `R.call_dps_packed` calls pointing to disco runtime extern functions (`runtime.disco.allreduce`, `runtime.disco.allgather`, etc.) [tests/python/relax/test_transform_legalize_ops_ccl.py:29-140]().

*Sources: `[include/tvm/runtime/disco/builtin.h:34-154]`, `[src/relax/op/ccl/ccl.cc:34-181]`, `[tests/python/relax/test_transform_legalize_ops_ccl.py:29-140]()`*

---

## IPC Allreduce Rewriting and Custom CUDA IPC

To optimize multi-GPU training and inference performance within a single node, Disco supports custom CUDA Inter-Process Communication (IPC) allreduce kernels [python/tvm/relax/transform/ipc_allreduce_rewrite.py:17-19]().

### CUDA IPC Memory Object
`CUDAIPCMemoryObj` manages raw GPU data pointers across peer processes via CUDA IPC handles, along with lightweight fine-grained synchronization barriers (`barrier_in`, `barrier_out`) [include/tvm/runtime/disco/cuda_ipc_memory.h:41-75]().

```mermaid
graph TD
    subgraph "CUDAIPCMemoryObj (include/tvm/runtime/disco/cuda_ipc_memory.h)"
        RemoteData["remote_data (std::vector<void*>)"]
        BarIn["barrier_in (std::vector<void*>)"]
        BarOut["barrier_out (std::vector<void*>)"]
        Flag["barrier_flag (int)"]
    end

    RemoteData -- "Points to peer GPU IPC ptrs" --> PeerGPU["Peer Worker GPU Memory"]
    BarIn -- "Synchronizes inputs" --> PeerGPU
    BarOut -- "Synchronizes outputs" --> PeerGPU
```
*Sources: `[include/tvm/runtime/disco/cuda_ipc_memory.h:41-75]()`*

### The `IPCAllReduceRewrite` Pass
The `IPCAllReduceRewrite` Relax pass inspects the IR module for global tensor allocations used in all-reduce operations [python/tvm/relax/transform/ipc_allreduce_rewrite.py:30-106](). 
1. **Scope Promotion**: Rewrites standard global tensor allocations (`relax.builtin.alloc_tensor`) to use `"ipc_memory"` storage scope [python/tvm/relax/transform/ipc_allreduce_rewrite.py:108-115]().
2. **Call Rewriting**: Replaces standard `runtime.disco.allreduce` external calls with specialized custom allreduce kernels (`runtime.disco.cuda_ipc.custom_allreduce`) using one-shot or two-shot reduction strategies [python/tvm/relax/transform/ipc_allreduce_rewrite.py:117-123]().

*Sources: `[include/tvm/runtime/disco/cuda_ipc_memory.h:41-99]`, `[python/tvm/relax/transform/ipc_allreduce_rewrite.py:30-150]()`*

---

## Sharded Model Loading and Ecosystem Integration

Disco provides specialized utilities like `ShardLoader` to load partitioned model checkpoints (e.g., in MLC-LLM tensor cache format) directly into distributed worker memory [tests/python/disco/test_loader.py:18-118](). Custom sharding functions (`shard_dim_0`, `shard_dim_1`, `shard_qkv_0`) can be registered globally via `tvm_ffi.register_global_func` to slice and distribute weights across workers during initialization [tests/python/disco/test_loader.py:65-109](). Furthermore, Disco integrates deeply with FlashInfer and Paged KV Caches to execute distributed attention and transformer decode loops across worker groups [tests/python/disco/test_loader.py:151-196]().

*Sources: `[tests/python/disco/test_loader.py:18-196]()`*

---

# Page: Java Runtime (TVM4J)

# Java Runtime (TVM4J)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android_rpc/README.md](apps/android_rpc/README.md)
- [apps/android_rpc/app/src/main/AndroidManifest.xml](apps/android_rpc/app/src/main/AndroidManifest.xml)
- [apps/android_rpc/app/src/main/jni/Android.mk](apps/android_rpc/app/src/main/jni/Android.mk)
- [jvm/README.md](jvm/README.md)
- [jvm/native/linux-x86_64/pom.xml](jvm/native/linux-x86_64/pom.xml)
- [jvm/native/osx-x86_64/pom.xml](jvm/native/osx-x86_64/pom.xml)
- [jvm/pom.xml](jvm/pom.xml)
- [tests/scripts/task_java_unittest.sh](tests/scripts/task_java_unittest.sh)

</details>



The Java Runtime for TVM, known as **TVM4J**, provides a Java frontend to the TVM runtime environment. It enables Java applications to load compiled TVM modules, manage tensors on various devices (CPU, GPU, etc.), and execute functions through the TVM PackedFunc interface. TVM4J also includes a Java-based RPC server, allowing Java-enabled devices (such as Android) to participate in TVM's remote execution and cross-compilation workflows.

## Architecture Overview

TVM4J is structured as a multi-module Maven project that bridges the Java Virtual Machine (JVM) with the TVM C++ runtime using the Java Native Interface (JNI). It relies on the core TVM runtime libraries along with `tvm-tirx` and `tvm-ffi` dependency paths [jvm/pom.xml:45-51]().

### Project Structure
The project is organized into several modules to handle core logic, native bindings, and platform-specific packaging [jvm/pom.xml:54-58]():
*   **`core`**: Contains all Java API interfaces (`Module`, `Function`, `Tensor`, `Device`, etc.) [jvm/README.md:39-40]().
*   **`native`**: Compiles the JNI shared libraries using the installed TIRx and FFI headers and native C++ implementations [jvm/README.md:41-42]().
*   **`assembly`**: Assembles Java interfaces, the JNI library, and the TVM runtime library into a packaged distribution [jvm/README.md:43-45]().

**Java-to-C++ JNI Invocation Path**
```mermaid
graph TD
    subgraph "Java Space (JVM)"
        A["JavaApplication"] --> B["org.apache.tvm.Module"]
        B --> C["org.apache.tvm.Function"]
        C --> D["org.apache.tvm.LibInfo"]
    end

    subgraph "Native Space (C++)"
        D -- "JNI_OnLoad" --> E["org_apache_tvm_native_c_api.cc"]
        E --> F["tvm::runtime::Module"]
        F --> G["tvm::runtime::PackedFunc"]
        G --> H["tvm::runtime::NDArray"]
    end
```
Sources: [jvm/pom.xml:45-58](), [jvm/README.md:37-45](), [jvm/native/linux-x86_64/pom.xml:53-73]()

## Key APIs and Classes

TVM4J mirrors the TVM C++ runtime API to provide a consistent experience for developers interacting with tensors, modules, and functions.

| Java Class | C++ Equivalent | Purpose |
| :--- | :--- | :--- |
| `org.apache.tvm.TVMValue` | `TVMValue` | Union type for passing arguments across the JNI boundary [jvm/README.md:79-86](). |
| `org.apache.tvm.Module` | `tvm::runtime::Module` | Container for compiled functions and parameters [jvm/README.md:113](). |
| `org.apache.tvm.Function` | `tvm::runtime::PackedFunc` | Type-erased function invokable from Java [jvm/README.md:79](). |
| `org.apache.tvm.Tensor` | `tvm::runtime::NDArray` | Multi-dimensional tensor managed by TVM's device API [jvm/README.md:118](). |
| `org.apache.tvm.Device` | `DLDevice` | Represents the execution device (e.g., CPU, CUDA) [jvm/README.md:115](). |

### Function Conversion and Registration
Java callbacks can be wrapped and exposed as TVM PackedFunc equivalents via `Function.convertFunc` [jvm/README.md:79](). Argument types and return values are marshaled dynamically through `TVMValue` arrays.

Sources: [jvm/README.md:78-96]()

## JNI Bindings and Native Library Loading

The native module builds platform-specific shared libraries (`.so` for Linux [jvm/native/linux-x86_64/pom.xml:38](), `.jnilib` for macOS [jvm/native/osx-x86_64/pom.xml:38]()). During the Maven build process, `maven-compiler-plugin` parses `org.apache.tvm.LibInfo.java` to generate JNI C headers (`org_apache_tvm_LibInfo.h`, renamed to `org_apache_tvm_native_c_api.h`) [jvm/native/linux-x86_64/pom.xml:53-97]().

### Compilation Flags and Linker Options
The native-maven-plugin compiles `org_apache_tvm_native_c_api.cc` using C++17 standards [jvm/native/linux-x86_64/pom.xml:117](), linking against `libtvm_runtime` [jvm/native/linux-x86_64/pom.xml:131]() and including headers from TVM, `tvm-ffi` [jvm/native/linux-x86_64/pom.xml:120-122](), and the JDK include directories [jvm/native/linux-x86_64/pom.xml:123-124]().

Sources: [jvm/native/linux-x86_64/pom.xml:50-137](), [jvm/native/osx-x86_64/pom.xml:50-144]()

## Java RPC Server and Android Integration

TVM4J includes an RPC server implementation supporting standalone socket servers and proxy connections [jvm/README.md:134-155](). This infrastructure is heavily utilized in mobile environments such as Android [apps/android_rpc/README.md:19-21]().

**Android RPC Runtime Stack**
```mermaid
graph LR
    subgraph "Android Application"
        A["org.apache.tvm.tvmrpc.RPCProcessor"] --> B["tvm4j_runtime_packed"]
    end

    subgraph "Native Runtime (C++)"
        B --> C["tvm::runtime::Registry"]
        B --> D["OpenCLModule / VulkanModule"]
        B --> E["RPCSessionEndpoint"]
    end
```
Sources: [apps/android_rpc/app/src/main/jni/Android.mk:47](), [apps/android_rpc/README.md:75-82]()

### Android NDK Build
The Android application builds a packed JNI library (`tvm4j_runtime_packed`) via `Android.mk` [apps/android_rpc/app/src/main/jni/Android.mk:47](), incorporating DLPack, `tvm-ffi`, and `tvm-tirx` headers alongside optional OpenCL support [apps/android_rpc/app/src/main/jni/Android.mk:39-44]().

Sources: [apps/android_rpc/app/src/main/AndroidManifest.xml:22-58](), [apps/android_rpc/app/src/main/jni/Android.mk:1-61]()

---

# Page: Runtime Contrib Modules

# Runtime Contrib Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/modules/contrib/BLAS.cmake](cmake/modules/contrib/BLAS.cmake)
- [cmake/modules/contrib/CoreML.cmake](cmake/modules/contrib/CoreML.cmake)
- [cmake/modules/contrib/DNNL.cmake](cmake/modules/contrib/DNNL.cmake)
- [cmake/modules/contrib/ExampleNPU.cmake](cmake/modules/contrib/ExampleNPU.cmake)
- [cmake/modules/contrib/NNAPI.cmake](cmake/modules/contrib/NNAPI.cmake)
- [cmake/modules/contrib/Random.cmake](cmake/modules/contrib/Random.cmake)
- [cmake/modules/contrib/Sort.cmake](cmake/modules/contrib/Sort.cmake)
- [cmake/modules/contrib/TensorRT.cmake](cmake/modules/contrib/TensorRT.cmake)
- [python/tvm/contrib/pickle_memoize.py](python/tvm/contrib/pickle_memoize.py)
- [src/relax/backend/contrib/dnnl/codegen.cc](src/relax/backend/contrib/dnnl/codegen.cc)
- [src/runtime/extra/contrib/random/mt_random_engine.cc](src/runtime/extra/contrib/random/mt_random_engine.cc)
- [tests/python/contrib/pickle_memoize_script.py](tests/python/contrib/pickle_memoize_script.py)
- [tests/python/contrib/test_memoize.py](tests/python/contrib/test_memoize.py)
- [tests/python/contrib/test_random.py](tests/python/contrib/test_random.py)
- [tests/python/contrib/test_rpc_proxy.py](tests/python/contrib/test_rpc_proxy.py)
- [tests/python/contrib/test_rpc_tracker.py](tests/python/contrib/test_rpc_tracker.py)
- [tests/python/relax/test_codegen_dnnl.py](tests/python/relax/test_codegen_dnnl.py)

</details>



## Purpose and Scope
This document details TVM's runtime extra contribution modules located in `src/runtime/extra/contrib/` and `python/tvm/contrib/`. These optional runtime extensions provide specialized functionalities such as high-performance pseudo-random number generation (`mt_random_engine.cc`), BLAS and vendor hardware library dispatchers (`cblas.cc`, `dnnl.cc`), JSON-based graph runtimes for Bring-Your-Own-Codegen (BYOC) frameworks (`dnnl_json_runtime.cc`), and utility decorators like pickle memoization (`pickle_memoize.py`). They are compiled into auxiliary runtime libraries such as `libtvm_runtime_extra` [cmake/modules/contrib/DNNL.cmake:35-35] to keep the core TVM runtime lightweight.

---

## 1. Random Engine Contrib Module
The random engine contrib module implements pseudo-random number generation directly at the runtime layer, supporting parallel filling and statistical distributions (`uniform`, `normal`, `randint`) over `DLTensor` structures [src/runtime/extra/contrib/random/mt_random_engine.cc:38-143].

The C++ core is structured around the `RandomEngine` class, which wraps `std::mt19937` and provides methods for CPU and device tensor filling [src/runtime/extra/contrib/random/mt_random_engine.cc:41-143]. Python bindings expose these capabilities via `tvm.contrib.random` [tests/python/contrib/test_random.py:31-31].

```mermaid
graph TD
    A["PythonAPI: tvm.contrib.random"] -->|"randint / uniform / normal"| B["Global PackedFunc: tvm.contrib.random.random_fill"]
    B -->|"Executes"| C["RandomEngine [src/runtime/extra/contrib/random/mt_random_engine.cc:41]"]
    C -->|"CPU Dispatch"| D["std::uniform_real_distribution / std::normal_distribution"]
    C -->|"Device Dispatch"| E["CopyFromTo CPU Buffer -> DLTensor"]
    D -->|"Mutates"| F["DLTensor Data Buffer"]
    E -->|"Mutates"| F
```
*Sources: `src/runtime/extra/contrib/random/mt_random_engine.cc:38-143`, `tests/python/contrib/test_random.py:25-58`*

- **`RandomEngine::SampleUniform`**: Draws values from $\text{Uniform}(\text{low}, \text{high})$ for contiguous float32 tensors on CPU [src/runtime/extra/contrib/random/mt_random_engine.cc:74-93].
- **`RandomEngine::SampleNormal`**: Draws values from $\text{Normal}(\text{loc}, \text{scale}^2)$ [src/runtime/extra/contrib/random/mt_random_engine.cc:98-117].
- **`RandomEngine::RandomFill`**: Fills tensor buffers with bounded values (1.0 to 10.0) supporting sub-byte and standard scalar types, handling multithreaded fallback on devices via temporary CPU buffers [src/runtime/extra/contrib/random/mt_random_engine.cc:119-142].

Sources: `src/runtime/extra/contrib/random/mt_random_engine.cc:1-228`, `tests/python/contrib/test_random.py:1-203`

---

## 2. JSON Runtime Infrastructure
For BYOC backends such as Intel DNNL, NVIDIA TensorRT, NNAPI, and Example NPU, TVM provides a JSON-based execution runtime infrastructure [cmake/modules/contrib/DNNL.cmake:32-36, cmake/modules/contrib/TensorRT.cmake:62-63, cmake/modules/contrib/ExampleNPU.cmake:44-44]. This allows serialized JSON graph graphs containing external operator weights and structure to be instantiated and executed natively within the TVM runtime environment.

```mermaid
graph TD
    sub-graph-CodeEntitySpace["Code Entity Space"]
    A["RunCodegen Pass"] -->|"Generates JSON + Lib"| B["Graph Executor Module"]
    B -->|"Loads"| C["DNNLJSONRuntime [src/runtime/extra/contrib/dnnl/dnnl_json_runtime.cc]"]
    C -->|"Parses Graph"| D["DNNL Engine [src/runtime/extra/contrib/dnnl/dnnl.cc]"]
    D -->|"Invokes"| E["EXTERN_LIBRARY_DNNL libdnnl.so"]
```
*Sources: `cmake/modules/contrib/DNNL.cmake:26-36`, `tests/python/relax/test_codegen_dnnl.py:68-79`*

- **JSON Runtime Configuration**: CMake modules define `USE_JSON_RUNTIME=1` compile definitions when bundling external acceleration libraries [cmake/modules/contrib/DNNL.cmake:32-32].
- **DNNL JSON Runtime**: `src/runtime/extra/contrib/dnnl/dnnl_json_runtime.cc` manages node inputs, outputs, and operator mapping from the JSON representation to DNNL primitives (`dnnl::convolution`, `dnnl::relu`).

Sources: `cmake/modules/contrib/DNNL.cmake:1-67`, `cmake/modules/contrib/TensorRT.cmake:1-64`, `cmake/modules/contrib/ExampleNPU.cmake:1-46`, `cmake/modules/contrib/NNAPI.cmake:1-45`, `tests/python/relax/test_codegen_dnnl.py:1-99`

---

## 3. Library Dispatch Helpers and BLAS Integrations
TVM provides drop-in wrappers and object libraries for vendor BLAS engines (OpenBLAS, Apple Accelerate, Intel MKL) and hardware runtimes (CoreML) [cmake/modules/contrib/BLAS.cmake:18-72, cmake/modules/contrib/CoreML.cmake:18-27]. These dispatchers map TVM packed function calls to highly optimized native routines.

```mermaid
graph TD
    sub-graph-CodeEntitySpace["Code Entity Space"]
    A["PackedFunc API Call"] -->|"Dispatches to"| B["tvm_blas_objs [cmake/modules/contrib/BLAS.cmake:20]"]
    B -->|"Links"| C["src/runtime/extra/contrib/cblas/cblas.cc"]
    C -->|"Calls"| D["BLAS_LIBRARY openblas / Accelerate / mkl_rt"]
    E["CoreML Codegen"] -->|"Compiles"| F["tvm_coreml_objs [cmake/modules/contrib/CoreML.cmake:23]"]
    F -->|"Links"| G["src/runtime/extra/contrib/coreml/*.mm"]
    G -->|"Invokes"| H["CoreML.framework Foundation.framework"]
```
*Sources: `cmake/modules/contrib/BLAS.cmake:18-72`, `cmake/modules/contrib/CoreML.cmake:18-27`*

- **CBLAS Integration**: `src/runtime/extra/contrib/cblas/cblas.cc` registers global PackedFunc bindings for SGEMM, GEMV, and other BLAS Level 1/2/3 operations.
- **Intel MKL Support**: `src/runtime/extra/contrib/cblas/mkl.cc` integrates Intel MKL routines under `USE_MKL_BLAS=1` [cmake/modules/contrib/BLAS.cmake:54-71].
- **CoreML Objective-C++ Runtime**: `src/runtime/extra/contrib/coreml/` bridges compiled CoreML model packages into the TVM execution flow using Apple's native frameworks [cmake/modules/contrib/CoreML.cmake:18-27].

Sources: `cmake/modules/contrib/BLAS.cmake:1-72`, `cmake/modules/contrib/CoreML.cmake:1-27`, `src/runtime/extra/contrib/cblas/cblas.cc`

---

## 4. Utility Contrib Modules: Pickle Memoization
To assist with caching expensive compilation test cases and intermediate operator evaluation artifacts, TVM provides `tvm.contrib.pickle_memoize` [python/tvm/contrib/pickle_memoize.py:18-144].

- **`Cache` Class**: Manages file-backed dictionary stores under the XDG cache directory (`~/.cache/tvm/pkl_memoize_py{version}/`) [python/tvm/contrib/pickle_memoize.py:33-89].
- **`memoize` Decorator**: Intercepts positional calls to decorated Python functions, validates argument types against `(str, int, float, tuple)`, checks cache existence, and serializes results using `pickle.dump` with `HIGHEST_PROTOCOL` at program exit via an `atexit` hook [python/tvm/contrib/pickle_memoize.py:91-144].

Sources: `python/tvm/contrib/pickle_memoize.py:1-144`, `tests/python/contrib/test_memoize.py:1-129`

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [python/tvm/base.py](python/tvm/base.py)
- [python/tvm/libinfo.py](python/tvm/libinfo.py)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/webgpu.ts](web/src/webgpu.ts)

</details>



This page provides an overview of TVM's development infrastructure, including the build system, packaging, CI/CD pipelines, Docker environments, testing frameworks, documentation systems, and project governance. 

For information about runtime systems, see [Runtime Systems](#7). For details about specific build targets and code generation backends, see [Code Generation and Backends](#6).

---

## 8.1 Build System and Packaging

TVM uses CMake as its cross-platform build system and integrates with `scikit-build-core` and Python packaging via `pyproject.toml`. The build configuration combines traditional C++ build options with modern packaging standards, separating core dependencies like the standalone `apache-tvm-tirx` package from parent extensions such as `tvm_compiler` and `tvm_runtime_extra` loaded via `python/tvm/base.py` [python/tvm/base.py:26-45]() and `python/tvm/libinfo.py` [python/tvm/libinfo.py:37-56]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        CMakeLists["CMakeLists.txt"]
        PyProject["pyproject.toml"]
        LibInfo["python/tvm/libinfo.py"]
        BasePy["python/tvm/base.py"]
    end
    
    subgraph "Natural Language Space"
        Build["Build Configuration & Targets"]
        Packaging["scikit-build-core & Wheels"]
        LibraryLoading["Shared Library Resolution"]
    end
    
    CMakeLists --> Build
    PyProject --> Packaging
    LibInfo --> LibraryLoading
    BasePy --> LibraryLoading
```

**Sources:** [CMakeLists.txt:1-144](), [pyproject.toml:1-53](), [python/tvm/libinfo.py:37-56](), [python/tvm/base.py:26-45]()

For details, see [Build System and Packaging](#8.1).

---

## 8.2 CI/CD Pipeline

The CI/CD infrastructure orchestrates automated build, test, and lint validations across various hardware targets and operating systems using GitHub Actions and Jenkins pipelines. Helper scripts and tools coordinate status checks, test runs, and static code linting.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CMakeScript["CMakeLists.txt"]
        PyProjectConfig["pyproject.toml"]
    end
    
    subgraph "Natural Language Space"
        GitHubActions["GitHub Actions Workflows"]
        Jenkins["Jenkins Generated Pipelines"]
        Lint["Lint & Static Analysis"]
    end
    
    CMakeScript --> GitHubActions
    PyProjectConfig --> Jenkins
```

**Sources:** [CMakeLists.txt:1-144](), [pyproject.toml:1-88]()

For details, see [CI/CD Pipeline](#8.2).

---

## 8.3 Docker Images and Dev Environments

TVM provides reproducible development and testing environments through Dockerfiles located in `docker/`, covering CPU, GPU, ARM, and WebAssembly targets. These images package essential toolchains like LLVM, frameworks, and vendor SDKs, complemented by WebGPU and WebAssembly runtime definitions.

```mermaid
graph TB
    subgraph "Code Entity Space"
        WebPkg["web/package.json"]
        WebGPU["web/src/webgpu.ts"]
    end
    
    subgraph "Natural Language Space"
        DevEnvs["Container Dev Environments"]
        WasmRuntime["WebAssembly & WebGPU Runtimes"]
    end
    
    WebPkg --> WasmRuntime
    WebGPU --> WasmRuntime
```

**Sources:** [web/package.json:1-31](), [web/src/webgpu.ts:50-60]()

For details, see [Docker Images and Dev Environments](#8.3).

---

## 8.4 Testing Infrastructure

TVM relies on `pytest` conventions, custom test markers, and comprehensive C++ unit tests to maintain code quality. The `tests/` directory layout organizes tests by component, supporting parallel execution, GoogleTest suites, and nightly regression checks configured via `pyproject.toml` [pyproject.toml:161-171]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        PytestConfig["pyproject.toml"]
        CMakeConfig["CMakeLists.txt"]
    end
    
    subgraph "Natural Language Space"
        PytestHelpers["pytest Conventions & Helpers"]
        CppTests["C++ GoogleTest / Sanity Tests"]
    end
    
    PytestConfig --> PytestHelpers
    CMakeConfig --> CppTests
```

**Sources:** [pyproject.toml:161-171](), [CMakeLists.txt:42]()

For details, see [Testing Infrastructure](#8.4).

---

## 8.5 Documentation System

Documentation generation is driven by Sphinx configurations (`docs/conf.py`), `sphinx-gallery` tutorials, and multi-language API references. The system automates building API documentation for Python, C++, Java, and TypeScript components using tools like TypeDoc configured in `web/package.json` [web/package.json:25]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        PackageJson["web/package.json"]
    end
    
    subgraph "Natural Language Space"
        SphinxDocs["Sphinx & Gallery Tutorials"]
        ApiLayout["API Reference Generation"]
    end
    
    PackageJson --> ApiLayout
```

**Sources:** [web/package.json:25]()

For details, see [Documentation System](#8.5).

---

## 8.6 Community and Governance

TVM operates under the Apache Software Foundation governance model. This infrastructure manages contributor workflows, code review standards, commit guidelines, submodules (`.gitmodules`), and licensing terms (`LICENSE`) tracked via project rosters and policy documents.

```mermaid
graph LR
    subgraph "Code Entity Space"
        LicenseFile["LICENSE"]
        GitModules[".gitmodules"]
    end
    
    subgraph "Natural Language Space"
        Governance["Apache Governance & Contributors"]
        ReleaseProcess["Release & Review Guidelines"]
    end
    
    LicenseFile --> Governance
    GitModules --> ReleaseProcess
```

**Sources:** [LICENSE:1-125](), [.gitmodules:1-12]()

For details, see [Community and Governance](#8.6).

---

For details on specific child pages, refer to:
- [Build System and Packaging](#8.1)
- [CI/CD Pipeline](#8.2)
- [Docker Images and Dev Environments](#8.3)
- [Testing Infrastructure](#8.4)
- [Documentation System](#8.5)
- [Community and Governance](#8.6)

---

# Page: Build System and Packaging

# Build System and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [apps/cpp_rpc/CMakeLists.txt](apps/cpp_rpc/CMakeLists.txt)
- [apps/cpp_rpc/README.md](apps/cpp_rpc/README.md)
- [ci/README.md](ci/README.md)
- [ci/jenkins/generated/common.groovy](ci/jenkins/generated/common.groovy)
- [cmake/modules/RuntimeExtra.cmake](cmake/modules/RuntimeExtra.cmake)
- [cmake/modules/contrib/CUDA.cmake](cmake/modules/contrib/CUDA.cmake)
- [cmake/modules/contrib/ROCM.cmake](cmake/modules/contrib/ROCM.cmake)
- [cmake/utils/CCache.cmake](cmake/utils/CCache.cmake)
- [cmake/utils/Library.cmake](cmake/utils/Library.cmake)
- [cmake/utils/Utils.cmake](cmake/utils/Utils.cmake)
- [docs/contribute/ci.rst](docs/contribute/ci.rst)
- [docs/contribute/code_guide.rst](docs/contribute/code_guide.rst)
- [docs/contribute/document.rst](docs/contribute/document.rst)
- [docs/contribute/pull_request.rst](docs/contribute/pull_request.rst)
- [docs/install/from_source.rst](docs/install/from_source.rst)
- [pyproject.toml](pyproject.toml)
- [python/tvm/base.py](python/tvm/base.py)
- [python/tvm/libinfo.py](python/tvm/libinfo.py)
- [tests/cpp/CMakeLists.txt](tests/cpp/CMakeLists.txt)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/webgpu.ts](web/src/webgpu.ts)

</details>



## Overview and Architecture

The Apache TVM build system and packaging infrastructure orchestrates the cross-platform compilation of the C++ compiler core, runtime modules, hardware backends, and Python bindings. The build system is anchored on CMake [CMakeLists.txt:18-22]() and integrates with `scikit-build-core` and `pyproject.toml` for modern Python wheel packaging [pyproject.toml:18-25](). TVM pins the standalone Apache TIRx compiler and core runtime in `3rdparty/tvm-tirx`, building either against a local submodule checkout or an installed package [CMakeLists.txt:87-91](), [docs/install/from_source.rst:95-98]().

Sources: [CMakeLists.txt:18-22](), [CMakeLists.txt:87-91](), [docs/install/from_source.rst:95-98](), [pyproject.toml:18-25]()

### Build and Packaging Architecture

```mermaid
graph TB
    subgraph "Source_Layout"
        CMakeRoot["CMakeLists.txt"]
        PyProject["pyproject.toml"]
        SubTirx["3rdparty/tvm-tirx"]
    end

    subgraph "Configuration_and_Build"
        UtilsCMake["cmake/utils/Utils.cmake<br/>tvm_option()"]
        ModulesDir["cmake/modules/"]
        BuildLib["build/lib/"]
    end

    subgraph "Python_Layer"
        LibInfo["python/tvm/libinfo.py<br/>package_lib_paths()"]
        ScikitBuild["scikit_build_core.build<br/>Wheel Packaging"]
    end

    CMakeRoot --> UtilsCMake
    CMakeRoot --> ModulesDir
    PyProject --> ScikitBuild
    SubTirx --> CMakeRoot
    ModulesDir --> BuildLib
    BuildLib --> LibInfo
```

Sources: [CMakeLists.txt:1-144](), [pyproject.toml:18-25](), [python/tvm/libinfo.py:37-56]()

## CMakeLists.txt Targets and Configuration Options

The primary configuration entry point is [CMakeLists.txt:1-144](), which defines boolean switches and typed cache settings uniformly via the `tvm_option` function [CMakeLists.txt:26-32](). Options control RPC support [CMakeLists.txt:36-38](), symbol visibility hiding [CMakeLists.txt:41](), BLAS/MKL/DNNL mathematical libraries [CMakeLists.txt:48-50](), hardware accelerators (CUDA, ROCM, NCCL, CUTLASS, vLLM) [CMakeLists.txt:57-68](), and external codegen/runtime backends (CoreML, TensorRT, NNAPI, CLML) [CMakeLists.txt:72-80]().

Executables and helper utilities such as `tvm_rpc` are configured via dedicated CMake files like [apps/cpp_rpc/CMakeLists.txt:16-18](), linking against core runtime and FFI targets [apps/cpp_rpc/CMakeLists.txt:51-59]().

Sources: [CMakeLists.txt:26-80](), [apps/cpp_rpc/CMakeLists.txt:16-59]()

### Build Targets & Code Entities

```mermaid
graph LR
    subgraph "CMake_Targets"
        TVMRpc["tvm_rpc<br/>(apps/cpp_rpc/CMakeLists.txt)"]
        RuntimeCuda["tvm_runtime_cuda<br/>(cmake/modules/CUDA.cmake)"]
        RuntimeExtra["tvm_runtime_extra<br/>(CMakeLists.txt)"]
    end

    subgraph "Dependencies"
        TVMFFI["tvm_ffi::shared"]
        TirxCore["tvm_tirx / tvm_runtime::shared"]
    end

    TVMRpc --> TVMFFI
    TVMRpc --> TirxCore
    RuntimeCuda --> TirxCore
    RuntimeExtra --> TVMFFI
```

Sources: [CMakeLists.txt:103-134](), [apps/cpp_rpc/CMakeLists.txt:51-59]()

## CMake Modules and Utility Macros

TVM modularizes its build logic under `cmake/modules/` and helper macros under `cmake/utils/`. The build system supports building against an installed `apache-tvm-tirx` package or a local source tree [CMakeLists.txt:87-91](). When configured to use an installed TIRx package, `find_package(tvm_tirx CONFIG REQUIRED)` locates the package configuration via Python execution (`tvm_tirx.config --cmakedir`) [CMakeLists.txt:103-110](), and discovers sidecar runtime backend libraries (`cuda`, `rocm`, `opencl`, `vulkan`, `metal`) [CMakeLists.txt:123-133]().

Sources: [CMakeLists.txt:87-133]()

## Python Packaging with pyproject.toml and scikit-build-core

Python packaging is defined in [pyproject.toml:1-205](), which uses `scikit-build-core` as the build backend [pyproject.toml:18-25](). The `[build-system]` block requires `scikit-build-core>=0.11`, `setuptools-scm>=8`, and the core `apache-tvm-tirx` dependency [pyproject.toml:20-24](). 

`setuptools_scm` automatically derives the package version from the latest Git tag, writing it to `python/tvm/_version.py` [pyproject.toml:29-31](), [pyproject.toml:150-159](). The `[tool.scikit-build.cmake.define]` section configures CMake defaults such as `TVM_BUILD_PYTHON_MODULE=ON` and `TVM_USE_INSTALLED_TIRX=ON` [pyproject.toml:144-149]().

Sources: [pyproject.toml:18-159]()

## Library Loading and Path Resolution

Python bindings locate shared libraries using [python/tvm/libinfo.py:1-99](). The module determines search paths through `package_lib_paths()` [python/tvm/libinfo.py:37-56](), which checks:
1. The `TVM_LIBRARY_PATH` environment variable (taking highest priority) [python/tvm/libinfo.py:49-50]().
2. The wheel install layout: `python/tvm/lib/` [python/tvm/libinfo.py:52]().
3. In-tree developer build layouts: `<worktree>/build/lib/` and `<worktree>/lib/` [python/tvm/libinfo.py:53-54]().

`find_libtvm_runtime_extra()` resolves `libtvm_runtime_extra` via `tvm_ffi` library lookup [python/tvm/libinfo.py:59-77](), and `find_include_path()` locates the C++ header search directory [python/tvm/libinfo.py:80-90]().

Sources: [python/tvm/libinfo.py:37-90]()

## Wheel Publishing and Installation Workflows

Building and installing TVM from source or building wheels involves configuring CMake with `-DTVM_BUILD_PYTHON_MODULE=ON` and invoking `pip` [docs/install/from_source.rst:113-180](). For editable or direct local installations, users can install requirements and install the package without build isolation via `pip install --no-build-isolation` [docs/install/from_source.rst:172-180]().

Sources: [docs/install/from_source.rst:113-180]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-wheel-for-publish/action.yml](.github/actions/build-wheel-for-publish/action.yml)
- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/publish_wheel.yml](.github/workflows/publish_wheel.yml)
- [.github/workflows/tvmbot.yml](.github/workflows/tvmbot.yml)
- [ci/jenkins/docker-images.ini](ci/jenkins/docker-images.ini)
- [ci/jenkins/generated/arm_jenkinsfile.groovy](ci/jenkins/generated/arm_jenkinsfile.groovy)
- [ci/jenkins/generated/cpu_jenkinsfile.groovy](ci/jenkins/generated/cpu_jenkinsfile.groovy)
- [ci/jenkins/generated/docker_jenkinsfile.groovy](ci/jenkins/generated/docker_jenkinsfile.groovy)
- [ci/jenkins/generated/gpu_jenkinsfile.groovy](ci/jenkins/generated/gpu_jenkinsfile.groovy)
- [ci/jenkins/generated/wasm_jenkinsfile.groovy](ci/jenkins/generated/wasm_jenkinsfile.groovy)
- [ci/wheel/manylinux_build_libtvm_runtime_cuda.sh](ci/wheel/manylinux_build_libtvm_runtime_cuda.sh)
- [ci/wheel/windows_build_libtvm_runtime_cuda.bat](ci/wheel/windows_build_libtvm_runtime_cuda.bat)
- [docs/README.md](docs/README.md)
- [docs/conf.py](docs/conf.py)
- [tests/lint/check_file_type.py](tests/lint/check_file_type.py)
- [tests/python/ci/test_ci.py](tests/python/ci/test_ci.py)
- [tests/python/ci/test_tvmbot.py](tests/python/ci/test_tvmbot.py)
- [tests/scripts/setup-pytest-env.sh](tests/scripts/setup-pytest-env.sh)
- [tests/scripts/task_python_docs.sh](tests/scripts/task_python_docs.sh)
- [tests/scripts/task_python_unittest.sh](tests/scripts/task_python_unittest.sh)
- [tests/scripts/task_python_unittest_gpuonly.sh](tests/scripts/task_python_unittest_gpuonly.sh)

</details>



## Purpose and Scope

This document describes TVM's continuous integration and continuous deployment (CI/CD) infrastructure. The CI/CD pipeline validates code changes, builds TVM across multiple platforms, runs test suites, and ensures code quality. The system uses a primary Jenkins-based infrastructure with Docker-isolated build environments, supplemented by GitHub Actions workflows for macOS and Windows validation.

For information about the CMake build system that the CI/CD pipeline orchestrates, see [Build System and Packaging](#8.1). For information about TVM's community contribution process, see [Testing Infrastructure](#8.4).

---

## System Architecture

The TVM CI/CD system consists of several interconnected components: a template-based Jenkinsfile generator, a suite of specialized Docker images, platform-specific build configurations, and a pytest-based testing environment managed via shell task scripts.

### CI/CD Component Architecture

```mermaid
graph TB
    subgraph "Source Templates"
        TemplateDir["ci/jenkins/templates/"]
        JenkinsTemplates["*_jenkinsfile.groovy.j2"]
    end
    
    subgraph "Generation System"
        GenerateScript["ci/jenkins/generate.py"]
        Jinja2["Jinja2TemplateEngine"]
    end
    
    subgraph "Generated Artifacts"
        GeneratedDir["ci/jenkins/generated/"]
        ArmJenkins["arm_jenkinsfile.groovy"]
        GpuJenkins["gpu_jenkinsfile.groovy"]
        CpuJenkins["cpu_jenkinsfile.groovy"]
        ImageINI["ci/jenkins/docker-images.ini"]
    end
    
    subgraph "Environment Infrastructure"
        DockerCPU["docker/Dockerfile.ci_cpu"]
        DockerGPU["docker/Dockerfile.ci_gpu"]
        BashWrapper["docker/bash.sh"]
    end
    
    subgraph "Execution Platforms"
        Jenkins["JenkinsCIPrimary"]
        GitHubActions[".github/workflows/main.yml"]
    end
    
    JenkinsTemplates --> GenerateScript
    GenerateScript --> Jinja2
    Jinja2 --> ArmJenkins
    Jinja2 --> GpuJenkins
    Jinja2 --> CpuJenkins
    ArmJenkins --> GeneratedDir
    GpuJenkins --> GeneratedDir
    CpuJenkins --> GeneratedDir
    
    DockerCPU --> Jenkins
    DockerGPU --> Jenkins
    ImageINI --> Jenkins
    BashWrapper --> Jenkins
    GitHubActions --> DockerCPU
    
    style GenerateScript fill:none
    style ArmJenkins fill:none
    style Jenkins fill:none
```

**Sources:** [ci/jenkins/generate.py:1-44](), [ci/jenkins/docker-images.ini:1-24](), [.github/workflows/main.yml:1-37](), [docker/bash.sh:1-36]()

---

## Docker Infrastructure

TVM relies heavily on Docker to provide reproducible, isolated build and test environments. Each major platform (CPU, GPU, ARM, WASM) has a dedicated Docker image.

### Docker Image Definitions

Images are defined in `docker/` and managed via tags in `ci/jenkins/docker-images.ini`.

| Image Identifier | Dockerfile | Key Capabilities |
|------------------|------------|------------------|
| `ci_cpu` | `docker/Dockerfile.ci_cpu` | Ubuntu 24.04, LLVM, DNNL, TensorFlow, JAX, sccache [ci/jenkins/docker-images.ini:22]() |
| `ci_gpu` | `docker/Dockerfile.ci_gpu` | CUDA 12.8, cuDNN, Vulkan, ROCm, TensorRT, PyTorch, sccache [ci/jenkins/docker-images.ini:23]() |
| `ci_arm` | `docker/Dockerfile.ci_arm` | AArch64, LLVM, TensorFlow, PyTorch, sccache [ci/jenkins/docker-images.ini:21]() |
| `ci_wasm` | `docker/Dockerfile.ci_wasm` | Emscripten toolchain for WebAssembly [ci/jenkins/docker-images.ini:24]() |

### Image Configuration and Versioning

The `ci/jenkins/docker-images.ini` file serves as the single source of truth for image tags used in Jenkins pipelines [ci/jenkins/docker-images.ini:19-24]().

```ini
[jenkins]
ci_tag: 20260705-142349-cfb98e93
ci_arm: tlcpack/ci-arm:%(ci_tag)s
ci_cpu: tlcpack/ci-cpu:%(ci_tag)s
ci_gpu: tlcpack/ci-gpu:%(ci_tag)s
ci_wasm: tlcpack/ci-wasm:%(ci_tag)s
```

**Sources:** [ci/jenkins/docker-images.ini:1-24]()

---

## GitHub Actions Workflows

While Jenkins runs the heavy Linux and GPU testing matrix, GitHub Actions (`.github/workflows/main.yml`) handles native macOS and Windows builds, compiling `apache-tvm-tirx` and TVM Python wheels and executing sanity tests [package:.github/workflows/main.yml:1-37]().

### MacOS and Windows Build Pipeline

```mermaid
graph TD
    subgraph "Workflow Execution"
        Checkout["actions/checkout@v6.0.2"]
        SetupAction[".github/actions/setup"]
        DetectEnv[".github/actions/detect-env-vars"]
        BuildTirx["pip wheel 3rdparty/tvm-tirx"]
        BuildTVM["pip wheel root package"]
        TestStep["python -m pytest"]
    end

    Checkout --> SetupAction
    SetupAction --> DetectEnv
    DetectEnv --> BuildTirx
    BuildTirx --> BuildTVM
    BuildTVM --> TestStep
```

On macOS (`runs-on: macOS-latest`), the workflow builds the next-generation kernel DSL `tvm-tirx` with Metal and LLVM support, installs the generated wheels, and executes core compiler and runtime tests [package:.github/workflows/main.yml:41-95](). Similarly, the Windows job (`runs-on: windows-latest`) builds both components using `scikit-build-core` and executes pytest suites [package:.github/workflows/main.yml:96-136]().

**Sources:** [.github/workflows/main.yml:1-135]()

---

## Jenkins Generated Pipelines and Deployment

Jenkins pipelines are generated from Groovy templates using `ci/jenkins/generate.py`. They orchestrate multi-stage builds, tests, documentation generation, and deployment.

### Generated Pipeline Structure

The generated pipelines—such as `arm_jenkinsfile.groovy`, `gpu_jenkinsfile.groovy`, `cpu_jenkinsfile.groovy`, and `wasm_jenkinsfile.groovy`—structure execution into distinct phases:

1. **Build Stage**: Allocates nodes (e.g., `CPU-SPOT`, `ARM-GRAVITON3-SPOT`), initializes Docker containers via `ci.docker_init()`, compiles binaries, and uploads wheel artifacts (`dist/*.whl`) [ci/jenkins/generated/arm_jenkinsfile.groovy:30-46](), [ci/jenkins/generated/gpu_jenkinsfile.groovy:32-56]().
2. **Test Stage**: Runs parallel test suites including GPU unit tests, Java unit tests (`task_java_unittest.sh`), and documentation generation (`task_python_docs.sh`) [ci/jenkins/generated/gpu_jenkinsfile.groovy:58-97]().
3. **Deploy Stage**: Handles automatic documentation deployment to `apache/tvm-site` and Docker image tagging/pushing to Amazon ECR and Docker Hub (`tlcpackstaging` / `tlcpack`) [ci/jenkins/generated/gpu_jenkinsfile.groovy:99-160](), [ci/jenkins/generated/docker_jenkinsfile.groovy:32-179]().

```mermaid
graph LR
    subgraph "Pipeline Stages"
        Build["BuildStage"]
        Test["TestStage"]
        Deploy["DeployStage"]
    end

    subgraph "Generated Groovy Scripts"
        ArmFile["arm_jenkinsfile.groovy"]
        GpuFile["gpu_jenkinsfile.groovy"]
        DockerFile["docker_jenkinsfile.groovy"]
    end

    ArmFile --> Build
    GpuFile --> Build
    GpuFile --> Test
    GpuFile --> Deploy
    DockerFile --> Deploy
```

**Sources:** [ci/jenkins/generated/arm_jenkinsfile.groovy:1-46](), [ci/jenkins/generated/gpu_jenkinsfile.groovy:31-160](), [ci/jenkins/generated/docker_jenkinsfile.groovy:32-179]()

---

## Test Scripts and Pytest Execution Environment

Test suites within CI containers are invoked using standardized shell wrappers that configure environment variables, setup junit XML reports, and handle test reruns.

### Pytest Environment Setup (`setup-pytest-env.sh`)

The `tests/scripts/setup-pytest-env.sh` script configures paths and provides the `run_pytest` helper function [tests/scripts/setup-pytest-env.sh:29-50]():
- **Path Configuration**: Sets `PYTHONPATH` to include `3rdparty/tvm-tirx/python` and `python`, and points `TVM_TIRX_LIBRARY_PATH` to `build/lib` [tests/scripts/setup-pytest-env.sh:29-32]().
- **JUnit Reporting**: Automatically outputs XML test results into `${TVM_PYTEST_RESULT_DIR}` [tests/scripts/setup-pytest-env.sh:33-34]().
- **Retry Mechanism**: Automatically appends `--reruns=3` if pytest supports the reruns plugin [tests/scripts/setup-pytest-env.sh:71-76]().

### Documentation Build and Precheck (`task_python_docs.sh`)

Documentation generation is governed by `tests/scripts/task_python_docs.sh`, which runs Sphinx prechecks, builds HTML documentation, runs Doxygen for C++, Javadocs for Java, and TypeDoc for WebAssembly [tests/scripts/task_python_docs.sh:1-172](). 

It filters non-critical warnings using a comprehensive `IGNORED_WARNINGS` array to ensure strict warning enforcement on core documentation changes [tests/scripts/task_python_docs.sh:63-95]().

**Sources:** [tests/scripts/setup-pytest-env.sh:1-99](), [tests/scripts/task_python_docs.sh:1-181]()

---

## Lint Checks and CI Validation

Before functional testing executes, the CI suite enforces strict file type policies and validates its own automation scripts.

### File Type Validation (`check_file_type.py`)

The `tests/lint/check_file_type.py` script ensures that no unauthorized binary files are committed to the repository [tests/lint/check_file_type.py:17-158](). It uses an explicit whitelist of allowed extensions (`ALLOW_EXTENSION`), allowed file names (`ALLOW_FILE_NAME`), and specific release files (`ALLOW_SPECIFIC_FILE`) [tests/lint/check_file_type.py:24-96]().

```python
# Allowed extensions excerpt from tests/lint/check_file_type.py
ALLOW_EXTENSION = {
    "cc", "c", "h", "cu", "cuh", "java", "gradle", "py", "pyi",
    "cmake", "toml", "yml", "yaml", "json", "md", "rst", "html", "ipynb"
}
```

### CI Logic Testing (`test_ci.py`)

The `tests/python/ci/test_ci.py` module tests CI helper utilities, such as `git_skip_ci.py`, using a temporary git repository wrapper (`TempGit`) [tests/python/ci/test_ci.py:31-184](). It verifies that commit messages containing `[skip ci]` correctly bypass CI execution on non-main branches while ensuring changes on `main` are never skipped [tests/python/ci/test_ci.py:94-158]().

### CI Concept to Code Mapping

```mermaid
graph LR
    subgraph "Natural Language Concept"
        SkipLogic["Skip CI on PR title or commit"]
        FileTypePolicy["Block unauthorized binary checkins"]
        TestExecution["Run Pytest with JUnit and Reruns"]
    end

    subgraph "Code Entity Space"
        GitSkip["tests/python/ci/test_ci.py:test_skip_ci"]
        FileCheck["tests/lint/check_file_type.py:filename_allowed"]
        PytestEnv["tests/scripts/setup-pytest-env.sh:run_pytest"]
    end

    SkipLogic === GitSkip
    FileTypePolicy === FileCheck
    TestExecution === PytestEnv

    style GitSkip fill:none
    style FileCheck fill:none
    style PytestEnv fill:none
```

**Sources:** [tests/lint/check_file_type.py:24-158](), [tests/python/ci/test_ci.py:31-184](), [tests/scripts/setup-pytest-env.sh:50-99]()

---

# Page: Docker Images and Dev Environments

# Docker Images and Dev Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docker/Dockerfile.ci_arm](docker/Dockerfile.ci_arm)
- [docker/Dockerfile.ci_cpu](docker/Dockerfile.ci_cpu)
- [docker/Dockerfile.ci_gpu](docker/Dockerfile.ci_gpu)
- [docker/Dockerfile.ci_wasm](docker/Dockerfile.ci_wasm)
- [docker/README.md](docker/README.md)
- [docker/bash.sh](docker/bash.sh)
- [docker/build.sh](docker/build.sh)
- [docker/dev_common.sh](docker/dev_common.sh)
- [docker/install/ubuntu_install_core.sh](docker/install/ubuntu_install_core.sh)
- [docker/install/ubuntu_install_jax.sh](docker/install/ubuntu_install_jax.sh)
- [docker/install/ubuntu_install_llvm.sh](docker/install/ubuntu_install_llvm.sh)
- [docker/install/ubuntu_install_onnx.sh](docker/install/ubuntu_install_onnx.sh)
- [docker/install/ubuntu_install_python.sh](docker/install/ubuntu_install_python.sh)
- [docker/install/ubuntu_install_python_package.sh](docker/install/ubuntu_install_python_package.sh)
- [docker/install/ubuntu_install_rocm.sh](docker/install/ubuntu_install_rocm.sh)
- [docker/install/ubuntu_install_sphinx.sh](docker/install/ubuntu_install_sphinx.sh)
- [docker/install/ubuntu_install_tensorflow.sh](docker/install/ubuntu_install_tensorflow.sh)
- [docker/install/ubuntu_install_tensorflow_aarch64.sh](docker/install/ubuntu_install_tensorflow_aarch64.sh)
- [docker/install/ubuntu_install_tflite.sh](docker/install/ubuntu_install_tflite.sh)
- [docker/install/ubuntu_install_vulkan.sh](docker/install/ubuntu_install_vulkan.sh)
- [docker/with_the_same_user](docker/with_the_same_user)

</details>



This page documents the containerized development infrastructure, Dockerfiles, and execution wrapper scripts used for Apache TVM's continuous integration (CI/CD) and local developer environments. The container infrastructure ensures reproducible builds, consistent toolchain versions (such as LLVM, CUDA, and Python packages), and isolated execution across various target architectures (`ci_cpu`, `ci_gpu`, `ci_arm`, `ci_wasm`).

---

## 1. Dockerfile Specifications and Base Environments

TVM provides specialized Dockerfiles under the `docker/` directory to build environment images targeting different hardware accelerators and runtime environments. 

### CPU and GPU CI Environments
* **`docker/Dockerfile.ci_cpu`**: Built on `ubuntu:24.04` [docker/Dockerfile.ci_cpu:19-19] and installs `uv` as the fast Python package manager [docker/Dockerfile.ci_cpu:20-20], core build utilities via `ubuntu_install_core.sh` [docker/Dockerfile.ci_cpu:30-31], CMake [docker/Dockerfile.ci_cpu:33-34], GoogleTest [docker/Dockerfile.ci_cpu:36-37], LLVM [docker/Dockerfile.ci_cpu:56-57], DNNL [docker/Dockerfile.ci_cpu:59-60], XGBoost for MetaSchedule [docker/Dockerfile.ci_cpu:63-64], TensorFlow/TFLite/JAX/ONNX/PyTorch dependencies [docker/Dockerfile.ci_cpu:67-89], and Arm AArch64 Architecture Envelope Model (AEM) binaries [docker/Dockerfile.ci_cpu:91-94].
* **`docker/Dockerfile.ci_gpu`**: Built on `nvidia/cuda:12.8.1-cudnn-devel-ubuntu24.04` [docker/Dockerfile.ci_gpu:20-20]. It configures NVIDIA GPG keys [docker/Dockerfile.ci_gpu:28-28], timezone settings [docker/Dockerfile.ci_gpu:34-35], CMake, GoogleTest [docker/Dockerfile.ci_gpu:43-44], a dedicated Python virtual environment at `/venv/apache-tvm-py3.10` managed by `uv` [docker/Dockerfile.ci_gpu:50-55], LLVM [docker/Dockerfile.ci_gpu:60-61], OpenCL [docker/Dockerfile.ci_gpu:63-64], CUDA Python bindings [docker/Dockerfile.ci_gpu:69-70], Sphinx documentation generation dependencies [docker/Dockerfile.ci_gpu:72-73], Java and Node.js runtimes [docker/Dockerfile.ci_gpu:78-82], ROCm support [docker/Dockerfile.ci_gpu:84-85], CoreML [docker/Dockerfile.ci_gpu:88-89], and deep learning frameworks (TensorFlow, JAX, PyTorch/ONNX, TFLite, DGL, NNEF) [docker/Dockerfile.ci_gpu:91-108]. Vulkan SDK, XGBoost, `sccache`, and oneDNN are also installed [docker/Dockerfile.ci_gpu:111-125].

### ARM and WebAssembly Environments
* **`docker/Dockerfile.ci_arm`**: Configures an ARM-oriented cross-compilation and testing environment on Ubuntu 24.04 [docker/Dockerfile.ci_arm:21-21], integrating `sccache` [docker/Dockerfile.ci_arm:44-45], LLVM [docker/Dockerfile.ci_arm:48-49], a Python 3.10 virtual environment [docker/Dockerfile.ci_arm:55-60], AArch64 TensorFlow binaries [docker/Dockerfile.ci_arm:66-67], TFLite, PyTorch/ONNX, and XGBoost [docker/Dockerfile.ci_arm:69-79].

```mermaid
graph TD
    sub5["Dockerfile.ci_cpu"] -->|Installs| bs5["ubuntu_install_core.sh"]
    sub5 -->|Installs| py5["Python 3.10 & uv"]
    sub5 -->|Installs| ml5["TensorFlow / ONNX / JAX"]

    sub6["Dockerfile.ci_gpu"] -->|CUDA 12.8 Base| cuda6["nvidia/cuda:12.8.1-cudnn-devel"]
    sub6 -->|Installs| llvm6["ubuntu_install_llvm.sh"]
    sub6 -->|Installs| py6["ubuntu_install_python_package.sh"]
    sub6 -->|Installs| fr6["TensorFlow / PyTorch / TensorRT"]

    sub7["Dockerfile.ci_arm"] -->|Ubuntu 24.04 Base| arm7["ubuntu_install_tensorflow_aarch64.sh"]
    sub7 -->|Installs| xg7["ubuntu_install_xgboost.sh"]

    classDef default fill:#f5f5f5,stroke:#333,stroke-width:1px;
```
*Sources: `docker/Dockerfile.ci_cpu`, `docker/Dockerfile.ci_gpu`, `docker/Dockerfile.ci_arm`*

---

## 2. Software Installation and Framework Scripts

Modular installation scripts located in `docker/install/` handle the configuration of compilers, package managers, and machine learning frameworks.

### Python Packages and Core Infrastructure
* **`docker/install/ubuntu_install_core.sh`**: Updates apt repositories and installs essential build utilities including `g++`, `gdb`, `git`, `ninja-build`, `libopenblas-dev`, `libcurl4-openssl-dev`, and `pkg-config` [docker/install/ubuntu_install_core.sh:26-47].
* **`docker/install/ubuntu_install_python_package.sh`**: Upgrades and installs foundational Python tools and scientific packages via `uv pip install`:
  ```bash
  uv pip install --upgrade \
      "Pygments~=2.19" \
      "cloudpickle~=3.1" \
      "cython~=3.0" \
      "mypy~=1.15" \
      numpy==1.26.* \
      "orderedset~=2.0" \
      "packaging~=25.0" \
      Pillow==12.1.1 \
      "psutil~=7.0" \
      "pytest~=8.3" \
      "pytest-xdist~=3.6" \
      pytest-rerunfailures==16.1 \
      "requests~=2.32" \
      "scipy~=1.13" \
      "Jinja2~=3.1" \
      "six~=1.17" \
      "tornado~=6.4" \
      "ml_dtypes~=0.5" \
      mlc-z3-static==4.16.0
  ```
  It also installs `apache-tvm-ffi-orcjit` without dependencies to provide JIT execution support [docker/install/ubuntu_install_python_package.sh:45-47].

### Deep Learning Frameworks and Parsers
* **`docker/install/ubuntu_install_onnx.sh`**: Installs `onnx`, `onnxruntime`, and `onnxoptimizer`, along with PyTorch and TorchVision (with optional CUDA support depending on the `${DEVICE}` argument) [docker/install/ubuntu_install_onnx.sh:30-44].
* **`docker/install/ubuntu_install_tensorflow.sh`**: Installs `tensorflow==2.19.0` [docker/install/ubuntu_install_tensorflow.sh:23-23].
* **`docker/install/ubuntu_install_tflite.sh`**: Clones and builds Google FlatBuffers (`v24.3.25`), compiles the TensorFlow Lite static library from source with XNNPACK configuration options, and generates Python bindings from `schema.fbs` [docker/install/ubuntu_install_tflite.sh:28-94].
* **`docker/install/ubuntu_install_sphinx.sh`**: Sets up documentation tooling including Sphinx (`8.1.3`), `sphinx-gallery`, `sphinx-book-theme`, `matplotlib`, and `docutils` [docker/install/ubuntu_install_sphinx.sh:23-33].

```mermaid
graph TD
    scriptCore["ubuntu_install_core.sh"] -->|Apt Packages| aptDeps["g++, cmake, ninja, openblas"]
    scriptPy["ubuntu_install_python_package.sh"] -->|uv pip install| pyPkgs["numpy, scipy, pytest, cython"]
    scriptOnnx["ubuntu_install_onnx.sh"] -->|Installs| onnxPkg["onnx, onnxruntime, torch"]
    scriptTf["ubuntu_install_tensorflow.sh"] -->|Installs| tfPkg["tensorflow==2.19.0"]
    scriptTflite["ubuntu_install_tflite.sh"] -->|Builds| flatBuffers["flatbuffers & libtensorflow-lite.a"]

    classDef default fill:#f5f5f5,stroke:#333,stroke-width:1px;
```
*Sources: `docker/install/ubuntu_install_core.sh`, `docker/install/ubuntu_install_python_package.sh`, `docker/install/ubuntu_install_onnx.sh`, `docker/install/ubuntu_install_tensorflow.sh`, `docker/install/ubuntu_install_tflite.sh`, `docker/install/ubuntu_install_sphinx.sh`*

---

## 3. Workflow Scripts and Execution Infrastructure

TVM provides wrapper scripts to build containers and execute tasks within them while preserving local user permissions and workspace mounts.

### Build and Execution Workflows
* **`docker/build.sh`**: Parses container types (e.g., `ci_cpu`, `ci_gpu`), manages image tagging [docker/build.sh:72-76], configures caching rules via `--cache-from` [docker/build.sh:108-115], detects NVIDIA runtime environments to assign `--gpus all` or `nvidia-docker` [docker/build.sh:164-174], and builds the final Docker image spec (`DOCKER_IMG_SPEC`) [docker/build.sh:200].
* **`docker/bash.sh`**: Starts interactive shells or runs non-interactive commands inside containers [docker/bash.sh:30-34]. It handles repository mounting [docker/bash.sh:64-68], rootless Docker daemon detection via `detect_rootless()` [docker/install/... or docker/bash.sh:195-211], and arbitrary bind mounts via `TVM_DEV_DOCKER_MOUNTS` [docker/bash.sh:173-180].
* **`docker/with_the_same_user`**: A wrapper script called during container execution that mirrors the host user's UID and GID inside the container [docker/with_the_same_user:20-24, 45-55]. It creates matching user and group entries, adds the user to `sudo` and `video` groups [docker/with_the_same_user:56-62], and uses `sudo -u` to execute tasks under the host user identity with preserved environment variables (`PATH`, `PYTHONPATH`, `CUDA_VISIBLE_DEVICES`) [docker/with_the_same_user:73-81].

```mermaid
sequenceDiagram
    participant User as Developer
    participant BashSh as docker/bash.sh
    participant BuildSh as docker/build.sh
    participant Docker as Docker Daemon
    participant SameUser as docker/with_the_same_user

    User->>BuildSh: docker/build.sh ci_cpu
    BuildSh->>Docker: docker build -t tvm.ci_cpu:latest
    User->>BashSh: docker/bash.sh ci_cpu
    BashSh->>Docker: docker run --rm -it tvm.ci_cpu:latest
    Docker->>SameUser: Invoke entrypoint with UID/GID matching
    SameUser->>User: Spawn shell with identical user permissions & mounted repo
```
*Sources: `docker/build.sh`, `docker/bash.sh`, `docker/with_the_same_user`*

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-wheel-for-publish/action.yml](.github/actions/build-wheel-for-publish/action.yml)
- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/publish_wheel.yml](.github/workflows/publish_wheel.yml)
- [.github/workflows/tvmbot.yml](.github/workflows/tvmbot.yml)
- [ci/wheel/manylinux_build_libtvm_runtime_cuda.sh](ci/wheel/manylinux_build_libtvm_runtime_cuda.sh)
- [ci/wheel/windows_build_libtvm_runtime_cuda.bat](ci/wheel/windows_build_libtvm_runtime_cuda.bat)
- [docs/README.md](docs/README.md)
- [docs/conf.py](docs/conf.py)
- [python/tvm/exec/disco_worker.py](python/tvm/exec/disco_worker.py)
- [python/tvm/testing/__init__.py](python/tvm/testing/__init__.py)
- [src/relax/transform/dead_code_elimination.cc](src/relax/transform/dead_code_elimination.cc)
- [tests/python/ci/test_tvmbot.py](tests/python/ci/test_tvmbot.py)
- [tests/python/disco/test_callback.py](tests/python/disco/test_callback.py)
- [tests/python/relax/conftest.py](tests/python/relax/conftest.py)
- [tests/python/relax/test_transform_dead_code_elimination.py](tests/python/relax/test_transform_dead_code_elimination.py)
- [tests/scripts/setup-pytest-env.sh](tests/scripts/setup-pytest-env.sh)
- [tests/scripts/task_python_docs.sh](tests/scripts/task_python_docs.sh)
- [tests/scripts/task_python_unittest.sh](tests/scripts/task_python_unittest.sh)
- [tests/scripts/task_python_unittest_gpuonly.sh](tests/scripts/task_python_unittest_gpuonly.sh)

</details>



The testing infrastructure of Apache TVM encompasses Python-based unit and integration tests using `pytest`, C++ unit tests, test environment bootstrapping scripts, and CI/CD execution pipelines. This page details the layout of the `tests/` directory, pytest configuration and helper utilities (`tvm.testing`), C++ testing patterns, and continuous integration workflows.

---

## 1. Test Directory Layout

TVM separates Python tests, C++ tests, and execution scripts across the repository root and subdirectories. Python tests are primarily organized by subsystem under `tests/python/` and within third-party extensions like `3rdparty/tvm-tirx/tests/python/`.

- `tests/python/relax/`: Contains test suites for the Relax graph IR, optimization passes (e.g., dead code elimination, operator fusion), and execution.
- `tests/python/tir/` or `3rdparty/tvm-tirx/tests/python/`: Houses TensorIR and TIRx kernel DSL tests, codegen tests (LLVM, Metal, CUDA), and runtime validation.
- `tests/cpp/`: Holds C++ unit tests testing core runtime, graph executor, and data structures using GoogleTest (GTest).
- `tests/scripts/`: Contains orchestration scripts for setting up the test environment (`setup-pytest-env.sh`) and running test suites (`task_python_unittest.sh`).

```mermaid
graph TD
    Root["TVM Repository Root"] --> TestsDir["tests/"]
    TestsDir --> PyTests["python/"]
    TestsDir --> CppTests["cpp/"]
    TestsDir --> Scripts["scripts/"]
    
    PyTests --> RelaxTests["relax/ (IR, passes, VM)"]
    PyTests --> TIRTests["tir/ / tvm-tirx/tests/python/"]
    
    Scripts --> SetupEnv["setup-pytest-env.sh"]
    Scripts --> UnitScript["task_python_unittest.sh"]

    subtype Root,TestsDir,PyTests,CppTests,Scripts,RelaxTests,TIRTests,SetupEnv,UnitScript box
```
*Sources: `tests/scripts/setup-pytest-env.sh:29-33`, `tests/scripts/task_python_unittest.sh:22-25`*

---

## 2. Pytest Conventions and Environment Configuration

Python testing relies heavily on `pytest` combined with environment bootstrap routines that configure Python paths, compilation libraries, and parallel test splitting.

### Test Environment Setup (`setup-pytest-env.sh`)
The script `tests/scripts/setup-pytest-env.sh` prepares the test environment by exporting essential path variables and defining the `run_pytest()` wrapper function:
- `TVM_PATH`: Points to the repository root directory [tests/scripts/setup-pytest-env.sh:29]().
- `PYTHONPATH`: Prepends `3rdparty/tvm-tirx/python` and `python` [tests/scripts/setup-pytest-env.sh:30]().
- `TVM_TIRX_LIBRARY_PATH`: Points to compiled C++ library artifacts in `build/lib` [tests/scripts/setup-pytest-env.sh:31]().
- `run_pytest()`: Configures JUnit XML output destinations under `TVM_PYTEST_RESULT_DIR`, applies automatic reruns (`--reruns=3`), and runs `pytest` with specified arguments [tests/scripts/setup-pytest-env.sh:50-99]().

### Test Execution Script (`task_python_unittest.sh`)
Default unit test execution is orchestrated via `tests/scripts/task_python_unittest.sh`, which invokes `pytest` across Relax and TIR modules with automatic worker detection (`-n auto`) and faulthandler timeouts [tests/scripts/task_python_unittest.sh:19-25]().

```mermaid
sequenceDiagram
    participant CI as "CI / Bash"
    participant Setup as "setup-pytest-env.sh"
    participant Runner as "run_pytest()"
    participant Pytest as "python3 -m pytest"

    CI->>Setup: Source environment variables
    Note over Setup: Sets PYTHONPATH, TVM_PATH, TVM_TIRX_LIBRARY_PATH
    CI->>Runner: Call run_pytest("suite_name", [args])
    Note over Runner: Configures --junit-xml, --reruns=3, -n=parallelism
    Runner->>Pytest: Execute pytest with options
    Pytest--Return: Exit code & JUnit XML results
```
*Sources: `tests/scripts/setup-pytest-env.sh:50-99`, `tests/scripts/task_python_unittest.sh:19-25`*

---

## 3. Test Helpers and Utilities (`tvm.testing`)

The `tvm.testing` package supplies decorators, assertions, and device enablement checks used across Python test suites.

- **Device Enablement**: Modules import helpers such as `tvm.testing.device_enabled` to conditionally skip or execute hardware-specific tests (e.g., CUDA, Metal, OpenCL) [python/tvm/testing/__init__.py:19-20]().
- **Structural Equality Verification**: Pass and transformation tests typically compare transformed IRModules against expected structures using `tvm_tirx.ir.assert_structural_equal` [tests/python/relax/test_transform_dead_code_elimination.py:31-33]().

```mermaid
graph TD
    TestFile["tests/python/relax/test_transform_dead_code_elimination.py"] --> Verify["verify(input, expected)"]
    Verify --> StructuralEqual["tvm_tirx.ir.assert_structural_equal"]
    TestFile --> TestingPkg["tvm.testing"]
    TestingPkg --> DeviceEnv["tvm.testing.device_enabled"]
```
*Sources: `python/tvm/testing/__init__.py:1-21`, `tests/python/relax/test_transform_dead_code_elimination.py:31-33`*

---

## 4. C++ Tests and Framework Integration

C++ components (such as runtime modules, container classes, and PackedFunc mechanics) are tested using GoogleTest (GTest). 
- C++ test targets are compiled via CMake when testing is enabled (`-DBUILD_TESTING=ON`).
- Binaries are output to the `build/` directory and executed directly or through CTest integrations during local builds and CI validation phases.

*Sources: `.github/workflows/main.yml:63-64`, `tests/scripts/setup-pytest-env.sh:31`*

---

## 5. CI/CD Execution Pipelines

Continuous integration pipelines invoke tests across multiple operating systems (macOS, Windows, Linux) via GitHub Actions and Jenkins configurations.

- **GitHub Actions Workflows**: `.github/workflows/main.yml` defines jobs for macOS and Windows that build wheels for `apache-tvm-tirx` and `tvm`, install testing dependencies (such as `ml_dtypes`, `apache-tvm-ffi-orcjit`), and run targeted pytest suites [pkg/github/workflows/main.yml:41-136]().
- **Documentation and Docstring Tests**: Documentation builds incorporate pre-checks via `tests/scripts/task_python_docs.sh`, ensuring that Sphinx-gallery example scripts execute correctly without raising unhandled warnings or runtime faults [tests/scripts/task_python_docs.sh:44-53,134-137]().

```mermaid
graph LR
    GHWorkflow[".github/workflows/main.yml"] --> BuildWheels["Build TIRx & TVM Wheels"]
    BuildWheels --> InstallWheels["Install via pip --no-deps"]
    InstallWheels --> PytestRun["Run Pytest Suites (LLVM, Metal, Runtime)"]
    PytestRun --> TestMinimal["test_minimal.py / test_allreduce.py"]
```
*Sources: `.github/workflows/main.yml:53-95`*

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-wheel-for-publish/action.yml](.github/actions/build-wheel-for-publish/action.yml)
- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/publish_wheel.yml](.github/workflows/publish_wheel.yml)
- [.github/workflows/tvmbot.yml](.github/workflows/tvmbot.yml)
- [apps/ios_rpc/README.md](apps/ios_rpc/README.md)
- [apps/ios_rpc/tvmrpc/RPCServer.mm](apps/ios_rpc/tvmrpc/RPCServer.mm)
- [ci/wheel/manylinux_build_libtvm_runtime_cuda.sh](ci/wheel/manylinux_build_libtvm_runtime_cuda.sh)
- [ci/wheel/windows_build_libtvm_runtime_cuda.bat](ci/wheel/windows_build_libtvm_runtime_cuda.bat)
- [docs/README.md](docs/README.md)
- [docs/arch/runtimes/vulkan.rst](docs/arch/runtimes/vulkan.rst)
- [docs/conf.py](docs/conf.py)
- [docs/deep_dive/tensor_ir/index.rst](docs/deep_dive/tensor_ir/index.rst)
- [docs/deep_dive/tensor_ir/tutorials/dlight_gpu_scheduling.py](docs/deep_dive/tensor_ir/tutorials/dlight_gpu_scheduling.py)
- [docs/deep_dive/tensor_ir/tutorials/meta_schedule.py](docs/deep_dive/tensor_ir/tutorials/meta_schedule.py)
- [docs/errors.rst](docs/errors.rst)
- [docs/how_to/tutorials/import_model.py](docs/how_to/tutorials/import_model.py)
- [docs/index.rst](docs/index.rst)
- [docs/reference/api/python/contrib.rst](docs/reference/api/python/contrib.rst)
- [docs/reference/api/python/index.rst](docs/reference/api/python/index.rst)
- [docs/reference/api/python/support.rst](docs/reference/api/python/support.rst)
- [python/tvm/s_tir/tensor_intrin/arm_cpu.py](python/tvm/s_tir/tensor_intrin/arm_cpu.py)
- [python/tvm/s_tir/tensor_intrin/riscv_cpu.py](python/tvm/s_tir/tensor_intrin/riscv_cpu.py)
- [tests/python/ci/test_tvmbot.py](tests/python/ci/test_tvmbot.py)
- [tests/scripts/setup-pytest-env.sh](tests/scripts/setup-pytest-env.sh)
- [tests/scripts/task_python_docs.sh](tests/scripts/task_python_docs.sh)
- [tests/scripts/task_python_unittest.sh](tests/scripts/task_python_unittest.sh)
- [tests/scripts/task_python_unittest_gpuonly.sh](tests/scripts/task_python_unittest_gpuonly.sh)

</details>



## Purpose and Scope

The Documentation System encompasses TVM's Sphinx-based documentation infrastructure, including API reference generation, tutorial galleries, build orchestration, and quality validation. This system generates documentation for multiple languages (Python, C++, Java, TypeScript) and includes executable tutorials that demonstrate TVM's capabilities.

Sources: [docs/conf.py:1-46](), [tests/scripts/task_python_docs.sh:1-181]()

## Documentation Architecture

The TVM documentation system is built on Sphinx with extensions for multiple programming languages and tutorial execution. The system generates four distinct documentation types that are merged into a unified documentation website.

Title: Documentation Data Flow
```mermaid
graph TB
    subgraph Sources["Documentation Sources"]
        RST["reStructuredText Files<br/>*.rst"]
        PyTutorials["Python Tutorials<br/>get_started/tutorials<br/>how_to/tutorials"]
        PyAPI["Python Source<br/>python/tvm/**/*.py"]
        CppSource["C++ Source<br/>include/**/*.h<br/>src/**/*.cc"]
        JavaSource["Java Source<br/>jvm/**/*.java"]
        TSSource["TypeScript Source<br/>web/**/*.ts"]
    end
    
    subgraph BuildTools["Build Tools"]
        Sphinx["Sphinx<br/>docs/conf.py"]
        SphinxGallery["sphinx-gallery<br/>Tutorial Execution"]
        Doxygen["Doxygen<br/>docs/Doxyfile"]
        Javadoc["Maven Javadoc"]
        TypeDoc["TypeDoc<br/>npm typedoc"]
    end
    
    subgraph BuildScript["Build Orchestration"]
        TaskScript["task_python_docs.sh"]
        Precheck["sphinx_precheck()<br/>Fast-fail validation"]
        WarningCheck["check_sphinx_warnings()<br/>Quality enforcement"]
    end
    
    subgraph Output["Output (docs/_build/html)"]
        PyDocs["Python API Docs"]
        Tutorials["Tutorial Gallery"]
        CppDocs["reference/api/doxygen"]
        JavaDocs["reference/api/javadoc"]
        TSDocs["reference/api/typedoc"]
    end
    
    RST --> Sphinx
    PyTutorials --> SphinxGallery
    PyAPI --> Sphinx
    SphinxGallery --> Sphinx
    
    CppSource --> Doxygen
    JavaSource --> Javadoc
    TSSource --> TypeDoc
    
    TaskScript --> Precheck
    Precheck --> Sphinx
    Sphinx --> WarningCheck
    WarningCheck --> PyDocs
    WarningCheck --> Tutorials
    
    TaskScript --> Doxygen
    TaskScript --> Javadoc
    TaskScript --> TypeDoc
    
    Doxygen --> CppDocs
    Javadoc --> JavaDocs
    TypeDoc --> TSDocs
    
    PyDocs --> FinalDocs["_docs/ (tarball)"]
    Tutorials --> FinalDocs
    CppDocs --> FinalDocs
    JavaDocs --> FinalDocs
    TSDocs --> FinalDocs
```

Sources: [docs/conf.py:1-46](), [tests/scripts/task_python_docs.sh:1-181]()

## Sphinx Configuration System

The core documentation configuration is managed through `docs/conf.py`, which configures Sphinx and its extensions. This file implements custom monkey patches to enhance `sphinx-gallery` behavior for TVM's specific needs, such as Google Colab integration.

### Core Configuration Components

| Component | Purpose | Key Settings |
|-----------|---------|--------------|
| Project Metadata | Basic project information | `project = "tvm"`, `author = "Apache Software Foundation"` [docs/conf.py:58-60]() |
| Version Management | Git-based versioning | `tvm.__version__` [docs/conf.py:72]() |
| Environment | Flag for documentation build | `os.environ["TVM_BUILD_DOC"] = "1"` [docs/conf.py:63]() |
| Path Injection | Adding TVM to Python path | `sys.path.insert(0, ... / "docs")` [docs/conf.py:53]() |

Sources: [docs/conf.py:53-74]()

### Monkey Patch System

TVM implements custom monkey patches to modify `sphinx-gallery` behavior. These are applied via the `monkey_patch` decorator [docs/conf.py:76-91]().

Title: Sphinx-Gallery Monkey Patch Architecture
```mermaid
graph TB
    subgraph Patches["monkey_patch() Logic"]
        SplitPatch["split_code_and_text_blocks<br/>Expose CURRENT_FILE_CONF"]
        SavePatch["save_rst_example<br/>Customize COLAB_HTML_HEADER"]
        Rst2MdPatch["rst2md<br/>Support include/comment directives"]
    end
    
    subgraph GlobalState["Global Build State"]
        FileConf["CURRENT_FILE_CONF"]
        ColabBase["COLAB_URL_BASE"]
    end
    
    subgraph Output["Generated Artifacts"]
        RST_OUT["Tutorial .rst files"]
    end
    
    SplitPatch --> FileConf
    SavePatch --> ColabBase
    ColabBase --> RST_OUT
```

Sources: [docs/conf.py:76-107](), [docs/conf.py:142-172](), [docs/conf.py:179-223]()

The patches perform the following functions:
- `split_code_and_text_blocks`: Captures file-level configuration into a global `CURRENT_FILE_CONF` [docs/conf.py:97-107]().
- `save_rst_example`: Injects a custom header `COLAB_HTML_HEADER` [docs/conf.py:111-128]() into the generated reStructuredText for tutorials [docs/conf.py:142-172]().
- `rst2md`: Extends the standard converter to handle `.. include::` and comment directives for better notebook rendering [docs/conf.py:179-223]().

Sources: [docs/conf.py:76-223]()

## Build Process and Orchestration

The documentation build is orchestrated by `tests/scripts/task_python_docs.sh`, which implements a multi-stage build process with quality validation.

### Build Pipeline Stages

1. **Environment Setup**: Configures thread bindings, cleans output directories, and sets `PYTHONPATH` [tests/scripts/task_python_docs.sh:21-42]().
2. **Sphinx Precheck**: Runs a fast-fail build with `TVM_TUTORIAL_EXEC_PATTERN=none` to check for syntax and structure errors without executing code [tests/scripts/task_python_docs.sh:44-53]().
3. **Full Sphinx Build**: Executes `make htmldepoly` which runs tutorials and generates the HTML site [tests/scripts/task_python_docs.sh:132-137]().
4. **Language-Specific API Docs**:
   - **C++**: Runs `doxygen docs/Doxyfile` [tests/scripts/task_python_docs.sh:151]().
   - **Java**: Runs `mvn javadoc:javadoc` [tests/scripts/task_python_docs.sh:155]().
   - **TypeScript**: Runs `npm run typedoc` [tests/scripts/task_python_docs.sh:158-161]().
5. **Final Assembly**: Moves all outputs into a single `_docs` directory and creates a `docs.tgz` tarball [tests/scripts/task_python_docs.sh:164-178]().

Sources: [tests/scripts/task_python_docs.sh:21-181]()

### Warning Validation System

The build process enforces documentation quality by checking for warnings. The `check_sphinx_warnings` function [tests/scripts/task_python_docs.sh:99-111]() filters the log against a list of `IGNORED_WARNINGS` [tests/scripts/task_python_docs.sh:63-95]().

Ignored categories include:
- Framework-specific warnings (`tensorflow`, `pytorch`, `Keras`) [tests/scripts/task_python_docs.sh:67-71]().
- Known AutoTVM tuning warnings [tests/scripts/task_python_docs.sh:77-83]().
- Specific tutorial toctree warnings [tests/scripts/task_python_docs.sh:94]().

Sources: [tests/scripts/task_python_docs.sh:63-111]()

## API Reference Layout

The API reference structure is defined in reStructuredText index files under `docs/reference/api/python/index.rst`, organizing Python modules into logical groups such as `tvm`, `tvm.runtime`, `tvm.relax`, `tvm.s_tir`, `tvm.script`, `tvm.te`, and `tvm.s_tir.meta_schedule` [docs/reference/api/python/index.rst:21-91]().

Sources: [docs/reference/api/python/index.rst:1-92]()

## Contribution Guidelines and Local Development

Contributors can build documentation locally using either native tooling or Docker containers as documented in `docs/README.md` [docs/README.md:1-212]().

### Local Build with Docker
```bash
docker/bash.sh --env IS_LOCAL=1 \
    --env PYTHON_DOCS_ONLY=1 --env TVM_TUTORIAL_EXEC_PATTERN=none \
    ci_cpu bash -euo pipefail -c '
        tests/scripts/task_install_docs_dependencies.sh
        source tests/scripts/test_task_install_dist_wheels.sh
        tests/scripts/task_python_docs.sh
    '
```

### Skipping Tutorial Execution
To avoid long execution times or missing optional hardware backends during local development, `TVM_TUTORIAL_EXEC_PATTERN=none` or specific regular expression patterns can be set [docs/README.md:94-96](), [docs/README.md:110-137]().

Sources: [docs/README.md:22-168](), [tests/scripts/task_python_docs.sh:1-181]()

---

# Page: Community and Governance

# Community and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.asf.yaml](.asf.yaml)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/contribute/code_review.rst](docs/contribute/code_review.rst)
- [docs/contribute/committer_guide.rst](docs/contribute/committer_guide.rst)
- [docs/contribute/community.rst](docs/contribute/community.rst)
- [docs/contribute/git_howto.rst](docs/contribute/git_howto.rst)
- [docs/contribute/index.rst](docs/contribute/index.rst)
- [docs/contribute/release_process.rst](docs/contribute/release_process.rst)
- [tests/scripts/release/README.md](tests/scripts/release/README.md)
- [tests/scripts/release/gather_prs.py](tests/scripts/release/gather_prs.py)
- [tests/scripts/release/make_notes.py](tests/scripts/release/make_notes.py)
- [tests/scripts/release/test_release_package.sh](tests/scripts/release/test_release_package.sh)

</details>



This document describes the organizational structure, governance model, and community roles within the Apache TVM project. It explains how decisions are made, how contributors advance through different roles, and how the project maintains its open-source community through the "Apache Way."

## Overview

TVM operates as an Apache Software Foundation (ASF) top-level project. The project governs by merit, creating an inclusive community where everyone can use, contribute to, and influence the direction of the framework by earning merit through contributions [CONTRIBUTORS.md:18-23](). The codebase is distributed under the Apache License, Version 2.0 [CONTRIBUTORS.md:1-16]().

**Sources:** [CONTRIBUTORS.md:1-23]()

## Governance Model

TVM follows the Apache Software Foundation's governance model, which is based on meritocracy. The Project Management Committee (PMC) provides oversight and makes binding decisions, while committers have write access and reviewers ensure code quality.

### TVM Governance Hierarchy
```mermaid
graph TB
    subgraph "Apache Software Foundation (ASF)"
        PMC["Project Management Committee (PMC)"]
    end
    
    subgraph "Development Community"
        Committers["Committers"]
        Reviewers["Reviewers"]
        Contributors["Contributors"]
    end

    PMC --> |"Oversees & Approves"| Committers
    Committers --> |"Grow from"| Reviewers
    Reviewers --> |"Grow from"| Contributors
    
    PMC -.-> |"Binding Votes on Releases"| Decisions["Project Decisions"]
    Committers -.-> |"Write Access & Merges"| Decisions
    Reviewers -.-> |"Technical Feedback"| Decisions
    Contributors -.-> |"PRs & RFCs"| Decisions
```

**Sources:** [CONTRIBUTORS.md:18-23](), [docs/contribute/release_process.rst:107-109]()

## Community Roles

### Project Management Committee (PMC)
PMC members are responsible for the project's health, including approving new committers and overseeing releases. PMC members are identified in the contributor list by the `(PMC)` tag [CONTRIBUTORS.md:26-101]().

Key PMC members and their areas of expertise include:
*   `@tqchen` (Tianqi Chen): TOPI, compiler, relay, docs [CONTRIBUTORS.md:36]()
*   `@Hzfengsy` (Siyuan Feng): TIR [CONTRIBUTORS.md:41]()
*   `@junrushao` (Junru Shao): Relay, compiler [CONTRIBUTORS.md:79]()
*   `@areusch` (Andrew Reusch): Runtime, microTVM [CONTRIBUTORS.md:72]()
*   `@vinx13` (Wuwei Lin): Relay, TOPI, TIR, MetaSchedule [CONTRIBUTORS.md:58]()

### Committers
Committers have write access to the repository and are encouraged to work on any area they are interested in, though they often have specific tags indicating familiarity with certain subsystems [CONTRIBUTORS.md:26-30]().

### Reviewers
Reviewers provide technical feedback and are essential for maintaining the project's high standards. The reviewer list includes active community members across all technical domains [CONTRIBUTORS.md:102-110]().

**Sources:** [CONTRIBUTORS.md:26-110]()

## Area Specializations and Code Mapping

TVM categorizes contributions into specific areas, which are used for both assigning reviewers and generating release notes via `make_notes.py` [tests/scripts/release/make_notes.py:33-95]().

### Area to Code Entity Mapping
| Specialization Area | Code Entity / Tag | Example Committers |
| :--- | :--- | :--- |
| **TIR** | `tvm.tir`, `tirx`, `s_tir` | `@Hzfengsy`, `@MasterJH5574`, `@yzh119` |
| **Relax** | `tvm.relax`, `unity` | `@mshr-h`, `@zxybazh` |
| **Frontends** | `onnx`, `pytorch`, `tensorflow` | `@mbrookhart`, `@jwfromm`, `@siju-samuel` |
| **MetaSchedule** | `meta_schedule`, `metaschedule` | `@vinx13`, `@junrushao` |
| **TVMScript** | `tvm.script`, `tvmscript` | `@cyx-6`, `@spectrometerHBH`, `@jinhongyii` |
| **Runtime** | `tvm.runtime`, `disco`, `rpc` | `@wweic`, `@tkonolige`, `@eqy` |
| **Arith** | `tvm.arith` | `@spectrometerHBH`, `@jinhongyii`, `@wrongtest-intellif` |
| **Hexagon** | `hexagon` | `@mehrdadh`, `@kparzysz-quic` |

**Sources:** [CONTRIBUTORS.md:26-101](), [tests/scripts/release/make_notes.py:33-95]()

## Release Process and Versioning

The release manager is responsible for preparing release notes, cutting branches, and running the voting process [docs/contribute/release_process.rst:27-47]().

### Versioning Logic
TVM versions are derived automatically from Git tags using `setuptools_scm` (configured under `[tool.setuptools_scm]` in `pyproject.toml`) [docs/contribute/release_process.rst:52-56]().
*   **Main Branch**: Tagged as `vMAJOR.MINOR.devN` (e.g., `v0.7.dev0`) [docs/contribute/release_process.rst:58]().
*   **Release Candidate**: Tagged as `v0.6.0.rc0` on a release branch [docs/contribute/release_process.rst:63]().
*   **Formal Release**: Tagged as `v0.6.0` [docs/contribute/release_process.rst:64]().

### Release Workflow Implementation
```mermaid
graph LR
    subgraph "Preparation [tests/scripts/release/]"
        Gather["gather_prs.py"] --> PKL["out.pkl"]
        PKL --> Notes["make_notes.py"]
        Notes --> MD["release_notes.md"]
    end
    
    subgraph "Validation [tests/scripts/release/]"
        Package["test_release_package.sh"]
        Package --> |"gpg --verify"| Sign["GPG Signature Check"]
        Package --> |"sha512sum"| Hash["Checksum Check"]
        Package --> |"cmake & make"| Build["Source Build Validation"]
    end
    
    subgraph "Governance"
        MD --> Vote["Community Vote"]
        Vote --> |"PMC Binding"| Final["Formal Release"]
    end
```

**Sources:** [docs/contribute/release_process.rst:49-71](), [tests/scripts/release/gather_prs.py:38-74](), [tests/scripts/release/make_notes.py:192-225](), [tests/scripts/release/test_release_package.sh:79-104]()

## Automated Governance and CI Checks

The project relies on GitHub features and automated tooling configured via `.asf.yaml` to govern code reviews and merge protocols [.asf.yaml:57-63](). Specifically, pull requests require a minimum number of approving reviews before they can be merged [.asf.yaml:61-62]().

### Code Review and Quality Guidelines
Code reviews are a vital community shepherding process aimed at catching design flaws early and educating contributors [docs/contribute/code_review.rst:21-35](). Reviewers evaluate contributions across several dimensions:
*   **Architecture (F0/F1)**: Public module definitions, structural consistency, and minimal added complexity [docs/contribute/code_review.rst:103-108]().
*   **Robustness and Test Coverage (F2)**: Platform portability and comprehensive test suites [docs/contribute/code_review.rst:109-110]().
*   **API Documentation (F3)**: Public APIs under `include/tvm` and Python layers must be documented [docs/contribute/code_review.rst:111-114]().

**Sources:** [.asf.yaml:57-63](), [docs/contribute/code_review.rst:21-114]()

## Communication and Contribution Tools

*   **RFCs**: New features and major architectural changes are discussed via the `tvm-rfcs` repository [tests/scripts/release/README.md:47-53]().
*   **Release Notes**: Generated by gathering PRs since a specific commit [tests/scripts/release/gather_prs.py:193-196]() and categorizing them based on a tag dictionary [tests/scripts/release/make_notes.py:33-95]().
*   **Monthly Reports**: The community provides monthly development reports on the forum to collect development progress [docs/contribute/release_process.rst:76-78]().

**Sources:** [tests/scripts/release/README.md:18-64](), [docs/contribute/release_process.rst:73-80](), [tests/scripts/release/make_notes.py:33-95]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [docs/_static/img/e2e_fashionmnist_mlp_model.png](docs/_static/img/e2e_fashionmnist_mlp_model.png)
- [docs/arch/external_library_dispatch.rst](docs/arch/external_library_dispatch.rst)
- [docs/arch/fusion.rst](docs/arch/fusion.rst)
- [docs/arch/index.rst](docs/arch/index.rst)
- [docs/arch/pass_infra.rst](docs/arch/pass_infra.rst)
- [docs/arch/relax_vm.rst](docs/arch/relax_vm.rst)
- [docs/arch/runtime.rst](docs/arch/runtime.rst)
- [docs/contribute/error_handling.rst](docs/contribute/error_handling.rst)
- [docs/get_started/overview.rst](docs/get_started/overview.rst)
- [include/tvm/relax/expr.h](include/tvm/relax/expr.h)
- [jvm/core/src/test/scripts/prepare_test_libs.py](jvm/core/src/test/scripts/prepare_test_libs.py)
- [python/tvm/relax/expr.py](python/tvm/relax/expr.py)
- [python/tvm/runtime/vm/vm.py](python/tvm/runtime/vm/vm.py)
- [python/tvm/s_tir/meta_schedule/builder/local_builder.py](python/tvm/s_tir/meta_schedule/builder/local_builder.py)
- [src/relax/distributed/type.cc](src/relax/distributed/type.cc)
- [src/relax/ir/dependent_type.cc](src/relax/ir/dependent_type.cc)
- [src/relax/ir/expr.cc](src/relax/ir/expr.cc)
- [src/runtime/timer.cc](src/runtime/timer.cc)
- [tests/python/relax/test_expr.py](tests/python/relax/test_expr.py)
- [tests/python/relax/test_utils.py](tests/python/relax/test_utils.py)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and domain concepts used throughout the Apache TVM project, complete with data structures, implementation details, and code pointers.

## Core Compilation Concepts

### IRModule
The primary container for all intermediate representation (IR) entities in TVM. An `IRModule` can contain multiple functions, including both high-level `Relax` functions and low-level `TIR` `PrimFuncs` [docs/arch/index.rst:39-40](). Transformations typically take an `IRModule` as input and return a modified `IRModule` [docs/arch/pass_infra.rst:116-118]().
Sources: [docs/arch/index.rst:39-40](), [docs/arch/pass_infra.rst:116-118]()

### Pass / Transformation
A discrete optimization or analysis step that operates on an `IRModule`. TVM organizes passes into a hierarchy via `PassObj` and `PassContext` [docs/arch/pass_infra.rst:45-71]() and [docs/arch/pass_infra.rst:114-118]().
*   **ModulePass**: Operates on the entire `IRModule` globally [docs/arch/pass_infra.rst:142-147]().
*   **FunctionPass**: Operates on individual functions within a module.
Sources: [docs/arch/pass_infra.rst:45-71](), [docs/arch/pass_infra.rst:114-118](), [docs/arch/pass_infra.rst:142-147]()

### Struct Info (Structural Information)
A type-like system in Relax (`StructInfo`) that tracks static and dynamic shapes, data types, and device placements (such as `TensorStructInfo` or `ShapeStructInfo`) attached to expressions, enabling compile-time type and shape inference without full evaluation [src/relax/ir/expr.cc:34-42]().
Sources: [src/relax/ir/expr.cc:34-42]()

### PackedFunc
TVM's universal runtime calling convention (`tvm::runtime::PackedFunc`) that enables cross-language function dispatch (e.g., invoking compiled C++ kernel implementations seamlessly from Python) [docs/arch/relax_vm.rst:138-140]().
Sources: [docs/arch/relax_vm.rst:138-140]()

---

## Relax (High-level IR)

### Dataflow Block
A specific region within a Relax function (`DataflowBlock` and `DataflowVar`) where all operations are side-effect-free and can be analyzed using a Directed Acyclic Graph (DAG) [include/tvm/relax/expr.h:74-83](). These blocks allow for advanced optimizations like common subexpression elimination and dead code removal.
Sources: [include/tvm/relax/expr.h:74-83]()

### Normalized Form
A canonical state of Relax IR where expressions are in A-Normal Form (ANF). Normalization ensures that every intermediate result is bound to a variable via `VarBinding` or `MatchCast`, simplifying subsequent analysis and transformation passes [include/tvm/relax/expr.h:146-166]() and [include/tvm/relax/expr.h:180-189]().
Sources: [include/tvm/relax/expr.h:146-166](), [include/tvm/relax/expr.h:180-189]()

### Lambda Lifting
A transformation that extracts nested functions into the global scope of the `IRModule`, assigning them unique global symbols [tests/python/relax/test_utils.py:90-130]().
Sources: [tests/python/relax/test_utils.py:90-130]()

### Call TIR (`call_tir`)
A Relax intrinsic expression (`R.call_tir`) that invokes a low-level `tirx::PrimFunc` from within a high-level Relax graph function, passing tensor arguments and output buffers explicitly [docs/arch/index.rst:70-72]() and [docs/arch/relax_vm.rst:106-107]().
Sources: [docs/arch/index.rst:70-72](), [docs/arch/relax_vm.rst:106-107]()

### DPL (Dataflow Pattern Language)
A domain-specific pattern matching infrastructure used in Relax to match graph patterns (e.g., fusion patterns, quantization matchers) over `Expr` nodes using a declarative API [tests/python/relax/test_expr.py:153-174]().
Sources: [tests/python/relax/test_expr.py:153-174]()

---

## S-TIR and TIRx (Low-Level IR)

### S-TIR (Schedulable TensorIR)
The schedulable block-based TensorIR layer (`tvm.s_tir`) that provides schedule primitives (such as tiling, reordering, vectorization, and thread binding) to optimize loop nests for specific hardware targets [docs/arch/index.rst:86-92]().
Sources: [docs/arch/index.rst:86-92]()

### TIRx (apache-tvm-tirx)
The next-generation core kernel DSL and underlying dependency (`tvm_tirx.ir`) that provides fundamental expression nodes, primitive types, and builder utilities shared across TVM core components [python/tvm/relax/expr.py:31-35]() and [tests/python/relax/test_expr.py:25-30]().
Sources: [python/tvm/relax/expr.py:31-35](), [tests/python/relax/test_expr.py:25-30]()

---

## Operator Libraries & Legalization

### TOPI (TVM Operator Inventory)
A collection of optimized tensor operators and generic compute/schedule definitions written in TE (Tensor Expression) that serve as reference implementations for low-level kernels [docs/arch/index.rst:70-72]().
Sources: [docs/arch/index.rst:70-72]()

### Legalization
The process of converting high-level Relax composite or abstract operators (like `R.nn.conv2d`) into lower-level graph representations containing explicit `call_tir` invocations backed by TOPI or TE templates [docs/arch/relax_vm.rst:84-86]().
Sources: [docs/arch/relax_vm.rst:84-86]()

---

## Code Generation & Backends

### Codegen
The backend compilation phase that converts TVM's internal IR into executable runtime artifacts, such as VM bytecode via `CodeGenVM` or native device kernels via target compilers [docs/arch/relax_vm.rst:32-38]() and [docs/arch/relax_vm.rst:99-109]().
Sources: [docs/arch/relax_vm.rst:32-38](), [docs/arch/relax_vm.rst:99-109]()

### BYOC (Bring Your Own Codegen)
A framework enabling external graph compilers or hardware accelerators to handle partitioned subgraphs of an `IRModule` by registering custom codegen annotations and lowering hooks [docs/arch/index.rst:104-105]() and [docs/contribute/error_handling.rst:67-72]().
Sources: [docs/arch/index.rst:104-105](), [docs/contribute/error_handling.rst:67-72]()

### Target
A description object (`tvm.target.Target`) specifying the hardware architecture, target kind (e.g., `"llvm"`, `"cuda"`), and compilation flags used to guide optimizations and code generation [docs/arch/relax_vm.rst:80-81]().
Sources: [docs/arch/relax_vm.rst:80-81]()

---

## Runtime & Infrastructure

### Virtual Machine (VM)
The register-based execution engine (`relax.VirtualMachine`) that interprets bytecode instructions (`Call`, `Ret`, `Goto`, `If`), manages execution contexts, and dispatches compiled kernels [docs/arch/relax_vm.rst:37-38]() and [docs/arch/relax_vm.rst:115-137]().
Sources: [docs/arch/relax_vm.rst:37-38](), [docs/arch/relax_vm.rst:115-137]()

### Disco
TVM's distributed runtime framework supporting multi-GPU and multi-node execution, managing worker process pools, device meshes (`DeviceMesh`), placements (`Placement`), and collective communication primitives [src/relax/distributed/type.cc:35-43]() and [src/relax/distributed/type.cc:99-112]().
Sources: [src/relax/distributed/type.cc:35-43](), [src/relax/distributed/type.cc:99-112]()

### TVMScript
A Python-embedded domain-specific language and parsing system allowing bidirectional round-tripping between text scripts and in-memory IR objects across `R` (Relax), `T` (S-TIR), and `I` namespaces [tests/python/relax/test_utils.py:23-28]() and [docs/arch/index.rst:39-40]().
Sources: [tests/python/relax/test_utils.py:23-28](), [docs/arch/index.rst:39-40]()

---

## Technical Mapping: Frontend to IR Entities

This diagram bridges natural language concepts of frontends and high-level representations to concrete code entities in the codebase.

**Diagram: Frontend-to-IR Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_IRModule["IRModuleContainer"]
        NL_Function["RelaxFunction"]
        NL_Importer["FXGraphImporter"]
    end

    subgraph "CodeEntitySpace"
        CE_IRModule["tvm::IRModule" --> docs/arch/index.rst:39-40]
        CE_Function["relax::Function" --> include/tvm/relax/expr.h:34-40]
        CE_Importer["BaseFXGraphImporter" --> python/tvm/relax/expr.py:31-35]
        CE_BlockBuilder["relax::BlockBuilder" --> src/relax/ir/expr.cc:23-25]
    end

    NL_IRModule ==> CE_IRModule
    NL_Function ==> CE_Function
    NL_Importer ==> CE_Importer
    CE_Importer --> CE_BlockBuilder
    CE_BlockBuilder --> CE_Function
    CE_Function --> CE_IRModule
```
Sources: [docs/arch/index.rst:39-40](), [include/tvm/relax/expr.h:34-40](), [python/tvm/relax/expr.py:31-35](), [src/relax/ir/expr.cc:23-25]()

---

## Technical Mapping: Operator Legalization and TIR Lowering

This diagram bridges high-level operator calls to low-level target code generation entities.

**Diagram: Operator Legalization and Call TIR Code Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Legalize["OperatorLegalization"]
        NL_CallTIR["CallTIRIntrinsic"]
        NL_PrimFunc["LowLevelKernel"]
    end

    subgraph "CodeEntitySpace"
        CE_Legalize["legalize_ops" --> python/tvm/relax/expr.py:37-38]
        CE_CallTIR["R.call_tir" --> docs/arch/relax_vm.rst:106-107]
        CE_PrimFunc["tirx::PrimFunc" --> docs/arch/index.rst:67-69]
        CE_CodeGen["CodeGenVM" --> docs/arch/relax_vm.rst:99-100]
    end

    NL_Legalize ==> CE_Legalize
    CE_Legalize --> CE_CallTIR
    NL_CallTIR ==> CE_CallTIR
    CE_CallTIR --> CE_PrimFunc
    NL_PrimFunc ==> CE_PrimFunc
    CE_PrimFunc --> CE_CodeGen
```
Sources: [python/tvm/relax/expr.py:37-38](), [docs/arch/relax_vm.rst:106-107](), [docs/arch/index.rst:67-69](), [docs/arch/relax_vm.rst:99-100]()

---

## Summary of Key Abbreviations

| Abbreviation | Full Term | Code / Context Pointer |
| :--- | :--- | :--- |
| **TIR** | Tensor Intermediate Representation | [docs/arch/index.rst:67-69]() |
| **TIRx** | Next-Gen Kernel DSL Core | [python/tvm/relax/expr.py:31-35]() |
| **TOPI** | TVM Operator Inventory | [docs/arch/index.rst:70-72]() |
| **FFI** | Foreign Function Interface | [src/relax/ir/expr.cc:19-21]() |
| **ANF** | A-Normal Form | [include/tvm/relax/expr.h:146-166]() |
| **CSE** | Common Subexpression Elimination | [docs/arch/pass_infra.rst:157-164]() |
| **BYOC** | Bring Your Own Codegen | [docs/arch/index.rst:104-105]() |
| **DPL** | Dataflow Pattern Language | [tests/python/relax/test_expr.py:153-174]() |
| **VM** | Virtual Machine | [docs/arch/relax_vm.rst:37-38]() |

Sources: [docs/arch/index.rst:67-72](), [python/tvm/relax/expr.py:31-35](), [src/relax/ir/expr.cc:19-21](), [include/tvm/relax/expr.h:146-166](), [docs/arch/pass_infra.rst:157-164](), [docs/arch/index.rst:104-105](), [tests/python/relax/test_expr.py:153-174](), [docs/arch/relax_vm.rst:37-38]()