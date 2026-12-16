<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [aten/src/ATen/CMakeLists.txt](aten/src/ATen/CMakeLists.txt)
- [aten/src/ATen/ROCmCKSDPAConfig.h.in](aten/src/ATen/ROCmCKSDPAConfig.h.in)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/CMakeLists.txt](aten/src/ATen/native/transformers/hip/flash_attn/ck/CMakeLists.txt)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/fav_v3/CMakeLists.txt](aten/src/ATen/native/transformers/hip/flash_attn/ck/fav_v3/CMakeLists.txt)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/fav_v3/codegen_compat.py](aten/src/ATen/native/transformers/hip/flash_attn/ck/fav_v3/codegen_compat.py)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/generate_compat.py](aten/src/ATen/native/transformers/hip/flash_attn/ck/generate_compat.py)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/launch_kernel_pt.hpp](aten/src/ATen/native/transformers/hip/flash_attn/ck/launch_kernel_pt.hpp)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_bwd_ck.hip](aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_bwd_ck.hip)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_fwd_ck.hip](aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_fwd_ck.hip)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_varlen_bwd_ck.hip](aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_varlen_bwd_ck.hip)
- [aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_varlen_fwd_ck.hip](aten/src/ATen/native/transformers/hip/flash_attn/ck/mha_varlen_fwd_ck.hip)
- [c10/metal/reduction_utils.h](c10/metal/reduction_utils.h)
- [c10/metal/special_math.h](c10/metal/special_math.h)
- [cmake/Dependencies.cmake](cmake/Dependencies.cmake)
- [cmake/EnvVarForwarding.cmake](cmake/EnvVarForwarding.cmake)
- [cmake/External/nccl_ep.cmake](cmake/External/nccl_ep.cmake)
- [cmake/Summary.cmake](cmake/Summary.cmake)
- [cmake/bolt_profiles/README.md](cmake/bolt_profiles/README.md)
- [cmake/bolt_profiles/torch.tar.zst](cmake/bolt_profiles/torch.tar.zst)
- [cmake/public/cuda.cmake](cmake/public/cuda.cmake)
- [cmake/public/utils.cmake](cmake/public/utils.cmake)
- [defs.bzl](defs.bzl)
- [docker.Makefile](docker.Makefile)
- [docs/source/_static/img/pytorch-logo-light.png](docs/source/_static/img/pytorch-logo-light.png)
- [test/cpp_extensions/open_registration_extension/torch_openreg/setup.py](test/cpp_extensions/open_registration_extension/torch_openreg/setup.py)
- [test/distributed/test_token_switch.py](test/distributed/test_token_switch.py)
- [test/dynamo/test_dynamic_spec.py](test/dynamo/test_dynamic_spec.py)
- [test/inductor/test_mps_basic.py](test/inductor/test_mps_basic.py)
- [test/test_utils.py](test/test_utils.py)
- [torch/CMakeLists.txt](torch/CMakeLists.txt)
- [torch/__init__.py](torch/__init__.py)
- [torch/_dynamo/config.py](torch/_dynamo/config.py)
- [torch/_dynamo/eval_frame.py](torch/_dynamo/eval_frame.py)
- [torch/_inductor/codegen/cpp_wrapper_mps.py](torch/_inductor/codegen/cpp_wrapper_mps.py)
- [torch/_inductor/codegen/mps.py](torch/_inductor/codegen/mps.py)
- [torch/_utils_internal.py](torch/_utils_internal.py)
- [torch/csrc/distributed/c10d/symm_mem/nccl_ep.cu](torch/csrc/distributed/c10d/symm_mem/nccl_ep.cu)
- [torch/csrc/distributed/c10d/symm_mem/nccl_ep.hpp](torch/csrc/distributed/c10d/symm_mem/nccl_ep.hpp)
- [torch/csrc/distributed/c10d/symm_mem/nccl_ep_pybind.cpp](torch/csrc/distributed/c10d/symm_mem/nccl_ep_pybind.cpp)
- [torch/distributed/_token_switch.py](torch/distributed/_token_switch.py)
- [torch/fx/experimental/dynamic_spec.py](torch/fx/experimental/dynamic_spec.py)
- [torch/testing/_internal/opinfo/definitions/special.py](torch/testing/_internal/opinfo/definitions/special.py)
- [torch/utils/__init__.py](torch/utils/__init__.py)
- [torch/utils/weak.py](torch/utils/weak.py)

</details>



## Purpose and Scope

This wiki page provides a high-level introduction to the PyTorch repository. PyTorch is a comprehensive machine learning framework built around flexible tensor computations and dynamic computation graphs, supporting GPU acceleration and multiple hardware backends [torch/__init__.py:1-9](). The repository is a complex monorepo containing multiple subsystems spanning Python frontends and extensive C++ core libraries [CMakeLists.txt:1-8]().

Major aspects covered include:

- **Compilation system**: Encompasses the `torch.compile` API, `TorchDynamo` bytecode analysis (`torch/_dynamo/eval_frame.py`), `AOTAutograd` for joint forward-backward graph tracing and functionalization, and the `TorchInductor` lowering and code generation backend [torch/_dynamo/eval_frame.py:3-23]().
- **Distributed training**: Covers collective communication infrastructure (`torch/distributed/`), the DTensor distributed tensor abstraction with placement and sharding semantics, and sharding-based distributed training via Fully Sharded Data Parallel (FSDP).
- **Device backends**: Includes implementations for CUDA, Apple MPS, Intel XPU, and the ATen native operation dispatch framework for routing operators to backends [CMakeLists.txt:21-33]().
- **Build/Test infrastructure**: Describes the repository’s build system, code generation for ATen ops (`torchgen`), testing frameworks including `OpInfo` for operator coverage, and CI workflows [CMakeLists.txt:24-28]().

This page provides an architectural overview and points to child pages for detailed exploration and onboarding. For onboarding details, see [Getting Started: Building, Testing, and Navigating the Repo](#1.1). For monorepo layout and subprojects, see [Repository Map and Subprojects (benchmarks, android, caffe2, scripts, third_party)](#1.2).

Sources: [torch/__init__.py:1-9](), [CMakeLists.txt:1-33](), [torch/_dynamo/eval_frame.py:3-23]()

---

## High-Level Architecture

PyTorch translates user-defined dynamic Python code into efficient, device-optimized machine code through a multi-stage compilation and dispatch pipeline.

### Compilation Pipeline: From Python User Code to Optimized Execution

```mermaid
graph TB
    subgraph UserSpace["UserSpace"]
        UserModel["nn.Module"]
        TorchCompile["torch.compile"]
    end

    subgraph TorchDynamo["TorchDynamo"]
        EvalFrame["set_eval_frame<br/>torch/_dynamo/eval_frame.py"]
        InstructionTranslator["InstructionTranslator"]
        OutputGraph["OutputGraph"]
    end

    subgraph AOTAutograd["AOTAutograd"]
        CompileFX["compile_fx<br/>torch/_inductor/compile_fx.py"]
        TensorBoxIR["TensorBox IR Node<br/>torch/_inductor/ir.py"]
    end

    subgraph TorchInductor["TorchInductor"]
        SchedulerNode["Scheduler & Fusion<br/>torch/_inductor/scheduler.py"]
        TritonGen["Triton Kernel Codegen<br/>torch/_inductor/codegen/triton.py"]
    end

    UserModel --> TorchCompile
    TorchCompile --> EvalFrame
    EvalFrame --> InstructionTranslator
    InstructionTranslator --> OutputGraph
    OutputGraph --> CompileFX
    CompileFX --> TensorBoxIR
    TensorBoxIR --> SchedulerNode
    SchedulerNode --> TritonGen
```
Sources: [torch/_dynamo/eval_frame.py:3-71](), [torch/__init__.py:1-9]()

### Distributed Architecture Mapping

```mermaid
graph LR
    subgraph DistributedLayer["DistributedLayer"]
        InitPG["init_process_group"]
        ProcessGroupBackend["ProcessGroup<br/>torch/distributed/distributed_c10d.py"]
    end

    subgraph CodegenLayer["CodegenLayer"]
        CppWrapper["PythonWrapperCodegen<br/>torch/_inductor/codegen/wrapper.py"]
    end

    InitPG --> ProcessGroupBackend
    ProcessGroupBackend -.-> CppWrapper
```
Sources: [torch/_dynamo/eval_frame.py:3-23]()

---

## Core Subsystems

### 1. Compilation and Export Stack

- **TorchDynamo**: The frontend bytecode interpreter captures Python execution frames via `torch/_dynamo/eval_frame.py`, using symbolic execution to build an `OutputGraph` with runtime guards [torch/_dynamo/eval_frame.py:3-23]().
- **torch.export**: Produces fully-traced `ExportedProgram` artifacts with strict shape constraints [test/dynamo/test_dynamic_spec.py:1-25]().
- **AOTAutograd**: Ahead-of-time joint tracing of forward and backward passes, handling functionalization and graph partitioning [torch/_dynamo/eval_frame.py:100-115]().
- **TorchInductor**: The default backend compiler that lowers FX graphs into tensor IR, managed via lowering registries and scheduled via scheduler passes [torch/_inductor/codegen/mps.py:1-35]().

For more details, see [Compilation System](#2).

Sources: [torch/_dynamo/eval_frame.py:3-23](), [test/dynamo/test_dynamic_spec.py:1-25](), [torch/_inductor/codegen/mps.py:1-35]()

---

### 2. Device Backends and Native Operations

- **ATen native functions**: PyTorch’s core operations are routed through the ATen dispatcher and defined via schemas [aten/src/ATen/CMakeLists.txt:1-30]().
- **CUDA backend**: Manages GPU memory via `CUDACachingAllocator`, supporting CUDA graphs and device synchronization [cmake/Dependencies.cmake:21-80]().
- **MPS backend**: Supports Apple Silicon GPU devices, implementing native operations and Metal shader compilation pipelines [torch/_inductor/codegen/mps.py:1-55]().
- **XPU backend**: Intel's GPU backend integrating SYCL/oneAPI build systems and Inductor execution paths [cmake/Dependencies.cmake:82-93]().

For more, see [Device Backends and Native Operations](#3).

Sources: [aten/src/ATen/CMakeLists.txt:1-30](), [cmake/Dependencies.cmake:21-93](), [torch/_inductor/codegen/mps.py:1-55]()

---

### 3. Distributed Training Systems

- **c10d**: Collective communication framework providing `ProcessGroup` abstractions and store mechanisms [torch/__init__.py:1-10]().
- **DTensor**: SPMD-style distributed tensors supporting shard, replicate, and partial placements [test/dynamo/test_dynamic_spec.py:10-25]().
- **FSDP**: Fully Sharded Data Parallel training architecture managing parameter sharding, collective overlap, and mixed precision [torch/__init__.py:1-10]().
- **Pipeline Parallelism**: Microbatch splitting and stage scheduling (`1F1B`, `GPipe`).

For more details, see [Distributed Training Systems](#4).

Sources: [torch/__init__.py:1-10](), [test/dynamo/test_dynamic_spec.py:10-25]()

---

## Build and Infrastructure

### Build System and Code Generation
- **Build Entrypoints**: Build is managed through CMake and Python setup wrappers [CMakeLists.txt:1-15]().
- **torchgen**: Automatically generates C++ dispatch boilerplate and python bindings from operator declarations [CMakeLists.txt:24-28]().

### Testing Infrastructure
- **OpInfo**: Drives systematic operator correctness coverage across device backends and data types [test/test_utils.py:27-35]().
- **Test Orchestration**: Managed via `run_test.py` and structured test suites under `test/` [test/test_utils.py:59-65]().

### Repository Layout and Navigation

| System | Primary Entry Point | Code Areas |
| :--- | :--- | :--- |
| **Compilation** | `torch.compile` | `torch/_dynamo/`, `torch/_inductor/` |
| **Testing** | `run_test.py` | `test/`, `torch/testing/_internal/` |
| **Core Ops** | `torch.ops.aten` | `aten/src/ATen/native/` |
| **Distributed** | `init_process_group` | `torch/distributed/` |

For onboarding and detailed repo layout, see:
- [Getting Started: Building, Testing, and Navigating the Repo](#1.1)
- [Repository Map and Subprojects (benchmarks, android, caffe2, scripts, third_party)](#1.2)

Sources: [CMakeLists.txt:1-28](), [test/test_utils.py:27-65]()

---

