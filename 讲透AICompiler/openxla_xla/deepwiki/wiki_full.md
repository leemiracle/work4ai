# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODULE.bazel](MODULE.bazel)
- [WORKSPACE](WORKSPACE)
- [docs/_toc.yaml](docs/_toc.yaml)
- [docs/developer_environment.md](docs/developer_environment.md)
- [docs/error_codes.md](docs/error_codes.md)
- [docs/errors/error_0100.md](docs/errors/error_0100.md)
- [docs/errors/error_0101.md](docs/errors/error_0101.md)
- [docs/errors/error_0102.md](docs/errors/error_0102.md)
- [docs/errors/error_0200.md](docs/errors/error_0200.md)
- [docs/errors/error_1000.md](docs/errors/error_1000.md)
- [docs/errors/error_1001.md](docs/errors/error_1001.md)
- [docs/errors/error_1200.md](docs/errors/error_1200.md)
- [docs/errors/error_2001.md](docs/errors/error_2001.md)
- [docs/errors/error_2002.md](docs/errors/error_2002.md)
- [docs/errors/error_2003.md](docs/errors/error_2003.md)
- [docs/errors/error_3000.md](docs/errors/error_3000.md)
- [docs/errors/error_3001.md](docs/errors/error_3001.md)
- [docs/flags_guidance.md](docs/flags_guidance.md)
- [docs/images/oom_debugging_example_memory_viewer.png](docs/images/oom_debugging_example_memory_viewer.png)
- [docs/lhs_cost_model.md](docs/lhs_cost_model.md)
- [docs/oom_debugging.md](docs/oom_debugging.md)
- [tensorflow.bazelrc](tensorflow.bazelrc)
- [third_party/absl/append_and_overwrite.patch](third_party/absl/append_and_overwrite.patch)
- [third_party/absl/btree.patch](third_party/absl/btree.patch)
- [third_party/absl/build_dll.patch](third_party/absl/build_dll.patch)
- [third_party/absl/endian.patch](third_party/absl/endian.patch)
- [third_party/absl/workspace.bzl](third_party/absl/workspace.bzl)
- [third_party/cccl/workspace.bzl](third_party/cccl/workspace.bzl)
- [third_party/extensions/third_party.bzl](third_party/extensions/third_party.bzl)
- [third_party/grpc/grpc.patch](third_party/grpc/grpc.patch)
- [third_party/ortools/ortools.patch](third_party/ortools/ortools.patch)
- [third_party/pthreadpool/workspace.bzl](third_party/pthreadpool/workspace.bzl)
- [third_party/slinky/BUILD.bazel](third_party/slinky/BUILD.bazel)
- [third_party/slinky/workspace.bzl](third_party/slinky/workspace.bzl)
- [third_party/xnnpack/workspace.bzl](third_party/xnnpack/workspace.bzl)
- [workspace0.bzl](workspace0.bzl)
- [workspace1.bzl](workspace1.bzl)
- [workspace2.bzl](workspace2.bzl)
- [workspace3.bzl](workspace3.bzl)
- [xla/client/BUILD](xla/client/BUILD)
- [xla/client/compile_only_client.cc](xla/client/compile_only_client.cc)
- [xla/client/compile_only_client.h](xla/client/compile_only_client.h)
- [xla/client/executable_build_options_test.cc](xla/client/executable_build_options_test.cc)
- [xla/client/local_client.h](xla/client/local_client.h)
- [xla/hlo/ir/BUILD](xla/hlo/ir/BUILD)
- [xla/hlo/ir/hlo_computation.cc](xla/hlo/ir/hlo_computation.cc)
- [xla/hlo/ir/hlo_computation.h](xla/hlo/ir/hlo_computation.h)
- [xla/hlo/ir/hlo_instruction.cc](xla/hlo/ir/hlo_instruction.cc)
- [xla/hlo/ir/hlo_instruction.h](xla/hlo/ir/hlo_instruction.h)
- [xla/hlo/ir/hlo_instruction_test.cc](xla/hlo/ir/hlo_instruction_test.cc)
- [xla/hlo/ir/hlo_instructions.cc](xla/hlo/ir/hlo_instructions.cc)
- [xla/hlo/ir/hlo_instructions.h](xla/hlo/ir/hlo_instructions.h)
- [xla/hlo/ir/hlo_module.cc](xla/hlo/ir/hlo_module.cc)
- [xla/hlo/ir/hlo_module.h](xla/hlo/ir/hlo_module.h)
- [xla/hlo/ir/hlo_module_metadata.h](xla/hlo/ir/hlo_module_metadata.h)
- [xla/hlo/ir/hlo_module_test.cc](xla/hlo/ir/hlo_module_test.cc)
- [xla/hlo/ir/hlo_schedule.cc](xla/hlo/ir/hlo_schedule.cc)
- [xla/hlo/ir/hlo_schedule.h](xla/hlo/ir/hlo_schedule.h)
- [xla/hlo/ir/stack_frames.cc](xla/hlo/ir/stack_frames.cc)
- [xla/hlo/ir/stack_frames.h](xla/hlo/ir/stack_frames.h)
- [xla/hlo/ir/stack_frames_test.cc](xla/hlo/ir/stack_frames_test.cc)
- [xla/hlo/parser/hlo_parser.cc](xla/hlo/parser/hlo_parser.cc)
- [xla/hlo/parser/hlo_parser_test.cc](xla/hlo/parser/hlo_parser_test.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.cc](xla/hlo/transforms/simplifiers/flatten_call_graph.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.h](xla/hlo/transforms/simplifiers/flatten_call_graph.h)
- [xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc](xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc)
- [xla/service/compile_only_service.cc](xla/service/compile_only_service.cc)
- [xla/service/compile_only_service.h](xla/service/compile_only_service.h)
- [xla/service/compiler.cc](xla/service/compiler.cc)
- [xla/service/compiler.h](xla/service/compiler.h)
- [xla/service/compiler_test.cc](xla/service/compiler_test.cc)
- [xla/service/hlo.proto](xla/service/hlo.proto)
- [xla/service/hlo_instruction_test.cc](xla/service/hlo_instruction_test.cc)
- [xla/service/hlo_module_test.cc](xla/service/hlo_module_test.cc)
- [xla/service/hlo_verifier.cc](xla/service/hlo_verifier.cc)
- [xla/service/hlo_verifier.h](xla/service/hlo_verifier.h)
- [xla/service/hlo_verifier_test.cc](xla/service/hlo_verifier_test.cc)
- [xla/service/platform_util.cc](xla/service/platform_util.cc)
- [xla/service/platform_util.h](xla/service/platform_util.h)
- [xla/service/platform_util_test.cc](xla/service/platform_util_test.cc)
- [xla/tests/get_default_platform_test.cc](xla/tests/get_default_platform_test.cc)

</details>



XLA (Accelerated Linear Algebra) is a domain-specific compiler for machine learning that optimizes computations from TensorFlow, JAX, and PyTorch for CPUs, GPUs (NVIDIA CUDA and AMD ROCm), and custom accelerators. XLA compiles high-level operations into optimized machine code through its HLO (High-Level Optimizer) intermediate representation.

XLA provides both JIT (just-in-time) and AOT (ahead-of-time) compilation. The system performs extensive optimizations including operation fusion, memory layout optimization, buffer assignment, and hardware-specific code generation through LLVM and specialized code generators like Triton for GPU kernels.

## Core Architecture

XLA Layered Architecture

```mermaid
graph TB
    subgraph Frontend["Frontend Layer"]
        JAX["JAX/TensorFlow"]
        XlaBuilder["XlaBuilder"]
    end
    
    subgraph IR["Intermediate Representation"]
        HloModule["HloModule"]
        HloComputation["HloComputation"]
        HloInstruction["HloInstruction"]
        MLIR["MLIR Dialects<br/>(StableHLO/MHLO)"]
    end
    
    subgraph Optimization["Optimization Layer"]
        HloPasses["HLO Passes<br/>(590+ passes)"]
        BufferAssignment["BufferAssignment"]
        LayoutAssignment["LayoutAssignment"]
        SPMDPartitioner["SPMDPartitioner"]
    end
    
    subgraph Backends["Backend Compilation"]
        GpuCompiler["GpuCompiler"]
        NVPTXCompiler["NVPTXCompiler"]
        AMDGPUCompiler["AMDGPUCompiler"]
        CpuCompiler["CpuCompiler"]
        
        TritonPath["Triton Codegen<br/>(XTile → Triton MLIR)"]
        LLVMPath["LLVM IR Generation<br/>(IrEmitter2)"]
        ThunkEmitter["ThunkEmitter"]
    end
    
    subgraph Runtime["Runtime Execution"]
        PjRtClient["PjRtClient"]
        TfrtGpuClient["TfrtGpuClient"]
        PjRtCpuClient["PjRtCpuClient"]
        StreamExecutor["StreamExecutor"]
        CommandBuffer["CommandBuffer"]
    end
    
    JAX --> XlaBuilder
    XlaBuilder --> HloModule
    XlaBuilder --> MLIR
    MLIR --> HloModule
    
    HloModule --> HloComputation
    HloComputation --> HloInstruction
    
    HloModule --> HloPasses
    HloPasses --> BufferAssignment
    HloPasses --> LayoutAssignment
    HloPasses --> SPMDPartitioner
    
    HloPasses --> GpuCompiler
    HloPasses --> CpuCompiler
    
    GpuCompiler --> NVPTXCompiler
    GpuCompiler --> AMDGPUCompiler
    
    GpuCompiler --> TritonPath
    GpuCompiler --> LLVMPath
    GpuCompiler --> ThunkEmitter
    
    CpuCompiler --> LLVMPath
    CpuCompiler --> ThunkEmitter
    
    ThunkEmitter --> PjRtClient
    
    PjRtClient --> TfrtGpuClient
    PjRtClient --> PjRtCpuClient
    
    TfrtGpuClient --> StreamExecutor
    PjRtCpuClient --> StreamExecutor
    TfrtGpuClient --> CommandBuffer
```

Sources:
- [xla/hlo/ir/hlo_module.h:17-94]()
- [xla/hlo/ir/hlo_instruction.h:16-96]()
- [xla/service/compiler.h:25-50]()

The XLA architecture consists of several key layers:

1. **Frontend Layer** - High-level frameworks (JAX, TensorFlow, PyTorch) use `XlaBuilder` to construct computations.
2. **Intermediate Representation** - `HloModule` contains `HloComputation` graphs composed of `HloInstruction` nodes; MLIR dialects (StableHLO, MHLO) provide an alternative IR.
3. **Optimization Layer** - Over 590 HLO optimization passes perform transformations, buffer assignment, layout optimization, and SPMD partitioning.
4. **Backend Compilation** - `GpuCompiler` (with `NVPTXCompiler` and `AMDGPUCompiler` subclasses) and `CpuCompiler` generate code through Triton or LLVM paths, emitting thunks via `ThunkEmitter`.
5. **Runtime Execution** - `PjRtClient` interface with `TfrtGpuClient` and `PjRtCpuClient` implementations execute on hardware via `StreamExecutor` and `CommandBuffer`.

## HLO IR - The Core Representation

HLO Structure and Components

```mermaid
graph TB
    subgraph HloModuleStruct["HloModule"]
        Config["HloModuleConfig"]
        EntryComputation["entry_computation()"]
        Computations["computations_"]
        Schedule["HloSchedule"]
    end
    
    subgraph HloComputationStruct["HloComputation"]
        Instructions["instructions_"]
        RootInstruction["root_instruction_"]
        Parameters["parameter_instructions_"]
    end
    
    subgraph HloInstructionStruct["HloInstruction"]
        Opcode["opcode_<br/>(HloOpcode)"]
        Shape["shape_"]
        Operands["operands_"]
        Users["users_"]
        BackendConfig["backend_config_"]
        Metadata["metadata_<br/>(OpMetadata)"]
    end
    
    subgraph CoreClasses["Key Class Methods"]
        ModuleMethods["HloModule::AddEntryComputation()<br/>HloModule::DeepClone()<br/>HloModule::ReplaceEntryComputation()"]
        CompMethods["HloComputation::AddInstruction()<br/>HloComputation::ReplaceInstruction()"]
        InstrMethods["HloInstruction::ReplaceOperandWith()<br/>HloInstruction::CloneWithNewOperands()"]
    end
    
    HloModuleStruct --> HloComputationStruct
    HloComputationStruct --> HloInstructionStruct
    HloModuleStruct --> ModuleMethods
    HloComputationStruct --> CompMethods
    HloInstructionStruct --> InstrMethods
```

Sources:
- [xla/hlo/ir/hlo_module.h:94-180]()
- [xla/hlo/ir/hlo_module.cc:90-155]()
- [xla/hlo/ir/hlo_instruction.h:104-180]()
- [xla/hlo/ir/hlo_instruction.cc:104-180]()

HLO (High-Level Optimizer) IR is XLA's core intermediate representation with three main classes:

**`HloModule`** - The top-level container defined in [xla/hlo/ir/hlo_module.h](). It corresponds to a whole "program" and contains the `entry_computation()` [xla/hlo/ir/hlo_module.h:110-111]().

**`HloComputation`** - A computation graph composed of `HloInstruction` nodes. It maintains a `root_instruction()` that provides the output of the computation [xla/hlo/ir/hlo_module.cc:144]().

**`HloInstruction`** - Individual operations defined in [xla/hlo/ir/hlo_instruction.h](). Each instruction has an `HloOpcode` [xla/hlo/ir/hlo_instruction.cc:94](), a `Shape` [xla/hlo/ir/hlo_instruction.h:83](), and tracks its `operands_` and `users_` [xla/hlo/ir/hlo_instruction.cc:110-178]().

The HLO parser in [xla/hlo/parser/hlo_parser.cc]() provides text-to-HLO conversion, supporting the inference of shapes for various opcodes [xla/hlo/parser/hlo_parser.cc:123-216]().

## Compilation Pipeline

The compilation pipeline transforms HLO into an executable. This process is orchestrated by the `Compiler` base class [xla/service/compiler.h:28]().

**Optimization Pipeline** - The compiler runs a series of HLO passes. Verification is performed by `HloVerifier` [xla/service/hlo_verifier.cc:16]() and `ShapeVerifier` [xla/service/hlo_verifier.cc:106]() to ensure IR consistency.

**Code Generation** - For CPU, the `CpuCompiler` handles the pipeline [xla/service/compiler.cc:25](). For GPU, the pipeline includes:
1. **Fusion**: Grouping operations to reduce memory bandwidth.
2. **Buffer Assignment**: Determining memory offsets for every intermediate tensor.
3. **Thunk Emission**: Generating `Thunk` objects which are the runtime execution units.

## Distributed Execution and SPMD

XLA supports large-scale distributed training through SPMD (Single Program Multiple Data) partitioning. This involves:
- **Sharding**: Describing how tensors are distributed across devices via `HloSharding` [xla/hlo/ir/hlo_module.cc:63]().
- **SPMD Partitioner**: A transformation pass that converts a single-device HLO module into a multi-device module with explicit communication (AllReduce, CollectivePermute).

For details, see [Key Concepts and Terminology](#1.2).

## Getting Started

To begin working with the XLA codebase:
- Use **Bazel** for builds, as configured in [MODULE.bazel:1-32]() and [WORKSPACE:1-10]().
- The build system handles complex dependencies including LLVM, MLIR, and hardware-specific SDKs (CUDA/ROCm) [workspace2.bzl:7-75]().

For details, see [Getting Started and Build System](#1.1).

Sources:
- [MODULE.bazel:1-32]()
- [WORKSPACE:1-73]()
- [workspace0.bzl:1-146]()
- [workspace2.bzl:1-160]()
- [tensorflow.bazelrc:1-163]()
- [xla/hlo/ir/BUILD:1-141]()

---

# Page: Getting Started and Build System

# Getting Started and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bazel_dependency_violations.yml](.github/workflows/bazel_dependency_violations.yml)
- [.github/workflows/bazel_query.yml](.github/workflows/bazel_query.yml)
- [.github/workflows/bazel_tags.yml](.github/workflows/bazel_tags.yml)
- [.github/workflows/benchmark_postsubmit.yml](.github/workflows/benchmark_postsubmit.yml)
- [.github/workflows/benchmark_presubmit.yml](.github/workflows/benchmark_presubmit.yml)
- [.github/workflows/buildifier.yml](.github/workflows/buildifier.yml)
- [.github/workflows/check_contents.yml](.github/workflows/check_contents.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/ci_multi_device.yml](.github/workflows/ci_multi_device.yml)
- [.github/workflows/clang_format.yml](.github/workflows/clang_format.yml)
- [.github/workflows/cpu_benchmarks_nightly.yml](.github/workflows/cpu_benchmarks_nightly.yml)
- [.github/workflows/generate_benchmark_matrix.yml](.github/workflows/generate_benchmark_matrix.yml)
- [.github/workflows/gpu_benchmarks_nightly.yml](.github/workflows/gpu_benchmarks_nightly.yml)
- [.github/workflows/nightly_benchmarks.yml](.github/workflows/nightly_benchmarks.yml)
- [.github/workflows/postsubmit_benchmark.yml](.github/workflows/postsubmit_benchmark.yml)
- [.github/workflows/presubmit_benchmark.yml](.github/workflows/presubmit_benchmark.yml)
- [.github/workflows/scorecards-analysis.yml](.github/workflows/scorecards-analysis.yml)
- [MODULE.bazel](MODULE.bazel)
- [WORKSPACE](WORKSPACE)
- [build_tools/ci/build.py](build_tools/ci/build.py)
- [build_tools/ci/golden_commands.txt](build_tools/ci/golden_commands.txt)
- [docs/build_from_source.md](docs/build_from_source.md)
- [tensorflow.bazelrc](tensorflow.bazelrc)
- [third_party/absl/append_and_overwrite.patch](third_party/absl/append_and_overwrite.patch)
- [third_party/absl/btree.patch](third_party/absl/btree.patch)
- [third_party/absl/build_dll.patch](third_party/absl/build_dll.patch)
- [third_party/absl/endian.patch](third_party/absl/endian.patch)
- [third_party/absl/workspace.bzl](third_party/absl/workspace.bzl)
- [third_party/cccl/workspace.bzl](third_party/cccl/workspace.bzl)
- [third_party/extensions/third_party.bzl](third_party/extensions/third_party.bzl)
- [third_party/gpus/crosstool/BUILD.rocm.tpl](third_party/gpus/crosstool/BUILD.rocm.tpl)
- [third_party/gpus/crosstool/clang/bin/crosstool_wrapper_driver_rocm.tpl](third_party/gpus/crosstool/clang/bin/crosstool_wrapper_driver_rocm.tpl)
- [third_party/gpus/crosstool/hipcc_cc_toolchain_config.bzl.tpl](third_party/gpus/crosstool/hipcc_cc_toolchain_config.bzl.tpl)
- [third_party/gpus/cuda_configure.bzl](third_party/gpus/cuda_configure.bzl)
- [third_party/gpus/rocm/BUILD.tpl](third_party/gpus/rocm/BUILD.tpl)
- [third_party/gpus/rocm/build_defs.bzl.tpl](third_party/gpus/rocm/build_defs.bzl.tpl)
- [third_party/gpus/rocm/rocm_config.h.tpl](third_party/gpus/rocm/rocm_config.h.tpl)
- [third_party/gpus/rocm/rocm_redist.bzl](third_party/gpus/rocm/rocm_redist.bzl)
- [third_party/gpus/rocm_configure.bzl](third_party/gpus/rocm_configure.bzl)
- [third_party/grpc/grpc.patch](third_party/grpc/grpc.patch)
- [third_party/ortools/ortools.patch](third_party/ortools/ortools.patch)
- [third_party/pthreadpool/workspace.bzl](third_party/pthreadpool/workspace.bzl)
- [third_party/remote_config/remote_platform_configure.bzl](third_party/remote_config/remote_platform_configure.bzl)
- [third_party/slinky/BUILD.bazel](third_party/slinky/BUILD.bazel)
- [third_party/slinky/workspace.bzl](third_party/slinky/workspace.bzl)
- [third_party/xnnpack/workspace.bzl](third_party/xnnpack/workspace.bzl)
- [workspace0.bzl](workspace0.bzl)
- [workspace1.bzl](workspace1.bzl)
- [workspace2.bzl](workspace2.bzl)
- [workspace3.bzl](workspace3.bzl)
- [xla/codegen/intrinsic/cpp/dump_llvm_ir.cc](xla/codegen/intrinsic/cpp/dump_llvm_ir.cc)
- [xla/stream_executor/rocm/hip_blas_utils.cc](xla/stream_executor/rocm/hip_blas_utils.cc)
- [xla/stream_executor/rocm/hip_blas_utils.h](xla/stream_executor/rocm/hip_blas_utils.h)
- [xla/stream_executor/rocm/rocm_blas.cc](xla/stream_executor/rocm/rocm_blas.cc)
- [xla/stream_executor/rocm/rocm_blas.h](xla/stream_executor/rocm/rocm_blas.h)

</details>



XLA (Accelerated Linear Algebra) uses the Bazel build system to manage its complex dependency graph and provide a reproducible environment across different hardware backends (CPU, GPU, TPU). This page describes the configuration of the Bazel workspace, the structure of the CI/CD pipeline, and how to set up a development environment.

## Bazel Workspace Configuration

The XLA workspace is initialized through a cascaded series of `.bzl` files loaded in the main `WORKSPACE` file [WORKSPACE:1-73](). This modular approach allows XLA to manage dependencies while working around Bazel's restriction that `load()` statements must appear at the top of files [WORKSPACE:4-9]().

### Dependency Management

XLA is transitioning to **Bzlmod** for dependency management, as defined in `MODULE.bazel` [MODULE.bazel:1-33](). Key dependencies include:
*   **Abseil-cpp**: Core C++ library support [MODULE.bazel:7]().
*   **MLIR/LLVM**: Used for HLO transformations and code generation [MODULE.bazel:121]().
*   **Protobuf**: For HLO serialization and internal messaging [MODULE.bazel:21]().
*   **Hardware Toolchains**: Specialized rules for CUDA, ROCm, and SYCL [MODULE.bazel:40]().

The legacy `workspace` functions (e.g., `xla_workspace0` through `xla_workspace4`) continue to handle non-Bzlmod dependencies [WORKSPACE:11-72]().

### External Repositories and Toolchains

XLA relies on `rules_ml_toolchain` to provide hermetic C++ and Python environments [WORKSPACE:19-56](). This ensures that the same compiler versions are used across developer machines and CI runners.

| Toolchain Type | Source / Implementation |
| :--- | :--- |
| **Hermetic C++** | `@rules_ml_toolchain//cc` [WORKSPACE:19-35]() |
| **Hermetic Python** | `@rules_ml_toolchain//py` with versions 3.11/3.12 [WORKSPACE:36-53]() |
| **CUDA/cuDNN** | `cuda_redist_init_repositories` using redistributions [WORKSPACE:81-104]() |
| **ROCm** | `rocm_configure` and `hipcc_configure` [workspace2.bzl:144-148]() |

## Building from Source

XLA uses `tensorflow.bazelrc` to group common build options [tensorflow.bazelrc:1-4](). Developers typically build XLA using specific configurations defined in this file.

### Common Build Commands

To build the XLA CPU backend:
```bash
bazel build --config=linux_cpu //xla/...
```

To build with GPU support (e.g., CUDA):
```bash
bazel build --config=cuda //xla/...
```

### Build Configurations (`.bazelrc`)
The build system supports several specialized configurations:
*   **`rbe_linux`**: Remote Build Execution for Linux [tensorflow.bazelrc:39]().
*   **`cuda_clang`**: Uses Clang as the compiler for CUDA code [tensorflow.bazelrc:9]().
*   **`monolithic`**: Compiles all code into a single shared object [tensorflow.bazelrc:16]().
*   **`short_logs`**: Minimizes log output to errors only [tensorflow.bazelrc:14]().

## CI/CD Pipeline and GitHub Workflows

XLA's CI/CD is primarily driven by GitHub Actions and Google's internal Kokoro system. The central logic for CI builds is encapsulated in a Python-based build driver.

### The Build Driver (`build.py`)

The `build_tools/ci/build.py` script acts as an agnostic entry point for all CI environments (GitHub Actions, Kokoro) [build_tools/ci/build.py:16-21](). It maps `BuildType` enums to specific Bazel commands and environment variables [build_tools/ci/build.py:92-126]().

**Build System Data Flow**

The following diagram illustrates how a CI trigger results in a specific Bazel execution.

Title: CI Execution Flow
```mermaid
graph TD
    Trigger["GitHub Trigger (PR/Push)"] --> Workflow["ci.yml"]
    Workflow --> Matrix["Matrix: job_info (e.g. 'XLA Linux x86 CPU')"]
    Matrix --> BuildPy["build_tools/ci/build.py --build=..."]
    
    subgraph "Code Entity Space"
        BuildPy --> BuildClass["class Build (build.py)"]
        BuildClass --> BazelCmd["bazel_command() function"]
        BazelCmd --> BazelRC["tensorflow.bazelrc configs"]
    end
    
    BazelRC --> Binary["Compiled XLA Artifacts"]
```
Sources: [build_tools/ci/build.py:138-174](), [.github/workflows/ci.yml:39-153](), [tensorflow.bazelrc:1-120]()

### GitHub Workflows

Key workflows defined in `.github/workflows/`:
*   **`ci.yml`**: The main entry point for PR and post-submit testing. It defines a matrix covering Linux (x86/ARM), Windows, and various GPU backends (L4, ROCm, ONEAPI) [.github/workflows/ci.yml:39-117]().
*   **`scorecards-analysis.yml`**: Runs OSSF Scorecards for supply-chain security analysis [.github/workflows/scorecards-analysis.yml:19-38]().
*   **`benchmark_presubmit.yml`**: Triggers performance regression testing on specialized hardware.

## GPU Backend Configuration

Building for GPUs requires specific configuration of external SDKs (CUDA or ROCm).

### ROCm Configuration
The ROCm backend is configured via `rocm_configure.bzl` [third_party/gpus/rocm_configure.bzl:1-14](). It detects the local ROCm installation and sets up the `hipcc` toolchain. Key steps include:
1.  **Target Enumeration**: Detecting AMDGPU targets (e.g., `gfx90a`) via `rocm_agent_enumerator` [third_party/gpus/rocm_configure.bzl:134-148]().
2.  **Library Mapping**: Constructing paths for `hip_runtime`, `rocblas`, and `miopen` [third_party/gpus/rocm/BUILD.tpl:146-287]().

Title: ROCm Toolchain Initialization
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserEnv["User Environment Variables"]
        ROCmDir["ROCm Installation Directory"]
    end

    subgraph "Code Entity Space"
        UserEnv --> ROCmConf["rocm_configure() (rocm_configure.bzl)"]
        ROCmConf --> FindConf["find_rocm_config.py"]
        FindConf --> BuildTpl["BUILD.tpl (third_party/gpus/rocm)"]
        BuildTpl --> ROCmLibImport["rocm_lib_import()"]
        ROCmLibImport --> HipRuntime[":hip_runtime target"]
    end
```
Sources: [third_party/gpus/rocm_configure.bzl:168-185](), [third_party/gpus/rocm/BUILD.tpl:146-161]()

## Development Environment Setup

To set up a local development environment:

1.  **Install Bazel**: Use the version specified in `.bazelversion`.
2.  **Configure Environment**: Set necessary environment variables if building for GPU (e.g., `TF_NEED_ROCM=1` or `TF_CUDA_PATHS`) [third_party/gpus/rocm_configure.bzl:3-14]().
3.  **Python Dependencies**: XLA uses a requirements lock file to ensure consistent Python environments [WORKSPACE:44-48]().
    *   `requirements_lock_3_11.txt`
    *   `requirements_lock_3_12.txt`

The build system will automatically download and compile third-party C++ dependencies like **XNNPACK** [third_party/xnnpack/workspace.bzl:7-12](), **Abseil**, and **LLVM** during the first build invocation.

Sources:
*   [MODULE.bazel:1-147]()
*   [WORKSPACE:1-156]()
*   [workspace0.bzl:1-145]()
*   [workspace2.bzl:1-160]()
*   [tensorflow.bazelrc:1-163]()
*   [build_tools/ci/build.py:1-194]()
*   [.github/workflows/ci.yml:15-153]()
*   [third_party/gpus/rocm/BUILD.tpl:10-287]()
*   [third_party/gpus/rocm_configure.bzl:1-200]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_toc.yaml](docs/_toc.yaml)
- [docs/developer_environment.md](docs/developer_environment.md)
- [docs/error_codes.md](docs/error_codes.md)
- [docs/errors/error_0100.md](docs/errors/error_0100.md)
- [docs/errors/error_0101.md](docs/errors/error_0101.md)
- [docs/errors/error_0102.md](docs/errors/error_0102.md)
- [docs/errors/error_0200.md](docs/errors/error_0200.md)
- [docs/errors/error_1000.md](docs/errors/error_1000.md)
- [docs/errors/error_1001.md](docs/errors/error_1001.md)
- [docs/errors/error_1200.md](docs/errors/error_1200.md)
- [docs/errors/error_2001.md](docs/errors/error_2001.md)
- [docs/errors/error_2002.md](docs/errors/error_2002.md)
- [docs/errors/error_2003.md](docs/errors/error_2003.md)
- [docs/errors/error_3000.md](docs/errors/error_3000.md)
- [docs/errors/error_3001.md](docs/errors/error_3001.md)
- [docs/flags_guidance.md](docs/flags_guidance.md)
- [docs/images/oom_debugging_example_memory_viewer.png](docs/images/oom_debugging_example_memory_viewer.png)
- [docs/lhs_cost_model.md](docs/lhs_cost_model.md)
- [docs/oom_debugging.md](docs/oom_debugging.md)
- [xla/hlo/ir/BUILD](xla/hlo/ir/BUILD)
- [xla/hlo/ir/hlo_computation.cc](xla/hlo/ir/hlo_computation.cc)
- [xla/hlo/ir/hlo_computation.h](xla/hlo/ir/hlo_computation.h)
- [xla/hlo/ir/hlo_instruction.cc](xla/hlo/ir/hlo_instruction.cc)
- [xla/hlo/ir/hlo_instruction.h](xla/hlo/ir/hlo_instruction.h)
- [xla/hlo/ir/hlo_instruction_test.cc](xla/hlo/ir/hlo_instruction_test.cc)
- [xla/hlo/ir/hlo_instructions.cc](xla/hlo/ir/hlo_instructions.cc)
- [xla/hlo/ir/hlo_instructions.h](xla/hlo/ir/hlo_instructions.h)
- [xla/hlo/ir/hlo_module.cc](xla/hlo/ir/hlo_module.cc)
- [xla/hlo/ir/hlo_module.h](xla/hlo/ir/hlo_module.h)
- [xla/hlo/ir/hlo_module_metadata.h](xla/hlo/ir/hlo_module_metadata.h)
- [xla/hlo/ir/hlo_module_test.cc](xla/hlo/ir/hlo_module_test.cc)
- [xla/hlo/ir/hlo_original_value.cc](xla/hlo/ir/hlo_original_value.cc)
- [xla/hlo/ir/hlo_original_value.h](xla/hlo/ir/hlo_original_value.h)
- [xla/hlo/ir/hlo_original_value_test.cc](xla/hlo/ir/hlo_original_value_test.cc)
- [xla/hlo/ir/hlo_original_value_util.cc](xla/hlo/ir/hlo_original_value_util.cc)
- [xla/hlo/ir/hlo_original_value_util.h](xla/hlo/ir/hlo_original_value_util.h)
- [xla/hlo/ir/hlo_schedule.cc](xla/hlo/ir/hlo_schedule.cc)
- [xla/hlo/ir/hlo_schedule.h](xla/hlo/ir/hlo_schedule.h)
- [xla/hlo/ir/stack_frames.cc](xla/hlo/ir/stack_frames.cc)
- [xla/hlo/ir/stack_frames.h](xla/hlo/ir/stack_frames.h)
- [xla/hlo/ir/stack_frames_test.cc](xla/hlo/ir/stack_frames_test.cc)
- [xla/hlo/parser/hlo_parser.cc](xla/hlo/parser/hlo_parser.cc)
- [xla/hlo/parser/hlo_parser_test.cc](xla/hlo/parser/hlo_parser_test.cc)
- [xla/hlo/transforms/expanders/dot_decomposer.cc](xla/hlo/transforms/expanders/dot_decomposer.cc)
- [xla/hlo/transforms/expanders/dot_decomposer_test.cc](xla/hlo/transforms/expanders/dot_decomposer_test.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.cc](xla/hlo/transforms/simplifiers/flatten_call_graph.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.h](xla/hlo/transforms/simplifiers/flatten_call_graph.h)
- [xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc](xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc)
- [xla/service/hlo.proto](xla/service/hlo.proto)
- [xla/service/hlo_instruction_test.cc](xla/service/hlo_instruction_test.cc)
- [xla/service/hlo_module_test.cc](xla/service/hlo_module_test.cc)
- [xla/service/hlo_verifier.cc](xla/service/hlo_verifier.cc)
- [xla/service/hlo_verifier.h](xla/service/hlo_verifier.h)
- [xla/service/hlo_verifier_test.cc](xla/service/hlo_verifier_test.cc)
- [xla/service/layout_normalization.cc](xla/service/layout_normalization.cc)
- [xla/service/layout_normalization_test.cc](xla/service/layout_normalization_test.cc)
- [xla/service/propagate_original_value_test.cc](xla/service/propagate_original_value_test.cc)
- [xla/shape_tree.h](xla/shape_tree.h)
- [xla/shape_tree_test.cc](xla/shape_tree_test.cc)
- [xla/shape_util.cc](xla/shape_util.cc)
- [xla/shape_util.h](xla/shape_util.h)
- [xla/shape_util_test.cc](xla/shape_util_test.cc)
- [xla/tuple_tree.cc](xla/tuple_tree.cc)
- [xla/tuple_tree.h](xla/tuple_tree.h)
- [xla/tuple_tree_test.cc](xla/tuple_tree_test.cc)
- [xla/xla_data.proto](xla/xla_data.proto)

</details>



This page defines the core concepts and domain-specific terminology used throughout the XLA (Accelerated Linear Algebra) codebase. It serves as a technical foundation for understanding the Intermediate Representations (IRs), runtime abstractions, and compilation strategies employed by XLA.

## High-Level Optimizer (HLO) IR

The **HLO IR** is the primary functional intermediate representation used by XLA to describe computations. It is structured as a Directed Acyclic Graph (DAG) of instructions organized into computations and modules.

### Core IR Classes
*   **`HloModule`**: The top-level unit of compilation, analogous to a full program. It contains one "entry computation" (the main entry point) and multiple "embedded computations" [xla/hlo/ir/hlo_module.h:82-94]().
*   **`HloComputation`**: A collection of instructions that represent a functional block (like a function or a loop body). It maintains a pointer to a `root_instruction_` which provides the output of the computation [xla/hlo/ir/hlo_computation.h:155-162]().
*   **`HloInstruction`**: The atomic unit of IR. Instructions represent operations (e.g., `kAdd`, `kDot`, `kConvolution`). They track their operands and users to form the computation DAG [xla/hlo/ir/hlo_instruction.h:214-220]().
*   **`HloOpcode`**: An enumeration defining the operation type for an instruction [xla/hlo/ir/hlo_opcode.cc:1-20]().

### HLO Hierarchy Diagram
The following diagram illustrates the relationship between the primary HLO C++ entities.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Module["HloModule (xla/hlo/ir/hlo_module.h)"]
        EntryComp["Entry HloComputation (xla/hlo/ir/hlo_computation.h)"]
        EmbedComp["Embedded HloComputation"]
        Instr["HloInstruction (xla/hlo/ir/hlo_instruction.h)"]
        Shape["Shape (xla/shape.h)"]
        Opcode["HloOpcode (xla/hlo/ir/hlo_opcode.h)"]
    end

    Module -->|"AddEntryComputation()"| EntryComp
    Module -->|"AddEmbeddedComputation()"| EmbedComp
    EntryComp -->|"instructions()"| Instr
    EmbedComp -->|"instructions()"| Instr
    Instr -->|"shape()"| Shape
    Instr -->|"opcode()"| Opcode
    Instr -->|"operands()"| Instr
```
Sources: [xla/hlo/ir/hlo_module.h:108-126](), [xla/hlo/ir/hlo_computation.h:155-162](), [xla/hlo/ir/hlo_instruction.h:214-220]()

## StableHLO and MHLO

XLA integrates with MLIR (Multi-Level Intermediate Representation) through specific dialects:
*   **StableHLO**: A backward-compatible operation set for high-level operations, designed for portability between frameworks (like JAX/PyTorch) and XLA.
*   **MHLO (Meta-HLO)**: An MLIR dialect that closely mirrors the internal HLO C++ data structures, used for transformations within the MLIR-based compilation pipeline.

## Runtime and Execution Abstractions

### PjRT (Portable Runtime)
PjRT is the unified hardware abstraction layer for XLA. It provides a stable C API and C++ interface for framework-to-accelerator communication, handling device management, memory allocation, and executable loading.

### IFRT (Interim Framework Runtime)
IFRT is a higher-level multi-device runtime API built on top of PjRT. It provides abstractions for distributed arrays and multi-device programs, facilitating SPMD execution.

### Thunks
In the GPU and CPU backends, a **Thunk** is a runtime execution unit. After HLO is lowered, the compiler generates a sequence of thunks. Each thunk represents a specific task (e.g., launching a kernel, executing a GEMM via cuBLAS, or performing a collective operation).
*   **`Thunk`**: Base class for execution units.
*   **`ThunkEmitter`**: Responsible for converting HLO instructions into thunk sequences during the lowering phase.

## Distributed Execution (SPMD and Sharding)

XLA uses a **Single Program Multiple Data (SPMD)** approach to distributed computing, where the same program runs on all devices but operates on different slices of data.

*   **`HloSharding`**: A class that describes how a tensor (represented by an `HloInstruction`) is distributed across a device mesh [xla/hlo/ir/hlo_sharding.h:1-50](). Common types include:
    *   **Replicated**: Every device has a full copy.
    *   **Tiled**: The tensor is split along specific dimensions.
    *   **Manual**: The user manually manages the partitioning.
*   **SPMD Partitioner**: A compiler pass that transforms a "global" HLO module (operating on full logical shapes) into a "partitioned" HLO module (operating on local physical shapes) by inserting collective operations like `AllReduce` or `AllGather`.

### Distributed Execution Data Flow
```mermaid
graph LR
    subgraph "Logical Space"
        GlobalHLO["Global HloModule"]
        ShardingSpec["HloSharding (xla/hlo/ir/hlo_sharding.h)"]
    end

    subgraph "Compiler Transformation"
        Partitioner["SpmdPartitioner (xla/service/spmd/spmd_partitioner.cc)"]
    end

    subgraph "Physical Space"
        LocalHLO["Local HloModule"]
        Collectives["Collective Ops (AllReduce, AllGather)"]
    end

    GlobalHLO --> Partitioner
    ShardingSpec --> Partitioner
    Partitioner --> LocalHLO
    Partitioner --> Collectives
```
Sources: [xla/hlo/ir/hlo_sharding.h:1-50](), [xla/hlo/ir/hlo_module.cc:143-150]()

## Memory and Buffer Management

### Buffer Assignment
The **Buffer Assigner** is a critical component that determines the memory layout for every HLO instruction. It maps logical HLO values to physical memory offsets.
*   **`BufferAssignment`**: The result of the analysis, tracking buffer lifetimes and allowing for buffer reuse (aliasing) to minimize memory footprint.
*   **`HloInputOutputAliasConfig`**: Defines how input parameters can be "donated" or aliased to output buffers to avoid redundant copies [xla/hlo/ir/hlo_input_output_alias_config.h:1-30]().

### Shapes and Layouts
*   **`Shape`**: Defines the element type and dimensions of an array [xla/shape.h:1-50]().
*   **`Layout`**: Defines the physical storage order of dimensions (e.g., Row-Major vs. Column-Major) and tiling information [xla/layout.h:1-40]().

## Verification and Analysis

### HLO Verifier
The `HloVerifier` is a mandatory pass run frequently during compilation to ensure IR invariants are maintained (e.g., operand shapes match expected input shapes for a given opcode) [xla/service/hlo_verifier.cc:106-141]().

### Shape Inference
The `ShapeInference` utility calculates the output `Shape` of an instruction based on its `HloOpcode` and operand shapes [xla/service/shape_inference.cc:1-100]().

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Arity** | The number of operands an instruction expects. | [xla/service/hlo_verifier.cc:124-127]() |
| **Fusion** | An optimization where multiple HLO ops are combined into a single kernel. | [xla/hlo/ir/hlo_computation.cc:205-207]() |
| **Tuple** | A collection of heterogeneous shapes, often used for multiple outputs. | [xla/hlo/ir/hlo_ops.cc:kTuple]() |
| **Side Effect** | Operations that interact with the outside world (e.g., `Send`, `Recv`, `Infeed`). | [xla/hlo/ir/hlo_instruction.cc:85]() |

Sources: [xla/service/hlo_verifier.cc:16-141](), [xla/hlo/ir/hlo_instruction.cc:1-100](), [xla/hlo/ir/hlo_module.h:80-100]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/client/BUILD](xla/client/BUILD)
- [xla/client/compile_only_client.cc](xla/client/compile_only_client.cc)
- [xla/client/compile_only_client.h](xla/client/compile_only_client.h)
- [xla/client/executable_build_options_test.cc](xla/client/executable_build_options_test.cc)
- [xla/client/local_client.h](xla/client/local_client.h)
- [xla/hlo/ir/BUILD](xla/hlo/ir/BUILD)
- [xla/hlo/ir/dfs_hlo_visitor_test.cc](xla/hlo/ir/dfs_hlo_visitor_test.cc)
- [xla/hlo/ir/dfs_hlo_visitor_with_default.h](xla/hlo/ir/dfs_hlo_visitor_with_default.h)
- [xla/hlo/ir/hlo_computation.cc](xla/hlo/ir/hlo_computation.cc)
- [xla/hlo/ir/hlo_computation.h](xla/hlo/ir/hlo_computation.h)
- [xla/hlo/ir/hlo_instruction.cc](xla/hlo/ir/hlo_instruction.cc)
- [xla/hlo/ir/hlo_instruction.h](xla/hlo/ir/hlo_instruction.h)
- [xla/hlo/ir/hlo_instruction_test.cc](xla/hlo/ir/hlo_instruction_test.cc)
- [xla/hlo/ir/hlo_instructions.cc](xla/hlo/ir/hlo_instructions.cc)
- [xla/hlo/ir/hlo_instructions.h](xla/hlo/ir/hlo_instructions.h)
- [xla/hlo/ir/hlo_module.cc](xla/hlo/ir/hlo_module.cc)
- [xla/hlo/ir/hlo_module.h](xla/hlo/ir/hlo_module.h)
- [xla/hlo/ir/hlo_module_metadata.h](xla/hlo/ir/hlo_module_metadata.h)
- [xla/hlo/ir/hlo_module_test.cc](xla/hlo/ir/hlo_module_test.cc)
- [xla/hlo/ir/hlo_schedule.cc](xla/hlo/ir/hlo_schedule.cc)
- [xla/hlo/ir/hlo_schedule.h](xla/hlo/ir/hlo_schedule.h)
- [xla/hlo/ir/stack_frames.cc](xla/hlo/ir/stack_frames.cc)
- [xla/hlo/ir/stack_frames.h](xla/hlo/ir/stack_frames.h)
- [xla/hlo/ir/stack_frames_test.cc](xla/hlo/ir/stack_frames_test.cc)
- [xla/hlo/parser/hlo_parser.cc](xla/hlo/parser/hlo_parser.cc)
- [xla/hlo/parser/hlo_parser_test.cc](xla/hlo/parser/hlo_parser_test.cc)
- [xla/hlo/transforms/simplifiers/BUILD](xla/hlo/transforms/simplifiers/BUILD)
- [xla/hlo/transforms/simplifiers/algebraic_simplifier.cc](xla/hlo/transforms/simplifiers/algebraic_simplifier.cc)
- [xla/hlo/transforms/simplifiers/algebraic_simplifier.h](xla/hlo/transforms/simplifiers/algebraic_simplifier.h)
- [xla/hlo/transforms/simplifiers/algebraic_simplifier_test.cc](xla/hlo/transforms/simplifiers/algebraic_simplifier_test.cc)
- [xla/hlo/transforms/simplifiers/conv_operand_swapper.cc](xla/hlo/transforms/simplifiers/conv_operand_swapper.cc)
- [xla/hlo/transforms/simplifiers/conv_operand_swapper.h](xla/hlo/transforms/simplifiers/conv_operand_swapper.h)
- [xla/hlo/transforms/simplifiers/conv_operand_swapper_test.cc](xla/hlo/transforms/simplifiers/conv_operand_swapper_test.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.cc](xla/hlo/transforms/simplifiers/flatten_call_graph.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.h](xla/hlo/transforms/simplifiers/flatten_call_graph.h)
- [xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc](xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc)
- [xla/hlo/transforms/simplifiers/hlo_constant_folding.cc](xla/hlo/transforms/simplifiers/hlo_constant_folding.cc)
- [xla/hlo/transforms/simplifiers/hlo_constant_folding_test.cc](xla/hlo/transforms/simplifiers/hlo_constant_folding_test.cc)
- [xla/hlo/transforms/simplifiers/hlo_memory_scheduler.cc](xla/hlo/transforms/simplifiers/hlo_memory_scheduler.cc)
- [xla/hlo/transforms/simplifiers/hlo_memory_scheduler.h](xla/hlo/transforms/simplifiers/hlo_memory_scheduler.h)
- [xla/service/compile_only_service.cc](xla/service/compile_only_service.cc)
- [xla/service/compile_only_service.h](xla/service/compile_only_service.h)
- [xla/service/compiler.cc](xla/service/compiler.cc)
- [xla/service/compiler.h](xla/service/compiler.h)
- [xla/service/compiler_test.cc](xla/service/compiler_test.cc)
- [xla/service/hlo.proto](xla/service/hlo.proto)
- [xla/service/hlo_cse.cc](xla/service/hlo_cse.cc)
- [xla/service/hlo_cse_constant_key.h](xla/service/hlo_cse_constant_key.h)
- [xla/service/hlo_cse_constant_key_test.cc](xla/service/hlo_cse_constant_key_test.cc)
- [xla/service/hlo_cse_test.cc](xla/service/hlo_cse_test.cc)
- [xla/service/hlo_instruction_test.cc](xla/service/hlo_instruction_test.cc)
- [xla/service/hlo_module_test.cc](xla/service/hlo_module_test.cc)
- [xla/service/hlo_verifier.cc](xla/service/hlo_verifier.cc)
- [xla/service/hlo_verifier.h](xla/service/hlo_verifier.h)
- [xla/service/hlo_verifier_test.cc](xla/service/hlo_verifier_test.cc)
- [xla/service/platform_util.cc](xla/service/platform_util.cc)
- [xla/service/platform_util.h](xla/service/platform_util.h)
- [xla/service/platform_util_test.cc](xla/service/platform_util_test.cc)
- [xla/side_effect_util.cc](xla/side_effect_util.cc)
- [xla/side_effect_util.h](xla/side_effect_util.h)
- [xla/tests/get_default_platform_test.cc](xla/tests/get_default_platform_test.cc)

</details>



## Purpose and Scope

This page provides a high-level overview of XLA's foundational data structures and compilation abstractions. These components form the basis upon which all XLA compilation and execution is built, spanning from the HLO intermediate representation to the MLIR-based transformation pipeline.

**Key Architectural Pillars:**
- **HLO IR**: High-Level Optimizer intermediate representation for hardware-independent optimizations.
- **MLIR Integration**: Modern infrastructure for dialect-based transformations (StableHLO, MHLO).
- **Compilation Pipeline**: The end-to-end flow from high-level graph to optimized executable.
- **Analysis Framework**: Tools for dataflow, indexing, and tiling analysis.

**For detailed information about specific components, see the following child pages:**
- [HLO IR and Shape System](#2.1) — Deep dive into `HloModule`, `HloComputation`, and `HloInstruction`.
- [MLIR Integration and Transformations](#2.2) — Infrastructure for StableHLO, MHLO, and bufferization.
- [Compilation Pipeline Overview](#2.3) — The complete flow from input HLO to executable output.
- [HLO Analysis and Indexing](#2.4) — Dataflow and symbolic indexing analysis.

---

## HLO Intermediate Representation

The High-Level Optimizer (HLO) IR is the primary representation used by XLA for hardware-independent optimizations. It is organized into a hierarchy of modules, computations, and instructions.

### HLO Hierarchy

```mermaid
graph TD
    subgraph "HLO Module [HloModule]"
        Entry["Entry Computation [HloComputation]"]
        Embedded["Embedded Computations [HloComputation]"]
    end
    
    subgraph "HloComputation Structure"
        Root["Root Instruction [HloInstruction]"]
        Instrs["Instruction List [std::vector&lt;HloInstruction*&gt;]"]
    end
    
    Entry --> Root
    Root --> Instrs
    Embedded --> Instrs
    
    subgraph "HloInstruction Components"
        Opcode["Opcode [HloOpcode]"]
        Shape["Shape [Shape]"]
        Operands["Operands [std::vector&lt;HloInstruction*&gt;]"]
        CalledComps["Called Computations [std::vector&lt;HloComputation*&gt;]"]
    end
    
    Instrs --> Opcode
    Instrs --> Shape
    Instrs --> Operands
    Instrs --> CalledComps
```

**Core Classes:**
- `HloModule`: Represents a complete program. It contains exactly one entry computation [xla/hlo/ir/hlo_module.h:94-111]().
- `HloComputation`: A collection of HLO instructions forming a functional unit. Computations can be nested (e.g., for fusions or conditionals) [xla/hlo/ir/hlo_computation.h:60-100]().
- `HloInstruction`: The atomic unit of execution, characterized by an `HloOpcode`, a `Shape`, and a set of operands [xla/hlo/ir/hlo_instruction.h:104-220]().

**Sources:** [xla/hlo/ir/hlo_module.h:94-111](), [xla/hlo/ir/hlo_computation.h:60-100](), [xla/hlo/ir/hlo_instruction.h:104-220]()

---

## MLIR Integration

XLA increasingly leverages MLIR (Multi-Level Intermediate Representation) for advanced transformations and interoperability. This integration provides a bridge between high-level frameworks and the low-level HLO representation.

### MLIR Dialect Ecosystem

| Dialect | Role | Purpose |
| :--- | :--- | :--- |
| **StableHLO** | Serialization/Compatibility | High-level operations with backward compatibility guarantees. |
| **MHLO** | Internal Optimization | Meta-HLO dialect used for early-stage transformations and fusion. |
| **XTile** | Tiling/Codegen | Specialized dialect for tiling analysis and Triton-based code generation. |
| **Shardy** | Sharding/SPMD | Advanced sharding propagation and partitioning infrastructure. |

For details, see [MLIR Integration and Transformations](#2.2).

---

## Compilation Pipeline Flow

The compilation process transforms a high-level `HloModule` into a target-specific `Executable`. This pipeline is divided into three primary phases.

### End-to-End Compilation Flow

```mermaid
graph LR
    subgraph "Frontend"
        Input["HLO / StableHLO"]
        HloOpt["HLO Optimizers<br/>(AlgebraicSimplifier)"]
    end
    
    subgraph "Middle-end"
        BufferAsm["Buffer Assignment"]
        Sharding["SPMD Partitioning"]
        Analysis["HLO Analysis"]
    end
    
    subgraph "Backend"
        GpuComp["GPU Compiler / Thunks"]
        CpuComp["CPU Compiler / LLVM"]
        Output["Executable"]
    end
    
    Input --> HloOpt
    HloOpt --> Sharding
    Sharding --> BufferAsm
    BufferAsm --> Analysis
    Analysis --> GpuComp
    Analysis --> CpuComp
    GpuComp --> Output
    CpuComp --> Output
```

**Key Pipeline Stages:**
1.  **HLO Optimization**: Passes like `AlgebraicSimplifier` [xla/hlo/transforms/simplifiers/algebraic_simplifier.cc:16-80]() and `HloConstantFolding` perform hardware-independent graph rewrites.
2.  **SPMD Partitioning**: The `SpmdPartitioner` transforms a single-device program into a multi-device distributed program based on sharding specifications.
3.  **Buffer Assignment**: Determines memory allocation and reuse strategies for the program buffers.
4.  **Backend Codegen**: Target-specific compilers (e.g., `GpuCompiler`, `CpuCompiler`) lower the optimized HLO to machine code or runtime commands (Thunks).

**Sources:** [xla/hlo/transforms/simplifiers/algebraic_simplifier.cc:16-80](), [xla/service/compiler.h:50-100](), [xla/hlo/ir/hlo_module.cc:152-190]()

---

## HLO Analysis and Verification

To ensure correctness and performance, XLA includes a robust analysis and verification infrastructure.

### The HloVerifier

The `HloVerifier` is a critical pass that runs between transformations to ensure the HLO graph remains valid. It checks:
- **Shape Consistency**: Operands and outputs must match opcode requirements [xla/service/hlo_verifier.cc:144-200]().
- **Instruction Invariants**: Ensures instructions are correctly parented and arity is respected [xla/service/hlo_verifier.cc:118-141]().
- **Layout Validity**: Validates that memory layouts are consistent with dimension sizes.

### Indexing and Tiling Analysis
XLA uses symbolic indexing maps to understand how input indices map to output indices. This is essential for:
- **Fusion Decisions**: Determining if multiple ops can be merged into a single kernel.
- **Tiling**: Breaking large tensors into smaller blocks that fit in hardware caches.

For details, see [HLO Analysis and Indexing](#2.4).

**Sources:** [xla/service/hlo_verifier.cc:118-200](), [xla/hlo/parser/hlo_parser.cc:123-216]()

---

## Summary of Core Data Structures

| Class | Description | Source |
| :--- | :--- | :--- |
| `HloModule` | Top-level container for an XLA program. | [xla/hlo/ir/hlo_module.h:94]() |
| `HloComputation` | A collection of instructions; the entry point is `main`. | [xla/hlo/ir/hlo_computation.h:60]() |
| `HloInstruction` | An individual operation (e.g., `Add`, `Dot`, `Convolution`). | [xla/hlo/ir/hlo_instruction.h:104]() |
| `Shape` | Metadata describing tensor rank, dimensions, and element type. | [xla/shape.h]() |
| `Literal` | Concrete data values used for constants and inputs/outputs. | [xla/literal.h]() |

**Sources:** [xla/hlo/ir/hlo_module.h:94](), [xla/hlo/ir/hlo_computation.h:60](), [xla/hlo/ir/hlo_instruction.h:104]()

---

# Page: HLO IR and Shape System

# HLO IR and Shape System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/operation_semantics.md](docs/operation_semantics.md)
- [docs/shapes.md](docs/shapes.md)
- [xla/backends/cpu/codegen/vector_ir_builder.cc](xla/backends/cpu/codegen/vector_ir_builder.cc)
- [xla/hlo/builder/BUILD](xla/hlo/builder/BUILD)
- [xla/hlo/builder/sharding_builder.cc](xla/hlo/builder/sharding_builder.cc)
- [xla/hlo/builder/sharding_builder.h](xla/hlo/builder/sharding_builder.h)
- [xla/hlo/builder/value_inference.cc](xla/hlo/builder/value_inference.cc)
- [xla/hlo/builder/xla_builder.cc](xla/hlo/builder/xla_builder.cc)
- [xla/hlo/builder/xla_builder.h](xla/hlo/builder/xla_builder.h)
- [xla/hlo/builder/xla_builder_test.cc](xla/hlo/builder/xla_builder_test.cc)
- [xla/hlo/ir/BUILD](xla/hlo/ir/BUILD)
- [xla/hlo/ir/hlo_computation.cc](xla/hlo/ir/hlo_computation.cc)
- [xla/hlo/ir/hlo_computation.h](xla/hlo/ir/hlo_computation.h)
- [xla/hlo/ir/hlo_instruction.cc](xla/hlo/ir/hlo_instruction.cc)
- [xla/hlo/ir/hlo_instruction.h](xla/hlo/ir/hlo_instruction.h)
- [xla/hlo/ir/hlo_instruction_test.cc](xla/hlo/ir/hlo_instruction_test.cc)
- [xla/hlo/ir/hlo_instructions.cc](xla/hlo/ir/hlo_instructions.cc)
- [xla/hlo/ir/hlo_instructions.h](xla/hlo/ir/hlo_instructions.h)
- [xla/hlo/ir/hlo_module.cc](xla/hlo/ir/hlo_module.cc)
- [xla/hlo/ir/hlo_module.h](xla/hlo/ir/hlo_module.h)
- [xla/hlo/ir/hlo_module_metadata.h](xla/hlo/ir/hlo_module_metadata.h)
- [xla/hlo/ir/hlo_module_test.cc](xla/hlo/ir/hlo_module_test.cc)
- [xla/hlo/ir/hlo_original_value.cc](xla/hlo/ir/hlo_original_value.cc)
- [xla/hlo/ir/hlo_original_value.h](xla/hlo/ir/hlo_original_value.h)
- [xla/hlo/ir/hlo_original_value_test.cc](xla/hlo/ir/hlo_original_value_test.cc)
- [xla/hlo/ir/hlo_original_value_util.cc](xla/hlo/ir/hlo_original_value_util.cc)
- [xla/hlo/ir/hlo_original_value_util.h](xla/hlo/ir/hlo_original_value_util.h)
- [xla/hlo/ir/hlo_schedule.cc](xla/hlo/ir/hlo_schedule.cc)
- [xla/hlo/ir/hlo_schedule.h](xla/hlo/ir/hlo_schedule.h)
- [xla/hlo/ir/stack_frames.cc](xla/hlo/ir/stack_frames.cc)
- [xla/hlo/ir/stack_frames.h](xla/hlo/ir/stack_frames.h)
- [xla/hlo/ir/stack_frames_test.cc](xla/hlo/ir/stack_frames_test.cc)
- [xla/hlo/parser/hlo_parser.cc](xla/hlo/parser/hlo_parser.cc)
- [xla/hlo/parser/hlo_parser_test.cc](xla/hlo/parser/hlo_parser_test.cc)
- [xla/hlo/transforms/expanders/dot_decomposer.cc](xla/hlo/transforms/expanders/dot_decomposer.cc)
- [xla/hlo/transforms/expanders/dot_decomposer_test.cc](xla/hlo/transforms/expanders/dot_decomposer_test.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.cc](xla/hlo/transforms/simplifiers/flatten_call_graph.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.h](xla/hlo/transforms/simplifiers/flatten_call_graph.h)
- [xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc](xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc)
- [xla/literal.cc](xla/literal.cc)
- [xla/literal.h](xla/literal.h)
- [xla/literal_test.cc](xla/literal_test.cc)
- [xla/literal_util.cc](xla/literal_util.cc)
- [xla/literal_util.h](xla/literal_util.h)
- [xla/service/hlo.proto](xla/service/hlo.proto)
- [xla/service/hlo_instruction_test.cc](xla/service/hlo_instruction_test.cc)
- [xla/service/hlo_module_test.cc](xla/service/hlo_module_test.cc)
- [xla/service/hlo_verifier.cc](xla/service/hlo_verifier.cc)
- [xla/service/hlo_verifier.h](xla/service/hlo_verifier.h)
- [xla/service/hlo_verifier_test.cc](xla/service/hlo_verifier_test.cc)
- [xla/service/layout_normalization.cc](xla/service/layout_normalization.cc)
- [xla/service/layout_normalization_test.cc](xla/service/layout_normalization_test.cc)
- [xla/service/propagate_original_value_test.cc](xla/service/propagate_original_value_test.cc)
- [xla/shape_tree.h](xla/shape_tree.h)
- [xla/shape_tree_test.cc](xla/shape_tree_test.cc)
- [xla/shape_util.cc](xla/shape_util.cc)
- [xla/shape_util.h](xla/shape_util.h)
- [xla/shape_util_test.cc](xla/shape_util_test.cc)
- [xla/tests/constraint_propagator.cc](xla/tests/constraint_propagator.cc)
- [xla/tests/constraint_propagator.h](xla/tests/constraint_propagator.h)
- [xla/tests/constraint_propagator_test.cc](xla/tests/constraint_propagator_test.cc)
- [xla/tests/constraint_state.h](xla/tests/constraint_state.h)
- [xla/tests/replay_test.cc](xla/tests/replay_test.cc)
- [xla/tests/rng_test.cc](xla/tests/rng_test.cc)
- [xla/tests/scatter_test.cc](xla/tests/scatter_test.cc)
- [xla/tests/stochastic_convert_test.cc](xla/tests/stochastic_convert_test.cc)
- [xla/tests/test_utils.cc](xla/tests/test_utils.cc)
- [xla/tests/test_utils.h](xla/tests/test_utils.h)
- [xla/tests/test_utils_test.cc](xla/tests/test_utils_test.cc)
- [xla/tests/tile_assignment_test.cc](xla/tests/tile_assignment_test.cc)
- [xla/tests/token_hlo_test.cc](xla/tests/token_hlo_test.cc)
- [xla/tests/tuple_test.cc](xla/tests/tuple_test.cc)
- [xla/tuple_tree.cc](xla/tuple_tree.cc)
- [xla/tuple_tree.h](xla/tuple_tree.h)
- [xla/tuple_tree_test.cc](xla/tuple_tree_test.cc)
- [xla/xla_data.proto](xla/xla_data.proto)

</details>



## Purpose and Scope

This document describes XLA's High-Level Optimizer (HLO) intermediate representation, the core IR used throughout XLA's compilation pipeline. HLO represents computations as directed acyclic graphs (DAGs) composed of three main abstractions:

- **HloModule**: The top-level container, analogous to a complete program.
- **HloComputation**: A function-like entity containing instructions.
- **HloInstruction**: Individual operations in the computation graph.

The document also covers the **Shape** system that describes tensor types and layouts, and the **HLO Parser** that converts textual HLO to in-memory structures.

For optimization passes that transform HLO, see [Compilation Pipeline Overview](). For MLIR integration, see [MLIR Integration and Transformations]().

---

## HLO IR Architecture Overview

The HLO IR is organized hierarchically. An `HloModule` contains multiple `HloComputation` objects, which in turn contain `HloInstruction` objects.

### Code Entity Relationship Diagram

```mermaid
graph TB
    HloModule["HloModule<br/>xla/hlo/ir/hlo_module.h<br/>Complete program"]
    
    EntryComp["entry_computation_<br/>HloComputation*<br/>Main function"]
    EmbeddedComps["computations_<br/>vector&lt;unique_ptr&lt;HloComputation&gt;&gt;<br/>All computations"]
    
    HloComputation["HloComputation<br/>xla/hlo/ir/hlo_computation.h<br/>Function-like entity"]
    
    Instructions["instructions_<br/>HloInstructionList<br/>Instruction list"]
    RootInstr["root_instruction_<br/>HloInstruction*<br/>Return value"]
    ParamInstrs["param_instructions_<br/>vector&lt;HloInstruction*&gt;<br/>Parameters"]
    
    HloInstruction["HloInstruction<br/>xla/hlo/ir/hlo_instruction.h<br/>Individual operation"]
    
    Operands["operands_<br/>PtrVec&lt;HloInstruction*&gt;<br/>Input values"]
    Users["users_<br/>Users container<br/>Consumer instructions"]
    InstrShape["shape_<br/>Shape<br/>Output type"]
    Opcode["opcode_<br/>HloOpcode<br/>Operation type"]
    
    HloModule --> EntryComp
    HloModule --> EmbeddedComps
    EmbeddedComps --> HloComputation
    EntryComp --> HloComputation
    
    HloComputation --> Instructions
    HloComputation --> RootInstr
    HloComputation --> ParamInstrs
    Instructions --> HloInstruction
    RootInstr --> HloInstruction
    ParamInstrs --> HloInstruction
    
    HloInstruction --> Operands
    HloInstruction --> Users
    HloInstruction --> InstrShape
    HloInstruction --> Opcode
    
    Operands --> HloInstruction
    Users --> HloInstruction
```

**Sources:** [xla/hlo/ir/hlo_module.h:94-106](), [xla/hlo/ir/hlo_computation.h:155-202](), [xla/hlo/ir/hlo_instruction.h:214-300]()

---

## HloModule

`HloModule` is the top-level container for an HLO program. It owns all computations and maintains module-level metadata.

### HloModule Structure

```mermaid
graph TB
    HloModule["HloModule"]
    
    subgraph "Core Components"
        EntryComp["entry_computation_<br/>HloComputation*<br/>Main computation"]
        Computations["computations_<br/>vector&lt;unique_ptr&lt;HloComputation&gt;&gt;<br/>All computations"]
        Config["config_<br/>shared_ptr&lt;HloModuleConfig&gt;<br/>Configuration"]
    end
    
    subgraph "Metadata"
        Name["name_<br/>string<br/>Module name"]
        UniqueId["unique_id_<br/>int64_t<br/>Global unique ID"]
        CompEnvs["comp_envs_<br/>unique_ptr&lt;CompilationEnvironments&gt;<br/>Compilation settings"]
    end
    
    subgraph "Aliasing and Scheduling"
        InputOutputAlias["input_output_alias_config_<br/>HloInputOutputAliasConfig<br/>Buffer aliasing"]
        BufferDonor["buffer_donor_config_<br/>HloBufferDonorConfig<br/>Buffer donation"]
        Schedule["schedule_<br/>optional&lt;HloSchedule&gt;<br/>Instruction ordering"]
    end
    
    HloModule --> EntryComp
    HloModule --> Computations
    HloModule --> Config
    HloModule --> Name
    HloModule --> UniqueId
    HloModule --> CompEnvs
    HloModule --> InputOutputAlias
    HloModule --> BufferDonor
    HloModule --> Schedule
```

**Sources:** [xla/hlo/ir/hlo_module.h:94-150](), [xla/hlo/ir/hlo_module.cc:90-122]()

### Module Construction and Management

Modules are created with a name and configuration. The `CompilationEnvironments` must not be null [xla/hlo/ir/hlo_module.h:97-99]().

Key methods:

| Method | Purpose |
|--------|---------|
| `AddEntryComputation` | Sets the module's entry point [xla/hlo/ir/hlo_module.cc:157-176]() |
| `AddEmbeddedComputation` | Adds nested computation [xla/hlo/ir/hlo_module.cc:202-210]() |
| `RemoveEmbeddedComputation` | Removes unused computation [xla/hlo/ir/hlo_module.cc:212-230]() |
| `Clone` | Deep copy of entire module [xla/hlo/ir/hlo_module.cc:327-331]() |
| `ReplaceEntryComputation` | Replaces the entry point with an existing computation [xla/hlo/ir/hlo_module.cc:139-146]() |

**Sources:** [xla/hlo/ir/hlo_module.h:108-135](), [xla/hlo/ir/hlo_module.cc:139-331]()

---

## HloComputation

`HloComputation` represents a function in HLO. It contains instructions, parameters, and a root (return value).

### HloComputation Structure

`HloComputation` maintains a list of `HloInstructionInfo` objects [xla/hlo/ir/hlo_computation.h:160-162](). It tracks caller and callee relationships to maintain the call graph [xla/hlo/ir/hlo_computation.h:180-185]().

### Building Computations

Use `HloComputation::Builder` to construct computations. The `Build` method automatically identifies the root instruction if not specified [xla/hlo/ir/hlo_computation.cc:139-153]().

Key methods for instruction management:

| Method | Purpose |
|--------|---------|
| `AddInstruction` | Adds instruction and updates parent pointers [xla/hlo/ir/hlo_computation.cc:536-548]() |
| `RemoveInstruction` | Removes instruction and updates users [xla/hlo/ir/hlo_computation.cc:638-662]() |
| `ReplaceInstruction` | Replaces all uses of old with new [xla/hlo/ir/hlo_computation.cc:740-754]() |
| `MakeInstructionPostOrder` | Returns instructions in post-order for traversal [xla/hlo/ir/hlo_computation.cc:1030-1045]() |

**Sources:** [xla/hlo/ir/hlo_computation.h:83-200](), [xla/hlo/ir/hlo_computation.cc:139-1045]()

---

## HloInstruction

`HloInstruction` is the fundamental unit of computation. It represents an atomic operation in the HLO DAG.

### Core Architecture

```mermaid
graph TB
    HloInstruction["HloInstruction<br/>xla/hlo/ir/hlo_instruction.h"]
    
    subgraph "Data Structures"
        Operands["operands_<br/>PtrVec&lt;HloInstruction*&gt;<br/>Inputs"]
        Users["users_<br/>Users<br/>Consumer instructions"]
    end
    
    subgraph "Metadata"
        Opcode["opcode_<br/>HloOpcode<br/>Operation type"]
        Shape["shape_<br/>Shape<br/>Output type"]
        Metadata["metadata_<br/>OpMetadata*<br/>Source location"]
    end
    
    HloInstruction --> Opcode
    HloInstruction --> Shape
    HloInstruction --> Operands
    HloInstruction --> Users
    HloInstruction --> Metadata
```

**Sources:** [xla/hlo/ir/hlo_instruction.h:214-350](), [xla/hlo/ir/hlo_instruction.cc:104-107]()

### User Management

`HloInstruction` uses a specialized `Users` container that transitions from a `std::vector` to an `absl::flat_hash_map` when the number of users exceeds a threshold (`kMapThreshold`) to maintain $O(1)$ lookup performance [xla/hlo/ir/hlo_instruction.cc:123-140]().

### Instruction Specialization

Specialized behaviors are implemented in subclasses within `xla/hlo/ir/hlo_instructions.h`. For example:
- `HloBatchNormInstruction`: Handles epsilon and feature index [xla/hlo/ir/hlo_instructions.h:99-140]().
- `HloFftInstruction`: Manages FFT type and window [xla/hlo/ir/hlo_instructions.h:195-220]().
- `HloDimensionsInstruction`: Base class for ops with a dimensions vector (e.g., Transpose, Reduce) [xla/hlo/ir/hlo_instructions.h:61-97]().

**Sources:** [xla/hlo/ir/hlo_instructions.h:61-220](), [xla/hlo/ir/hlo_instructions.cc:146-178]()

---

## Shape System

The `Shape` class is the fundamental type descriptor in XLA.

### Shape Representation

Shapes are variant-based, where the internal state depends on the `PrimitiveType` [xla/shape.h:61-682]().

| Category | Description |
|----------|-------------|
| **Array** | Contains `DimensionVector`, dynamic dimension flags, and optional `Layout` [xla/shape.h:178-224](). |
| **Tuple** | A recursive container of other `Shape` objects. |
| **Token/Opaque** | Special types for control flow and opaque pointers. |

### Dynamic Dimensions

XLA supports **Bounded Dynamic** shapes (dimension has an upper bound) and **Unbounded Dynamic** shapes (size is `Shape::kUnboundedSize`) [xla/shape.h:178-224]().

**Sources:** [xla/shape.h:61-682](), [xla/shape.cc:46-413]()

---

## HLO Parser and Verifier

### HLO Parser

The `HloParser` converts textual HLO representation into an in-memory `HloModule`. It handles complex instruction attributes, nested computations, and shape inference [xla/hlo/parser/hlo_parser.cc:16-121]().

If a result shape is not provided in the text, the parser can infer it for most ops using `CanInferShape` [xla/hlo/parser/hlo_parser.cc:123-216]().

### HLO Verifier

The `HloVerifier` (and specifically `ShapeVerifier`) ensures that the HLO IR is internally consistent.

Key verification checks:
- **Operand Counts**: Matches `HloOpcodeArity` [xla/service/hlo_verifier.cc:124-127]().
- **Shape Matching**: Validates that instruction output shapes match expected results from `ShapeInference` [xla/service/hlo_verifier.cc:160-200]().
- **Computation Integrity**: Ensures instructions belong to the correct computation [xla/service/hlo_verifier_test.cc:131-152]().

**Sources:** [xla/hlo/parser/hlo_parser.cc:16-216](), [xla/service/hlo_verifier.cc:81-200](), [xla/service/hlo_verifier_test.cc:131-152]()

---

# Page: MLIR Integration and Transformations

# MLIR Integration and Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/llvm/build.patch](third_party/llvm/build.patch)
- [third_party/llvm/generated.patch](third_party/llvm/generated.patch)
- [third_party/llvm/workspace.bzl](third_party/llvm/workspace.bzl)
- [third_party/shardy/temporary.patch](third_party/shardy/temporary.patch)
- [third_party/shardy/workspace.bzl](third_party/shardy/workspace.bzl)
- [third_party/stablehlo/temporary.patch](third_party/stablehlo/temporary.patch)
- [third_party/stablehlo/workspace.bzl](third_party/stablehlo/workspace.bzl)
- [third_party/triton/common/llvm_cl921066454.patch](third_party/triton/common/llvm_cl921066454.patch)
- [third_party/triton/common/series.bzl](third_party/triton/common/series.bzl)
- [xla/backends/cpu/codegen/execution_engine.h](xla/backends/cpu/codegen/execution_engine.h)
- [xla/backends/cpu/codegen/jit_compiler.cc](xla/backends/cpu/codegen/jit_compiler.cc)
- [xla/backends/cpu/codegen/jit_compiler.h](xla/backends/cpu/codegen/jit_compiler.h)
- [xla/backends/cpu/codegen/jit_compiler_test.cc](xla/backends/cpu/codegen/jit_compiler_test.cc)
- [xla/backends/cpu/codegen/object_loader.cc](xla/backends/cpu/codegen/object_loader.cc)
- [xla/backends/cpu/codegen/object_loader.h](xla/backends/cpu/codegen/object_loader.h)
- [xla/backends/cpu/codegen/object_loader_test.cc](xla/backends/cpu/codegen/object_loader_test.cc)
- [xla/backends/gpu/codegen/emitters/tests/transpose/packed_transpose_s16.hlo](xla/backends/gpu/codegen/emitters/tests/transpose/packed_transpose_s16.hlo)
- [xla/backends/gpu/codegen/emitters/tests/transpose/packed_transpose_two_heroes.hlo](xla/backends/gpu/codegen/emitters/tests/transpose/packed_transpose_two_heroes.hlo)
- [xla/hlo/builder/lib/math.cc](xla/hlo/builder/lib/math.cc)
- [xla/hlo/builder/lib/math.h](xla/hlo/builder/lib/math.h)
- [xla/hlo/translate/hlo_to_mhlo/BUILD](xla/hlo/translate/hlo_to_mhlo/BUILD)
- [xla/hlo/translate/hlo_to_mhlo/attribute_importer.cc](xla/hlo/translate/hlo_to_mhlo/attribute_importer.cc)
- [xla/hlo/translate/hlo_to_mhlo/attribute_importer.h](xla/hlo/translate/hlo_to_mhlo/attribute_importer.h)
- [xla/hlo/translate/hlo_to_mhlo/hlo_function_importer.cc](xla/hlo/translate/hlo_to_mhlo/hlo_function_importer.cc)
- [xla/hlo/translate/hlo_to_mhlo/hlo_module_importer.cc](xla/hlo/translate/hlo_to_mhlo/hlo_module_importer.cc)
- [xla/hlo/translate/hlo_to_mhlo/tests/import.hlo](xla/hlo/translate/hlo_to_mhlo/tests/import.hlo)
- [xla/hlo/translate/mhlo_to_hlo/BUILD](xla/hlo/translate/mhlo_to_hlo/BUILD)
- [xla/hlo/translate/mhlo_to_hlo/attribute_exporter.cc](xla/hlo/translate/mhlo_to_hlo/attribute_exporter.cc)
- [xla/hlo/translate/mhlo_to_hlo/attribute_exporter.h](xla/hlo/translate/mhlo_to_hlo/attribute_exporter.h)
- [xla/hlo/translate/mhlo_to_hlo/attribute_exporter_test.cc](xla/hlo/translate/mhlo_to_hlo/attribute_exporter_test.cc)
- [xla/hlo/translate/mhlo_to_hlo/gen_hlo_op_writer.td](xla/hlo/translate/mhlo_to_hlo/gen_hlo_op_writer.td)
- [xla/hlo/translate/mhlo_to_hlo/mlir_hlo_to_hlo.cc](xla/hlo/translate/mhlo_to_hlo/mlir_hlo_to_hlo.cc)
- [xla/hlo/translate/mhlo_to_hlo/tests/BUILD](xla/hlo/translate/mhlo_to_hlo/tests/BUILD)
- [xla/hlo/translate/mhlo_to_hlo/tests/composite_with_regions.mlir](xla/hlo/translate/mhlo_to_hlo/tests/composite_with_regions.mlir)
- [xla/hlo/translate/mhlo_to_hlo/tests/export.mlir](xla/hlo/translate/mhlo_to_hlo/tests/export.mlir)
- [xla/hlo/translate/mhlo_to_hlo/translate.cc](xla/hlo/translate/mhlo_to_hlo/translate.cc)
- [xla/hlo/translate/tests/stablehlo.mlir](xla/hlo/translate/tests/stablehlo.mlir)
- [xla/mlir_hlo/BUILD](xla/mlir_hlo/BUILD)
- [xla/mlir_hlo/mhlo/IR/hlo_ops.cc](xla/mlir_hlo/mhlo/IR/hlo_ops.cc)
- [xla/mlir_hlo/mhlo/IR/hlo_ops.td](xla/mlir_hlo/mhlo/IR/hlo_ops.td)
- [xla/mlir_hlo/mhlo/IR/hlo_ops_attrs.td](xla/mlir_hlo/mhlo/IR/hlo_ops_attrs.td)
- [xla/mlir_hlo/mhlo/IR/mhlo_bytecode.cc](xla/mlir_hlo/mhlo/IR/mhlo_bytecode.cc)
- [xla/mlir_hlo/mhlo/transforms/chlo_legalize_to_hlo/chlo_legalize_to_hlo_pass.cc](xla/mlir_hlo/mhlo/transforms/chlo_legalize_to_hlo/chlo_legalize_to_hlo_pass.cc)
- [xla/mlir_hlo/mhlo/transforms/hlo_legalize_to_stablehlo/hlo_legalize_to_stablehlo.cc](xla/mlir_hlo/mhlo/transforms/hlo_legalize_to_stablehlo/hlo_legalize_to_stablehlo.cc)
- [xla/mlir_hlo/mhlo/transforms/hlo_legalize_to_stablehlo/hlo_legalize_to_stablehlo_pass.cc](xla/mlir_hlo/mhlo/transforms/hlo_legalize_to_stablehlo/hlo_legalize_to_stablehlo_pass.cc)
- [xla/mlir_hlo/mhlo/transforms/mhlo_passes.td](xla/mlir_hlo/mhlo/transforms/mhlo_passes.td)
- [xla/mlir_hlo/mhlo/transforms/stablehlo_legalize_to_hlo/stablehlo_legalize_to_hlo.cc](xla/mlir_hlo/mhlo/transforms/stablehlo_legalize_to_hlo/stablehlo_legalize_to_hlo.cc)
- [xla/mlir_hlo/stablehlo_ext/transforms/chlo_preserve_high_level_ops.cpp](xla/mlir_hlo/stablehlo_ext/transforms/chlo_preserve_high_level_ops.cpp)
- [xla/mlir_hlo/stablehlo_ext/transforms/chlo_recompose_ops.cpp](xla/mlir_hlo/stablehlo_ext/transforms/chlo_recompose_ops.cpp)
- [xla/mlir_hlo/tests/Dialect/chlo/chlo_legalize_to_mhlo.mlir](xla/mlir_hlo/tests/Dialect/chlo/chlo_legalize_to_mhlo.mlir)
- [xla/mlir_hlo/tests/Dialect/mhlo/hlo-legalize-to-stablehlo.mlir](xla/mlir_hlo/tests/Dialect/mhlo/hlo-legalize-to-stablehlo.mlir)
- [xla/mlir_hlo/tests/Dialect/mhlo/mhlo_ops_prettyprint.mlir](xla/mlir_hlo/tests/Dialect/mhlo/mhlo_ops_prettyprint.mlir)
- [xla/mlir_hlo/tests/Dialect/mhlo/ops.mlir](xla/mlir_hlo/tests/Dialect/mhlo/ops.mlir)
- [xla/mlir_hlo/tests/Dialect/mhlo/stablehlo-legalize-to-hlo.mlir](xla/mlir_hlo/tests/Dialect/mhlo/stablehlo-legalize-to-hlo.mlir)
- [xla/mlir_hlo/tests/stablehlo_ext/chlo_preserve_high_level_ops.mlir](xla/mlir_hlo/tests/stablehlo_ext/chlo_preserve_high_level_ops.mlir)
- [xla/mlir_hlo/tests/stablehlo_ext/chlo_recompose_ops.mlir](xla/mlir_hlo/tests/stablehlo_ext/chlo_recompose_ops.mlir)
- [xla/pjrt/c/pjrt_c_api_triton_extension.h](xla/pjrt/c/pjrt_c_api_triton_extension.h)
- [xla/pjrt/c/pjrt_c_api_triton_internal.cc](xla/pjrt/c/pjrt_c_api_triton_internal.cc)
- [xla/pjrt/maybe_owning_mlir_module.h](xla/pjrt/maybe_owning_mlir_module.h)
- [xla/pjrt/mlir_to_hlo.cc](xla/pjrt/mlir_to_hlo.cc)
- [xla/pjrt/mlir_to_hlo.h](xla/pjrt/mlir_to_hlo.h)
- [xla/pjrt/mlir_to_hlo_test.cc](xla/pjrt/mlir_to_hlo_test.cc)
- [xla/pjrt/triton.h](xla/pjrt/triton.h)
- [xla/pjrt/triton_rocm.cc](xla/pjrt/triton_rocm.cc)
- [xla/python/ifrt/client_impl_test_lib.cc](xla/python/ifrt/client_impl_test_lib.cc)
- [xla/python/ifrt/custom_call_program_serdes_test.cc](xla/python/ifrt/custom_call_program_serdes_test.cc)
- [xla/python/ifrt/hlo/BUILD](xla/python/ifrt/hlo/BUILD)
- [xla/python/ifrt/hlo/hlo_program.cc](xla/python/ifrt/hlo/hlo_program.cc)
- [xla/python/ifrt/hlo/hlo_program.h](xla/python/ifrt/hlo/hlo_program.h)
- [xla/python/ifrt/hlo/hlo_program_serdes.cc](xla/python/ifrt/hlo/hlo_program_serdes.cc)
- [xla/python/ifrt/hlo/hlo_program_serdes_test.cc](xla/python/ifrt/hlo/hlo_program_serdes_test.cc)
- [xla/python/ifrt/hlo/hlo_program_test.cc](xla/python/ifrt/hlo/hlo_program_test.cc)
- [xla/python/ifrt/ir/ifrt_ir_program_serdes_test.cc](xla/python/ifrt/ir/ifrt_ir_program_serdes_test.cc)
- [xla/python/ifrt/ir/transforms/ifrt_compile_atom_program_pass.cc](xla/python/ifrt/ir/transforms/ifrt_compile_atom_program_pass.cc)
- [xla/python/ifrt/layout_serdes_test.cc](xla/python/ifrt/layout_serdes_test.cc)
- [xla/python/ifrt/sharding_serdes_test.cc](xla/python/ifrt/sharding_serdes_test.cc)
- [xla/python/ifrt/sharding_spec_serdes_test.cc](xla/python/ifrt/sharding_spec_serdes_test.cc)
- [xla/python/pjrt_ifrt/pjrt_layout_serdes_test.cc](xla/python/pjrt_ifrt/pjrt_layout_serdes_test.cc)
- [xla/python/pjrt_ifrt/xla_sharding_serdes_test.cc](xla/python/pjrt_ifrt/xla_sharding_serdes_test.cc)
- [xla/python/pjrt_ifrt/xla_sharding_spec_serdes_test.cc](xla/python/pjrt_ifrt/xla_sharding_spec_serdes_test.cc)
- [xla/service/gpu/llvm_gpu_backend/BUILD](xla/service/gpu/llvm_gpu_backend/BUILD)
- [xla/service/gpu/llvm_gpu_backend/amdgpu_backend.cc](xla/service/gpu/llvm_gpu_backend/amdgpu_backend.cc)
- [xla/service/gpu/llvm_gpu_backend/amdgpu_backend.h](xla/service/gpu/llvm_gpu_backend/amdgpu_backend.h)
- [xla/service/gpu/llvm_gpu_backend/spirv_backend.cc](xla/service/gpu/llvm_gpu_backend/spirv_backend.cc)
- [xla/service/gpu/llvm_gpu_backend/spirv_backend.h](xla/service/gpu/llvm_gpu_backend/spirv_backend.h)
- [xla/service/gpu/llvm_gpu_backend/spirv_backend_test.cc](xla/service/gpu/llvm_gpu_backend/spirv_backend_test.cc)
- [xla/service/spmd/shardy/sdy_round_trip/dedup_meshes.cc](xla/service/spmd/shardy/sdy_round_trip/dedup_meshes.cc)
- [xla/service/spmd/shardy/sdy_round_trip/dedup_meshes.h](xla/service/spmd/shardy/sdy_round_trip/dedup_meshes.h)
- [xla/service/spmd/shardy/test/dedup_meshes.mlir](xla/service/spmd/shardy/test/dedup_meshes.mlir)
- [xla/service/spmd/shardy/test/sdy_round_trip_export_pipeline.mlir](xla/service/spmd/shardy/test/sdy_round_trip_export_pipeline.mlir)

</details>



This document covers XLA's integration with MLIR (Multi-Level Intermediate Representation) infrastructure and the transformation pipelines that convert between different MLIR dialects. This includes the dialect hierarchy from high-level representations down to LLVM IR, type conversion systems, and bufferization processes that prepare operations for code generation.

For information about the core HLO IR representation that feeds into these transformations, see [HLO IR and Shape System](2.1). For details about GPU-specific compilation that consumes MLIR transformations, see [GPU Compiler](3.1).

## MLIR Infrastructure and Dependencies

XLA builds upon LLVM's MLIR infrastructure to implement a multi-level compilation pipeline. The system manages dependencies on specific LLVM and dialect versions through controlled workspace configurations.

### LLVM Integration

XLA maintains a specific LLVM commit and applies targeted patches to ensure compatibility. The LLVM integration provides the foundation for all MLIR dialect operations and transformations.

```mermaid
graph TD
    LLVM["LLVM Project<br/>llvm-project"] --> MLIRCore["MLIR Core<br/>Infrastructure"]
    MLIRCore --> Dialects["Built-in Dialects<br/>func, tensor, memref"]
    MLIRCore --> TypeSystem["MLIR Type System<br/>Type converters"]
    MLIRCore --> PatternRewrite["Pattern Rewriting<br/>Infrastructure"]
    
    XLAPatches["XLA-specific<br/>Patches"] --> LLVM
    WorkspaceConfig["workspace.bzl<br/>Configuration"] --> LLVM
```

Sources: [third_party/llvm/workspace.bzl:1-28]()

### External Dialect Dependencies

XLA integrates with external MLIR dialects, particularly StableHLO for interoperability and Shardy for sharding transformations.

```mermaid
graph LR
    StableHLO["StableHLO Dialect<br/>openxla/stablehlo"] --> VhloDialect["VHLO<br/>(Versioned HLO)"]
    StableHLO --> StableHloOps["StableHLO Operations"]
    StableHLO --> InterpreterDialect["Interpreter Dialect<br/>Reference implementation"]
    
    Shardy["Shardy Project<br/>openxla/shardy"] --> ShardingOps["Sharding Operations"]
    Shardy --> RefinementPasses["Shape Refinement<br/>Polymorphic shapes"]
    
    Patches["Temporary Patches<br/>Integration fixes"] --> StableHLO
    Patches --> Shardy
```

Sources: [third_party/stablehlo/workspace.bzl:1-20](), [third_party/shardy/workspace.bzl:1-16](), [third_party/stablehlo/temporary.patch:1-34]()

## Dialect Hierarchy and Transformations

XLA implements a hierarchical dialect transformation pipeline that progressively lowers high-level operations to hardware-specific representations.

### Dialect Transformation Pipeline

The transformation pipeline converts between multiple MLIR dialects, each serving specific purposes in the compilation flow. XLA provides registration for these dialects and passes via `RegisterAllHloDialects`.

```mermaid
graph TD
    CHLO["CHLO Dialect<br/>(Client HLO)"] --> MHLO["MHLO Dialect<br/>(Machine HLO)"]
    MHLO --> StableHLO["StableHLO Dialect<br/>(Portable HLO)"]
    StableHLO --> SDY["SDY Dialect<br/>(Shardy)"]
    
    subgraph "Transformation Passes"
        ChloToMhlo["createChloLegalizeToHighLevelMhloPass"]
        ChloToStablehlo["createChloLegalizeToStablehloPass"]
        SdyRoundTrip["addSdyRoundTripExportPipeline"]
        Recompose["createChloRecomposeOpsPass"]
    end
    
    CHLO --> Recompose
    Recompose --> ChloToMhlo
    ChloToMhlo --> MHLO
    CHLO --> ChloToStablehlo
    ChloToStablehlo --> StableHLO
    StableHLO --> SdyRoundTrip
    SdyRoundTrip --> SDY
```

Sources: [xla/pjrt/mlir_to_hlo.cc:87-96](), [xla/pjrt/mlir_to_hlo.cc:130-142](), [xla/hlo/translate/mhlo_to_hlo/mlir_hlo_to_hlo.cc:106-115]()

### StableHLO and MHLO Integration

XLA manages bidirectional conversion between MLIR dialects and the native XLA HLO representation. The `MlirToXlaComputation` function orchestrates the lowering of MLIR modules to `XlaComputation`.

```mermaid
graph LR
    subgraph "MLIR to HLO Conversion"
        MlirModule["mlir::ModuleOp"]
        PassManager["mlir::PassManager"]
        MhloToHlo["MlirHloToHlo"]
        XlaComp["XlaComputation"]
    end

    subgraph "Code Entities"
        AttrExporter["AttributeExporter<br/>Export Attributes"]
        LiteralExporter["LiteralExporter<br/>Export Literals"]
        LocExporter["LocationExporter<br/>Export Source Info"]
    end

    MlirModule --> PassManager
    PassManager --> MhloToHlo
    MhloToHlo --> AttrExporter
    MhloToHlo --> LiteralExporter
    MhloToHlo --> LocExporter
    LocExporter --> XlaComp
```

Sources: [xla/pjrt/mlir_to_hlo.cc:98-155](), [xla/hlo/translate/mhlo_to_hlo/mlir_hlo_to_hlo.cc:94-100](), [xla/hlo/translate/mhlo_to_hlo/BUILD:175-189]()

## Bufferization and Shape Refinement

### Bufferization Pipeline

Bufferization transforms tensor-based operations into memref-based operations. XLA utilizes MLIR's bufferization infrastructure to manage memory allocation and layout decisions.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `OneShotBufferizePass` | Primary pass for module-level bufferization. | [xla/pjrt/mlir_to_hlo.cc:152-155]() |
| `HloTypeConverter` | Handles conversion between tensor and memref types. | [xla/hlo/translate/mhlo_to_hlo/mlir_hlo_to_hlo.cc:100-105]() |
| `TypeToShape` | Converts MLIR types back to XLA `Shape` objects. | [xla/hlo/translate/mhlo_to_hlo/type_to_shape.h:1-20]() |

Sources: [xla/hlo/translate/mhlo_to_hlo/mlir_hlo_to_hlo.cc:100-105](), [xla/pjrt/mlir_to_hlo.cc:152-155]()

### Shape Refinement and Polymorphic Shapes

XLA provides infrastructure for refining polymorphic shapes, which is crucial for optimizing operations with dynamic dimensions. This is particularly relevant for `CHLO` operations like `RaggedDotOp`.

```mermaid
graph TD
    subgraph "Shape Inference Infrastructure"
        InferInterface["InferShapedTypeOpInterface"]
        RaggedDot["CHLO_RaggedDotOp"]
        Mulhi["CHLO_MulhiOp"]
    end
    
    subgraph "Implementation"
        InferRagged["inferRaggedDotOp"]
        InferMulhi["INFER_RETURN_TYPE_COMPONENTS_FROM_OPERANDS(MulhiOp)"]
    end
    
    RaggedDot --> InferInterface
    InferInterface --> InferRagged
    Mulhi --> InferMulhi
```

Sources: [third_party/stablehlo/temporary.patch:53-70](), [third_party/stablehlo/temporary.patch:81-84](), [third_party/stablehlo/temporary.patch:92-110]()

## Integration with LLVM and Shardy

### Shardy (SDY) Integration

Shardy provides advanced sharding optimizations and propagation. XLA integrates Shardy through a round-trip pipeline that preserves sharding attributes during HLO export.

*   **Export for GSPMD**: When Shardy is enabled but the module contains GSPMD attributes, XLA falls back to GSPMD via `ExportShardyForGSPMD`. [xla/pjrt/mlir_to_hlo.cc:108-119]()
*   **Round-Trip Pipeline**: `addSdyRoundTripExportPipeline` ensures that Shardy artifacts (meshes, shardings) are preserved when converting to StableHLO for HLO consumption. [xla/pjrt/mlir_to_hlo.cc:130-132]()
*   **Tuple Handling**: Shardy cannot handle tuple arguments directly during round-tripping; XLA manages this by setting the `kUseTupleArgs` attribute and deferring tuple creation. [xla/pjrt/mlir_to_hlo.cc:165-172]()

### LLVM Backend Integration

The MLIR infrastructure lowers dialects to LLVM IR for final code generation. This includes handling platform-specific attributes and calling conventions.

*   **Triton Patches**: XLA applies patches to Triton's LLVM integration to handle mixed precision and layout heuristics. [third_party/triton/common/series.bzl:13-41]()
*   **Replica Groups**: The `StablehloOps` implementation includes verifiers for `ReplicaGroupMeshAxes` to ensure distributed operations are correctly mapped to device topologies. [third_party/stablehlo/temporary.patch:144-165]()

Sources: [xla/pjrt/mlir_to_hlo.cc:108-119](), [xla/pjrt/mlir_to_hlo.cc:165-172](), [third_party/triton/common/series.bzl:13-41]()

---

# Page: Compilation Pipeline Overview

# Compilation Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/backends/gpu/transforms/layout_assignment.cc](xla/backends/gpu/transforms/layout_assignment.cc)
- [xla/backends/gpu/transforms/layout_assignment.h](xla/backends/gpu/transforms/layout_assignment.h)
- [xla/backends/gpu/transforms/layout_assignment_test.cc](xla/backends/gpu/transforms/layout_assignment_test.cc)
- [xla/hlo/ir/dfs_hlo_visitor_test.cc](xla/hlo/ir/dfs_hlo_visitor_test.cc)
- [xla/hlo/ir/dfs_hlo_visitor_with_default.h](xla/hlo/ir/dfs_hlo_visitor_with_default.h)
- [xla/hlo/transforms/BUILD](xla/hlo/transforms/BUILD)
- [xla/hlo/transforms/bfloat16_propagation.cc](xla/hlo/transforms/bfloat16_propagation.cc)
- [xla/hlo/transforms/bfloat16_propagation.h](xla/hlo/transforms/bfloat16_propagation.h)
- [xla/hlo/transforms/bfloat16_propagation_test.cc](xla/hlo/transforms/bfloat16_propagation_test.cc)
- [xla/hlo/transforms/call_splitter.cc](xla/hlo/transforms/call_splitter.cc)
- [xla/hlo/transforms/call_splitter.h](xla/hlo/transforms/call_splitter.h)
- [xla/hlo/transforms/call_splitter_test.cc](xla/hlo/transforms/call_splitter_test.cc)
- [xla/hlo/transforms/hlo_module_stitcher.cc](xla/hlo/transforms/hlo_module_stitcher.cc)
- [xla/hlo/transforms/hlo_module_stitcher.h](xla/hlo/transforms/hlo_module_stitcher.h)
- [xla/hlo/transforms/hlo_module_stitcher_test.cc](xla/hlo/transforms/hlo_module_stitcher_test.cc)
- [xla/hlo/transforms/host_offloader.cc](xla/hlo/transforms/host_offloader.cc)
- [xla/hlo/transforms/host_offloader.h](xla/hlo/transforms/host_offloader.h)
- [xla/hlo/transforms/host_offloader_test.cc](xla/hlo/transforms/host_offloader_test.cc)
- [xla/hlo/transforms/memory_space_propagation.cc](xla/hlo/transforms/memory_space_propagation.cc)
- [xla/hlo/transforms/memory_space_propagation.h](xla/hlo/transforms/memory_space_propagation.h)
- [xla/hlo/transforms/memory_space_propagation_test.cc](xla/hlo/transforms/memory_space_propagation_test.cc)
- [xla/hlo/transforms/offloaded_instruction_wrapper.cc](xla/hlo/transforms/offloaded_instruction_wrapper.cc)
- [xla/hlo/transforms/offloaded_instruction_wrapper.h](xla/hlo/transforms/offloaded_instruction_wrapper.h)
- [xla/hlo/transforms/simplifiers/BUILD](xla/hlo/transforms/simplifiers/BUILD)
- [xla/hlo/transforms/simplifiers/algebraic_simplifier.cc](xla/hlo/transforms/simplifiers/algebraic_simplifier.cc)
- [xla/hlo/transforms/simplifiers/algebraic_simplifier.h](xla/hlo/transforms/simplifiers/algebraic_simplifier.h)
- [xla/hlo/transforms/simplifiers/algebraic_simplifier_test.cc](xla/hlo/transforms/simplifiers/algebraic_simplifier_test.cc)
- [xla/hlo/transforms/simplifiers/conv_operand_swapper.cc](xla/hlo/transforms/simplifiers/conv_operand_swapper.cc)
- [xla/hlo/transforms/simplifiers/conv_operand_swapper.h](xla/hlo/transforms/simplifiers/conv_operand_swapper.h)
- [xla/hlo/transforms/simplifiers/conv_operand_swapper_test.cc](xla/hlo/transforms/simplifiers/conv_operand_swapper_test.cc)
- [xla/hlo/transforms/simplifiers/hlo_constant_folding.cc](xla/hlo/transforms/simplifiers/hlo_constant_folding.cc)
- [xla/hlo/transforms/simplifiers/hlo_constant_folding_test.cc](xla/hlo/transforms/simplifiers/hlo_constant_folding_test.cc)
- [xla/hlo/transforms/simplifiers/hlo_memory_scheduler.cc](xla/hlo/transforms/simplifiers/hlo_memory_scheduler.cc)
- [xla/hlo/transforms/simplifiers/hlo_memory_scheduler.h](xla/hlo/transforms/simplifiers/hlo_memory_scheduler.h)
- [xla/service/buffer_assignment.cc](xla/service/buffer_assignment.cc)
- [xla/service/buffer_assignment.h](xla/service/buffer_assignment.h)
- [xla/service/buffer_assignment.proto](xla/service/buffer_assignment.proto)
- [xla/service/buffer_assignment_test.cc](xla/service/buffer_assignment_test.cc)
- [xla/service/dump.cc](xla/service/dump.cc)
- [xla/service/dump.h](xla/service/dump.h)
- [xla/service/dump_options.cc](xla/service/dump_options.cc)
- [xla/service/dump_options.h](xla/service/dump_options.h)
- [xla/service/dump_test.cc](xla/service/dump_test.cc)
- [xla/service/float_support.cc](xla/service/float_support.cc)
- [xla/service/gpu/cublas_cudnn.cc](xla/service/gpu/cublas_cudnn.cc)
- [xla/service/gpu/cublas_cudnn.h](xla/service/gpu/cublas_cudnn.h)
- [xla/service/gpu/gpu_hlo_schedule.cc](xla/service/gpu/gpu_hlo_schedule.cc)
- [xla/service/gpu/gpu_hlo_schedule.h](xla/service/gpu/gpu_hlo_schedule.h)
- [xla/service/gpu/gpu_hlo_schedule_test.cc](xla/service/gpu/gpu_hlo_schedule_test.cc)
- [xla/service/gpu/gpu_latency_hiding_scheduler.cc](xla/service/gpu/gpu_latency_hiding_scheduler.cc)
- [xla/service/gpu/gpu_latency_hiding_scheduler_test.cc](xla/service/gpu/gpu_latency_hiding_scheduler_test.cc)
- [xla/service/gpu/model/matmul_interpolator.cc](xla/service/gpu/model/matmul_interpolator.cc)
- [xla/service/gpu/model/sol_gpu_cost_model_stats_collection.cc](xla/service/gpu/model/sol_gpu_cost_model_stats_collection.cc)
- [xla/service/heap_simulator/BUILD](xla/service/heap_simulator/BUILD)
- [xla/service/heap_simulator/free_chunks_manager.cc](xla/service/heap_simulator/free_chunks_manager.cc)
- [xla/service/heap_simulator/free_chunks_manager.h](xla/service/heap_simulator/free_chunks_manager.h)
- [xla/service/heap_simulator/free_chunks_manager_test.cc](xla/service/heap_simulator/free_chunks_manager_test.cc)
- [xla/service/heap_simulator/heap_simulator.cc](xla/service/heap_simulator/heap_simulator.cc)
- [xla/service/heap_simulator/heap_simulator.h](xla/service/heap_simulator/heap_simulator.h)
- [xla/service/heap_simulator/heap_simulator_test.cc](xla/service/heap_simulator/heap_simulator_test.cc)
- [xla/service/hlo_buffer.cc](xla/service/hlo_buffer.cc)
- [xla/service/hlo_buffer.h](xla/service/hlo_buffer.h)
- [xla/service/hlo_cse.cc](xla/service/hlo_cse.cc)
- [xla/service/hlo_cse_constant_key.h](xla/service/hlo_cse_constant_key.h)
- [xla/service/hlo_cse_constant_key_test.cc](xla/service/hlo_cse_constant_key_test.cc)
- [xla/service/hlo_cse_test.cc](xla/service/hlo_cse_test.cc)
- [xla/service/latency_hiding_scheduler.cc](xla/service/latency_hiding_scheduler.cc)
- [xla/service/latency_hiding_scheduler.h](xla/service/latency_hiding_scheduler.h)
- [xla/service/latency_hiding_scheduler_test.cc](xla/service/latency_hiding_scheduler_test.cc)
- [xla/service/legalize_scheduling_annotations.cc](xla/service/legalize_scheduling_annotations.cc)
- [xla/service/legalize_scheduling_annotations.h](xla/service/legalize_scheduling_annotations.h)
- [xla/service/legalize_scheduling_annotations_test.cc](xla/service/legalize_scheduling_annotations_test.cc)
- [xla/service/memory_space_assignment/BUILD](xla/service/memory_space_assignment/BUILD)
- [xla/service/memory_space_assignment/algorithm.cc](xla/service/memory_space_assignment/algorithm.cc)
- [xla/service/memory_space_assignment/algorithm.h](xla/service/memory_space_assignment/algorithm.h)
- [xla/service/memory_space_assignment/allocation.cc](xla/service/memory_space_assignment/allocation.cc)
- [xla/service/memory_space_assignment/allocation.h](xla/service/memory_space_assignment/allocation.h)
- [xla/service/memory_space_assignment/allocation_test.cc](xla/service/memory_space_assignment/allocation_test.cc)
- [xla/service/memory_space_assignment/allocation_value.h](xla/service/memory_space_assignment/allocation_value.h)
- [xla/service/memory_space_assignment/cost_analysis.cc](xla/service/memory_space_assignment/cost_analysis.cc)
- [xla/service/memory_space_assignment/cost_analysis.h](xla/service/memory_space_assignment/cost_analysis.h)
- [xla/service/memory_space_assignment/cost_analysis_test.cc](xla/service/memory_space_assignment/cost_analysis_test.cc)
- [xla/service/memory_space_assignment/memory_bound_loop_optimizer.cc](xla/service/memory_space_assignment/memory_bound_loop_optimizer.cc)
- [xla/service/memory_space_assignment/memory_bound_loop_optimizer_test.cc](xla/service/memory_space_assignment/memory_bound_loop_optimizer_test.cc)
- [xla/service/memory_space_assignment/memory_space_assignment.cc](xla/service/memory_space_assignment/memory_space_assignment.cc)
- [xla/service/memory_space_assignment/memory_space_assignment.h](xla/service/memory_space_assignment/memory_space_assignment.h)
- [xla/service/memory_space_assignment/memory_space_assignment_test.cc](xla/service/memory_space_assignment/memory_space_assignment_test.cc)
- [xla/service/memory_space_assignment/memory_space_assignment_test_base.h](xla/service/memory_space_assignment/memory_space_assignment_test_base.h)
- [xla/service/memory_space_assignment/options.h](xla/service/memory_space_assignment/options.h)
- [xla/service/memory_space_assignment/simulator.cc](xla/service/memory_space_assignment/simulator.cc)
- [xla/service/memory_space_assignment/simulator.h](xla/service/memory_space_assignment/simulator.h)
- [xla/service/memory_space_assignment/simulator_test.cc](xla/service/memory_space_assignment/simulator_test.cc)
- [xla/service/memory_space_assignment/testing_utils.h](xla/service/memory_space_assignment/testing_utils.h)
- [xla/service/multi_module_driver.cc](xla/service/multi_module_driver.cc)
- [xla/service/multi_module_driver_test.cc](xla/service/multi_module_driver_test.cc)
- [xla/service/riegeli_dump_writer.cc](xla/service/riegeli_dump_writer.cc)
- [xla/service/riegeli_dump_writer.h](xla/service/riegeli_dump_writer.h)
- [xla/service/riegeli_dump_writer_test.cc](xla/service/riegeli_dump_writer_test.cc)
- [xla/service/riegeli_file_writer_factory.h](xla/service/riegeli_file_writer_factory.h)
- [xla/service/riegeli_file_writer_factory_google.cc](xla/service/riegeli_file_writer_factory_google.cc)
- [xla/service/riegeli_file_writer_factory_oss.cc](xla/service/riegeli_file_writer_factory_oss.cc)
- [xla/service/scheduling_annotations_util.cc](xla/service/scheduling_annotations_util.cc)
- [xla/service/shape_inference_test.cc](xla/service/shape_inference_test.cc)
- [xla/side_effect_util.cc](xla/side_effect_util.cc)
- [xla/side_effect_util.h](xla/side_effect_util.h)
- [xla/stream_executor/cuda/cub_scan_kernel_cuda.cc](xla/stream_executor/cuda/cub_scan_kernel_cuda.cc)
- [xla/stream_executor/rocm/cub_scan_kernel_rocm.cc](xla/stream_executor/rocm/cub_scan_kernel_rocm.cc)
- [xla/stream_executor/rocm/cub_scan_kernel_rocm.h](xla/stream_executor/rocm/cub_scan_kernel_rocm.h)
- [xla/stream_executor/rocm/cub_scan_kernel_rocm_impl.cu.cc](xla/stream_executor/rocm/cub_scan_kernel_rocm_impl.cu.cc)
- [xla/stream_executor/rocm/cub_scan_kernel_rocm_test.cc](xla/stream_executor/rocm/cub_scan_kernel_rocm_test.cc)

</details>



## Purpose and Scope

This page describes XLA's complete compilation pipeline from HLO module input through optimization passes, backend-specific code generation, to executable output. It covers both JIT (Just-In-Time) and AOT (Ahead-Of-Time) compilation paths, and explains how the pipeline differs for GPU and CPU backends.

For details on the HLO intermediate representation itself, see [HLO IR and Shape System](#2.1). For information on MLIR transformations and dialect conversions, see [MLIR Integration and Transformations](#2.2). For backend-specific details beyond compilation, see [GPU Backend](#3) and [CPU Backend](#4).

## Compilation Pipeline Stages

XLA's compilation proceeds through several distinct stages, each transforming the program representation and applying optimizations:

```mermaid
graph TB
    Input["HloModule Input<br/>(Unoptimized)"]
    
    PreOpt["Pre-Optimization Passes<br/>• Shape inference<br/>• Layout assignment<br/>• Call inlining"]
    
    Opt["Optimization Passes<br/>• Algebraic simplification<br/>• Fusion<br/>• CSE, DCE"]
    
    Schedule["Scheduling<br/>• HloMemoryScheduler<br/>• GpuHloSchedule"]
    
    BufferAssign["Buffer Assignment<br/>• BufferAssignment<br/>• Liveness analysis"]
    
    BackendSplit{{"Backend Split"}}
    
    GPUPath["GPU Path"]
    CPUPath["CPU Path"]
    
    GPUCodegen["GPU Code Generation<br/>• ThunkEmitter<br/>• IrEmitter2<br/>• Triton/LLVM"]
    
    CPUCodegen["CPU Code Generation<br/>• ThunkEmitter<br/>• IrEmitter<br/>• IrEmitter2"]
    
    GPUExec["GpuExecutable"]
    CPUExec["CpuExecutable"]
    
    Input --> PreOpt
    PreOpt --> Opt
    Opt --> Schedule
    Schedule --> BufferAssign
    BufferAssign --> BackendSplit
    
    BackendSplit -->|"GpuCompiler"| GPUPath
    BackendSplit -->|"CpuCompiler"| CPUPath
    
    GPUPath --> GPUCodegen
    CPUPath --> CPUCodegen
    
    GPUCodegen --> GPUExec
    CPUCodegen --> CPUExec
```

Sources: [xla/service/gpu/gpu_hlo_schedule.cc:50-150](), [xla/service/buffer_assignment.cc:18-100](), [xla/service/latency_hiding_scheduler.cc:16-100]()

## HLO Optimization Pipeline

The optimization pipeline applies a series of HLO transformation passes. The specific passes differ between GPU and CPU, but follow a similar structure.

### Algebraic Simplification
The `AlgebraicSimplifier` is a core pass that performs canonicalization and strength reduction. It uses the `AlgebraicSimplifierVisitor` to traverse the HLO graph and replace subgraphs with simpler equivalents.

*   **IsNonNegative Analysis**: Used to determine if an operation's output is always non-negative, enabling simplifications like removing `abs` [xla/hlo/transforms/simplifiers/algebraic_simplifier.cc:139-172]().
*   **Constant Folding**: Handled by `HloConstantFolding` to evaluate operations with constant operands at compile time.

### Memory and Scheduling
After optimizations, XLA must decide the order of operations and the placement of buffers.

*   **Scheduling**: The `HloMemoryScheduler` and `LatencyHidingScheduler` determine an execution order that minimizes peak memory or maximizes overlap of communication and computation [xla/service/latency_hiding_scheduler.cc:130-180]().
*   **Buffer Assignment**: The `BufferAssignment` class performs liveness analysis and assigns `LogicalBuffer` objects to `BufferAllocation` slots [xla/service/buffer_assignment.h:81-170](). It uses a `HeapSimulator` to find an optimal packing of buffers in memory [xla/service/buffer_assignment.cc:63-68]().
*   **Memory Space Assignment**: A more advanced pass, `MemorySpaceAssignment`, can move buffers between different memory tiers (e.g., from HBM to SRAM/VMEM) to improve performance [xla/service/memory_space_assignment/algorithm.cc:99-150]().

### Scheduling and Latency Hiding
XLA uses specialized schedulers to improve hardware utilization, particularly for asynchronous operations.

| Component | Role | File Reference |
|-----------|------|----------------|
| `LatencyHidingScheduler` | Reorders HLOs to hide the latency of async operations (like collectives) | [xla/service/latency_hiding_scheduler.h:16-58]() |
| `GpuHloSchedule` | GPU-specific scheduling logic, including "as-early-as-possible" for async starts | [xla/service/gpu/gpu_hlo_schedule.cc:95-111]() |
| `ResourceHazardType` | Defines how resources (AllReduce, Send/Recv) are shared or serialized | [xla/service/latency_hiding_scheduler.h:100-112]() |

Sources: [xla/hlo/transforms/simplifiers/algebraic_simplifier.cc:16-100](), [xla/service/latency_hiding_scheduler.cc:122-156](), [xla/service/buffer_assignment.cc:88-125]()

## Backend-Specific Compilation

### GPU Compilation Path
The GPU path focuses on generating efficient kernels and managing asynchronous execution via thunks.

```mermaid
graph TB
    subgraph "HLO to Thunk Transition"
        HLO["HloInstruction"]
        TE["ThunkEmitter"]
        TS["ThunkSequence"]
    end

    subgraph "Memory Optimization"
        BA["BufferAssignment"]
        MSA["MemorySpaceAssignment"]
    end

    subgraph "Code Generation"
        IE2["IrEmitter2 (LLVM)"]
        TR["Triton (Fusion)"]
    end

    HLO --> TE
    TE --> TS
    BA --> TS
    MSA --> BA
    TE --> IE2
    TE --> TR
```

**Key Components:**
*   **ThunkEmitter**: Transforms scheduled HLO instructions into a sequence of `Thunk` objects [xla/service/gpu/gpu_hlo_schedule.cc:152-180]().
*   **MemorySpaceAssignment**: Optimizes buffer placement across different GPU memory hierarchies [xla/service/memory_space_assignment/algorithm.h:17-64]().

Sources: [xla/service/gpu/gpu_hlo_schedule.cc:41-87](), [xla/service/memory_space_assignment/algorithm.cc:1-94]()

### CPU Compilation Path
The CPU path uses LLVM to generate native machine code, with a focus on vectorization and multi-threading.

*   **HloMemoryScheduler**: Used to reduce memory pressure on the host [xla/hlo/transforms/simplifiers/hlo_memory_scheduler.h:25-50]().
*   **AlgebraicSimplifier**: Applies CPU-specific simplifications [xla/hlo/transforms/simplifiers/algebraic_simplifier.h:30-60]().

Sources: [xla/hlo/transforms/simplifiers/hlo_memory_scheduler.cc:1-50](), [xla/hlo/transforms/simplifiers/algebraic_simplifier.cc:1-50]()

## Buffer Management and Assignment

The `BufferAssignment` process is critical for converting the functional HLO IR into an imperative execution model with explicit memory addresses.

```mermaid
graph LR
    HloVal["HloValue"]
    LogBuf["LogicalBuffer"]
    BufAlloc["BufferAllocation"]
    Slice["BufferAllocation::Slice"]

    HloVal -->|"represented by"| LogBuf
    LogBuf -->|"assigned to"| Slice
    Slice -->|"subrange of"| BufAlloc
```

**Implementation Details:**
*   **BufferAllocation**: Represents a contiguous block of memory [xla/service/buffer_assignment.h:81-170]().
*   **Liveness Analysis**: Determined by the HLO schedule to ensure that non-interfering buffers can share the same `BufferAllocation` [xla/service/buffer_assignment.cc:88-107]().
*   **Memory Spaces**: XLA supports multiple memory spaces (Default, VMEM, SMEM, etc.) which are managed during this phase [xla/service/buffer_assignment.cc:180-196]().

Sources: [xla/service/buffer_assignment.h:17-57](), [xla/service/buffer_assignment.cc:127-178]()

## JIT and AOT Compilation Paths

XLA provides two primary modes of operation:

1.  **JIT (Just-In-Time)**: Compilation happens at runtime when `Compile` is called on a backend. This allows for hardware-specific optimizations based on the exact device present.
2.  **AOT (Ahead-Of-Time)**: The compilation process stops after generating the backend-specific binary (e.g., PTX or Object file). This is used for deploying models without the full XLA compiler stack.

**Asynchronous Execution Support**:
Both paths utilize asynchronous operations to hide latency. The `AsynchronousCopy` and `AsynchronousCopyOrdering` classes manage the scheduling of prefetch and offload operations to ensure they do not violate data dependencies while maximizing overlap [xla/service/memory_space_assignment/algorithm.h:87-141]().

Sources: [xla/service/memory_space_assignment/algorithm.cc:123-148](), [xla/service/latency_hiding_scheduler.cc:145-178]()

---

# Page: HLO Analysis and Indexing

# HLO Analysis and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/array2d.h](xla/array2d.h)
- [xla/array3d.h](xla/array3d.h)
- [xla/backends/cpu/codegen/emitters/transforms/peel_workgroup_loop.cc](xla/backends/cpu/codegen/emitters/transforms/peel_workgroup_loop.cc)
- [xla/backends/cpu/codegen/emitters/transforms/tests/peel_workgroup_loop.mlir](xla/backends/cpu/codegen/emitters/transforms/tests/peel_workgroup_loop.mlir)
- [xla/backends/gpu/codegen/emitters/ir/BUILD](xla/backends/gpu/codegen/emitters/ir/BUILD)
- [xla/backends/gpu/codegen/emitters/ir/xla_gpu_dialect.cc](xla/backends/gpu/codegen/emitters/ir/xla_gpu_dialect.cc)
- [xla/backends/gpu/codegen/triton/tests/dynamic_slice/dyn_slice_of_add.hlo](xla/backends/gpu/codegen/triton/tests/dynamic_slice/dyn_slice_of_add.hlo)
- [xla/backends/gpu/codegen/triton/tests/fusion_emitter_device_test.cc](xla/backends/gpu/codegen/triton/tests/fusion_emitter_device_test.cc)
- [xla/backends/gpu/codegen/triton/tests/fusion_emitter_deviceless_test.cc](xla/backends/gpu/codegen/triton/tests/fusion_emitter_deviceless_test.cc)
- [xla/backends/gpu/transforms/scan_rewriter.cc](xla/backends/gpu/transforms/scan_rewriter.cc)
- [xla/backends/gpu/transforms/scan_rewriter_test.cc](xla/backends/gpu/transforms/scan_rewriter_test.cc)
- [xla/codegen/emitters/elemental_hlo_to_mlir_test.cc](xla/codegen/emitters/elemental_hlo_to_mlir_test.cc)
- [xla/codegen/emitters/ir/tests/canonicalize.mlir](xla/codegen/emitters/ir/tests/canonicalize.mlir)
- [xla/codegen/emitters/ir/xla_dialect.cc](xla/codegen/emitters/ir/xla_dialect.cc)
- [xla/codegen/emitters/ir/xla_dialect.td](xla/codegen/emitters/ir/xla_dialect.td)
- [xla/codegen/emitters/ir/xla_ops.cc](xla/codegen/emitters/ir/xla_ops.cc)
- [xla/codegen/emitters/transforms/simplify_affine.cc](xla/codegen/emitters/transforms/simplify_affine.cc)
- [xla/codegen/emitters/transforms/tests/simplify_affine.mlir](xla/codegen/emitters/transforms/tests/simplify_affine.mlir)
- [xla/hlo/analysis/BUILD](xla/hlo/analysis/BUILD)
- [xla/hlo/analysis/alias_info.cc](xla/hlo/analysis/alias_info.cc)
- [xla/hlo/analysis/alias_info.h](xla/hlo/analysis/alias_info.h)
- [xla/hlo/analysis/alias_info_test.cc](xla/hlo/analysis/alias_info_test.cc)
- [xla/hlo/analysis/hlo_alias_analysis.cc](xla/hlo/analysis/hlo_alias_analysis.cc)
- [xla/hlo/analysis/hlo_alias_analysis.h](xla/hlo/analysis/hlo_alias_analysis.h)
- [xla/hlo/analysis/hlo_alias_analysis_test.cc](xla/hlo/analysis/hlo_alias_analysis_test.cc)
- [xla/hlo/analysis/hlo_dataflow_analysis.cc](xla/hlo/analysis/hlo_dataflow_analysis.cc)
- [xla/hlo/analysis/hlo_dataflow_analysis.h](xla/hlo/analysis/hlo_dataflow_analysis.h)
- [xla/hlo/analysis/hlo_dataflow_analysis_test.cc](xla/hlo/analysis/hlo_dataflow_analysis_test.cc)
- [xla/hlo/analysis/hlo_ordering.h](xla/hlo/analysis/hlo_ordering.h)
- [xla/hlo/analysis/indexing_analysis.cc](xla/hlo/analysis/indexing_analysis.cc)
- [xla/hlo/analysis/indexing_analysis.h](xla/hlo/analysis/indexing_analysis.h)
- [xla/hlo/analysis/indexing_analysis_test.cc](xla/hlo/analysis/indexing_analysis_test.cc)
- [xla/hlo/analysis/indexing_analysis_utils.cc](xla/hlo/analysis/indexing_analysis_utils.cc)
- [xla/hlo/analysis/indexing_analysis_utils.h](xla/hlo/analysis/indexing_analysis_utils.h)
- [xla/hlo/analysis/indexing_map.cc](xla/hlo/analysis/indexing_map.cc)
- [xla/hlo/analysis/indexing_map.h](xla/hlo/analysis/indexing_map.h)
- [xla/hlo/analysis/indexing_map_serialization.cc](xla/hlo/analysis/indexing_map_serialization.cc)
- [xla/hlo/analysis/indexing_map_serialization.h](xla/hlo/analysis/indexing_map_serialization.h)
- [xla/hlo/analysis/indexing_map_serialization_test.cc](xla/hlo/analysis/indexing_map_serialization_test.cc)
- [xla/hlo/analysis/indexing_map_test.cc](xla/hlo/analysis/indexing_map_test.cc)
- [xla/hlo/analysis/indexing_test_utils.cc](xla/hlo/analysis/indexing_test_utils.cc)
- [xla/hlo/analysis/indexing_test_utils.h](xla/hlo/analysis/indexing_test_utils.h)
- [xla/hlo/analysis/logical_buffer_analysis.cc](xla/hlo/analysis/logical_buffer_analysis.cc)
- [xla/hlo/analysis/logical_buffer_analysis.h](xla/hlo/analysis/logical_buffer_analysis.h)
- [xla/hlo/analysis/stablehlo_indexing_analysis.cc](xla/hlo/analysis/stablehlo_indexing_analysis.cc)
- [xla/hlo/analysis/stablehlo_indexing_analysis.h](xla/hlo/analysis/stablehlo_indexing_analysis.h)
- [xla/hlo/analysis/symbolic_expr.cc](xla/hlo/analysis/symbolic_expr.cc)
- [xla/hlo/analysis/symbolic_expr.h](xla/hlo/analysis/symbolic_expr.h)
- [xla/hlo/analysis/symbolic_expr_test.cc](xla/hlo/analysis/symbolic_expr_test.cc)
- [xla/hlo/analysis/symbolic_map.cc](xla/hlo/analysis/symbolic_map.cc)
- [xla/hlo/analysis/symbolic_map.h](xla/hlo/analysis/symbolic_map.h)
- [xla/hlo/analysis/symbolic_map_converter.cc](xla/hlo/analysis/symbolic_map_converter.cc)
- [xla/hlo/analysis/symbolic_map_converter.h](xla/hlo/analysis/symbolic_map_converter.h)
- [xla/hlo/analysis/symbolic_map_converter_test.cc](xla/hlo/analysis/symbolic_map_converter_test.cc)
- [xla/hlo/analysis/symbolic_map_serialization.cc](xla/hlo/analysis/symbolic_map_serialization.cc)
- [xla/hlo/analysis/symbolic_map_serialization.h](xla/hlo/analysis/symbolic_map_serialization.h)
- [xla/hlo/analysis/symbolic_map_serialization_test.cc](xla/hlo/analysis/symbolic_map_serialization_test.cc)
- [xla/hlo/analysis/symbolic_map_test.cc](xla/hlo/analysis/symbolic_map_test.cc)
- [xla/hlo/analysis/tuple_points_to_analysis.cc](xla/hlo/analysis/tuple_points_to_analysis.cc)
- [xla/hlo/analysis/tuple_points_to_analysis.h](xla/hlo/analysis/tuple_points_to_analysis.h)
- [xla/hlo/evaluator/BUILD](xla/hlo/evaluator/BUILD)
- [xla/hlo/evaluator/caching_hlo_evaluator.cc](xla/hlo/evaluator/caching_hlo_evaluator.cc)
- [xla/hlo/evaluator/caching_hlo_evaluator.h](xla/hlo/evaluator/caching_hlo_evaluator.h)
- [xla/hlo/evaluator/caching_hlo_evaluator_test.cc](xla/hlo/evaluator/caching_hlo_evaluator_test.cc)
- [xla/hlo/evaluator/hlo_evaluator.cc](xla/hlo/evaluator/hlo_evaluator.cc)
- [xla/hlo/evaluator/hlo_evaluator.h](xla/hlo/evaluator/hlo_evaluator.h)
- [xla/hlo/evaluator/hlo_evaluator_slow_reduce_window_test.cc](xla/hlo/evaluator/hlo_evaluator_slow_reduce_window_test.cc)
- [xla/hlo/evaluator/hlo_evaluator_sparsity_test.cc](xla/hlo/evaluator/hlo_evaluator_sparsity_test.cc)
- [xla/hlo/evaluator/hlo_evaluator_test.cc](xla/hlo/evaluator/hlo_evaluator_test.cc)
- [xla/hlo/evaluator/hlo_evaluator_typed_visitor.h](xla/hlo/evaluator/hlo_evaluator_typed_visitor.h)
- [xla/hlo/ir/hlo_opcode.cc](xla/hlo/ir/hlo_opcode.cc)
- [xla/hlo/ir/hlo_opcode_test.cc](xla/hlo/ir/hlo_opcode_test.cc)
- [xla/hlo/transforms/simplifiers/recognize_reduce_window.cc](xla/hlo/transforms/simplifiers/recognize_reduce_window.cc)
- [xla/hlo/transforms/simplifiers/recognize_reduce_window.h](xla/hlo/transforms/simplifiers/recognize_reduce_window.h)
- [xla/hlo/transforms/simplifiers/recognize_reduce_window_test.cc](xla/hlo/transforms/simplifiers/recognize_reduce_window_test.cc)
- [xla/hlo/transforms/simplifiers/reduce_window_rewriter.cc](xla/hlo/transforms/simplifiers/reduce_window_rewriter.cc)
- [xla/hlo/transforms/simplifiers/reduce_window_rewriter.h](xla/hlo/transforms/simplifiers/reduce_window_rewriter.h)
- [xla/hlo/transforms/simplifiers/reduce_window_rewriter_test.cc](xla/hlo/transforms/simplifiers/reduce_window_rewriter_test.cc)
- [xla/hlo/transforms/simplifiers/reduce_window_util.cc](xla/hlo/transforms/simplifiers/reduce_window_util.cc)
- [xla/hlo/transforms/simplifiers/reduce_window_util.h](xla/hlo/transforms/simplifiers/reduce_window_util.h)
- [xla/hlo/utils/hlo_query.cc](xla/hlo/utils/hlo_query.cc)
- [xla/hlo/utils/hlo_query.h](xla/hlo/utils/hlo_query.h)
- [xla/service/copy_insertion_test.cc](xla/service/copy_insertion_test.cc)
- [xla/service/dynamic_dimension_inference.cc](xla/service/dynamic_dimension_inference.cc)
- [xla/service/layout_assignment.cc](xla/service/layout_assignment.cc)
- [xla/service/layout_assignment.h](xla/service/layout_assignment.h)
- [xla/service/layout_assignment_test.cc](xla/service/layout_assignment_test.cc)
- [xla/service/shape_inference.cc](xla/service/shape_inference.cc)
- [xla/tests/literal_test_util.cc](xla/tests/literal_test_util.cc)
- [xla/tests/literal_test_util.h](xla/tests/literal_test_util.h)
- [xla/tools/hlo_extractor.cc](xla/tools/hlo_extractor.cc)
- [xla/tools/hlo_extractor.h](xla/tools/hlo_extractor.h)
- [xla/tools/hlo_extractor_test.cc](xla/tools/hlo_extractor_test.cc)

</details>



XLA provides a sophisticated analysis infrastructure to reason about HLO programs. This includes dataflow analysis for tracking buffer identities, reachability analysis for understanding instruction dependencies, and a powerful symbolic indexing framework used to model how individual elements of tensors are mapped across operations.

## HLO Dataflow Analysis

The HLO dataflow analysis tracks the flow of values through an HLO computation. It identifies where values are defined and how they are consumed, which is essential for buffer assignment and optimization passes.

### Key Components
*   **`HloValue`**: Represents a single value produced by an HLO instruction at a specific `ShapeIndex`. It is the fundamental unit of dataflow analysis [xla/hlo/analysis/hlo_dataflow_analysis.cc:162-174]().
*   **`HloValueSet`**: A collection of `HloValue` objects that could exist at a particular `ShapeIndex` of an instruction [xla/hlo/analysis/hlo_dataflow_analysis.cc:141-147]().
*   **`HloDataflowAnalysis`**: The primary engine that computes value sets for all instructions in an HLO module. It supports SSA form and can treat bitcasts as defining new values or preserving them [xla/hlo/analysis/hlo_dataflow_analysis.cc:107-115]().

### Reachability and Ordering
Reachability analysis determines if there is a path from one instruction to another in the HLO graph.
*   **`HloReachabilityMap`**: Provides a fast bitset-based lookup to check if instruction A is reachable from instruction B [xla/hlo/analysis/hlo_dfs_reachability.h:27]().
*   **`HloOrdering`**: Combines reachability with execution semantics (like sequential execution in a computation) to determine if two instructions have a defined execution order [xla/hlo/analysis/hlo_ordering.h:100]().

### Dataflow Logic Flow
The analysis typically traverses the module in post-order to propagate value sets from operands to users.

```mermaid
graph TD
    subgraph "Dataflow Analysis Pipeline"
    A["HloModule"] --> B["CalculatePostOrderSchedule"]
    B --> C["HloDataflowAnalysis Constructor"]
    C --> D["Propagate ValueSets"]
    D --> E["HloValueSet (per Instruction/Index)"]
    E --> F["Buffer Assignment / Optimization"]
    end
```
Sources: [xla/hlo/analysis/hlo_dataflow_analysis.cc:96-101](), [xla/hlo/analysis/hlo_dataflow_analysis.cc:107-115]().

## Indexing Maps and Symbolic Expressions

XLA uses a symbolic indexing infrastructure to model the relationship between the indices of an output tensor and the indices of its input tensors. This is critical for fusion decisions and code generation, especially for the GPU backend.

### Symbolic Expressions (`SymbolicExpr`)
`SymbolicExpr` provides a way to represent integer arithmetic expressions (add, mul, div, mod, min, max) involving constants and variables [xla/hlo/analysis/symbolic_expr.h:40-52]().
*   **Storage**: Expressions are uniqued within an `mlir::MLIRContext` [xla/hlo/analysis/symbolic_expr.h:182]().
*   **Canonicalization**: The system performs algebraic simplifications, such as constant folding and combining terms in sums [xla/hlo/analysis/symbolic_expr.cc:142-196]().

### Symbolic Maps (`SymbolicMap`)
A `SymbolicMap` maps a set of input variables (dimensions and symbols) to a set of output `SymbolicExpr` trees [xla/hlo/analysis/symbolic_map.h:69-74]().
*   **Dimensions ($d_i$)**: Typically represent the iteration space of a tensor [xla/hlo/analysis/symbolic_map.h:39-41]().
*   **Symbols ($s_j$)**: Represent additional parameters, such as ranges for reduction dimensions [xla/hlo/analysis/symbolic_map.h:43-46]().

### Indexing Map Structure
The `IndexingMap` class encapsulates a `SymbolicMap` along with a **Domain**, which defines the valid ranges for all variables and a set of constraints [xla/hlo/analysis/indexing_map.h:114-133]().

| Entity | Role |
| :--- | :--- |
| `dim_vars` | Ranges for the output iteration space [xla/hlo/analysis/indexing_map.h:177](). |
| `range_vars` | Ranges for internal symbols (e.g., reduction loops) [xla/hlo/analysis/indexing_map.h:185](). |
| `rt_vars` | Runtime variables whose values are provided by other HLO instructions [xla/hlo/analysis/indexing_map.h:189](). |
| `constraints` | Affine constraints (e.g., $d_0 \pmod 2 = 0$) that further restrict the domain [xla/hlo/analysis/indexing_map.h:133](). |

Sources: [xla/hlo/analysis/indexing_map.h:114-133](), [xla/hlo/analysis/symbolic_expr.h:40-52]().

## Indexing Analysis Infrastructure

The indexing analysis converts HLO instructions into their corresponding `IndexingMap` representations.

### Core Analysis Flow
1.  **Instruction Indexing**: `ComputeInstructionIndexing` generates maps for a specific HLO instruction, describing how its output indices map to its operand indices [xla/hlo/analysis/indexing_analysis.h:16]().
2.  **Composition**: Indexing maps are composed to trace indexing through a sequence of operations. For example, if $f: Out \to Mid$ and $g: Mid \to In$, then $g \circ f: Out \to In$ [xla/hlo/analysis/indexing_map.cc:146]().
3.  **Simplification**: The `SymbolicExprSimplifier` applies rules like `(a * 100 + b) % 100 => b % 100` given known ranges of $b$ to keep the expressions manageable [xla/hlo/analysis/indexing_map.cc:167-175]().

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
    Iteration["Iteration Space"]
    TensorIndices["Tensor Indices"]
    Constraints["Affine Constraints"]
    end

    subgraph "Code Entity Space"
    IndexingMap["class IndexingMap"]
    SymbolicMap["class SymbolicMap"]
    SymbolicExpr["class SymbolicExpr"]
    Variable["struct Variable"]
    Interval["struct Interval"]
    
    IndexingMap -- "contains" --> SymbolicMap
    IndexingMap -- "defines" --> Variable
    Variable -- "has" --> Interval
    SymbolicMap -- "evaluates to" --> SymbolicExpr
    end

    Iteration -.-> Variable
    TensorIndices -.-> SymbolicMap
    Constraints -.-> SymbolicExpr
```
Sources: [xla/hlo/analysis/indexing_map.h:114-133](), [xla/hlo/analysis/symbolic_expr.h:54-165]().

## Range Evaluation and Constraints

The `RangeEvaluator` is a critical utility that computes the possible range of a `SymbolicExpr` given the bounds of its variables [xla/hlo/analysis/indexing_map.h:67-85]().

### Implementation Details
*   **`ComputeExpressionRange`**: Recursively visits an expression tree. For an addition, it sums the lower and upper bounds of the operands. For a division, it uses interval arithmetic [xla/hlo/analysis/indexing_map.h:76]().
*   **Constraint Satisfaction**: The system can check if a set of indices is feasible under the given affine constraints [xla/hlo/analysis/indexing_map_test.cc:150-173]().
*   **Simplification with Ranges**: Simplification often depends on range information. For instance, `x % 10` can be simplified to `x` if the `RangeEvaluator` determines that $x \in [0, 9]$ [xla/hlo/analysis/indexing_map.cc:181-188]().

## While Loop Analysis

XLA provides specialized analysis for `kWhile` loops to determine properties like loop trip counts and induction variables.
*   **Trip Count Estimation**: `ComputeWhileLoopTripCount` attempts to evaluate the loop condition and body to find a constant or symbolic trip count [xla/hlo/analysis/while_loop_analysis.h:142]().
*   **Induction Variables**: The analysis identifies which parts of the loop state tuple act as counters [xla/hlo/analysis/while_loop_analysis.cc:143-170]().

Sources: [xla/hlo/analysis/while_loop_analysis.h:142](), [xla/hlo/analysis/indexing_map.h:67-85]().

---

# Page: GPU Backend

# GPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/BUILD](xla/BUILD)
- [xla/backends/gpu/codegen/kernels/BUILD](xla/backends/gpu/codegen/kernels/BUILD)
- [xla/backends/gpu/codegen/kernels/ptx_custom_kernel.cc](xla/backends/gpu/codegen/kernels/ptx_custom_kernel.cc)
- [xla/backends/gpu/codegen/kernels/ptx_custom_kernel.h](xla/backends/gpu/codegen/kernels/ptx_custom_kernel.h)
- [xla/backends/gpu/codegen/llvm/BUILD](xla/backends/gpu/codegen/llvm/BUILD)
- [xla/backends/gpu/codegen/llvm/llvm_emitter.cc](xla/backends/gpu/codegen/llvm/llvm_emitter.cc)
- [xla/backends/gpu/codegen/llvm/llvm_emitter.h](xla/backends/gpu/codegen/llvm/llvm_emitter.h)
- [xla/backends/gpu/codegen/sort.cc](xla/backends/gpu/codegen/sort.cc)
- [xla/backends/gpu/runtime/BUILD](xla/backends/gpu/runtime/BUILD)
- [xla/backends/gpu/runtime/thunk.cc](xla/backends/gpu/runtime/thunk.cc)
- [xla/backends/gpu/runtime/thunk.h](xla/backends/gpu/runtime/thunk.h)
- [xla/backends/gpu/runtime/thunk.proto](xla/backends/gpu/runtime/thunk.proto)
- [xla/backends/gpu/runtime/thunk_kind.proto](xla/backends/gpu/runtime/thunk_kind.proto)
- [xla/backends/gpu/runtime/thunk_proto_deserialization.cc](xla/backends/gpu/runtime/thunk_proto_deserialization.cc)
- [xla/backends/gpu/runtime/thunk_proto_deserialization.h](xla/backends/gpu/runtime/thunk_proto_deserialization.h)
- [xla/backends/gpu/runtime/thunk_proto_deserialization_test.cc](xla/backends/gpu/runtime/thunk_proto_deserialization_test.cc)
- [xla/debug_options_flags.cc](xla/debug_options_flags.cc)
- [xla/debug_options_flags.h](xla/debug_options_flags.h)
- [xla/debug_options_flags_test.cc](xla/debug_options_flags_test.cc)
- [xla/debug_options_parsers.cc](xla/debug_options_parsers.cc)
- [xla/debug_options_parsers.h](xla/debug_options_parsers.h)
- [xla/debug_options_parsers_test.cc](xla/debug_options_parsers_test.cc)
- [xla/hlo/tools/hlo_opt/BUILD](xla/hlo/tools/hlo_opt/BUILD)
- [xla/hlo/tools/hlo_opt/opt_lib.cc](xla/hlo/tools/hlo_opt/opt_lib.cc)
- [xla/service/executable.h](xla/service/executable.h)
- [xla/service/gpu/BUILD](xla/service/gpu/BUILD)
- [xla/service/gpu/amdgpu_compiler.cc](xla/service/gpu/amdgpu_compiler.cc)
- [xla/service/gpu/amdgpu_compiler.h](xla/service/gpu/amdgpu_compiler.h)
- [xla/service/gpu/compile_module_to_llvm_ir.cc](xla/service/gpu/compile_module_to_llvm_ir.cc)
- [xla/service/gpu/compile_module_to_llvm_ir.h](xla/service/gpu/compile_module_to_llvm_ir.h)
- [xla/service/gpu/determinism_test.cc](xla/service/gpu/determinism_test.cc)
- [xla/service/gpu/dot_algorithm_support_test.cc](xla/service/gpu/dot_algorithm_support_test.cc)
- [xla/service/gpu/gpu_compiler.cc](xla/service/gpu/gpu_compiler.cc)
- [xla/service/gpu/gpu_compiler.h](xla/service/gpu/gpu_compiler.h)
- [xla/service/gpu/gpu_compiler_test.cc](xla/service/gpu/gpu_compiler_test.cc)
- [xla/service/gpu/gpu_executable.cc](xla/service/gpu/gpu_executable.cc)
- [xla/service/gpu/gpu_executable.h](xla/service/gpu/gpu_executable.h)
- [xla/service/gpu/gpu_executable.proto](xla/service/gpu/gpu_executable.proto)
- [xla/service/gpu/gpu_executable_test.cc](xla/service/gpu/gpu_executable_test.cc)
- [xla/service/gpu/ir_emitter_context.h](xla/service/gpu/ir_emitter_context.h)
- [xla/service/gpu/nvptx_compiler.cc](xla/service/gpu/nvptx_compiler.cc)
- [xla/service/gpu/nvptx_compiler.h](xla/service/gpu/nvptx_compiler.h)
- [xla/service/gpu/thunk_emitter.cc](xla/service/gpu/thunk_emitter.cc)
- [xla/service/gpu/thunk_emitter.h](xla/service/gpu/thunk_emitter.h)
- [xla/tools/hlo_opt/BUILD](xla/tools/hlo_opt/BUILD)
- [xla/tools/hlo_opt/cpu_opt.cc](xla/tools/hlo_opt/cpu_opt.cc)
- [xla/tools/hlo_opt/gpu_opt.cc](xla/tools/hlo_opt/gpu_opt.cc)
- [xla/xla.proto](xla/xla.proto)

</details>



The GPU Backend is XLA's compilation and execution infrastructure for GPU targets, including NVIDIA (CUDA) and AMD (ROCm) GPUs. This system transforms High-Level Optimizer (HLO) intermediate representation into optimized GPU executables and manages their runtime execution.

For information about the HLO IR that serves as input to this backend, see [HLO IR and Shape System](#2.1). For details about the PjRT runtime interface that coordinates with GPU execution, see [TFRT GPU Client](#6.2).

## Architecture Overview

The GPU Backend consists of several interconnected systems that handle compilation, optimization, and execution. The primary entry point for compilation is the `GpuCompiler` class, which is specialized for different architectures.

**GPU Backend Architecture**
```mermaid
graph TB
    subgraph "Compiler Frontend [xla/service/gpu/gpu_compiler.h]"
        [GpuCompiler] --> [NVPTXCompiler]
        [GpuCompiler] --> [AMDGPUCompiler]
    end
    
    subgraph "Optimization Pipeline [xla/service/gpu/gpu_compiler.cc]"
        [RunHloPasses] --> [FusionPipeline]
        [FusionPipeline] --> [GemmFusion] 
        [FusionPipeline] --> [TritonFusion]
        [FusionPipeline] --> [ConvRewriter]
    end
    
    subgraph "Code Generation [xla/service/gpu/thunk_emitter.cc]"
        [ThunkEmitter] --> [IrEmitterUnnested]
        [IrEmitterUnnested] --> [CompileModuleToLlvmIr]
        [CompileModuleToLlvmIr] --> [NVPTXBackend]
    end
    
    subgraph "Runtime Execution [xla/service/gpu/gpu_executable.h]"
        [GpuExecutable] --> [ThunkSequence]
        [ThunkSequence] --> [ThunkExecutor]
        [ThunkExecutor] --> [StreamExecutor]
    end
```

Sources: [xla/service/gpu/gpu_compiler.h:71-127](), [xla/service/gpu/nvptx_compiler.h:16-30](), [xla/service/gpu/amdgpu_compiler.h:16-30](), [xla/service/gpu/gpu_executable.h:144-160](), [xla/backends/gpu/runtime/thunk.h:45-60]()

## Compilation Pipeline

The GPU compilation process transforms HLO modules through multiple optimization phases before generating executable GPU code.

**GPU Compilation Flow**
```mermaid
graph TD
    [HloModule] --> [RunHloPasses]
    
    subgraph "Optimization [xla/service/gpu/gpu_compiler.cc]"
        [RunHloPasses] --> [LayoutAssignment]
        [LayoutAssignment] --> [GpuInstructionFusion]
        [GpuInstructionFusion] --> [AutotuningPasses]
    end
    
    subgraph "Backend [xla/service/gpu/compile_module_to_llvm_ir.cc]"
        [RunBackend] --> [ThunkEmitter]
        [ThunkEmitter] --> [CompileModuleToLlvmIr]
        [CompileModuleToLlvmIr] --> [LLVMTargetCompilation]
    end
    
    subgraph "Output [xla/service/gpu/gpu_executable.cc]"
        [LLVMTargetCompilation] --> [GpuExecutable]
        [GpuExecutable] --> [ThunkSequence]
    end
```

Sources: [xla/service/gpu/gpu_compiler.cc:84-112](), [xla/service/gpu/nvptx_compiler.cc:168-185](), [xla/service/gpu/thunk_emitter.cc:16-118](), [xla/service/gpu/gpu_executable.cc:149-174]()

### Compilation Phases

**HLO Pass Pipeline**: The `RunHloPasses()` method in `GpuCompiler` orchestrates platform-agnostic and GPU-specific optimization passes. Key phases include:

| Phase | Purpose | Key Passes |
|-------|---------|------------|
| Canonicalization | Normalize HLO operations | `ConvRewriter`, `GemmRewriter`, `DotNormalizer` [xla/service/gpu/gpu_compiler.cc:100-119]() |
| Fusion | Combine operations for efficiency | `GpuInstructionFusion`, `GemmFusion`, `TritonFusion` [xla/service/gpu/gpu_compiler.cc:110-132]() |
| Layout Optimization | Optimize memory layouts | `LayoutAssignment`, `GpuMemorySpaceAssignment` [xla/service/gpu/gpu_memory_space_assignment.h:107-110]() |
| Autotuning | Select optimal algorithms | `GemmAlgorithmPicker`, `ConvAlgorithmPicker` [xla/service/gpu/gpu_compiler.h:180-185]() |

**Backend Compilation**: The `RunBackend()` method generates executable code through LLVM IR generation and target-specific compilation. For details, see [GPU Compiler and HLO Passes](#3.1).

Sources: [xla/service/gpu/gpu_compiler.cc:84-150](), [xla/service/gpu/gpu_memory_space_assignment.cc:108-135](), [xla/service/gpu/nvptx_compiler.cc:168-182]()

## Runtime Execution Model

GPU execution in XLA uses a sequence of `Thunk` objects, which are lightweight wrappers around GPU operations.

### Thunk-Based Execution

The `GpuExecutable` contains a `ThunkSequence` which is executed by the `ThunkExecutor`. Each thunk represents a specific operation like a kernel launch, a library call (cuBLAS, cuDNN), or a memory copy.

| Thunk Type | Purpose | Implementation |
|------------|---------|----------------|
| `KernelThunk` | Launches a generated GPU kernel | [xla/backends/gpu/runtime/thunk.proto:96-107]() |
| `GemmThunk` | Executes a cuBLAS/rocBLAS GEMM | [xla/backends/gpu/runtime/thunk.proto:109-116]() |
| `ConvolutionThunk` | Executes a cuDNN convolution | [xla/service/gpu/thunk_emitter.cc:82-84]() |
| `CollectiveThunk` | Handles multi-GPU communication | [xla/backends/gpu/runtime/thunk.proto:21-22]() |

For details, see [GPU Runtime and Command Buffers](#3.3).

Sources: [xla/backends/gpu/runtime/thunk.h:45-80](), [xla/service/gpu/gpu_executable.cc:149-174](), [xla/backends/gpu/runtime/thunk.proto:46-116]()

### Command Buffer Execution

Command buffers allow batching multiple GPU operations to reduce host-side overhead. XLA can schedule operations into command buffers using the `CommandBufferThunk`.

Supported command types in `DebugOptions::CommandBufferCmdType` include:
- `FUSION`: Regular fusion kernels
- `CUBLAS` / `CUBLASLT`: Matrix multiplications
- `CUDNN` / `CONVOLUTION`: Deep learning primitives
- `COLLECTIVES`: Cross-device communication

Sources: [xla/xla.proto:84-97](), [xla/service/gpu/gpu_executable.cc:59-61]()

## Specialized Subsystems

### Triton Code Generation
XLA uses Triton for high-performance fusion kernels, particularly for GEMM and matmul patterns. The `TritonFusionAnalysis` and `TritonFusionEmitter` handle the translation from HLO to Triton IR. For details, see [Triton Code Generation](#3.2).

Sources: [xla/service/gpu/thunk_emitter.cc:64-67](), [xla/service/gpu/gpu_compiler.cc:71]()

### GPU Collective Operations
Collectives like `AllReduce` and `AllGather` are implemented via NCCL or NVSHMEM. These are emitted as `CollectiveThunk` variants. For details, see [GPU Collective Operations](#3.4).

Sources: [xla/service/gpu/thunk_emitter.cc:68-77](), [xla/backends/gpu/runtime/nvshmem_collective_thunk.h:1-20]()

### Autotuning
The GPU backend includes an autotuning system to find optimal configurations for GEMM and convolutions. It uses an `Autotuner` framework and can persist results in a cache. For details, see [GPU Autotuning](#3.5).

Sources: [xla/service/gpu/gpu_compiler.h:180-185](), [xla/debug_options_flags.cc:181-183]()

### MLIR Emitters
Modern GPU code generation in XLA is moving toward a "hero-based" MLIR emitter framework. This system uses the XLA GPU MLIR dialect to generate optimized code for complex operations like reductions and scatters. For details, see [GPU MLIR Emitters](#3.6).

Sources: [xla/service/gpu/thunk_emitter.cc:59-63](), [xla/service/gpu/thunk_emitter.cc:138-140]()

---

# Page: GPU Compiler and HLO Passes

# GPU Compiler and HLO Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/BUILD](xla/BUILD)
- [xla/backends/gpu/autotuner/gpu_codegen_backend.h](xla/backends/gpu/autotuner/gpu_codegen_backend.h)
- [xla/backends/gpu/autotuner/gpu_codegen_backend_test.cc](xla/backends/gpu/autotuner/gpu_codegen_backend_test.cc)
- [xla/backends/gpu/autotuner/native_emitter.cc](xla/backends/gpu/autotuner/native_emitter.cc)
- [xla/backends/gpu/autotuner/native_emitter_test.cc](xla/backends/gpu/autotuner/native_emitter_test.cc)
- [xla/backends/gpu/codegen/copy.cc](xla/backends/gpu/codegen/copy.cc)
- [xla/backends/gpu/codegen/copy.h](xla/backends/gpu/codegen/copy.h)
- [xla/backends/gpu/codegen/copy_test.cc](xla/backends/gpu/codegen/copy_test.cc)
- [xla/backends/gpu/codegen/cudnn.h](xla/backends/gpu/codegen/cudnn.h)
- [xla/backends/gpu/codegen/custom.h](xla/backends/gpu/codegen/custom.h)
- [xla/backends/gpu/codegen/fusions.cc](xla/backends/gpu/codegen/fusions.cc)
- [xla/backends/gpu/codegen/kernels/BUILD](xla/backends/gpu/codegen/kernels/BUILD)
- [xla/backends/gpu/codegen/kernels/ptx_custom_kernel.cc](xla/backends/gpu/codegen/kernels/ptx_custom_kernel.cc)
- [xla/backends/gpu/codegen/kernels/ptx_custom_kernel.h](xla/backends/gpu/codegen/kernels/ptx_custom_kernel.h)
- [xla/backends/gpu/codegen/llvm/BUILD](xla/backends/gpu/codegen/llvm/BUILD)
- [xla/backends/gpu/codegen/llvm/llvm_emitter.cc](xla/backends/gpu/codegen/llvm/llvm_emitter.cc)
- [xla/backends/gpu/codegen/llvm/llvm_emitter.h](xla/backends/gpu/codegen/llvm/llvm_emitter.h)
- [xla/backends/gpu/codegen/sort.cc](xla/backends/gpu/codegen/sort.cc)
- [xla/backends/gpu/codegen/sort.h](xla/backends/gpu/codegen/sort.h)
- [xla/backends/gpu/runtime/BUILD](xla/backends/gpu/runtime/BUILD)
- [xla/backends/gpu/runtime/copy_thunk.cc](xla/backends/gpu/runtime/copy_thunk.cc)
- [xla/backends/gpu/runtime/copy_thunk.h](xla/backends/gpu/runtime/copy_thunk.h)
- [xla/backends/gpu/runtime/copy_thunk_test.cc](xla/backends/gpu/runtime/copy_thunk_test.cc)
- [xla/backends/gpu/runtime/thunk.cc](xla/backends/gpu/runtime/thunk.cc)
- [xla/backends/gpu/runtime/thunk.h](xla/backends/gpu/runtime/thunk.h)
- [xla/backends/gpu/runtime/thunk.proto](xla/backends/gpu/runtime/thunk.proto)
- [xla/backends/gpu/runtime/thunk_kind.proto](xla/backends/gpu/runtime/thunk_kind.proto)
- [xla/backends/gpu/runtime/thunk_proto_deserialization.cc](xla/backends/gpu/runtime/thunk_proto_deserialization.cc)
- [xla/backends/gpu/runtime/thunk_proto_deserialization.h](xla/backends/gpu/runtime/thunk_proto_deserialization.h)
- [xla/backends/gpu/runtime/thunk_proto_deserialization_test.cc](xla/backends/gpu/runtime/thunk_proto_deserialization_test.cc)
- [xla/backends/gpu/target_config/BUILD](xla/backends/gpu/target_config/BUILD)
- [xla/backends/gpu/target_config/gpu_topology_utils.cc](xla/backends/gpu/target_config/gpu_topology_utils.cc)
- [xla/backends/gpu/target_config/gpu_topology_utils.h](xla/backends/gpu/target_config/gpu_topology_utils.h)
- [xla/backends/gpu/target_config/gpu_topology_utils_test.cc](xla/backends/gpu/target_config/gpu_topology_utils_test.cc)
- [xla/backends/gpu/target_config/specs/gb200.txtpb](xla/backends/gpu/target_config/specs/gb200.txtpb)
- [xla/backends/gpu/target_config/specs/h200.txtpb](xla/backends/gpu/target_config/specs/h200.txtpb)
- [xla/backends/gpu/target_config/target_config.cc](xla/backends/gpu/target_config/target_config.cc)
- [xla/backends/gpu/target_config/target_config.h](xla/backends/gpu/target_config/target_config.h)
- [xla/backends/gpu/target_config/target_config_test.cc](xla/backends/gpu/target_config/target_config_test.cc)
- [xla/backends/gpu/transforms/BUILD](xla/backends/gpu/transforms/BUILD)
- [xla/backends/gpu/transforms/gemm_fusion.cc](xla/backends/gpu/transforms/gemm_fusion.cc)
- [xla/backends/gpu/transforms/gemm_fusion.h](xla/backends/gpu/transforms/gemm_fusion.h)
- [xla/backends/gpu/transforms/gemm_fusion_test.cc](xla/backends/gpu/transforms/gemm_fusion_test.cc)
- [xla/backends/gpu/transforms/gemm_rewriter.cc](xla/backends/gpu/transforms/gemm_rewriter.cc)
- [xla/backends/gpu/transforms/gemm_rewriter.h](xla/backends/gpu/transforms/gemm_rewriter.h)
- [xla/backends/gpu/transforms/gemm_rewriter_test.cc](xla/backends/gpu/transforms/gemm_rewriter_test.cc)
- [xla/backends/gpu/transforms/layout_assignment.cc](xla/backends/gpu/transforms/layout_assignment.cc)
- [xla/backends/gpu/transforms/layout_assignment.h](xla/backends/gpu/transforms/layout_assignment.h)
- [xla/backends/gpu/transforms/layout_assignment_test.cc](xla/backends/gpu/transforms/layout_assignment_test.cc)
- [xla/debug_options_flags.cc](xla/debug_options_flags.cc)
- [xla/debug_options_flags.h](xla/debug_options_flags.h)
- [xla/debug_options_flags_test.cc](xla/debug_options_flags_test.cc)
- [xla/debug_options_parsers.cc](xla/debug_options_parsers.cc)
- [xla/debug_options_parsers.h](xla/debug_options_parsers.h)
- [xla/debug_options_parsers_test.cc](xla/debug_options_parsers_test.cc)
- [xla/hlo/tools/hlo_opt/BUILD](xla/hlo/tools/hlo_opt/BUILD)
- [xla/hlo/tools/hlo_opt/opt_lib.cc](xla/hlo/tools/hlo_opt/opt_lib.cc)
- [xla/hlo/transforms/expanders/BUILD](xla/hlo/transforms/expanders/BUILD)
- [xla/hlo/transforms/expanders/permutation_sort_expander.cc](xla/hlo/transforms/expanders/permutation_sort_expander.cc)
- [xla/hlo/transforms/expanders/permutation_sort_expander.h](xla/hlo/transforms/expanders/permutation_sort_expander.h)
- [xla/hlo/transforms/expanders/permutation_sort_expander_test.cc](xla/hlo/transforms/expanders/permutation_sort_expander_test.cc)
- [xla/hlo/transforms/expanders/ragged_dot_rewriter.cc](xla/hlo/transforms/expanders/ragged_dot_rewriter.cc)
- [xla/hlo/transforms/expanders/ragged_dot_rewriter.h](xla/hlo/transforms/expanders/ragged_dot_rewriter.h)
- [xla/hlo/transforms/expanders/ragged_dot_rewriter_test.cc](xla/hlo/transforms/expanders/ragged_dot_rewriter_test.cc)
- [xla/service/executable.h](xla/service/executable.h)
- [xla/service/gpu/BUILD](xla/service/gpu/BUILD)
- [xla/service/gpu/amdgpu_compiler.cc](xla/service/gpu/amdgpu_compiler.cc)
- [xla/service/gpu/amdgpu_compiler.h](xla/service/gpu/amdgpu_compiler.h)
- [xla/service/gpu/compile_module_to_llvm_ir.cc](xla/service/gpu/compile_module_to_llvm_ir.cc)
- [xla/service/gpu/compile_module_to_llvm_ir.h](xla/service/gpu/compile_module_to_llvm_ir.h)
- [xla/service/gpu/cublas_cudnn.cc](xla/service/gpu/cublas_cudnn.cc)
- [xla/service/gpu/cublas_cudnn.h](xla/service/gpu/cublas_cudnn.h)
- [xla/service/gpu/determinism_test.cc](xla/service/gpu/determinism_test.cc)
- [xla/service/gpu/dot_algorithm_support_test.cc](xla/service/gpu/dot_algorithm_support_test.cc)
- [xla/service/gpu/gpu_compiler.cc](xla/service/gpu/gpu_compiler.cc)
- [xla/service/gpu/gpu_compiler.h](xla/service/gpu/gpu_compiler.h)
- [xla/service/gpu/gpu_compiler_test.cc](xla/service/gpu/gpu_compiler_test.cc)
- [xla/service/gpu/gpu_executable.cc](xla/service/gpu/gpu_executable.cc)
- [xla/service/gpu/gpu_executable.h](xla/service/gpu/gpu_executable.h)
- [xla/service/gpu/gpu_executable.proto](xla/service/gpu/gpu_executable.proto)
- [xla/service/gpu/gpu_executable_test.cc](xla/service/gpu/gpu_executable_test.cc)
- [xla/service/gpu/gpu_fusible.cc](xla/service/gpu/gpu_fusible.cc)
- [xla/service/gpu/gpu_fusible.h](xla/service/gpu/gpu_fusible.h)
- [xla/service/gpu/gpu_fusible_test.cc](xla/service/gpu/gpu_fusible_test.cc)
- [xla/service/gpu/gpu_hlo_schedule.cc](xla/service/gpu/gpu_hlo_schedule.cc)
- [xla/service/gpu/gpu_hlo_schedule.h](xla/service/gpu/gpu_hlo_schedule.h)
- [xla/service/gpu/gpu_hlo_schedule_test.cc](xla/service/gpu/gpu_hlo_schedule_test.cc)
- [xla/service/gpu/gpu_latency_hiding_scheduler.cc](xla/service/gpu/gpu_latency_hiding_scheduler.cc)
- [xla/service/gpu/gpu_latency_hiding_scheduler_test.cc](xla/service/gpu/gpu_latency_hiding_scheduler_test.cc)
- [xla/service/gpu/gpu_memory_space_assignment.cc](xla/service/gpu/gpu_memory_space_assignment.cc)
- [xla/service/gpu/gpu_memory_space_assignment.h](xla/service/gpu/gpu_memory_space_assignment.h)
- [xla/service/gpu/gpu_memory_space_assignment_test.cc](xla/service/gpu/gpu_memory_space_assignment_test.cc)
- [xla/service/gpu/hlo_fusion_analysis.cc](xla/service/gpu/hlo_fusion_analysis.cc)
- [xla/service/gpu/hlo_fusion_analysis.h](xla/service/gpu/hlo_fusion_analysis.h)
- [xla/service/gpu/hlo_fusion_analysis_test.cc](xla/service/gpu/hlo_fusion_analysis_test.cc)
- [xla/service/gpu/ir_emission_utils.cc](xla/service/gpu/ir_emission_utils.cc)
- [xla/service/gpu/ir_emission_utils.h](xla/service/gpu/ir_emission_utils.h)
- [xla/service/gpu/ir_emission_utils_test.cc](xla/service/gpu/ir_emission_utils_test.cc)
- [xla/service/gpu/ir_emitter_context.h](xla/service/gpu/ir_emitter_context.h)
- [xla/service/gpu/model/matmul_interpolator.cc](xla/service/gpu/model/matmul_interpolator.cc)
- [xla/service/gpu/model/sol_gpu_cost_model_stats_collection.cc](xla/service/gpu/model/sol_gpu_cost_model_stats_collection.cc)
- [xla/service/gpu/nvptx_compiler.cc](xla/service/gpu/nvptx_compiler.cc)
- [xla/service/gpu/nvptx_compiler.h](xla/service/gpu/nvptx_compiler.h)
- [xla/service/gpu/thunk_emitter.cc](xla/service/gpu/thunk_emitter.cc)
- [xla/service/gpu/thunk_emitter.h](xla/service/gpu/thunk_emitter.h)
- [xla/service/gpu_topology.cc](xla/service/gpu_topology.cc)
- [xla/service/gpu_topology.proto](xla/service/gpu_topology.proto)
- [xla/service/gpu_topology_test.cc](xla/service/gpu_topology_test.cc)
- [xla/service/host_offload_utils.cc](xla/service/host_offload_utils.cc)
- [xla/service/host_offload_utils.h](xla/service/host_offload_utils.h)
- [xla/service/host_offload_utils_test.cc](xla/service/host_offload_utils_test.cc)
- [xla/service/latency_hiding_scheduler.cc](xla/service/latency_hiding_scheduler.cc)
- [xla/service/latency_hiding_scheduler.h](xla/service/latency_hiding_scheduler.h)
- [xla/service/latency_hiding_scheduler_test.cc](xla/service/latency_hiding_scheduler_test.cc)
- [xla/service/legalize_scheduling_annotations.cc](xla/service/legalize_scheduling_annotations.cc)
- [xla/service/legalize_scheduling_annotations.h](xla/service/legalize_scheduling_annotations.h)
- [xla/service/legalize_scheduling_annotations_test.cc](xla/service/legalize_scheduling_annotations_test.cc)
- [xla/service/scheduling_annotations_util.cc](xla/service/scheduling_annotations_util.cc)
- [xla/service/shape_inference_test.cc](xla/service/shape_inference_test.cc)
- [xla/stream_executor/cuda/cub_scan_kernel_cuda.cc](xla/stream_executor/cuda/cub_scan_kernel_cuda.cc)
- [xla/stream_executor/rocm/cub_scan_kernel_rocm.cc](xla/stream_executor/rocm/cub_scan_kernel_rocm.cc)
- [xla/stream_executor/rocm/cub_scan_kernel_rocm.h](xla/stream_executor/rocm/cub_scan_kernel_rocm.h)
- [xla/stream_executor/rocm/cub_scan_kernel_rocm_impl.cu.cc](xla/stream_executor/rocm/cub_scan_kernel_rocm_impl.cu.cc)
- [xla/stream_executor/rocm/cub_scan_kernel_rocm_test.cc](xla/stream_executor/rocm/cub_scan_kernel_rocm_test.cc)
- [xla/tools/hlo_opt/BUILD](xla/tools/hlo_opt/BUILD)
- [xla/tools/hlo_opt/cpu_opt.cc](xla/tools/hlo_opt/cpu_opt.cc)
- [xla/tools/hlo_opt/gpu_opt.cc](xla/tools/hlo_opt/gpu_opt.cc)
- [xla/util/BUILD](xla/util/BUILD)
- [xla/util/build_defs.bzl](xla/util/build_defs.bzl)
- [xla/xla.proto](xla/xla.proto)

</details>



This page documents the GPU compiler within XLA, focusing on the `GpuCompiler` class hierarchy, HLO optimization passes, fusion strategies, scheduling, and the autotuning system. For information about the full XLA system architecture, see [Core Architecture](2). For details on runtime execution, see [GPU Runtime and Command Buffers](3.3).

## Overview

The `GpuCompiler` class [[xla/service/gpu/gpu_compiler.h:88-180]]() is the central component that orchestrates GPU compilation. It inherits from `LLVMCompiler` and implements a multi-stage compilation pipeline that transforms HLO modules into optimized GPU executables for NVIDIA (CUDA) and AMD (ROCm) platforms.

The compilation pipeline consists of two major phases:
1.  **RunHloPasses**: Applies GPU-specific HLO optimization passes including fusion, layout optimization, scheduling, and buffer assignment [[xla/service/gpu/gpu_compiler.cc:544-1076]]().
2.  **RunBackend**: Generates LLVM IR, compiles to target binary (PTX/HSACO), and creates the `GpuExecutable` [[xla/service/gpu/gpu_compiler.cc:1221-1496]]().

**GPU Compiler Pipeline**
```mermaid
graph LR
    HLO["HloModule"] --> RunHloPasses["RunHloPasses()"]
    RunHloPasses --> OptimizedHLO["Optimized HLO"]
    OptimizedHLO --> RunBackend["RunBackend()"]
    RunBackend --> GpuExecutable["GpuExecutable"]
    
    subgraph RunHloPassesSub["RunHloPasses() Phase"]
        direction TB
        PreSPMD["Pre-SPMD Passes"]
        SPMD["SPMD Partitioning"]
        OptPasses["Optimization Passes"]
        Fusion["Fusion Passes"]
        Schedule["Scheduling"]
        PostSchedule["Post-Scheduling"]
    end
    
    subgraph RunBackendSub["RunBackend() Phase"]
        direction TB
        BufferAssign["Buffer Assignment"]
        IRGen["Thunk/IR Emission"]
        Compile["Compile Binary (PTX/HSACO)"]
        Package["Package Executable"]
    end
```

Sources: [[xla/service/gpu/gpu_compiler.cc:382-388]](), [[xla/service/gpu/gpu_compiler.h:88-180]]()

## Architecture

The GPU compiler architecture consists of a common base class providing shared infrastructure, with platform-specific implementations for different GPU vendors.

### Class Hierarchy

```mermaid
classDiagram
    class Compiler {
        <<interface>>
        +Compile()
        +RunHloPasses()
        +RunBackend()
    }
    
    class LLVMCompiler {
        <<abstract>>
    }
    
    class GpuCompiler {
        <<abstract>>
        +RunHloPasses()
        +RunBackend()
        +CompileTargetBinary()
    }
    
    class NVPTXCompiler {
        +OptimizeHloConvolutionCanonicalization()
        +CompileTargetBinary()
    }
    
    class AMDGPUCompiler {
        +OptimizeHloConvolutionCanonicalization()
        +CompileTargetBinary()
    }
    
    Compiler <|-- LLVMCompiler
    LLVMCompiler <|-- GpuCompiler
    GpuCompiler <|-- NVPTXCompiler
    GpuCompiler <|-- AMDGPUCompiler
```

*   **GpuCompiler**: Implements shared logic for buffer allocation, scheduling, and LLVM IR generation [[xla/service/gpu/gpu_compiler.cc:16-150]]().
*   **NVPTXCompiler**: Specializes for NVIDIA GPUs. It handles PTX generation and integration with `libnvptxcompiler` or `ptxas` [[xla/service/gpu/nvptx_compiler.cc:1-100]]().
*   **AMDGPUCompiler**: Specializes for AMD GPUs (ROCm). It manages HSACO generation [[xla/service/gpu/amdgpu_compiler.cc:1-100]]().

Sources: [[xla/service/gpu/gpu_compiler.h:88-180]](), [[xla/service/gpu/nvptx_compiler.h:1-50]](), [[xla/service/gpu/amdgpu_compiler.h:1-50]]()

## HLO Optimization Passes

The `GpuCompiler::RunHloPasses` method constructs and executes a pipeline of HLO transformations.

### Core Optimization Phases

1.  **Pre-SPMD Passes**: Includes `CuDnnCustomCallConverter` and `CompositeRewriter` to normalize the graph [[xla/service/gpu/gpu_compiler.cc:439-469]]().
2.  **SPMD Partitioning**: When `num_partitions > 1`, the SPMD partitioner distributes computation [[xla/service/gpu/gpu_compiler.cc:471-524]]().
3.  **Algebraic Simplification**: `GpuAlgebraicSimplifier` performs GPU-specific reductions and constant folding [[xla/backends/gpu/transforms/algebraic_simplifier.cc:68-94]]().
4.  **Layout Assignment**: `GpuLayoutAssignment` [[xla/backends/gpu/transforms/layout_assignment.h:121]]() determines memory layouts to maximize coalesced access.
5.  **Collective Optimization**: Passes like `AllReduceCombiner` [[xla/service/gpu/gpu_compiler.cc:731-780]]() group communication operations.

### GEMM and Convolution Optimization
XLA uses a sophisticated pipeline to optimize matrix multiplications:
*   **GemmRewriter**: Converts `Dot` instructions to library calls or Triton fusions [[xla/backends/gpu/transforms/gemm_rewriter.cc:119]]().
*   **GemmFusion**: Fuses elementwise operations with GEMMs [[xla/backends/gpu/transforms/gemm_fusion.cc:117]]().
*   **NestGemmFusion**: Transforms Triton GEMM fusions into nested fusions with block-level tiling for better data reuse [[xla/backends/gpu/transforms/nest_gemm_fusion.cc:74-331]]().

Sources: [[xla/service/gpu/gpu_compiler.cc:544-1076]](), [[xla/backends/gpu/transforms/gemm_fusion.cc:1-100]]()

## Fusion Strategies

Fusion reduces memory traffic by combining multiple operations into a single kernel.

### Fusion Pipeline
The `GpuCompiler` invokes the fusion pipeline which includes:
*   **GpuPriorityFusion**: Greedily fuses instructions based on a cost model [[xla/backends/gpu/transforms/priority_fusion.cc]]().
*   **HorizontalFusion**: Fuses independent operations to increase GPU occupancy [[xla/backends/gpu/transforms/horizontal_loop_fusion.cc]]().

### Nested Fusion (NestGemmFusion)
This advanced strategy [[xla/backends/gpu/transforms/nest_gemm_fusion.cc:264-331]]() transforms `__triton_gemm` fusions into `__triton_nested_gemm_fusion`. It creates sub-fusions for LHS and RHS operands based on the `TritonGemmConfig` (tile sizes `block_m`, `block_n`, `block_k`).

**NestGemmFusion Structure**
```mermaid
graph TD
    subgraph OuterFusion["Outer Fusion (__triton_nested_gemm_fusion)"]
        direction TB
        LHSNested["LHS Nested Fusion (Block: M x K)"]
        RHSNested["RHS Nested Fusion (Block: K x N)"]
        DotInner["Dot / GEMM Core"]
        LHSNested --> DotInner
        RHSNested --> DotInner
    end
```

Sources: [[xla/service/gpu/gpu_compiler.cc:815-825]](), [[xla/backends/gpu/transforms/nest_gemm_fusion.cc:74-331]]()

## Scheduling and Buffer Assignment

### Scheduling
Scheduling determines the execution order of instructions. The `GpuLatencyHidingScheduler` [[xla/service/gpu/gpu_latency_hiding_scheduler.cc]]() is a key component that reorders operations to overlap communication (e.g., `AllReduce`) with computation.

**Latency Hiding Logic**
```mermaid
graph TD
    Sched["LatencyHidingScheduler"]
    AsyncStart["AsyncStart (Collective)"]
    Compute["Independent Compute"]
    AsyncDone["AsyncDone (Collective)"]
    
    Sched --> AsyncStart
    AsyncStart --> Compute
    Compute --> AsyncDone
```

### Buffer Assignment
The `BufferAssigner` [[xla/service/buffer_assignment.cc]]() calculates the lifecycle of every tensor and assigns them to `BufferAllocation` slots. The `GpuCompiler` uses this information to generate `Thunk` arguments [[xla/service/gpu/gpu_compiler.cc:1221-1250]]().

Sources: [[xla/service/gpu/gpu_hlo_schedule.cc:579-653]](), [[xla/service/latency_hiding_scheduler.cc:1-100]]()

## Autotuning System

XLA's GPU backend uses an autotuning framework to select the best algorithms for performance-critical operations.

### Autotuning Flow
The `AutotunerUtil` [[xla/service/gpu/autotuning/autotuner_util.cc]]() manages the process:
1.  **Candidate Generation**: Identifies potential algorithms (e.g., cuBLAS algorithms or Triton tiling configs).
2.  **Profiling**: Executes candidates on the actual hardware to measure latency [[xla/service/gpu/autotuning/gemm_algorithm_picker.cc]]().
3.  **Caching**: Results are stored in an in-memory or persistent cache [[xla/service/gpu/autotuning/autotuner_cache.cc]]().

### Autotune Levels
Controlled by `xla_gpu_autotune_level` [[xla/debug_options_flags.cc:181]]():
*   **Level 0**: No autotuning.
*   **Level 4 (Default)**: Exhaustive search including Triton tiling parameters and library algorithms.

Sources: [[xla/service/gpu/autotuning/autotuner_util.h:1-50]](), [[xla/debug_options_flags.cc:174-482]]()

## IR and Thunk Emission

The `ThunkEmitter` [[xla/service/gpu/thunk_emitter.cc]]() is responsible for converting optimized HLO into a `ThunkSequence`.

### Thunk Types
A `Thunk` is a runtime object that wraps a GPU operation [[xla/backends/gpu/runtime/thunk.h:46-52]]().
*   **KernelThunk**: Launches a generated CUDA/ROCm kernel [[xla/backends/gpu/runtime/kernel_thunk.h]]().
*   **GemmThunk**: Calls cuBLAS/rocBLAS [[xla/backends/gpu/runtime/gemm_thunk.h]]().
*   **CommandBufferThunk**: Executes a sequence of operations as a single GPU Graph [[xla/backends/gpu/runtime/command_buffer_thunk.h]]().

**Thunk Generation Flow**
```mermaid
graph LR
    HloFusion["HloFusionInstruction"] --> ThunkEmitter["ThunkEmitter"]
    ThunkEmitter --> KernelThunk["KernelThunk"]
    KernelThunk --> ThunkSequence["ThunkSequence"]
    ThunkSequence --> GpuExecutable["GpuExecutable"]
```

Sources: [[xla/service/gpu/thunk_emitter.cc:1-100]](), [[xla/backends/gpu/runtime/thunk.proto:46-107]]()

## StreamExecutor Integration

The `GpuCompiler` relies on `StreamExecutor` to interact with hardware.

*   **Platform Executor**: `CudaExecutor` or `RocmExecutor` [[xla/stream_executor/cuda/cuda_executor.cc]]().
*   **Command Buffers**: Batches operations into `se::CommandBuffer` for efficient execution [[xla/stream_executor/command_buffer.h]]().

```mermaid
graph TD
    subgraph CompilerSpace["Compiler Space"]
        GpuCompiler["GpuCompiler"]
        ThunkEmitter["ThunkEmitter"]
    end
    
    subgraph RuntimeSpace["Runtime Space"]
        GpuExecutable["GpuExecutable"]
        ThunkExecutor["ThunkExecutor"]
        StreamExecutor["StreamExecutor"]
    end
    
    GpuCompiler --> ThunkEmitter
    ThunkEmitter --> GpuExecutable
    GpuExecutable --> ThunkExecutor
    ThunkExecutor --> StreamExecutor
```

Sources: [[xla/service/gpu/gpu_executable.cc:1-100]](), [[xla/backends/gpu/runtime/command_executor.cc:1-50]]()

---

# Page: Triton Code Generation

# Triton Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/triton/common/assert_fail.patch](third_party/triton/common/assert_fail.patch)
- [third_party/triton/common/check_null_encoding.patch](third_party/triton/common/check_null_encoding.patch)
- [third_party/triton/common/llvm_cl902211192.patch](third_party/triton/common/llvm_cl902211192.patch)
- [third_party/triton/common/llvm_cl904544082.patch](third_party/triton/common/llvm_cl904544082.patch)
- [third_party/triton/common/llvm_cl910324404.patch](third_party/triton/common/llvm_cl910324404.patch)
- [third_party/triton/common/llvm_cl914652433.patch](third_party/triton/common/llvm_cl914652433.patch)
- [third_party/triton/common/revert3de9d04.patch](third_party/triton/common/revert3de9d04.patch)
- [third_party/triton/common/silence_matchAndRewrite_failures.patch](third_party/triton/common/silence_matchAndRewrite_failures.patch)
- [third_party/triton/common/speed_up_int4_unpacking.patch](third_party/triton/common/speed_up_int4_unpacking.patch)
- [third_party/triton/common/verify_nvmma_encoding.patch](third_party/triton/common/verify_nvmma_encoding.patch)
- [third_party/triton/common/wgmma_pipeline_fix.patch](third_party/triton/common/wgmma_pipeline_fix.patch)
- [third_party/triton/oss_only/build_files.patch](third_party/triton/oss_only/build_files.patch)
- [third_party/triton/workspace.bzl](third_party/triton/workspace.bzl)
- [xla/backends/gpu/codegen/BUILD](xla/backends/gpu/codegen/BUILD)
- [xla/backends/gpu/codegen/cudnn_test.cc](xla/backends/gpu/codegen/cudnn_test.cc)
- [xla/backends/gpu/codegen/custom.cc](xla/backends/gpu/codegen/custom.cc)
- [xla/backends/gpu/codegen/dynamic_slice_fusion_test.cc](xla/backends/gpu/codegen/dynamic_slice_fusion_test.cc)
- [xla/backends/gpu/codegen/fusion_emitter.cc](xla/backends/gpu/codegen/fusion_emitter.cc)
- [xla/backends/gpu/codegen/fusion_emitter.h](xla/backends/gpu/codegen/fusion_emitter.h)
- [xla/backends/gpu/codegen/triton/BUILD](xla/backends/gpu/codegen/triton/BUILD)
- [xla/backends/gpu/codegen/triton/collective_emitter.cc](xla/backends/gpu/codegen/triton/collective_emitter.cc)
- [xla/backends/gpu/codegen/triton/collective_emitter.h](xla/backends/gpu/codegen/triton/collective_emitter.h)
- [xla/backends/gpu/codegen/triton/collective_emitter_test.cc](xla/backends/gpu/codegen/triton/collective_emitter_test.cc)
- [xla/backends/gpu/codegen/triton/compilation_pipeline.cc](xla/backends/gpu/codegen/triton/compilation_pipeline.cc)
- [xla/backends/gpu/codegen/triton/compilation_pipeline.h](xla/backends/gpu/codegen/triton/compilation_pipeline.h)
- [xla/backends/gpu/codegen/triton/compilation_pipeline_cuda.cc](xla/backends/gpu/codegen/triton/compilation_pipeline_cuda.cc)
- [xla/backends/gpu/codegen/triton/compilation_pipeline_rocm.cc](xla/backends/gpu/codegen/triton/compilation_pipeline_rocm.cc)
- [xla/backends/gpu/codegen/triton/compilation_pipeline_test.cc](xla/backends/gpu/codegen/triton/compilation_pipeline_test.cc)
- [xla/backends/gpu/codegen/triton/dot_algorithms_test.cc](xla/backends/gpu/codegen/triton/dot_algorithms_test.cc)
- [xla/backends/gpu/codegen/triton/fusion.cc](xla/backends/gpu/codegen/triton/fusion.cc)
- [xla/backends/gpu/codegen/triton/fusion.h](xla/backends/gpu/codegen/triton/fusion.h)
- [xla/backends/gpu/codegen/triton/fusion_test.cc](xla/backends/gpu/codegen/triton/fusion_test.cc)
- [xla/backends/gpu/codegen/triton/ir/tests/canonicalize.mlir](xla/backends/gpu/codegen/triton/ir/tests/canonicalize.mlir)
- [xla/backends/gpu/codegen/triton/ir/tests/invalid.mlir](xla/backends/gpu/codegen/triton/ir/tests/invalid.mlir)
- [xla/backends/gpu/codegen/triton/ir/tests/ops.mlir](xla/backends/gpu/codegen/triton/ir/tests/ops.mlir)
- [xla/backends/gpu/codegen/triton/ir/triton_xla_attrs.cc](xla/backends/gpu/codegen/triton/ir/triton_xla_attrs.cc)
- [xla/backends/gpu/codegen/triton/ir/triton_xla_ops.cc](xla/backends/gpu/codegen/triton/ir/triton_xla_ops.cc)
- [xla/backends/gpu/codegen/triton/ir/triton_xla_ops.td](xla/backends/gpu/codegen/triton/ir/triton_xla_ops.td)
- [xla/backends/gpu/codegen/triton/support.cc](xla/backends/gpu/codegen/triton/support.cc)
- [xla/backends/gpu/codegen/triton/support_legacy.cc](xla/backends/gpu/codegen/triton/support_legacy.cc)
- [xla/backends/gpu/codegen/triton/support_legacy_test.cc](xla/backends/gpu/codegen/triton/support_legacy_test.cc)
- [xla/backends/gpu/codegen/triton/support_test.cc](xla/backends/gpu/codegen/triton/support_test.cc)
- [xla/backends/gpu/codegen/triton/test_utils.cc](xla/backends/gpu/codegen/triton/test_utils.cc)
- [xla/backends/gpu/codegen/triton/test_utils.h](xla/backends/gpu/codegen/triton/test_utils.h)
- [xla/backends/gpu/codegen/triton/tests/BUILD](xla/backends/gpu/codegen/triton/tests/BUILD)
- [xla/backends/gpu/codegen/triton/tests/bitcast/bitcast_reshape_non_contiguous_collapse.hlo](xla/backends/gpu/codegen/triton/tests/bitcast/bitcast_reshape_non_contiguous_collapse.hlo)
- [xla/backends/gpu/codegen/triton/tests/bitcast/bitcast_reshape_non_contiguous_expand.hlo](xla/backends/gpu/codegen/triton/tests/bitcast/bitcast_reshape_non_contiguous_expand.hlo)
- [xla/backends/gpu/codegen/triton/tests/bitcast/bitcast_transpose_permutation_inversion.hlo](xla/backends/gpu/codegen/triton/tests/bitcast/bitcast_transpose_permutation_inversion.hlo)
- [xla/backends/gpu/codegen/triton/tests/dot/dot.hlo](xla/backends/gpu/codegen/triton/tests/dot/dot.hlo)
- [xla/backends/gpu/codegen/triton/tests/dot/dot_broadcast_sequential_dim_mismatch.hlo](xla/backends/gpu/codegen/triton/tests/dot/dot_broadcast_sequential_dim_mismatch.hlo)
- [xla/backends/gpu/codegen/triton/tests/fusion_emitter_shared_dialect_test.cc](xla/backends/gpu/codegen/triton/tests/fusion_emitter_shared_dialect_test.cc)
- [xla/backends/gpu/codegen/triton/tma_utils.cc](xla/backends/gpu/codegen/triton/tma_utils.cc)
- [xla/backends/gpu/codegen/triton/tma_utils.h](xla/backends/gpu/codegen/triton/tma_utils.h)
- [xla/backends/gpu/codegen/triton/tma_utils_test.cc](xla/backends/gpu/codegen/triton/tma_utils_test.cc)
- [xla/backends/gpu/codegen/triton/transforms/BUILD](xla/backends/gpu/codegen/triton/transforms/BUILD)
- [xla/backends/gpu/codegen/triton/transforms/int4_passes.cc](xla/backends/gpu/codegen/triton/transforms/int4_passes.cc)
- [xla/backends/gpu/codegen/triton/transforms/passes.h](xla/backends/gpu/codegen/triton/transforms/passes.h)
- [xla/backends/gpu/codegen/triton/transforms/passes.td](xla/backends/gpu/codegen/triton/transforms/passes.td)
- [xla/backends/gpu/codegen/triton/transforms/stablehlo_lower_to_triton.cc](xla/backends/gpu/codegen/triton/transforms/stablehlo_lower_to_triton.cc)
- [xla/backends/gpu/codegen/triton/transforms/tests/int4_packed_dim.mlir](xla/backends/gpu/codegen/triton/transforms/tests/int4_packed_dim.mlir)
- [xla/backends/gpu/codegen/triton/transforms/tests/optimize_dot_operands.mlir](xla/backends/gpu/codegen/triton/transforms/tests/optimize_dot_operands.mlir)
- [xla/backends/gpu/codegen/triton/transforms/tests/stable_hlo_to_triton_lowering.mlir](xla/backends/gpu/codegen/triton/transforms/tests/stable_hlo_to_triton_lowering.mlir)
- [xla/backends/gpu/codegen/triton/transforms/tests/triton_xla_extract_insert_to_triton.mlir](xla/backends/gpu/codegen/triton/transforms/tests/triton_xla_extract_insert_to_triton.mlir)
- [xla/backends/gpu/codegen/triton/transforms/tests/triton_xla_remote_access.mlir](xla/backends/gpu/codegen/triton/transforms/tests/triton_xla_remote_access.mlir)
- [xla/backends/gpu/codegen/triton/transforms/triton_xla_extract_insert_to_triton_pass.cc](xla/backends/gpu/codegen/triton/transforms/triton_xla_extract_insert_to_triton_pass.cc)
- [xla/backends/gpu/codegen/triton/transforms/triton_xla_lower_remote_access_pass.cc](xla/backends/gpu/codegen/triton/transforms/triton_xla_lower_remote_access_pass.cc)
- [xla/backends/gpu/codegen/triton/triton_gemm_fusion_test.cc](xla/backends/gpu/codegen/triton/triton_gemm_fusion_test.cc)
- [xla/backends/gpu/codegen/triton/xtile_compiler.cc](xla/backends/gpu/codegen/triton/xtile_compiler.cc)
- [xla/backends/gpu/codegen/triton/xtile_compiler.h](xla/backends/gpu/codegen/triton/xtile_compiler.h)
- [xla/backends/gpu/codegen/triton/xtile_test_base.cc](xla/backends/gpu/codegen/triton/xtile_test_base.cc)
- [xla/backends/gpu/codegen/triton/xtile_test_base.h](xla/backends/gpu/codegen/triton/xtile_test_base.h)
- [xla/backends/gpu/transforms/dot_algorithm_rewriter.cc](xla/backends/gpu/transforms/dot_algorithm_rewriter.cc)
- [xla/backends/gpu/transforms/dot_algorithm_rewriter_test.cc](xla/backends/gpu/transforms/dot_algorithm_rewriter_test.cc)
- [xla/codegen/tiling/experimental/BUILD](xla/codegen/tiling/experimental/BUILD)
- [xla/codegen/tiling/experimental/scheduling.cc](xla/codegen/tiling/experimental/scheduling.cc)
- [xla/codegen/tiling/experimental/scheduling.h](xla/codegen/tiling/experimental/scheduling.h)
- [xla/codegen/tiling/experimental/scheduling_test.cc](xla/codegen/tiling/experimental/scheduling_test.cc)
- [xla/codegen/tiling/experimental/tile.cc](xla/codegen/tiling/experimental/tile.cc)
- [xla/codegen/tiling/experimental/tile.h](xla/codegen/tiling/experimental/tile.h)
- [xla/codegen/tiling/experimental/tile_propagation.cc](xla/codegen/tiling/experimental/tile_propagation.cc)
- [xla/codegen/tiling/experimental/tile_propagation_test.cc](xla/codegen/tiling/experimental/tile_propagation_test.cc)
- [xla/codegen/tiling/experimental/tiled_hlo.cc](xla/codegen/tiling/experimental/tiled_hlo.cc)
- [xla/codegen/tiling/experimental/tiled_hlo.h](xla/codegen/tiling/experimental/tiled_hlo.h)
- [xla/codegen/tiling/experimental/tiled_hlo_test.cc](xla/codegen/tiling/experimental/tiled_hlo_test.cc)
- [xla/codegen/tiling/experimental/tiling_space.cc](xla/codegen/tiling/experimental/tiling_space.cc)
- [xla/codegen/tiling/experimental/tiling_space.h](xla/codegen/tiling/experimental/tiling_space.h)
- [xla/codegen/tiling/experimental/tiling_space_test.cc](xla/codegen/tiling/experimental/tiling_space_test.cc)
- [xla/codegen/xtile/codegen/BUILD](xla/codegen/xtile/codegen/BUILD)
- [xla/codegen/xtile/codegen/dot_algorithms.cc](xla/codegen/xtile/codegen/dot_algorithms.cc)
- [xla/codegen/xtile/codegen/dot_algorithms_test.cc](xla/codegen/xtile/codegen/dot_algorithms_test.cc)
- [xla/codegen/xtile/codegen/emitter_helpers.cc](xla/codegen/xtile/codegen/emitter_helpers.cc)
- [xla/codegen/xtile/codegen/emitter_helpers.h](xla/codegen/xtile/codegen/emitter_helpers.h)
- [xla/codegen/xtile/codegen/experimental_fusion_emitter.cc](xla/codegen/xtile/codegen/experimental_fusion_emitter.cc)
- [xla/codegen/xtile/codegen/experimental_fusion_emitter.h](xla/codegen/xtile/codegen/experimental_fusion_emitter.h)
- [xla/codegen/xtile/codegen/fusion_emitter.cc](xla/codegen/xtile/codegen/fusion_emitter.cc)
- [xla/pjrt/triton_cuda.cc](xla/pjrt/triton_cuda.cc)
- [xla/service/gpu/autotuning/autotune_cache_key.h](xla/service/gpu/autotuning/autotune_cache_key.h)

</details>



## Purpose and Scope

This page documents the Triton code generation subsystem in XLA, which converts HLO fusion operations into Triton MLIR and ultimately into GPU kernels (PTX/AMDGPU). The Triton code generator is a critical component of XLA's GPU backend that handles matrix multiplication (GEMM) and general element-wise fusion operations by leveraging the Triton compiler's ability to generate highly optimized tiling and pipelining logic.

This page covers:
- The architecture of Triton code generation and the XTile IR
- Instruction support detection and capability checking
- The compilation pipeline from HLO to Triton MLIR to LLVM IR
- Specialized handling for Dot (GEMM) and Collective operations

**Sources:** [xla/backends/gpu/codegen/triton/fusion.h:1-30](), [xla/backends/gpu/codegen/triton/xtile_compiler.h:1-30]()

---

## Architecture Overview

The Triton code generation pipeline transforms a tiled HLO fusion computation into executable GPU code through multiple intermediate representations. A key abstraction is the **XTile** dialect, which serves as a bridge between HLO's logical operations and Triton's block-based execution model.

### Data Flow and Code Entities

The following diagram maps the high-level data flow to the specific classes and functions responsible for each transformation.

```mermaid
graph TD
    subgraph "HLO Space"
        A["HloFusionInstruction"]
        B["HloFusionAnalysis"]
    end

    subgraph "XTile IR Generation"
        C["TritonFusion::EmitXTileModule"]
        D["TiledHloComputation"]
        E["xtile::EmitTiledComputation"]
    end

    subgraph "MLIR Transformation"
        F["XTileCompiler::Compile"]
        G["TritonXlaTransforms"]
    end

    subgraph "Backend Pipeline"
        H["TritonCompilationPipeline"]
        I["LLVM IR"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

**Sources:** [xla/backends/gpu/codegen/triton/fusion.cc:1-100](), [xla/backends/gpu/codegen/triton/xtile_compiler.cc:158-170](), [xla/backends/gpu/codegen/triton/compilation_pipeline.cc:1-50]()

---

## Instruction Support Detection

Before a fusion is assigned to the Triton backend, XLA performs a feasibility check using `IsTritonSupportedInstruction`. This logic ensures that the hardware and the Triton compiler can handle the specific HLO opcodes and data types.

### Support Matrix

| Category | Implementation | Supported Features |
| :--- | :--- | :--- |
| **Data Types** | `IsTritonSupportedDataType` | PRED, S8/16/32/64, F16/32/64, BF16, F8 (E5M2, E4M3FN). [xla/backends/gpu/codegen/triton/support.cc:50-97]() |
| **Elementwise** | `TritonSupportedUnaryElementwiseOps` | Abs, Negate, Exp, Log, Sqrt, Rsqrt, Sin, Cos, Tanh, etc. [xla/backends/gpu/codegen/triton/support.cc:99-168]() |
| **Conversions** | `IsTritonSupportedConversion` | Supports standard float/int casts; FP8 requires Ada/Hopper+. [xla/backends/gpu/codegen/triton/support.cc:170-205]() |
| **Reductions** | `CanTritonHandleReduce` | Single-dimension row reductions with scalar neutral elements. [xla/backends/gpu/codegen/triton/support.cc:380-420]() |

**Sources:** [xla/backends/gpu/codegen/triton/support.cc:50-205](), [xla/backends/gpu/codegen/triton/support.h:1-40]()

---

## XTile IR Generation

The generation starts with `EmitXTileModule`, which translates a `HloFusionInstruction` into the `xtile` MLIR dialect. This process utilizes **Tiling Analysis** to determine how the computation should be partitioned across GPU thread blocks.

### Key Implementation Details
- **Tiled HLO:** The emitter uses `TiledHloComputation` to represent the HLO graph where each instruction is annotated with a tiling specification. [xla/codegen/tiling/experimental/tiled_hlo.h:1-50]()
- **Recursive Emission:** `EmitTiledComputation` walks the HLO graph and calls specialized emitters for different opcodes. [xla/codegen/xtile/codegen/experimental_fusion_emitter.cc:103-105]()
- **Padded Tiles:** Triton requires tile sizes to be powers of two. `GetPaddedTileSizes` ensures compliance by padding HLO dimensions. [xla/codegen/xtile/codegen/emitter_helpers.cc:103-107]()

### Tiling Propagation
Tiling must be consistent across the graph. The `TilePropagation` logic determines how a tile specification at the output (root) of a fusion influences the required tiles for its operands.
- **Cwise Ops:** Tiles are propagated 1:1. [xla/codegen/tiling/experimental/tile_propagation.cc:90-98]()
- **Broadcasts:** Dimensions are mapped according to the broadcast dimension mapping. [xla/codegen/tiling/experimental/tile_propagation.cc:100-109]()
- **Concatenate:** Requires adjusting offsets and checking if boundaries align with tile sizes. [xla/codegen/tiling/experimental/tile_propagation.cc:135-180]()

**Sources:** [xla/codegen/xtile/codegen/experimental_fusion_emitter.cc:103-185](), [xla/codegen/tiling/experimental/tile_propagation.cc:90-180]()

---

## Dot (GEMM) and Collective Operations

### Matrix Multiplication (Dot)
Triton is heavily optimized for GEMMs. The emitter canonicalizes operands into 2D shapes and generates an `scf.for` loop over the contracting dimension.
- **Looping:** `GetDotLoopIterationCount` calculates how many tiles are needed along the K-dimension. [xla/codegen/xtile/codegen/experimental_fusion_emitter.cc:103-105]()
- **Precision:** Supports specialized algorithms like `dot_bf16_bf16_f32_x3` for higher precision accumulation. [xla/backends/gpu/codegen/triton/dot_algorithms_test.cc:135-150]()

### Collective Operations
The `CollectiveEmitter` handles communication ops within Triton kernels, such as `AllReduce`.
- **Replica Groups:** Collectives are emitted with replica group information and channel handles. [xla/codegen/xtile/codegen/experimental_fusion_emitter.cc:121-167]()
- **Lowering:** These are lowered to specialized Triton XLA operations that interface with the runtime's collective communication stack. [xla/backends/gpu/codegen/triton/collective_emitter.cc:1-50]()

**Sources:** [xla/codegen/xtile/codegen/experimental_fusion_emitter.cc:121-167](), [xla/backends/gpu/codegen/triton/dot_algorithms_test.cc:135-170]()

---

## The Compilation Pipeline

Once XTile MLIR is generated, it passes through the `TritonCompilationPipeline` to reach LLVM IR.

### MLIR Dialects and Passes
The pipeline loads a variety of dialects, including `ttir` (Triton), `ttgpu` (TritonGPU), and `xla_gpu`. [xla/backends/gpu/codegen/triton/xtile_compiler.cc:158-170]()

```mermaid
graph LR
    subgraph "TritonXlaTransforms"
        P1["triton-xla-lower-xtile"]
        P2["triton-xla-extract-insert-to-triton"]
        P3["triton-xla-lower-atomics"]
    end

    subgraph "Triton Standard Passes"
        S1["TritonToTritonGPU"]
        S2["TritonGPUToLLVM"]
    end

    P1 --> P2
    P2 --> P3
    P3 --> S1
    S1 --> S2
```

### Backend Specifics
- **CUDA:** Uses `CudaComputeCapability` to enable features like TMA (Tensor Memory Accelerator) and warp specialization. [xla/backends/gpu/codegen/triton/compilation_pipeline_cuda.cc:1-50]()
- **ROCm:** Uses `RocmComputeCapability` for AMD-specific Triton lowering (e.g., `TritonAMDGPUToLLVM`). [xla/backends/gpu/codegen/triton/compilation_pipeline_rocm.cc:1-50]()

**Sources:** [xla/backends/gpu/codegen/triton/xtile_compiler.cc:158-170](), [xla/backends/gpu/codegen/triton/compilation_pipeline.cc:145-195]()

---

## Autotuning and Caching

Triton kernels are subject to autotuning to find optimal block sizes and warp counts. The `AutotuneCacheKey` is used to persist these results.
- **Key Components:** The key includes the GPU model string, a canonicalized HLO representation of the fusion, and a version number (currently 42). [xla/service/gpu/autotuning/autotune_cache_key.h:30-41]()
- **Invalidation:** The version is incremented whenever Triton integration or code generation logic changes significantly. [xla/service/gpu/autotuning/autotune_cache_key.h:37]()

**Sources:** [xla/service/gpu/autotuning/autotune_cache_key.h:30-86]()

---

# Page: GPU Runtime and Command Buffers

# GPU Runtime and Command Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [docs/hlo_to_thunks.md](docs/hlo_to_thunks.md)
- [docs/images/hlo_to_thunks.mermaid.txt](docs/images/hlo_to_thunks.mermaid.txt)
- [docs/images/hlo_to_thunks.svg](docs/images/hlo_to_thunks.svg)
- [xla/BUILD](xla/BUILD)
- [xla/backends/cpu/runtime/convolution_dims.cc](xla/backends/cpu/runtime/convolution_dims.cc)
- [xla/backends/cpu/runtime/convolution_dims.h](xla/backends/cpu/runtime/convolution_dims.h)
- [xla/backends/cpu/runtime/dot_dims.cc](xla/backends/cpu/runtime/dot_dims.cc)
- [xla/backends/gpu/autotuner/hipblaslt.cc](xla/backends/gpu/autotuner/hipblaslt.cc)
- [xla/backends/gpu/codegen/cudnn.cc](xla/backends/gpu/codegen/cudnn.cc)
- [xla/backends/gpu/runtime/BUILD](xla/backends/gpu/runtime/BUILD)
- [xla/backends/gpu/runtime/all_reduce_thunk_multigpu_test.cc](xla/backends/gpu/runtime/all_reduce_thunk_multigpu_test.cc)
- [xla/backends/gpu/runtime/collective_group_thunk.cc](xla/backends/gpu/runtime/collective_group_thunk.cc)
- [xla/backends/gpu/runtime/collective_group_thunk.h](xla/backends/gpu/runtime/collective_group_thunk.h)
- [xla/backends/gpu/runtime/collective_thunk_multigpu_test_utils.cc](xla/backends/gpu/runtime/collective_thunk_multigpu_test_utils.cc)
- [xla/backends/gpu/runtime/collective_thunk_multigpu_test_utils.h](xla/backends/gpu/runtime/collective_thunk_multigpu_test_utils.h)
- [xla/backends/gpu/runtime/command.cc](xla/backends/gpu/runtime/command.cc)
- [xla/backends/gpu/runtime/command.h](xla/backends/gpu/runtime/command.h)
- [xla/backends/gpu/runtime/command_buffer_cmd_emitter.cc](xla/backends/gpu/runtime/command_buffer_cmd_emitter.cc)
- [xla/backends/gpu/runtime/command_buffer_cmd_emitter.h](xla/backends/gpu/runtime/command_buffer_cmd_emitter.h)
- [xla/backends/gpu/runtime/command_buffer_cmd_emitter_test.cc](xla/backends/gpu/runtime/command_buffer_cmd_emitter_test.cc)
- [xla/backends/gpu/runtime/command_buffer_cmd_test.cc](xla/backends/gpu/runtime/command_buffer_cmd_test.cc)
- [xla/backends/gpu/runtime/command_buffer_conversion_pass.cc](xla/backends/gpu/runtime/command_buffer_conversion_pass.cc)
- [xla/backends/gpu/runtime/command_buffer_conversion_pass.h](xla/backends/gpu/runtime/command_buffer_conversion_pass.h)
- [xla/backends/gpu/runtime/command_buffer_conversion_pass_test.cc](xla/backends/gpu/runtime/command_buffer_conversion_pass_test.cc)
- [xla/backends/gpu/runtime/command_buffer_thunk.cc](xla/backends/gpu/runtime/command_buffer_thunk.cc)
- [xla/backends/gpu/runtime/command_buffer_thunk.h](xla/backends/gpu/runtime/command_buffer_thunk.h)
- [xla/backends/gpu/runtime/command_buffer_thunk_test.cc](xla/backends/gpu/runtime/command_buffer_thunk_test.cc)
- [xla/backends/gpu/runtime/command_executor.cc](xla/backends/gpu/runtime/command_executor.cc)
- [xla/backends/gpu/runtime/command_executor.h](xla/backends/gpu/runtime/command_executor.h)
- [xla/backends/gpu/runtime/command_executor_test.cc](xla/backends/gpu/runtime/command_executor_test.cc)
- [xla/backends/gpu/runtime/conditional_thunk.cc](xla/backends/gpu/runtime/conditional_thunk.cc)
- [xla/backends/gpu/runtime/conditional_thunk.h](xla/backends/gpu/runtime/conditional_thunk.h)
- [xla/backends/gpu/runtime/conditional_thunk_test.cc](xla/backends/gpu/runtime/conditional_thunk_test.cc)
- [xla/backends/gpu/runtime/cuda_command_buffer_thunk_test.cc](xla/backends/gpu/runtime/cuda_command_buffer_thunk_test.cc)
- [xla/backends/gpu/runtime/cudnn_thunk.cc](xla/backends/gpu/runtime/cudnn_thunk.cc)
- [xla/backends/gpu/runtime/cudnn_thunk.h](xla/backends/gpu/runtime/cudnn_thunk.h)
- [xla/backends/gpu/runtime/cudnn_thunk_test.cc](xla/backends/gpu/runtime/cudnn_thunk_test.cc)
- [xla/backends/gpu/runtime/custom_kernel_thunk.cc](xla/backends/gpu/runtime/custom_kernel_thunk.cc)
- [xla/backends/gpu/runtime/custom_kernel_thunk.h](xla/backends/gpu/runtime/custom_kernel_thunk.h)
- [xla/backends/gpu/runtime/custom_kernel_thunk_test.cc](xla/backends/gpu/runtime/custom_kernel_thunk_test.cc)
- [xla/backends/gpu/runtime/dynamic_memcpy_thunk.cc](xla/backends/gpu/runtime/dynamic_memcpy_thunk.cc)
- [xla/backends/gpu/runtime/dynamic_slice_thunk.cc](xla/backends/gpu/runtime/dynamic_slice_thunk.cc)
- [xla/backends/gpu/runtime/dynamic_slice_thunk.h](xla/backends/gpu/runtime/dynamic_slice_thunk.h)
- [xla/backends/gpu/runtime/dynamic_slice_thunk_test.cc](xla/backends/gpu/runtime/dynamic_slice_thunk_test.cc)
- [xla/backends/gpu/runtime/event_pool.cc](xla/backends/gpu/runtime/event_pool.cc)
- [xla/backends/gpu/runtime/event_pool.h](xla/backends/gpu/runtime/event_pool.h)
- [xla/backends/gpu/runtime/gpublas_lt_matmul_thunk.cc](xla/backends/gpu/runtime/gpublas_lt_matmul_thunk.cc)
- [xla/backends/gpu/runtime/gpublas_lt_matmul_thunk.h](xla/backends/gpu/runtime/gpublas_lt_matmul_thunk.h)
- [xla/backends/gpu/runtime/gpublas_lt_matmul_thunk_test.cc](xla/backends/gpu/runtime/gpublas_lt_matmul_thunk_test.cc)
- [xla/backends/gpu/runtime/kernel_thunk.cc](xla/backends/gpu/runtime/kernel_thunk.cc)
- [xla/backends/gpu/runtime/kernel_thunk.h](xla/backends/gpu/runtime/kernel_thunk.h)
- [xla/backends/gpu/runtime/kernel_thunk_test.cc](xla/backends/gpu/runtime/kernel_thunk_test.cc)
- [xla/backends/gpu/runtime/sequential_thunk.cc](xla/backends/gpu/runtime/sequential_thunk.cc)
- [xla/backends/gpu/runtime/sequential_thunk.h](xla/backends/gpu/runtime/sequential_thunk.h)
- [xla/backends/gpu/runtime/sequential_thunk_test.cc](xla/backends/gpu/runtime/sequential_thunk_test.cc)
- [xla/backends/gpu/runtime/thunk.cc](xla/backends/gpu/runtime/thunk.cc)
- [xla/backends/gpu/runtime/thunk.h](xla/backends/gpu/runtime/thunk.h)
- [xla/backends/gpu/runtime/thunk.proto](xla/backends/gpu/runtime/thunk.proto)
- [xla/backends/gpu/runtime/thunk_executor.cc](xla/backends/gpu/runtime/thunk_executor.cc)
- [xla/backends/gpu/runtime/thunk_executor.h](xla/backends/gpu/runtime/thunk_executor.h)
- [xla/backends/gpu/runtime/thunk_executor_test.cc](xla/backends/gpu/runtime/thunk_executor_test.cc)
- [xla/backends/gpu/runtime/thunk_kind.proto](xla/backends/gpu/runtime/thunk_kind.proto)
- [xla/backends/gpu/runtime/thunk_pass_pipeline.cc](xla/backends/gpu/runtime/thunk_pass_pipeline.cc)
- [xla/backends/gpu/runtime/thunk_pass_pipeline.h](xla/backends/gpu/runtime/thunk_pass_pipeline.h)
- [xla/backends/gpu/runtime/thunk_pass_pipeline_test.cc](xla/backends/gpu/runtime/thunk_pass_pipeline_test.cc)
- [xla/backends/gpu/runtime/thunk_proto_deserialization.cc](xla/backends/gpu/runtime/thunk_proto_deserialization.cc)
- [xla/backends/gpu/runtime/thunk_proto_deserialization.h](xla/backends/gpu/runtime/thunk_proto_deserialization.h)
- [xla/backends/gpu/runtime/thunk_proto_deserialization_test.cc](xla/backends/gpu/runtime/thunk_proto_deserialization_test.cc)
- [xla/backends/gpu/runtime/while_loop.cc](xla/backends/gpu/runtime/while_loop.cc)
- [xla/backends/gpu/runtime/while_loop.h](xla/backends/gpu/runtime/while_loop.h)
- [xla/backends/gpu/runtime/while_loop_test.cc](xla/backends/gpu/runtime/while_loop_test.cc)
- [xla/backends/gpu/runtime/while_thunk.cc](xla/backends/gpu/runtime/while_thunk.cc)
- [xla/backends/gpu/runtime/while_thunk.h](xla/backends/gpu/runtime/while_thunk.h)
- [xla/backends/gpu/runtime/while_thunk_test.cc](xla/backends/gpu/runtime/while_thunk_test.cc)
- [xla/codegen/emitters/kernel_arguments.cc](xla/codegen/emitters/kernel_arguments.cc)
- [xla/codegen/emitters/kernel_arguments.h](xla/codegen/emitters/kernel_arguments.h)
- [xla/codegen/emitters/kernel_arguments_test.cc](xla/codegen/emitters/kernel_arguments_test.cc)
- [xla/debug_options_flags.cc](xla/debug_options_flags.cc)
- [xla/debug_options_flags.h](xla/debug_options_flags.h)
- [xla/debug_options_flags_test.cc](xla/debug_options_flags_test.cc)
- [xla/debug_options_parsers.cc](xla/debug_options_parsers.cc)
- [xla/debug_options_parsers.h](xla/debug_options_parsers.h)
- [xla/debug_options_parsers_test.cc](xla/debug_options_parsers_test.cc)
- [xla/runtime/BUILD](xla/runtime/BUILD)
- [xla/runtime/buffer_use.cc](xla/runtime/buffer_use.cc)
- [xla/runtime/buffer_use.h](xla/runtime/buffer_use.h)
- [xla/runtime/buffer_use_test.cc](xla/runtime/buffer_use_test.cc)
- [xla/runtime/execution_graph.cc](xla/runtime/execution_graph.cc)
- [xla/runtime/execution_graph.h](xla/runtime/execution_graph.h)
- [xla/runtime/execution_graph_test.cc](xla/runtime/execution_graph_test.cc)
- [xla/runtime/hang_watchdog.cc](xla/runtime/hang_watchdog.cc)
- [xla/runtime/hang_watchdog.h](xla/runtime/hang_watchdog.h)
- [xla/runtime/hang_watchdog_test.cc](xla/runtime/hang_watchdog_test.cc)
- [xla/runtime/object_pool.h](xla/runtime/object_pool.h)
- [xla/runtime/object_pool_test.cc](xla/runtime/object_pool_test.cc)
- [xla/runtime/resource_use.h](xla/runtime/resource_use.h)
- [xla/service/executable.h](xla/service/executable.h)
- [xla/service/gpu/BUILD](xla/service/gpu/BUILD)
- [xla/service/gpu/amdgpu_compiler.cc](xla/service/gpu/amdgpu_compiler.cc)
- [xla/service/gpu/amdgpu_compiler.h](xla/service/gpu/amdgpu_compiler.h)
- [xla/service/gpu/determinism_test.cc](xla/service/gpu/determinism_test.cc)
- [xla/service/gpu/dot_algorithm_support_test.cc](xla/service/gpu/dot_algorithm_support_test.cc)
- [xla/service/gpu/gpu_compiler.cc](xla/service/gpu/gpu_compiler.cc)
- [xla/service/gpu/gpu_compiler.h](xla/service/gpu/gpu_compiler.h)
- [xla/service/gpu/gpu_compiler_test.cc](xla/service/gpu/gpu_compiler_test.cc)
- [xla/service/gpu/gpu_executable.cc](xla/service/gpu/gpu_executable.cc)
- [xla/service/gpu/gpu_executable.h](xla/service/gpu/gpu_executable.h)
- [xla/service/gpu/gpu_executable.proto](xla/service/gpu/gpu_executable.proto)
- [xla/service/gpu/gpu_executable_test.cc](xla/service/gpu/gpu_executable_test.cc)
- [xla/service/gpu/nvptx_compiler.cc](xla/service/gpu/nvptx_compiler.cc)
- [xla/service/gpu/nvptx_compiler.h](xla/service/gpu/nvptx_compiler.h)
- [xla/stream_executor/cuda/cuda_blas_lt.cc](xla/stream_executor/cuda/cuda_blas_lt.cc)
- [xla/stream_executor/cuda/cuda_blas_lt.h](xla/stream_executor/cuda/cuda_blas_lt.h)
- [xla/stream_executor/cuda/cuda_blas_lt_test.cc](xla/stream_executor/cuda/cuda_blas_lt_test.cc)
- [xla/stream_executor/gpu/gpu_blas_lt.cc](xla/stream_executor/gpu/gpu_blas_lt.cc)
- [xla/stream_executor/gpu/gpu_blas_lt.h](xla/stream_executor/gpu/gpu_blas_lt.h)
- [xla/stream_executor/rocm/hip_blas_lt.cc](xla/stream_executor/rocm/hip_blas_lt.cc)
- [xla/stream_executor/rocm/hip_blas_lt.h](xla/stream_executor/rocm/hip_blas_lt.h)
- [xla/stream_executor/sycl/sycl_blas_lt.cc](xla/stream_executor/sycl/sycl_blas_lt.cc)
- [xla/stream_executor/sycl/sycl_blas_lt.h](xla/stream_executor/sycl/sycl_blas_lt.h)
- [xla/xla.proto](xla/xla.proto)

</details>



## Purpose and Scope

This document covers the GPU runtime execution system in XLA, focusing on the **thunk abstraction** that represents runtime operations, the **ThunkEmitter** that converts HLO instructions into thunks, and the **command buffer system** that enables hardware-accelerated graph execution using CUDA graphs or equivalent ROCm functionality.

For information about GPU compilation and code generation, see [GPU Compiler and HLO Passes](3.1) and [Triton Code Generation](3.2). For GPU collective operations, see [GPU Collective Operations](3.4). For the hardware abstraction layer, see [StreamExecutor Interface](5.1).

---

## Thunk Abstraction

### Overview

A **thunk** is the runtime representation of a GPU operation in XLA. Thunks encapsulate the work needed to execute a single HLO instruction or a sequence of instructions on the GPU. The thunk abstraction provides a uniform interface for executing diverse operations (kernels, memory copies, collective operations, etc.) and managing their dependencies.

**Sources:** [xla/backends/gpu/runtime/thunk.h](), [xla/backends/gpu/runtime/thunk.proto]()

### Thunk Base Class

```mermaid
graph TB
    Thunk["Thunk<br/>(Base Class)"]
    
    Thunk --> ThunkInfo["ThunkInfo<br/>profile_annotation<br/>execution_stream_id"]
    Thunk --> ExecuteParams["ExecuteParams<br/>buffer_allocations<br/>stream<br/>command_buffer_trace_stream"]
    
    Thunk --> Methods["Key Methods:<br/>ExecuteOnStream()<br/>Initialize()<br/>Prepare()"]
    
    KernelThunk["KernelThunk"]
    GemmThunk["GemmThunk"]
    ConvolutionThunk["ConvolutionThunk"]
    CollectiveThunk["CollectiveThunk"]
    SequentialThunk["SequentialThunk"]
    ConditionalThunk["ConditionalThunk"]
    WhileThunk["WhileThunk"]
    CommandBufferThunk["CommandBufferThunk"]
    CopyThunk["CopyThunk"]
    CustomCallThunk["CustomCallThunk"]
    
    Thunk -.inherits.-> KernelThunk
    Thunk -.inherits.-> GemmThunk
    Thunk -.inherits.-> ConvolutionThunk
    Thunk -.inherits.-> CollectiveThunk
    Thunk -.inherits.-> SequentialThunk
    Thunk -.inherits.-> ConditionalThunk
    Thunk -.inherits.-> WhileThunk
    Thunk -.inherits.-> CommandBufferThunk
    Thunk -.inherits.-> CopyThunk
    Thunk -.inherits.-> CustomCallThunk
```

**Sources:** [xla/backends/gpu/runtime/thunk.h:58-251](), [xla/backends/gpu/runtime/thunk.proto:46-64]()

### Key Thunk Types

| Thunk Type | Purpose | Proto Message |
|------------|---------|---------------|
| `KernelThunk` | Launches GPU kernels | `KernelThunkProto` |
| `GemmThunk` | Matrix multiplication (cuBLAS) | `GemmThunkProto` |
| `GpublasLtMatmulThunk` | Matmul with cuBLAS-LT | `GemmThunkProto` (Shared) |
| `ConvolutionThunk` | Convolution operations (cuDNN) | `CudnnThunkProto` |
| `AllReduceStartThunk` | All-reduce collective | `AllReduceStartThunkProto` |
| `SequentialThunk` | Executes thunks in sequence | `ThunkSequenceProto` |
| `ConditionalThunk` | Conditional execution | `ConditionalThunkProto` |
| `WhileThunk` | Loop execution | `WhileThunkProto` |
| `CommandBufferThunk` | Command buffer execution | N/A (Runtime generated) |
| `HostExecuteStartThunk` | Host offloading execution | `HostExecuteStartThunkProto` |
| `DynamicSliceThunk` | Dynamic slice fusion | `DynamicSliceThunkProto` |

**Sources:** [xla/backends/gpu/runtime/thunk.proto:66-221](), [xla/backends/gpu/runtime/kernel_thunk.h](), [xla/backends/gpu/runtime/gemm_thunk.h](), [xla/backends/gpu/runtime/while_thunk.h]()

### Thunk Execution Model

```mermaid
sequenceDiagram
    participant Client
    participant Thunk
    participant Stream as "se::Stream"
    participant GPU
    
    Client->>Thunk: Initialize(params)
    Note over Thunk: Load kernels, allocate resources
    
    Client->>Thunk: Prepare(params)
    Note over Thunk: Optional pre-execution setup
    
    Client->>Thunk: ExecuteOnStream(params)
    Thunk->>Stream: Launch kernel / enqueue work
    Stream->>GPU: Execute operation
    GPU-->>Stream: Complete
    Stream-->>Thunk: Return status
    Thunk-->>Client: Return status
```

**Sources:** [xla/backends/gpu/runtime/thunk.h:184-210]()

---

## Thunk Emission

### Role in Compilation

GPU compilation results in a `ThunkSequence`. The `GpuCompiler` invokes backend-specific passes and logic to generate these thunks from the HLO IR.

```mermaid
graph LR
    HloModule["HloModule"]
    GpuCompiler["GpuCompiler"]
    NVPTXCompiler["NVPTXCompiler"]
    AMDGPUCompiler["AMDGPUCompiler"]
    ThunkSequence["ThunkSequence"]
    Executable["GpuExecutable"]
    
    HloModule --> GpuCompiler
    GpuCompiler --> NVPTXCompiler
    GpuCompiler --> AMDGPUCompiler
    NVPTXCompiler --> ThunkSequence
    AMDGPUCompiler --> ThunkSequence
    ThunkSequence --> Executable
```

**Sources:** [xla/service/gpu/gpu_compiler.h:71-112](), [xla/service/gpu/nvptx_compiler.cc:168-183]()

### GpuExecutable

The `GpuExecutable` holds the generated `ThunkSequence` and handles the runtime setup, including buffer allocations and kernel module loading.

```cpp
// From xla/service/gpu/gpu_executable.h
class GpuExecutable : public Executable {
  absl::StatusOr<ExecutionOutput> ExecuteAsyncOnStream(
      const ServiceExecutableRunOptions* run_options,
      std::vector<ExecutionInput> arguments,
      HloExecutionProfile* execution_profile) override;

  const ThunkSequence& thunks() const;
};
```

**Sources:** [xla/service/gpu/gpu_executable.h:69-120](), [xla/service/gpu/gpu_executable.cc:150-175]()

---

## Command Buffer System

### Command Abstraction

**Commands** are the building blocks of command buffers. Unlike thunks (which are higher-level runtime operations), commands represent individual GPU operations that can be recorded into a hardware command buffer (CUDA graph).

```mermaid
graph TB
    Command["Command<br/>(Abstract Base)"]
    
    Command --> Record["Record()<br/>Add to command buffer"]
    Command --> BufferUses["buffer_uses()<br/>Memory dependencies"]
    
    LaunchCmd["LaunchCmd<br/>Kernel launch"]
    MemcpyCmd["MemcpyDeviceToDeviceCmd<br/>D2D copy"]
    MemzeroCmd["MemzeroCmd<br/>Zero memory"]
    GemmCmd["GemmCmd<br/>Matrix multiply"]
    WhileCmd["WhileCmd<br/>Loop"]
    CaseCmd["CaseCmd<br/>Conditional"]
    CollectiveCmd["CollectiveCmd<br/>Collective ops"]
    
    Command -.inherits.-> LaunchCmd
    Command -.inherits.-> MemcpyCmd
    Command -.inherits.-> MemzeroCmd
    Command -.inherits.-> GemmCmd
    Command -.inherits.-> WhileCmd
    Command -.inherits.-> CaseCmd
    Command -.inherits.-> CollectiveCmd
```

**Sources:** [xla/backends/gpu/runtime/command.h:54-106](), [xla/backends/gpu/runtime/command_buffer_cmd_emitter.cc:138-173]()

### CommandExecutor

The `CommandExecutor` manages a sequence of commands and handles their execution, including dependency tracking and barrier insertion for hardware `se::CommandBuffer`.

```mermaid
graph TB
    CommandExecutor["CommandExecutor"]
    
    CommandExecutor --> Commands["CommandSequence<br/>Ordered list of commands"]
    
    CommandExecutor --> RecordCreate["RecordCreate()<br/>First-time recording"]
    CommandExecutor --> RecordUpdate["RecordUpdate()<br/>Update existing buffer"]
    CommandExecutor --> Execute["Execute()<br/>Launch command buffer"]
```

**Sources:** [xla/backends/gpu/runtime/command_executor.h:38-75](), [xla/backends/gpu/runtime/command_executor.cc:37-128]()

### Command Buffer Thunks

`CommandBufferThunk` is a special thunk that wraps a `CommandExecutor`. It lazily records commands into a `se::CommandBuffer` on the first execution and reuses/updates it in subsequent runs.

```mermaid
graph LR
    CommandBufferThunk["CommandBufferThunk"]
    CommandExecutor["CommandExecutor"]
    SeCommandBuffer["se::CommandBuffer"]
    
    CommandBufferThunk --> CommandExecutor
    CommandExecutor --> SeCommandBuffer
```

**Sources:** [xla/backends/gpu/runtime/command_buffer_thunk.h:43-76](), [xla/backends/gpu/runtime/command_buffer_thunk.cc:140-192]()

---

## Execution Flow and Optimization

### Thunk to Command Conversion

The `command_buffer_cmd_emitter` is responsible for flattening a `ThunkSequence` into a `CommandSequence`. This includes handling nested structures like `WhileThunk` and `ConditionalThunk` by converting their internal thunk executors into nested command executors.

```cpp
// From xla/backends/gpu/runtime/command_buffer_cmd_emitter.cc
static absl::Status AppendCommands(ConversionContext& ctx,
                                   CommandSequence& cmd_sequence,
                                   const ThunkSequence& sequence,
                                   const ConvertToCommandsOptions& options) {
  for (const auto& thunk : sequence) {
    // Conversion logic for KernelThunk, GemmThunk, etc.
  }
}
```

**Sources:** [xla/backends/gpu/runtime/command_buffer_cmd_emitter.cc:87-125](), [xla/backends/gpu/runtime/command_buffer_cmd_emitter.cc:175-270]()

### Dependency Tracking and Barriers

`CommandExecutor` performs dataflow analysis on the `BufferUse` of each command to determine where synchronization barriers are required within the hardware command buffer.

| Conflict Type | Barrier Required? |
|---------------|-------------------|
| Read-After-Write (RAW) | Yes |
| Write-After-Read (WAR) | Yes |
| Write-After-Write (WAW) | Yes |
| Read-After-Read (RAR) | No |

**Sources:** [xla/backends/gpu/runtime/command_executor.cc:130-210](), [xla/runtime/buffer_use.h:32-60]()

### Performance Characteristics

Command buffers significantly reduce host-side overhead by batching multiple kernel launches and memory operations into a single GPU-executable graph. This is particularly beneficial for models with many small kernels or complex control flow.

| Aspect | Direct Thunk Execution | Command Buffer Execution |
|--------|------------------------|--------------------------|
| **Launch overhead** | High (per-thunk) | Low (per-graph) |
| **GPU Utilization** | Potential gaps | Minimized gaps |
| **Host CPU Usage** | High (scheduling) | Low (submission) |
| **Hardware Support** | Universal | CUDA Graphs / HIP Graphs |

**Sources:** [xla/backends/gpu/runtime/command_buffer_thunk.cc:20-54](), [xla/xla.proto:84-97]()

---

## Key Classes and Files

| Component | Key Files | Description |
|-----------|-----------|-------------|
| **Thunk Base** | `xla/backends/gpu/runtime/thunk.h` | Abstract base class for all runtime operations |
| **Thunk Proto** | `xla/backends/gpu/runtime/thunk.proto` | Serialization for AOT and command buffer conversion |
| **GpuExecutable** | `xla/service/gpu/gpu_executable.h` | Top-level GPU execution container |
| **Command Executor**| `xla/backends/gpu/runtime/command_executor.h` | Manages hardware command buffer recording |
| **Command Buffer Thunk**| `xla/backends/gpu/runtime/command_buffer_thunk.h` | Runtime thunk for graph execution |
| **Cmd Emitter** | `xla/backends/gpu/runtime/command_buffer_cmd_emitter.h` | Logic to lower thunks to commands |

**Sources:** All files listed in table.

---

# Page: GPU Collective Operations

# GPU Collective Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/backends/gpu/collectives/BUILD](xla/backends/gpu/collectives/BUILD)
- [xla/backends/gpu/collectives/gpu_clique.cc](xla/backends/gpu/collectives/gpu_clique.cc)
- [xla/backends/gpu/collectives/gpu_clique.h](xla/backends/gpu/collectives/gpu_clique.h)
- [xla/backends/gpu/collectives/gpu_clique_key.cc](xla/backends/gpu/collectives/gpu_clique_key.cc)
- [xla/backends/gpu/collectives/gpu_clique_key.h](xla/backends/gpu/collectives/gpu_clique_key.h)
- [xla/backends/gpu/collectives/gpu_clique_key_test.cc](xla/backends/gpu/collectives/gpu_clique_key_test.cc)
- [xla/backends/gpu/collectives/gpu_cliques.cc](xla/backends/gpu/collectives/gpu_cliques.cc)
- [xla/backends/gpu/collectives/gpu_cliques.h](xla/backends/gpu/collectives/gpu_cliques.h)
- [xla/backends/gpu/collectives/gpu_cliques_test.cc](xla/backends/gpu/collectives/gpu_cliques_test.cc)
- [xla/backends/gpu/collectives/gpu_collectives.h](xla/backends/gpu/collectives/gpu_collectives.h)
- [xla/backends/gpu/collectives/gpu_collectives_stub.h](xla/backends/gpu/collectives/gpu_collectives_stub.h)
- [xla/backends/gpu/collectives/gpu_collectives_test.cc](xla/backends/gpu/collectives/gpu_collectives_test.cc)
- [xla/backends/gpu/collectives/gpu_communicator.h](xla/backends/gpu/collectives/gpu_communicator.h)
- [xla/backends/gpu/collectives/loopback_collectives.cc](xla/backends/gpu/collectives/loopback_collectives.cc)
- [xla/backends/gpu/collectives/loopback_communicator.cc](xla/backends/gpu/collectives/loopback_communicator.cc)
- [xla/backends/gpu/collectives/nccl_collectives.cc](xla/backends/gpu/collectives/nccl_collectives.cc)
- [xla/backends/gpu/collectives/nccl_collectives.h](xla/backends/gpu/collectives/nccl_collectives.h)
- [xla/backends/gpu/collectives/nccl_communicator.cc](xla/backends/gpu/collectives/nccl_communicator.cc)
- [xla/backends/gpu/collectives/nccl_communicator.h](xla/backends/gpu/collectives/nccl_communicator.h)
- [xla/backends/gpu/collectives/nccl_errors.cc](xla/backends/gpu/collectives/nccl_errors.cc)
- [xla/backends/gpu/collectives/nccl_errors.h](xla/backends/gpu/collectives/nccl_errors.h)
- [xla/backends/gpu/collectives/nccl_symmetric_memory.cc](xla/backends/gpu/collectives/nccl_symmetric_memory.cc)
- [xla/backends/gpu/collectives/nccl_symmetric_memory.h](xla/backends/gpu/collectives/nccl_symmetric_memory.h)
- [xla/backends/gpu/collectives/nvshmem_collectives.cc](xla/backends/gpu/collectives/nvshmem_collectives.cc)
- [xla/backends/gpu/collectives/nvshmem_collectives.h](xla/backends/gpu/collectives/nvshmem_collectives.h)
- [xla/backends/gpu/collectives/nvshmem_collectives_test.cc](xla/backends/gpu/collectives/nvshmem_collectives_test.cc)
- [xla/backends/gpu/collectives/rccl_collectives.cc](xla/backends/gpu/collectives/rccl_collectives.cc)
- [xla/backends/gpu/collectives/rccl_collectives.h](xla/backends/gpu/collectives/rccl_collectives.h)
- [xla/backends/gpu/collectives/rccl_communicator.cc](xla/backends/gpu/collectives/rccl_communicator.cc)
- [xla/backends/gpu/collectives/rccl_communicator.h](xla/backends/gpu/collectives/rccl_communicator.h)
- [xla/backends/gpu/runtime/all_gather_thunk.cc](xla/backends/gpu/runtime/all_gather_thunk.cc)
- [xla/backends/gpu/runtime/all_gather_thunk.h](xla/backends/gpu/runtime/all_gather_thunk.h)
- [xla/backends/gpu/runtime/all_reduce.cc](xla/backends/gpu/runtime/all_reduce.cc)
- [xla/backends/gpu/runtime/all_reduce.h](xla/backends/gpu/runtime/all_reduce.h)
- [xla/backends/gpu/runtime/all_reduce_test.cc](xla/backends/gpu/runtime/all_reduce_test.cc)
- [xla/backends/gpu/runtime/all_reduce_thunk.cc](xla/backends/gpu/runtime/all_reduce_thunk.cc)
- [xla/backends/gpu/runtime/all_reduce_thunk.h](xla/backends/gpu/runtime/all_reduce_thunk.h)
- [xla/backends/gpu/runtime/all_reduce_thunk_test.cc](xla/backends/gpu/runtime/all_reduce_thunk_test.cc)
- [xla/backends/gpu/runtime/all_to_all_thunk.cc](xla/backends/gpu/runtime/all_to_all_thunk.cc)
- [xla/backends/gpu/runtime/all_to_all_thunk.h](xla/backends/gpu/runtime/all_to_all_thunk.h)
- [xla/backends/gpu/runtime/collective_broadcast_thunk_test.cc](xla/backends/gpu/runtime/collective_broadcast_thunk_test.cc)
- [xla/backends/gpu/runtime/collective_cliques.cc](xla/backends/gpu/runtime/collective_cliques.cc)
- [xla/backends/gpu/runtime/collective_cliques.h](xla/backends/gpu/runtime/collective_cliques.h)
- [xla/backends/gpu/runtime/collective_execution.cc](xla/backends/gpu/runtime/collective_execution.cc)
- [xla/backends/gpu/runtime/collective_execution.h](xla/backends/gpu/runtime/collective_execution.h)
- [xla/backends/gpu/runtime/collective_kernel_thunk.cc](xla/backends/gpu/runtime/collective_kernel_thunk.cc)
- [xla/backends/gpu/runtime/collective_kernel_thunk.h](xla/backends/gpu/runtime/collective_kernel_thunk.h)
- [xla/backends/gpu/runtime/collective_kernel_thunk_test.cc](xla/backends/gpu/runtime/collective_kernel_thunk_test.cc)
- [xla/backends/gpu/runtime/collective_permute_thunk.cc](xla/backends/gpu/runtime/collective_permute_thunk.cc)
- [xla/backends/gpu/runtime/collective_permute_thunk.h](xla/backends/gpu/runtime/collective_permute_thunk.h)
- [xla/backends/gpu/runtime/collective_permute_thunk_test.cc](xla/backends/gpu/runtime/collective_permute_thunk_test.cc)
- [xla/backends/gpu/runtime/collective_thunk.cc](xla/backends/gpu/runtime/collective_thunk.cc)
- [xla/backends/gpu/runtime/collective_thunk.h](xla/backends/gpu/runtime/collective_thunk.h)
- [xla/backends/gpu/runtime/execution_stream_id.h](xla/backends/gpu/runtime/execution_stream_id.h)
- [xla/backends/gpu/runtime/ragged_all_to_all_thunk.cc](xla/backends/gpu/runtime/ragged_all_to_all_thunk.cc)
- [xla/backends/gpu/runtime/ragged_all_to_all_thunk.h](xla/backends/gpu/runtime/ragged_all_to_all_thunk.h)
- [xla/backends/gpu/runtime/ragged_all_to_all_thunk_test.cc](xla/backends/gpu/runtime/ragged_all_to_all_thunk_test.cc)
- [xla/backends/gpu/runtime/recv_thunk.cc](xla/backends/gpu/runtime/recv_thunk.cc)
- [xla/backends/gpu/runtime/recv_thunk.h](xla/backends/gpu/runtime/recv_thunk.h)
- [xla/backends/gpu/runtime/runtime_intrinsics.cc](xla/backends/gpu/runtime/runtime_intrinsics.cc)
- [xla/backends/gpu/runtime/runtime_intrinsics.h](xla/backends/gpu/runtime/runtime_intrinsics.h)
- [xla/backends/gpu/runtime/runtime_intrinsics_test.cc](xla/backends/gpu/runtime/runtime_intrinsics_test.cc)
- [xla/backends/gpu/runtime/send_recv_thunk_test.cc](xla/backends/gpu/runtime/send_recv_thunk_test.cc)
- [xla/backends/gpu/runtime/send_thunk.cc](xla/backends/gpu/runtime/send_thunk.cc)
- [xla/backends/gpu/runtime/send_thunk.h](xla/backends/gpu/runtime/send_thunk.h)
- [xla/backends/gpu/tests/ragged_all_to_all_e2e_test.cc](xla/backends/gpu/tests/ragged_all_to_all_e2e_test.cc)
- [xla/core/collectives/BUILD](xla/core/collectives/BUILD)
- [xla/core/collectives/communicator.h](xla/core/collectives/communicator.h)
- [xla/core/collectives/symmetric_memory.h](xla/core/collectives/symmetric_memory.h)
- [xla/hlo/transforms/simplifiers/all_gather_permuted_ds_simplifier.cc](xla/hlo/transforms/simplifiers/all_gather_permuted_ds_simplifier.cc)
- [xla/hlo/transforms/simplifiers/all_gather_permuted_ds_simplifier.h](xla/hlo/transforms/simplifiers/all_gather_permuted_ds_simplifier.h)
- [xla/hlo/transforms/simplifiers/all_gather_permuted_ds_simplifier_test.cc](xla/hlo/transforms/simplifiers/all_gather_permuted_ds_simplifier_test.cc)
- [xla/hlo/transforms/simplifiers/constant_deferring.cc](xla/hlo/transforms/simplifiers/constant_deferring.cc)
- [xla/service/all_gather_simplifier.cc](xla/service/all_gather_simplifier.cc)
- [xla/service/all_gather_simplifier.h](xla/service/all_gather_simplifier.h)
- [xla/service/all_gather_simplifier_test.cc](xla/service/all_gather_simplifier_test.cc)
- [xla/service/collective_opt_utils.cc](xla/service/collective_opt_utils.cc)
- [xla/service/collective_opt_utils.h](xla/service/collective_opt_utils.h)
- [xla/service/collective_opt_utils_test.cc](xla/service/collective_opt_utils_test.cc)
- [xla/service/collective_pipeliner.cc](xla/service/collective_pipeliner.cc)
- [xla/service/collective_pipeliner.h](xla/service/collective_pipeliner.h)
- [xla/service/collective_pipeliner_test.cc](xla/service/collective_pipeliner_test.cc)
- [xla/service/collective_pipeliner_utils.h](xla/service/collective_pipeliner_utils.h)
- [xla/service/gpu/cudnn_support_utils_test.cc](xla/service/gpu/cudnn_support_utils_test.cc)
- [xla/service/gpu/execution_stream_assignment.cc](xla/service/gpu/execution_stream_assignment.cc)
- [xla/service/gpu/execution_stream_assignment.h](xla/service/gpu/execution_stream_assignment.h)
- [xla/service/gpu/execution_stream_assignment_test.cc](xla/service/gpu/execution_stream_assignment_test.cc)
- [xla/service/value_range.cc](xla/service/value_range.cc)
- [xla/service/value_range_test.cc](xla/service/value_range_test.cc)
- [xla/service/while_loop_concat_code_motion.cc](xla/service/while_loop_concat_code_motion.cc)
- [xla/service/while_loop_concat_code_motion.h](xla/service/while_loop_concat_code_motion.h)
- [xla/service/while_loop_concat_code_motion_test.cc](xla/service/while_loop_concat_code_motion_test.cc)
- [xla/service/while_loop_constant_sinking.cc](xla/service/while_loop_constant_sinking.cc)
- [xla/service/while_loop_constant_sinking.h](xla/service/while_loop_constant_sinking.h)
- [xla/service/while_loop_constant_sinking_test.cc](xla/service/while_loop_constant_sinking_test.cc)
- [xla/service/while_loop_expensive_invariant_code_motion.cc](xla/service/while_loop_expensive_invariant_code_motion.cc)
- [xla/service/while_loop_expensive_invariant_code_motion_test.cc](xla/service/while_loop_expensive_invariant_code_motion_test.cc)
- [xla/service/while_loop_fusible_sinking.cc](xla/service/while_loop_fusible_sinking.cc)
- [xla/service/while_loop_fusible_sinking.h](xla/service/while_loop_fusible_sinking.h)
- [xla/service/while_loop_fusible_sinking_test.cc](xla/service/while_loop_fusible_sinking_test.cc)
- [xla/service/while_loop_invariant_code_motion.cc](xla/service/while_loop_invariant_code_motion.cc)
- [xla/service/while_loop_invariant_code_motion_test.cc](xla/service/while_loop_invariant_code_motion_test.cc)
- [xla/service/while_util.cc](xla/service/while_util.cc)
- [xla/service/while_util.h](xla/service/while_util.h)
- [xla/service/while_util_test.cc](xla/service/while_util_test.cc)
- [xla/stream_executor/cuda/all_reduce_kernel_cuda.cc](xla/stream_executor/cuda/all_reduce_kernel_cuda.cc)
- [xla/stream_executor/cuda/collective_signal_cuda.cu.h](xla/stream_executor/cuda/collective_signal_cuda.cu.h)
- [xla/stream_executor/cuda/nvshmem.cc](xla/stream_executor/cuda/nvshmem.cc)
- [xla/stream_executor/cuda/nvshmem.h](xla/stream_executor/cuda/nvshmem.h)
- [xla/stream_executor/gpu/all_reduce_kernel.h](xla/stream_executor/gpu/all_reduce_kernel.h)
- [xla/stream_executor/gpu/all_reduce_kernel_lib.cu.h](xla/stream_executor/gpu/all_reduce_kernel_lib.cu.h)
- [xla/stream_executor/gpu/collective_kernel_metadata.h](xla/stream_executor/gpu/collective_kernel_metadata.h)
- [xla/stream_executor/gpu/collective_signal.cu.h](xla/stream_executor/gpu/collective_signal.cu.h)
- [xla/stream_executor/rocm/all_reduce_kernel_rocm.cc](xla/stream_executor/rocm/all_reduce_kernel_rocm.cc)
- [xla/stream_executor/rocm/collective_signal_rocm.cu.h](xla/stream_executor/rocm/collective_signal_rocm.cu.h)

</details>



This page documents the GPU runtime implementation of collective operations in XLA, focusing on the thunk architecture, async execution patterns, and integration with communication libraries like NCCL, RCCL, and NVSHMEM. Collective operations enable multi-GPU communication for distributed training and inference workloads.

## Overview

GPU collective operations are implemented as specialized thunks that execute multi-device communication operations. The runtime supports synchronous execution, asynchronous execution, and direct kernel-based collectives for fast inter-GPU communication.

Key runtime components:

1.  **Collective Thunks**: `CollectiveThunk` base class and operation-specific implementations (e.g., `AllReduceThunk`, `RaggedAllToAllThunk`).
2.  **Communicator Integration**: Abstractions for NCCL/RCCL through `NcclCommunicator` and `GpuClique`.
3.  **Fast Interconnects**: Support for **NVSHMEM** and specialized **Collective Kernels** for low-latency communication over technologies like NVLink/MNNVL.
4.  **Symmetric Memory**: Support for zero-copy communication using symmetric memory address spaces.

### Collective Thunk Hierarchy

```mermaid
graph TD
    Thunk["Thunk"] --> CollectiveThunk["CollectiveThunk"]
    
    CollectiveThunk --> AllReduceThunk["AllReduceThunk"]
    CollectiveThunk --> AllGatherThunk["AllGatherThunk"]
    CollectiveThunk --> AllToAllThunk["AllToAllThunk"]
    CollectiveThunk --> RaggedAllToAllThunk["RaggedAllToAllThunk"]
    CollectiveThunk --> CollectivePermuteThunk["CollectivePermuteThunk"]
    CollectiveThunk --> CollectiveKernelThunk["CollectiveKernelThunk"]
    
    CollectiveThunk --> SendThunk["SendThunk"]
    CollectiveThunk --> RecvThunk["RecvThunk"]
```

Sources: [xla/backends/gpu/runtime/collective_thunk.h:99-118](), [xla/backends/gpu/runtime/ragged_all_to_all_thunk.h:146-152](), [xla/backends/gpu/runtime/collective_kernel_thunk.h:35-40]()

## Architecture and Core Entities

### CollectiveThunk Base Class
`CollectiveThunk` provides the base implementation for all collective operations. It manages the lifecycle of the communication, including first-call rendezvous to avoid NCCL bootstrap races [xla/backends/gpu/runtime/collective_thunk.h:97-98]().

```mermaid
classDiagram
    class CollectiveThunk {
        <<Command>>
        -std::vector~Buffer~ buffers_
        -CommunicationId communication_id_
        -CollectivesMode collectives_mode_
        +Prepare(PrepareParams) absl::Status
        +Initialize(InitializeParams) absl::Status
        +ExecuteOnStream(ExecuteParams) absl::Status
        +GetCliqueKey(ExecuteParams) GpuCliqueKey
    }
    class CollectiveConfig {
        +vector~PrimitiveType~ operand_element_type
        +vector~ReplicaGroup~ replica_groups
        +CollectiveOpGroupMode group_mode
        +bool use_symmetric_buffer
        +IsDegenerate() bool
    }
    CollectiveThunk --> CollectiveConfig
```

Sources: [xla/backends/gpu/runtime/collective_thunk.h:56-68](), [xla/backends/gpu/runtime/collective_thunk.h:99-152]()

### Clique and Communicator Management
Collectives are organized into **Cliques**—groups of GPUs that communicate with each other. A `GpuClique` holds `Communicator` objects (e.g., `NcclCommunicator`) for each participating device [xla/backends/gpu/collectives/gpu_clique.h:38-45]().

*   **`GpuCliqueKey`**: Uniquely identifies a clique based on device IDs and a communication ID [xla/backends/gpu/collectives/gpu_clique_key.h:39-45]().
*   **`NcclIdStore`**: Generates and distributes NCCL unique IDs across processes using a `KeyValueStore` [xla/backends/gpu/collectives/nccl_collectives.cc:79-86]().
*   **`NcclCommunicator`**: Wraps `ncclComm_t` and provides an XLA-standard interface for collective operations [xla/backends/gpu/collectives/nccl_communicator.h:43-50]().

Sources: [xla/backends/gpu/collectives/gpu_cliques.cc:112-129](), [xla/backends/gpu/collectives/nccl_collectives.cc:154-164]()

## Specialized Collective Operations

### Ragged All-to-All
`RaggedAllToAllThunk` implements communication where the amount of data sent/received varies between ranks. It supports a "one-shot" kernel mode for high-performance communication over fast interconnects [xla/backends/gpu/runtime/ragged_all_to_all_thunk.h:55-80]().

*   **One-shot Kernel**: Uses a `MultiGpuBarrier` to synchronize ranks and performs direct memory copies (or symmetric memory zero-copy) without multiple NCCL calls [xla/backends/gpu/runtime/ragged_all_to_all_thunk.cc:141-155]().
*   **Metadata Loading**: Ragged offsets and sizes are loaded from device memory before the communication starts [xla/backends/gpu/runtime/ragged_all_to_all_thunk.cc:184-187]().

Sources: [xla/backends/gpu/runtime/ragged_all_to_all_thunk.cc:130-176](), [xla/backends/gpu/runtime/ragged_all_to_all_thunk.h:146-184]()

### Collective Kernel Thunk
`CollectiveKernelThunk` bypasses standard NCCL/RCCL libraries for specific operations like `AllReduce` by using custom CUDA/ROCm kernels [xla/backends/gpu/runtime/collective_kernel_thunk.h:35-45]().

*   **Multi-Memory (Multimem)**: Supports direct device-to-device communication using peer-to-peer memory access [xla/backends/gpu/runtime/collective_kernel_thunk.cc:155-163]().
*   **Implementation**: It checks support via `IsAllReduceKernelSupported` and prepares peer access between local devices [xla/backends/gpu/runtime/collective_kernel_thunk.cc:158-178]().

Sources: [xla/backends/gpu/runtime/collective_kernel_thunk.cc:155-179](), [xla/stream_executor/gpu/collective_kernel_metadata.h:25-45]()

### Send/Recv Operations
Point-to-point communication is implemented via `SendThunk` and `RecvThunk`.
*   **`SendThunk`**: Initiates a data transfer to a target device [xla/backends/gpu/runtime/send_thunk.h:31-35]().
*   **`RecvThunk`**: Receives data from a source device [xla/backends/gpu/runtime/recv_thunk.cc:32-45]().
*   These operations utilize NCCL point-to-point APIs (`ncclSend`, `ncclRecv`) or P2P memcpy when available.

Sources: [xla/backends/gpu/runtime/send_thunk.cc:31-40](), [xla/backends/gpu/runtime/recv_thunk.cc:32-45]()

## Advanced Features

### NVSHMEM Support
XLA integrates with NVSHMEM for low-latency collectives. NVSHMEM provides a symmetric address space where GPUs can directly access each other's memory using RDMA.
*   The `gpu_collectives_plugin` registers `nvshmem_collectives` if supported [xla/backends/gpu/collectives/BUILD:52-53]().

### Symmetric Memory
Collectives can operate in different memory modes [xla/backends/gpu/runtime/collective_thunk.h:114-118]():
1.  **Private Memory**: Standard device memory buffers.
2.  **Symmetric Memory**: Buffers allocated in a symmetric address space across all devices in a clique, enabling zero-copy `AllReduce` and `AllToAll` [xla/backends/gpu/runtime/collective_thunk.h:149-151]().

Sources: [xla/backends/gpu/runtime/collective_thunk.cc:72](), [xla/backends/gpu/runtime/collective_thunk.h:64]()

### Collective Pipelining
The `CollectivePipeliner` pass optimizes collective operations by overlapping them with computation. It transforms loops to "pipeline" collectives, moving the communication start of iteration `i+1` into the computation of iteration `i` [xla/service/collective_pipeliner.cc:16-30]().

*   **Direction**: Supports forward and backward pipelining [xla/service/collective_pipeliner.h:58-62]().
*   **Transformation**: It clones instructions and updates control dependencies to ensure correct execution order [xla/service/collective_pipeliner.cc:94-114]().

Sources: [xla/service/collective_pipeliner.cc:118-134](), [xla/service/collective_pipeliner_test.cc:118-137]()

## Data Flow and Execution

```mermaid
sequenceDiagram
    participant Thunk as CollectiveThunk
    participant Clique as GpuClique
    participant Comm as NcclCommunicator
    participant Stream as se::Stream

    Thunk->>Thunk: GetCliqueKey(ExecuteParams)
    Thunk->>Clique: Acquire Clique (Rendezvous)
    Clique->>Comm: GetCommunicator(RankId)
    Thunk->>Comm: Execute(buffers, Stream)
    Comm->>Stream: ncclAllReduce / ncclSend / etc.
    Stream-->>Thunk: Async Completion
```

Sources: [xla/backends/gpu/runtime/collective_thunk.cc:188-329](), [xla/backends/gpu/collectives/nccl_communicator.cc:158-170]()

### Error Handling and Timeouts
The system monitors the health of communicators and cliques.
*   **Heartbeat**: `CheckClique` runs async health checks [xla/backends/gpu/collectives/gpu_cliques.cc:178-185]().
*   **Timeouts**: Configurable timeouts for clique acquisition and initialization prevent infinite hangs in distributed environments [xla/backends/gpu/collectives/gpu_cliques.cc:87-95]().

Sources: [xla/backends/gpu/collectives/gpu_cliques.cc:167-175](), [xla/backends/gpu/collectives/nccl_errors.h:25-35]()

---

# Page: GPU Autotuning

# GPU Autotuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/autotuning.proto](xla/autotuning.proto)
- [xla/backends/autotuner/BUILD](xla/backends/autotuner/BUILD)
- [xla/backends/autotuner/autotuner.cc](xla/backends/autotuner/autotuner.cc)
- [xla/backends/autotuner/autotuner.h](xla/backends/autotuner/autotuner.h)
- [xla/backends/autotuner/autotuner_cache_interface.h](xla/backends/autotuner/autotuner_cache_interface.h)
- [xla/backends/autotuner/autotuner_test.cc](xla/backends/autotuner/autotuner_test.cc)
- [xla/backends/autotuner/codegen_backend.h](xla/backends/autotuner/codegen_backend.h)
- [xla/backends/autotuner/profiler.h](xla/backends/autotuner/profiler.h)
- [xla/backends/cpu/autotuner/BUILD](xla/backends/cpu/autotuner/BUILD)
- [xla/backends/cpu/autotuner/cpu_codegen_backend.h](xla/backends/cpu/autotuner/cpu_codegen_backend.h)
- [xla/backends/cpu/autotuner/cpu_profiler.cc](xla/backends/cpu/autotuner/cpu_profiler.cc)
- [xla/backends/cpu/autotuner/cpu_profiler.h](xla/backends/cpu/autotuner/cpu_profiler.h)
- [xla/backends/cpu/autotuner/cpu_profiler_test.cc](xla/backends/cpu/autotuner/cpu_profiler_test.cc)
- [xla/backends/cpu/autotuner/llvm_kernel_autotuner.cc](xla/backends/cpu/autotuner/llvm_kernel_autotuner.cc)
- [xla/backends/cpu/autotuner/llvm_kernel_backend.cc](xla/backends/cpu/autotuner/llvm_kernel_backend.cc)
- [xla/backends/cpu/autotuner/llvm_kernel_backend_test.cc](xla/backends/cpu/autotuner/llvm_kernel_backend_test.cc)
- [xla/backends/gpu/autotuner/BUILD](xla/backends/gpu/autotuner/BUILD)
- [xla/backends/gpu/autotuner/autotuner_main.cc](xla/backends/gpu/autotuner/autotuner_main.cc)
- [xla/backends/gpu/autotuner/block_level_emitter.cc](xla/backends/gpu/autotuner/block_level_emitter.cc)
- [xla/backends/gpu/autotuner/block_level_emitter.h](xla/backends/gpu/autotuner/block_level_emitter.h)
- [xla/backends/gpu/autotuner/block_level_emitter_test.cc](xla/backends/gpu/autotuner/block_level_emitter_test.cc)
- [xla/backends/gpu/autotuner/cublaslt.cc](xla/backends/gpu/autotuner/cublaslt.cc)
- [xla/backends/gpu/autotuner/cublaslt.h](xla/backends/gpu/autotuner/cublaslt.h)
- [xla/backends/gpu/autotuner/cublaslt_test.cc](xla/backends/gpu/autotuner/cublaslt_test.cc)
- [xla/backends/gpu/autotuner/cudnn.cc](xla/backends/gpu/autotuner/cudnn.cc)
- [xla/backends/gpu/autotuner/cudnn.h](xla/backends/gpu/autotuner/cudnn.h)
- [xla/backends/gpu/autotuner/cudnn_test.cc](xla/backends/gpu/autotuner/cudnn_test.cc)
- [xla/backends/gpu/autotuner/factory.h](xla/backends/gpu/autotuner/factory.h)
- [xla/backends/gpu/autotuner/factory_cuda.cc](xla/backends/gpu/autotuner/factory_cuda.cc)
- [xla/backends/gpu/autotuner/factory_rocm.cc](xla/backends/gpu/autotuner/factory_rocm.cc)
- [xla/backends/gpu/autotuner/factory_test.cc](xla/backends/gpu/autotuner/factory_test.cc)
- [xla/backends/gpu/autotuner/fission_backend.cc](xla/backends/gpu/autotuner/fission_backend.cc)
- [xla/backends/gpu/autotuner/fission_backend.h](xla/backends/gpu/autotuner/fission_backend.h)
- [xla/backends/gpu/autotuner/fission_backend_test.cc](xla/backends/gpu/autotuner/fission_backend_test.cc)
- [xla/backends/gpu/autotuner/gpu_profiler.cc](xla/backends/gpu/autotuner/gpu_profiler.cc)
- [xla/backends/gpu/autotuner/gpu_profiler.h](xla/backends/gpu/autotuner/gpu_profiler.h)
- [xla/backends/gpu/autotuner/gpu_profiler_test.cc](xla/backends/gpu/autotuner/gpu_profiler_test.cc)
- [xla/backends/gpu/autotuner/hipblaslt.h](xla/backends/gpu/autotuner/hipblaslt.h)
- [xla/backends/gpu/autotuner/legacy_cache.cc](xla/backends/gpu/autotuner/legacy_cache.cc)
- [xla/backends/gpu/autotuner/legacy_cache.h](xla/backends/gpu/autotuner/legacy_cache.h)
- [xla/backends/gpu/autotuner/legacy_cache_test.cc](xla/backends/gpu/autotuner/legacy_cache_test.cc)
- [xla/backends/gpu/autotuner/miopen.cc](xla/backends/gpu/autotuner/miopen.cc)
- [xla/backends/gpu/autotuner/miopen.h](xla/backends/gpu/autotuner/miopen.h)
- [xla/backends/gpu/autotuner/miopen_test.cc](xla/backends/gpu/autotuner/miopen_test.cc)
- [xla/backends/gpu/autotuner/native_emitter.h](xla/backends/gpu/autotuner/native_emitter.h)
- [xla/backends/gpu/autotuner/triton.cc](xla/backends/gpu/autotuner/triton.cc)
- [xla/backends/gpu/autotuner/triton.h](xla/backends/gpu/autotuner/triton.h)
- [xla/backends/gpu/autotuner/triton/BUILD](xla/backends/gpu/autotuner/triton/BUILD)
- [xla/backends/gpu/autotuner/triton/cost_model_config_optimization.cc](xla/backends/gpu/autotuner/triton/cost_model_config_optimization.cc)
- [xla/backends/gpu/autotuner/triton/cost_model_config_optimization.h](xla/backends/gpu/autotuner/triton/cost_model_config_optimization.h)
- [xla/backends/gpu/autotuner/triton/cost_model_config_optimization_test.cc](xla/backends/gpu/autotuner/triton/cost_model_config_optimization_test.cc)
- [xla/backends/gpu/autotuner/triton/dot_search_space.cc](xla/backends/gpu/autotuner/triton/dot_search_space.cc)
- [xla/backends/gpu/autotuner/triton/dot_search_space.h](xla/backends/gpu/autotuner/triton/dot_search_space.h)
- [xla/backends/gpu/autotuner/triton/dot_search_space_test.cc](xla/backends/gpu/autotuner/triton/dot_search_space_test.cc)
- [xla/backends/gpu/autotuner/triton_test.cc](xla/backends/gpu/autotuner/triton_test.cc)
- [xla/backends/gpu/tests/gpu_spmd_e2e_compile_test.cc](xla/backends/gpu/tests/gpu_spmd_e2e_compile_test.cc)
- [xla/backends/gpu/transforms/convert_triton_gemm_config.h](xla/backends/gpu/transforms/convert_triton_gemm_config.h)
- [xla/codegen/tiling/BUILD](xla/codegen/tiling/BUILD)
- [xla/codegen/tiling/symbolic_tile_analysis.cc](xla/codegen/tiling/symbolic_tile_analysis.cc)
- [xla/codegen/tiling/symbolic_tile_analysis.h](xla/codegen/tiling/symbolic_tile_analysis.h)
- [xla/codegen/tiling/symbolic_tile_analysis_test.cc](xla/codegen/tiling/symbolic_tile_analysis_test.cc)
- [xla/codegen/tiling/tiled_hlo_schedule.cc](xla/codegen/tiling/tiled_hlo_schedule.cc)
- [xla/codegen/tiling/tiled_hlo_schedule.h](xla/codegen/tiling/tiled_hlo_schedule.h)
- [xla/codegen/tiling/tiled_hlo_schedule_test.cc](xla/codegen/tiling/tiled_hlo_schedule_test.cc)
- [xla/codegen/tiling/tiling_specification_test.cc](xla/codegen/tiling/tiling_specification_test.cc)
- [xla/hlo/ir/backend_config_test.cc](xla/hlo/ir/backend_config_test.cc)
- [xla/service/collective_utils.h](xla/service/collective_utils.h)
- [xla/service/gpu/autotuning/BUILD](xla/service/gpu/autotuning/BUILD)
- [xla/service/gpu/autotuning/autotuner_pass.cc](xla/service/gpu/autotuning/autotuner_pass.cc)
- [xla/service/gpu/autotuning/autotuner_pass.h](xla/service/gpu/autotuning/autotuner_pass.h)
- [xla/service/gpu/autotuning/autotuner_pass_test.cc](xla/service/gpu/autotuning/autotuner_pass_test.cc)
- [xla/service/gpu/backend_configs.proto](xla/service/gpu/backend_configs.proto)
- [xla/service/gpu/llvm_gpu_backend/amdgpu_bitcode_link_test.cc](xla/service/gpu/llvm_gpu_backend/amdgpu_bitcode_link_test.cc)
- [xla/service/gpu/llvm_gpu_backend/amdgpu_register_spilling_test.cc](xla/service/gpu/llvm_gpu_backend/amdgpu_register_spilling_test.cc)
- [xla/service/gpu/matmul_utils.cc](xla/service/gpu/matmul_utils.cc)
- [xla/service/gpu/matmul_utils.h](xla/service/gpu/matmul_utils.h)
- [xla/service/gpu/matmul_utils_test.cc](xla/service/gpu/matmul_utils_test.cc)
- [xla/service/gpu/model/BUILD](xla/service/gpu/model/BUILD)
- [xla/service/gpu/model/analytical_latency_estimator.cc](xla/service/gpu/model/analytical_latency_estimator.cc)
- [xla/service/gpu/model/block_level_parameters.h](xla/service/gpu/model/block_level_parameters.h)
- [xla/service/gpu/model/block_level_parameters_test.cc](xla/service/gpu/model/block_level_parameters_test.cc)
- [xla/service/gpu/model/coalescing_analysis.cc](xla/service/gpu/model/coalescing_analysis.cc)
- [xla/service/gpu/model/coalescing_analysis.h](xla/service/gpu/model/coalescing_analysis.h)
- [xla/service/gpu/model/coalescing_analysis_test.cc](xla/service/gpu/model/coalescing_analysis_test.cc)
- [xla/service/gpu/model/collective_interpolator.cc](xla/service/gpu/model/collective_interpolator.cc)
- [xla/service/gpu/model/collective_interpolator.h](xla/service/gpu/model/collective_interpolator.h)
- [xla/service/gpu/model/collective_interpolator_data.h](xla/service/gpu/model/collective_interpolator_data.h)
- [xla/service/gpu/model/collective_interpolator_test.cc](xla/service/gpu/model/collective_interpolator_test.cc)
- [xla/service/gpu/model/collective_ptable_stats_collection_test.cc](xla/service/gpu/model/collective_ptable_stats_collection_test.cc)
- [xla/service/gpu/model/fusion_analysis_cache.cc](xla/service/gpu/model/fusion_analysis_cache.cc)
- [xla/service/gpu/model/fusion_analysis_cache_test.cc](xla/service/gpu/model/fusion_analysis_cache_test.cc)
- [xla/service/gpu/model/gpu_cost_model_stats_collection.cc](xla/service/gpu/model/gpu_cost_model_stats_collection.cc)
- [xla/service/gpu/model/gpu_cost_model_stats_collection.h](xla/service/gpu/model/gpu_cost_model_stats_collection.h)
- [xla/service/gpu/model/gpu_cost_model_stats_collection_test.cc](xla/service/gpu/model/gpu_cost_model_stats_collection_test.cc)
- [xla/service/gpu/model/gpu_dot_fusion_cost_model.cc](xla/service/gpu/model/gpu_dot_fusion_cost_model.cc)
- [xla/service/gpu/model/gpu_dot_fusion_cost_model.h](xla/service/gpu/model/gpu_dot_fusion_cost_model.h)
- [xla/service/gpu/model/gpu_dot_fusion_cost_model_test.cc](xla/service/gpu/model/gpu_dot_fusion_cost_model_test.cc)
- [xla/service/gpu/model/gpu_hlo_cost_analysis.cc](xla/service/gpu/model/gpu_hlo_cost_analysis.cc)
- [xla/service/gpu/model/gpu_hlo_cost_analysis.h](xla/service/gpu/model/gpu_hlo_cost_analysis.h)
- [xla/service/gpu/model/gpu_hlo_cost_analysis_test.cc](xla/service/gpu/model/gpu_hlo_cost_analysis_test.cc)
- [xla/service/gpu/model/gpu_indexing_performance_model.cc](xla/service/gpu/model/gpu_indexing_performance_model.cc)
- [xla/service/gpu/model/gpu_indexing_performance_model.h](xla/service/gpu/model/gpu_indexing_performance_model.h)
- [xla/service/gpu/model/gpu_indexing_performance_model_test.cc](xla/service/gpu/model/gpu_indexing_performance_model_test.cc)
- [xla/service/gpu/model/gpu_performance_model.cc](xla/service/gpu/model/gpu_performance_model.cc)
- [xla/service/gpu/model/gpu_performance_model.h](xla/service/gpu/model/gpu_performance_model.h)
- [xla/service/gpu/model/gpu_performance_model_base.cc](xla/service/gpu/model/gpu_performance_model_base.cc)
- [xla/service/gpu/model/gpu_performance_model_base.h](xla/service/gpu/model/gpu_performance_model_base.h)
- [xla/service/gpu/model/gpu_performance_model_base_test.cc](xla/service/gpu/model/gpu_performance_model_base_test.cc)
- [xla/service/gpu/model/gpu_performance_model_test.cc](xla/service/gpu/model/gpu_performance_model_test.cc)
- [xla/service/gpu/model/matmul_interpolator_data.h](xla/service/gpu/model/matmul_interpolator_data.h)
- [xla/service/gpu/model/matmul_interpolator_test.cc](xla/service/gpu/model/matmul_interpolator_test.cc)
- [xla/service/gpu/model/matmul_ptable_stats_collection_test.cc](xla/service/gpu/model/matmul_ptable_stats_collection_test.cc)
- [xla/service/gpu/model/sol_gpu_cost_model.cc](xla/service/gpu/model/sol_gpu_cost_model.cc)
- [xla/service/gpu/model/sol_gpu_cost_model.h](xla/service/gpu/model/sol_gpu_cost_model.h)
- [xla/service/gpu/model/sol_gpu_cost_model_stats_collection_test.cc](xla/service/gpu/model/sol_gpu_cost_model_stats_collection_test.cc)
- [xla/service/gpu/model/sol_gpu_cost_model_test.cc](xla/service/gpu/model/sol_gpu_cost_model_test.cc)
- [xla/service/gpu/model/sol_latency_estimator.cc](xla/service/gpu/model/sol_latency_estimator.cc)
- [xla/service/gpu/model/sol_latency_estimator.h](xla/service/gpu/model/sol_latency_estimator.h)
- [xla/service/gpu/model/sol_latency_estimator_test.cc](xla/service/gpu/model/sol_latency_estimator_test.cc)
- [xla/service/gpu/model/triton_emitter_constraints.cc](xla/service/gpu/model/triton_emitter_constraints.cc)
- [xla/service/gpu/model/triton_emitter_constraints.h](xla/service/gpu/model/triton_emitter_constraints.h)
- [xla/service/gpu/model/triton_emitter_constraints_test.cc](xla/service/gpu/model/triton_emitter_constraints_test.cc)
- [xla/service/hlo_cost_analysis.cc](xla/service/hlo_cost_analysis.cc)
- [xla/service/hlo_cost_analysis.h](xla/service/hlo_cost_analysis.h)
- [xla/service/hlo_cost_analysis_test.cc](xla/service/hlo_cost_analysis_test.cc)

</details>



The GPU Autotuning system is a sophisticated framework designed to find the optimal execution parameters (e.g., tiling sizes, algorithm IDs, warp configurations) for GPU operations. It bridges the gap between high-level HLO instructions and low-level hardware performance by exploring a search space of configurations and measuring their actual execution time on device.

## Overview and Framework

The autotuning system is built around the `Autotuner` class and the `AutotunerPass`. The system is designed to be backend-agnostic, supporting multiple codegen engines such as Triton and cuBLAS-LT.

### Key Components

*   **Autotuner**: The central engine that orchestrates the collection of candidates, profiling, and applying the best configurations `[xla/backends/autotuner/autotuner.h:92-92]()`.
*   **AutotunerPass**: An HLO pass that integrates the autotuner into the standard XLA compilation pipeline `[xla/service/gpu/autotuning/autotuner_pass.h:29-29]()`.
*   **CodegenBackend**: An interface implemented by specific backends (e.g., `TritonBackend`, `CublasLtBackend`) to provide valid configurations and compile HLO instructions with those configurations `[xla/backends/autotuner/codegen_backend.h:43-43]()`.
*   **Profiler**: An abstraction for executing compiled executables on the GPU and measuring latency `[xla/backends/autotuner/profiler.h:48-48]()`.

### Data Flow Diagram: Autotuning Pipeline

This diagram shows how an HLO instruction moves from a generic operation to a tuned, optimized executable.

```mermaid
graph TD
    subgraph "HLO Transformation Space"
        HLO_Instr["HloInstruction"] --> Pass["AutotunerPass"]
        Pass --> Filter["ShouldAutotune Filter"]
    end

    subgraph "Search and Compilation Space"
        Filter -- "Yes" --> Backend["CodegenBackend (Triton/cuBLAS)"]
        Backend --> Configs["GetSupportedConfigs()"]
        Configs --> Compile["Compile(Config)"]
        Compile --> Execs["Executable Candidates"]
    end

    subgraph "Execution and Selection Space"
        Execs --> Profiler["GpuProfiler::Profile()"]
        Profiler --> Results["Latency/Scratch Results"]
        Results --> Selection["Select Best Config"]
        Selection --> Apply["ApplyConfig() to HLO"]
    end

    subgraph "Persistence"
        Selection --> Cache["AutotunerCache::Insert()"]
        Cache -.-> Persist[(".json / .pb Cache File")]
    end
```
Sources: `[xla/backends/autotuner/autotuner.cc:168-210]()`, `[xla/service/gpu/autotuning/autotuner_pass.cc:170-200]()`, `[xla/backends/gpu/autotuner/gpu_profiler.cc:16-30]()`.

## Backend Implementations

### Triton Backend
The Triton backend (`TritonBackend`) focuses on GEMM and ScaledDot fusions. It uses a `TritonDotFusionSearchSpace` to generate a variety of tiling and execution parameters `[xla/backends/gpu/autotuner/triton.cc:145-146]()`.
*   **Search Space**: Generates configurations covering block sizes (M, N, K), number of stages, and warps `[xla/backends/gpu/autotuner/triton.cc:158-159]()`.
*   **Warp Specialization**: On Blackwell and newer architectures, it can autotune warp specialization settings `[xla/backends/gpu/autotuner/triton.cc:147-151]()`.

### cuBLAS-LT Backend
The `CublasLtBackend` wraps NVIDIA's cuBLAS-LT library. Unlike Triton, which generates source code, this backend searches through library-provided algorithm IDs and tile IDs `[xla/backends/gpu/autotuner/cublaslt.cc:100-110]()`.

## Block-Level Parameter Search and Cost Models

To avoid exhaustive searching of every possible configuration (which is prohibitively expensive), XLA uses performance models and block-level analysis.

### Performance Modeling
The `GpuIndexingPerformanceModel` estimates the latency of a fusion based on tiling parameters without running on hardware `[xla/service/gpu/model/gpu_indexing_performance_model.h:38-38]()`.
*   **Register Spilling Heuristic**: It calculates if a specific tile size fits in the GPU's registers to prevent catastrophic performance drops from spilling `[xla/service/gpu/model/gpu_indexing_performance_model.cc:106-107]()`.
*   **Coalescing Analysis**: Evaluates how well memory accesses align with GPU cache lines for a given tiling `[xla/service/gpu/model/coalescing_analysis.h:32-32]()`.

### Symbolic Tile Analysis
The system uses `SymbolicTileAnalysis` to propagate tiling requirements through an HLO fusion graph `[xla/codegen/tiling/symbolic_tile_analysis.h:118-118]()`. This ensures that if an output is tiled, the corresponding input tiles are correctly sized and indexed `[xla/codegen/tiling/symbolic_tile_analysis.cc:158-160]()`.

Sources: `[xla/service/gpu/model/gpu_indexing_performance_model.cc:144-146]()`, `[xla/codegen/tiling/symbolic_tile_analysis.cc:99-136]()`.

## Profiling and Correctness

Profiling is handled by the `GpuProfiler`. It performs the following steps:
1.  **Buffer Allocation**: Uses `RedzoneBuffers` to allocate memory for inputs/outputs with "redzones" to detect out-of-bounds writes `[xla/service/gpu/autotuning/redzone_buffers.h:39-39]()`.
2.  **Execution**: Runs the `Executable` on a `se::Stream` multiple times to get an average timing `[xla/backends/gpu/autotuner/gpu_profiler.cc:69-82]()`.
3.  **Correctness Check**: If a reference output is available, it compares the autotuned result against the reference using `BufferComparator` `[xla/backends/gpu/autotuner/gpu_profiler.cc:36-36]()`.

### Handling Wrong Results
The `Autotuner` can group configurations into `OutputCluster` objects `[xla/backends/autotuner/autotuner.h:167-167]()`. If different configurations produce different results, XLA uses a "trusted member" logic (preferring backends known to be numerically stable) to filter out invalid configs `[xla/backends/autotuner/autotuner.cc:530-550]()`.

## Persisted Autotuning Caches

Autotuning is slow, so results are persisted to avoid re-tuning the same instructions in future compilations.

*   **AutotuneCacheKey**: A unique identifier for a tuning task, incorporating the HLO fingerprint, GPU model (compute capability), and compiler version `[xla/service/gpu/autotuning/autotune_cache_key.h:35-35]()`.
*   **AutotunerCache**: A singleton that manages the in-memory and on-disk storage of results `[xla/service/gpu/autotuning/autotuner_cache.h:43-43]()`.
*   **Serialization**: Results are stored as `AutotuneResults` protos, which can be dumped to text or binary files via `XLA_FLAGS=--xla_gpu_load_autotune_results_from=...` `[xla/service/gpu/autotuning/autotuner_cache.cc:250-260]()`.

### Code Entity Mapping: Persistence and Keys

```mermaid
classDiagram
    class AutotuneCacheKey {
        +string hlo_canonical_string
        +CudaComputeCapability compute_capability
        +bool operator==()
    }
    class AutotunerCache {
        -flat_hash_map cache_
        +Lookup(AutotuneCacheKey)
        +Insert(AutotuneCacheKey, AutotuneResult)
        +Load(FilePath)
    }
    class Autotuner {
        +Autotune(HloModule)
    }
    
    Autotuner ..> AutotunerCache : uses
    AutotunerCache "1" *-- "many" AutotuneCacheKey : indexed by
    AutotuneCacheKey ..> HloInstruction : fingerprints
```
Sources: `[xla/service/gpu/autotuning/autotune_cache_key.h:35-80]()`, `[xla/service/gpu/autotuning/autotuner_cache.h:43-100]()`, `[xla/backends/autotuner/autotuner.cc:79-86]()`.

## Distributed Autotuning

For large-scale models, XLA supports distributed autotuning using a `MultiProcessKeyValueStore` `[xla/backends/autotuner/autotuner.h:112-117]()`.
1.  **Sharding**: The HLO module is sharded; each host is responsible for tuning a subset of the unique instructions `[xla/backends/autotuner/autotuner.cc:126-127]()`.
2.  **Exchange**: Hosts push their results to the KV store.
3.  **Synchronization**: Once all shards are tuned, every host pulls the complete set of results, ensuring all instances of the model use the same optimal configurations `[xla/backends/autotuner/autotuner.cc:210-220]()`.

Sources: `[xla/backends/autotuner/autotuner.cc:115-128]()`, `[xla/backends/autotuner/autotuner.h:112-117]()`.

---

# Page: GPU MLIR Emitters

# GPU MLIR Emitters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/backends/cpu/codegen/emitters/cpu_scatter_emitter.cc](xla/backends/cpu/codegen/emitters/cpu_scatter_emitter.cc)
- [xla/backends/cpu/codegen/scatter_kernel_emitter_test.py](xla/backends/cpu/codegen/scatter_kernel_emitter_test.py)
- [xla/backends/gpu/codegen/emitters/BUILD](xla/backends/gpu/codegen/emitters/BUILD)
- [xla/backends/gpu/codegen/emitters/mlir_kernel_emitter_test.cc](xla/backends/gpu/codegen/emitters/mlir_kernel_emitter_test.cc)
- [xla/backends/gpu/codegen/emitters/reduction.cc](xla/backends/gpu/codegen/emitters/reduction.cc)
- [xla/backends/gpu/codegen/emitters/reduction.h](xla/backends/gpu/codegen/emitters/reduction.h)
- [xla/backends/gpu/codegen/emitters/reduction_base.cc](xla/backends/gpu/codegen/emitters/reduction_base.cc)
- [xla/backends/gpu/codegen/emitters/scatter.cc](xla/backends/gpu/codegen/emitters/scatter.cc)
- [xla/backends/gpu/codegen/emitters/scatter.h](xla/backends/gpu/codegen/emitters/scatter.h)
- [xla/backends/gpu/codegen/emitters/tests/reduce_row/reduction_groups.hlo](xla/backends/gpu/codegen/emitters/tests/reduce_row/reduction_groups.hlo)
- [xla/backends/gpu/codegen/emitters/tests/scatter/permuted_indices.hlo](xla/backends/gpu/codegen/emitters/tests/scatter/permuted_indices.hlo)
- [xla/backends/gpu/codegen/emitters/tests/scatter/permuted_sorted_indices.hlo](xla/backends/gpu/codegen/emitters/tests/scatter/permuted_sorted_indices.hlo)
- [xla/backends/gpu/codegen/emitters/tests/transpose/multiple_roots_mixed_rank.hlo](xla/backends/gpu/codegen/emitters/tests/transpose/multiple_roots_mixed_rank.hlo)
- [xla/backends/gpu/codegen/emitters/transpose.cc](xla/backends/gpu/codegen/emitters/transpose.cc)
- [xla/backends/gpu/codegen/emitters/transpose.h](xla/backends/gpu/codegen/emitters/transpose.h)
- [xla/backends/gpu/codegen/triton/dot_algorithms_test.cc](xla/backends/gpu/codegen/triton/dot_algorithms_test.cc)
- [xla/backends/gpu/codegen/triton/tests/BUILD](xla/backends/gpu/codegen/triton/tests/BUILD)
- [xla/backends/gpu/codegen/triton/tests/bitcast/bitcast_reshape_non_contiguous_collapse.hlo](xla/backends/gpu/codegen/triton/tests/bitcast/bitcast_reshape_non_contiguous_collapse.hlo)
- [xla/backends/gpu/codegen/triton/tests/bitcast/bitcast_reshape_non_contiguous_expand.hlo](xla/backends/gpu/codegen/triton/tests/bitcast/bitcast_reshape_non_contiguous_expand.hlo)
- [xla/backends/gpu/codegen/triton/tests/bitcast/bitcast_transpose_permutation_inversion.hlo](xla/backends/gpu/codegen/triton/tests/bitcast/bitcast_transpose_permutation_inversion.hlo)
- [xla/backends/gpu/codegen/triton/tests/dot/dot_broadcast_sequential_dim_mismatch.hlo](xla/backends/gpu/codegen/triton/tests/dot/dot_broadcast_sequential_dim_mismatch.hlo)
- [xla/backends/gpu/codegen/triton/tests/fusion_emitter_shared_dialect_test.cc](xla/backends/gpu/codegen/triton/tests/fusion_emitter_shared_dialect_test.cc)
- [xla/backends/gpu/codegen/triton/xtile_test_base.cc](xla/backends/gpu/codegen/triton/xtile_test_base.cc)
- [xla/backends/gpu/codegen/triton/xtile_test_base.h](xla/backends/gpu/codegen/triton/xtile_test_base.h)
- [xla/backends/gpu/transforms/dot_algorithm_rewriter.cc](xla/backends/gpu/transforms/dot_algorithm_rewriter.cc)
- [xla/backends/gpu/transforms/dot_algorithm_rewriter_test.cc](xla/backends/gpu/transforms/dot_algorithm_rewriter_test.cc)
- [xla/codegen/BUILD](xla/codegen/BUILD)
- [xla/codegen/emitters/BUILD](xla/codegen/emitters/BUILD)
- [xla/codegen/emitters/elemental_hlo_to_mlir.cc](xla/codegen/emitters/elemental_hlo_to_mlir.cc)
- [xla/codegen/emitters/kernel_api_builder_test.cc](xla/codegen/emitters/kernel_api_builder_test.cc)
- [xla/codegen/intrinsic/cpp/BUILD](xla/codegen/intrinsic/cpp/BUILD)
- [xla/codegen/intrinsic/cpp/cc_to_llvm_ir.bzl](xla/codegen/intrinsic/cpp/cc_to_llvm_ir.bzl)
- [xla/codegen/intrinsic/cpp/cpp_gen_intrinsics.cc](xla/codegen/intrinsic/cpp/cpp_gen_intrinsics.cc)
- [xla/codegen/intrinsic/cpp/cpp_gen_intrinsics.h](xla/codegen/intrinsic/cpp/cpp_gen_intrinsics.h)
- [xla/codegen/intrinsic/cpp/eigen_unary.cc](xla/codegen/intrinsic/cpp/eigen_unary.cc)
- [xla/codegen/intrinsic/cpp/eigen_unary.h](xla/codegen/intrinsic/cpp/eigen_unary.h)
- [xla/codegen/intrinsic/cpp/eigen_unary_test.cc](xla/codegen/intrinsic/cpp/eigen_unary_test.cc)
- [xla/codegen/intrinsic/cpp/intrinsic_declarations.h](xla/codegen/intrinsic/cpp/intrinsic_declarations.h)
- [xla/codegen/intrinsic_lib.cc](xla/codegen/intrinsic_lib.cc)
- [xla/codegen/intrinsic_lib.h](xla/codegen/intrinsic_lib.h)
- [xla/codegen/intrinsic_lib_test.cc](xla/codegen/intrinsic_lib_test.cc)
- [xla/codegen/xtile/codegen/BUILD](xla/codegen/xtile/codegen/BUILD)
- [xla/codegen/xtile/codegen/dot_algorithms.cc](xla/codegen/xtile/codegen/dot_algorithms.cc)
- [xla/codegen/xtile/codegen/dot_algorithms_test.cc](xla/codegen/xtile/codegen/dot_algorithms_test.cc)
- [xla/codegen/xtile/codegen/emitter_helpers.cc](xla/codegen/xtile/codegen/emitter_helpers.cc)
- [xla/codegen/xtile/codegen/emitter_helpers.h](xla/codegen/xtile/codegen/emitter_helpers.h)
- [xla/codegen/xtile/codegen/experimental_fusion_emitter.cc](xla/codegen/xtile/codegen/experimental_fusion_emitter.cc)
- [xla/codegen/xtile/codegen/experimental_fusion_emitter.h](xla/codegen/xtile/codegen/experimental_fusion_emitter.h)
- [xla/codegen/xtile/codegen/fusion_emitter.cc](xla/codegen/xtile/codegen/fusion_emitter.cc)
- [xla/service/scatter_simplifier.cc](xla/service/scatter_simplifier.cc)
- [xla/service/scatter_simplifier_test.cc](xla/service/scatter_simplifier_test.cc)

</details>



GPU MLIR Emitters represent the modern code generation framework in XLA for producing highly optimized GPU kernels. This framework leverages MLIR to bridge the gap between High-Level Optimizer (HLO) instructions and target-specific low-level representations like LLVM IR or Triton. It utilizes a "hero-based" approach where specific emitters are specialized for complex operations (transposes, reductions, scatters) while using a common infrastructure for elemental operations and fusion logic.

## Overview and Emitter Framework

The GPU MLIR emitter system is built around the `MlirKernelEmitter` class, which serves as the base for generating GPU kernels from HLO fusions using MLIR dialects [xla/backends/gpu/codegen/emitters/mlir_kernel_emitter.h:48-49](). The framework supports various specialized emitters that handle complex data movement and computation patterns.

### Key Emitter Types

| Emitter Class | Purpose | Source Reference |
| :--- | :--- | :--- |
| `TransposeFusion` | Handles fused operations ending in a transpose, using shared memory for optimization. | [xla/backends/gpu/codegen/emitters/transpose.h:27-28]() |
| `ReductionFusion` | Implements multi-dimensional reductions using shuffle instructions and shared memory. | [xla/backends/gpu/codegen/emitters/reduction.h:29-30]() |
| `ScatterFusion` | Generates kernels for scatter operations, handling index calculation and updates. | [xla/backends/gpu/codegen/emitters/scatter.h:26-27]() |
| `ConcatenateFusion` | Optimizes concatenation of tensors along specific dimensions. | [xla/backends/gpu/codegen/emitters/concatenate.h:34-35]() |

## Hero-Based Code Generation Flow

The generation process starts with an `HloFusionAnalysis`, which determines the "hero" instruction of a fusion (e.g., the reduction or transpose that dictates the kernel's parallel structure) [xla/backends/gpu/codegen/emitters/transpose.cc:149-150]().

### Data Flow Diagram: HLO to GPU Kernel

The following diagram illustrates how HLO instructions are transformed into GPU-executable code through the MLIR emitter pipeline.

**System Entity Mapping: HLO to GPU MLIR**
```mermaid
graph TD
    subgraph "Natural Language Space"
        HLO["HLO Fusion Instruction"]
        Analysis["Fusion Analysis"]
        Dialect["MLIR Dialects"]
        PTX["GPU Binary (PTX/CUBIN)"]
    end

    subgraph "Code Entity Space"
        HloFusion["HloFusionInstruction"]
        GpuAnalysis["HloFusionAnalysis"]
        MlirEmitter["MlirKernelEmitter"]
        XlaGpuDialect["xla_gpu Dialect"]
        ArithDialect["arith/scf Dialects"]
        LLVMIR["LLVM IR"]
    end

    HloFusion --> GpuAnalysis
    GpuAnalysis -- "Identifies Hero" --> MlirEmitter
    MlirEmitter -- "Lowering" --> XlaGpuDialect
    XlaGpuDialect -- "Transformation" --> ArithDialect
    ArithDialect -- "Translation" --> LLVMIR
    LLVMIR -- "NVVM/ROCDL" --> PTX

    style HloFusion fill:none,stroke-width:2px
    style MlirEmitter fill:none,stroke-width:2px
    style XlaGpuDialect fill:none,stroke-width:2px
```
Sources: [xla/backends/gpu/codegen/emitters/mlir_kernel_emitter.cc:47-49](), [xla/backends/gpu/codegen/emitters/transpose.cc:156-160]()

## Specialized Emitters

### Transpose Emitter
The `TransposeFusion` emitter optimizes transposes by utilizing shared memory to avoid non-coalesced global memory accesses. It divides the work into tiles (typically 32x32) [xla/backends/gpu/codegen/emitters/transpose.cc:99]().

*   **Implementation**: It uses `EmitWriteToShMemMlir` to load data into shared memory and `EmitReadFromShMemMlir` to read it out in transposed order [xla/backends/gpu/codegen/emitters/transpose.cc:167-173]().
*   **Conflict Avoidance**: It implements a `Swizzle` function to offset shared memory indices, preventing bank conflicts [xla/backends/gpu/codegen/emitters/transpose.cc:141-145]().

### Reduction Emitter
The reduction emitter handles complex `kReduce` HLO instructions. It utilizes GPU warp shuffles for intra-warp reductions and shared memory for inter-warp communication [xla/backends/gpu/codegen/emitters/reduction.cc:25-30](). It relies on `ReductionFusion` to coordinate the thread hierarchy and tiling strategy.

### Scatter Emitter
The `ScatterFusion` emitter handles updates to a tensor at specific indices. It manages the logic for calculating input/output offsets and applying the update computation (e.g., add, max) [xla/backends/gpu/codegen/emitters/scatter.cc:35-40]().

## Elemental HLO Lowering

For operations that do not require specialized data movement (like simple element-wise `add` or `multiply`), the framework uses the `elemental_hlo_to_mlir` library [xla/codegen/emitters/elemental_hlo_to_mlir.h:20-25]().

*   **Functionality**: It maps standard HLO opcodes to equivalent MLIR operations in the `arith`, `math`, and `complex` dialects [xla/codegen/emitters/elemental_hlo_to_mlir.cc:50-100]().
*   **Indexing**: It uses `ApplyIndexing` to map global thread IDs to multi-dimensional tensor indices [xla/backends/gpu/codegen/emitters/transpose.cc:83]().

## The XTile and XLA GPU MLIR Dialects

XLA introduces specific MLIR dialects to represent GPU-specific abstractions before lowering to LLVM.

*   **xla_gpu Dialect**: Contains operations for GPU-specific features like warp shuffles, shared memory allocation, and thread identification [xla/backends/gpu/codegen/emitters/ir/xla_gpu_ops.h:20-25]().
*   **XTile Dialect**: Used primarily in the Triton-based codegen path to represent tiled computations and scheduling [xla/codegen/xtile/ir/xtile_ops.h:20-25](). It includes ops like `xtile.MaskOp` for handling padded tiles [xla/codegen/xtile/codegen/fusion_emitter.cc:166]().

### Triton Fusion Emitter Flow

The `ExperimentalFusionEmitter` in the `xtile` namespace manages the generation of Triton IR from HLO [xla/codegen/xtile/codegen/experimental_fusion_emitter.cc:103-105]().

**Entity Mapping: Triton Codegen Path**
```mermaid
graph LR
    subgraph "HLO Space"
        HLO_COMP["HloComputation"]
        TILED_HLO["TiledHloInstruction"]
    end

    subgraph "Emitter Space"
        EC["EmitterContext"]
        FE["ExperimentalFusionEmitter"]
    end

    subgraph "MLIR Space"
        STABLEHLO["StableHLO Dialect"]
        XTILE["XTile Dialect"]
        TRITON["Triton Dialect"]
    end

    HLO_COMP --> TILED_HLO
    TILED_HLO --> EC
    EC --> FE
    FE --> STABLEHLO
    FE --> XTILE
    XTILE --> TRITON
```
Sources: [xla/codegen/xtile/codegen/experimental_fusion_emitter.cc:103-105](), [xla/codegen/xtile/codegen/emitter_helpers.h:65-71]()

## Key Classes and Functions

| Entity | Role | Location |
| :--- | :--- | :--- |
| `EmitterContext` | Holds state during MLIR emission, including the `ImplicitLocOpBuilder` and mappings from HLO to MLIR Values. | [xla/codegen/xtile/codegen/emitter_helpers.h:65-77]() |
| `TileInfo` | Encapsulates tiling parameters like offsets, strides, and padded sizes for Triton tiles. | [xla/codegen/xtile/codegen/emitter_helpers.h:135-140]() |
| `ApplyIndexing` | Helper function to apply `IndexingMap` transformations within an MLIR builder context. | [xla/codegen/xtile/codegen/emitter_helpers.cc:145-146]() |
| `EmitNestedFusion` | Flattens fusions that are nested within a primary Triton fusion. | [xla/codegen/xtile/codegen/emitter_helpers.cc:155-158]() |

Sources:
- [xla/backends/gpu/codegen/emitters/mlir_kernel_emitter.h:46-143]()
- [xla/backends/gpu/codegen/emitters/transpose.cc:15-180]()
- [xla/codegen/xtile/codegen/experimental_fusion_emitter.cc:103-184]()
- [xla/codegen/xtile/codegen/emitter_helpers.h:16-180]()
- [xla/codegen/xtile/codegen/fusion_emitter.cc:120-176]()

---

# Page: CPU Backend

# CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/backends/cpu/BUILD](xla/backends/cpu/BUILD)
- [xla/backends/cpu/buffer_allocation_info.h](xla/backends/cpu/buffer_allocation_info.h)
- [xla/backends/cpu/buffer_allocation_info_util.cc](xla/backends/cpu/buffer_allocation_info_util.cc)
- [xla/backends/cpu/codegen/BUILD](xla/backends/cpu/codegen/BUILD)
- [xla/backends/cpu/codegen/fusion_emitter.cc](xla/backends/cpu/codegen/fusion_emitter.cc)
- [xla/backends/cpu/codegen/fusion_emitter.h](xla/backends/cpu/codegen/fusion_emitter.h)
- [xla/backends/cpu/codegen/fusion_emitter_test.py](xla/backends/cpu/codegen/fusion_emitter_test.py)
- [xla/backends/cpu/codegen/tiled/BUILD](xla/backends/cpu/codegen/tiled/BUILD)
- [xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.cc](xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.cc)
- [xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.h](xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.h)
- [xla/backends/cpu/codegen/tools/BUILD](xla/backends/cpu/codegen/tools/BUILD)
- [xla/backends/cpu/codegen/tools/fusion_to_mlir.cc](xla/backends/cpu/codegen/tools/fusion_to_mlir.cc)
- [xla/backends/cpu/target_machine_options.cc](xla/backends/cpu/target_machine_options.cc)
- [xla/backends/cpu/target_machine_options.h](xla/backends/cpu/target_machine_options.h)
- [xla/backends/cpu/target_machine_options_test.cc](xla/backends/cpu/target_machine_options_test.cc)
- [xla/backends/cpu/testlib/kernel_runner_extension.cc](xla/backends/cpu/testlib/kernel_runner_extension.cc)
- [xla/backends/cpu/tests/BUILD](xla/backends/cpu/tests/BUILD)
- [xla/backends/cpu/tests/ynn_fusion_test.cc](xla/backends/cpu/tests/ynn_fusion_test.cc)
- [xla/backends/cpu/transforms/BUILD](xla/backends/cpu/transforms/BUILD)
- [xla/backends/cpu/transforms/library_matcher.h](xla/backends/cpu/transforms/library_matcher.h)
- [xla/backends/cpu/transforms/library_rewriter.cc](xla/backends/cpu/transforms/library_rewriter.cc)
- [xla/backends/cpu/transforms/library_rewriter.h](xla/backends/cpu/transforms/library_rewriter.h)
- [xla/backends/cpu/transforms/library_rewriter_test.cc](xla/backends/cpu/transforms/library_rewriter_test.cc)
- [xla/backends/cpu/transforms/ynn_matcher.h](xla/backends/cpu/transforms/ynn_matcher.h)
- [xla/backends/cpu/transforms/ynn_matcher_test.cc](xla/backends/cpu/transforms/ynn_matcher_test.cc)
- [xla/backends/cpu/ynn_emitter.cc](xla/backends/cpu/ynn_emitter.cc)
- [xla/backends/cpu/ynn_emitter.h](xla/backends/cpu/ynn_emitter.h)
- [xla/backends/cpu/ynn_support.cc](xla/backends/cpu/ynn_support.cc)
- [xla/backends/cpu/ynn_support.h](xla/backends/cpu/ynn_support.h)
- [xla/service/BUILD](xla/service/BUILD)
- [xla/service/cpu/BUILD](xla/service/cpu/BUILD)
- [xla/service/cpu/cpu_aot_compilation_result.cc](xla/service/cpu/cpu_aot_compilation_result.cc)
- [xla/service/cpu/cpu_aot_compilation_result.h](xla/service/cpu/cpu_aot_compilation_result.h)
- [xla/service/cpu/cpu_aot_loader.cc](xla/service/cpu/cpu_aot_loader.cc)
- [xla/service/cpu/cpu_aot_loader.h](xla/service/cpu/cpu_aot_loader.h)
- [xla/service/cpu/cpu_compiler.cc](xla/service/cpu/cpu_compiler.cc)
- [xla/service/cpu/cpu_executable.cc](xla/service/cpu/cpu_executable.cc)
- [xla/service/cpu/cpu_executable.h](xla/service/cpu/cpu_executable.h)
- [xla/service/cpu/executable.proto](xla/service/cpu/executable.proto)
- [xla/service/cpu/parallel_fusion_emitter.cc](xla/service/cpu/parallel_fusion_emitter.cc)
- [xla/service/cpu/parallel_fusion_emitter.h](xla/service/cpu/parallel_fusion_emitter.h)
- [xla/service/cpu/parallel_fusion_emitter_test.cc](xla/service/cpu/parallel_fusion_emitter_test.cc)
- [xla/service/cpu/thunk_emitter.cc](xla/service/cpu/thunk_emitter.cc)
- [xla/service/cpu/thunk_emitter.h](xla/service/cpu/thunk_emitter.h)

</details>



The CPU Backend provides XLA compilation and execution support for CPU devices. It transforms HLO computations into optimized CPU code through LLVM and MLIR-based compilation pipelines, and executes them via the PjRt runtime interface. This backend supports both Just-In-Time (JIT) and Ahead-Of-Time (AOT) compilation modes.

For details on specific components, see:
- [CPU Compiler](#4.1) — Detailed documentation of the `CpuCompiler` class, optimization passes, and LLVM IR generation.
- [CPU Runtime and Kernel Emission](#4.2) — Deep dive into `Thunk` execution, MLIR-based fusion kernels, and runtime memory management.

## Architecture Overview

The CPU backend consists of three main layers: the compilation layer (`CpuCompiler`), code generation (`IrEmitter2`, `ThunkEmitter`, `FusionCompiler`), and runtime execution (`PjRtCpuClient`, `CpuExecutable`).

Title: CPU Backend Architecture and Entity Mapping
```mermaid
graph TB
    subgraph "Client Layer"
        PjRtCpuClient["PjRtCpuClient"]
        CpuDevice["PjRtCpuDevice"]
    end
    
    subgraph "Compilation Layer [xla/service/cpu]"
        CpuCompiler["CpuCompiler<br/>extends LLVMCompiler"]
        HloPasses["CPU HLO Passes<br/>CpuLayoutAssignment<br/>CpuInstructionFusion"]
    end
    
    subgraph "Code Generation [xla/backends/cpu/codegen]"
        ThunkEmitter["ThunkEmitter"]
        IrEmitter2["IrEmitter2"]
        FusionCompiler["FusionCompiler"]
        ParallelFusionEmitter["ParallelFusionEmitter"]
    end
    
    subgraph "Runtime [xla/backends/cpu/runtime]"
        CpuExecutable["CpuExecutable"]
        ThunkExecutor["ThunkExecutor"]
        BufferAllocations["BufferAllocations"]
    end
    
    subgraph "Execution Backends"
        JitCompiler["JitCompiler<br/>LLVM OrcJIT"]
        FunctionLibrary["FunctionLibrary"]
        OneDNN["OneDNN"]
        YNNPACK["YNNPACK"]
    end
    
    PjRtCpuClient --> CpuCompiler
    CpuCompiler --> HloPasses
    HloPasses --> ThunkEmitter
    HloPasses --> IrEmitter2
    
    ThunkEmitter --> FusionCompiler
    ThunkEmitter --> ParallelFusionEmitter
    IrEmitter2 --> JitCompiler
    
    CpuCompiler --> CpuExecutable
    CpuExecutable --> ThunkExecutor
    
    ThunkExecutor --> JitCompiler
    ThunkExecutor --> FunctionLibrary
    ThunkExecutor --> OneDNN
    ThunkExecutor --> YNNPACK
```

**Sources:**
- [xla/service/cpu/cpu_compiler.h:16-130]()
- [xla/service/cpu/cpu_compiler.cc:574-750]()
- [xla/service/cpu/thunk_emitter.h:16-100]()
- [xla/service/cpu/cpu_executable.h:87-122]()

## Compilation Pipeline

The `CpuCompiler` manages the end-to-end compilation process. It applies CPU-specific optimizations such as `CpuLayoutAssignment` [xla/service/cpu/cpu_compiler.cc:139-139]() and `ParallelTaskAssignment` [xla/service/cpu/cpu_compiler.cc:149-149]().

The pipeline transforms an `HloModule` into a `CpuExecutable` by performing buffer assignment, emitting a sequence of `Thunk` objects via `ThunkEmitter` [xla/service/cpu/thunk_emitter.cc:164-180](), and generating LLVM IR for elemental operations using `IrEmitter2` [xla/service/cpu/ir_emitter2.h:1-50]().

For details, see [CPU Compiler](#4.1).

**Sources:**
- [xla/service/cpu/cpu_compiler.cc:574-900]()
- [xla/service/cpu/BUILD:123-205]()

## Code Generation and Fusion

The CPU backend uses a hybrid approach for code generation:
1.  **LLVM IR Generation:** Handled by `IrEmitter2` for general HLO instructions [xla/service/cpu/ir_emitter2.cc:1-100]().
2.  **MLIR-based Fusion:** `FusionCompiler` uses MLIR dialects (like `linalg` and `vector`) to generate highly optimized tiled and vectorized kernels [xla/backends/cpu/codegen/fusion_compiler.cc:188-210]().
3.  **Parallel Emission:** To speed up compilation, `ParallelFusionEmitter` can compile multiple fusion kernels concurrently [xla/service/cpu/parallel_fusion_emitter.h:1-50]().

Title: Fusion Compilation Flow
```mermaid
graph LR
    HloFusion["HloFusionInstruction"]
    
    subgraph "FusionCompiler [xla/backends/cpu/codegen]"
        MlirImport["Import to MLIR"]
        TilingPass["TiledFusionEmitter"]
        VectorPass["Vectorization"]
        LlvmLower["Lower to LLVM IR"]
    end
    
    subgraph "JitCompiler"
        OrcJit["LLVM OrcJIT"]
    end
    
    HloFusion --> MlirImport
    MlirImport --> TilingPass
    TilingPass --> VectorPass
    VectorPass --> LlvmLower
    LlvmLower --> OrcJit
    OrcJit --> Kernel["Executable Kernel"]
```

**Sources:**
- [xla/backends/cpu/codegen/fusion_compiler.h:188-205]()
- [xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.h:1-50]()
- [xla/service/cpu/thunk_emitter.cc:148-162]()

## Runtime and External Libraries

The CPU runtime executes a `ThunkSequence` using a `ThunkExecutor` [xla/service/cpu/cpu_executable.cc:103-105](). It manages memory through `BufferAllocations` [xla/service/cpu/cpu_executable.cc:43-43]().

### Library Integrations
XLA CPU integrates with optimized libraries for specific performance-critical operations:
*   **OneDNN:** Used for optimized convolutions and matrix multiplications when `XLA_ONEDNN` is enabled [xla/service/cpu/thunk_emitter.cc:120-128]().
*   **YNNPACK:** Integrated for mobile-optimized kernels, including unary/binary ops and fusions [xla/backends/cpu/ynn_support.cc:48-117](). `YnnFusionThunk` handles the execution of subgraphs offloaded to YNNPACK [xla/service/cpu/thunk_emitter.cc:73-76]().

For details, see [CPU Runtime and Kernel Emission](#4.2).

**Sources:**
- [xla/service/cpu/cpu_executable.cc:87-122]()
- [xla/backends/cpu/ynn_support.cc:119-206]()
- [xla/backends/cpu/ynn_emitter.cc:56-127]()

## AOT Compilation

CPU support for Ahead-Of-Time (AOT) compilation allows generating object files and metadata that can be loaded without the full XLA compiler stack. This is facilitated by `CpuAotCompilationResult` [xla/service/cpu/cpu_aot_compilation_result.h:109-118]() and `CpuAotLoader` [xla/service/cpu/cpu_aot_loader.h:1-50]().

AOT options include specifying the target triple, CPU features, and relocation models (e.g., Static, PIC, PIE) [xla/service/cpu/cpu_aot_compilation_result.h:58-77]().

**Sources:**
- [xla/service/cpu/cpu_aot_compilation_result.h:58-106]()
- [xla/service/cpu/cpu_aot_compilation_result.cc:1-100]()

---

# Page: CPU Compiler

# CPU Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/backends/cpu/benchmarks/onednn_matmul_benchmark_test.cc](xla/backends/cpu/benchmarks/onednn_matmul_benchmark_test.cc)
- [xla/backends/cpu/buffer_allocation_info.h](xla/backends/cpu/buffer_allocation_info.h)
- [xla/backends/cpu/buffer_allocation_info_util.cc](xla/backends/cpu/buffer_allocation_info_util.cc)
- [xla/backends/cpu/codegen/BUILD](xla/backends/cpu/codegen/BUILD)
- [xla/backends/cpu/codegen/fusion_emitter.cc](xla/backends/cpu/codegen/fusion_emitter.cc)
- [xla/backends/cpu/codegen/fusion_emitter.h](xla/backends/cpu/codegen/fusion_emitter.h)
- [xla/backends/cpu/codegen/fusion_emitter_test.py](xla/backends/cpu/codegen/fusion_emitter_test.py)
- [xla/backends/cpu/codegen/ir_compiler.cc](xla/backends/cpu/codegen/ir_compiler.cc)
- [xla/backends/cpu/codegen/ir_compiler.h](xla/backends/cpu/codegen/ir_compiler.h)
- [xla/backends/cpu/codegen/ir_compiler_test.cc](xla/backends/cpu/codegen/ir_compiler_test.cc)
- [xla/backends/cpu/codegen/target_machine_features.cc](xla/backends/cpu/codegen/target_machine_features.cc)
- [xla/backends/cpu/codegen/target_machine_features.h](xla/backends/cpu/codegen/target_machine_features.h)
- [xla/backends/cpu/codegen/target_machine_features_test.cc](xla/backends/cpu/codegen/target_machine_features_test.cc)
- [xla/backends/cpu/codegen/target_machine_test_base.h](xla/backends/cpu/codegen/target_machine_test_base.h)
- [xla/backends/cpu/codegen/tiled/BUILD](xla/backends/cpu/codegen/tiled/BUILD)
- [xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.cc](xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.cc)
- [xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.h](xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.h)
- [xla/backends/cpu/codegen/tools/BUILD](xla/backends/cpu/codegen/tools/BUILD)
- [xla/backends/cpu/codegen/tools/fusion_to_mlir.cc](xla/backends/cpu/codegen/tools/fusion_to_mlir.cc)
- [xla/backends/cpu/onednn_emitter.cc](xla/backends/cpu/onednn_emitter.cc)
- [xla/backends/cpu/onednn_emitter.h](xla/backends/cpu/onednn_emitter.h)
- [xla/backends/cpu/onednn_fusion.h](xla/backends/cpu/onednn_fusion.h)
- [xla/backends/cpu/onednn_support.cc](xla/backends/cpu/onednn_support.cc)
- [xla/backends/cpu/onednn_support.h](xla/backends/cpu/onednn_support.h)
- [xla/backends/cpu/runtime/dot_dims.h](xla/backends/cpu/runtime/dot_dims.h)
- [xla/backends/cpu/runtime/onednn/BUILD](xla/backends/cpu/runtime/onednn/BUILD)
- [xla/backends/cpu/runtime/onednn/onednn_fusion_thunk.cc](xla/backends/cpu/runtime/onednn/onednn_fusion_thunk.cc)
- [xla/backends/cpu/runtime/onednn/onednn_fusion_thunk.h](xla/backends/cpu/runtime/onednn/onednn_fusion_thunk.h)
- [xla/backends/cpu/runtime/onednn/onednn_op_thunk.cc](xla/backends/cpu/runtime/onednn/onednn_op_thunk.cc)
- [xla/backends/cpu/runtime/onednn/onednn_op_thunk.h](xla/backends/cpu/runtime/onednn/onednn_op_thunk.h)
- [xla/backends/cpu/runtime/onednn/onednn_op_thunk_test.cc](xla/backends/cpu/runtime/onednn/onednn_op_thunk_test.cc)
- [xla/backends/cpu/testlib/kernel_runner_extension.cc](xla/backends/cpu/testlib/kernel_runner_extension.cc)
- [xla/backends/cpu/transforms/onednn_matcher.h](xla/backends/cpu/transforms/onednn_matcher.h)
- [xla/codegen/intrinsic/BUILD](xla/codegen/intrinsic/BUILD)
- [xla/codegen/intrinsic/fptrunc.cc](xla/codegen/intrinsic/fptrunc.cc)
- [xla/codegen/intrinsic/fptrunc.h](xla/codegen/intrinsic/fptrunc.h)
- [xla/codegen/intrinsic/fptrunc_test.cc](xla/codegen/intrinsic/fptrunc_test.cc)
- [xla/codegen/intrinsic/intrinsic.h](xla/codegen/intrinsic/intrinsic.h)
- [xla/codegen/intrinsic/rsqrt.cc](xla/codegen/intrinsic/rsqrt.cc)
- [xla/codegen/intrinsic/rsqrt.h](xla/codegen/intrinsic/rsqrt.h)
- [xla/codegen/intrinsic/rsqrt_benchmark_test.cc](xla/codegen/intrinsic/rsqrt_benchmark_test.cc)
- [xla/codegen/intrinsic/rsqrt_test.cc](xla/codegen/intrinsic/rsqrt_test.cc)
- [xla/service/BUILD](xla/service/BUILD)
- [xla/service/cpu/BUILD](xla/service/cpu/BUILD)
- [xla/service/cpu/cpu_aot_compilation_result.cc](xla/service/cpu/cpu_aot_compilation_result.cc)
- [xla/service/cpu/cpu_aot_compilation_result.h](xla/service/cpu/cpu_aot_compilation_result.h)
- [xla/service/cpu/cpu_aot_loader.cc](xla/service/cpu/cpu_aot_loader.cc)
- [xla/service/cpu/cpu_aot_loader.h](xla/service/cpu/cpu_aot_loader.h)
- [xla/service/cpu/cpu_compiler.cc](xla/service/cpu/cpu_compiler.cc)
- [xla/service/cpu/cpu_compiler.h](xla/service/cpu/cpu_compiler.h)
- [xla/service/cpu/cpu_executable.cc](xla/service/cpu/cpu_executable.cc)
- [xla/service/cpu/cpu_executable.h](xla/service/cpu/cpu_executable.h)
- [xla/service/cpu/cpu_options.cc](xla/service/cpu/cpu_options.cc)
- [xla/service/cpu/cpu_options.h](xla/service/cpu/cpu_options.h)
- [xla/service/cpu/cpu_runtime.cc](xla/service/cpu/cpu_runtime.cc)
- [xla/service/cpu/cpu_runtime.h](xla/service/cpu/cpu_runtime.h)
- [xla/service/cpu/executable.proto](xla/service/cpu/executable.proto)
- [xla/service/cpu/ir_emitter.cc](xla/service/cpu/ir_emitter.cc)
- [xla/service/cpu/ir_emitter.h](xla/service/cpu/ir_emitter.h)
- [xla/service/cpu/onednn_config.proto](xla/service/cpu/onednn_config.proto)
- [xla/service/cpu/onednn_contraction_rewriter.cc](xla/service/cpu/onednn_contraction_rewriter.cc)
- [xla/service/cpu/onednn_contraction_rewriter.h](xla/service/cpu/onednn_contraction_rewriter.h)
- [xla/service/cpu/onednn_convolution.cc](xla/service/cpu/onednn_convolution.cc)
- [xla/service/cpu/onednn_convolution.h](xla/service/cpu/onednn_convolution.h)
- [xla/service/cpu/onednn_float_support.cc](xla/service/cpu/onednn_float_support.cc)
- [xla/service/cpu/onednn_layer_norm.cc](xla/service/cpu/onednn_layer_norm.cc)
- [xla/service/cpu/onednn_layer_norm.h](xla/service/cpu/onednn_layer_norm.h)
- [xla/service/cpu/onednn_matmul.cc](xla/service/cpu/onednn_matmul.cc)
- [xla/service/cpu/onednn_matmul.h](xla/service/cpu/onednn_matmul.h)
- [xla/service/cpu/onednn_memory_util.h](xla/service/cpu/onednn_memory_util.h)
- [xla/service/cpu/onednn_ops_rewriter.cc](xla/service/cpu/onednn_ops_rewriter.cc)
- [xla/service/cpu/onednn_softmax.cc](xla/service/cpu/onednn_softmax.cc)
- [xla/service/cpu/onednn_softmax.h](xla/service/cpu/onednn_softmax.h)
- [xla/service/cpu/onednn_util.cc](xla/service/cpu/onednn_util.cc)
- [xla/service/cpu/onednn_util.h](xla/service/cpu/onednn_util.h)
- [xla/service/cpu/parallel_fusion_emitter.cc](xla/service/cpu/parallel_fusion_emitter.cc)
- [xla/service/cpu/parallel_fusion_emitter.h](xla/service/cpu/parallel_fusion_emitter.h)
- [xla/service/cpu/parallel_fusion_emitter_test.cc](xla/service/cpu/parallel_fusion_emitter_test.cc)
- [xla/service/cpu/small_while_loop_hoisting_pass.cc](xla/service/cpu/small_while_loop_hoisting_pass.cc)
- [xla/service/cpu/small_while_loop_hoisting_pass.h](xla/service/cpu/small_while_loop_hoisting_pass.h)
- [xla/service/cpu/small_while_loop_hoisting_pass_test.cc](xla/service/cpu/small_while_loop_hoisting_pass_test.cc)
- [xla/service/cpu/tests/BUILD](xla/service/cpu/tests/BUILD)
- [xla/service/cpu/tests/cpu_copy_test.cc](xla/service/cpu/tests/cpu_copy_test.cc)
- [xla/service/cpu/tests/cpu_external_constants_test.cc](xla/service/cpu/tests/cpu_external_constants_test.cc)
- [xla/service/cpu/tests/cpu_ffi_test.cc](xla/service/cpu/tests/cpu_ffi_test.cc)
- [xla/service/cpu/tests/cpu_intrinsic_test.cc](xla/service/cpu/tests/cpu_intrinsic_test.cc)
- [xla/service/cpu/tests/cpu_literal_caching_test.cc](xla/service/cpu/tests/cpu_literal_caching_test.cc)
- [xla/service/cpu/tests/cpu_pjrt_codegen_test.cc](xla/service/cpu/tests/cpu_pjrt_codegen_test.cc)
- [xla/service/cpu/tests/cpu_pjrt_codegen_test.h](xla/service/cpu/tests/cpu_pjrt_codegen_test.h)
- [xla/service/cpu/tests/cpu_profiling_test.cc](xla/service/cpu/tests/cpu_profiling_test.cc)
- [xla/service/cpu/tests/cpu_spmd_compile_test.cc](xla/service/cpu/tests/cpu_spmd_compile_test.cc)
- [xla/service/cpu/tests/cpu_tensordot_oom_test.cc](xla/service/cpu/tests/cpu_tensordot_oom_test.cc)
- [xla/service/cpu/tests/cpu_vectorization_test.cc](xla/service/cpu/tests/cpu_vectorization_test.cc)
- [xla/service/cpu/thunk_emitter.cc](xla/service/cpu/thunk_emitter.cc)
- [xla/service/cpu/thunk_emitter.h](xla/service/cpu/thunk_emitter.h)
- [xla/service/elemental_ir_emitter.cc](xla/service/elemental_ir_emitter.cc)
- [xla/service/elemental_ir_emitter.h](xla/service/elemental_ir_emitter.h)
- [xla/service/float8_fnuz_ir_emitter.cc](xla/service/float8_fnuz_ir_emitter.cc)
- [xla/service/float8_fnuz_ir_emitter.h](xla/service/float8_fnuz_ir_emitter.h)
- [xla/service/llvm_ir/llvm_util.cc](xla/service/llvm_ir/llvm_util.cc)
- [xla/service/llvm_ir/llvm_util.h](xla/service/llvm_ir/llvm_util.h)
- [xla/service/multi_module_driver.h](xla/service/multi_module_driver.h)

</details>



This document describes the CPU compiler and Just-In-Time (JIT) compilation infrastructure in XLA. It covers how XLA compiles HLO (High-Level Optimizer) computations to executable code for CPU targets, including both ahead-of-time (AOT) and just-in-time (JIT) compilation paths.

For information about the CPU runtime that executes the compiled code, see [CPU Runtime and Kernel Emission](#4.2).

## Overview

The XLA CPU compiler (`CpuCompiler`) transforms HLO computations into optimized machine code for CPU targets. The compiler supports both Ahead-of-Time (AOT) and Just-in-Time (JIT) compilation modes and uses multiple code generation paths depending on the operation type.

Key components:

1. **CpuCompiler**: Main compiler class that orchestrates HLO passes, layout assignment, buffer assignment, and code generation.
2. **FusionCompiler**: MLIR-based compiler for fusion operations, supporting both scalar and tiled code generation paths.
3. **IrEmitter/IrEmitter2**: Generate LLVM IR from HLO instructions. `IrEmitter2` specifically generates host kernels for the thunk-based runtime.
4. **ThunkEmitter**: Converts HLO instructions to thunks for the thunk-based runtime.
5. **JitCompiler**: JIT-compiles LLVM IR to executable machine code at runtime.
6. **IrCompiler**: Applies LLVM optimization passes and generates object code.

The compilation process follows these high-level steps:
1. HLO optimization passes (algebraic simplification, fusion, layout assignment).
2. Buffer assignment.
3. Code generation (LLVM IR or MLIR).
4. LLVM/MLIR optimization passes.
5. Machine code generation.
6. Function resolution and linking (JIT) or object file generation (AOT).

Sources: [xla/service/cpu/cpu_compiler.cc:337-354](), [xla/service/cpu/cpu_compiler.cc:563-626](), [xla/backends/cpu/codegen/fusion_compiler.cc:398-407]()

## Architecture

Diagram: CPU Compiler Architecture
```mermaid
flowchart TD
    subgraph "CpuCompiler Pipeline"
        HloModule["HloModule"] --> RunHloPassesThroughLayoutAssn["RunHloPassesThroughLayoutAssn"]
        RunHloPassesThroughLayoutAssn --> BufferAssignment["BufferAssignment"]
        BufferAssignment --> CodeGen["Code Generation"]
        
        CodeGen --> ThunkPath["ThunkEmitter Path"]
        CodeGen --> LegacyPath["Legacy IrEmitter Path"]
        
        ThunkPath --> ThunkEmitter["ThunkEmitter"]
        ThunkEmitter --> FusionCompiler["FusionCompiler<br/>(MLIR-based)"]
        ThunkEmitter --> IrEmitter2["IrEmitter2<br/>(LLVM IR)"]
        
        FusionCompiler --> MlirModule["MLIR Module"]
        MlirModule --> ScalarPipeline["Scalar Optimization<br/>Pipeline"]
        MlirModule --> TiledPipeline["Tiled Optimization<br/>Pipeline"]
        ScalarPipeline --> LlvmLowering["Lower to LLVM"]
        TiledPipeline --> LlvmLowering
        
        LegacyPath --> IrEmitter["IrEmitter"]
        IrEmitter --> LlvmModule["LLVM Module"]
        IrEmitter2 --> LlvmModule
        LlvmLowering --> LlvmModule
        
        LlvmModule --> JitOrAot{{"JIT or AOT?"}}
        
        JitOrAot -->|JIT| JitCompiler["JitCompiler"]
        JitCompiler --> IrCompiler["IrCompiler"]
        IrCompiler --> ExecutionEngine["ExecutionEngine"]
        ExecutionEngine --> FunctionLibrary["FunctionLibrary"]
        
        JitOrAot -->|AOT| AotCompilation["CompileAheadOfTime"]
        AotCompilation --> ObjectFiles["Object File(s)"]
        ObjectFiles --> CpuAotCompilationResult["CpuAotCompilationResult"]
    end
    
    FunctionLibrary --> CpuExecutable["CpuExecutable"]
    CpuAotCompilationResult --> CpuExecutable
```

Sources: [xla/service/cpu/cpu_compiler.cc:346-354](), [xla/service/cpu/thunk_emitter.cc:192-211](), [xla/backends/cpu/codegen/fusion_compiler.cc:398-407](), [xla/backends/cpu/codegen/jit_compiler.cc:206-242]()

## HLO Optimization Passes

The `CpuCompiler` applies a comprehensive series of HLO optimization passes before code generation. These passes are orchestrated through `RunHloPassesThroughLayoutAssn` and subsequent compilation stages.

### Pre-Layout Assignment Passes

Key passes applied in `RunHloPassesThroughLayoutAssn`:

| Pass | Purpose |
|------|---------|
| `SpmdPartitioner` | Partitions computation across multiple devices (if num_partitions > 1) |
| `ShardingRemover` | Removes sharding annotations for single-device execution |
| `SubByteNormalization` | Normalizes sub-byte types (e.g., 4-bit integers) |
| `BatchedGatherScatterNormalizer` | Normalizes batched gather/scatter operations |
| `DotDecomposer` | Canonicalizes dot operations to standard form |
| `OperandUpcaster` | Upcasts operands for operations that don't support lower precision |
| `RngExpander` | Expands RNG operations |
| `ComparisonExpander` | Expands comparison operations with TOTALORDER semantics |
| `CholeskyExpander` | Expands Cholesky decomposition |
| `QrExpander` | Expands QR decomposition |
| `TopkDecomposer` | Decomposes TopK operations |
| `AllReducePromotion` | Promotes BF16 all-reduce to F32 |
| `FloatNormalization` | Normalizes BF16/F8 operations to F32/F16 |
| `CallInliner` | Inlines computations with single call sites |
| `BatchDotSimplification` | Simplifies batched dot operations |

### Simplification Pipeline

The `CreateSimplificationPipeline` runs the following passes to a fixed point:

- `AlgebraicSimplifier`: Algebraic optimizations (strength reduction, constant folding).
- `SortSimplifier`: Simplifies sort operations.
- `HloDCE`: Dead code elimination.
- `GatherExpander`: Eliminates simple gather operations.
- `TreeReductionRewriter`: Rewrites reduction trees for better parallelism.
- `ZeroSizedHloElimination`: Removes zero-sized operations.
- `WhileLoopInvariantCodeMotion`: Hoists loop-invariant code.
- `TupleSimplifier`: Simplifies tuple operations.
- `WhileLoopConstantSinking`: Sinks constants into while loops.
- `WhileLoopSimplifier`: Simplifies while loop structures.
- `ReshapeMover`: Moves reshapes to better positions.
- `HloConstantFolding`: Folds constant expressions.
- `ConditionalSimplifier`: Simplifies conditional operations.

### Fusion Passes

CPU-specific fusion strategies:

- `CpuInstructionFusion`: Fuses operations for CPU execution.
- `CpuMultiOutputFusion`: Creates multi-output fusions.
- `FusionWrapper`: Wraps fusions for the new emitter (if enabled).

### Layout and Scheduling Passes

- `CpuLayoutAssignment`: Assigns memory layouts optimized for CPU.
- `HloMemoryScheduler`: Schedules instructions to minimize memory usage.
- `ParallelTaskAssignment`: Assigns tasks for parallel execution.

Sources: [xla/service/cpu/cpu_compiler.cc:563-736](), [xla/service/cpu/cpu_compiler.cc:463-527](), [xla/service/cpu/cpu_compiler.cc:738-774]()

## IrEmitter

The IrEmitter is responsible for translating HLO instructions into LLVM IR. XLA CPU has two IR emitters:

1. **IrEmitter**: The original IR emitter that directly generates LLVM IR for each HLO instruction.
2. **IrEmitter2**: A newer implementation that generates host kernels for the thunk-based runtime.

```mermaid
classDiagram
    class IrEmitter {
        +EmitComputation()
        +HandleInstruction()
        +EmitTargetAddressComputation()
        +EmitElementalIrLoop()
    }
    
    class IrEmitter2 {
        +EmitHostKernel()
        +EmitElementalKernelThunk()
        +EmitDotFusionHostKernel()
        +EmitKernelPrototype()
    }
    
    IrEmitter <|-- DfsHloVisitorWithDefault
    IrEmitter2 --> IrEmitter: uses
```

The IrEmitter traverses the HLO computation graph and emits LLVM IR for each instruction. It handles different instruction types with specialized code generation strategies:

- Elementwise operations.
- Reductions.
- Convolutions.
- Matrix multiplications (GEMM).
- Control flow (conditionals, loops).
- Custom calls.

Sources: [xla/service/cpu/ir_emitter.h:81-1000](), [xla/service/cpu/ir_emitter.cc:127-180](), [xla/service/cpu/ir_emitter2.h:67-94](), [xla/service/cpu/ir_emitter2.cc:118-134]()

## JIT Compiler

The JIT compiler is responsible for compiling LLVM IR to executable machine code at runtime. It uses LLVM's ORC JIT infrastructure to manage the compilation process.

```mermaid
classDiagram
    class JitCompiler {
        +Create()
        +AddModule()
        +Compile()
        -TaskDispatcher
        -ExecutionEngine
    }
    
    class ExecutionEngine {
        +AllocateDylibs()
        +RegisterJITEventListeners()
        +dylib()
    }
    
    class ObjectLoader {
        +LookupSymbols()
        +CreateFunctionLibrary()
    }
    
    class FunctionLibrary {
        +ResolveFunction()
        +Symbol
    }
    
    JitCompiler --> ExecutionEngine: owns
    JitCompiler --> TaskDispatcher: uses
    JitCompiler ..> ObjectLoader: creates
    ObjectLoader ..> FunctionLibrary: creates
```

The JIT compilation process:
1. Create a JitCompiler with an `IrCompiler` and task runner.
2. Add LLVM modules to the compiler.
3. Compile the modules to machine code via `IrCompiler::CompileModule`.
4. Resolve symbols to create a `FunctionLibrary`.
5. Use the `FunctionLibrary` to execute the compiled code.

Sources: [xla/backends/cpu/codegen/jit_compiler.h:48-136](), [xla/backends/cpu/codegen/jit_compiler.cc:102-126](), [xla/backends/cpu/codegen/jit_compiler.cc:186-204](), [xla/backends/cpu/codegen/ir_compiler.cc:148-160]()

## Function Library

The `FunctionLibrary` provides an interface to call compiled functions. It manages the mapping between function names and their compiled implementations.

```mermaid
classDiagram
    class FunctionLibrary {
        +ResolveFunction<T>()
        +Symbol
    }
    
    class Symbol {
        +name: string
        +type_id: TypeId
    }
    
    FunctionLibrary --> Symbol: contains
```

The `FunctionLibrary` is used by the `CpuExecutable` to execute compiled computations. It resolves function names to function pointers that can be called directly.

Sources: [xla/backends/cpu/runtime/function_library.h](), [xla/service/cpu/cpu_executable.cc:85-111]()

## Thunk-based Execution

The newer CPU runtime uses a thunk-based execution model, where HLO instructions are lowered to thunks that are executed by a `ThunkExecutor`.

```mermaid
flowchart TD
    HloModule["HLO Module"] --> ThunkEmitter["ThunkEmitter"]
    ThunkEmitter --> ThunkSequence["ThunkSequence"]
    ThunkSequence --> CpuExecutable["CpuExecutable"]
    CpuExecutable --> ThunkExecutor["ThunkExecutor"]
    
    subgraph "Thunk Types"
        KernelThunk["KernelThunk"]
        DotThunk["DotThunk"]
        ConvolutionThunk["ConvolutionThunk"]
        CollectiveThunk["CollectiveThunk"]
        CustomCallThunk["CustomCallThunk"]
    end
    
    ThunkEmitter --> KernelThunk
    ThunkEmitter --> DotThunk
    ThunkEmitter --> ConvolutionThunk
    ThunkEmitter --> CollectiveThunk
    ThunkEmitter --> CustomCallThunk
```

The `ThunkEmitter` converts HLO instructions to thunks, which are executed by the `ThunkExecutor` at runtime. Each thunk type corresponds to a specific operation type:

- **KernelThunk**: Executes host kernels for elementwise operations.
- **DotThunk**: Executes matrix multiplication operations.
- **ConvolutionThunk**: Executes convolution operations.
- **CollectiveThunk**: Executes collective operations (all-reduce, all-gather, etc.).
- **CustomCallThunk**: Executes custom call operations.

Sources: [xla/service/cpu/thunk_emitter.h:56-94](), [xla/service/cpu/thunk_emitter.cc:240-267](), [xla/backends/cpu/runtime/kernel_thunk.cc:60-100]()

## AOT vs JIT Compilation

The CPU compiler supports both Ahead-of-Time (AOT) and Just-in-Time (JIT) compilation modes, each optimized for different use cases.

### AOT Compilation

Diagram: AOT Compilation Flow
```mermaid
flowchart TD
    HloModule["HloModule"] --> CompileAheadOfTime["CpuCompiler::CompileAheadOfTime"]
    CompileAheadOfTime --> HloPasses["RunHloPassesThroughLayoutAssn<br/>+ RunBackend"]
    HloPasses --> IrCompiler["IrCompiler::CompileModule"]
    IrCompiler --> ObjectFiles["Object File(s)<br/>(ObjFileProto)"]
    ObjectFiles --> ThunkProtos["Thunk Serialization<br/>(ThunkProto)"]
    ThunkProtos --> CpuAotCompilationResult["CpuAotCompilationResult"]
    CpuAotCompilationResult --> Serialized["Serialized Proto"]
    
    Serialized -.loaded by.-> CpuAotLoader["CpuAotLoader::LoadExecutable"]
    CpuAotLoader --> ObjectLoader["ObjectLoader"]
    ObjectLoader --> FunctionLibrary["FunctionLibrary"]
    FunctionLibrary --> CpuExecutable["CpuExecutable"]
```

**AOT Compilation Process:**

1. **Compilation**: `CompileAheadOfTime` runs HLO passes and generates LLVM IR.
2. **Object Generation**: `IrCompiler` compiles LLVM modules to object files without linking.
3. **Serialization**: Object files and thunks are serialized to `CpuAotCompilationResult`.
4. **Export**: Serialized result can be saved to disk using `SerializeAsString`.

**Loading AOT Results:**

1. **Deserialization**: `CpuAotLoader` or `CpuAotCompilationResult::FromString` parses the serialized proto.
2. **Symbol Resolution**: `ObjectLoader` loads object files and resolves symbols.
3. **Linking**: `FunctionLibrary` provides runtime function resolution.
4. **Execution**: `CpuExecutable` executes the loaded computation.

**AOT-specific considerations:**
- All LLVM modules must have compatible module flags for linking.
- OneDNN integration requires specific compilation flags (`XLA_ONEDNN_USE_GRAPH_API`).
- Target machine features are serialized in `TargetMachineOptions`.

Sources: [xla/service/cpu/cpu_compiler.cc:838-1066](), [xla/service/cpu/cpu_aot_loader.cc:133-152](), [xla/backends/cpu/codegen/jit_compiler.cc:102-242](), [xla/service/cpu/cpu_aot_compilation_result.cc:41-81](), [xla/service/cpu/cpu_aot_compilation_result.h:122-128]()

### JIT Compilation

Diagram: JIT Compilation Flow
```mermaid
flowchart TD
    HloModule["HloModule"] --> Compile["CpuCompiler::Compile"]
    Compile --> HloPasses["RunHloPassesThroughLayoutAssn<br/>+ RunBackend"]
    HloPasses --> JitCompiler["JitCompiler::Create"]
    JitCompiler --> AddModules["AddModule (parallel)"]
    AddModules --> CompileJit["JitCompiler::Compile"]
    CompileJit --> TaskDispatcher["TaskDispatcher<br/>(parallel compilation)"]
    TaskDispatcher --> IrCompiler["IrCompiler (per module)"]
    IrCompiler --> ExecutionEngine["ExecutionEngine::AddObjFile"]
    ExecutionEngine --> SymbolLookup["Symbol Resolution"]
    SymbolLookup --> FunctionLibrary["FunctionLibrary"]
    FunctionLibrary --> CpuExecutable["CpuExecutable"]
```

**JIT Compilation Process:**

1. **Setup**: `JitCompiler::Create` initializes the compilation engine with `IrCompiler` and task runner.
2. **Module Addition**: LLVM modules are added to dynamic libraries (dylibs).
3. **Parallel Compilation**: `TaskDispatcher` distributes compilation across thread pool.
4. **Optimization**: `IrCompiler` applies LLVM optimization passes to each module.
5. **Code Generation**: Modules are compiled to in-memory object code.
6. **Linking**: `ExecutionEngine` links object files and resolves symbols.
7. **Function Resolution**: `FunctionLibrary` maps function names to pointers.

**JIT-specific optimizations:**
- Parallel compilation across multiple LLVM modules (up to 32 threads).
- In-memory object linking via `ExecutionEngine`.
- Support for runtime code generation and dynamic function resolution.
- Integration with `BuiltinDefinitionGenerator` for intrinsic functions.

Sources: [xla/backends/cpu/codegen/jit_compiler.cc:102-242](), [xla/backends/cpu/codegen/ir_compiler.cc:148-160]()

## FusionCompiler: MLIR-based Fusion Compilation

The `FusionCompiler` is a specialized MLIR-based compiler for CPU fusion operations. It compiles MLIR modules containing fusion kernels through optimization and lowering pipelines to produce LLVM IR.

### FusionCompiler Architecture

Diagram: FusionCompiler Pipeline
```mermaid
flowchart TD
    MlirModule["MLIR Module<br/>(mhlo/stablehlo)"] --> FusionCompiler["FusionCompiler::Compile"]
    
    FusionCompiler --> PathSelection{{"Scalar or Tiled?"}}
    
    PathSelection -->|Scalar| ScalarPipeline["Scalar Pass Pipeline"]
    PathSelection -->|Tiled| TiledPipeline["Tiled Pass Pipeline"]
    
    subgraph "Scalar Optimization"
        ScalarPipeline --> ScalarOpt["Optimization Passes:<br/>- Inliner + CSE<br/>- PeelWorkgroupLoop<br/>- LowerXlaShared<br/>- LowerXlaToScf<br/>- StablehloConvertToSignless<br/>- PropagateSliceIndices<br/>- FlattenTensors<br/>- UnswitchLoops<br/>- AddLoopUnrollFlags"]
        ScalarOpt --> ScalarLower["Lowering Passes:<br/>- ConvertPureCallOps<br/>- LowerToLLVM<br/>- LowerTensors<br/>- SimplifyAffine<br/>- ConvertComplexToStandard"]
    end
    
    subgraph "Tiled Optimization"
        TiledPipeline --> TiledOpt["Optimization Passes:<br/>- LowerXTileEntry<br/>- StablehloTargetIndependentOpt<br/>- ShloToVector<br/>- VectorMultiReductionLowering<br/>- TensorOpsToBufferizable<br/>- StablehloLegalizeToLinalg<br/>- ConvertElementwiseToLinalg<br/>- FuseElementwise<br/>- Bufferization<br/>- LinalgElementwiseToVector"]
        TiledOpt --> TiledLower["Lowering Passes:<br/>- VectorToScalar<br/>- MemrefCopyToLoops<br/>- LowerToLLVM<br/>- ConvertVectorToSCF<br/>- UnpackSubByteVectorWrite<br/>- ConvertVectorToLLVM"]
    end
    
    ScalarLower --> GenericLowering["Generic Lowering:<br/>- SimplifyArith<br/>- SimplifyAffine<br/>- LowerAffine<br/>- SCFToControlFlow<br/>- ExpandFloatOps<br/>- LowerXlaIntrinsicLib<br/>- ConvertMathToLLVM<br/>- LowerToLLVMCPU<br/>- ReconcileUnrealizedCasts"]
    TiledLower --> GenericLowering
    
    GenericLowering --> LlvmDialect["LLVM Dialect"]
    LlvmDialect --> TranslateToLlvm["mlir::translateModuleToLLVMIR"]
    TranslateToLlvm --> LlvmModule["LLVM Module"]
    LlvmModule --> ApplyFastMath["Apply FastMathFlags"]
```

### Tiled Fusion Emitter

The `TiledFusionEmitter` uses a cost model to select the best tiling strategy. It calculates the total number of cache line hits for a computation to estimate performance.

**Cost Model Factors:**
- **PerTileCacheLines**: Calculates cache lines accessed per tile, considering minor dimension padding to power of 2.
- **TotalCacheLineHits**: Estimates total cost as `num_output_tiles * per_tile_cost`.

Sources: [xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.cc:65-114](), [xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.cc:116-146]()

### Pass Pipelines

The `FusionCompiler` uses two main pipelines depending on the instruction complexity:

1. **Scalar Optimization Pipeline**: Designed for simple loop-based kernels.
2. **Tiled Optimization Pipeline**: Handles vectorized tile-based execution using the `vector` dialect and `XTile` dialect.

Sources: [xla/backends/cpu/codegen/fusion_compiler.cc:221-286](), [xla/backends/cpu/codegen/fusion_compiler.cc:288-370]()

## CPU Compiler Implementation

The `CpuCompiler` class is the main entry point for CPU compilation. It implements the `Compiler` interface and orchestrates the compilation process.

```mermaid
classDiagram
    class Compiler {
        <<interface>>
        +Compile()
        +CompileAheadOfTime()
    }
    
    class LLVMCompiler {
        +Compile()
        +CompileAheadOfTime()
    }
    
    class CpuCompiler {
        +Compile()
        +CompileAheadOfTime()
        +RunHloPassesThroughLayoutAssn()
        +RunBackendCompilationPipeline()
        -InitializeLLVMTarget()
    }
    
    Compiler <|-- LLVMCompiler
    LLVMCompiler <|-- CpuCompiler
```

Sources: [xla/service/cpu/cpu_compiler.cc:327-349](), [xla/service/cpu/cpu_compiler.cc:516-713]()

## CPU Executable

The `CpuExecutable` is the final product of the compilation process. It contains the compiled code, a `ThunkExecutor` for executing the thunk sequence, and constants indexed for efficient lookup.

```mermaid
classDiagram
    class Executable {
        <<abstract>>
        +Execute()
        +ExecuteOnStreams()
        +ExecuteAsyncOnStream()
    }
    
    class CpuExecutable {
        +Create()
        +Execute()
        +ExecuteAsyncOnStream()
        -function_library_: FunctionLibrary
        -thunks_: ThunkExecutor
        -constants_: vector<ConstantAllocation>
        -alloc_ptrs_: vector<BufferAllocation*>
    }
    
    Executable <|-- CpuExecutable
```

Sources: [xla/service/cpu/cpu_executable.h:16-136](), [xla/service/cpu/cpu_executable.cc:87-122]()

---

# Page: CPU Runtime and Kernel Emission

# CPU Runtime and Kernel Emission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [third_party/llvm/build.patch](third_party/llvm/build.patch)
- [third_party/llvm/generated.patch](third_party/llvm/generated.patch)
- [third_party/llvm/workspace.bzl](third_party/llvm/workspace.bzl)
- [third_party/shardy/temporary.patch](third_party/shardy/temporary.patch)
- [third_party/shardy/workspace.bzl](third_party/shardy/workspace.bzl)
- [third_party/stablehlo/temporary.patch](third_party/stablehlo/temporary.patch)
- [third_party/stablehlo/workspace.bzl](third_party/stablehlo/workspace.bzl)
- [third_party/triton/common/llvm_cl921066454.patch](third_party/triton/common/llvm_cl921066454.patch)
- [third_party/triton/common/series.bzl](third_party/triton/common/series.bzl)
- [warnings.bazelrc](warnings.bazelrc)
- [xla/backends/cpu/BUILD](xla/backends/cpu/BUILD)
- [xla/backends/cpu/benchmarks/BUILD](xla/backends/cpu/benchmarks/BUILD)
- [xla/backends/cpu/benchmarks/aliasing_benchmark_test.cc](xla/backends/cpu/benchmarks/aliasing_benchmark_test.cc)
- [xla/backends/cpu/benchmarks/aot_benchmark_helper_test.cc](xla/backends/cpu/benchmarks/aot_benchmark_helper_test.cc)
- [xla/backends/cpu/benchmarks/convolution_benchmark_test.cc](xla/backends/cpu/benchmarks/convolution_benchmark_test.cc)
- [xla/backends/cpu/benchmarks/dot_benchmark_test.cc](xla/backends/cpu/benchmarks/dot_benchmark_test.cc)
- [xla/backends/cpu/benchmarks/elementwise_benchmark_test.cc](xla/backends/cpu/benchmarks/elementwise_benchmark_test.cc)
- [xla/backends/cpu/benchmarks/hlo_benchmark_runner.cc](xla/backends/cpu/benchmarks/hlo_benchmark_runner.cc)
- [xla/backends/cpu/benchmarks/hlo_benchmark_runner.h](xla/backends/cpu/benchmarks/hlo_benchmark_runner.h)
- [xla/backends/cpu/benchmarks/many_small_ops_benchmark_test.cc](xla/backends/cpu/benchmarks/many_small_ops_benchmark_test.cc)
- [xla/backends/cpu/benchmarks/multi_benchmark_config.cc](xla/backends/cpu/benchmarks/multi_benchmark_config.cc)
- [xla/backends/cpu/benchmarks/multi_benchmark_config.h](xla/backends/cpu/benchmarks/multi_benchmark_config.h)
- [xla/backends/cpu/benchmarks/norm_benchmark_test.cc](xla/backends/cpu/benchmarks/norm_benchmark_test.cc)
- [xla/backends/cpu/benchmarks/reduce_benchmark_test.cc](xla/backends/cpu/benchmarks/reduce_benchmark_test.cc)
- [xla/backends/cpu/benchmarks/snapshot_loading_test.cc](xla/backends/cpu/benchmarks/snapshot_loading_test.cc)
- [xla/backends/cpu/buffer_allocation_info.h](xla/backends/cpu/buffer_allocation_info.h)
- [xla/backends/cpu/buffer_allocation_info_util.cc](xla/backends/cpu/buffer_allocation_info_util.cc)
- [xla/backends/cpu/codegen/BUILD](xla/backends/cpu/codegen/BUILD)
- [xla/backends/cpu/codegen/cpu_features.cc](xla/backends/cpu/codegen/cpu_features.cc)
- [xla/backends/cpu/codegen/emitters/cpu_fusion_emitter.cc](xla/backends/cpu/codegen/emitters/cpu_fusion_emitter.cc)
- [xla/backends/cpu/codegen/execution_engine.h](xla/backends/cpu/codegen/execution_engine.h)
- [xla/backends/cpu/codegen/fusion_compiler.cc](xla/backends/cpu/codegen/fusion_compiler.cc)
- [xla/backends/cpu/codegen/fusion_emitter.cc](xla/backends/cpu/codegen/fusion_emitter.cc)
- [xla/backends/cpu/codegen/fusion_emitter.h](xla/backends/cpu/codegen/fusion_emitter.h)
- [xla/backends/cpu/codegen/fusion_emitter_test.py](xla/backends/cpu/codegen/fusion_emitter_test.py)
- [xla/backends/cpu/codegen/jit_compiler.cc](xla/backends/cpu/codegen/jit_compiler.cc)
- [xla/backends/cpu/codegen/jit_compiler.h](xla/backends/cpu/codegen/jit_compiler.h)
- [xla/backends/cpu/codegen/jit_compiler_test.cc](xla/backends/cpu/codegen/jit_compiler_test.cc)
- [xla/backends/cpu/codegen/object_loader.cc](xla/backends/cpu/codegen/object_loader.cc)
- [xla/backends/cpu/codegen/object_loader.h](xla/backends/cpu/codegen/object_loader.h)
- [xla/backends/cpu/codegen/object_loader_test.cc](xla/backends/cpu/codegen/object_loader_test.cc)
- [xla/backends/cpu/codegen/tiled/BUILD](xla/backends/cpu/codegen/tiled/BUILD)
- [xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.cc](xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.cc)
- [xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.h](xla/backends/cpu/codegen/tiled/tiled_fusion_emitter.h)
- [xla/backends/cpu/codegen/tiled/tiled_kernel_test.py](xla/backends/cpu/codegen/tiled/tiled_kernel_test.py)
- [xla/backends/cpu/codegen/tiled/transforms/BUILD](xla/backends/cpu/codegen/tiled/transforms/BUILD)
- [xla/backends/cpu/codegen/tiled/transforms/initialize_allocs.cc](xla/backends/cpu/codegen/tiled/transforms/initialize_allocs.cc)
- [xla/backends/cpu/codegen/tiled/transforms/lowering_utils.cc](xla/backends/cpu/codegen/tiled/transforms/lowering_utils.cc)
- [xla/backends/cpu/codegen/tiled/transforms/lowering_utils.h](xla/backends/cpu/codegen/tiled/transforms/lowering_utils.h)
- [xla/backends/cpu/codegen/tiled/transforms/passes.h](xla/backends/cpu/codegen/tiled/transforms/passes.h)
- [xla/backends/cpu/codegen/tiled/transforms/passes.td](xla/backends/cpu/codegen/tiled/transforms/passes.td)
- [xla/backends/cpu/codegen/tiled/transforms/shlo_to_vector.cc](xla/backends/cpu/codegen/tiled/transforms/shlo_to_vector.cc)
- [xla/backends/cpu/codegen/tiled/transforms/tests/initialize_allocs.mlir](xla/backends/cpu/codegen/tiled/transforms/tests/initialize_allocs.mlir)
- [xla/backends/cpu/codegen/tiled/transforms/tests/shlo_to_vector.mlir](xla/backends/cpu/codegen/tiled/transforms/tests/shlo_to_vector.mlir)
- [xla/backends/cpu/codegen/tiled/transforms/vectorized_reduce_emitter.cc](xla/backends/cpu/codegen/tiled/transforms/vectorized_reduce_emitter.cc)
- [xla/backends/cpu/codegen/tiled/transforms/vectorized_reduce_emitter.h](xla/backends/cpu/codegen/tiled/transforms/vectorized_reduce_emitter.h)
- [xla/backends/cpu/codegen/tools/BUILD](xla/backends/cpu/codegen/tools/BUILD)
- [xla/backends/cpu/codegen/tools/fusion_to_mlir.cc](xla/backends/cpu/codegen/tools/fusion_to_mlir.cc)
- [xla/backends/cpu/runtime/BUILD](xla/backends/cpu/runtime/BUILD)
- [xla/backends/cpu/runtime/conditional_thunk.cc](xla/backends/cpu/runtime/conditional_thunk.cc)
- [xla/backends/cpu/runtime/conditional_thunk.h](xla/backends/cpu/runtime/conditional_thunk.h)
- [xla/backends/cpu/runtime/conditional_thunk_test.cc](xla/backends/cpu/runtime/conditional_thunk_test.cc)
- [xla/backends/cpu/runtime/copy_thunk.cc](xla/backends/cpu/runtime/copy_thunk.cc)
- [xla/backends/cpu/runtime/custom_call_thunk.h](xla/backends/cpu/runtime/custom_call_thunk.h)
- [xla/backends/cpu/runtime/infeed_thunk_test.cc](xla/backends/cpu/runtime/infeed_thunk_test.cc)
- [xla/backends/cpu/runtime/rng_state_lib.cc](xla/backends/cpu/runtime/rng_state_lib.cc)
- [xla/backends/cpu/runtime/rng_state_thunk.h](xla/backends/cpu/runtime/rng_state_thunk.h)
- [xla/backends/cpu/runtime/sort_lib.cc](xla/backends/cpu/runtime/sort_lib.cc)
- [xla/backends/cpu/runtime/sort_lib.h](xla/backends/cpu/runtime/sort_lib.h)
- [xla/backends/cpu/runtime/sort_thunk.cc](xla/backends/cpu/runtime/sort_thunk.cc)
- [xla/backends/cpu/runtime/sort_thunk.h](xla/backends/cpu/runtime/sort_thunk.h)
- [xla/backends/cpu/runtime/sort_thunk_test.cc](xla/backends/cpu/runtime/sort_thunk_test.cc)
- [xla/backends/cpu/runtime/thunk.cc](xla/backends/cpu/runtime/thunk.cc)
- [xla/backends/cpu/runtime/thunk.h](xla/backends/cpu/runtime/thunk.h)
- [xla/backends/cpu/runtime/thunk.proto](xla/backends/cpu/runtime/thunk.proto)
- [xla/backends/cpu/runtime/thunk_executor.cc](xla/backends/cpu/runtime/thunk_executor.cc)
- [xla/backends/cpu/runtime/thunk_executor.h](xla/backends/cpu/runtime/thunk_executor.h)
- [xla/backends/cpu/runtime/thunk_executor_test.cc](xla/backends/cpu/runtime/thunk_executor_test.cc)
- [xla/backends/cpu/runtime/thunk_proto_serdes.cc](xla/backends/cpu/runtime/thunk_proto_serdes.cc)
- [xla/backends/cpu/runtime/thunk_proto_serdes.h](xla/backends/cpu/runtime/thunk_proto_serdes.h)
- [xla/backends/cpu/runtime/thunk_proto_serdes_utils.cc](xla/backends/cpu/runtime/thunk_proto_serdes_utils.cc)
- [xla/backends/cpu/runtime/thunk_proto_serdes_utils.h](xla/backends/cpu/runtime/thunk_proto_serdes_utils.h)
- [xla/backends/cpu/runtime/thunk_sequence_serdes_test.cc](xla/backends/cpu/runtime/thunk_sequence_serdes_test.cc)
- [xla/backends/cpu/runtime/thunk_serdes/BUILD](xla/backends/cpu/runtime/thunk_serdes/BUILD)
- [xla/backends/cpu/runtime/thunk_serdes/collective_thunk_serdes.cc](xla/backends/cpu/runtime/thunk_serdes/collective_thunk_serdes.cc)
- [xla/backends/cpu/runtime/thunk_serdes/collective_thunk_serdes.h](xla/backends/cpu/runtime/thunk_serdes/collective_thunk_serdes.h)
- [xla/backends/cpu/runtime/thunk_serdes/convolution_thunk_serdes.cc](xla/backends/cpu/runtime/thunk_serdes/convolution_thunk_serdes.cc)
- [xla/backends/cpu/runtime/thunk_serdes/copy_thunk_serdes.cc](xla/backends/cpu/runtime/thunk_serdes/copy_thunk_serdes.cc)
- [xla/backends/cpu/runtime/thunk_serdes/copy_thunk_serdes.h](xla/backends/cpu/runtime/thunk_serdes/copy_thunk_serdes.h)
- [xla/backends/cpu/runtime/thunk_serdes/custom_call_thunk_serdes.cc](xla/backends/cpu/runtime/thunk_serdes/custom_call_thunk_serdes.cc)
- [xla/backends/cpu/runtime/thunk_serdes/dot_thunk_serdes.cc](xla/backends/cpu/runtime/thunk_serdes/dot_thunk_serdes.cc)
- [xla/backends/cpu/runtime/thunk_serdes/fft_thunk_serdes.cc](xla/backends/cpu/runtime/thunk_serdes/fft_thunk_serdes.cc)
- [xla/backends/cpu/runtime/thunk_serdes/fft_thunk_serdes.h](xla/backends/cpu/runtime/thunk_serdes/fft_thunk_serdes.h)
- [xla/backends/cpu/runtime/thunk_serdes/ynn_fusion_thunk_serdes.cc](xla/backends/cpu/runtime/thunk_serdes/ynn_fusion_thunk_serdes.cc)
- [xla/backends/cpu/runtime/thunk_serdes_dynamic_test.cc](xla/backends/cpu/runtime/thunk_serdes_dynamic_test.cc)
- [xla/backends/cpu/runtime/topk_thunk.cc](xla/backends/cpu/runtime/topk_thunk.cc)
- [xla/backends/cpu/runtime/topk_thunk.h](xla/backends/cpu/runtime/topk_thunk.h)
- [xla/backends/cpu/runtime/while_thunk.cc](xla/backends/cpu/runtime/while_thunk.cc)
- [xla/backends/cpu/runtime/while_thunk.h](xla/backends/cpu/runtime/while_thunk.h)
- [xla/backends/cpu/runtime/while_thunk_test.cc](xla/backends/cpu/runtime/while_thunk_test.cc)
- [xla/backends/cpu/runtime/xfeed_manager.cc](xla/backends/cpu/runtime/xfeed_manager.cc)
- [xla/backends/cpu/runtime/xfeed_manager.h](xla/backends/cpu/runtime/xfeed_manager.h)
- [xla/backends/cpu/runtime/xfeed_manager_test.cc](xla/backends/cpu/runtime/xfeed_manager_test.cc)
- [xla/backends/cpu/target_machine_options.cc](xla/backends/cpu/target_machine_options.cc)
- [xla/backends/cpu/target_machine_options.h](xla/backends/cpu/target_machine_options.h)
- [xla/backends/cpu/target_machine_options_test.cc](xla/backends/cpu/target_machine_options_test.cc)
- [xla/backends/cpu/testlib/kernel_runner_extension.cc](xla/backends/cpu/testlib/kernel_runner_extension.cc)
- [xla/backends/cpu/tests/BUILD](xla/backends/cpu/tests/BUILD)
- [xla/backends/cpu/tests/ynn_fusion_test.cc](xla/backends/cpu/tests/ynn_fusion_test.cc)
- [xla/backends/cpu/transforms/BUILD](xla/backends/cpu/transforms/BUILD)
- [xla/backends/cpu/transforms/library_matcher.h](xla/backends/cpu/transforms/library_matcher.h)
- [xla/backends/cpu/transforms/library_rewriter.cc](xla/backends/cpu/transforms/library_rewriter.cc)
- [xla/backends/cpu/transforms/library_rewriter.h](xla/backends/cpu/transforms/library_rewriter.h)
- [xla/backends/cpu/transforms/library_rewriter_test.cc](xla/backends/cpu/transforms/library_rewriter_test.cc)
- [xla/backends/cpu/transforms/ynn_matcher.h](xla/backends/cpu/transforms/ynn_matcher.h)
- [xla/backends/cpu/transforms/ynn_matcher_test.cc](xla/backends/cpu/transforms/ynn_matcher_test.cc)
- [xla/backends/cpu/ynn_emitter.cc](xla/backends/cpu/ynn_emitter.cc)
- [xla/backends/cpu/ynn_emitter.h](xla/backends/cpu/ynn_emitter.h)
- [xla/backends/cpu/ynn_support.cc](xla/backends/cpu/ynn_support.cc)
- [xla/backends/cpu/ynn_support.h](xla/backends/cpu/ynn_support.h)
- [xla/backends/gpu/codegen/emitters/tests/transpose/packed_transpose_s16.hlo](xla/backends/gpu/codegen/emitters/tests/transpose/packed_transpose_s16.hlo)
- [xla/backends/gpu/codegen/emitters/tests/transpose/packed_transpose_two_heroes.hlo](xla/backends/gpu/codegen/emitters/tests/transpose/packed_transpose_two_heroes.hlo)
- [xla/mlir_hlo/tests/Dialect/mhlo/mhlo_ops_prettyprint.mlir](xla/mlir_hlo/tests/Dialect/mhlo/mhlo_ops_prettyprint.mlir)
- [xla/pjrt/c/pjrt_c_api_triton_extension.h](xla/pjrt/c/pjrt_c_api_triton_extension.h)
- [xla/pjrt/c/pjrt_c_api_triton_internal.cc](xla/pjrt/c/pjrt_c_api_triton_internal.cc)
- [xla/pjrt/transpose.cc](xla/pjrt/transpose.cc)
- [xla/pjrt/transpose.h](xla/pjrt/transpose.h)
- [xla/pjrt/transpose_kernels.h](xla/pjrt/transpose_kernels.h)
- [xla/pjrt/transpose_test.cc](xla/pjrt/transpose_test.cc)
- [xla/pjrt/triton.h](xla/pjrt/triton.h)
- [xla/pjrt/triton_rocm.cc](xla/pjrt/triton_rocm.cc)
- [xla/service/BUILD](xla/service/BUILD)
- [xla/service/cpu/BUILD](xla/service/cpu/BUILD)
- [xla/service/cpu/cpu_aot_compilation_result.cc](xla/service/cpu/cpu_aot_compilation_result.cc)
- [xla/service/cpu/cpu_aot_compilation_result.h](xla/service/cpu/cpu_aot_compilation_result.h)
- [xla/service/cpu/cpu_aot_loader.cc](xla/service/cpu/cpu_aot_loader.cc)
- [xla/service/cpu/cpu_aot_loader.h](xla/service/cpu/cpu_aot_loader.h)
- [xla/service/cpu/cpu_compiler.cc](xla/service/cpu/cpu_compiler.cc)
- [xla/service/cpu/cpu_executable.cc](xla/service/cpu/cpu_executable.cc)
- [xla/service/cpu/cpu_executable.h](xla/service/cpu/cpu_executable.h)
- [xla/service/cpu/executable.proto](xla/service/cpu/executable.proto)
- [xla/service/cpu/parallel_fusion_emitter.cc](xla/service/cpu/parallel_fusion_emitter.cc)
- [xla/service/cpu/parallel_fusion_emitter.h](xla/service/cpu/parallel_fusion_emitter.h)
- [xla/service/cpu/parallel_fusion_emitter_test.cc](xla/service/cpu/parallel_fusion_emitter_test.cc)
- [xla/service/cpu/thunk_emitter.cc](xla/service/cpu/thunk_emitter.cc)
- [xla/service/cpu/thunk_emitter.h](xla/service/cpu/thunk_emitter.h)
- [xla/service/gpu/llvm_gpu_backend/BUILD](xla/service/gpu/llvm_gpu_backend/BUILD)
- [xla/service/gpu/llvm_gpu_backend/amdgpu_backend.cc](xla/service/gpu/llvm_gpu_backend/amdgpu_backend.cc)
- [xla/service/gpu/llvm_gpu_backend/amdgpu_backend.h](xla/service/gpu/llvm_gpu_backend/amdgpu_backend.h)
- [xla/service/gpu/llvm_gpu_backend/spirv_backend.cc](xla/service/gpu/llvm_gpu_backend/spirv_backend.cc)
- [xla/service/gpu/llvm_gpu_backend/spirv_backend.h](xla/service/gpu/llvm_gpu_backend/spirv_backend.h)
- [xla/service/gpu/llvm_gpu_backend/spirv_backend_test.cc](xla/service/gpu/llvm_gpu_backend/spirv_backend_test.cc)
- [xla/tsl/platform/default/casts.h](xla/tsl/platform/default/casts.h)

</details>



This document describes the CPU runtime kernel emission system in XLA's CPU backend. It explains how the `ThunkEmitter` converts HLO instructions into executable kernels, including elemental kernels, fusion kernels, and tiled kernels using various emitter components.

For information about the CPU compiler and HLO passes, see [CPU Compiler](#4.1).

## Overview of Kernel Emission Architecture

The CPU kernel emission system converts HLO instructions into executable host kernels. The `ThunkEmitter` is the primary component responsible for this conversion, using specialized kernel emitters for different operation types.

### Kernel Emission Flow

```mermaid
flowchart TD
    HLO["HloModule"] --> ThunkEmitter["ThunkEmitter"]
    
    subgraph "ThunkEmitter_Logic"
        EmitHloInstruction["EmitHloInstruction()"]
        EmitHloInstruction --> ElementalPath["Elemental Operations"]
        EmitHloInstruction --> FusionPath["Fusion Operations"]
        EmitHloInstruction --> DotPath["Dot Operations"]
        EmitHloInstruction --> ConcatPath["Concatenate Operations"]
    end
    
    ElementalPath --> ElementalKernelEmitter["ElementalKernelEmitter"]
    FusionPath --> FusionCompiler["FusionCompiler<br/>(MLIR-based)"]
    FusionPath --> ParallelFusionEmitter["ParallelFusionEmitter"]
    DotPath --> DotKernelEmitter["DotKernelEmitter"]
    ConcatPath --> ConcatenateKernelEmitter["ConcatenateKernelEmitter"]
    
    ElementalKernelEmitter --> KernelDefinition["KernelDefinition<br/>(LLVM IR)"]
    FusionCompiler --> MlirKernelSource["MlirKernelSource"]
    ParallelFusionEmitter --> KernelDefinition
    DotKernelEmitter --> KernelDefinition
    ConcatenateKernelEmitter --> KernelDefinition
    
    MlirKernelSource --> LowerToLlvm["LowerToLlvm()"]
    LowerToLlvm --> KernelDefinition
    
    KernelDefinition --> JitCompiler["JitCompiler"]
    JitCompiler --> FunctionLibrary["FunctionLibrary"]
```

Sources:
- [xla/service/cpu/thunk_emitter.h:164-181]()
- [xla/service/cpu/thunk_emitter.cc:281-505]()
- [xla/backends/cpu/codegen/fusion_compiler.h:48-85]()
- [xla/backends/cpu/codegen/jit_compiler.h:48-60]()

## ThunkEmitter

The `ThunkEmitter` is the primary component responsible for converting HLO instructions into thunks and emitting the corresponding kernels. It orchestrates the entire kernel emission process by dispatching instructions to specialized emitters.

### ThunkEmitter Architecture

```mermaid
classDiagram
    class ThunkEmitter {
        -IrEmitter2& ir_emitter_
        -BufferAssignment& buffer_assignment_
        -TargetMachineFeatures& target_machine_features_
        -FusionCompiler fusion_compiler_
        +EmitEntryComputation(HloComputation) ThunkSequence
        +EmitHloInstruction(HloInstruction) ThunkSequence
        +ConsumeKernels() vector~EmittedKernel~
    }
    
    class IrEmitter2 {
        +EmitElementalHostKernel(HloInstruction) KernelDefinition
        +EmitFusionHostKernel(HloFusionInstruction) KernelDefinition
        +EmitDotHostKernel(HloInstruction) KernelDefinition
    }
    
    class FusionCompiler {
        +Compile(ModuleOp) unique_ptr~llvm::Module~
    }
    
    class ParallelFusionEmitter {
        +EmitKernel(HloFusionInstruction) KernelDefinition
    }
    
    ThunkEmitter --> IrEmitter2
    ThunkEmitter --> FusionCompiler
    ThunkEmitter --> ParallelFusionEmitter
```

Sources:
- [xla/service/cpu/thunk_emitter.h:60-90]()
- [xla/service/cpu/thunk_emitter.cc:192-211]()
- [xla/service/cpu/ir_emitter2.h:47-67]()
- [xla/backends/cpu/codegen/fusion_compiler.h:48-85]()

### Kernel Emission Process

The `ThunkEmitter` processes HLO instructions and dispatches to appropriate emitters based on the operation type. It maintains a `FusionCompiler` to handle MLIR-based code generation for fused operations.

| HLO Opcode Category | Emitter Used | Kernel Type |
|---------------------|--------------|-------------|
| Elemental ops (Add, Multiply, etc.) | `ElementalKernelEmitter` | LLVM IR kernel |
| Fusion | `FusionCompiler` or `ParallelFusionEmitter` | MLIR → LLVM IR |
| Dot | `DotKernelEmitter` | LLVM IR kernel |
| Concatenate | `ConcatenateKernelEmitter` | LLVM IR kernel |
| Custom Call | `CustomCallThunk` | Host runtime call |

Sources:
- [xla/service/cpu/thunk_emitter.cc:281-505]()
- [xla/service/cpu/thunk_emitter.cc:689-722]()
- [xla/backends/cpu/codegen/fusion_compiler.cc:234-286]()

## Elemental Kernel Emission

The `ElementalKernelEmitter` generates kernels for simple element-wise operations. It creates LLVM IR that implements scalar operations over tensor elements using the `ElementalIrEmitter`.

### ElementalKernelEmitter Flow

```mermaid
flowchart TD
    HloInstruction["HLO Elemental Op"] --> ElementalKernelEmitter["ElementalKernelEmitter"]
    
    subgraph "ElementalKernelEmitter_Logic"
        CreateKernelPrototype["CreateKernelPrototype()"]
        EmitKernelBody["EmitKernelBody()"]
        
        CreateKernelPrototype --> EmitKernelBody
        
        subgraph "Kernel_Body_Generation"
            EmitLoopNest["EmitLoopNest()"]
            EmitElementalLogic["EmitElementalLogic()"]
            
            EmitLoopNest --> EmitElementalLogic
        end
        
        EmitKernelBody --> EmitLoopNest
    end
    
    ElementalKernelEmitter --> KernelDefinition["KernelDefinition<br/>(LLVM IR)"]
    KernelDefinition --> KernelThunk["KernelThunk"]
```

Sources:
- [xla/backends/cpu/codegen/elemental/elemental_kernel_emitter.h:23-45]()
- [xla/service/cpu/thunk_emitter.cc:689-722]()

## Fusion Kernel Emission

Fusion operations combine multiple HLO operations into a single kernel for efficiency. XLA CPU supports MLIR-based fusion and optimized YNNPACK/OneDNN paths.

### FusionCompiler (MLIR-based)

The `FusionCompiler` uses MLIR to compile fusion operations. It converts HLO fusion instructions to MLIR (StableHLO/XTile), applies optimizations, and lowers to LLVM IR.

```mermaid
flowchart TD
    HloFusion["HloFusionInstruction"] --> FusionCompiler["FusionCompiler"]
    
    subgraph "FusionCompiler_Pipeline"
        MlirGeneration["Generate MLIR<br/>(StableHLO/XTile)"]
        
        subgraph "Optimization_Passes"
            ScalarOpt["Scalar Optimization:<br/>- Inline & CSE<br/>- Loop peeling<br/>- Vectorization"]
            TiledOpt["Tiled Optimization:<br/>- XTile lowering<br/>- ShloToVector<br/>- Bufferization"]
        end
        
        subgraph "Lowering_Passes"
            ScalarLowering["Scalar Lowering:<br/>- Tensor ops to memref<br/>- Affine simplification"]
            TiledLowering["Tiled Lowering:<br/>- Vector to SCF<br/>- Memref expansion"]
        end
        
        FinalLowering["Final Lowering to LLVM"]
        
        MlirGeneration --> ScalarOpt
        MlirGeneration --> TiledOpt
        ScalarOpt --> ScalarLowering
        TiledOpt --> TiledLowering
        ScalarLowering --> FinalLowering
        TiledLowering --> FinalLowering
    end
    
    FusionCompiler --> LlvmModule["llvm::Module"]
```

Sources:
- [xla/backends/cpu/codegen/fusion_compiler.h:48-85]()
- [xla/backends/cpu/codegen/fusion_compiler.cc:234-286]()
- [xla/backends/cpu/codegen/fusion_compiler.cc:311-371]()

### Parallel Fusion Compilation

The `ParallelFusionEmitter` enables parallel compilation of multiple fusion kernels, significantly improving build times for large HLO modules.

Sources:
- [xla/service/cpu/parallel_fusion_emitter.cc:20-45]()
- [xla/service/cpu/thunk_emitter.cc:206-211]()

## Tiled Kernel Generation

Tiled kernels use the `XTile` dialect to express high-level tile-based operations that are lowered to efficient vector code. This is particularly useful for GEMM and reduction operations.

### Key XTile Transformations

The tiled kernel pipeline includes several specialized passes defined in `passes.td`:

| Pass | Purpose |
|------|---------|
| `LowerXTileEntryPass` | Convert XTile entry to CPU kernel API |
| `ShloToVectorPass` | Vectorize StableHLO ops into `vector.contract` and vectorized loops |
| `TensorOpsToBufferizablePass` | Prepare tensors for bufferization |
| `VectorToScalarPass` | Scalarize remaining vectors that cannot be vectorized |

Sources:
- [xla/backends/cpu/codegen/tiled/transforms/passes.td:18-46]()
- [xla/backends/cpu/codegen/tiled/transforms/shlo_to_vector.cc:53-384]()
- [xla/backends/cpu/codegen/fusion_compiler.cc:311-344]()

## MLIR Pass Pipeline for CPU Kernels

The CPU kernel compilation uses a comprehensive MLIR pass pipeline to optimize and lower kernels to LLVM IR.

### Scalar Kernel Pipeline

For simple loop-based kernels, the pipeline includes:
1. `PeelWorkgroupLoopPass`: Peels loops for better vectorization.
2. `LowerXlaToScfPass`: Converts XLA-specific operations to structured control flow.
3. `FlattenTensorsPass`: Flattens multi-dimensional tensors for easier bufferization.
4. `UnswitchLoopsPass`: Moves invariant conditions out of loops.

Sources:
- [xla/backends/cpu/codegen/fusion_compiler.cc:234-264]()
- [xla/backends/cpu/codegen/fusion_compiler.cc:270-286]()

### Tiled Kernel Pipeline

For tiled kernels, the pipeline emphasizes vectorization:
1. `LowerXTileEntryPass`: Sets up the kernel function signature.
2. `ShloToVectorPass`: Performs the core vectorization of StableHLO ops.
3. `OneShotBufferize`: Converts tensor operations to memref (buffer) operations.
4. `VectorToLLVM`: Lowers MLIR vector operations to LLVM-compatible IR.

Sources:
- [xla/backends/cpu/codegen/fusion_compiler.cc:311-344]()
- [xla/backends/cpu/codegen/fusion_compiler.cc:349-371]()

## Kernel Compilation and Execution

The emitted kernels are compiled via LLVM and linked into the executable for runtime execution.

### JitCompiler and Function Library

The `JitCompiler` is responsible for taking the emitted LLVM IR and producing executable machine code.

```mermaid
flowchart TD
    KernelDefinitions["KernelDefinition<br/>(LLVM IR)"] --> JitCompiler["JitCompiler"]
    
    subgraph "JitCompiler_Logic"
        AddModules["AddModule(module, dylib)"]
        Optimize["IrCompiler optimization:<br/>- OptLevel<br/>- FastMathFlags<br/>- TargetFeatures"]
        Compile["Compile()"]
        
        AddModules --> Optimize
        Optimize --> Compile
    end
    
    JitCompiler --> FunctionLibrary["FunctionLibrary"]
    
    subgraph "FunctionLibrary_Entity"
        ResolveKernel["ResolveFunction<Kernel>(name)"]
        GetAddress["GetSymbolAddress(name)"]
    end
    
    FunctionLibrary --> RuntimeExecution["Runtime Execution"]
```

Sources:
- [xla/backends/cpu/codegen/jit_compiler.h:48-136]()
- [xla/backends/cpu/codegen/jit_compiler.cc:102-204]()
- [xla/backends/cpu/runtime/function_library.h:25-50]()

### Kernel Execution via KernelThunk

The `KernelThunk` is the runtime entity that triggers the execution of a compiled kernel.

```mermaid
flowchart TD
    KernelThunk["KernelThunk"] --> Execute["Execute()"]
    
    subgraph "Execute_Logic"
        GetBuffers["Get buffer slices from<br/>BufferAllocations"]
        PrepareArgs["Prepare XLA_CPU_KernelArg[]"]
        LaunchKernel["kernel->Launch(num_workgroups, args)"]
    end
    
    Execute --> GetBuffers
    GetBuffers --> PrepareArgs
    PrepareArgs --> LaunchKernel
    
    LaunchKernel --> KernelFunction["XLA_CPU_Kernel function"]
```

Sources:
- [xla/backends/cpu/runtime/kernel_thunk.h:28-55]()
- [xla/backends/cpu/runtime/kernel.h:45-75]()
- [xla/backends/cpu/runtime/kernel_c_api.h:25-45]()

## YNNPACK and OneDNN Support

XLA CPU supports high-performance library-based fusions for specific operations.

### YNNPACK Integration
The `YnnEmitter` and `YnnSupport` components identify HLO patterns (like unary/binary operations and transposes) that can be offloaded to YNNPACK.

Sources:
- [xla/backends/cpu/ynn_support.cc:48-117]()
- [xla/backends/cpu/ynn_support.h:25-50]()
- [xla/service/cpu/thunk_emitter.cc:751-775]()

### OneDNN Integration
When `XLA_ONEDNN` is enabled, the backend can emit `OneDnnFusionThunk` for optimized convolution and GEMM operations.

Sources:
- [xla/service/cpu/thunk_emitter.cc:120-128]()
- [xla/backends/cpu/runtime/onednn/onednn_fusion_thunk.h:20-40]()

## Summary

The CPU runtime and kernel emission system provide a sophisticated pipeline for transforming HLO into optimized machine code. By leveraging MLIR-based transformations, specialized tiled emitters, and parallel compilation, XLA achieves high performance on CPU hardware while maintaining a modular and extensible architecture.

---

# Page: Hardware Abstraction Layer

# Hardware Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/service/algorithm_util.cc](xla/service/algorithm_util.cc)
- [xla/service/algorithm_util.h](xla/service/algorithm_util.h)
- [xla/service/change_op_data_type.h](xla/service/change_op_data_type.h)
- [xla/service/cpu/cpu_float_support.h](xla/service/cpu/cpu_float_support.h)
- [xla/service/cpu/cpu_float_support_test.cc](xla/service/cpu/cpu_float_support_test.cc)
- [xla/service/cpu/onednn_float_support.h](xla/service/cpu/onednn_float_support.h)
- [xla/service/cpu_gpu_shape_verifier_test.cc](xla/service/cpu_gpu_shape_verifier_test.cc)
- [xla/service/generic_transfer_manager_test.cc](xla/service/generic_transfer_manager_test.cc)
- [xla/service/gpu/model/gpu_collective_performance_model.cc](xla/service/gpu/model/gpu_collective_performance_model.cc)
- [xla/service/gpu/model/gpu_collective_performance_model.h](xla/service/gpu/model/gpu_collective_performance_model.h)
- [xla/stream_executor/BUILD](xla/stream_executor/BUILD)
- [xla/stream_executor/command_buffer.cc](xla/stream_executor/command_buffer.cc)
- [xla/stream_executor/command_buffer.h](xla/stream_executor/command_buffer.h)
- [xla/stream_executor/command_buffer_test.cc](xla/stream_executor/command_buffer_test.cc)
- [xla/stream_executor/cuda/BUILD](xla/stream_executor/cuda/BUILD)
- [xla/stream_executor/cuda/cuda_command_buffer.cc](xla/stream_executor/cuda/cuda_command_buffer.cc)
- [xla/stream_executor/cuda/cuda_command_buffer.h](xla/stream_executor/cuda/cuda_command_buffer.h)
- [xla/stream_executor/cuda/cuda_executor.cc](xla/stream_executor/cuda/cuda_executor.cc)
- [xla/stream_executor/cuda/cuda_executor.h](xla/stream_executor/cuda/cuda_executor.h)
- [xla/stream_executor/cuda/cuda_executor_multigpu_test.cc](xla/stream_executor/cuda/cuda_executor_multigpu_test.cc)
- [xla/stream_executor/cuda/cuda_executor_test.cc](xla/stream_executor/cuda/cuda_executor_test.cc)
- [xla/stream_executor/cuda/cuda_vmm_allocator.cc](xla/stream_executor/cuda/cuda_vmm_allocator.cc)
- [xla/stream_executor/cuda/cuda_vmm_allocator.h](xla/stream_executor/cuda/cuda_vmm_allocator.h)
- [xla/stream_executor/cuda/cuda_vmm_allocator_multigpu_test.cc](xla/stream_executor/cuda/cuda_vmm_allocator_multigpu_test.cc)
- [xla/stream_executor/cuda/cuda_vmm_allocator_test.cc](xla/stream_executor/cuda/cuda_vmm_allocator_test.cc)
- [xla/stream_executor/device_description.cc](xla/stream_executor/device_description.cc)
- [xla/stream_executor/device_description.h](xla/stream_executor/device_description.h)
- [xla/stream_executor/device_description.proto](xla/stream_executor/device_description.proto)
- [xla/stream_executor/device_description_test.cc](xla/stream_executor/device_description_test.cc)
- [xla/stream_executor/gpu/BUILD](xla/stream_executor/gpu/BUILD)
- [xla/stream_executor/gpu/context_map.h](xla/stream_executor/gpu/context_map.h)
- [xla/stream_executor/gpu/gpu_command_buffer.cc](xla/stream_executor/gpu/gpu_command_buffer.cc)
- [xla/stream_executor/gpu/gpu_command_buffer.h](xla/stream_executor/gpu/gpu_command_buffer.h)
- [xla/stream_executor/gpu/gpu_command_buffer_test.cc](xla/stream_executor/gpu/gpu_command_buffer_test.cc)
- [xla/stream_executor/gpu/gpu_cudamallocasync_allocator.cc](xla/stream_executor/gpu/gpu_cudamallocasync_allocator.cc)
- [xla/stream_executor/gpu/gpu_executor.h](xla/stream_executor/gpu/gpu_executor.h)
- [xla/stream_executor/kernel_args_packing_spec.cc](xla/stream_executor/kernel_args_packing_spec.cc)
- [xla/stream_executor/kernel_args_packing_spec.h](xla/stream_executor/kernel_args_packing_spec.h)
- [xla/stream_executor/kernel_args_packing_spec.proto](xla/stream_executor/kernel_args_packing_spec.proto)
- [xla/stream_executor/kernel_args_packing_spec_test.cc](xla/stream_executor/kernel_args_packing_spec_test.cc)
- [xla/stream_executor/rocm/BUILD](xla/stream_executor/rocm/BUILD)
- [xla/stream_executor/rocm/cub_sort_kernel_rocm.cc](xla/stream_executor/rocm/cub_sort_kernel_rocm.cc)
- [xla/stream_executor/rocm/cub_sort_kernel_rocm.h](xla/stream_executor/rocm/cub_sort_kernel_rocm.h)
- [xla/stream_executor/rocm/cub_sort_kernel_rocm_impl.cu.cc](xla/stream_executor/rocm/cub_sort_kernel_rocm_impl.cu.cc)
- [xla/stream_executor/rocm/rocm_command_buffer.cc](xla/stream_executor/rocm/rocm_command_buffer.cc)
- [xla/stream_executor/rocm/rocm_command_buffer.h](xla/stream_executor/rocm/rocm_command_buffer.h)
- [xla/stream_executor/rocm/rocm_compute_capability.h](xla/stream_executor/rocm/rocm_compute_capability.h)
- [xla/stream_executor/rocm/rocm_compute_capability_test.cc](xla/stream_executor/rocm/rocm_compute_capability_test.cc)
- [xla/stream_executor/rocm/rocm_executor.cc](xla/stream_executor/rocm/rocm_executor.cc)
- [xla/stream_executor/rocm/rocm_executor.h](xla/stream_executor/rocm/rocm_executor.h)
- [xla/stream_executor/rocm/rocm_stream.h](xla/stream_executor/rocm/rocm_stream.h)
- [xla/stream_executor/scratch_allocator.h](xla/stream_executor/scratch_allocator.h)
- [xla/stream_executor/stream.cc](xla/stream_executor/stream.cc)
- [xla/stream_executor/stream.h](xla/stream_executor/stream.h)
- [xla/stream_executor/stream_executor.cc](xla/stream_executor/stream_executor.cc)
- [xla/stream_executor/stream_executor.h](xla/stream_executor/stream_executor.h)
- [xla/stream_executor/stream_executor_common.cc](xla/stream_executor/stream_executor_common.cc)
- [xla/stream_executor/stream_executor_test.cc](xla/stream_executor/stream_executor_test.cc)
- [xla/stream_executor/stream_test.cc](xla/stream_executor/stream_test.cc)

</details>



## Purpose and Scope

The Hardware Abstraction Layer (HAL) in XLA is implemented through the **StreamExecutor** system, which provides a unified, platform-agnostic interface for interacting with different hardware accelerators including NVIDIA GPUs (CUDA), AMD GPUs (ROCm), Intel GPUs (SYCL), and CPUs. This abstraction enables XLA backends to manage memory, load kernels, and synchronize execution without being tied to specific driver APIs like `libcuda.so` or `libamdhip64.so`.

This page serves as a high-level overview of the StreamExecutor architecture and its core entities.

- For details on the abstract interface and platform-specific implementations, see [StreamExecutor Interface](#5.1).
- For details on memory space architecture and allocation strategies, see [Device Memory Management](#5.2).

## Architecture Overview

The StreamExecutor architecture follows a layered design where a hardware-agnostic client interface is backed by platform-specific implementations.

```mermaid
graph TB
    subgraph "Client Space (Natural Language Space)"
        PjRt["PjRt Client"]
        Compiler["XLA Compiler Backend"]
    end
    
    subgraph "StreamExecutor Interface (Code Entity Space)"
        SE["class StreamExecutor<br/>stream_executor.h"]
        Platform["class Platform<br/>platform.h"]
        Stream["class Stream<br/>stream.h"]
        Event["class Event<br/>event.h"]
        Kernel["class Kernel<br/>kernel.h"]
    end
    
    subgraph "Common GPU Logic"
        GpuExecutor["class GpuExecutor<br/>gpu_executor.h"]
        GpuCmdBuf["class GpuCommandBuffer<br/>gpu_command_buffer.h"]
    end
    
    subgraph "Platform Implementations"
        CudaExecutor["class CudaExecutor<br/>cuda/cuda_executor.cc"]
        RocmExecutor["class RocmExecutor<br/>rocm/rocm_executor.cc"]
    end
    
    subgraph "Hardware Drivers"
        CudaAPI["CUDA Driver API"]
        HipAPI["ROCm HIP API"]
    end
    
    PjRt --> SE
    Compiler --> SE
    SE --> Platform
    SE --> Stream
    
    CudaExecutor -- inherits --> GpuExecutor
    RocmExecutor -- inherits --> GpuExecutor
    GpuExecutor -- inherits --> SE
    
    CudaExecutor --> CudaAPI
    RocmExecutor --> HipAPI
```

**Sources:** [xla/stream_executor/stream_executor.h:67-67](), [xla/stream_executor/gpu/gpu_executor.h:35-35](), [xla/stream_executor/cuda/cuda_executor.h:72-72](), [xla/stream_executor/rocm/rocm_executor.h:46-46]()

## Core Abstractions

The HAL defines several key entities that map high-level execution concepts to hardware resources.

### StreamExecutor and Platform
A `Platform` (e.g., CUDA, ROCm, Host) identifies a type of hardware and manages multiple `StreamExecutor` instances, where each instance typically corresponds to a single physical device (e.g., GPU ordinal 0).

| Entity | Code Symbol | Role |
| :--- | :--- | :--- |
| **Platform** | `stream_executor::Platform` | Discovery and lifecycle management of executors for a specific backend. |
| **Executor** | `stream_executor::StreamExecutor` | The primary interface for device interaction (allocation, kernel loading). |
| **Device Description** | `stream_executor::DeviceDescription` | Metadata about hardware capabilities (compute capability, memory size). |

**Sources:** [xla/stream_executor/platform.h:30-30](), [xla/stream_executor/stream_executor.h:67-67](), [xla/stream_executor/device_description.h:234-234]()

### Streams and Events
Execution in XLA is asynchronous. `Stream` objects represent queues of work, while `Event` objects allow for fine-grained synchronization between streams or between the host and the device.

- **Streams**: Support kernel launches, memory copies, and collective operations.
- **Events**: Can be recorded into a stream and later polled or waited upon by other streams.

**Sources:** [xla/stream_executor/stream.h:56-56](), [xla/stream_executor/event.h:29-29]()

### Kernels and Modules
The HAL manages the loading of executable code onto the device through `Kernel` and `Module` abstractions.

```mermaid
graph LR
    subgraph "Kernel Loading (Code Entity Space)"
        Spec["class KernelLoaderSpec<br/>kernel_spec.h"]
        PtxSpec["CudaPtxInMemory"]
        CubinSpec["CudaCubinInMemory"]
        HsacoSpec["RocmHsacoInMemory"]
    end
    
    subgraph "Execution Entities"
        K["class Kernel<br/>kernel.h"]
        CK["class CudaKernel<br/>cuda/cuda_kernel.h"]
        RK["class RocmKernel<br/>rocm/rocm_kernel.h"]
    end
    
    Spec --> PtxSpec
    Spec --> CubinSpec
    Spec --> HsacoSpec
    
    PtxSpec -- loaded by CudaExecutor --> CK
    HsacoSpec -- loaded by RocmExecutor --> RK
    CK -- implements --> K
    RK -- implements --> K
```

**Sources:** [xla/stream_executor/kernel_spec.h:145-145](), [xla/stream_executor/cuda/cuda_executor.cc:146-176](), [xla/stream_executor/rocm/rocm_executor.cc:139-162]()

## Memory Management

The HAL provides a unified interface for managing different memory spaces. This includes standard device memory, pinned host memory, and more advanced concepts like unified memory or multicast memory for collectives.

- **DeviceAddress**: A platform-neutral wrapper around an opaque device pointer.
- **MemoryAllocator**: An abstraction for various allocation strategies (e.g., `CudaDeviceAllocator`, `CudaVmmAllocator`).

For details, see [Device Memory Management](#5.2).

**Sources:** [xla/stream_executor/device_address.h:30-30](), [xla/stream_executor/memory_allocator.h:30-30]()

## Specialized Library Support

StreamExecutor provides access to high-performance hardware-specific libraries through "Support" interfaces. These are implemented as plugins for each platform.

| Support Type | Code Interface | Implementation Examples |
| :--- | :--- | :--- |
| **BLAS** | `blas::BlasSupport` | cuBLAS (NVIDIA), rocBLAS (AMD) |
| **DNN** | `dnn::DnnSupport` | cuDNN (NVIDIA), MIOpen (AMD) |
| **FFT** | `fft::FftSupport` | cuFFT (NVIDIA), hipFFT (AMD) |

**Sources:** [xla/stream_executor/blas.h:41-41](), [xla/stream_executor/dnn.h:50-50](), [xla/stream_executor/fft.h:32-32](), [xla/stream_executor/cuda/cuda_executor.h:114-116]()

## Command Buffers

Modern GPUs support "Command Buffers" (or Graphs), which allow a sequence of operations to be recorded once and executed multiple times with low overhead. The HAL abstracts this via `CommandBuffer` and its platform-specific implementations like `CudaCommandBuffer`.

**Sources:** [xla/stream_executor/command_buffer.h:36-36](), [xla/stream_executor/cuda/cuda_command_buffer.h:43-43](), [xla/stream_executor/gpu/gpu_command_buffer.h:39-39]()

---

# Page: StreamExecutor Interface

# StreamExecutor Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/backends/gpu/transforms/cudnn_norm_rewriter.cc](xla/backends/gpu/transforms/cudnn_norm_rewriter.cc)
- [xla/backends/gpu/transforms/cudnn_norm_rewriter_test.cc](xla/backends/gpu/transforms/cudnn_norm_rewriter_test.cc)
- [xla/service/algorithm_util.cc](xla/service/algorithm_util.cc)
- [xla/service/algorithm_util.h](xla/service/algorithm_util.h)
- [xla/service/change_op_data_type.h](xla/service/change_op_data_type.h)
- [xla/service/cpu/cpu_float_support.h](xla/service/cpu/cpu_float_support.h)
- [xla/service/cpu/cpu_float_support_test.cc](xla/service/cpu/cpu_float_support_test.cc)
- [xla/service/cpu/onednn_float_support.h](xla/service/cpu/onednn_float_support.h)
- [xla/service/cpu_gpu_shape_verifier_test.cc](xla/service/cpu_gpu_shape_verifier_test.cc)
- [xla/service/generic_transfer_manager_test.cc](xla/service/generic_transfer_manager_test.cc)
- [xla/service/gpu/model/gpu_collective_performance_model.cc](xla/service/gpu/model/gpu_collective_performance_model.cc)
- [xla/service/gpu/model/gpu_collective_performance_model.h](xla/service/gpu/model/gpu_collective_performance_model.h)
- [xla/stream_executor/BUILD](xla/stream_executor/BUILD)
- [xla/stream_executor/bit_pattern_test.cc](xla/stream_executor/bit_pattern_test.cc)
- [xla/stream_executor/blas.h](xla/stream_executor/blas.h)
- [xla/stream_executor/command_buffer.cc](xla/stream_executor/command_buffer.cc)
- [xla/stream_executor/command_buffer.h](xla/stream_executor/command_buffer.h)
- [xla/stream_executor/command_buffer_test.cc](xla/stream_executor/command_buffer_test.cc)
- [xla/stream_executor/cuda/BUILD](xla/stream_executor/cuda/BUILD)
- [xla/stream_executor/cuda/cuda_command_buffer.cc](xla/stream_executor/cuda/cuda_command_buffer.cc)
- [xla/stream_executor/cuda/cuda_command_buffer.h](xla/stream_executor/cuda/cuda_command_buffer.h)
- [xla/stream_executor/cuda/cuda_dnn.cc](xla/stream_executor/cuda/cuda_dnn.cc)
- [xla/stream_executor/cuda/cuda_dnn.h](xla/stream_executor/cuda/cuda_dnn.h)
- [xla/stream_executor/cuda/cuda_executor.cc](xla/stream_executor/cuda/cuda_executor.cc)
- [xla/stream_executor/cuda/cuda_executor.h](xla/stream_executor/cuda/cuda_executor.h)
- [xla/stream_executor/cuda/cuda_executor_multigpu_test.cc](xla/stream_executor/cuda/cuda_executor_multigpu_test.cc)
- [xla/stream_executor/cuda/cuda_executor_test.cc](xla/stream_executor/cuda/cuda_executor_test.cc)
- [xla/stream_executor/cuda/cuda_vmm_allocator.cc](xla/stream_executor/cuda/cuda_vmm_allocator.cc)
- [xla/stream_executor/cuda/cuda_vmm_allocator.h](xla/stream_executor/cuda/cuda_vmm_allocator.h)
- [xla/stream_executor/cuda/cuda_vmm_allocator_multigpu_test.cc](xla/stream_executor/cuda/cuda_vmm_allocator_multigpu_test.cc)
- [xla/stream_executor/cuda/cuda_vmm_allocator_test.cc](xla/stream_executor/cuda/cuda_vmm_allocator_test.cc)
- [xla/stream_executor/cuda/cudnn_api_wrappers.cc](xla/stream_executor/cuda/cudnn_api_wrappers.cc)
- [xla/stream_executor/cuda/cudnn_api_wrappers.h](xla/stream_executor/cuda/cudnn_api_wrappers.h)
- [xla/stream_executor/cuda/cudnn_api_wrappers_test.cc](xla/stream_executor/cuda/cudnn_api_wrappers_test.cc)
- [xla/stream_executor/device_address_handle_test.cc](xla/stream_executor/device_address_handle_test.cc)
- [xla/stream_executor/device_description.cc](xla/stream_executor/device_description.cc)
- [xla/stream_executor/device_description.h](xla/stream_executor/device_description.h)
- [xla/stream_executor/device_description.proto](xla/stream_executor/device_description.proto)
- [xla/stream_executor/device_description_test.cc](xla/stream_executor/device_description_test.cc)
- [xla/stream_executor/dnn.cc](xla/stream_executor/dnn.cc)
- [xla/stream_executor/dnn.h](xla/stream_executor/dnn.h)
- [xla/stream_executor/dnn_test.cc](xla/stream_executor/dnn_test.cc)
- [xla/stream_executor/executor_cache.cc](xla/stream_executor/executor_cache.cc)
- [xla/stream_executor/executor_cache.h](xla/stream_executor/executor_cache.h)
- [xla/stream_executor/executor_cache_test.cc](xla/stream_executor/executor_cache_test.cc)
- [xla/stream_executor/gpu/BUILD](xla/stream_executor/gpu/BUILD)
- [xla/stream_executor/gpu/context_map.h](xla/stream_executor/gpu/context_map.h)
- [xla/stream_executor/gpu/gpu_command_buffer.cc](xla/stream_executor/gpu/gpu_command_buffer.cc)
- [xla/stream_executor/gpu/gpu_command_buffer.h](xla/stream_executor/gpu/gpu_command_buffer.h)
- [xla/stream_executor/gpu/gpu_command_buffer_test.cc](xla/stream_executor/gpu/gpu_command_buffer_test.cc)
- [xla/stream_executor/gpu/gpu_cudamallocasync_allocator.cc](xla/stream_executor/gpu/gpu_cudamallocasync_allocator.cc)
- [xla/stream_executor/gpu/gpu_executor.h](xla/stream_executor/gpu/gpu_executor.h)
- [xla/stream_executor/kernel_args_packing_spec.cc](xla/stream_executor/kernel_args_packing_spec.cc)
- [xla/stream_executor/kernel_args_packing_spec.h](xla/stream_executor/kernel_args_packing_spec.h)
- [xla/stream_executor/kernel_args_packing_spec.proto](xla/stream_executor/kernel_args_packing_spec.proto)
- [xla/stream_executor/kernel_args_packing_spec_test.cc](xla/stream_executor/kernel_args_packing_spec_test.cc)
- [xla/stream_executor/lazy_op_runner.h](xla/stream_executor/lazy_op_runner.h)
- [xla/stream_executor/memory_reservation.cc](xla/stream_executor/memory_reservation.cc)
- [xla/stream_executor/module_spec.h](xla/stream_executor/module_spec.h)
- [xla/stream_executor/rocm/BUILD](xla/stream_executor/rocm/BUILD)
- [xla/stream_executor/rocm/cub_sort_kernel_rocm.cc](xla/stream_executor/rocm/cub_sort_kernel_rocm.cc)
- [xla/stream_executor/rocm/cub_sort_kernel_rocm.h](xla/stream_executor/rocm/cub_sort_kernel_rocm.h)
- [xla/stream_executor/rocm/cub_sort_kernel_rocm_impl.cu.cc](xla/stream_executor/rocm/cub_sort_kernel_rocm_impl.cu.cc)
- [xla/stream_executor/rocm/rocm_command_buffer.cc](xla/stream_executor/rocm/rocm_command_buffer.cc)
- [xla/stream_executor/rocm/rocm_command_buffer.h](xla/stream_executor/rocm/rocm_command_buffer.h)
- [xla/stream_executor/rocm/rocm_compute_capability.h](xla/stream_executor/rocm/rocm_compute_capability.h)
- [xla/stream_executor/rocm/rocm_compute_capability_test.cc](xla/stream_executor/rocm/rocm_compute_capability_test.cc)
- [xla/stream_executor/rocm/rocm_dnn.cc](xla/stream_executor/rocm/rocm_dnn.cc)
- [xla/stream_executor/rocm/rocm_dnn.h](xla/stream_executor/rocm/rocm_dnn.h)
- [xla/stream_executor/rocm/rocm_executor.cc](xla/stream_executor/rocm/rocm_executor.cc)
- [xla/stream_executor/rocm/rocm_executor.h](xla/stream_executor/rocm/rocm_executor.h)
- [xla/stream_executor/rocm/rocm_stream.h](xla/stream_executor/rocm/rocm_stream.h)
- [xla/stream_executor/scoped_module_handle_test.cc](xla/stream_executor/scoped_module_handle_test.cc)
- [xla/stream_executor/scratch_allocator.h](xla/stream_executor/scratch_allocator.h)
- [xla/stream_executor/stream.cc](xla/stream_executor/stream.cc)
- [xla/stream_executor/stream.h](xla/stream_executor/stream.h)
- [xla/stream_executor/stream_common.cc](xla/stream_executor/stream_common.cc)
- [xla/stream_executor/stream_executor.cc](xla/stream_executor/stream_executor.cc)
- [xla/stream_executor/stream_executor.h](xla/stream_executor/stream_executor.h)
- [xla/stream_executor/stream_executor_common.cc](xla/stream_executor/stream_executor_common.cc)
- [xla/stream_executor/stream_executor_test.cc](xla/stream_executor/stream_executor_test.cc)
- [xla/stream_executor/stream_test.cc](xla/stream_executor/stream_test.cc)
- [xla/stream_executor/sycl/BUILD](xla/stream_executor/sycl/BUILD)
- [xla/stream_executor/sycl/sycl_context.cc](xla/stream_executor/sycl/sycl_context.cc)
- [xla/stream_executor/sycl/sycl_context.h](xla/stream_executor/sycl/sycl_context.h)
- [xla/stream_executor/sycl/sycl_context_test.cc](xla/stream_executor/sycl/sycl_context_test.cc)
- [xla/stream_executor/sycl/sycl_event.cc](xla/stream_executor/sycl/sycl_event.cc)
- [xla/stream_executor/sycl/sycl_event.h](xla/stream_executor/sycl/sycl_event.h)
- [xla/stream_executor/sycl/sycl_event_test.cc](xla/stream_executor/sycl/sycl_event_test.cc)
- [xla/stream_executor/sycl/sycl_executor.cc](xla/stream_executor/sycl/sycl_executor.cc)
- [xla/stream_executor/sycl/sycl_executor.h](xla/stream_executor/sycl/sycl_executor.h)
- [xla/stream_executor/sycl/sycl_executor_test.cc](xla/stream_executor/sycl/sycl_executor_test.cc)
- [xla/stream_executor/sycl/sycl_gpu_runtime.cc](xla/stream_executor/sycl/sycl_gpu_runtime.cc)
- [xla/stream_executor/sycl/sycl_gpu_runtime.h](xla/stream_executor/sycl/sycl_gpu_runtime.h)
- [xla/stream_executor/sycl/sycl_gpu_runtime_test.cc](xla/stream_executor/sycl/sycl_gpu_runtime_test.cc)
- [xla/stream_executor/sycl/sycl_kernel.cc](xla/stream_executor/sycl/sycl_kernel.cc)
- [xla/stream_executor/sycl/sycl_kernel.h](xla/stream_executor/sycl/sycl_kernel.h)
- [xla/stream_executor/sycl/sycl_platform.cc](xla/stream_executor/sycl/sycl_platform.cc)
- [xla/stream_executor/sycl/sycl_platform.h](xla/stream_executor/sycl/sycl_platform.h)
- [xla/stream_executor/sycl/sycl_platform_test.cc](xla/stream_executor/sycl/sycl_platform_test.cc)
- [xla/stream_executor/sycl/sycl_stream.cc](xla/stream_executor/sycl/sycl_stream.cc)
- [xla/stream_executor/sycl/sycl_stream.h](xla/stream_executor/sycl/sycl_stream.h)
- [xla/stream_executor/sycl/sycl_stream_test.cc](xla/stream_executor/sycl/sycl_stream_test.cc)
- [xla/stream_executor/sycl/sycl_timer.cc](xla/stream_executor/sycl/sycl_timer.cc)
- [xla/stream_executor/sycl/sycl_timer.h](xla/stream_executor/sycl/sycl_timer.h)
- [xla/stream_executor/sycl/sycl_timer_test.cc](xla/stream_executor/sycl/sycl_timer_test.cc)

</details>



The StreamExecutor interface provides a unified, platform-agnostic abstraction layer for executing computational kernels on different hardware accelerators (GPUs, CPUs). It encapsulates device-specific operations such as memory management, kernel loading, stream execution, and event synchronization behind a common API.

For information about memory management details, see [Device Memory Management](#5.2). For runtime systems built on top of StreamExecutor, see [Runtime Systems (PjRT and IFRT)](#6).

## Architecture Overview

StreamExecutor follows a platform abstraction pattern where a common interface (`StreamExecutor`) is implemented by platform-specific executors. The hierarchy provides GPU-specific functionality through `GpuExecutor`, with concrete implementations for CUDA, ROCm, and SYCL platforms.

**StreamExecutor Class Hierarchy**

```mermaid
classDiagram
    class StreamExecutor {
        <<abstract>>
        +Init() Status
        +LoadKernel(spec) Kernel
        +CreateStream() Stream
        +CreateEvent() Event
        +Allocate(size) DeviceAddressBase
        +SynchronousMemcpy()
        +AsBlas() BlasSupport
        +AsDnn() DnnSupport
        +AsFft() FftSupport
    }
    
    class StreamExecutorCommon {
        +device_ordinal() int
        +platform() Platform
        +CreateDeviceDescription()
    }
    
    class GpuExecutor {
        <<abstract>>
        #context_ Context
        #alive_gpu_streams_ map
        #loaded_kernels_ map
        +Init() Status
        +EnablePeerAccessTo()
        +CanEnablePeerAccessTo()
    }
    
    class CudaExecutor {
        -cuda_context_ CudaContext
        -numa_node_ int
        +CreateDeviceDescription()
        +LoadModule(spec) ModuleHandle
        +GetCudaKernel()
        +CreateMulticastMemory()
    }
    
    class RocmExecutor {
        -rocm_context_ RocmContext
        -device_ hipDevice_t
        +CreateDeviceDescription()
        +LoadModule(spec) ModuleHandle
    }

    class SyclExecutor {
        -context_ SyclContext
        +CreateDeviceDescription()
        +CreateStream()
    }
    
    StreamExecutor <|-- StreamExecutorCommon
    StreamExecutorCommon <|-- GpuExecutor
    GpuExecutor <|-- CudaExecutor
    GpuExecutor <|-- RocmExecutor
    GpuExecutor <|-- SyclExecutor
```

Sources: [xla/stream_executor/stream_executor.h:60-548](), [xla/stream_executor/gpu/gpu_executor.h:34-56](), [xla/stream_executor/cuda/cuda_executor.h:72-196](), [xla/stream_executor/rocm/rocm_executor.h:17-139](), [xla/stream_executor/sycl/sycl_executor.h:34-110]()

## Core StreamExecutor Interface

The `StreamExecutor` abstract class defines the primary interface for device interaction. Key responsibilities include device initialization, kernel management, memory operations, and plugin access.

**Key Interface Methods**

| Method Category | Primary Methods | Description |
|----------------|----------------|-------------|
| **Initialization** | `Init()` | Initialize the executor and underlying device context |
| **Kernel Management** | `LoadKernel(KernelLoaderSpec)` | Load a kernel from various sources (PTX, CUBIN, HSACO, SYCL kernel) |
| | `UnloadKernel(Kernel*)` | Unload and release kernel resources |
| | `LoadModule(MultiModuleLoaderSpec)` | Load a module containing multiple kernels |
| **Stream Operations** | `CreateStream(priority)` | Create an execution stream with optional priority |
| | `DeallocateStream(Stream*)` | Release stream resources |
| | `FindAllocatedStream(void*)` | Find stream by underlying platform handle |
| **Event Operations** | `CreateEvent()` | Create a synchronization event |
| **Memory Management** | `Allocate(size, memory_space)` | Allocate device memory |
| | `Deallocate(DeviceAddressBase*)` | Free device memory |
| | `HostMemoryAllocate(size)` | Allocate pinned host memory |
| | `SynchronousMemcpy()` | Synchronous host-device memory transfer |
| | `GetPointerMemorySpace(ptr)` | Query memory space of a pointer |
| **Device Queries** | `CreateDeviceDescription()` | Get device capabilities and properties |
| | `DeviceMemoryUsage()` | Query free and total device memory |
| | `GetSymbol()` | Retrieve global/constant symbol from module |
| **Plugin Access** | `AsBlas()`, `AsDnn()`, `AsFft()` | Access specialized library support |

Sources: [xla/stream_executor/stream_executor.h:62-361]()

**StreamExecutor Initialization Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Platform
    participant Executor as StreamExecutor
    participant Context
    participant Device
    
    Client->>Platform: ExecutorForDevice(ordinal)
    Platform->>Executor: Create executor instance
    Platform->>Executor: Init()
    Executor->>Context: Create context
    Context->>Device: Initialize device
    Device-->>Context: Device handle
    Context-->>Executor: Context ready
    Executor->>Executor: Initialize plugin registry
    Executor->>Executor: CreateDeviceDescription()
    Executor-->>Platform: Initialized executor
    Platform-->>Client: StreamExecutor*
```

Sources: [xla/stream_executor/stream_executor.h:73-76](), [xla/stream_executor/cuda/cuda_executor.cc:657-819]()

## Platform-Specific Implementations

### CudaExecutor Implementation

`CudaExecutor` implements StreamExecutor for NVIDIA GPUs using the CUDA driver API. It manages CUDA contexts, loads kernels from various formats, and provides NVIDIA-specific features like TMA (Tensor Memory Accelerator).

**CudaExecutor Key Components**

```mermaid
graph TB
    CudaExecutor["CudaExecutor"]
    CudaContext["CudaContext<br/>(wraps CUcontext)"]
    ModuleCache["Module Cache<br/>gpu_binary_to_module_"]
    KernelCache["Kernel Cache<br/>loaded_kernels_"]
    StreamMap["Stream Map<br/>alive_gpu_streams_"]
    MemoryAllocator["CudaMemoryAllocator"]
    
    CudaExecutor --> CudaContext
    CudaExecutor --> ModuleCache
    CudaExecutor --> KernelCache
    CudaExecutor --> StreamMap
    CudaExecutor --> MemoryAllocator
    
    ModuleCache --> LoadPtx["LoadPtx()<br/>PTX JIT compilation"]
    ModuleCache --> LoadCubin["LoadCubin()<br/>Binary loading"]
    
    KernelCache --> GetModuleFunction["GetModuleFunction()<br/>Retrieve CUfunction"]
```

Sources: [xla/stream_executor/cuda/cuda_executor.h:72-196](), [xla/stream_executor/cuda/cuda_executor.cc:145-221]()

**CUDA Kernel Loading Process**

The kernel loading process handles multiple input formats and manages module lifecycle. For PTX loading, XLA uses a dedicated `GetDriverExecutor` thread pool to avoid stack overflow in limited-stack environments.

```mermaid
sequenceDiagram
    participant Client
    participant CudaExecutor
    participant DriverExecutor as GetDriverExecutor
    participant CUDA as CUDA Driver API
    participant Cache
    
    Client->>CudaExecutor: LoadKernel(spec)
    
    alt InProcessSymbol
        CudaExecutor->>CudaExecutor: Create kernel from symbol
    else CudaPtxInMemory
        CudaExecutor->>Cache: Check gpu_binary_to_module_
        alt Cache miss
            CudaExecutor->>DriverExecutor: Schedule on thread pool
            DriverExecutor->>CUDA: cuModuleLoadDataEx(ptx)
            Note over CUDA: PTX JIT compilation
            CUDA-->>DriverExecutor: CUmodule
            DriverExecutor-->>CudaExecutor: module
            CudaExecutor->>Cache: Store module
        end
        CudaExecutor->>CUDA: cuModuleGetFunction(module, name)
        CUDA-->>CudaExecutor: CUfunction
    else CudaCubinInMemory
        CudaExecutor->>CUDA: cuModuleLoadFatBinary(cubin)
        CUDA-->>CudaExecutor: CUmodule
        CudaExecutor->>CUDA: cuModuleGetFunction(module, name)
        CUDA-->>CudaExecutor: CUfunction
    end
    
    CudaExecutor->>CudaExecutor: Create CudaKernel wrapper
    CudaExecutor-->>Client: unique_ptr<Kernel>
```

Sources: [xla/stream_executor/cuda/cuda_executor.cc:137-283](), [xla/stream_executor/cuda/cuda_executor.cc:820-1011]()

### RocmExecutor Implementation

`RocmExecutor` provides the ROCm/HIP implementation for AMD GPUs, parallel to `CudaExecutor` but using HIP APIs.

**RocmExecutor Structure**

```mermaid
graph TB
    RocmExecutor["RocmExecutor"]
    RocmContext["RocmContext<br/>(wraps hipCtx_t)"]
    Device["hipDevice_t"]
    Modules["in_memory_modules_<br/>Loaded modules"]
    
    RocmExecutor --> RocmContext
    RocmExecutor --> Device
    RocmExecutor --> Modules
    
    Modules --> LoadHsaco["LoadHsaco()<br/>Load HSACO binary"]
    Modules --> GetModuleFunction["GetModuleFunction()<br/>hipModuleGetFunction"]
```

Sources: [xla/stream_executor/rocm/rocm_executor.h:17-139](), [xla/stream_executor/rocm/rocm_executor.cc:130-208]()

Key differences from CUDA implementation:
- Uses `hipModule_t` and `hipFunction_t` instead of CU equivalents [xla/stream_executor/rocm/rocm_executor.cc:143-176]().
- Loads HSACO (Heterogeneous System Architecture Code Object) binaries [xla/stream_executor/rocm/rocm_executor.cc:139-162]().
- Architecture naming uses GCN/CDNA identifiers (e.g., `gfx90a`, `gfx942`) [xla/stream_executor/rocm/rocm_compute_capability.h:27-38]().

### SyclExecutor Implementation

`SyclExecutor` supports Intel GPUs and other SYCL-compliant hardware via the oneAPI runtime.

| SYCL Component | Implementation |
|---|---|
| **Context** | `SyclContext` wrapping `sycl::context` |
| **Stream** | `SyclStream` wrapping `sycl::queue` |
| **Event** | `SyclEvent` wrapping `sycl::event` |
| **Kernel** | `SyclKernel` wrapping `sycl::kernel` |

Sources: [xla/stream_executor/sycl/sycl_executor.h:34-110](), [xla/stream_executor/sycl/sycl_stream.h:32-60]()

## Kernel Loading and Management

The kernel loading system supports multiple input formats through `KernelLoaderSpec`.

**Kernel Loader Specification Types**

```mermaid
graph LR
    KernelLoaderSpec["KernelLoaderSpec"]
    
    KernelLoaderSpec --> InProcessSymbol["InProcessSymbol<br/>void* symbol"]
    KernelLoaderSpec --> CudaPtx["CudaPtxInMemory<br/>string_view ptx"]
    KernelLoaderSpec --> CudaCubin["CudaCubinInMemory<br/>Span&lt;uint8_t&gt; cubin"]
    KernelLoaderSpec --> Hsaco["RocmHsacoInMemory<br/>Span&lt;uint8_t&gt; hsaco"]
    
    InProcessSymbol --> Factory1["CreateInProcessSymbolSpec()"]
    CudaPtx --> Factory2["CreateCudaPtxInMemorySpec()"]
    CudaCubin --> Factory3["CreateCudaCubinInMemorySpec()"]
```

Sources: [xla/stream_executor/kernel_spec.h:62-148](), [xla/stream_executor/kernel_spec.cc:37-78]()

## Stream Management and Command Buffers

Streams represent asynchronous execution queues. Modern StreamExecutor also supports `CommandBuffer`, allowing graph-based execution which reduces host-side launch overhead.

**Command Buffer Lifecycle (CUDA)**

```mermaid
sequenceDiagram
    participant Client
    participant CudaExecutor
    participant CudaCB as CudaCommandBuffer
    participant Driver as CUDA Graph API
    
    Client->>CudaExecutor: CreateCommandBuffer(mode)
    CudaExecutor->>Driver: cuGraphCreate()
    CudaExecutor-->>Client: unique_ptr<CommandBuffer>
    
    Client->>CudaCB: LaunchKernel(kernel, args)
    CudaCB->>Driver: cuGraphAddKernelNode()
    
    Client->>CudaCB: Finalize()
    CudaCB->>Driver: cuGraphInstantiate()
    
    Client->>Stream: Submit(command_buffer)
    Stream->>Driver: cuGraphLaunch()
```

Sources: [xla/stream_executor/cuda/cuda_command_buffer.cc:62-134](), [xla/stream_executor/command_buffer.h:55-140]()

## Event Synchronization

Events mark points in stream execution and enable synchronization between streams and between host and device.

**Event Operations**

| Operation | Implementation |
|---|---|
| `RecordEvent` | Enqueues a marker in a stream. [xla/stream_executor/stream.h:276-281]() |
| `WaitFor` | Makes a stream wait until an event is signaled. [xla/stream_executor/stream.h:288-293]() |
| `PollForStatus` | Queries the status of an event from the host. [xla/stream_executor/event.h:38-42]() |

Sources: [xla/stream_executor/event.h:31-47](), [xla/stream_executor/stream.h:276-293]()

## Device Description and Capability

The `DeviceDescription` class provides a unified view of hardware characteristics, queried during `StreamExecutor::Init`.

| Property | CUDA Implementation | ROCm Implementation |
|---|---|---|
| **Compute Capability** | `CudaComputeCapability` (e.g., 8.0) | `RocmComputeCapability` (e.g., gfx90a) |
| **Memory Size** | `cuDeviceTotalMem` | `hipDeviceGetLimit` |
| **Core Count** | `CU_DEVICE_ATTRIBUTE_MULTIPROCESSOR_COUNT` | `hipDeviceAttributeMultiprocessorCount` |
| **Shared Memory** | `CU_DEVICE_ATTRIBUTE_MAX_SHARED_MEMORY_PER_BLOCK` | `hipDeviceAttributeMaxSharedMemoryPerBlock` |

Sources: [xla/stream_executor/device_description.h:47-320](), [xla/stream_executor/cuda/cuda_executor.cc:1030-1324](), [xla/stream_executor/rocm/rocm_executor.cc:380-550]()

## Plugin Architecture

StreamExecutor provides specialized functionality through plugin interfaces for common GPU operations.

**Plugin System**

```mermaid
graph TB
    StreamExecutor["StreamExecutor"]
    
    StreamExecutor --> Blas["AsBlas()<br/>BlasSupport*"]
    StreamExecutor --> Dnn["AsDnn()<br/>DnnSupport*"]
    StreamExecutor --> Fft["AsFft()<br/>FftSupport*"]
    
    Blas --> CuBLAS["CudaBlas<br/>cuBLAS implementation"]
    Dnn --> CuDNN["CudaDnn<br/>cuDNN implementation"]
    Fft --> CuFFT["CudaFft<br/>cuFFT implementation"]
```

Sources: [xla/stream_executor/stream_executor.h:273-293](), [xla/stream_executor/cuda/cuda_executor.cc:1774-1794](), [xla/stream_executor/cuda/cuda_dnn.cc:113-160]()

---

# Page: Device Memory Management

# Device Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/service/algorithm_util.cc](xla/service/algorithm_util.cc)
- [xla/service/algorithm_util.h](xla/service/algorithm_util.h)
- [xla/service/buffer_assignment.cc](xla/service/buffer_assignment.cc)
- [xla/service/buffer_assignment.h](xla/service/buffer_assignment.h)
- [xla/service/buffer_assignment.proto](xla/service/buffer_assignment.proto)
- [xla/service/buffer_assignment_test.cc](xla/service/buffer_assignment_test.cc)
- [xla/service/change_op_data_type.h](xla/service/change_op_data_type.h)
- [xla/service/cpu/cpu_float_support.h](xla/service/cpu/cpu_float_support.h)
- [xla/service/cpu/cpu_float_support_test.cc](xla/service/cpu/cpu_float_support_test.cc)
- [xla/service/cpu/onednn_float_support.h](xla/service/cpu/onednn_float_support.h)
- [xla/service/cpu_gpu_shape_verifier_test.cc](xla/service/cpu_gpu_shape_verifier_test.cc)
- [xla/service/dump.cc](xla/service/dump.cc)
- [xla/service/dump.h](xla/service/dump.h)
- [xla/service/dump_options.cc](xla/service/dump_options.cc)
- [xla/service/dump_options.h](xla/service/dump_options.h)
- [xla/service/dump_test.cc](xla/service/dump_test.cc)
- [xla/service/generic_transfer_manager_test.cc](xla/service/generic_transfer_manager_test.cc)
- [xla/service/gpu/model/gpu_collective_performance_model.cc](xla/service/gpu/model/gpu_collective_performance_model.cc)
- [xla/service/gpu/model/gpu_collective_performance_model.h](xla/service/gpu/model/gpu_collective_performance_model.h)
- [xla/service/heap_simulator/BUILD](xla/service/heap_simulator/BUILD)
- [xla/service/heap_simulator/free_chunks_manager.cc](xla/service/heap_simulator/free_chunks_manager.cc)
- [xla/service/heap_simulator/free_chunks_manager.h](xla/service/heap_simulator/free_chunks_manager.h)
- [xla/service/heap_simulator/free_chunks_manager_test.cc](xla/service/heap_simulator/free_chunks_manager_test.cc)
- [xla/service/heap_simulator/heap_simulator.cc](xla/service/heap_simulator/heap_simulator.cc)
- [xla/service/heap_simulator/heap_simulator.h](xla/service/heap_simulator/heap_simulator.h)
- [xla/service/heap_simulator/heap_simulator_test.cc](xla/service/heap_simulator/heap_simulator_test.cc)
- [xla/service/hlo_buffer.cc](xla/service/hlo_buffer.cc)
- [xla/service/hlo_buffer.h](xla/service/hlo_buffer.h)
- [xla/service/memory_space_assignment/BUILD](xla/service/memory_space_assignment/BUILD)
- [xla/service/memory_space_assignment/algorithm.cc](xla/service/memory_space_assignment/algorithm.cc)
- [xla/service/memory_space_assignment/algorithm.h](xla/service/memory_space_assignment/algorithm.h)
- [xla/service/memory_space_assignment/allocation.cc](xla/service/memory_space_assignment/allocation.cc)
- [xla/service/memory_space_assignment/allocation.h](xla/service/memory_space_assignment/allocation.h)
- [xla/service/memory_space_assignment/allocation_test.cc](xla/service/memory_space_assignment/allocation_test.cc)
- [xla/service/memory_space_assignment/allocation_value.h](xla/service/memory_space_assignment/allocation_value.h)
- [xla/service/memory_space_assignment/cost_analysis.cc](xla/service/memory_space_assignment/cost_analysis.cc)
- [xla/service/memory_space_assignment/cost_analysis.h](xla/service/memory_space_assignment/cost_analysis.h)
- [xla/service/memory_space_assignment/cost_analysis_test.cc](xla/service/memory_space_assignment/cost_analysis_test.cc)
- [xla/service/memory_space_assignment/memory_bound_loop_optimizer.cc](xla/service/memory_space_assignment/memory_bound_loop_optimizer.cc)
- [xla/service/memory_space_assignment/memory_bound_loop_optimizer_test.cc](xla/service/memory_space_assignment/memory_bound_loop_optimizer_test.cc)
- [xla/service/memory_space_assignment/memory_space_assignment.cc](xla/service/memory_space_assignment/memory_space_assignment.cc)
- [xla/service/memory_space_assignment/memory_space_assignment.h](xla/service/memory_space_assignment/memory_space_assignment.h)
- [xla/service/memory_space_assignment/memory_space_assignment_test.cc](xla/service/memory_space_assignment/memory_space_assignment_test.cc)
- [xla/service/memory_space_assignment/memory_space_assignment_test_base.h](xla/service/memory_space_assignment/memory_space_assignment_test_base.h)
- [xla/service/memory_space_assignment/options.h](xla/service/memory_space_assignment/options.h)
- [xla/service/memory_space_assignment/simulator.cc](xla/service/memory_space_assignment/simulator.cc)
- [xla/service/memory_space_assignment/simulator.h](xla/service/memory_space_assignment/simulator.h)
- [xla/service/memory_space_assignment/simulator_test.cc](xla/service/memory_space_assignment/simulator_test.cc)
- [xla/service/memory_space_assignment/testing_utils.h](xla/service/memory_space_assignment/testing_utils.h)
- [xla/service/riegeli_dump_writer.cc](xla/service/riegeli_dump_writer.cc)
- [xla/service/riegeli_dump_writer.h](xla/service/riegeli_dump_writer.h)
- [xla/service/riegeli_dump_writer_test.cc](xla/service/riegeli_dump_writer_test.cc)
- [xla/service/riegeli_file_writer_factory.h](xla/service/riegeli_file_writer_factory.h)
- [xla/service/riegeli_file_writer_factory_google.cc](xla/service/riegeli_file_writer_factory_google.cc)
- [xla/service/riegeli_file_writer_factory_oss.cc](xla/service/riegeli_file_writer_factory_oss.cc)
- [xla/stream_executor/cuda/BUILD](xla/stream_executor/cuda/BUILD)
- [xla/stream_executor/cuda/cuda_executor.cc](xla/stream_executor/cuda/cuda_executor.cc)
- [xla/stream_executor/cuda/cuda_executor.h](xla/stream_executor/cuda/cuda_executor.h)
- [xla/stream_executor/cuda/cuda_executor_multigpu_test.cc](xla/stream_executor/cuda/cuda_executor_multigpu_test.cc)
- [xla/stream_executor/cuda/cuda_executor_test.cc](xla/stream_executor/cuda/cuda_executor_test.cc)
- [xla/stream_executor/cuda/cuda_vmm_allocator.cc](xla/stream_executor/cuda/cuda_vmm_allocator.cc)
- [xla/stream_executor/cuda/cuda_vmm_allocator.h](xla/stream_executor/cuda/cuda_vmm_allocator.h)
- [xla/stream_executor/cuda/cuda_vmm_allocator_multigpu_test.cc](xla/stream_executor/cuda/cuda_vmm_allocator_multigpu_test.cc)
- [xla/stream_executor/cuda/cuda_vmm_allocator_test.cc](xla/stream_executor/cuda/cuda_vmm_allocator_test.cc)
- [xla/stream_executor/device_description.cc](xla/stream_executor/device_description.cc)
- [xla/stream_executor/device_description.h](xla/stream_executor/device_description.h)
- [xla/stream_executor/device_description.proto](xla/stream_executor/device_description.proto)
- [xla/stream_executor/device_description_test.cc](xla/stream_executor/device_description_test.cc)
- [xla/stream_executor/gpu/context_map.h](xla/stream_executor/gpu/context_map.h)
- [xla/stream_executor/gpu/gpu_cudamallocasync_allocator.cc](xla/stream_executor/gpu/gpu_cudamallocasync_allocator.cc)
- [xla/stream_executor/gpu/gpu_executor.h](xla/stream_executor/gpu/gpu_executor.h)
- [xla/stream_executor/rocm/BUILD](xla/stream_executor/rocm/BUILD)
- [xla/stream_executor/rocm/cub_sort_kernel_rocm.cc](xla/stream_executor/rocm/cub_sort_kernel_rocm.cc)
- [xla/stream_executor/rocm/cub_sort_kernel_rocm.h](xla/stream_executor/rocm/cub_sort_kernel_rocm.h)
- [xla/stream_executor/rocm/cub_sort_kernel_rocm_impl.cu.cc](xla/stream_executor/rocm/cub_sort_kernel_rocm_impl.cu.cc)
- [xla/stream_executor/rocm/rocm_compute_capability.h](xla/stream_executor/rocm/rocm_compute_capability.h)
- [xla/stream_executor/rocm/rocm_compute_capability_test.cc](xla/stream_executor/rocm/rocm_compute_capability_test.cc)
- [xla/stream_executor/rocm/rocm_executor.cc](xla/stream_executor/rocm/rocm_executor.cc)
- [xla/stream_executor/rocm/rocm_executor.h](xla/stream_executor/rocm/rocm_executor.h)
- [xla/stream_executor/rocm/rocm_stream.h](xla/stream_executor/rocm/rocm_stream.h)
- [xla/stream_executor/stream_executor.h](xla/stream_executor/stream_executor.h)

</details>



This document describes XLA's device memory management system, including memory space architecture, allocation strategies, and platform-specific implementations. It covers how XLA abstracts different types of memory (device memory, host memory, unified memory, P2P, and collective) and manages allocations across GPUs and CPUs through the StreamExecutor and HLO service layers.

---

## Memory Space Architecture

XLA organizes memory into **memory spaces**, which represent distinct regions of memory with different characteristics and access patterns. In the HLO IR, memory spaces are represented by "colors" (integers) within the `Shape` layout [xla/service/buffer_assignment.cc:180-196]().

### Memory Space Hierarchy

```mermaid
graph TB
    subgraph "Natural Language Space"
        HBM["High Bandwidth Memory"]
        Pinned["Pinned Host Memory"]
        VMM["Virtual Memory Space"]
    end

    subgraph "Code Entity Space"
        direction TB
        LBC["LogicalBuffer::Color (int)"]
        MSA["MemorySpaceAssignment"]
        SE_MS["stream_executor::MemorySpace (enum)"]
        BA["BufferAllocation"]
    end

    HBM -- "represented as color 0/3" --> LBC
    Pinned -- "represented as color 4" --> LBC
    LBC -- "assigned by" --> MSA
    BA -- "holds" --> LBC
    SE_MS -- "abstracts" --> HBM
```

**Memory Space Types by Color:**
| Color | Name | Usage |
| :--- | :--- | :--- |
| 0 | `default` | Default device memory (HBM/VRAM) [xla/service/buffer_assignment.cc:182-183]() |
| 1 | `vmem` | Vector memory (often for specialized accelerators) [xla/service/buffer_assignment.cc:184-185]() |
| 2 | `smem` | Shared memory / Scratchpad [xla/service/buffer_assignment.cc:186-187]() |
| 3 | `hbm` | High Bandwidth Memory [xla/service/buffer_assignment.cc:188-189]() |
| 4 | `host` | Host memory (pinned or unpinned) [xla/service/buffer_assignment.cc:190-191]() |
| 5 | `cmem` | Constant memory [xla/service/buffer_assignment.cc:192-193]() |

**Sources:** [xla/service/buffer_assignment.cc:180-196](), [xla/service/buffer_assignment.h:87-96](), [xla/stream_executor/cuda/cuda_executor.cc:123-162]()

---

## Memory Allocation Strategies

### Buffer Assignment and Heap Simulation

XLA performs static buffer assignment during compilation. The `BufferAssigner` uses a `HeapSimulator` to determine the offsets of `LogicalBuffer` objects within a larger `BufferAllocation` [xla/service/buffer_assignment.h:71-80]().

```mermaid
graph LR
    subgraph "Buffer Allocation Flow"
        HLO["HloModule"] --> Alias["HloAliasAnalysis"]
        Alias --> Dataflow["HloDataflowAnalysis"]
        Dataflow --> Assigner["BufferAssigner"]
        Assigner --> HeapSim["HeapSimulator"]
        HeapSim --> Result["BufferAssignmentProto"]
    end

    subgraph "Key Classes"
        BA_Class["BufferAllocation"]
        LB_Class["LogicalBuffer"]
        Chunk["HeapSimulator::Chunk"]
    end

    Assigner -- "creates" --> BA_Class
    BA_Class -- "contains" --> LB_Class
    LB_Class -- "mapped to" --> Chunk
```

**Allocation Properties:**
- **Thread-local:** Allocations used inside parallel contexts like `kMap` or `kReduce` [xla/service/buffer_assignment.h:101-107]().
- **Reusable:** Buffers with disjoint liveness can share the same memory offset [xla/service/buffer_assignment.h:110-117]().
- **Read-only:** Constant buffers or entry parameters not aliased with outputs [xla/service/buffer_assignment.h:121-127]().

**Sources:** [xla/service/buffer_assignment.h:71-177](), [xla/service/buffer_assignment.cc:127-144](), [xla/service/heap_simulator/heap_simulator.h:1-50]()

### Memory Space Assignment (MSA)

The `MemorySpaceAssignment` pass optimizes the placement of buffers between different memory tiers (e.g., moving frequent activations to fast `alternate` memory) [xla/service/memory_space_assignment/algorithm.h:17-65]().

**Key Algorithms:**
1.  **Prefetching:** Asynchronously moving a buffer from default to alternate memory before its use [xla/service/memory_space_assignment/algorithm.h:87-98]().
2.  **Eviction:** Moving a buffer back to default memory to free up space in alternate memory.
3.  **Repacking:** Using a `MemorySpaceAssignmentRepacker` to eliminate fragmentation in the alternate memory space [xla/service/memory_space_assignment/repacking.h:146-153]().

**Sources:** [xla/service/memory_space_assignment/algorithm.cc:123-148](), [xla/service/memory_space_assignment/repacking.h:146-153](), [xla/service/memory_space_assignment/memory_space_assignment_test_base.h:98-124]()

---

## Virtual Memory Management (VMM) and P2P

XLA supports advanced GPU memory features through the `CudaVmmAllocator`. This allows for physical memory to be mapped into a contiguous virtual address space, enabling features like dynamic resizing and peer-to-peer (P2P) access.

```mermaid
sequenceDiagram
    participant Executor as "CudaExecutor"
    participant VMM as "CudaVmmAllocator"
    participant Driver as "CUDA Driver API"

    Executor->>VMM: Allocate(size)
    VMM->>Driver: cuMemCreate (Physical Handle)
    VMM->>Driver: cuMemAddressReserve (Virtual Range)
    VMM->>Driver: cuMemMap (Map Physical to Virtual)
    VMM->>Driver: cuMemSetAccess (Set P2P Permissions)
    VMM-->>Executor: DeviceMemoryBase
```

**P2P Access:**
The `CudaExecutor` checks peer access capabilities via `CanAccessPeer` [xla/stream_executor/cuda/cuda_executor.cc:103-115](). When VMM is used, memory can be mapped into the address space of multiple GPUs simultaneously, allowing direct loads/stores across the NVLink/PCIe bus.

**Sources:** [xla/stream_executor/cuda/cuda_vmm_allocator.cc:1-100](), [xla/stream_executor/cuda/cuda_executor.cc:100-115]()

---

## Collective and Multicast Memory

For distributed workloads, XLA manages memory specifically for collective operations like `AllReduce`.

### Multicast Memory
Multicast memory allows a single write from one GPU to be visible to multiple peers in a clique. This is managed via the `multicast_memory.h` abstraction in the GPU backend [xla/stream_executor/gpu/multicast_memory.h:1-50]().

### Collective Allocators
- **CUDA:** `CudaExecutor` can create a `MemoryAllocator` for `MemorySpace::kCollective` [xla/stream_executor/cuda/cuda_executor_test.cc:150-162]().
- **Unified Memory:** Supports `MemorySpace::kUnified` (Managed Memory) which allows the driver to migrate pages between host and device automatically [xla/stream_executor/cuda/cuda_executor_test.cc:123-135]().

**Allocator Types in StreamExecutor:**
| Memory Space | Allocator Class |
| :--- | :--- |
| `kDefault` | `CudaDeviceAllocator` [xla/stream_executor/cuda/cuda_executor.cc:66]() |
| `kHost` | `CudaHostAllocator` [xla/stream_executor/cuda/cuda_executor.cc:68]() |
| `kUnified` | `CudaUnifiedAllocator` [xla/stream_executor/cuda/cuda_executor.cc:74]() |
| `kVmm` | `CudaVmmAllocator` [xla/stream_executor/cuda/cuda_executor.cc:76]() |

**Sources:** [xla/stream_executor/cuda/cuda_executor.cc:60-90](), [xla/stream_executor/cuda/cuda_executor_test.cc:123-162](), [xla/stream_executor/gpu/multicast_memory.h:1-50]()

---

## Implementation Details: GPU vs ROCm

Both CUDA and ROCm backends implement the `GpuExecutor` interface but use their respective driver APIs for memory management.

- **CUDA:** Uses `cuMemAlloc`, `cuMemFree`, and the VMM API (`cuMemCreate`, etc.) [xla/stream_executor/cuda/cuda_executor.cc:146-165]().
- **ROCm:** Uses `hipMalloc` and `hipFree`. It also supports XGMI topology for peer access [xla/stream_executor/rocm/rocm_executor.cc:130-140]().

**Memory Diagnostics:**
The `CudaDiagnostics` and `RocmDiagnostics` classes provide utilities to log memory pressure, driver versions, and bus information (e.g., PCIe bandwidth) to help debug OOM issues [xla/stream_executor/cuda/cuda_diagnostics.cc:1-50](), [xla/stream_executor/rocm/rocm_executor.cc:131]().

**Sources:** [xla/stream_executor/cuda/cuda_executor.cc:1-100](), [xla/stream_executor/rocm/rocm_executor.cc:120-150](), [xla/stream_executor/cuda/cuda_diagnostics.h:1-30]()

---

# Page: Runtime Systems (PjRT and IFRT)

# Runtime Systems (PjRT and IFRT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/backends/cpu/nanort/BUILD](xla/backends/cpu/nanort/BUILD)
- [xla/backends/cpu/nanort/ifrt_client.cc](xla/backends/cpu/nanort/ifrt_client.cc)
- [xla/backends/cpu/nanort/ifrt_client.h](xla/backends/cpu/nanort/ifrt_client.h)
- [xla/backends/cpu/nanort/ifrt_client_test.cc](xla/backends/cpu/nanort/ifrt_client_test.cc)
- [xla/pjrt/BUILD](xla/pjrt/BUILD)
- [xla/pjrt/abstract_tracked_device_buffer.cc](xla/pjrt/abstract_tracked_device_buffer.cc)
- [xla/pjrt/abstract_tracked_device_buffer.h](xla/pjrt/abstract_tracked_device_buffer.h)
- [xla/pjrt/common_pjrt_client.cc](xla/pjrt/common_pjrt_client.cc)
- [xla/pjrt/common_pjrt_client.h](xla/pjrt/common_pjrt_client.h)
- [xla/pjrt/cpu/BUILD](xla/pjrt/cpu/BUILD)
- [xla/pjrt/cpu/cpu_client.cc](xla/pjrt/cpu/cpu_client.cc)
- [xla/pjrt/cpu/cpu_client.h](xla/pjrt/cpu/cpu_client.h)
- [xla/pjrt/cpu/cpu_client_test.cc](xla/pjrt/cpu/cpu_client_test.cc)
- [xla/pjrt/cpu/raw_buffer.cc](xla/pjrt/cpu/raw_buffer.cc)
- [xla/pjrt/cpu/raw_buffer.h](xla/pjrt/cpu/raw_buffer.h)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.cc](xla/pjrt/cpu/tracked_cpu_device_buffer.cc)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.h](xla/pjrt/cpu/tracked_cpu_device_buffer.h)
- [xla/pjrt/gpu/BUILD](xla/pjrt/gpu/BUILD)
- [xla/pjrt/gpu/se_gpu_pjrt_client.cc](xla/pjrt/gpu/se_gpu_pjrt_client.cc)
- [xla/pjrt/gpu/se_gpu_pjrt_client.h](xla/pjrt/gpu/se_gpu_pjrt_client.h)
- [xla/pjrt/gpu/se_gpu_pjrt_client_test.cc](xla/pjrt/gpu/se_gpu_pjrt_client_test.cc)
- [xla/pjrt/infer_dispatch_info.cc](xla/pjrt/infer_dispatch_info.cc)
- [xla/pjrt/infer_dispatch_info.h](xla/pjrt/infer_dispatch_info.h)
- [xla/pjrt/pjrt_c_api_client.h](xla/pjrt/pjrt_c_api_client.h)
- [xla/pjrt/pjrt_client.h](xla/pjrt/pjrt_client.h)
- [xla/pjrt/pjrt_stream_executor_client.cc](xla/pjrt/pjrt_stream_executor_client.cc)
- [xla/pjrt/pjrt_stream_executor_client.h](xla/pjrt/pjrt_stream_executor_client.h)
- [xla/pjrt/plugin/xla_cpu/cpu_client_options.h](xla/pjrt/plugin/xla_cpu/cpu_client_options.h)
- [xla/pjrt/plugin/xla_cpu/cpu_memory.h](xla/pjrt/plugin/xla_cpu/cpu_memory.h)
- [xla/pjrt/raw_buffer.cc](xla/pjrt/raw_buffer.cc)
- [xla/pjrt/raw_buffer.h](xla/pjrt/raw_buffer.h)
- [xla/pjrt/se_raw_buffer.cc](xla/pjrt/se_raw_buffer.cc)
- [xla/pjrt/se_raw_buffer.h](xla/pjrt/se_raw_buffer.h)
- [xla/pjrt/tracked_device_buffer.cc](xla/pjrt/tracked_device_buffer.cc)
- [xla/pjrt/tracked_device_buffer.h](xla/pjrt/tracked_device_buffer.h)
- [xla/python/compile_only_ifrt/BUILD](xla/python/compile_only_ifrt/BUILD)
- [xla/python/compile_only_ifrt/client.cc](xla/python/compile_only_ifrt/client.cc)
- [xla/python/compile_only_ifrt/client.h](xla/python/compile_only_ifrt/client.h)
- [xla/python/ifrt/BUILD](xla/python/ifrt/BUILD)
- [xla/python/ifrt/array_impl_test_lib.cc](xla/python/ifrt/array_impl_test_lib.cc)
- [xla/python/ifrt/attribute_map.cc](xla/python/ifrt/attribute_map.cc)
- [xla/python/ifrt/attribute_map.h](xla/python/ifrt/attribute_map.h)
- [xla/python/ifrt/attribute_map_test.cc](xla/python/ifrt/attribute_map_test.cc)
- [xla/python/ifrt/client.h](xla/python/ifrt/client.h)
- [xla/python/ifrt/compiler.h](xla/python/ifrt/compiler.h)
- [xla/python/ifrt/executable_serdes.h](xla/python/ifrt/executable_serdes.h)
- [xla/python/ifrt/memory.cc](xla/python/ifrt/memory.cc)
- [xla/python/ifrt/memory.h](xla/python/ifrt/memory.h)
- [xla/python/ifrt/mock.cc](xla/python/ifrt/mock.cc)
- [xla/python/ifrt/mock.h](xla/python/ifrt/mock.h)
- [xla/python/ifrt/serdes.cc](xla/python/ifrt/serdes.cc)
- [xla/python/ifrt/test_util.cc](xla/python/ifrt/test_util.cc)
- [xla/python/ifrt/test_util.h](xla/python/ifrt/test_util.h)
- [xla/python/ifrt/user_context.cc](xla/python/ifrt/user_context.cc)
- [xla/python/ifrt/user_context.h](xla/python/ifrt/user_context.h)
- [xla/python/ifrt/user_context_registry.cc](xla/python/ifrt/user_context_registry.cc)
- [xla/python/ifrt/user_context_registry.h](xla/python/ifrt/user_context_registry.h)
- [xla/python/ifrt/user_context_registry_test.cc](xla/python/ifrt/user_context_registry_test.cc)
- [xla/python/ifrt/user_context_status_util.cc](xla/python/ifrt/user_context_status_util.cc)
- [xla/python/ifrt/user_context_status_util.h](xla/python/ifrt/user_context_status_util.h)
- [xla/python/ifrt/user_context_status_util_test.cc](xla/python/ifrt/user_context_status_util_test.cc)
- [xla/python/ifrt/user_context_test.cc](xla/python/ifrt/user_context_test.cc)
- [xla/python/ifrt/user_context_test_util.h](xla/python/ifrt/user_context_test_util.h)
- [xla/python/ifrt/value.h](xla/python/ifrt/value.h)
- [xla/python/ifrt_proxy/client/array.h](xla/python/ifrt_proxy/client/array.h)
- [xla/python/ifrt_proxy/client/client.h](xla/python/ifrt_proxy/client/client.h)
- [xla/python/ifrt_proxy/client/compiler.h](xla/python/ifrt_proxy/client/compiler.h)
- [xla/python/ifrt_proxy/contrib/pathways/BUILD](xla/python/ifrt_proxy/contrib/pathways/BUILD)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator.proto](xla/python/ifrt_proxy/contrib/pathways/status_annotator.proto)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.cc](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.cc)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.h](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.h)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util_test.cc](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util_test.cc)
- [xla/python/ifrt_proxy/integration_tests/array_impl_test_tfrt_cpu.cc](xla/python/ifrt_proxy/integration_tests/array_impl_test_tfrt_cpu.cc)
- [xla/python/ifrt_proxy/integration_tests/client_impl_test_tfrt_cpu.cc](xla/python/ifrt_proxy/integration_tests/client_impl_test_tfrt_cpu.cc)
- [xla/python/ifrt_proxy/integration_tests/executable_impl_test_tfrt_cpu.cc](xla/python/ifrt_proxy/integration_tests/executable_impl_test_tfrt_cpu.cc)
- [xla/python/ifrt_proxy/integration_tests/remap_impl_test_tfrt_cpu.cc](xla/python/ifrt_proxy/integration_tests/remap_impl_test_tfrt_cpu.cc)
- [xla/python/ifrt_proxy/integration_tests/scoped_pjrt_cpu_via_proxy.h](xla/python/ifrt_proxy/integration_tests/scoped_pjrt_cpu_via_proxy.h)
- [xla/python/pjrt_ifrt/BUILD](xla/python/pjrt_ifrt/BUILD)
- [xla/python/pjrt_ifrt/basic_string_array.cc](xla/python/pjrt_ifrt/basic_string_array.cc)
- [xla/python/pjrt_ifrt/basic_string_array.h](xla/python/pjrt_ifrt/basic_string_array.h)
- [xla/python/pjrt_ifrt/basic_string_array_test.cc](xla/python/pjrt_ifrt/basic_string_array_test.cc)
- [xla/python/pjrt_ifrt/executable_metadata.proto](xla/python/pjrt_ifrt/executable_metadata.proto)
- [xla/python/pjrt_ifrt/pjrt_array.cc](xla/python/pjrt_ifrt/pjrt_array.cc)
- [xla/python/pjrt_ifrt/pjrt_array.h](xla/python/pjrt_ifrt/pjrt_array.h)
- [xla/python/pjrt_ifrt/pjrt_attribute_map_util.cc](xla/python/pjrt_ifrt/pjrt_attribute_map_util.cc)
- [xla/python/pjrt_ifrt/pjrt_attribute_map_util_test.cc](xla/python/pjrt_ifrt/pjrt_attribute_map_util_test.cc)
- [xla/python/pjrt_ifrt/pjrt_client.cc](xla/python/pjrt_ifrt/pjrt_client.cc)
- [xla/python/pjrt_ifrt/pjrt_client.h](xla/python/pjrt_ifrt/pjrt_client.h)
- [xla/python/pjrt_ifrt/pjrt_compiler.cc](xla/python/pjrt_ifrt/pjrt_compiler.cc)
- [xla/python/pjrt_ifrt/pjrt_compiler.h](xla/python/pjrt_ifrt/pjrt_compiler.h)
- [xla/python/pjrt_ifrt/pjrt_executable.cc](xla/python/pjrt_ifrt/pjrt_executable.cc)
- [xla/python/pjrt_ifrt/pjrt_executable.h](xla/python/pjrt_ifrt/pjrt_executable.h)
- [xla/python/pjrt_ifrt/pjrt_memory.cc](xla/python/pjrt_ifrt/pjrt_memory.cc)
- [xla/python/pjrt_ifrt/pjrt_tuple.cc](xla/python/pjrt_ifrt/pjrt_tuple.cc)
- [xla/python/pjrt_ifrt/pjrt_tuple.h](xla/python/pjrt_ifrt/pjrt_tuple.h)
- [xla/python/pjrt_ifrt/xla_compiler.h](xla/python/pjrt_ifrt/xla_compiler.h)
- [xla/python/pjrt_ifrt/xla_executable_impl_test_lib.cc](xla/python/pjrt_ifrt/xla_executable_impl_test_lib.cc)
- [xla/python/version.h](xla/python/version.h)

</details>



## Purpose and Scope

This document provides a high-level overview of the **PjRT (Portable Runtime)** and **IFRT (Interim Framework Runtime)** abstractions. These layers provide unified, framework-agnostic interfaces for executing compiled XLA programs across diverse hardware backends (GPU, CPU, TPU). They decouple frontends like JAX, PyTorch, and TensorFlow from backend-specific execution details, enabling portability and distributed scalability.

For detailed technical implementation details, see the child pages:
- [PjRT StreamExecutor Client](#6.1) — Common functionality for StreamExecutor-based implementations.
- [TFRT GPU Client](#6.2) — Asynchronous GPU operations using the TFRT event system.
- [CPU PjRT Client](#6.3) — Buffer management and execution scheduling for CPU.
- [Cross-Host Communication](#6.4) — Distributed collectives and multi-host coordination.
- [PjRT C API and Plugin System](#6.5) — Stable C ABI for hardware vendor plugins.
- [IFRT and Python Bindings](#6.6) — High-level ML runtime API and Python integration.

**Sources:** [xla/pjrt/pjrt_client.h:1-50](), [xla/python/ifrt/client.h:1-50]()

## System Architecture Overview

The runtime system is structured to bridge the gap between high-level framework requests and low-level hardware execution.

```mermaid
graph TB
    subgraph "Frontend & Bindings"
        Python["Python (JAX/IFRT)"]
        Nanobind["Nanobind Bindings"]
        PJRT_C_API["PjRT C API"]
    end
    
    subgraph "Runtime Abstractions"
        IFRT["IFRT (Framework Runtime)"]
        PjRtClient["PjRtClient (Portable Runtime)"]
    end
    
    subgraph "Client Implementations"
        PjRtSEClient["PjRtStreamExecutorClient"]
        PjRtCpuClient["PjRtCpuClient"]
        TfrtGpuClient["TfrtGpuClient"]
    end
    
    subgraph "Hardware Layer"
        SE["StreamExecutor"]
        TFRT["TFRT GPU Runtime"]
        CpuRuntime["CPU Runtime (Thunks)"]
    end

    Python --> Nanobind
    Nanobind --> IFRT
    IFRT --> PjRtClient
    PJRT_C_API --> PjRtClient
    
    PjRtClient --> PjRtSEClient
    PjRtClient --> PjRtCpuClient
    PjRtClient --> TfrtGpuClient
    
    PjRtSEClient --> SE
    TfrtGpuClient --> TFRT
    PjRtCpuClient --> CpuRuntime
```

**Sources:** [xla/pjrt/pjrt_client.h:62-100](), [xla/python/pjrt_ifrt/pjrt_client.h:30-60]()

## Core Runtime Entities

The following table maps the logical runtime concepts to their primary C++ class representations.

| Concept | PjRT Entity | IFRT Entity | Purpose |
| :--- | :--- | :--- | :--- |
| **Runtime Entry** | `PjRtClient` | `ifrt::Client` | Entry point for compilation and device management. |
| **Memory Buffer** | `PjRtBuffer` | `ifrt::Array` | Represents data on a device; manages lifecycle and ready states. |
| **Compiled Code** | `PjRtExecutable` | `ifrt::Executable` | A compiled program ready to be loaded or executed. |
| **Physical Unit** | `PjRtDevice` | `ifrt::Device` | Represents a hardware accelerator or CPU core. |
| **Address Space** | `PjRtMemorySpace` | `ifrt::MemorySpace` | Represents specific memory tiers (e.g., HBM, Pinned Host). |

**Sources:** [xla/pjrt/pjrt_client.h:127-146](), [xla/python/ifrt/client.h:25-80](), [xla/pjrt/pjrt_executable.h:1-50]()

## Client Hierarchy and Implementation

XLA provides several specialized client implementations based on the target hardware and execution model.

### PjRT Client Implementations
*   **PjRtStreamExecutorClient**: A base class for clients using the `StreamExecutor` abstraction. It handles multi-stream execution (compute, H2D, D2H) and uses `BufferSequencingEvent` for synchronization. For details, see [PjRT StreamExecutor Client](#6.1).
*   **TfrtGpuClient**: The modern GPU client that leverages the TensorFlow Runtime (TFRT) for asynchronous execution via `AsyncValue`. For details, see [TFRT GPU Client](#6.2).
*   **PjRtCpuClient**: A specialized client for host execution, managing its own thread pools and memory allocation via `CpuDeviceMemory::Allocator`. For details, see [CPU PjRT Client](#6.3).

**Sources:** [xla/pjrt/pjrt_stream_executor_client.h:92-110](), [xla/pjrt/cpu/cpu_client.h:86-110](), [xla/pjrt/gpu/se_gpu_pjrt_client.h:53-80]()

### IFRT (Interim Framework Runtime)
IFRT provides a higher-level abstraction than PjRT, specifically designed for framework needs like multi-device sharding and distributed arrays. It often wraps a `PjRtClient` implementation. For details, see [IFRT and Python Bindings](#6.6).

## Distributed Coordination and Collectives

For multi-node and multi-device execution, the runtime systems provide:
*   **Distributed Key-Value Store**: Used for bootstrapping and exchanging rendezvous information (e.g., NCCL Clique IDs).
*   **GPU Collectives**: Integration with NCCL/RCCL for operations like `AllReduce` and `AllGather`.
*   **CPU Collectives**: Host-based implementations for distributed CPU workloads.

For details, see [Cross-Host Communication](#6.4).

**Sources:** [xla/pjrt/distributed/key_value_store_interface.h:1-50](), [xla/pjrt/gpu/se_gpu_pjrt_client.cc:49-60]()

## Plugin System and C API

The PjRT C API allows third-party hardware vendors to implement XLA support without modifying the core XLA repository.
*   **Stable ABI**: Ensures compatibility between the XLA framework and external plugins.
*   **PjRtCApiClient**: A C++ wrapper that consumes these C-based plugins and exposes them as standard `PjRtClient` objects.

For details, see [PjRT C API and Plugin System](#6.5).

**Sources:** [xla/pjrt/pjrt_c_api_client.h:1-61](), [xla/pjrt/pjrt_abi_version.h:1-25]()

## Buffer Lifecycle and Memory Management

Runtime buffers transition through several states to enable asynchronous execution without host-side stalls.

```mermaid
graph LR
    subgraph "Buffer States"
        Allocated["Allocated (Raw Memory)"]
        Definition["Definition (Linearizing/Transferring)"]
        Ready["Ready (Compute Complete)"]
        Donated["Donated/Released"]
    end

    Allocated -->|"LinearizeInto()"| Definition
    Definition -->|"Ready Event Signal"| Ready
    Ready -->|"Execute(Donation)"| Donated
```

*   **`TrackedDeviceBuffer`**: Tracks when a buffer is valid on a specific stream.
*   **`AsyncValue`**: Used in modern clients to represent values that will be available in the future.
*   **`PjRtMemorySpace`**: Categorizes memory (e.g., `PinnedHostMemorySpace` vs `StreamExecutorGpuHbmMemorySpace`).

**Sources:** [xla/pjrt/tracked_device_buffer.h:1-60](), [xla/pjrt/common_pjrt_client.h:145-170](), [xla/pjrt/gpu/se_gpu_pjrt_client_test.cc:127-145]()

---

# Page: PjRT StreamExecutor Client

# PjRT StreamExecutor Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/pjrt/BUILD](xla/pjrt/BUILD)
- [xla/pjrt/abstract_tracked_device_buffer.cc](xla/pjrt/abstract_tracked_device_buffer.cc)
- [xla/pjrt/abstract_tracked_device_buffer.h](xla/pjrt/abstract_tracked_device_buffer.h)
- [xla/pjrt/common_pjrt_client.cc](xla/pjrt/common_pjrt_client.cc)
- [xla/pjrt/common_pjrt_client.h](xla/pjrt/common_pjrt_client.h)
- [xla/pjrt/compiled_memory_stats.h](xla/pjrt/compiled_memory_stats.h)
- [xla/pjrt/cpu/BUILD](xla/pjrt/cpu/BUILD)
- [xla/pjrt/cpu/cpu_client.cc](xla/pjrt/cpu/cpu_client.cc)
- [xla/pjrt/cpu/cpu_client.h](xla/pjrt/cpu/cpu_client.h)
- [xla/pjrt/cpu/cpu_client_test.cc](xla/pjrt/cpu/cpu_client_test.cc)
- [xla/pjrt/cpu/raw_buffer.cc](xla/pjrt/cpu/raw_buffer.cc)
- [xla/pjrt/cpu/raw_buffer.h](xla/pjrt/cpu/raw_buffer.h)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.cc](xla/pjrt/cpu/tracked_cpu_device_buffer.cc)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.h](xla/pjrt/cpu/tracked_cpu_device_buffer.h)
- [xla/pjrt/extensions/executable_metadata/BUILD](xla/pjrt/extensions/executable_metadata/BUILD)
- [xla/pjrt/extensions/executable_metadata/executable_metadata_extension.cc](xla/pjrt/extensions/executable_metadata/executable_metadata_extension.cc)
- [xla/pjrt/extensions/executable_metadata/executable_metadata_extension.h](xla/pjrt/extensions/executable_metadata/executable_metadata_extension.h)
- [xla/pjrt/gpu/BUILD](xla/pjrt/gpu/BUILD)
- [xla/pjrt/gpu/se_gpu_pjrt_client.cc](xla/pjrt/gpu/se_gpu_pjrt_client.cc)
- [xla/pjrt/gpu/se_gpu_pjrt_client.h](xla/pjrt/gpu/se_gpu_pjrt_client.h)
- [xla/pjrt/gpu/se_gpu_pjrt_client_benchmark_test.cc](xla/pjrt/gpu/se_gpu_pjrt_client_benchmark_test.cc)
- [xla/pjrt/gpu/se_gpu_pjrt_client_test.cc](xla/pjrt/gpu/se_gpu_pjrt_client_test.cc)
- [xla/pjrt/gpu/se_gpu_pjrt_compiler.cc](xla/pjrt/gpu/se_gpu_pjrt_compiler.cc)
- [xla/pjrt/gpu/se_gpu_pjrt_compiler.h](xla/pjrt/gpu/se_gpu_pjrt_compiler.h)
- [xla/pjrt/gpu/se_gpu_pjrt_compiler_aot_test.cc](xla/pjrt/gpu/se_gpu_pjrt_compiler_aot_test.cc)
- [xla/pjrt/gpu/se_gpu_pjrt_compiler_test.cc](xla/pjrt/gpu/se_gpu_pjrt_compiler_test.cc)
- [xla/pjrt/gpu/se_gpu_topology_description.cc](xla/pjrt/gpu/se_gpu_topology_description.cc)
- [xla/pjrt/gpu/se_gpu_topology_description.h](xla/pjrt/gpu/se_gpu_topology_description.h)
- [xla/pjrt/gpu/se_gpu_topology_description_test.cc](xla/pjrt/gpu/se_gpu_topology_description_test.cc)
- [xla/pjrt/infer_dispatch_info.cc](xla/pjrt/infer_dispatch_info.cc)
- [xla/pjrt/infer_dispatch_info.h](xla/pjrt/infer_dispatch_info.h)
- [xla/pjrt/mock_pjrt_client.h](xla/pjrt/mock_pjrt_client.h)
- [xla/pjrt/pjrt_compiler.cc](xla/pjrt/pjrt_compiler.cc)
- [xla/pjrt/pjrt_compiler.h](xla/pjrt/pjrt_compiler.h)
- [xla/pjrt/pjrt_compiler_test.cc](xla/pjrt/pjrt_compiler_test.cc)
- [xla/pjrt/pjrt_executable.cc](xla/pjrt/pjrt_executable.cc)
- [xla/pjrt/pjrt_executable.h](xla/pjrt/pjrt_executable.h)
- [xla/pjrt/pjrt_executable_test.cc](xla/pjrt/pjrt_executable_test.cc)
- [xla/pjrt/pjrt_stream_executor_client.cc](xla/pjrt/pjrt_stream_executor_client.cc)
- [xla/pjrt/pjrt_stream_executor_client.h](xla/pjrt/pjrt_stream_executor_client.h)
- [xla/pjrt/plugin/xla_cpu/BUILD](xla/pjrt/plugin/xla_cpu/BUILD)
- [xla/pjrt/plugin/xla_cpu/cpu_client_options.h](xla/pjrt/plugin/xla_cpu/cpu_client_options.h)
- [xla/pjrt/plugin/xla_cpu/cpu_memory.h](xla/pjrt/plugin/xla_cpu/cpu_memory.h)
- [xla/pjrt/plugin/xla_cpu/cpu_topology.h](xla/pjrt/plugin/xla_cpu/cpu_topology.h)
- [xla/pjrt/plugin/xla_cpu/cpu_topology_description.cc](xla/pjrt/plugin/xla_cpu/cpu_topology_description.cc)
- [xla/pjrt/plugin/xla_cpu/cpu_topology_description.h](xla/pjrt/plugin/xla_cpu/cpu_topology_description.h)
- [xla/pjrt/plugin/xla_cpu/cpu_topology_description_test.cc](xla/pjrt/plugin/xla_cpu/cpu_topology_description_test.cc)
- [xla/pjrt/plugin/xla_cpu/cpu_topology_test.cc](xla/pjrt/plugin/xla_cpu/cpu_topology_test.cc)
- [xla/pjrt/proto/compile_options.proto](xla/pjrt/proto/compile_options.proto)
- [xla/pjrt/proto/executable_metadata.proto](xla/pjrt/proto/executable_metadata.proto)
- [xla/pjrt/raw_buffer.cc](xla/pjrt/raw_buffer.cc)
- [xla/pjrt/raw_buffer.h](xla/pjrt/raw_buffer.h)
- [xla/pjrt/se_raw_buffer.cc](xla/pjrt/se_raw_buffer.cc)
- [xla/pjrt/se_raw_buffer.h](xla/pjrt/se_raw_buffer.h)
- [xla/pjrt/stream_executor_executable.cc](xla/pjrt/stream_executor_executable.cc)
- [xla/pjrt/stream_executor_executable.h](xla/pjrt/stream_executor_executable.h)
- [xla/pjrt/tracked_device_buffer.cc](xla/pjrt/tracked_device_buffer.cc)
- [xla/pjrt/tracked_device_buffer.h](xla/pjrt/tracked_device_buffer.h)
- [xla/service/gpu_topology.h](xla/service/gpu_topology.h)
- [xla/service/mock_compiler.h](xla/service/mock_compiler.h)

</details>



## Purpose and Scope

`PjRtStreamExecutorClient` is the base class that provides common functionality for PjRT (Portable Runtime) implementations built on top of StreamExecutor. It serves as an intermediary layer between the abstract PjRT interface and platform-specific hardware through StreamExecutor, handling device management, buffer allocation, memory synchronization, and executable loading. [xla/pjrt/pjrt_stream_executor_client.h:16-17]().

This page focuses on the shared base class implementation. For specific backend implementations, see:
- GPU implementation using StreamExecutor: [PjRT StreamExecutor Client](#6.1)
- CPU implementation: [CPU PjRT Client](#6.3)
- For the StreamExecutor abstraction layer itself, see [StreamExecutor Interface](#5.1)

## Architecture Overview

The `PjRtStreamExecutorClient` sits between the high-level PjRT API and the low-level StreamExecutor hardware abstraction. It manages the lifecycle of devices, buffers, and executables while delegating hardware-specific operations to StreamExecutor. [xla/pjrt/pjrt_stream_executor_client.cc:51-63]().

### Natural Language to Code Entity Space: Client Hierarchy

The following diagram maps high-level architectural concepts to the specific C++ classes and files that implement them.

```mermaid
graph TB
    subgraph "PjRT API Layer"
        PjRtClient["PjRtClient<br/>(xla/pjrt/pjrt_client.h)"]
        CommonPjRtClient["CommonPjRtClient<br/>(xla/pjrt/common_pjrt_client.h)"]
    end
    
    subgraph "StreamExecutor Client Layer"
        SEClient["PjRtStreamExecutorClient<br/>(xla/pjrt/pjrt_stream_executor_client.h)"]
        SEDevice["PjRtStreamExecutorDevice"]
        SEMemSpace["PjRtStreamExecutorMemorySpace"]
    end
    
    subgraph "Backend Implementations"
        GPUClient["StreamExecutorGpuClient<br/>(xla/pjrt/gpu/se_gpu_pjrt_client.h)"]
        CPUClient["PjRtCpuClient<br/>(xla/pjrt/cpu/cpu_client.h)"]
    end
    
    subgraph "XLA Service Layer"
        LocalClient["LocalClient<br/>(xla/client/local_client.h)"]
        StreamExec["StreamExecutor<br/>(xla/stream_executor/stream_executor.h)"]
    end
    
    PjRtClient --> CommonPjRtClient
    CommonPjRtClient --> SEClient
    
    SEClient --> SEDevice
    SEClient --> SEMemSpace
    SEClient --> LocalClient
    
    SEClient --> GPUClient
    SEClient --> CPUClient
    
    SEDevice --> StreamExec
```
**Sources**: [xla/pjrt/pjrt_stream_executor_client.h:50-110](), [xla/pjrt/common_pjrt_client.h:62-80](), [xla/pjrt/gpu/se_gpu_pjrt_client.h:110-124]()

## Core Components

### PjRtStreamExecutorClient Class

The `PjRtStreamExecutorClient` class extends `CommonPjRtClient` and provides the main entry point for StreamExecutor-based PjRT implementations. It manages a `LocalClient` which is used for HLO compilation and hardware interaction. [xla/pjrt/pjrt_stream_executor_client.h:233-240]().

Key responsibilities:
- **Device Management**: Owns and manages `PjRtStreamExecutorDevice` instances. [xla/pjrt/pjrt_stream_executor_client.h:237-238]().
- **Memory Allocation**: Coordinates with `se::DeviceAddressAllocator` for device memory. [xla/pjrt/pjrt_stream_executor_client.h:345-346]().
- **Compilation**: Uses `LocalClient` to compile XLA computations into `StreamExecutorExecutable`. [xla/pjrt/pjrt_stream_executor_client.cc:1013-1020]().
- **Asynchronous Operations**: Maintains a semaphore to limit queue-ahead (defaulting to 32 for async mode). [xla/pjrt/pjrt_stream_executor_client.cc:31-34]().

**Sources**: [xla/pjrt/pjrt_stream_executor_client.h:233-354](), [xla/pjrt/pjrt_stream_executor_client.cc:285-346]()

### PjRtStreamExecutorDevice Class

Represents a physical or logical device accessible through StreamExecutor. Each device may be local (addressable) or remote. [xla/pjrt/pjrt_stream_executor_client.h:92-106]().

Key features:
- **Local vs Remote**: `IsAddressable()` returns true only for local devices that have a `LocalDeviceState`. [xla/pjrt/pjrt_stream_executor_client.h:144-144]().
- **Device State**: `local_device_state()` provides access to the `StreamExecutor` and its stream pools. [xla/pjrt/pjrt_stream_executor_client.h:158-160]().
- **Memory Spaces**: Each device manages multiple memory spaces, such as HBM or pinned host memory. [xla/pjrt/pjrt_stream_executor_client.h:171-181]().

**Sources**: [xla/pjrt/pjrt_stream_executor_client.h:92-201](), [xla/pjrt/pjrt_stream_executor_client.cc:220-233]()

### LocalDeviceState

Each addressable device has an associated `LocalDeviceState` that manages hardware resources. [xla/pjrt/pjrt_stream_executor_client.h:107-110](). It provides a multi-stream execution design, separating compute from host-to-device (H2D) and device-to-host (D2H) transfers. [xla/pjrt/pjrt_stream_executor_client.cc:51-53]().

```mermaid
graph TB
    subgraph "LocalDeviceState (xla/pjrt/local_device_state.h)"
        Executor["se::StreamExecutor*"]
        ComputeStream["compute_stream_"]
        H2DStream["host_to_device_stream_"]
        D2HStream["device_to_host_stream_"]
        Semaphore["Semaphore<br/>(Queue Limit)"]
    end
    
    Executor --> ComputeStream
    Executor --> H2DStream
    Executor --> D2HStream
```
**Sources**: [xla/pjrt/pjrt_stream_executor_client.cc:51-58](), [xla/pjrt/pjrt_stream_executor_client.h:158-165]()

## Buffer Management

### Tracked Device Buffers

Buffer management in `PjRtStreamExecutorClient` relies on `TrackedDeviceBuffer` to handle asynchronous execution and synchronization across different streams. [xla/pjrt/pjrt_stream_executor_client.cc:55-57]().

- **BufferSequencingEvents**: Used to describe when the contents of a logical buffer are valid on a particular stream. [xla/pjrt/pjrt_stream_executor_client.cc:55-57]().
- **AbstractTrackedDeviceBuffer**: A wrapper used by `CommonPjRtClient` to manage raw buffers and their definition events. [xla/pjrt/common_pjrt_client.cc:111-114]().
- **PjRtStreamExecutorRawBuffer**: Concrete implementation that handles the actual data movement via StreamExecutor. [xla/pjrt/se_raw_buffer.cc:104-105]().

### Natural Language to Code Entity Space: Buffer Data Flow

This diagram illustrates how a host literal is transformed into a device-resident PjRT buffer.

```mermaid
sequenceDiagram
    participant Host as "Host Literal (xla/literal.h)"
    participant Client as "CommonPjRtClient::BufferFromHostLiteral"
    participant SEClient as "PjRtStreamExecutorClient::AllocateRawBuffer"
    participant RawBuf as "PjRtStreamExecutorRawBuffer (xla/pjrt/se_raw_buffer.h)"
    participant SE as "StreamExecutor::Memcpy"

    Host->>Client: BufferFromHostLiteral()
    Client->>SEClient: AllocateRawBuffer()
    SEClient->>RawBuf: Create with RawSEDeviceMemory
    Client->>RawBuf: CopyRawHostToDeviceAndReturnEvent()
    RawBuf->>SE: Enqueue Memcpy on H2D Stream
    SE-->>RawBuf: Return Definition Event
    RawBuf-->>Client: Wrap in CommonPjRtBufferImpl
```
**Sources**: [xla/pjrt/common_pjrt_client.cc:177-183](), [xla/pjrt/pjrt_stream_executor_client.cc:500-510](), [xla/pjrt/se_raw_buffer.cc:104-120]()

## Execution and Synchronization

### Asynchronous Execution Model

The client allows enqueuing operations ahead of the device to overlap host logic with device computation. [xla/pjrt/pjrt_stream_executor_client.cc:21-24]().

- **Queue-ahead Limit**: Controlled by a semaphore. In asynchronous mode, it allows up to 32 executions ahead. [xla/pjrt/pjrt_stream_executor_client.cc:31-34]().
- **Synchronization**: Multi-stream synchronization is managed via `BufferSequencingEvent`. [xla/pjrt/pjrt_stream_executor_client.cc:55-58]().
- **Error Checking**: Error checking is performed eagerly before returning control to the client to ensure a good user experience. [xla/pjrt/pjrt_stream_executor_client.cc:26-28]().

### Compilation Flow

Compilation uses the `LocalClient` to produce a `LocalExecutable`, which is then wrapped into a `PjRtExecutable`. [xla/pjrt/pjrt_stream_executor_client.cc:1013-1020]().

1.  **Option Canonicalization**: `UpdateCompileOptions` prepares `ExecutableBuildOptions` and layout preferences. [xla/pjrt/pjrt_stream_executor_client.cc:832-840]().
2.  **Layout Selection**: Uses `TransferManager::ChooseCompactLayoutForShape` to determine optimal on-device layouts. [xla/pjrt/pjrt_stream_executor_client.cc:454-460]().
3.  **HLO Compilation**: Calls `LocalClient::Compile` to generate hardware-specific code. [xla/pjrt/pjrt_stream_executor_client.cc:1013-1020]().

**Sources**: [xla/pjrt/pjrt_stream_executor_client.cc:454-460](), [xla/pjrt/pjrt_stream_executor_client.cc:832-840](), [xla/pjrt/pjrt_stream_executor_client.cc:1013-1020]()

## Memory Transfer Mechanisms

### Host-to-Device (H2D) Transfers

The client supports staging host-to-device transfers to improve performance by using pinned memory or avoiding host-side bottlenecks. [xla/pjrt/se_raw_buffer.cc:122-127]().

- **Staging Buffers**: If `ShouldStageHostToDeviceTransfers` is true, the client uses a `HostMemoryAllocator` to allocate temporary buffers. [xla/pjrt/se_raw_buffer.cc:122-132]().
- **Async Transfers**: `CreateBuffersForAsyncHostToDevice` allows for pre-allocating device buffers for upcoming transfers. [xla/pjrt/gpu/se_gpu_pjrt_client.cc:145-150]().

### Device-to-Host (D2H) Transfers

Device-to-host transfers are enqueued on a dedicated `device_to_host_stream`. [xla/pjrt/se_raw_buffer.cc:164-165]().

- **Synchronization**: The transfer only begins after the buffer's `definition_events` (from previous compute or H2D ops) have completed. [xla/pjrt/se_raw_buffer.cc:167-168]().
- **Result Handling**: Uses `BufferSequencingEvent` to notify the client when the host-side memory is ready for consumption. [xla/pjrt/se_raw_buffer.cc:165-167]().

**Sources**: [xla/pjrt/se_raw_buffer.cc:122-157](), [xla/pjrt/se_raw_buffer.cc:162-175](), [xla/pjrt/gpu/se_gpu_pjrt_client.cc:145-150]()

## Backend Implementations

### GPU Client (StreamExecutorGpuClient)

The GPU implementation extends the base client to handle GPU-specific features like NCCL cliques and HBM memory spaces. [xla/pjrt/gpu/se_gpu_pjrt_client.h:110-124]().

- **Memory Spaces**: Defines `StreamExecutorGpuHbmMemorySpace` (kind "device") and `PinnedHostMemorySpace`. [xla/pjrt/gpu/se_gpu_pjrt_client.h:101-107](), [xla/pjrt/gpu/se_gpu_pjrt_client_test.cc:134-142]().
- **Collectives**: Integrates with `GpuCollectives` and manages `GpuCliqueKey` for distributed execution. [xla/pjrt/gpu/se_gpu_pjrt_client.cc:49-53]().

### CPU Client (PjRtCpuClient)

The CPU implementation specializes in host-resident execution. [xla/pjrt/cpu/cpu_client.h:86-88]().

- **Donation Fallback**: Unlike GPU, CPU allows fallback for buffer donation. [xla/pjrt/cpu/cpu_client.h:90-90]().
- **Threading**: Uses `ThreadPoolAsyncWorkRunner` for background tasks. [xla/pjrt/cpu/cpu_client.cc:96-96]().

**Sources**: [xla/pjrt/gpu/se_gpu_pjrt_client.h:110-124](), [xla/pjrt/cpu/cpu_client.h:86-96](), [xla/pjrt/gpu/se_gpu_pjrt_client_test.cc:127-145]()

---

# Page: TFRT GPU Client

# TFRT GPU Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/def_file_filter/symbols_pybind.txt](tools/def_file_filter/symbols_pybind.txt)
- [xla/hlo/transforms/expanders/convolution_type_canonicalizer.cc](xla/hlo/transforms/expanders/convolution_type_canonicalizer.cc)
- [xla/hlo/transforms/expanders/convolution_type_canonicalizer.h](xla/hlo/transforms/expanders/convolution_type_canonicalizer.h)
- [xla/hlo/transforms/expanders/convolution_type_canonicalizer_test.cc](xla/hlo/transforms/expanders/convolution_type_canonicalizer_test.cc)
- [xla/pjrt/BUILD](xla/pjrt/BUILD)
- [xla/pjrt/abstract_tracked_device_buffer.cc](xla/pjrt/abstract_tracked_device_buffer.cc)
- [xla/pjrt/abstract_tracked_device_buffer.h](xla/pjrt/abstract_tracked_device_buffer.h)
- [xla/pjrt/c/pjrt_c_api_device_event.h](xla/pjrt/c/pjrt_c_api_device_event.h)
- [xla/pjrt/common_pjrt_client.cc](xla/pjrt/common_pjrt_client.cc)
- [xla/pjrt/common_pjrt_client.h](xla/pjrt/common_pjrt_client.h)
- [xla/pjrt/cpu/BUILD](xla/pjrt/cpu/BUILD)
- [xla/pjrt/cpu/cpu_client.cc](xla/pjrt/cpu/cpu_client.cc)
- [xla/pjrt/cpu/cpu_client.h](xla/pjrt/cpu/cpu_client.h)
- [xla/pjrt/cpu/cpu_client_test.cc](xla/pjrt/cpu/cpu_client_test.cc)
- [xla/pjrt/cpu/raw_buffer.cc](xla/pjrt/cpu/raw_buffer.cc)
- [xla/pjrt/cpu/raw_buffer.h](xla/pjrt/cpu/raw_buffer.h)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.cc](xla/pjrt/cpu/tracked_cpu_device_buffer.cc)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.h](xla/pjrt/cpu/tracked_cpu_device_buffer.h)
- [xla/pjrt/device_event.cc](xla/pjrt/device_event.cc)
- [xla/pjrt/device_event.h](xla/pjrt/device_event.h)
- [xla/pjrt/device_event_utils_test.cc](xla/pjrt/device_event_utils_test.cc)
- [xla/pjrt/gpu/BUILD](xla/pjrt/gpu/BUILD)
- [xla/pjrt/gpu/se_gpu_pjrt_client.cc](xla/pjrt/gpu/se_gpu_pjrt_client.cc)
- [xla/pjrt/gpu/se_gpu_pjrt_client.h](xla/pjrt/gpu/se_gpu_pjrt_client.h)
- [xla/pjrt/gpu/se_gpu_pjrt_client_test.cc](xla/pjrt/gpu/se_gpu_pjrt_client_test.cc)
- [xla/pjrt/host_to_device_transfer_manager.cc](xla/pjrt/host_to_device_transfer_manager.cc)
- [xla/pjrt/infer_dispatch_info.cc](xla/pjrt/infer_dispatch_info.cc)
- [xla/pjrt/infer_dispatch_info.h](xla/pjrt/infer_dispatch_info.h)
- [xla/pjrt/interpreter/BUILD](xla/pjrt/interpreter/BUILD)
- [xla/pjrt/interpreter/interpreter_client.cc](xla/pjrt/interpreter/interpreter_client.cc)
- [xla/pjrt/interpreter/interpreter_client.h](xla/pjrt/interpreter/interpreter_client.h)
- [xla/pjrt/pjrt_future.h](xla/pjrt/pjrt_future.h)
- [xla/pjrt/pjrt_stream_executor_client.cc](xla/pjrt/pjrt_stream_executor_client.cc)
- [xla/pjrt/pjrt_stream_executor_client.h](xla/pjrt/pjrt_stream_executor_client.h)
- [xla/pjrt/plugin/xla_cpu/cpu_client_options.h](xla/pjrt/plugin/xla_cpu/cpu_client_options.h)
- [xla/pjrt/plugin/xla_cpu/cpu_memory.h](xla/pjrt/plugin/xla_cpu/cpu_memory.h)
- [xla/pjrt/proto/execute_options.proto](xla/pjrt/proto/execute_options.proto)
- [xla/pjrt/raw_buffer.cc](xla/pjrt/raw_buffer.cc)
- [xla/pjrt/raw_buffer.h](xla/pjrt/raw_buffer.h)
- [xla/pjrt/scoped_async_tracking_event.h](xla/pjrt/scoped_async_tracking_event.h)
- [xla/pjrt/se_raw_buffer.cc](xla/pjrt/se_raw_buffer.cc)
- [xla/pjrt/se_raw_buffer.h](xla/pjrt/se_raw_buffer.h)
- [xla/pjrt/tf_pjrt_client.cc](xla/pjrt/tf_pjrt_client.cc)
- [xla/pjrt/tf_pjrt_client.h](xla/pjrt/tf_pjrt_client.h)
- [xla/pjrt/tf_pjrt_client_test.cc](xla/pjrt/tf_pjrt_client_test.cc)
- [xla/pjrt/tfrt_cpu_pjrt_client.h](xla/pjrt/tfrt_cpu_pjrt_client.h)
- [xla/pjrt/tracked_device_buffer.cc](xla/pjrt/tracked_device_buffer.cc)
- [xla/pjrt/tracked_device_buffer.h](xla/pjrt/tracked_device_buffer.h)
- [xla/service/global_device_id.h](xla/service/global_device_id.h)
- [xla/tests/client_library_test_runner_mixin.h](xla/tests/client_library_test_runner_mixin.h)
- [xla/tsl/concurrency/BUILD](xla/tsl/concurrency/BUILD)
- [xla/tsl/concurrency/async_value.cc](xla/tsl/concurrency/async_value.cc)
- [xla/tsl/concurrency/async_value.h](xla/tsl/concurrency/async_value.h)
- [xla/tsl/concurrency/async_value_ptr_test.cc](xla/tsl/concurrency/async_value_ptr_test.cc)
- [xla/tsl/concurrency/async_value_ref.h](xla/tsl/concurrency/async_value_ref.h)
- [xla/tsl/concurrency/async_value_ref_test.cc](xla/tsl/concurrency/async_value_ref_test.cc)
- [xla/tsl/concurrency/async_value_test.cc](xla/tsl/concurrency/async_value_test.cc)
- [xla/tsl/concurrency/executor.h](xla/tsl/concurrency/executor.h)
- [xla/tsl/concurrency/future.cc](xla/tsl/concurrency/future.cc)
- [xla/tsl/concurrency/future.h](xla/tsl/concurrency/future.h)
- [xla/tsl/concurrency/future_test.cc](xla/tsl/concurrency/future_test.cc)
- [xla/tsl/concurrency/interop.cc](xla/tsl/concurrency/interop.cc)
- [xla/tsl/concurrency/interop.h](xla/tsl/concurrency/interop.h)
- [xla/tsl/concurrency/interop_test.cc](xla/tsl/concurrency/interop_test.cc)

</details>



## Purpose and Scope

The TFRT GPU Client implementation provides a PjRT client for GPU devices that utilizes asynchronous execution and buffer management. It is built upon the `PjRtStreamExecutorClient` framework but specialized for GPU operations including host-to-device transfers, event-driven synchronization, and buffer lifecycle management.

This implementation allows client logic to overlap with device-side computation by returning control to the host immediately after enqueuing operations.

**Sources:** [xla/pjrt/pjrt_stream_executor_client.h:1-90](), [xla/pjrt/gpu/se_gpu_pjrt_client.h:1-100]()

## Architecture Overview

The TFRT GPU Client extends the common PjRT infrastructure to handle GPU-specific memory spaces and stream-based execution. It manages multiple streams to overlap compute with transfers and uses an event system to track buffer readiness.

```mermaid
graph TB
    subgraph "PjRT Interface"
        PjRtClient["PjRtClient<br/>(Abstract Interface)"]
    end

    subgraph "GPU Client Implementation"
        SeGpuClient["PjRtStreamExecutorClient<br/>(Base Class)"]
        GpuClientImpl["GPU Specific Logic<br/>se_gpu_pjrt_client.cc"]
    end

    subgraph "Resource Management"
        LocalDeviceState["LocalDeviceState<br/>Manages Streams/Events"]
        EventPool["EventPool<br/>Recycles se::Event"]
        H2DTransferMgr["HostToDeviceTransferManager<br/>Async H2D Transfers"]
    end

    subgraph "Hardware Layer"
        StreamExecutor["se::StreamExecutor<br/>Hardware Abstraction"]
        Stream["se::Stream<br/>Compute/Transfer Streams"]
    end

    PjRtClient --> SeGpuClient
    SeGpuClient --> GpuClientImpl
    GpuClientImpl --> LocalDeviceState
    LocalDeviceState --> EventPool
    GpuClientImpl --> H2DTransferMgr
    LocalDeviceState --> StreamExecutor
    StreamExecutor --> Stream
```

**Sources:** [xla/pjrt/pjrt_stream_executor_client.cc:16-63](), [xla/pjrt/gpu/se_gpu_pjrt_client.cc:16-115]()

## Buffer Lifecycle and Synchronization

Buffers in the GPU client are managed through `TrackedDeviceBuffer` and `BufferSequencingEvent`. This system ensures that operations on different streams (compute, H2D, D2H) are correctly ordered.

### Event-Based Synchronization
Synchronization between streams occurs via `BufferSequencingEvent` objects. These events describe when the contents of a logical buffer are valid on a particular stream and when all uses of that buffer have completed.

```mermaid
graph LR
    subgraph "Buffer States"
        Allocated["Allocated<br/>Device Memory Reserved"]
        DefinitionEvent["Definition Event<br/>Data is Valid"]
        UsageEvent["Usage Event<br/>Reads Complete"]
    end

    subgraph "Stream Actions"
        ComputeStream["Compute Stream<br/>Enqueues Kernel"]
        H2DStream["H2D Stream<br/>Enqueues Transfer"]
    end

    H2DStream -- "Signals" --> DefinitionEvent
    DefinitionEvent -- "WaitOn" --> ComputeStream
    ComputeStream -- "Signals" --> UsageEvent
    UsageEvent -- "Allows" --> Deallocation["Safe Deallocation"]
```

### Key Classes for Buffer Management
| Class | Role |
| :--- | :--- |
| `PjRtStreamExecutorRawBuffer` | Wraps `se::DeviceAddress` and associates it with a `LocalDeviceState`. |
| `BufferSequencingEvent` | Tracks completion of GPU operations using `se::Event`. |
| `TrackedDeviceBuffer` | Maintains the lifecycle of a device buffer, including its definition and usage events. |
| `AbstractTrackedDeviceBuffer` | A common implementation for tracking buffers across different PjRt clients. |

**Sources:** [xla/pjrt/pjrt_stream_executor_client.cc:55-58](), [xla/pjrt/se_raw_buffer.h:1-100](), [xla/pjrt/abstract_tracked_device_buffer.h:1-115]()

## Host-to-Device (H2D) Transfers

The client implements asynchronous H2D transfers to prevent blocking the host thread during data movement.

### Transfer Flow
1. **Staging**: If the source memory is not pinned, the client may use a `HostMemoryAllocator` to allocate a staging buffer.
2. **Memcpy**: Data is copied to the staging buffer (or directly if already pinned).
3. **DMA**: The `se::Stream::Memcpy` operation is enqueued on the `host_to_device_stream`.
4. **Event Recording**: A `BufferSequencingEvent` is recorded to signal when the transfer is complete.

```mermaid
sequenceDiagram
    participant Host as Host Thread
    participant Worker as AsyncWorkRunner
    participant Stream as H2D Stream
    participant GPU as GPU Device

    Host->>Worker: Schedule(CopyTask)
    Host-->>Client: Return Future/Buffer
    Worker->>Stream: Enqueue Memcpy(Host->Device)
    Worker->>Stream: RecordEvent(DefinitionEvent)
    Stream->>GPU: Perform DMA
    GPU-->>Stream: Signal Completion
    Stream-->>DefinitionEvent: Set Concrete State
```

**Sources:** [xla/pjrt/se_raw_buffer.cc:104-159](), [xla/pjrt/host_to_device_transfer_manager.h:1-50]()

## Multi-Stream Execution

The GPU client uses a multi-stream design to maximize hardware utilization. By default, it separates compute and transfer operations.

### Stream Types in `LocalDeviceState`
*   **Compute Stream**: Primary stream for executing XLA kernels.
*   **Host-to-Device Stream**: Dedicated stream for uploading data to the GPU.
*   **Device-to-Host Stream**: Dedicated stream for downloading results.
*   **Stream Pool**: A pool of additional streams for concurrent operations or collectives.

**Implementation Note**: The degree to which a client can enqueue operations ahead of the device is limited by a `semaphore`. In asynchronous mode, the client is typically allowed to enqueue up to 32 executions ahead of the device to prevent unbounded memory usage and ensure accurate profiling.

**Sources:** [xla/pjrt/pjrt_stream_executor_client.cc:30-47](), [xla/pjrt/pjrt_stream_executor_client.cc:51-53](), [xla/pjrt/local_device_state.h:1-150]()

## Key Implementation Details

### `PjRtStreamExecutorClient`
This is the core class that coordinates compilation and execution. It uses `LocalClient` to interface with the XLA compiler and `StreamExecutor` for device interaction.

### Memory Spaces
The GPU client typically exposes two types of memory spaces:
1.  **Device Memory**: The high-bandwidth memory (HBM) on the GPU.
2.  **Pinned Host Memory**: System memory that is mapped into the GPU's address space for faster transfers.

**Sources:** [xla/pjrt/gpu/se_gpu_pjrt_client.cc:127-145](), [xla/pjrt/pjrt_stream_executor_client.h:84-91]()

### Execution Options
When running a computation, the client uses `ExecutableRunOptions` and GPU-specific options like `GpuExecutableRunOptions` to configure the runtime behavior, including stream assignment and collective communication parameters.

**Sources:** [xla/pjrt/pjrt_stream_executor_client.h:41-43](), [xla/pjrt/gpu/se_gpu_pjrt_client.cc:153-155]()

---

# Page: CPU PjRT Client

# CPU PjRT Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/tsl/tsl/platform/BUILD](third_party/tsl/tsl/platform/BUILD)
- [third_party/tsl/tsl/platform/casts.h](third_party/tsl/tsl/platform/casts.h)
- [third_party/tsl/tsl/platform/init_main.h](third_party/tsl/tsl/platform/init_main.h)
- [third_party/tsl/tsl/platform/init_main_test.cc](third_party/tsl/tsl/platform/init_main_test.cc)
- [third_party/tsl/tsl/platform/mem.h](third_party/tsl/tsl/platform/mem.h)
- [xla/backends/cpu/constant_allocation.cc](xla/backends/cpu/constant_allocation.cc)
- [xla/backends/cpu/constant_allocation.h](xla/backends/cpu/constant_allocation.h)
- [xla/backends/cpu/nanort/nanort_client.cc](xla/backends/cpu/nanort/nanort_client.cc)
- [xla/backends/cpu/nanort/nanort_client.h](xla/backends/cpu/nanort/nanort_client.h)
- [xla/backends/cpu/nanort/nanort_client_test.cc](xla/backends/cpu/nanort/nanort_client_test.cc)
- [xla/backends/cpu/nanort/nanort_executable.cc](xla/backends/cpu/nanort/nanort_executable.cc)
- [xla/backends/cpu/nanort/nanort_executable.h](xla/backends/cpu/nanort/nanort_executable.h)
- [xla/pjrt/BUILD](xla/pjrt/BUILD)
- [xla/pjrt/abstract_tracked_device_buffer.cc](xla/pjrt/abstract_tracked_device_buffer.cc)
- [xla/pjrt/abstract_tracked_device_buffer.h](xla/pjrt/abstract_tracked_device_buffer.h)
- [xla/pjrt/common_pjrt_client.cc](xla/pjrt/common_pjrt_client.cc)
- [xla/pjrt/common_pjrt_client.h](xla/pjrt/common_pjrt_client.h)
- [xla/pjrt/cpu/BUILD](xla/pjrt/cpu/BUILD)
- [xla/pjrt/cpu/cpu_client.cc](xla/pjrt/cpu/cpu_client.cc)
- [xla/pjrt/cpu/cpu_client.h](xla/pjrt/cpu/cpu_client.h)
- [xla/pjrt/cpu/cpu_client_test.cc](xla/pjrt/cpu/cpu_client_test.cc)
- [xla/pjrt/cpu/raw_buffer.cc](xla/pjrt/cpu/raw_buffer.cc)
- [xla/pjrt/cpu/raw_buffer.h](xla/pjrt/cpu/raw_buffer.h)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.cc](xla/pjrt/cpu/tracked_cpu_device_buffer.cc)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.h](xla/pjrt/cpu/tracked_cpu_device_buffer.h)
- [xla/pjrt/gpu/BUILD](xla/pjrt/gpu/BUILD)
- [xla/pjrt/gpu/se_gpu_pjrt_client.cc](xla/pjrt/gpu/se_gpu_pjrt_client.cc)
- [xla/pjrt/gpu/se_gpu_pjrt_client.h](xla/pjrt/gpu/se_gpu_pjrt_client.h)
- [xla/pjrt/gpu/se_gpu_pjrt_client_test.cc](xla/pjrt/gpu/se_gpu_pjrt_client_test.cc)
- [xla/pjrt/infer_dispatch_info.cc](xla/pjrt/infer_dispatch_info.cc)
- [xla/pjrt/infer_dispatch_info.h](xla/pjrt/infer_dispatch_info.h)
- [xla/pjrt/pjrt_stream_executor_client.cc](xla/pjrt/pjrt_stream_executor_client.cc)
- [xla/pjrt/pjrt_stream_executor_client.h](xla/pjrt/pjrt_stream_executor_client.h)
- [xla/pjrt/plugin/xla_cpu/cpu_client_options.h](xla/pjrt/plugin/xla_cpu/cpu_client_options.h)
- [xla/pjrt/plugin/xla_cpu/cpu_memory.h](xla/pjrt/plugin/xla_cpu/cpu_memory.h)
- [xla/pjrt/raw_buffer.cc](xla/pjrt/raw_buffer.cc)
- [xla/pjrt/raw_buffer.h](xla/pjrt/raw_buffer.h)
- [xla/pjrt/se_raw_buffer.cc](xla/pjrt/se_raw_buffer.cc)
- [xla/pjrt/se_raw_buffer.h](xla/pjrt/se_raw_buffer.h)
- [xla/pjrt/tracked_device_buffer.cc](xla/pjrt/tracked_device_buffer.cc)
- [xla/pjrt/tracked_device_buffer.h](xla/pjrt/tracked_device_buffer.h)
- [xla/tsl/platform/BUILD](xla/tsl/platform/BUILD)
- [xla/tsl/platform/default/BUILD](xla/tsl/platform/default/BUILD)
- [xla/tsl/platform/default/env.cc](xla/tsl/platform/default/env.cc)
- [xla/tsl/platform/default/env_time.cc](xla/tsl/platform/default/env_time.cc)
- [xla/tsl/platform/default/human_readable_json.cc](xla/tsl/platform/default/human_readable_json.cc)
- [xla/tsl/platform/default/port.cc](xla/tsl/platform/default/port.cc)
- [xla/tsl/platform/default/subprocess.cc](xla/tsl/platform/default/subprocess.cc)
- [xla/tsl/platform/default/subprocess.h](xla/tsl/platform/default/subprocess.h)
- [xla/tsl/platform/default/unbounded_work_queue.cc](xla/tsl/platform/default/unbounded_work_queue.cc)
- [xla/tsl/platform/env_test.cc](xla/tsl/platform/env_test.cc)
- [xla/tsl/platform/status_test.cc](xla/tsl/platform/status_test.cc)
- [xla/tsl/platform/subprocess_test.cc](xla/tsl/platform/subprocess_test.cc)
- [xla/tsl/platform/testdata/BUILD](xla/tsl/platform/testdata/BUILD)
- [xla/tsl/platform/testdata/test_crash.cc](xla/tsl/platform/testdata/test_crash.cc)
- [xla/tsl/platform/testdata/test_getenv.cc](xla/tsl/platform/testdata/test_getenv.cc)
- [xla/tsl/platform/testdata/test_pwd.cc](xla/tsl/platform/testdata/test_pwd.cc)
- [xla/tsl/platform/windows/BUILD](xla/tsl/platform/windows/BUILD)
- [xla/tsl/platform/windows/env.cc](xla/tsl/platform/windows/env.cc)
- [xla/tsl/platform/windows/port.cc](xla/tsl/platform/windows/port.cc)
- [xla/tsl/platform/windows/subprocess.h](xla/tsl/platform/windows/subprocess.h)

</details>



## Purpose and Scope

This document describes the CPU implementation of the PjRt (Portable Runtime) client interface, which provides a unified API for executing XLA-compiled programs on CPU hardware. The `PjRtCpuClient` manages CPU devices, memory allocation, buffer management, and execution of compiled programs using host CPU resources.

For information about the PjRt abstraction layer and multi-backend support, see [Runtime Systems (PjRT and IFRT)](#6). For GPU-specific runtime details, see [TFRT GPU Client](#6.2). For CPU compilation, see [CPU Compiler](#4.1).

## Architecture Overview

The CPU PjRT client is built on a layered architecture that separates concerns between client management, buffer handling, compilation, and execution.

```mermaid
graph TB
    subgraph "Client Layer"
        PjRtCpuClient["PjRtCpuClient"]
        CommonPjRtClient["CommonPjRtClient<br/>(base class)"]
        PjRtClient["PjRtClient<br/>(abstract interface)"]
    end
    
    subgraph "Device Management"
        PjRtCpuDevice["PjRtCpuDevice"]
        MemorySpaces["Memory Spaces<br/>CpuDeviceMemorySpace<br/>PinnedHostMemorySpace<br/>UnpinnedHostMemorySpace"]
    end
    
    subgraph "Buffer Management"
        CommonPjRtBufferImpl["CommonPjRtBufferImpl"]
        TrackedCpuDeviceBuffer["TrackedCpuDeviceBuffer"]
        CpuRawBuffer["CpuRawBuffer"]
        CpuDeviceMemory["CpuDeviceMemory"]
    end
    
    subgraph "Execution"
        PjRtCpuLoadedExecutable["PjRtCpuLoadedExecutable"]
        PjRtCpuExecutable["PjRtCpuExecutable"]
        CpuPjRtRawLoadedExecutable["CpuPjRtRawLoadedExecutable"]
    end
    
    subgraph "Synchronization"
        CpuEvent["CpuEvent"]
        CpuTrackedDeviceEvent["CpuTrackedDeviceEvent"]
        CpuTrackedDeviceEventPromise["CpuTrackedDeviceEventPromise"]
    end
    
    subgraph "Threading"
        EigenThreadPool["Eigen ThreadPool<br/>(intra-op)"]
        PjRtThreadPool["PjRt ThreadPool<br/>(async work)"]
        AsyncWorkRunner["AsyncWorkRunner"]
    end
    
    PjRtCpuClient --> CommonPjRtClient
    CommonPjRtClient --> PjRtClient
    
    PjRtCpuClient --> PjRtCpuDevice
    PjRtCpuClient --> MemorySpaces
    PjRtCpuClient --> EigenThreadPool
    PjRtCpuClient --> PjRtThreadPool
    PjRtCpuClient --> AsyncWorkRunner
    
    CommonPjRtBufferImpl --> TrackedCpuDeviceBuffer
    TrackedCpuDeviceBuffer --> CpuRawBuffer
    CpuRawBuffer --> CpuDeviceMemory
    
    PjRtCpuLoadedExecutable --> PjRtCpuExecutable
    PjRtCpuLoadedExecutable --> CpuPjRtRawLoadedExecutable
    
    TrackedCpuDeviceBuffer --> CpuEvent
    CpuTrackedDeviceEvent --> CpuEvent
    CpuTrackedDeviceEventPromise --> CpuEvent
```

**Sources:** [xla/pjrt/cpu/cpu_client.h:86-538](), [xla/pjrt/common_pjrt_client.h:62-230](), [xla/pjrt/cpu/tracked_cpu_device_buffer.h:137-165]()

## Client Initialization

### Factory Function

The primary entry point for creating a CPU client is `GetPjRtCpuClient`:

```mermaid
graph TB
    GetPjRtCpuClient["GetPjRtCpuClient<br/>(factory function)"]
    CpuClientOptions["CpuClientOptions"]
    CreateDevices["Create PjRtCpuDevices"]
    CreateMemorySpaces["Create Memory Spaces"]
    CreateThreadPools["Create Thread Pools"]
    CreateAllocator["Create/Use Allocator"]
    PjRtCpuClient["PjRtCpuClient<br/>(constructed)"]
    
    GetPjRtCpuClient --> CpuClientOptions
    GetPjRtCpuClient --> CreateDevices
    GetPjRtCpuClient --> CreateMemorySpaces
    GetPjRtCpuClient --> CreateThreadPools
    GetPjRtCpuClient --> CreateAllocator
    
    CreateDevices --> PjRtCpuClient
    CreateMemorySpaces --> PjRtCpuClient
    CreateThreadPools --> PjRtCpuClient
    CreateAllocator --> PjRtCpuClient
```

**Sources:** [xla/pjrt/cpu/cpu_client.cc:196-243]()

### Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `cpu_device_count` | Number of CPU devices to create | Value from `xla_force_host_platform_device_count` |
| `asynchronous` | Enable asynchronous dispatch for non-parallel computations | `true` |
| `process_id` | Process identifier for distributed execution | `0` |
| `collectives` | Distributed collectives implementation | In-process implementation |
| `allocator` | Custom memory allocator | Aligned allocator using `tsl::port::AlignedMalloc` |
| `max_inflight_computations_per_device` | Maximum concurrent computations per device | `32` |
| `customize_hlo_module_config` | Callback to customize HLO module configuration | `nullptr` |
| `max_transpose_threads` | Maximum threads for transpose operations | `1` |

**Sources:** [xla/pjrt/plugin/xla_cpu/cpu_client_options.h:33-60](), [xla/pjrt/cpu/cpu_client.cc:145-150]()

### Device and Memory Space Setup

Each CPU device has associated memory spaces including default device memory and host memory spaces:

```mermaid
graph LR
    Device["PjRtCpuDevice<br/>(id = N)"]
    DeviceMem["CpuDeviceMemorySpace<br/>(default)"]
    PinnedMem["PinnedHostMemorySpace"]
    UnpinnedMem["UnpinnedHostMemorySpace"]
    
    Device --> DeviceMem
    Device --> PinnedMem
    Device --> UnpinnedMem
```

**Sources:** [xla/pjrt/cpu/cpu_client.cc:306-333](), [xla/pjrt/pjrt_stream_executor_client.h:171-182]()

## Buffer Management

### Buffer Class Hierarchy

```mermaid
graph TB
    PjRtBuffer["PjRtBuffer<br/>(abstract interface)"]
    CommonPjRtBuffer["CommonPjRtBufferImpl"]
    AbstractTrackedDeviceBuffer["AbstractTrackedDeviceBuffer<br/>(buffer tracking)"]
    TrackedCpuDeviceBuffer["TrackedCpuDeviceBuffer<br/>(CPU-specific tracking)"]
    CommonPjRtRawBuffer["CommonPjRtRawBuffer<br/>(raw memory interface)"]
    CpuRawBuffer["CpuRawBuffer<br/>(CPU raw buffer)"]
    CpuDeviceMemory["CpuDeviceMemory<br/>(actual memory)"]
    
    PjRtBuffer --> CommonPjRtBuffer
    CommonPjRtBuffer --> AbstractTrackedDeviceBuffer
    AbstractTrackedDeviceBuffer --> TrackedCpuDeviceBuffer
    AbstractTrackedDeviceBuffer --> CommonPjRtRawBuffer
    CommonPjRtRawBuffer --> CpuRawBuffer
    CpuRawBuffer --> CpuDeviceMemory
```

**Sources:** [xla/pjrt/abstract_tracked_device_buffer.h:40-126](), [xla/pjrt/cpu/tracked_cpu_device_buffer.h:137-165](), [xla/pjrt/cpu/raw_buffer.h:117-206](), [xla/pjrt/common_pjrt_client.cc:109-115]()

### Buffer Creation from Host Data

The client provides multiple methods for creating buffers from host data, optimizing for zero-copy when possible:

```mermaid
graph TB
    BufferFromHostBuffer["BufferFromHostBuffer"]
    CheckZeroCopy{"Zero-copy<br/>supported?"}
    ImportForeign["ImportForeignMemory"]
    AllocateRaw["AllocateRawBuffer"]
    Linearize["LinearizeHostBufferInto<br/>(copy/transpose)"]
    DefineBuffer["DefineBuffer"]
    Buffer["PjRtBuffer"]
    
    BufferFromHostBuffer --> CheckZeroCopy
    CheckZeroCopy -->|Yes| ImportForeign
    CheckZeroCopy -->|No| AllocateRaw
    ImportForeign --> DefineBuffer
    AllocateRaw --> Linearize
    Linearize --> DefineBuffer
    DefineBuffer --> Buffer
```

Zero-copy is supported when:
- Data has major-to-minor layout (no transpose needed)
- Data is not a packed type (sub-byte types)
- Data pointer is aligned to 16 bytes (`cpu::MinAlign()`)

**Sources:** [xla/pjrt/common_pjrt_client.cc:280-332](), [xla/pjrt/cpu/abstract_cpu_buffer.cc:93-112]()

### Buffer Hold Mechanism

Buffers use a `ScopedHold` mechanism to manage concurrent access and lifecycle during operations:

| Hold Type | Purpose | Blocking Behavior |
|-----------|---------|-------------------|
| `kUsage` | Transient hold during operation enqueue | Non-blocking, multiple allowed |
| `kExternalReference` | Long-lived hold for external frameworks | Non-blocking, multiple allowed |
| `kDonation` | Buffer donation during execution | Blocks other holds, exclusive |

**Sources:** [xla/pjrt/abstract_tracked_device_buffer.h:128-245]()

## Memory Management

### Memory Allocation Hierarchy

```mermaid
graph TB
    Client["PjRtCpuClient::AllocateRawBuffer"]
    Allocator["CpuDeviceMemory::Allocator<br/>(interface)"]
    DefaultAllocator["AlignedAllocator<br/>(default implementation)"]
    CustomAllocator["CustomAllocator<br/>(user-provided)"]
    RawMemory["CpuDeviceMemory::RawMemory"]
    AlignedMemory["AlignedMemory"]
    CustomMemory["CustomMemory"]
    AsyncValue["AsyncValueRef&lt;CpuDeviceMemory&gt;"]
    
    Client --> Allocator
    Allocator --> DefaultAllocator
    Allocator --> CustomAllocator
    
    DefaultAllocator --> RawMemory
    CustomAllocator --> RawMemory
    
    RawMemory --> AlignedMemory
    RawMemory --> CustomMemory
    
    AlignedMemory --> AsyncValue
    CustomMemory --> AsyncValue
```

**Sources:** [xla/pjrt/cpu/tracked_cpu_device_buffer.cc:56-95](), [xla/pjrt/cpu/cpu_client.cc:158-193]()

### Memory Types

The CPU client supports three types of memory:

1. **Owned Memory** (`CpuDeviceMemoryOwned`): Allocated and freed by the client.
2. **Foreign Memory** (`CpuDeviceMemoryForeign`): External memory with callback on deletion.
3. **Constant Memory** (`CpuDeviceMemoryConstant`): Static lifetime, used for constant allocations.

**Sources:** [xla/pjrt/cpu/tracked_cpu_device_buffer.cc:102-148](), [xla/backends/cpu/constant_allocation.h:25-30]()

### Asynchronous Allocation

Memory allocation uses `AsyncValueRef` for asynchronous semantics, allowing the host to continue work while memory is being provisioned:

```mermaid
sequenceDiagram
    participant Client
    participant CpuDeviceMemory
    participant Allocator
    participant AsyncValue
    
    Client->>CpuDeviceMemory: CreateDelayedMemory()
    CpuDeviceMemory-->>Client: UnconstructedAsyncValueRef
    
    Note over Client: Wait for size determination
    
    Client->>CpuDeviceMemory: AllocateInto(size, delayed_memory)
    CpuDeviceMemory->>Allocator: Allocate(size, alignment)
    Allocator-->>CpuDeviceMemory: RawMemory
    CpuDeviceMemory->>AsyncValue: emplace(RawMemory)
    AsyncValue-->>Client: Available
```

**Sources:** [xla/pjrt/cpu/tracked_cpu_device_buffer.cc:150-185]()

## Compilation and Execution

### Compilation Flow

```mermaid
graph TB
    Input["XlaComputation or<br/>MLIR Module"]
    CompileAndLoad["PjRtCpuClient::CompileAndLoad"]
    CompileInternal["CompileInternal"]
    JitCompile{"AOT or JIT?"}
    AotPath["CompileAheadOfTime"]
    JitPath["JitCompile"]
    CpuCompiler["cpu::CpuCompiler"]
    CpuExecutable["cpu::CpuExecutable"]
    PjRtCpuExecutable["PjRtCpuExecutable<br/>(wrapper)"]
    LoadInternal["LoadInternal"]
    PjRtCpuLoadedExecutable["PjRtCpuLoadedExecutable"]
    
    Input --> CompileAndLoad
    CompileAndLoad --> CompileInternal
    CompileInternal --> JitCompile
    JitCompile -->|AOT| AotPath
    JitCompile -->|JIT| JitPath
    AotPath --> CpuCompiler
    JitPath --> CpuCompiler
    CpuCompiler --> CpuExecutable
    CpuExecutable --> PjRtCpuExecutable
    PjRtCpuExecutable --> LoadInternal
    LoadInternal --> PjRtCpuLoadedExecutable
```

**Sources:** [xla/pjrt/cpu/cpu_client.cc:711-757](), [xla/pjrt/cpu/cpu_client.cc:577-629]()

### Executable Components

| Class | Purpose |
|-------|---------|
| `PjRtCpuExecutable` | Unloaded executable containing compiled artifact and metadata. |
| `PjRtCpuLoadedExecutable` | Loaded executable associated with specific devices. |
| `CpuPjRtRawLoadedExecutable` | Low-level execution logic for the CPU backend. |
| `cpu::CpuExecutable` | The actual compiled executable produced by the CPU compiler. |

**Sources:** [xla/pjrt/cpu/cpu_client.h:426-522]()

### Execution Path

Execution on CPU involves preparing arguments (acquiring holds), allocating outputs, and dispatching to the `ThunkExecutor`.

```mermaid
sequenceDiagram
    participant User
    participant LoadedExec as PjRtCpuLoadedExecutable
    participant RawExec as CpuPjRtRawLoadedExecutable
    participant PrepareArgs as PrepareArguments
    participant Execute as Execute
    participant Thunks as ThunkExecutor
    
    User->>LoadedExec: Execute(buffers)
    LoadedExec->>LoadedExec: ExecuteHelperOnSingleDevice
    LoadedExec->>LoadedExec: ExecutePrepare
    LoadedExec->>LoadedExec: StartRawExecutable
    LoadedExec-->>RawExec: Create
    
    LoadedExec->>PrepareArgs: PrepareArguments
    Note over PrepareArgs: Acquire holds on input buffers<br/>Check buffer compatibility<br/>Handle donations
    PrepareArgs-->>LoadedExec: input_buffers, device_buffers
    
    LoadedExec->>LoadedExec: AllocateOutputBuffers
    LoadedExec->>RawExec: Execute(inputs, outputs)
    RawExec->>Execute: ExecuteHelper
    Execute->>Thunks: ThunkExecutor::Execute
    
    Note over Thunks: Run thunk sequence
    
    Thunks-->>RawExec: primary_execute_event
    RawExec-->>LoadedExec: RawExecuteResult
    LoadedExec->>LoadedExec: CreateOutputs
    LoadedExec-->>User: Result buffers
```

**Sources:** [xla/pjrt/cpu/cpu_client.cc:1089-1216](), [xla/pjrt/common_pjrt_client.cc:559-696](), [xla/backends/cpu/runtime/thunk_executor.h:35-45]()

### Buffer Donation

The CPU client supports buffer donation to minimize memory allocations and copies. If an input is marked for donation and the executable supports it (via `HloInputOutputAliasConfig`), the memory is reused for an output.

**Sources:** [xla/pjrt/cpu/cpu_client.cc:911-963]()

## Threading Model

### Thread Pool Architecture

The CPU client uses specialized thread pools for intra-op parallelism and asynchronous management:

```mermaid
graph TB
    subgraph "Thread Pools"
        Eigen["eigen_intraop_pool_<br/>Eigen::ThreadPoolDevice<br/>Intra-op parallelism"]
        PjRt["pjrt_client_thread_pool_<br/>tsl::thread::ThreadPool<br/>Async operations"]
    end
    
    subgraph "Work Dispatch"
        AsyncWorkRunner["async_work_runner_<br/>ThreadPoolAsyncWorkRunner"]
    end
    
    subgraph "Work Types"
        IntraOp["Intra-op Work<br/>BLAS, Eigen ops<br/>Parallel computations"]
        AsyncWork["Async Work<br/>H2D/D2H transfers<br/>Buffer operations"]
        CollectiveWork["Collective Work<br/>Multi-device sync<br/>Gang-scheduled"]
    end
    
    Eigen --> IntraOp
    PjRt --> AsyncWorkRunner
    AsyncWorkRunner --> AsyncWork
    PjRt --> CollectiveWork
```

**Sources:** [xla/pjrt/cpu/cpu_client.cc:260-289]()

### Collective Gang Scheduling

To prevent deadlocks during multi-device collective operations on CPU, the client implements gang scheduling using `countdown_event`. This ensures all participating devices are ready before starting the collective.

**Sources:** [xla/pjrt/cpu/cpu_client.cc:1010-1087]()

## Synchronization and Events

### Event System

CPU execution uses `CpuEvent` which wraps `tsl::AsyncValue` for synchronization.

```mermaid
graph TB
    AsyncValue["AsyncValue&lt;CpuEvent&gt;<br/>(TFRT async value)"]
    CpuTrackedDeviceEvent["CpuTrackedDeviceEvent<br/>(PjRtDeviceEvent wrapper)"]
    CpuTrackedDeviceEventPromise["CpuTrackedDeviceEventPromise<br/>(Promise pattern)"]
    IndirectAsyncValue["IndirectAsyncValue<br/>(Forward target)"]
    
    CpuTrackedDeviceEvent --> AsyncValue
    CpuTrackedDeviceEventPromise --> IndirectAsyncValue
    IndirectAsyncValue -.forwards to.-> AsyncValue
```

**Sources:** [xla/pjrt/cpu/raw_buffer.h:48-115](), [xla/pjrt/cpu/cpu_event.h:1-30]()

## Asynchronous Host-to-Device Transfers

The `HostToDeviceTransferManager` allows for incremental data transfers to CPU buffers, which is particularly useful for large datasets.

```mermaid
sequenceDiagram
    participant User
    participant Manager as HostToDeviceTransferManager
    participant Promise as EventPromise
    participant Buffer as PjRtBuffer
    
    User->>Manager: CreateBuffersForAsyncHostToDevice
    Manager->>Promise: CreateLinkedEventPromise (per buffer)
    Manager->>Buffer: DefineBuffer (with promise event)
    Manager-->>User: buffers, transfer_manager
    
    User->>Manager: TransferLiteralToBuffer(index, literal)
    Note over Manager: First transfer triggers allocation
    Manager->>Manager: AllocateRawBuffer
    Manager->>Manager: LinearizeInto
    Manager->>Promise: Set(definition_event)
```

**Sources:** [xla/pjrt/host_to_device_transfer_manager.cc:58-238](), [xla/pjrt/cpu/cpu_client.cc:1218-1268]()

---

# Page: Cross-Host Communication

# Cross-Host Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/pjrt/distributed/coordination/BUILD](xla/pjrt/distributed/coordination/BUILD)
- [xla/pjrt/distributed/coordination/client_server_test.cc](xla/pjrt/distributed/coordination/client_server_test.cc)
- [xla/pjrt/distributed/coordination/coordination_client.h](xla/pjrt/distributed/coordination/coordination_client.h)
- [xla/pjrt/distributed/coordination/coordination_service.cc](xla/pjrt/distributed/coordination/coordination_service.cc)
- [xla/pjrt/distributed/coordination/coordination_service.h](xla/pjrt/distributed/coordination/coordination_service.h)
- [xla/pjrt/distributed/coordination/coordination_service.proto](xla/pjrt/distributed/coordination/coordination_service.proto)
- [xla/pjrt/distributed/coordination/coordination_service_agent.cc](xla/pjrt/distributed/coordination/coordination_service_agent.cc)
- [xla/pjrt/distributed/coordination/coordination_service_agent.h](xla/pjrt/distributed/coordination/coordination_service_agent.h)
- [xla/pjrt/distributed/coordination/coordination_service_agent_test.cc](xla/pjrt/distributed/coordination/coordination_service_agent_test.cc)
- [xla/pjrt/distributed/coordination/coordination_service_error_util.h](xla/pjrt/distributed/coordination/coordination_service_error_util.h)
- [xla/pjrt/distributed/coordination/coordination_service_error_util_test.cc](xla/pjrt/distributed/coordination/coordination_service_error_util_test.cc)
- [xla/pjrt/distributed/coordination/coordination_service_rpc_handler.cc](xla/pjrt/distributed/coordination/coordination_service_rpc_handler.cc)
- [xla/pjrt/distributed/coordination/coordination_service_rpc_handler.h](xla/pjrt/distributed/coordination/coordination_service_rpc_handler.h)
- [xla/pjrt/distributed/coordination/coordination_service_test.cc](xla/pjrt/distributed/coordination/coordination_service_test.cc)
- [xla/pjrt/distributed/coordination/grpc_coordination_client.cc](xla/pjrt/distributed/coordination/grpc_coordination_client.cc)
- [xla/pjrt/distributed/coordination/grpc_coordination_service_impl.cc](xla/pjrt/distributed/coordination/grpc_coordination_service_impl.cc)
- [xla/pjrt/distributed/coordination/grpc_coordination_service_impl.h](xla/pjrt/distributed/coordination/grpc_coordination_service_impl.h)
- [xla/pjrt/distributed/preemption/preemption_sync_manager_test.cc](xla/pjrt/distributed/preemption/preemption_sync_manager_test.cc)
- [xla/pjrt/distributed/service.cc](xla/pjrt/distributed/service.cc)
- [xla/python/transfer/BUILD](xla/python/transfer/BUILD)
- [xla/python/transfer/event_loop.cc](xla/python/transfer/event_loop.cc)
- [xla/python/transfer/event_loop.h](xla/python/transfer/event_loop.h)
- [xla/python/transfer/event_loop_test.cc](xla/python/transfer/event_loop_test.cc)
- [xla/python/transfer/pjrt_transfer_server.cc](xla/python/transfer/pjrt_transfer_server.cc)
- [xla/python/transfer/pjrt_transfer_server.h](xla/python/transfer/pjrt_transfer_server.h)
- [xla/python/transfer/socket-server.cc](xla/python/transfer/socket-server.cc)
- [xla/python/transfer/socket-server.h](xla/python/transfer/socket-server.h)
- [xla/python/transfer/socket-server_test.cc](xla/python/transfer/socket-server_test.cc)
- [xla/python/transfer/socket_bulk_transport.cc](xla/python/transfer/socket_bulk_transport.cc)
- [xla/python/transfer/socket_bulk_transport.h](xla/python/transfer/socket_bulk_transport.h)
- [xla/python/transfer/socket_bulk_transport_test.cc](xla/python/transfer/socket_bulk_transport_test.cc)
- [xla/python/transfer/streaming.cc](xla/python/transfer/streaming.cc)
- [xla/python/transfer/streaming.h](xla/python/transfer/streaming.h)
- [xla/python/transfer/streaming_ifrt.cc](xla/python/transfer/streaming_ifrt.cc)
- [xla/python/transfer/streaming_ifrt.h](xla/python/transfer/streaming_ifrt.h)
- [xla/python/transfer/streaming_ifrt_test.cc](xla/python/transfer/streaming_ifrt_test.cc)
- [xla/python/transfer/streaming_test.cc](xla/python/transfer/streaming_test.cc)
- [xla/python/transfer/transfer_socket.proto](xla/python/transfer/transfer_socket.proto)

</details>



## Purpose and Scope

This document describes XLA's mechanisms for coordinating distributed execution and transferring data between hosts and devices in multi-node environments. It covers the **Coordination Service** for cluster-wide synchronization and the **Streaming Transfer System** for efficient multi-host buffer transfers.

For client-level APIs and buffer management, see [PjRT StreamExecutor Client](#6.1). For distributed execution strategies including SPMD partitioning, see [SPMD Partitioning](#7.1).

---

## Distributed Coordination Service

The Coordination Service is used for controlling and coordinating distributed execution in a cluster of multiple tasks. It tracks cluster configurations, monitors member health, and facilitates synchronization via barriers and key-value storage.

### Architecture and Lifecycle

The system consists of a centralized `CoordinationService` (the leader) and multiple `CoordinationServiceAgent` instances (one per task/host).

```mermaid
graph TB
    subgraph "Leader Host"
        Service["CoordinationService"]
        KVStore["KeyValueStore"]
        BarrierMgr["Barrier Manager"]
    end
    
    subgraph "Worker Host 1"
        Agent1["CoordinationServiceAgent"]
        Client1["CoordinationClient (gRPC)"]
    end
    
    subgraph "Worker Host N"
        AgentN["CoordinationServiceAgent"]
        ClientN["CoordinationClient (gRPC)"]
    end
    
    Agent1 -- "RegisterTask / Heartbeat" --> Client1
    AgentN -- "RegisterTask / Heartbeat" --> ClientN
    Client1 -- "RPC" --> Service
    ClientN -- "RPC" --> Service
    
    Service --> KVStore
    Service --> BarrierMgr
```

**Key Entities:**
- `CoordinationService`: Deployed on one host to handle requests and store configuration [xla/pjrt/distributed/coordination/coordination_service.h:63-106]().
- `CoordinationServiceAgent`: Resides on each task to interact with the service [xla/pjrt/distributed/coordination/coordination_service_agent.h:58-92]().
- `CoordinationClient`: Abstract interface for communication between agent and service [xla/pjrt/distributed/coordination/coordination_client.h:53-60]().

**Sources:** [xla/pjrt/distributed/coordination/coordination_service.h:47-63](), [xla/pjrt/distributed/coordination/coordination_service_agent.cc:74-92]()

### Task Registration and Health Monitoring

Tasks must register with the service before participating in coordinated operations. The service tracks task status via `TaskState` [xla/pjrt/distributed/coordination/coordination_service.cc:109-134]().

1.  **Registration**: Agents call `Connect()`, which retries `RegisterTask` with exponential backoff [xla/pjrt/distributed/coordination/coordination_service_agent.cc:122-179]().
2.  **Heartbeats**: Agents maintain a heartbeat loop. If a task fails to send a heartbeat within `heartbeat_timeout`, the service considers it disconnected or failed [xla/pjrt/distributed/coordination/coordination_service.cc:198-210]().
3.  **Incarnation IDs**: Used to detect task restarts. If a task re-registers with a new `IncarnationId`, the service identifies a crash/restart [xla/pjrt/distributed/coordination/coordination_service.cc:141-156]().

**Sources:** [xla/pjrt/distributed/coordination/coordination_service.cc:135-156](), [xla/pjrt/distributed/coordination/coordination_service_agent.cc:122-192]()

### Key-Value Store and Barriers

The service provides a distributed `KeyValueStore` for propagating configuration (e.g., network addresses) across the cluster [xla/pjrt/distributed/coordination/coordination_service.h:167-185]().

-   **WaitAtBarrier**: Blocks tasks until a specified number of participants reach the barrier. This is critical for synchronized initialization and shutdown [xla/pjrt/distributed/coordination/coordination_service.h:191-203]().
-   **Shutdown**: A global barrier can be imposed during shutdown to ensure all tasks finish before the service stops [xla/pjrt/distributed/coordination/coordination_service.cc:70-72]().

**Sources:** [xla/pjrt/distributed/coordination/coordination_service.h:167-203](), [xla/pjrt/distributed/coordination/coordination_service.cc:59-72]()

---

## Multi-Host Buffer Transfers

XLA provides a high-performance streaming transfer system for moving large buffers between hosts, particularly for IFRT (Interim Framework Runtime).

### Streaming Transfer Architecture

The streaming system uses a "Pull" model where the destination host requests chunks of data from the source.

```mermaid
graph LR
    subgraph "Source Host"
        SrcBuffer["PjRtBuffer / Device Memory"]
        Copier["PremappedCopierState"]
        BulkTrans["SocketBulkTransport"]
    end
    
    subgraph "Destination Host"
        DestBuffer["PjRtBuffer / Device Memory"]
        ChunkDest["ChunkDestination"]
        PullTable["PullTable"]
    end
    
    PullTable -- "Request Chunk" --> BulkTrans
    BulkTrans -- "DMA Copy" --> Copier
    Copier -- "Data Stream" --> ChunkDest
    ChunkDest --> DestBuffer
```

**Core Components:**
- `ChunkDestination`: Interface for receiving data chunks into a buffer [xla/python/transfer/streaming.h:43-57]().
- `PremappedCopierState`: Manages parallel DMA copies from device memory into host-mapped scratch space [xla/python/transfer/streaming_ifrt.cc:113-125]().
- `SocketBulkTransport`: Handles the low-level socket communication for bulk data movement [xla/python/transfer/socket_bulk_transport.h:42-60]().

**Sources:** [xla/python/transfer/streaming.h:43-57](), [xla/python/transfer/streaming_ifrt.cc:113-125]()

### DMA Mapping and Zero-Copy

To achieve high throughput, host memory used for transfers is DMA-mapped to the accelerator.

-   **MapPjrtMemory**: Uses `pjrt_client->DmaMap` to register host memory with the GPU driver [xla/python/transfer/streaming_ifrt.cc:68-81]().
-   **PremappedCopierState**: Schedules `DmaCopyChunk` operations that copy data from device to DMA-mapped host memory asynchronously [xla/python/transfer/streaming_ifrt.cc:127-144]().
-   **SlabAllocator**: Manages chunks of DMA-mapped memory to avoid repeated allocation overhead [xla/python/transfer/pjrt_transfer_server.cc:174-177]().

**Sources:** [xla/python/transfer/streaming_ifrt.cc:68-111](), [xla/python/transfer/pjrt_transfer_server.cc:170-177]()

### PjRt Transfer Server

The `PjRtTransferServer` integrates the coordination service with the streaming system. It advertises its socket address via the `KeyValueStore` so other hosts can initiate transfers [xla/python/transfer/pjrt_transfer_server.cc:164-169]().

```mermaid
sequenceDiagram
    participant Dest as Destination Host
    participant KV as KeyValueStore
    participant Server as PjRtTransferServer (Source)
    
    Server->>KV: Set("ifrt_cross_host_socket_address_N", address)
    Dest->>KV: Get("ifrt_cross_host_socket_address_N")
    Dest->>Server: Connect and Request Pull
    Server->>Dest: Stream Data Chunks
```

**Key Logic:**
- `StartTransferServer()`: Populates the KV store and initializes the `SocketServer` [xla/python/transfer/pjrt_transfer_server.cc:164-182]().
- `MakePjRtTransferServerFactory()`: Configures the server with transfer sizes and timeouts [xla/python/transfer/pjrt_transfer_server.cc:124-162]().

**Sources:** [xla/python/transfer/pjrt_transfer_server.cc:97-122](), [xla/python/transfer/pjrt_transfer_server.cc:164-182]()

---

## Transfer Synchronization and Errors

### Event-Based Flow
Transfers are integrated with XLA's asynchronous execution model using `tsl::Future`.
- `DmaCopyChunk` returns a `tsl::Future<>` that completes when the device-to-host copy is done [xla/python/transfer/streaming_ifrt.cc:103-105]().
- `PremappedCopierState` ensures work items are flushed in order and buffers are returned to the pool only after the transfer is acknowledged [xla/python/transfer/streaming_ifrt.cc:171-192]().

### Error Propagation
- **Poisoning**: If a connection or transfer fails, the `ChunkDestination` is "poisoned" with an error status, which propagates to the waiting computation [xla/python/transfer/socket-server.cc:104-112]().
- **Coordination Errors**: The `CoordinationService` can report permanent task errors, causing all agents to enter an error state and abort ongoing work [xla/pjrt/distributed/coordination/coordination_service.cc:76-87]().

**Sources:** [xla/python/transfer/streaming_ifrt.cc:171-192](), [xla/python/transfer/socket-server.cc:104-123](), [xla/pjrt/distributed/coordination/coordination_service.cc:76-87]()

---

# Page: PjRT C API and Plugin System

# PjRT C API and Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/pjrt/BUILD](xla/pjrt/BUILD)
- [xla/pjrt/abstract_tracked_device_buffer.cc](xla/pjrt/abstract_tracked_device_buffer.cc)
- [xla/pjrt/abstract_tracked_device_buffer.h](xla/pjrt/abstract_tracked_device_buffer.h)
- [xla/pjrt/c/BUILD](xla/pjrt/c/BUILD)
- [xla/pjrt/c/CHANGELOG.md](xla/pjrt/c/CHANGELOG.md)
- [xla/pjrt/c/pjrt_c_api.h](xla/pjrt/c/pjrt_c_api.h)
- [xla/pjrt/c/pjrt_c_api_cpu_internal.cc](xla/pjrt/c/pjrt_c_api_cpu_internal.cc)
- [xla/pjrt/c/pjrt_c_api_gpu_internal.cc](xla/pjrt/c/pjrt_c_api_gpu_internal.cc)
- [xla/pjrt/c/pjrt_c_api_gpu_test.cc](xla/pjrt/c/pjrt_c_api_gpu_test.cc)
- [xla/pjrt/c/pjrt_c_api_shardings_extension.h](xla/pjrt/c/pjrt_c_api_shardings_extension.h)
- [xla/pjrt/c/pjrt_c_api_test.cc](xla/pjrt/c/pjrt_c_api_test.cc)
- [xla/pjrt/c/pjrt_c_api_wrapper_impl.cc](xla/pjrt/c/pjrt_c_api_wrapper_impl.cc)
- [xla/pjrt/c/pjrt_c_api_wrapper_impl.h](xla/pjrt/c/pjrt_c_api_wrapper_impl.h)
- [xla/pjrt/c_api_client/BUILD](xla/pjrt/c_api_client/BUILD)
- [xla/pjrt/c_api_client/pjrt_c_api_client.cc](xla/pjrt/c_api_client/pjrt_c_api_client.cc)
- [xla/pjrt/c_api_client/pjrt_c_api_client.h](xla/pjrt/c_api_client/pjrt_c_api_client.h)
- [xla/pjrt/c_api_client/pjrt_c_api_client_test.cc](xla/pjrt/c_api_client/pjrt_c_api_client_test.cc)
- [xla/pjrt/c_api_client/pjrt_c_api_client_tpu_test.cc](xla/pjrt/c_api_client/pjrt_c_api_client_tpu_test.cc)
- [xla/pjrt/common_pjrt_client.cc](xla/pjrt/common_pjrt_client.cc)
- [xla/pjrt/common_pjrt_client.h](xla/pjrt/common_pjrt_client.h)
- [xla/pjrt/cpu/BUILD](xla/pjrt/cpu/BUILD)
- [xla/pjrt/cpu/cpu_client.cc](xla/pjrt/cpu/cpu_client.cc)
- [xla/pjrt/cpu/cpu_client.h](xla/pjrt/cpu/cpu_client.h)
- [xla/pjrt/cpu/cpu_client_test.cc](xla/pjrt/cpu/cpu_client_test.cc)
- [xla/pjrt/cpu/raw_buffer.cc](xla/pjrt/cpu/raw_buffer.cc)
- [xla/pjrt/cpu/raw_buffer.h](xla/pjrt/cpu/raw_buffer.h)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.cc](xla/pjrt/cpu/tracked_cpu_device_buffer.cc)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.h](xla/pjrt/cpu/tracked_cpu_device_buffer.h)
- [xla/pjrt/gpu/BUILD](xla/pjrt/gpu/BUILD)
- [xla/pjrt/gpu/se_gpu_pjrt_client.cc](xla/pjrt/gpu/se_gpu_pjrt_client.cc)
- [xla/pjrt/gpu/se_gpu_pjrt_client.h](xla/pjrt/gpu/se_gpu_pjrt_client.h)
- [xla/pjrt/gpu/se_gpu_pjrt_client_test.cc](xla/pjrt/gpu/se_gpu_pjrt_client_test.cc)
- [xla/pjrt/infer_dispatch_info.cc](xla/pjrt/infer_dispatch_info.cc)
- [xla/pjrt/infer_dispatch_info.h](xla/pjrt/infer_dispatch_info.h)
- [xla/pjrt/pjrt_stream_executor_client.cc](xla/pjrt/pjrt_stream_executor_client.cc)
- [xla/pjrt/pjrt_stream_executor_client.h](xla/pjrt/pjrt_stream_executor_client.h)
- [xla/pjrt/plugin/xla_cpu/cpu_client_options.h](xla/pjrt/plugin/xla_cpu/cpu_client_options.h)
- [xla/pjrt/plugin/xla_cpu/cpu_memory.h](xla/pjrt/plugin/xla_cpu/cpu_memory.h)
- [xla/pjrt/raw_buffer.cc](xla/pjrt/raw_buffer.cc)
- [xla/pjrt/raw_buffer.h](xla/pjrt/raw_buffer.h)
- [xla/pjrt/se_raw_buffer.cc](xla/pjrt/se_raw_buffer.cc)
- [xla/pjrt/se_raw_buffer.h](xla/pjrt/se_raw_buffer.h)
- [xla/pjrt/tracked_device_buffer.cc](xla/pjrt/tracked_device_buffer.cc)
- [xla/pjrt/tracked_device_buffer.h](xla/pjrt/tracked_device_buffer.h)

</details>



The PjRT C API provides a stable, hardware-agnostic Application Binary Interface (ABI) that allows hardware vendors to implement XLA backends as plugins. This system decouples the XLA framework from specific hardware implementations, enabling vendors to distribute pre-compiled binary plugins that can be loaded at runtime by frameworks like JAX or TensorFlow.

## Overview and Purpose

The primary goal of the PjRT C API is to provide a stable interface for high-performance machine learning runtimes [xla/pjrt/c/pjrt_c_api.h:1](). It defines a set of C-compatible structures and function pointers that encapsulate the functionality of the C++ `PjRtClient`, `PjRtBuffer`, and `PjRtExecutable` abstractions.

Key components of the system include:
*   **The C API Definition**: A collection of C structs (e.g., `PJRT_Api`) and function signatures [xla/pjrt/c/pjrt_c_api.h:1455-1598]().
*   **The C API Wrapper**: A server-side implementation that wraps an existing C++ PjRT implementation into the C API [xla/pjrt/c/pjrt_c_api_wrapper_impl.cc:16-30]().
*   **The PjRtCApiClient**: A client-side C++ implementation that consumes a PjRT C API plugin and exposes it back as a standard C++ `PjRtClient` [xla/pjrt/c_api_client/pjrt_c_api_client.h:58-65]().

### Data Flow: Plugin Loading and Execution

The following diagram illustrates how a framework interacts with a hardware plugin through the C API layers.

**PjRT Plugin Architecture Data Flow**
```mermaid
graph TD
    subgraph "Framework Space (C++)"
        A["Framework (e.g. JAX)"] -- "Calls" --> B["PjRtCApiClient"]
    end

    subgraph "Plugin Boundary (C API ABI)"
        B -- "PJRT_Client_Create" --> C["PJRT_Api (Function Pointers)"]
    end

    subgraph "Hardware Plugin (Shared Library)"
        C -- "Dispatches to" --> D["pjrt::PjRtCApiWrapper"]
        D -- "Wraps" --> E["Vendor PjRtClient (C++)"]
        E -- "Interacts with" --> F["Hardware Driver"]
    end

    F -- "Data/Events" --> E
    E -- "Wrapped Objects" --> D
    D -- "Opaque Handles" --> B
```
Sources: [xla/pjrt/c_api_client/pjrt_c_api_client.h:58-65](), [xla/pjrt/c/pjrt_c_api.h:1455-1598](), [xla/pjrt/c/pjrt_c_api_wrapper_impl.cc:16-30]()

## The PjRT C API Interface

The API is centered around the `PJRT_Api` struct, which serves as a vtable containing version information and function pointers for all PjRT operations [xla/pjrt/c/pjrt_c_api.h:1455-1598]().

### Core Entities and Handles

The API uses opaque handles to represent C++ objects:
*   `PJRT_Client*`: Represents a `xla::PjRtClient`.
*   `PJRT_Buffer*`: Represents a `xla::PjRtBuffer`.
*   `PJRT_Executable*`: Represents a `xla::PjRtLoadedExecutable`.
*   `PJRT_Event*`: Represents a `xla::PjRtDeviceEvent`.

### Versioning and Extensions

The API uses a semantic versioning scheme documented in a changelog [xla/pjrt/c/CHANGELOG.md:1](). Compatibility is maintained via:
1.  **Struct Padding**: `struct_size` fields in every struct allow for adding new fields without breaking ABI [xla/pjrt/c/pjrt_c_api.h:263]().
2.  **Extension Mechanism**: A linked list of `PJRT_Extension_Base` structs allows for optional, backend-specific features like TPU topology or custom FFI handlers [xla/pjrt/c/pjrt_c_api.h:1437-1453]().

**Key Extension Types:**
| Extension | Purpose | File Reference |
| :--- | :--- | :--- |
| `PJRT_Extension_Type_TpuTopology` | TPU-specific topology metadata | [xla/pjrt/c/pjrt_c_api_tpu_topology_extension.h]() |
| `PJRT_Extension_Type_Layouts` | Advanced layout support | [xla/pjrt/c/pjrt_c_api_layouts_extension.h]() |
| `PJRT_Extension_Type_FFI` | Foreign Function Interface integration | [xla/pjrt/c/pjrt_c_api_ffi_extension.h]() |

Sources: [xla/pjrt/c/pjrt_c_api.h:263](), [xla/pjrt/c/CHANGELOG.md:1](), [xla/pjrt/c_api_client/pjrt_c_api_client.cc:147-155]()

## C API Wrapper Implementation

The "Wrapper" is the component that hardware vendors use to expose their C++ PjRT implementation as a C API plugin. It converts C++ exceptions/statuses into `PJRT_Error` codes and manages the lifecycle of opaque handles.

### Implementation Logic
The wrapper implementation (often found in `pjrt_c_api_wrapper_impl.cc`) provides logic to:
*   **Convert Status**: `pjrt::PjrtErrorToStatus` and `pjrt::StatusToPjrtError` bridge XLA's internal status with C-compatible error pointers [xla/pjrt/c/pjrt_c_api_status_utils.h]().
*   **Handle Mapping**: Maintains maps between C++ objects and C handles, such as `c_device_from_cpp_device` [xla/pjrt/c/pjrt_c_api_wrapper_impl.cc:102-106]().
*   **Cost Analysis**: Populates `PJRT_NamedValue` arrays for executable performance metrics [xla/pjrt/c/pjrt_c_api_wrapper_impl.cc:120-162]().

**Mapping Logic Diagram**
```mermaid
classDiagram
    class PJRT_Client {
        +PjRtClient* cpp_client
        +std::map~PjRtDevice, PJRT_Device~ c_device_from_cpp_device
    }
    class PJRT_Buffer {
        +PjRtBuffer* cpp_buffer
    }
    class PJRT_Executable {
        +PjRtLoadedExecutable* cpp_executable
        +vector~PJRT_NamedValue~ cost_analysis_properties
    }
    
    PJRT_Client --> "1..*" PJRT_Device : manages
    PJRT_Buffer --> "1" PJRT_Client : belongs to
    PJRT_Executable --> "1" PJRT_Client : compiled for
```
Sources: [xla/pjrt/c/pjrt_c_api_wrapper_impl.cc:100-106](), [xla/pjrt/c/pjrt_c_api_wrapper_impl.cc:120-135]()

## PjRtCApiClient: Consuming Plugins

The `PjRtCApiClient` is a C++ class that implements the `PjRtClient` interface by wrapping a `PJRT_Api*` vtable. This allows XLA-based frameworks to treat a C API plugin as if it were a native C++ client.

### Initialization
The client is typically initialized by loading a shared library, looking up a symbol (usually `GetPjrtApi`), and calling the init function [xla/pjrt/c_api_client/pjrt_c_api_client.cc:139-145]().

### Key Functionalities
1.  **Topology Management**: It uses `PjRtCApiTopologyDescription` to mirror the hardware topology provided by the C API [xla/pjrt/c_api_client/pjrt_c_api_client.cc:139-145]().
2.  **Buffer Management**: Implements `BufferFromHostBuffer` by calling the `PJRT_Client_BufferFromHostBuffer` function pointer [xla/pjrt/c_api_client/pjrt_c_api_client.cc:1152-1170]().
3.  **Asynchronous Execution**: Manages `PJRT_Event` handles to provide `xla::Future` objects for asynchronous operations [xla/pjrt/c_api_client/pjrt_c_api_client.cc:126-135]().

### Extension Handling
The `PjRtCApiClient` scans the `extension_start` linked list during initialization and stores them in a flat hash map for O(1) lookup of features like the `HostAllocator` [xla/pjrt/c_api_client/pjrt_c_api_client.cc:147-155]().

**Client Initialization Flow**
```mermaid
sequenceDiagram
    participant App as Application
    participant CClient as PjRtCApiClient
    participant Plugin as Shared Library (C API)

    App->>CClient: Create(api_ptr)
    CClient->>Plugin: PJRT_Client_Create(args)
    Plugin-->>CClient: PJRT_Client* (Opaque Handle)
    CClient->>Plugin: PJRT_Client_Devices(c_client)
    Plugin-->>CClient: Array of PJRT_Device*
    CClient->>CClient: Wrap C devices into PjRtCApiDevice objects
    CClient->>Plugin: Find Extensions (Layouts, FFI, etc.)
    CClient-->>App: std::unique_ptr<PjRtClient>
```
Sources: [xla/pjrt/c_api_client/pjrt_c_api_client.cc:139-155](), [xla/pjrt/c_api_client/pjrt_c_api_client.cc:158-166]()

## Implementation Details: Buffer Sequencing

PjRT relies on `BufferSequencingEvent` and `tracked_device_buffer` for correctness in asynchronous execution [xla/pjrt/pjrt_stream_executor_client.cc:55-57](). In the C API context:
*   The C API implementation must ensure that `PJRT_Event` correctly reflects the completion of device-side work.
*   The `PjRtCApiBuffer` class manages the lifetime of the underlying `PJRT_Buffer*` and ensures that the C API's `PJRT_Buffer_Destroy` is called when the C++ object is destroyed [xla/pjrt/c_api_client/pjrt_c_api_client.cc:129-130]().

### Cross-Host Transfers
For distributed systems, the C API includes a `PJRT_CrossHostTransfers_Extension`. This allows the `PjRtCApiClient` to coordinate transfers between different physical hosts using the plugin's optimized communication stack [xla/pjrt/c_api_client/pjrt_c_api_client.cc:73-78]().

Sources: [xla/pjrt/pjrt_stream_executor_client.cc:55-57](), [xla/pjrt/c_api_client/pjrt_c_api_client.cc:73-78](), [xla/pjrt/c_api_client/pjrt_c_api_client.cc:129-135]()

---

# Page: IFRT and Python Bindings

# IFRT and Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements_lock_3_11.txt](requirements_lock_3_11.txt)
- [requirements_lock_3_12.txt](requirements_lock_3_12.txt)
- [xla/backends/cpu/nanort/BUILD](xla/backends/cpu/nanort/BUILD)
- [xla/backends/cpu/nanort/ifrt_client.cc](xla/backends/cpu/nanort/ifrt_client.cc)
- [xla/backends/cpu/nanort/ifrt_client.h](xla/backends/cpu/nanort/ifrt_client.h)
- [xla/backends/cpu/nanort/ifrt_client_test.cc](xla/backends/cpu/nanort/ifrt_client_test.cc)
- [xla/backends/profiler/gpu/ondevice_event_exporter.h](xla/backends/profiler/gpu/ondevice_event_exporter.h)
- [xla/hlo/ir/tile_assignment.cc](xla/hlo/ir/tile_assignment.cc)
- [xla/hlo/ir/tile_assignment.h](xla/hlo/ir/tile_assignment.h)
- [xla/hlo/ir/tile_assignment_test.cc](xla/hlo/ir/tile_assignment_test.cc)
- [xla/pjrt/pjrt_c_api_client.h](xla/pjrt/pjrt_c_api_client.h)
- [xla/pjrt/pjrt_client.h](xla/pjrt/pjrt_client.h)
- [xla/python/BUILD](xla/python/BUILD)
- [xla/python/_gpu_ondevice_tracing.pyi](xla/python/_gpu_ondevice_tracing.pyi)
- [xla/python/_hlo.pyi](xla/python/_hlo.pyi)
- [xla/python/_hlo_pass.pyi](xla/python/_hlo_pass.pyi)
- [xla/python/_ops.pyi](xla/python/_ops.pyi)
- [xla/python/_profile_data.pyi](xla/python/_profile_data.pyi)
- [xla/python/_profiler.pyi](xla/python/_profiler.pyi)
- [xla/python/_xla_builder.pyi](xla/python/_xla_builder.pyi)
- [xla/python/compile_only_ifrt/BUILD](xla/python/compile_only_ifrt/BUILD)
- [xla/python/compile_only_ifrt/client.cc](xla/python/compile_only_ifrt/client.cc)
- [xla/python/compile_only_ifrt/client.h](xla/python/compile_only_ifrt/client.h)
- [xla/python/gpu_ondevice_tracing.cc](xla/python/gpu_ondevice_tracing.cc)
- [xla/python/hlo.cc](xla/python/hlo.cc)
- [xla/python/ifrt/BUILD](xla/python/ifrt/BUILD)
- [xla/python/ifrt/array_impl_test_lib.cc](xla/python/ifrt/array_impl_test_lib.cc)
- [xla/python/ifrt/array_spec.cc](xla/python/ifrt/array_spec.cc)
- [xla/python/ifrt/array_spec.h](xla/python/ifrt/array_spec.h)
- [xla/python/ifrt/attribute_map.cc](xla/python/ifrt/attribute_map.cc)
- [xla/python/ifrt/attribute_map.h](xla/python/ifrt/attribute_map.h)
- [xla/python/ifrt/attribute_map_test.cc](xla/python/ifrt/attribute_map_test.cc)
- [xla/python/ifrt/client.h](xla/python/ifrt/client.h)
- [xla/python/ifrt/compiler.h](xla/python/ifrt/compiler.h)
- [xla/python/ifrt/custom_call_program_serdes.cc](xla/python/ifrt/custom_call_program_serdes.cc)
- [xla/python/ifrt/dtype.h](xla/python/ifrt/dtype.h)
- [xla/python/ifrt/dtype.proto](xla/python/ifrt/dtype.proto)
- [xla/python/ifrt/executable.h](xla/python/ifrt/executable.h)
- [xla/python/ifrt/executable_serdes.h](xla/python/ifrt/executable_serdes.h)
- [xla/python/ifrt/index_domain.h](xla/python/ifrt/index_domain.h)
- [xla/python/ifrt/ir/BUILD](xla/python/ifrt/ir/BUILD)
- [xla/python/ifrt/ir/atom_program_compiler.h](xla/python/ifrt/ir/atom_program_compiler.h)
- [xla/python/ifrt/ir/basic_atom_program_compiler.cc](xla/python/ifrt/ir/basic_atom_program_compiler.cc)
- [xla/python/ifrt/ir/basic_atom_program_compiler.h](xla/python/ifrt/ir/basic_atom_program_compiler.h)
- [xla/python/ifrt/ir/compilation_utils.cc](xla/python/ifrt/ir/compilation_utils.cc)
- [xla/python/ifrt/ir/compilation_utils.h](xla/python/ifrt/ir/compilation_utils.h)
- [xla/python/ifrt/ir/compiled_ifrt_ir_program.cc](xla/python/ifrt/ir/compiled_ifrt_ir_program.cc)
- [xla/python/ifrt/ir/compiled_ifrt_ir_program.h](xla/python/ifrt/ir/compiled_ifrt_ir_program.h)
- [xla/python/ifrt/ir/compiler.cc](xla/python/ifrt/ir/compiler.cc)
- [xla/python/ifrt/ir/compiler.h](xla/python/ifrt/ir/compiler.h)
- [xla/python/ifrt/ir/ifrt_dialect.cc](xla/python/ifrt/ir/ifrt_dialect.cc)
- [xla/python/ifrt/ir/ifrt_dialect.td](xla/python/ifrt/ir/ifrt_dialect.td)
- [xla/python/ifrt/ir/ifrt_ir_compile_options.proto](xla/python/ifrt/ir/ifrt_ir_compile_options.proto)
- [xla/python/ifrt/ir/ifrt_ir_executable_version.cc](xla/python/ifrt/ir/ifrt_ir_executable_version.cc)
- [xla/python/ifrt/ir/ifrt_ir_executable_version.h](xla/python/ifrt/ir/ifrt_ir_executable_version.h)
- [xla/python/ifrt/ir/ifrt_ir_loaded_executable.cc](xla/python/ifrt/ir/ifrt_ir_loaded_executable.cc)
- [xla/python/ifrt/ir/ifrt_ir_loaded_executable.h](xla/python/ifrt/ir/ifrt_ir_loaded_executable.h)
- [xla/python/ifrt/ir/ifrt_ir_loaded_executable_test_base.cc](xla/python/ifrt/ir/ifrt_ir_loaded_executable_test_base.cc)
- [xla/python/ifrt/ir/ifrt_ir_loaded_executable_test_base.h](xla/python/ifrt/ir/ifrt_ir_loaded_executable_test_base.h)
- [xla/python/ifrt/ir/ifrt_ir_loaded_executable_test_lib.cc](xla/python/ifrt/ir/ifrt_ir_loaded_executable_test_lib.cc)
- [xla/python/ifrt/ir/ifrt_ir_program.cc](xla/python/ifrt/ir/ifrt_ir_program.cc)
- [xla/python/ifrt/ir/ifrt_ir_program.h](xla/python/ifrt/ir/ifrt_ir_program.h)
- [xla/python/ifrt/ir/program_interpreter.cc](xla/python/ifrt/ir/program_interpreter.cc)
- [xla/python/ifrt/ir/program_interpreter.h](xla/python/ifrt/ir/program_interpreter.h)
- [xla/python/ifrt/ir/program_memory_tracer.cc](xla/python/ifrt/ir/program_memory_tracer.cc)
- [xla/python/ifrt/ir/program_memory_tracer.h](xla/python/ifrt/ir/program_memory_tracer.h)
- [xla/python/ifrt/ir/program_memory_tracer_test_lib.cc](xla/python/ifrt/ir/program_memory_tracer_test_lib.cc)
- [xla/python/ifrt/ir/tests/ifrt-translate.cc](xla/python/ifrt/ir/tests/ifrt-translate.cc)
- [xla/python/ifrt/ir/tests/ifrt_insert_copy_arrays_reuse.mlir](xla/python/ifrt/ir/tests/ifrt_insert_copy_arrays_reuse.mlir)
- [xla/python/ifrt/ir/tests/verify_call.mlir](xla/python/ifrt/ir/tests/verify_call.mlir)
- [xla/python/ifrt/ir/tests/vifrt/ifrt_legalize_to_vifrt.0_3_0.mlir.bytes](xla/python/ifrt/ir/tests/vifrt/ifrt_legalize_to_vifrt.0_3_0.mlir.bytes)
- [xla/python/ifrt/ir/transforms/BUILD](xla/python/ifrt/ir/transforms/BUILD)
- [xla/python/ifrt/ir/transforms/ifrt_atom_programs_from_vhlo_pass.cc](xla/python/ifrt/ir/transforms/ifrt_atom_programs_from_vhlo_pass.cc)
- [xla/python/ifrt/ir/transforms/ifrt_atom_programs_to_vhlo_pass.cc](xla/python/ifrt/ir/transforms/ifrt_atom_programs_to_vhlo_pass.cc)
- [xla/python/ifrt/ir/transforms/ifrt_insert_copy_arrays_reuse_pass.cc](xla/python/ifrt/ir/transforms/ifrt_insert_copy_arrays_reuse_pass.cc)
- [xla/python/ifrt/ir/transforms/ifrt_precompile_atom_program_preprocessing_pass.cc](xla/python/ifrt/ir/transforms/ifrt_precompile_atom_program_preprocessing_pass.cc)
- [xla/python/ifrt/ir/transforms/ifrt_to_dot_pass.cc](xla/python/ifrt/ir/transforms/ifrt_to_dot_pass.cc)
- [xla/python/ifrt/ir/transforms/passes.cc](xla/python/ifrt/ir/transforms/passes.cc)
- [xla/python/ifrt/ir/transforms/passes.h](xla/python/ifrt/ir/transforms/passes.h)
- [xla/python/ifrt/ir/transforms/passes.td](xla/python/ifrt/ir/transforms/passes.td)
- [xla/python/ifrt/ir/transforms/utils.cc](xla/python/ifrt/ir/transforms/utils.cc)
- [xla/python/ifrt/ir/transforms/utils.h](xla/python/ifrt/ir/transforms/utils.h)
- [xla/python/ifrt/layout.cc](xla/python/ifrt/layout.cc)
- [xla/python/ifrt/layout.h](xla/python/ifrt/layout.h)
- [xla/python/ifrt/layout_test.cc](xla/python/ifrt/layout_test.cc)
- [xla/python/ifrt/memory.cc](xla/python/ifrt/memory.cc)
- [xla/python/ifrt/memory.h](xla/python/ifrt/memory.h)
- [xla/python/ifrt/mock.cc](xla/python/ifrt/mock.cc)
- [xla/python/ifrt/mock.h](xla/python/ifrt/mock.h)
- [xla/python/ifrt/remap_impl_test_lib.cc](xla/python/ifrt/remap_impl_test_lib.cc)
- [xla/python/ifrt/remap_plan.cc](xla/python/ifrt/remap_plan.cc)
- [xla/python/ifrt/remap_plan.h](xla/python/ifrt/remap_plan.h)
- [xla/python/ifrt/remap_plan.proto](xla/python/ifrt/remap_plan.proto)
- [xla/python/ifrt/remap_plan_test.cc](xla/python/ifrt/remap_plan_test.cc)
- [xla/python/ifrt/serdes.cc](xla/python/ifrt/serdes.cc)
- [xla/python/ifrt/serdes_test.cc](xla/python/ifrt/serdes_test.cc)
- [xla/python/ifrt/shape.cc](xla/python/ifrt/shape.cc)
- [xla/python/ifrt/shape.h](xla/python/ifrt/shape.h)
- [xla/python/ifrt/shape_test.cc](xla/python/ifrt/shape_test.cc)
- [xla/python/ifrt/sharding.cc](xla/python/ifrt/sharding.cc)
- [xla/python/ifrt/sharding.h](xla/python/ifrt/sharding.h)
- [xla/python/ifrt/sharding_serdes.cc](xla/python/ifrt/sharding_serdes.cc)
- [xla/python/ifrt/sharding_test.cc](xla/python/ifrt/sharding_test.cc)
- [xla/python/ifrt/test_util.cc](xla/python/ifrt/test_util.cc)
- [xla/python/ifrt/test_util.h](xla/python/ifrt/test_util.h)
- [xla/python/ifrt/tuple_impl_test_lib.cc](xla/python/ifrt/tuple_impl_test_lib.cc)
- [xla/python/ifrt/user_context.cc](xla/python/ifrt/user_context.cc)
- [xla/python/ifrt/user_context.h](xla/python/ifrt/user_context.h)
- [xla/python/ifrt/user_context_registry.cc](xla/python/ifrt/user_context_registry.cc)
- [xla/python/ifrt/user_context_registry.h](xla/python/ifrt/user_context_registry.h)
- [xla/python/ifrt/user_context_registry_test.cc](xla/python/ifrt/user_context_registry_test.cc)
- [xla/python/ifrt/user_context_status_util.cc](xla/python/ifrt/user_context_status_util.cc)
- [xla/python/ifrt/user_context_status_util.h](xla/python/ifrt/user_context_status_util.h)
- [xla/python/ifrt/user_context_status_util_test.cc](xla/python/ifrt/user_context_status_util_test.cc)
- [xla/python/ifrt/user_context_test.cc](xla/python/ifrt/user_context_test.cc)
- [xla/python/ifrt/user_context_test_util.h](xla/python/ifrt/user_context_test_util.h)
- [xla/python/ifrt/value.h](xla/python/ifrt/value.h)
- [xla/python/ifrt_proxy/client/BUILD](xla/python/ifrt_proxy/client/BUILD)
- [xla/python/ifrt_proxy/client/array.cc](xla/python/ifrt_proxy/client/array.cc)
- [xla/python/ifrt_proxy/client/array.h](xla/python/ifrt_proxy/client/array.h)
- [xla/python/ifrt_proxy/client/array_test.cc](xla/python/ifrt_proxy/client/array_test.cc)
- [xla/python/ifrt_proxy/client/client.cc](xla/python/ifrt_proxy/client/client.cc)
- [xla/python/ifrt_proxy/client/client.h](xla/python/ifrt_proxy/client/client.h)
- [xla/python/ifrt_proxy/client/client_test.cc](xla/python/ifrt_proxy/client/client_test.cc)
- [xla/python/ifrt_proxy/client/compiler.cc](xla/python/ifrt_proxy/client/compiler.cc)
- [xla/python/ifrt_proxy/client/compiler.h](xla/python/ifrt_proxy/client/compiler.h)
- [xla/python/ifrt_proxy/client/compiler_test.cc](xla/python/ifrt_proxy/client/compiler_test.cc)
- [xla/python/ifrt_proxy/client/executable.cc](xla/python/ifrt_proxy/client/executable.cc)
- [xla/python/ifrt_proxy/client/executable.h](xla/python/ifrt_proxy/client/executable.h)
- [xla/python/ifrt_proxy/client/executable_test.cc](xla/python/ifrt_proxy/client/executable_test.cc)
- [xla/python/ifrt_proxy/client/grpc_client.cc](xla/python/ifrt_proxy/client/grpc_client.cc)
- [xla/python/ifrt_proxy/client/grpc_client_session_test.cc](xla/python/ifrt_proxy/client/grpc_client_session_test.cc)
- [xla/python/ifrt_proxy/client/mpmd_executable.cc](xla/python/ifrt_proxy/client/mpmd_executable.cc)
- [xla/python/ifrt_proxy/client/mpmd_executable.h](xla/python/ifrt_proxy/client/mpmd_executable.h)
- [xla/python/ifrt_proxy/client/mpmd_executable_test.cc](xla/python/ifrt_proxy/client/mpmd_executable_test.cc)
- [xla/python/ifrt_proxy/client/rpc_helper.cc](xla/python/ifrt_proxy/client/rpc_helper.cc)
- [xla/python/ifrt_proxy/client/rpc_helper.h](xla/python/ifrt_proxy/client/rpc_helper.h)
- [xla/python/ifrt_proxy/common/VERSION.md](xla/python/ifrt_proxy/common/VERSION.md)
- [xla/python/ifrt_proxy/common/ifrt_service.proto](xla/python/ifrt_proxy/common/ifrt_service.proto)
- [xla/python/ifrt_proxy/common/versions.h](xla/python/ifrt_proxy/common/versions.h)
- [xla/python/ifrt_proxy/contrib/pathways/BUILD](xla/python/ifrt_proxy/contrib/pathways/BUILD)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator.proto](xla/python/ifrt_proxy/contrib/pathways/status_annotator.proto)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.cc](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.cc)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.h](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.h)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util_test.cc](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util_test.cc)
- [xla/python/ifrt_proxy/integration_tests/array_impl_test_tfrt_cpu.cc](xla/python/ifrt_proxy/integration_tests/array_impl_test_tfrt_cpu.cc)
- [xla/python/ifrt_proxy/integration_tests/client_impl_test_tfrt_cpu.cc](xla/python/ifrt_proxy/integration_tests/client_impl_test_tfrt_cpu.cc)
- [xla/python/ifrt_proxy/integration_tests/executable_impl_test_tfrt_cpu.cc](xla/python/ifrt_proxy/integration_tests/executable_impl_test_tfrt_cpu.cc)
- [xla/python/ifrt_proxy/integration_tests/remap_impl_test_tfrt_cpu.cc](xla/python/ifrt_proxy/integration_tests/remap_impl_test_tfrt_cpu.cc)
- [xla/python/ifrt_proxy/integration_tests/scoped_pjrt_cpu_via_proxy.h](xla/python/ifrt_proxy/integration_tests/scoped_pjrt_cpu_via_proxy.h)
- [xla/python/ifrt_proxy/server/BUILD](xla/python/ifrt_proxy/server/BUILD)
- [xla/python/ifrt_proxy/server/ifrt_backend.cc](xla/python/ifrt_proxy/server/ifrt_backend.cc)
- [xla/python/ifrt_proxy/server/ifrt_backend.h](xla/python/ifrt_proxy/server/ifrt_backend.h)
- [xla/python/ifrt_proxy/server/ifrt_backend_test.cc](xla/python/ifrt_proxy/server/ifrt_backend_test.cc)
- [xla/python/literal_type_casters.h](xla/python/literal_type_casters.h)
- [xla/python/nb_helpers.h](xla/python/nb_helpers.h)
- [xla/python/ops.cc](xla/python/ops.cc)
- [xla/python/pjrt_ifrt/BUILD](xla/python/pjrt_ifrt/BUILD)
- [xla/python/pjrt_ifrt/basic_string_array.cc](xla/python/pjrt_ifrt/basic_string_array.cc)
- [xla/python/pjrt_ifrt/basic_string_array.h](xla/python/pjrt_ifrt/basic_string_array.h)
- [xla/python/pjrt_ifrt/basic_string_array_test.cc](xla/python/pjrt_ifrt/basic_string_array_test.cc)
- [xla/python/pjrt_ifrt/executable_metadata.proto](xla/python/pjrt_ifrt/executable_metadata.proto)
- [xla/python/pjrt_ifrt/pjrt_array.cc](xla/python/pjrt_ifrt/pjrt_array.cc)
- [xla/python/pjrt_ifrt/pjrt_array.h](xla/python/pjrt_ifrt/pjrt_array.h)
- [xla/python/pjrt_ifrt/pjrt_attribute_map_util.cc](xla/python/pjrt_ifrt/pjrt_attribute_map_util.cc)
- [xla/python/pjrt_ifrt/pjrt_attribute_map_util_test.cc](xla/python/pjrt_ifrt/pjrt_attribute_map_util_test.cc)
- [xla/python/pjrt_ifrt/pjrt_client.cc](xla/python/pjrt_ifrt/pjrt_client.cc)
- [xla/python/pjrt_ifrt/pjrt_client.h](xla/python/pjrt_ifrt/pjrt_client.h)
- [xla/python/pjrt_ifrt/pjrt_compiler.cc](xla/python/pjrt_ifrt/pjrt_compiler.cc)
- [xla/python/pjrt_ifrt/pjrt_compiler.h](xla/python/pjrt_ifrt/pjrt_compiler.h)
- [xla/python/pjrt_ifrt/pjrt_dtype.cc](xla/python/pjrt_ifrt/pjrt_dtype.cc)
- [xla/python/pjrt_ifrt/pjrt_executable.cc](xla/python/pjrt_ifrt/pjrt_executable.cc)
- [xla/python/pjrt_ifrt/pjrt_executable.h](xla/python/pjrt_ifrt/pjrt_executable.h)
- [xla/python/pjrt_ifrt/pjrt_layout.cc](xla/python/pjrt_ifrt/pjrt_layout.cc)
- [xla/python/pjrt_ifrt/pjrt_layout.h](xla/python/pjrt_ifrt/pjrt_layout.h)
- [xla/python/pjrt_ifrt/pjrt_layout_test.cc](xla/python/pjrt_ifrt/pjrt_layout_test.cc)
- [xla/python/pjrt_ifrt/pjrt_memory.cc](xla/python/pjrt_ifrt/pjrt_memory.cc)
- [xla/python/pjrt_ifrt/pjrt_tuple.cc](xla/python/pjrt_ifrt/pjrt_tuple.cc)
- [xla/python/pjrt_ifrt/pjrt_tuple.h](xla/python/pjrt_ifrt/pjrt_tuple.h)
- [xla/python/pjrt_ifrt/reshard_impl_test_lib.cc](xla/python/pjrt_ifrt/reshard_impl_test_lib.cc)
- [xla/python/pjrt_ifrt/xla_compiler.h](xla/python/pjrt_ifrt/xla_compiler.h)
- [xla/python/pjrt_ifrt/xla_executable_abi_version.cc](xla/python/pjrt_ifrt/xla_executable_abi_version.cc)
- [xla/python/pjrt_ifrt/xla_executable_abi_version.h](xla/python/pjrt_ifrt/xla_executable_abi_version.h)
- [xla/python/pjrt_ifrt/xla_executable_impl_test_lib.cc](xla/python/pjrt_ifrt/xla_executable_impl_test_lib.cc)
- [xla/python/pjrt_ifrt/xla_executable_version.cc](xla/python/pjrt_ifrt/xla_executable_version.cc)
- [xla/python/pjrt_ifrt/xla_executable_version.h](xla/python/pjrt_ifrt/xla_executable_version.h)
- [xla/python/pjrt_ifrt/xla_sharding.cc](xla/python/pjrt_ifrt/xla_sharding.cc)
- [xla/python/pjrt_ifrt/xla_sharding.h](xla/python/pjrt_ifrt/xla_sharding.h)
- [xla/python/pjrt_ifrt/xla_sharding_serdes.cc](xla/python/pjrt_ifrt/xla_sharding_serdes.cc)
- [xla/python/pjrt_ifrt/xla_sharding_test.cc](xla/python/pjrt_ifrt/xla_sharding_test.cc)
- [xla/python/posprocess_ops_stub.py](xla/python/posprocess_ops_stub.py)
- [xla/python/profile_data.cc](xla/python/profile_data.cc)
- [xla/python/profiler.cc](xla/python/profiler.cc)
- [xla/python/safe_static_init.h](xla/python/safe_static_init.h)
- [xla/python/types.cc](xla/python/types.cc)
- [xla/python/types.h](xla/python/types.h)
- [xla/python/version.h](xla/python/version.h)
- [xla/python/xla_client.py](xla/python/xla_client.py)
- [xla/python/xla_extension.py](xla/python/xla_extension.py)
- [xla/python/xla_hlo_test.py](xla/python/xla_hlo_test.py)
- [xla/service/hlo_proto_util.cc](xla/service/hlo_proto_util.cc)
- [xla/service/hlo_proto_util.h](xla/service/hlo_proto_util.h)
- [xla/service/hlo_proto_util_test.cc](xla/service/hlo_proto_util_test.cc)
- [xla/tsl/profiler/backends/gpu/BUILD](xla/tsl/profiler/backends/gpu/BUILD)
- [xla/tsl/profiler/backends/gpu/ondevice_event_collector.h](xla/tsl/profiler/backends/gpu/ondevice_event_collector.h)
- [xla/tsl/profiler/backends/gpu/ondevice_event_receiver.cc](xla/tsl/profiler/backends/gpu/ondevice_event_receiver.cc)
- [xla/tsl/profiler/backends/gpu/ondevice_event_receiver.h](xla/tsl/profiler/backends/gpu/ondevice_event_receiver.h)
- [xla/tsl/profiler/backends/gpu/ondevice_trace_event.h](xla/tsl/profiler/backends/gpu/ondevice_trace_event.h)

</details>



The **Interim Framework Runtime (IFRT)** is a high-level, framework-agnostic C++ runtime API designed to provide a unified interface for executing machine learning programs across multiple devices and hosts. It abstracts away the complexities of backend-specific implementations (like PjRt) while providing rich support for multi-device sharding, remote execution via proxies, and efficient Python bindings.

## 1. IFRT Overview and Core API

IFRT serves as a bridge between high-level frameworks (like JAX) and low-level runtimes (like PjRt). It provides a common set of abstractions for memory management, program compilation, and execution.

### Key Abstractions
*   **`ifrt::Client`**: The primary entry point for interacting with the runtime. It manages devices, memory, and executable loading [xla/python/ifrt/client.h:52-71]().
*   **`ifrt::Array`**: Represents a multi-device tensor. It encapsulates data distributed across one or more devices with a specific `ifrt::Sharding` [xla/python/ifrt/array.h:49-71]().
*   **`ifrt::Executable`**: A compiled program ready to be loaded or executed.
*   **`ifrt::LoadedExecutable`**: An executable that has been loaded onto specific devices and is ready for execution [xla/python/ifrt/executable.h:58-63]().

### Data Flow: Array Creation to Execution
The following diagram illustrates how a framework interacts with IFRT to execute a program.

**IFRT Execution Lifecycle**
```mermaid
graph TD
    subgraph "Framework (e.g., JAX)"
        A["Python Call"] --> B["nanobind Wrapper"]
    end

    subgraph "IFRT API Layer"
        B --> C["ifrt::Client::MakeArrayFromHostBuffer"]
        B --> D["ifrt::Compiler::Compile"]
    end

    subgraph "Implementation Layer (e.g., PjRt-IFRT)"
        C --> E["ifrt::PjRtArray"]
        D --> F["ifrt::PjRtLoadedExecutable"]
        E --> G["ifrt::LoadedExecutable::Execute"]
        F --> G
    end

    subgraph "Hardware Layer"
        G --> H["PjRt StreamExecutor / GPU / CPU"]
    end
```
**Sources:** [xla/python/ifrt/client.h:52-71](), [xla/python/pjrt_ifrt/pjrt_client.cc:68-91](), [xla/python/pjrt_ifrt/pjrt_executable.cc:63-82]().

---

## 2. PjRt-IFRT Implementation

The most common implementation of IFRT is the **PjRt-IFRT** layer, which wraps the `xla::PjRtClient` to fulfill IFRT interface requirements.

### PjRtClient Wrapper
The `ifrt::PjRtClient` acts as a bridge, converting IFRT calls into PjRt operations. It manages the mapping between IFRT `Device` objects and underlying `PjRtDevice` objects [xla/python/pjrt_ifrt/pjrt_client.cc:175-180]().

### PjRtExecutable and Metadata
Compilation in PjRt-IFRT involves wrapping a `xla::PjRtExecutable`. Because IFRT requires specific metadata (like output shardings and memory kinds) that PjRt might not provide in a unified format, PjRt-IFRT uses a `CommonMetadata` structure to track these properties [xla/python/pjrt_ifrt/pjrt_executable.h:188-200]().

| Feature | IFRT Entity | PjRt Entity |
| :--- | :--- | :--- |
| **Client** | `ifrt::PjRtClient` | `xla::PjRtClient` |
| **Array** | `ifrt::PjRtArray` | `xla::PjRtBuffer` |
| **Executable** | `ifrt::PjRtLoadedExecutable` | `xla::PjRtLoadedExecutable` |
| **Sharding** | `ifrt::HloSharding` | `xla::OpSharding` |

**Sources:** [xla/python/pjrt_ifrt/pjrt_client.cc:107-130](), [xla/python/pjrt_ifrt/pjrt_executable.h:96-106](), [xla/python/pjrt_ifrt/pjrt_executable.cc:170-182]().

---

## 3. IFRT IR (MLIR Dialect)

IFRT IR is an MLIR-based representation for multi-device programs. It allows describing computations that span multiple devices directly in the IR, using a custom `ifrt` dialect.

### The `ifrt` Dialect
Defined in `ifrt_dialect.td`, this dialect includes operations for:
*   **Distributed Arrays**: Representing data across device meshes.
*   **Resharding**: Moving or redistributing data between different device assignments.
*   **Call Operations**: Invoking computations (often StableHLO) on specific device subsets.

The IR utilizes `ShardingParam` to define how tensors are partitioned across a `DeviceMesh` [xla/python/ifrt/ir/sharding_param.h:132-151]().

**Sources:** [xla/python/ifrt/ir/BUILD:17-30](), [xla/python/ifrt/ir/sharding_param.h:132-151]().

---

## 4. IFRT Proxy for Remote Execution

The IFRT Proxy enables a client to execute IFRT commands on a remote server. This is critical for architectures where the Python control plane is separated from the accelerator hardware.

### Architecture
*   **Proxy Client**: Implements the `ifrt::Client` interface but serializes requests into protobufs (`ifrt_service.proto`) instead of executing them locally [xla/python/ifrt_proxy/client/client.cc:20-40]().
*   **Proxy Server**: Receives protobuf requests, deserializes them, and invokes a local "backend" `ifrt::Client` (typically PjRt-IFRT) [xla/python/ifrt_proxy/server/ifrt_backend.cc:15-30]().

**IFRT Proxy Data Flow**
```mermaid
sequenceDiagram
    participant User as Python/JAX
    participant C as ProxyClient (C++)
    participant S as ProxyServer (C++)
    participant B as Backend (PjRt-IFRT)

    User->>C: client->Execute(executable, inputs)
    C->>C: Serialize inputs to HostBuffer
    C->>S: gRPC: ExecuteRequest(program_id, buffer_handles)
    S->>B: backend_client->Execute(...)
    B-->>S: Result Arrays
    S-->>C: gRPC: ExecuteResponse(result_handles)
    C-->>User: IFRT Array Handles
```
**Sources:** [xla/python/ifrt_proxy/client/client.cc:20-40](), [xla/python/ifrt_proxy/server/ifrt_backend.cc:103-118]().

---

## 5. Python Bindings via nanobind

XLA uses **nanobind** to expose IFRT and PjRt C++ entities to Python. This provides a high-performance, low-overhead interface for frameworks like JAX.

### Binding Strategy
*   **`nanobind_pywrap_extension`**: Used in Bazel to generate Python modules from C++ sources [xla/python/BUILD:9-15]().
*   **Type Casters**: Custom casters handle the conversion between Python types (like NumPy arrays) and XLA types (like `xla::Literal` or `ifrt::DType`) [xla/python/types.h:115-128]().
*   **Version Protection**: A global `JAX_IFRT_VERSION_NUMBER` is maintained to ensure compatibility between the JAX library and the compiled XLA binary [xla/python/version.h:16-21]().

### NanoRT for CPU
For lightweight CPU execution, XLA provides **NanoRT**, which implements a simplified `ifrt::Client`. It is often used for host-side computations or testing without the full overhead of the standard CPU backend [xla/backends/cpu/nanort/ifrt_client.cc:165-182]().

**Sources:** [xla/python/BUILD:9-15](), [xla/python/version.h:16-21](), [xla/backends/cpu/nanort/ifrt_client.cc:123-156]().

---

# Page: Distributed Execution

# Distributed Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/hlo/ir/hlo_sharding.cc](xla/hlo/ir/hlo_sharding.cc)
- [xla/hlo/ir/hlo_sharding.h](xla/hlo/ir/hlo_sharding.h)
- [xla/hlo/ir/mesh_and_axis.cc](xla/hlo/ir/mesh_and_axis.cc)
- [xla/hlo/ir/mesh_and_axis.h](xla/hlo/ir/mesh_and_axis.h)
- [xla/hlo/ir/mesh_and_axis_test.cc](xla/hlo/ir/mesh_and_axis_test.cc)
- [xla/hlo/ir/named_sharding.cc](xla/hlo/ir/named_sharding.cc)
- [xla/hlo/ir/named_sharding.h](xla/hlo/ir/named_sharding.h)
- [xla/hlo/ir/named_sharding_test.cc](xla/hlo/ir/named_sharding_test.cc)
- [xla/hlo/ir/replica_group.cc](xla/hlo/ir/replica_group.cc)
- [xla/hlo/ir/replica_group.h](xla/hlo/ir/replica_group.h)
- [xla/hlo/ir/replica_group_test.cc](xla/hlo/ir/replica_group_test.cc)
- [xla/hlo/transforms/propagate_call_metadata.cc](xla/hlo/transforms/propagate_call_metadata.cc)
- [xla/hlo/transforms/propagate_call_metadata.h](xla/hlo/transforms/propagate_call_metadata.h)
- [xla/hlo/transforms/propagate_call_metadata_test.cc](xla/hlo/transforms/propagate_call_metadata_test.cc)
- [xla/hlo/translate/mhlo_to_hlo/layout_util.cc](xla/hlo/translate/mhlo_to_hlo/layout_util.cc)
- [xla/hlo/translate/mhlo_to_hlo/tests/sharding.mlir](xla/hlo/translate/mhlo_to_hlo/tests/sharding.mlir)
- [xla/hlo/utils/hlo_sharding_util.cc](xla/hlo/utils/hlo_sharding_util.cc)
- [xla/hlo/utils/hlo_sharding_util.h](xla/hlo/utils/hlo_sharding_util.h)
- [xla/hlo/utils/hlo_sharding_util_test.cc](xla/hlo/utils/hlo_sharding_util_test.cc)
- [xla/python/custom_call_batch_partitioner.cc](xla/python/custom_call_batch_partitioner.cc)
- [xla/service/call_inliner.cc](xla/service/call_inliner.cc)
- [xla/service/call_inliner.h](xla/service/call_inliner.h)
- [xla/service/call_inliner_test.cc](xla/service/call_inliner_test.cc)
- [xla/service/gpu/gpu_spmd_pipeline.cc](xla/service/gpu/gpu_spmd_pipeline.cc)
- [xla/service/hlo_sharding_test.cc](xla/service/hlo_sharding_test.cc)
- [xla/service/sharding_propagation.cc](xla/service/sharding_propagation.cc)
- [xla/service/spmd/BUILD](xla/service/spmd/BUILD)
- [xla/service/spmd/convolution_handler.cc](xla/service/spmd/convolution_handler.cc)
- [xla/service/spmd/convolution_handler.h](xla/service/spmd/convolution_handler.h)
- [xla/service/spmd/custom_call_handler.cc](xla/service/spmd/custom_call_handler.cc)
- [xla/service/spmd/custom_call_handler.h](xla/service/spmd/custom_call_handler.h)
- [xla/service/spmd/dot_handler.cc](xla/service/spmd/dot_handler.cc)
- [xla/service/spmd/dot_handler.h](xla/service/spmd/dot_handler.h)
- [xla/service/spmd/dot_handler_test.cc](xla/service/spmd/dot_handler_test.cc)
- [xla/service/spmd/fft_handler.cc](xla/service/spmd/fft_handler.cc)
- [xla/service/spmd/gather_scatter_handler.cc](xla/service/spmd/gather_scatter_handler.cc)
- [xla/service/spmd/sharding_format_picker.cc](xla/service/spmd/sharding_format_picker.cc)
- [xla/service/spmd/sharding_format_picker.h](xla/service/spmd/sharding_format_picker.h)
- [xla/service/spmd/shardy/BUILD](xla/service/spmd/shardy/BUILD)
- [xla/service/spmd/shardy/constants.h](xla/service/spmd/shardy/constants.h)
- [xla/service/spmd/shardy/round_trip_common/BUILD](xla/service/spmd/shardy/round_trip_common/BUILD)
- [xla/service/spmd/shardy/sdy_opt_main.cc](xla/service/spmd/shardy/sdy_opt_main.cc)
- [xla/service/spmd/shardy/sdy_round_trip/BUILD](xla/service/spmd/shardy/sdy_round_trip/BUILD)
- [xla/service/spmd/shardy/sdy_round_trip/export_shardy_attrs.cc](xla/service/spmd/shardy/sdy_round_trip/export_shardy_attrs.cc)
- [xla/service/spmd/shardy/sdy_round_trip/export_shardy_attrs.h](xla/service/spmd/shardy/sdy_round_trip/export_shardy_attrs.h)
- [xla/service/spmd/shardy/sdy_round_trip/import_shardy_attrs.cc](xla/service/spmd/shardy/sdy_round_trip/import_shardy_attrs.cc)
- [xla/service/spmd/shardy/sdy_round_trip/import_shardy_attrs.h](xla/service/spmd/shardy/sdy_round_trip/import_shardy_attrs.h)
- [xla/service/spmd/shardy/sdy_round_trip/pipelines.cc](xla/service/spmd/shardy/sdy_round_trip/pipelines.cc)
- [xla/service/spmd/shardy/sdy_round_trip/pipelines.h](xla/service/spmd/shardy/sdy_round_trip/pipelines.h)
- [xla/service/spmd/shardy/sdy_round_trip/shard_map_import.cc](xla/service/spmd/shardy/sdy_round_trip/shard_map_import.cc)
- [xla/service/spmd/shardy/sdy_round_trip/test_utils/BUILD](xla/service/spmd/shardy/sdy_round_trip/test_utils/BUILD)
- [xla/service/spmd/shardy/sdy_round_trip/test_utils/stablehlo_to_hlo_to_stablehlo.cc](xla/service/spmd/shardy/sdy_round_trip/test_utils/stablehlo_to_hlo_to_stablehlo.cc)
- [xla/service/spmd/shardy/sdy_round_trip/test_utils/testing_pipeline.cc](xla/service/spmd/shardy/sdy_round_trip/test_utils/testing_pipeline.cc)
- [xla/service/spmd/shardy/sdy_round_trip/test_utils/testing_pipeline.h](xla/service/spmd/shardy/sdy_round_trip/test_utils/testing_pipeline.h)
- [xla/service/spmd/shardy/shardy_xla_pass.cc](xla/service/spmd/shardy/shardy_xla_pass.cc)
- [xla/service/spmd/shardy/shardy_xla_pass.h](xla/service/spmd/shardy/shardy_xla_pass.h)
- [xla/service/spmd/shardy/shardy_xla_pass_test.cc](xla/service/spmd/shardy/shardy_xla_pass_test.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/BUILD](xla/service/spmd/shardy/stablehlo_round_trip/BUILD)
- [xla/service/spmd/shardy/stablehlo_round_trip/export_manual_reduction_collectives.cc](xla/service/spmd/shardy/stablehlo_round_trip/export_manual_reduction_collectives.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/export_manual_reduction_collectives.h](xla/service/spmd/shardy/stablehlo_round_trip/export_manual_reduction_collectives.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/export_shardings.cc](xla/service/spmd/shardy/stablehlo_round_trip/export_shardings.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/export_shardings.h](xla/service/spmd/shardy/stablehlo_round_trip/export_shardings.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/shard_map_export.cc](xla/service/spmd/shardy/stablehlo_round_trip/shard_map_export.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/shard_map_export.h](xla/service/spmd/shardy/stablehlo_round_trip/shard_map_export.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_export.cc](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_export.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_export.h](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_export.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import.cc](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import.h](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import_test.cc](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import_test.cc)
- [xla/service/spmd/shardy/test/round_trip_pipeline.mlir](xla/service/spmd/shardy/test/round_trip_pipeline.mlir)
- [xla/service/spmd/shardy/test/sdy_round_trip_import_pipeline_hlo_sharding_v3.mlir](xla/service/spmd/shardy/test/sdy_round_trip_import_pipeline_hlo_sharding_v3.mlir)
- [xla/service/spmd/shardy/test/sdy_round_trip_import_pipeline_no_sharding.mlir](xla/service/spmd/shardy/test/sdy_round_trip_import_pipeline_no_sharding.mlir)
- [xla/service/spmd/shardy/test/sdy_round_trip_shard_map_import.mlir](xla/service/spmd/shardy/test/sdy_round_trip_shard_map_import.mlir)
- [xla/service/spmd/shardy/test/sdy_round_trip_shard_map_import_failure.mlir](xla/service/spmd/shardy/test/sdy_round_trip_shard_map_import_failure.mlir)
- [xla/service/spmd/shardy/test/stablehlo_export_manual_reduction_collectives.mlir](xla/service/spmd/shardy/test/stablehlo_export_manual_reduction_collectives.mlir)
- [xla/service/spmd/shardy/test/stablehlo_export_manual_reduction_collectives_reduce_scatter.mlir](xla/service/spmd/shardy/test/stablehlo_export_manual_reduction_collectives_reduce_scatter.mlir)
- [xla/service/spmd/shardy/test/stablehlo_export_pipeline.mlir](xla/service/spmd/shardy/test/stablehlo_export_pipeline.mlir)
- [xla/service/spmd/shardy/test/stablehlo_round_trip_shard_map_export.mlir](xla/service/spmd/shardy/test/stablehlo_round_trip_shard_map_export.mlir)
- [xla/service/spmd/shardy/utils.cc](xla/service/spmd/shardy/utils.cc)
- [xla/service/spmd/shardy/utils.h](xla/service/spmd/shardy/utils.h)
- [xla/service/spmd/spmd_partitioner.cc](xla/service/spmd/spmd_partitioner.cc)
- [xla/service/spmd/spmd_partitioner.h](xla/service/spmd/spmd_partitioner.h)
- [xla/service/spmd/spmd_partitioner_test.cc](xla/service/spmd/spmd_partitioner_test.cc)
- [xla/service/spmd/spmd_partitioner_util.cc](xla/service/spmd/spmd_partitioner_util.cc)
- [xla/service/spmd/spmd_partitioner_util.h](xla/service/spmd/spmd_partitioner_util.h)
- [xla/service/spmd/spmd_partitioner_util_internal.h](xla/service/spmd/spmd_partitioner_util_internal.h)
- [xla/service/spmd/spmd_partitioner_util_test.cc](xla/service/spmd/spmd_partitioner_util_test.cc)
- [xla/service/spmd/stateful_rng_spmd_partitioner.h](xla/service/spmd/stateful_rng_spmd_partitioner.h)

</details>



This document describes XLA's support for executing computations across multiple devices and hosts. Distributed execution enables training and inference of large models that don't fit on a single device by partitioning data and computation across multiple accelerators.

## Overview

XLA supports distributed execution primarily through **SPMD (Single Program Multiple Data)** partitioning, where a single HLO program is replicated across multiple devices with different data partitions. The system provides:

- **SPMD Partitioning**: Automatic or manual partitioning of computations across devices.
- **Sharding Specifications**: Declarative annotations (`HloSharding`) describing how tensors are distributed.
- **Collective Operations**: Communication primitives (AllReduce, AllGather, etc.) for cross-device data exchange.
- **Multi-Host Support**: Execution spanning multiple machines coordinated via distributed runtimes.

The primary entry point for transforming single-device HLO into distributed HLO is the `SpmdPartitioner` pass [[xla/service/spmd/spmd_partitioner.h:137-140]]().

For details on the partitioning logic, see [SPMD Partitioning](#7.1).
For details on sharding representation, see [Sharding and Device Assignment](#7.2).

## SPMD Partitioning Architecture

The partitioning process converts a global computation into a set of local computations that execute on individual devices.

```mermaid
graph TB
    subgraph "Input"
        GlobalHLO["Global HloModule<br/>with HloSharding"]
    end
    
    subgraph "SPMD Pipeline"
        SpmdPrepare["SpmdPrepare<br/>Normalization"]
        ShardingProp["ShardingPropagation<br/>Infer missing shardings"]
        SPMDPartitioner["SpmdPartitioner<br/>Transform to Local HLO"]
    end
    
    subgraph "Output"
        LocalHLO["Local HloModule<br/>(Per-device HLO)"]
        Collectives["Collective Instructions<br/>(All-Reduce, All-Gather)"]
    end
    
    GlobalHLO --> SpmdPrepare
    SpmdPrepare --> ShardingProp
    ShardingProp --> SPMDPartitioner
    SPMDPartitioner --> LocalHLO
    SPMDPartitioner --> Collectives

    subgraph "Code Entities"
        SpmdPartitionerClass["class SpmdPartitioner"]
        SpmdBuilderClass["class SpmdBuilder"]
        HloShardingClass["class HloSharding"]
    end

    SPMDPartitioner -.implemented_by.-> SpmdPartitionerClass
    LocalHLO -.uses.-> SpmdBuilderClass
    GlobalHLO -.annotated_with.-> HloShardingClass
```

The `SpmdPartitioner` [[xla/service/spmd/spmd_partitioner.cc:16-30]]() uses `SpmdBuilder` [[xla/service/spmd/spmd_partitioner.h:141-143]]() to capture information during transformation, such as which new instructions are derived from original global instructions.

For details, see [SPMD Partitioning](#7.1).

## Sharding and Device Assignment

Tensors in XLA are distributed using sharding specifications. The `HloSharding` class [[xla/hlo/ir/hlo_sharding.h:51-53]]() defines how an HLO instruction is split across multiple computations.

### Sharding Types
| Type | Static Creator | Description |
| :--- | :--- | :--- |
| **Replicated** | `HloSharding::Replicate()` | Full copy on every device [[xla/hlo/ir/hlo_sharding.h:60-61]](). |
| **Tiled** | `HloSharding::Tile()` | Split along dimensions into a grid [[xla/hlo/ir/hlo_sharding.h:94-95]](). |
| **Manual** | `HloSharding::Manual()` | User manually manages partitioning [[xla/hlo/ir/hlo_sharding.h:70-71]](). |
| **Partial Tile** | `HloSharding::PartialTile()` | Tiled on some dims, replicated on others [[xla/hlo/ir/hlo_sharding.h:123-125]](). |

### Named Sharding and Shardy
Modern XLA integration uses `NamedSharding` [[xla/hlo/ir/named_sharding.h:37-38]]() and the **Shardy** dialect [[xla/service/spmd/shardy/utils.h:45-46]]() to provide advanced sharding optimizations and MLIR-based propagation.

For details, see [Sharding and Device Assignment](#7.2).

## Collective Operations

Distributed execution relies on collective communication to exchange data between shards. These are represented as HLO instructions:

*   **All-Reduce**: Sums (or other reductions) tensors across devices [[xla/service/spmd/spmd_partitioner_test.cc:87-90]]().
*   **All-Gather**: Concatenates shards from all devices [[xla/service/spmd/spmd_partitioner_test.cc:88]]().
*   **Collective-Permute**: Peer-to-peer data exchange [[xla/service/spmd/spmd_partitioner_test.cc:89]]().
*   **Reduce-Scatter**: Reduces data and scatters results [[xla/service/spmd/spmd_partitioner_test.cc:90]]().

The `SpmdPartitioner` automatically inserts these operations when it encounters operations sharded across contracting dimensions (e.g., in `Dot` or `Convolution`) [[xla/service/spmd/dot_handler.cc:164-170]]().

## Multi-Host Coordination

When execution spans multiple hosts, XLA uses a distributed runtime (like PjRT or IFRT) to coordinate.

```mermaid
graph LR
    subgraph "Host 0"
        Runtime0["PjRT Client"]
        Comm0["NCCL/RCCL"]
    end
    subgraph "Host 1"
        Runtime1["PjRT Client"]
        Comm1["NCCL/RCCL"]
    end
    
    KVS["KeyValueStore<br/>(Coordination)"]
    
    Runtime0 <--> KVS
    Runtime1 <--> KVS
    Comm0 <== Collective Traffic ==> Comm1

    subgraph "Code Components"
        KVSInterface["KeyValueStoreInterface"]
        SdyPass["ShardyXlaPass"]
    end
    
    KVS -.implements.-> KVSInterface
    Runtime0 -.runs.-> SdyPass
```

The `ShardyXlaPass` [[xla/service/spmd/shardy/shardy_xla_pass.cc:16-17]]() facilitates the round-trip between HLO and the Shardy MLIR dialect for cross-host optimization. Coordination for collective initialization often uses a `KeyValueStore` [[xla/service/spmd/shardy/utils.cc:1-15]]() to exchange rendezvous information.

Sources: [[xla/service/spmd/spmd_partitioner.cc]](), [[xla/hlo/ir/hlo_sharding.h]](), [[xla/service/spmd/dot_handler.cc]](), [[xla/service/spmd/shardy/shardy_xla_pass.cc]]().

---

# Page: SPMD Partitioning

# SPMD Partitioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/backends/gpu/runtime/execution_stream_id.h](xla/backends/gpu/runtime/execution_stream_id.h)
- [xla/hlo/ir/hlo_sharding.cc](xla/hlo/ir/hlo_sharding.cc)
- [xla/hlo/ir/hlo_sharding.h](xla/hlo/ir/hlo_sharding.h)
- [xla/hlo/ir/mesh_and_axis.cc](xla/hlo/ir/mesh_and_axis.cc)
- [xla/hlo/ir/mesh_and_axis.h](xla/hlo/ir/mesh_and_axis.h)
- [xla/hlo/ir/mesh_and_axis_test.cc](xla/hlo/ir/mesh_and_axis_test.cc)
- [xla/hlo/ir/named_sharding.cc](xla/hlo/ir/named_sharding.cc)
- [xla/hlo/ir/named_sharding.h](xla/hlo/ir/named_sharding.h)
- [xla/hlo/ir/named_sharding_test.cc](xla/hlo/ir/named_sharding_test.cc)
- [xla/hlo/ir/replica_group.cc](xla/hlo/ir/replica_group.cc)
- [xla/hlo/ir/replica_group.h](xla/hlo/ir/replica_group.h)
- [xla/hlo/ir/replica_group_test.cc](xla/hlo/ir/replica_group_test.cc)
- [xla/hlo/transforms/simplifiers/all_gather_permuted_ds_simplifier.cc](xla/hlo/transforms/simplifiers/all_gather_permuted_ds_simplifier.cc)
- [xla/hlo/transforms/simplifiers/all_gather_permuted_ds_simplifier.h](xla/hlo/transforms/simplifiers/all_gather_permuted_ds_simplifier.h)
- [xla/hlo/transforms/simplifiers/all_gather_permuted_ds_simplifier_test.cc](xla/hlo/transforms/simplifiers/all_gather_permuted_ds_simplifier_test.cc)
- [xla/hlo/transforms/simplifiers/constant_deferring.cc](xla/hlo/transforms/simplifiers/constant_deferring.cc)
- [xla/hlo/utils/hlo_sharding_util.cc](xla/hlo/utils/hlo_sharding_util.cc)
- [xla/hlo/utils/hlo_sharding_util.h](xla/hlo/utils/hlo_sharding_util.h)
- [xla/hlo/utils/hlo_sharding_util_test.cc](xla/hlo/utils/hlo_sharding_util_test.cc)
- [xla/python/custom_call_batch_partitioner.cc](xla/python/custom_call_batch_partitioner.cc)
- [xla/service/all_gather_simplifier.cc](xla/service/all_gather_simplifier.cc)
- [xla/service/all_gather_simplifier.h](xla/service/all_gather_simplifier.h)
- [xla/service/all_gather_simplifier_test.cc](xla/service/all_gather_simplifier_test.cc)
- [xla/service/collective_opt_utils.cc](xla/service/collective_opt_utils.cc)
- [xla/service/collective_opt_utils.h](xla/service/collective_opt_utils.h)
- [xla/service/collective_opt_utils_test.cc](xla/service/collective_opt_utils_test.cc)
- [xla/service/collective_pipeliner.cc](xla/service/collective_pipeliner.cc)
- [xla/service/collective_pipeliner.h](xla/service/collective_pipeliner.h)
- [xla/service/collective_pipeliner_test.cc](xla/service/collective_pipeliner_test.cc)
- [xla/service/collective_pipeliner_utils.h](xla/service/collective_pipeliner_utils.h)
- [xla/service/gpu/cudnn_support_utils_test.cc](xla/service/gpu/cudnn_support_utils_test.cc)
- [xla/service/gpu/execution_stream_assignment.cc](xla/service/gpu/execution_stream_assignment.cc)
- [xla/service/gpu/execution_stream_assignment.h](xla/service/gpu/execution_stream_assignment.h)
- [xla/service/gpu/execution_stream_assignment_test.cc](xla/service/gpu/execution_stream_assignment_test.cc)
- [xla/service/hlo_sharding_test.cc](xla/service/hlo_sharding_test.cc)
- [xla/service/sharding_propagation.cc](xla/service/sharding_propagation.cc)
- [xla/service/spmd/BUILD](xla/service/spmd/BUILD)
- [xla/service/spmd/convolution_handler.cc](xla/service/spmd/convolution_handler.cc)
- [xla/service/spmd/convolution_handler.h](xla/service/spmd/convolution_handler.h)
- [xla/service/spmd/custom_call_handler.cc](xla/service/spmd/custom_call_handler.cc)
- [xla/service/spmd/custom_call_handler.h](xla/service/spmd/custom_call_handler.h)
- [xla/service/spmd/dot_handler.cc](xla/service/spmd/dot_handler.cc)
- [xla/service/spmd/dot_handler.h](xla/service/spmd/dot_handler.h)
- [xla/service/spmd/dot_handler_test.cc](xla/service/spmd/dot_handler_test.cc)
- [xla/service/spmd/fft_handler.cc](xla/service/spmd/fft_handler.cc)
- [xla/service/spmd/gather_scatter_handler.cc](xla/service/spmd/gather_scatter_handler.cc)
- [xla/service/spmd/sharding_format_picker.cc](xla/service/spmd/sharding_format_picker.cc)
- [xla/service/spmd/sharding_format_picker.h](xla/service/spmd/sharding_format_picker.h)
- [xla/service/spmd/spmd_partitioner.cc](xla/service/spmd/spmd_partitioner.cc)
- [xla/service/spmd/spmd_partitioner.h](xla/service/spmd/spmd_partitioner.h)
- [xla/service/spmd/spmd_partitioner_test.cc](xla/service/spmd/spmd_partitioner_test.cc)
- [xla/service/spmd/spmd_partitioner_util.cc](xla/service/spmd/spmd_partitioner_util.cc)
- [xla/service/spmd/spmd_partitioner_util.h](xla/service/spmd/spmd_partitioner_util.h)
- [xla/service/spmd/spmd_partitioner_util_internal.h](xla/service/spmd/spmd_partitioner_util_internal.h)
- [xla/service/spmd/spmd_partitioner_util_test.cc](xla/service/spmd/spmd_partitioner_util_test.cc)
- [xla/service/spmd/stateful_rng_spmd_partitioner.h](xla/service/spmd/stateful_rng_spmd_partitioner.h)
- [xla/service/value_range.cc](xla/service/value_range.cc)
- [xla/service/value_range_test.cc](xla/service/value_range_test.cc)
- [xla/service/while_loop_concat_code_motion.cc](xla/service/while_loop_concat_code_motion.cc)
- [xla/service/while_loop_concat_code_motion.h](xla/service/while_loop_concat_code_motion.h)
- [xla/service/while_loop_concat_code_motion_test.cc](xla/service/while_loop_concat_code_motion_test.cc)
- [xla/service/while_loop_constant_sinking.cc](xla/service/while_loop_constant_sinking.cc)
- [xla/service/while_loop_constant_sinking.h](xla/service/while_loop_constant_sinking.h)
- [xla/service/while_loop_constant_sinking_test.cc](xla/service/while_loop_constant_sinking_test.cc)
- [xla/service/while_loop_expensive_invariant_code_motion.cc](xla/service/while_loop_expensive_invariant_code_motion.cc)
- [xla/service/while_loop_expensive_invariant_code_motion_test.cc](xla/service/while_loop_expensive_invariant_code_motion_test.cc)
- [xla/service/while_loop_fusible_sinking.cc](xla/service/while_loop_fusible_sinking.cc)
- [xla/service/while_loop_fusible_sinking.h](xla/service/while_loop_fusible_sinking.h)
- [xla/service/while_loop_fusible_sinking_test.cc](xla/service/while_loop_fusible_sinking_test.cc)
- [xla/service/while_loop_invariant_code_motion.cc](xla/service/while_loop_invariant_code_motion.cc)
- [xla/service/while_loop_invariant_code_motion_test.cc](xla/service/while_loop_invariant_code_motion_test.cc)
- [xla/service/while_util.cc](xla/service/while_util.cc)
- [xla/service/while_util.h](xla/service/while_util.h)
- [xla/service/while_util_test.cc](xla/service/while_util_test.cc)

</details>



## Purpose and Scope

This document describes XLA's SPMD (Single Program Multiple Data) partitioning system, which transforms a single HLO computation with sharding annotations into per-device partitioned code with explicit cross-partition communication. The partitioner takes an HLO module where instructions are annotated with `HloSharding` metadata indicating how data should be distributed across devices, then generates the partitioned computation with collective operations (all-reduce, all-gather, all-to-all, collective-permute) inserted as needed for data movement between sharding strategies.

For information about how shardings are propagated through the graph before partitioning, see [Sharding and Device Assignment](#7.2). For the runtime execution of the partitioned code, see [PjRT StreamExecutor Client](#6.1) and [TFRT GPU Client](#6.2).

## Overview

SPMD partitioning enables data parallelism and model parallelism in XLA by allowing each device to execute the same program on different partitions of the data. The partitioner operates on HLO (High-Level Optimizer) IR and performs the following transformation:

```
Input:  HLO Module with sharding annotations
        ↓
Output: Partitioned HLO Module with collective ops
        (one copy per device, operating on shards)
```

The key insight is that each device runs the same program structure but operates on different data shards. The partitioner inserts communication primitives when data needs to move between different sharding patterns.

**Sources:** [xla/service/spmd/spmd_partitioner.h:305-324](), [xla/service/spmd/spmd_partitioner.cc:84-268]()

## Core Components

### SpmdPartitioner Class Hierarchy

```mermaid
graph TB
    HloModulePass["HloModulePass"]
    SpmdPartitioner["SpmdPartitioner"]
    SpmdPartitioningVisitor["SpmdPartitioningVisitor"]
    
    HloModulePass --> SpmdPartitioner
    SpmdPartitioner --> SpmdPartitioningVisitor
    
    SpmdPartitioner --> |"uses"| SPMDCollectiveOpsCreator["SPMDCollectiveOpsCreator"]
    SpmdPartitioner --> |"uses"| SpmdPartitionerOptions["SpmdPartitionerOptions"]
    
    SpmdPartitioningVisitor --> |"HandleDot"| HandleDot["HandleDot()"]
    SpmdPartitioningVisitor --> |"HandleConvolution"| HandleConvolution["HandleConvolution()"]
    SpmdPartitioningVisitor --> |"HandleGather"| HandleGather["HandleGather()"]
    SpmdPartitioningVisitor --> |"HandleScatter"| HandleScatter["HandleScatter()"]
    SpmdPartitioningVisitor --> |"HandleCustomCall"| HandleCustomCall["HandleCustomCall()"]
```

**SpmdPartitioner** is the main HLO pass that orchestrates partitioning. It maintains:
- `num_partitions_`: Number of devices for partitioning.
- `num_replicas_`: Number of replicas for replication.
- `options_`: Configuration options defined in `SpmdPartitionerOptions` [xla/service/spmd/spmd_partitioner.h:65-137]().
- `collective_ops_creator_`: Factory functions for creating collective operations [xla/service/spmd/spmd_partitioner.h:198-261]().

**Sources:** [xla/service/spmd/spmd_partitioner.h:305-338](), [xla/service/spmd/spmd_partitioner.cc:2965-3014]()

### PartitionedHlo and State Management

```mermaid
graph TB
    PartitionedHlo["PartitionedHlo"]
    PartitioningState["PartitioningState"]
    ReshardCache["ReshardCache"]
    PerHloReshardCache["PerHloReshardCache"]
    
    PartitionedHlo --> |"contains"| PartitioningState
    PartitioningState --> |"contains"| ReshardCache
    ReshardCache --> |"maps to"| PerHloReshardCache
    
    subgraph "Methods in PartitionedHlo"
        Reshard["Reshard(target_sharding)"]
        Replicate["Replicate()"]
        PadWithValue["PadWithValue()"]
        ReshardAsWindowedInput["ReshardAsWindowedInput()"]
    end
```

**PartitionedHlo** wraps an HLO instruction with its partitioning context:
- `hlo_`: The actual (partitioned) HLO instruction.
- `base_shape_`: Original unpartitioned shape.
- `sharding()`: Returns the instruction's sharding.
- `state_`: A `PartitioningState` object containing the `SpmdBuilder`, `partition_id`, and `ReshardCache` [xla/service/spmd/spmd_partitioner.h:379-696]().

The class provides methods for resharding operations:
- `Reshard()`: Convert to a different sharding pattern [xla/service/spmd/spmd_partitioner.cc:464-697]().
- `Replicate()`: Replicate across all devices.
- `PadWithValue()`: Pad uneven partitions using `GetPaddedShapeForUnevenPartitioning` [xla/service/spmd/spmd_partitioner_util.cc:422-437]().

**Sources:** [xla/service/spmd/spmd_partitioner.h:379-696](), [xla/service/spmd/spmd_partitioner.cc:458-697]()

### SpmdBuilder

**SpmdBuilder** extends `HloComputation::Builder` to track instructions created during partitioning. It overrides `AddInstruction` to automatically inherit metadata and track broadcast dimension information [xla/service/spmd/spmd_partitioner.cc:141-159]().

- `visiting_hlo_`: The original instruction currently being partitioned.
- `instructions_`: An `HloInstructionMapInternal` mapping original instructions to newly created partitioned instructions [xla/service/spmd/spmd_partitioner.h:189]().
- `broadcast_dims_`: Tracks which dimensions contain broadcast values, enabling optimizations for elementwise ops [xla/service/spmd/spmd_partitioner.h:191-196]().

**Sources:** [xla/service/spmd/spmd_partitioner.h:141-196](), [xla/service/spmd/spmd_partitioner.cc:270-456]()

## Sharding Representation

### HloSharding Types

Shardings are represented by the `HloSharding` class [xla/hlo/ir/hlo_sharding.h:51]().

| Sharding Type | Description | Factory Method |
|---------------|-------------|----------------|
| **Replicated** | Data replicated on all devices | `HloSharding::Replicate()` |
| **Maximal** | Entire tensor on single device | `HloSharding::SingleDevice()` |
| **Tiled** | Tensor partitioned across dimensions | `HloSharding::Tile()` |
| **Partial Tile** | Tiled with replication | `HloSharding::PartialTile()` |
| **Manual** | User-specified partitioning | `HloSharding::Manual()` |
| **Subgroup** | Nested sharding types | `HloSharding::Subgroup()` |

Recent additions include `NamedSharding`, which maps to the `OpSharding::NamedSharding` proto and supports mesh-based axis names [xla/hlo/ir/named_sharding.h:37]().

**Sources:** [xla/hlo/ir/hlo_sharding.h:51-160](), [xla/hlo/ir/named_sharding.h:37-121]()

## Partitioning Process

### Main Partitioning Flow

The `SpmdPartitioner::Run` method executes the following pipeline:
1. **Preprocessing**: Validates sharding and sets up `SpmdPartitionerOptions` [xla/service/spmd/spmd_partitioner.cc:2965-3014]().
2. **Visitor Execution**: `SpmdPartitioningVisitor` traverses the `HloComputation` in post-order.
3. **Instruction Handling**: For each `HloInstruction`, the visitor calls a specific handler (e.g., `HandleDot`, `HandleConvolution`).
4. **Communication Insertion**: Handlers use `PartitionedHlo::Reshard` to insert collective operations like `AllGather` or `AllReduce` [xla/service/spmd/spmd_partitioner.cc:1773-2963]().

**Sources:** [xla/service/spmd/spmd_partitioner.cc:2965-3014](), [xla/service/spmd/spmd_partitioner.cc:1773-2963]()

### Visitor Pattern for Operation Handling

The `SpmdPartitioningVisitor` handles various opcodes by coordinating with specialized handlers:

- **Dot/GEMM**: Managed by `HandleDot` in `dot_handler.cc` [xla/service/spmd/dot_handler.cc:164-179]().
- **Convolution**: Managed by `HandleConvolution` in `convolution_handler.cc`.
- **Gather/Scatter**: Managed by `HandleGather` and `HandleScatter` in `gather_scatter_handler.cc` [xla/service/spmd/gather_scatter_handler.cc:122-250]().
- **Custom Calls**: Managed by `HandleCustomCall` in `custom_call_handler.cc`.

**Sources:** [xla/service/spmd/spmd_partitioner.cc:1773-2963](), [xla/service/spmd/dot_handler.cc:162-171]()

## Resharding Strategies

### Resharding Logic

`PartitionedHlo::Reshard` implements a decision tree to find the most efficient communication path:

1. **Direct Match**: If source sharding equals target, return immediately.
2. **CollectivePermute**: Used for simple device-to-device transfers [xla/service/spmd/spmd_partitioner.cc:464-697]().
3. **AllToAll**: Used when transposing sharding dimensions (e.g., from dimension 0 to dimension 1) [xla/service/spmd/spmd_partitioner.cc:573-646]().
4. **Partial Replication**: Handles transitions involving `PartialTile` shardings using `hlo_sharding_util::GroupedSharding` [xla/hlo/utils/hlo_sharding_util.h:212]().
5. **Complex Resharding**: `TryComplexReshardHandling` attempts to group dimensions and perform per-group reshards [xla/service/spmd/spmd_partitioner.cc:648-697]().

**Sources:** [xla/service/spmd/spmd_partitioner.cc:464-697](), [xla/hlo/utils/hlo_sharding_util.h:212-237]()

## Operation-Specific Handlers

### Dot/GEMM Handler

The `PartitionDot` function in `dot_handler.cc` supports multiple strategies:
- **Batch Parallel**: If batch dimensions are partitioned, the output remains partitioned on those dimensions.
- **Contracting Parallel**: If contracting dimensions are partitioned, an `AllReduce` is inserted after the local dot to accumulate results [xla/service/spmd/dot_handler.cc:73-88]().
- **Windowed Einsum**: A loop-based approach for large matrices to minimize peak memory [xla/service/spmd/dot_handler.cc:1583-2446]().

**Sources:** [xla/service/spmd/dot_handler.cc:162-171](), [xla/service/spmd/dot_handler.cc:73-88]()

### Gather/Scatter Handler

Gather and scatter operations support five primary partitioning methods defined in `GatherScatterPartitioningMethod` [xla/service/spmd/spmd_partitioner.h:57-63]():
1. `kExplicitBatch`: Partitioning along batch dimensions.
2. `kIndexParallel`: Partitioning the index operand.
3. `kOperandPassthrough`: Passing through operand sharding.
4. `kTrivialSlicedOperand`: Handling cases where slice size is 1.
5. `kIndexPassthrough`: Passing through index sharding.

**Sources:** [xla/service/spmd/gather_scatter_handler.cc:122-250](), [xla/service/spmd/spmd_partitioner.h:56-63]()

## Windowed Einsum

Windowed einsum is an optimization that decomposes a large matrix multiplication into a sequence of smaller operations inside an HLO `kWhile` loop.

- **Trigger**: Enabled when operands exceed `threshold_for_windowed_einsum_mib` [xla/service/spmd/spmd_partitioner.h:76]().
- **Loop Logic**: Each iteration performs a `CollectivePermute` to rotate a shard of the data to the next device, computes a partial product, and accumulates it [xla/service/spmd/dot_handler.cc:1583-2446]().
- **Bidirectional**: Can use `bidirectional_windowed_einsum` to overlap communication in both directions [xla/service/spmd/spmd_partitioner.h:82]().

**Sources:** [xla/service/spmd/spmd_partitioner.h:65-137](), [xla/service/spmd/dot_handler.cc:1583-2446]()

## Utilities and Helpers

### SpmdPartitioner Utilities

- `MakePartitionedShape`: Calculates the shape of a shard given the base shape and sharding [xla/service/spmd/spmd_partitioner_util.cc:316-329]().
- `GenNewWindow` / `GenNewConvDNums`: Generates metadata for windowed operations [xla/service/spmd/spmd_partitioner_util.cc:75-189]().
- `SpmdLogger`: Provides memory usage reports before and after partitioning to help debug OOM issues [xla/service/spmd/spmd_partitioner.cc:95-157]().

**Sources:** [xla/service/spmd/spmd_partitioner_util.cc:75-449](), [xla/service/spmd/spmd_partitioner.cc:91-195]()

---

# Page: Sharding and Device Assignment

# Sharding and Device Assignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/llvm/build.patch](third_party/llvm/build.patch)
- [third_party/llvm/generated.patch](third_party/llvm/generated.patch)
- [third_party/llvm/workspace.bzl](third_party/llvm/workspace.bzl)
- [third_party/shardy/temporary.patch](third_party/shardy/temporary.patch)
- [third_party/shardy/workspace.bzl](third_party/shardy/workspace.bzl)
- [third_party/stablehlo/temporary.patch](third_party/stablehlo/temporary.patch)
- [third_party/stablehlo/workspace.bzl](third_party/stablehlo/workspace.bzl)
- [third_party/triton/common/llvm_cl921066454.patch](third_party/triton/common/llvm_cl921066454.patch)
- [third_party/triton/common/series.bzl](third_party/triton/common/series.bzl)
- [xla/backends/cpu/codegen/execution_engine.h](xla/backends/cpu/codegen/execution_engine.h)
- [xla/backends/cpu/codegen/jit_compiler.cc](xla/backends/cpu/codegen/jit_compiler.cc)
- [xla/backends/cpu/codegen/jit_compiler.h](xla/backends/cpu/codegen/jit_compiler.h)
- [xla/backends/cpu/codegen/jit_compiler_test.cc](xla/backends/cpu/codegen/jit_compiler_test.cc)
- [xla/backends/cpu/codegen/object_loader.cc](xla/backends/cpu/codegen/object_loader.cc)
- [xla/backends/cpu/codegen/object_loader.h](xla/backends/cpu/codegen/object_loader.h)
- [xla/backends/cpu/codegen/object_loader_test.cc](xla/backends/cpu/codegen/object_loader_test.cc)
- [xla/backends/gpu/codegen/emitters/tests/transpose/packed_transpose_s16.hlo](xla/backends/gpu/codegen/emitters/tests/transpose/packed_transpose_s16.hlo)
- [xla/backends/gpu/codegen/emitters/tests/transpose/packed_transpose_two_heroes.hlo](xla/backends/gpu/codegen/emitters/tests/transpose/packed_transpose_two_heroes.hlo)
- [xla/hlo/ir/hlo_sharding.cc](xla/hlo/ir/hlo_sharding.cc)
- [xla/hlo/ir/hlo_sharding.h](xla/hlo/ir/hlo_sharding.h)
- [xla/hlo/ir/mesh_and_axis.cc](xla/hlo/ir/mesh_and_axis.cc)
- [xla/hlo/ir/mesh_and_axis.h](xla/hlo/ir/mesh_and_axis.h)
- [xla/hlo/ir/mesh_and_axis_test.cc](xla/hlo/ir/mesh_and_axis_test.cc)
- [xla/hlo/ir/named_sharding.cc](xla/hlo/ir/named_sharding.cc)
- [xla/hlo/ir/named_sharding.h](xla/hlo/ir/named_sharding.h)
- [xla/hlo/ir/named_sharding_test.cc](xla/hlo/ir/named_sharding_test.cc)
- [xla/hlo/ir/replica_group.cc](xla/hlo/ir/replica_group.cc)
- [xla/hlo/ir/replica_group.h](xla/hlo/ir/replica_group.h)
- [xla/hlo/ir/replica_group_test.cc](xla/hlo/ir/replica_group_test.cc)
- [xla/hlo/ir/tile_assignment.cc](xla/hlo/ir/tile_assignment.cc)
- [xla/hlo/ir/tile_assignment.h](xla/hlo/ir/tile_assignment.h)
- [xla/hlo/ir/tile_assignment_test.cc](xla/hlo/ir/tile_assignment_test.cc)
- [xla/hlo/transforms/propagate_call_metadata.cc](xla/hlo/transforms/propagate_call_metadata.cc)
- [xla/hlo/transforms/propagate_call_metadata.h](xla/hlo/transforms/propagate_call_metadata.h)
- [xla/hlo/transforms/propagate_call_metadata_test.cc](xla/hlo/transforms/propagate_call_metadata_test.cc)
- [xla/hlo/translate/mhlo_to_hlo/layout_util.cc](xla/hlo/translate/mhlo_to_hlo/layout_util.cc)
- [xla/hlo/translate/mhlo_to_hlo/tests/sharding.mlir](xla/hlo/translate/mhlo_to_hlo/tests/sharding.mlir)
- [xla/hlo/utils/hlo_sharding_util.cc](xla/hlo/utils/hlo_sharding_util.cc)
- [xla/hlo/utils/hlo_sharding_util.h](xla/hlo/utils/hlo_sharding_util.h)
- [xla/hlo/utils/hlo_sharding_util_test.cc](xla/hlo/utils/hlo_sharding_util_test.cc)
- [xla/mlir_hlo/tests/Dialect/mhlo/mhlo_ops_prettyprint.mlir](xla/mlir_hlo/tests/Dialect/mhlo/mhlo_ops_prettyprint.mlir)
- [xla/pjrt/c/pjrt_c_api_triton_extension.h](xla/pjrt/c/pjrt_c_api_triton_extension.h)
- [xla/pjrt/c/pjrt_c_api_triton_internal.cc](xla/pjrt/c/pjrt_c_api_triton_internal.cc)
- [xla/pjrt/triton.h](xla/pjrt/triton.h)
- [xla/pjrt/triton_rocm.cc](xla/pjrt/triton_rocm.cc)
- [xla/python/custom_call_batch_partitioner.cc](xla/python/custom_call_batch_partitioner.cc)
- [xla/python/ifrt/array_spec.cc](xla/python/ifrt/array_spec.cc)
- [xla/python/ifrt/array_spec.h](xla/python/ifrt/array_spec.h)
- [xla/python/ifrt/custom_call_program_serdes.cc](xla/python/ifrt/custom_call_program_serdes.cc)
- [xla/python/ifrt/index_domain.h](xla/python/ifrt/index_domain.h)
- [xla/python/ifrt/layout.cc](xla/python/ifrt/layout.cc)
- [xla/python/ifrt/layout.h](xla/python/ifrt/layout.h)
- [xla/python/ifrt/layout_test.cc](xla/python/ifrt/layout_test.cc)
- [xla/python/ifrt/remap_impl_test_lib.cc](xla/python/ifrt/remap_impl_test_lib.cc)
- [xla/python/ifrt/remap_plan.cc](xla/python/ifrt/remap_plan.cc)
- [xla/python/ifrt/remap_plan.h](xla/python/ifrt/remap_plan.h)
- [xla/python/ifrt/remap_plan.proto](xla/python/ifrt/remap_plan.proto)
- [xla/python/ifrt/remap_plan_test.cc](xla/python/ifrt/remap_plan_test.cc)
- [xla/python/ifrt/serdes_test.cc](xla/python/ifrt/serdes_test.cc)
- [xla/python/ifrt/shape.cc](xla/python/ifrt/shape.cc)
- [xla/python/ifrt/shape.h](xla/python/ifrt/shape.h)
- [xla/python/ifrt/shape_test.cc](xla/python/ifrt/shape_test.cc)
- [xla/python/ifrt/sharding.cc](xla/python/ifrt/sharding.cc)
- [xla/python/ifrt/sharding.h](xla/python/ifrt/sharding.h)
- [xla/python/ifrt/sharding_serdes.cc](xla/python/ifrt/sharding_serdes.cc)
- [xla/python/ifrt/sharding_test.cc](xla/python/ifrt/sharding_test.cc)
- [xla/python/ifrt/tuple_impl_test_lib.cc](xla/python/ifrt/tuple_impl_test_lib.cc)
- [xla/python/pjrt_ifrt/pjrt_layout.cc](xla/python/pjrt_ifrt/pjrt_layout.cc)
- [xla/python/pjrt_ifrt/pjrt_layout.h](xla/python/pjrt_ifrt/pjrt_layout.h)
- [xla/python/pjrt_ifrt/pjrt_layout_test.cc](xla/python/pjrt_ifrt/pjrt_layout_test.cc)
- [xla/python/pjrt_ifrt/reshard_impl_test_lib.cc](xla/python/pjrt_ifrt/reshard_impl_test_lib.cc)
- [xla/python/pjrt_ifrt/xla_sharding.cc](xla/python/pjrt_ifrt/xla_sharding.cc)
- [xla/python/pjrt_ifrt/xla_sharding.h](xla/python/pjrt_ifrt/xla_sharding.h)
- [xla/python/pjrt_ifrt/xla_sharding_serdes.cc](xla/python/pjrt_ifrt/xla_sharding_serdes.cc)
- [xla/python/pjrt_ifrt/xla_sharding_test.cc](xla/python/pjrt_ifrt/xla_sharding_test.cc)
- [xla/service/call_inliner.cc](xla/service/call_inliner.cc)
- [xla/service/call_inliner.h](xla/service/call_inliner.h)
- [xla/service/call_inliner_test.cc](xla/service/call_inliner_test.cc)
- [xla/service/gpu/gpu_spmd_pipeline.cc](xla/service/gpu/gpu_spmd_pipeline.cc)
- [xla/service/gpu/llvm_gpu_backend/BUILD](xla/service/gpu/llvm_gpu_backend/BUILD)
- [xla/service/gpu/llvm_gpu_backend/amdgpu_backend.cc](xla/service/gpu/llvm_gpu_backend/amdgpu_backend.cc)
- [xla/service/gpu/llvm_gpu_backend/amdgpu_backend.h](xla/service/gpu/llvm_gpu_backend/amdgpu_backend.h)
- [xla/service/gpu/llvm_gpu_backend/spirv_backend.cc](xla/service/gpu/llvm_gpu_backend/spirv_backend.cc)
- [xla/service/gpu/llvm_gpu_backend/spirv_backend.h](xla/service/gpu/llvm_gpu_backend/spirv_backend.h)
- [xla/service/gpu/llvm_gpu_backend/spirv_backend_test.cc](xla/service/gpu/llvm_gpu_backend/spirv_backend_test.cc)
- [xla/service/hlo_sharding_test.cc](xla/service/hlo_sharding_test.cc)
- [xla/service/sharding_propagation.cc](xla/service/sharding_propagation.cc)
- [xla/service/spmd/BUILD](xla/service/spmd/BUILD)
- [xla/service/spmd/convolution_handler.cc](xla/service/spmd/convolution_handler.cc)
- [xla/service/spmd/convolution_handler.h](xla/service/spmd/convolution_handler.h)
- [xla/service/spmd/custom_call_handler.cc](xla/service/spmd/custom_call_handler.cc)
- [xla/service/spmd/custom_call_handler.h](xla/service/spmd/custom_call_handler.h)
- [xla/service/spmd/dot_handler.cc](xla/service/spmd/dot_handler.cc)
- [xla/service/spmd/dot_handler.h](xla/service/spmd/dot_handler.h)
- [xla/service/spmd/dot_handler_test.cc](xla/service/spmd/dot_handler_test.cc)
- [xla/service/spmd/fft_handler.cc](xla/service/spmd/fft_handler.cc)
- [xla/service/spmd/gather_scatter_handler.cc](xla/service/spmd/gather_scatter_handler.cc)
- [xla/service/spmd/sharding_format_picker.cc](xla/service/spmd/sharding_format_picker.cc)
- [xla/service/spmd/sharding_format_picker.h](xla/service/spmd/sharding_format_picker.h)
- [xla/service/spmd/shardy/BUILD](xla/service/spmd/shardy/BUILD)
- [xla/service/spmd/shardy/constants.h](xla/service/spmd/shardy/constants.h)
- [xla/service/spmd/shardy/round_trip_common/BUILD](xla/service/spmd/shardy/round_trip_common/BUILD)
- [xla/service/spmd/shardy/sdy_opt_main.cc](xla/service/spmd/shardy/sdy_opt_main.cc)
- [xla/service/spmd/shardy/sdy_round_trip/BUILD](xla/service/spmd/shardy/sdy_round_trip/BUILD)
- [xla/service/spmd/shardy/sdy_round_trip/export_shardy_attrs.cc](xla/service/spmd/shardy/sdy_round_trip/export_shardy_attrs.cc)
- [xla/service/spmd/shardy/sdy_round_trip/export_shardy_attrs.h](xla/service/spmd/shardy/sdy_round_trip/export_shardy_attrs.h)
- [xla/service/spmd/shardy/sdy_round_trip/import_shardy_attrs.cc](xla/service/spmd/shardy/sdy_round_trip/import_shardy_attrs.cc)
- [xla/service/spmd/shardy/sdy_round_trip/import_shardy_attrs.h](xla/service/spmd/shardy/sdy_round_trip/import_shardy_attrs.h)
- [xla/service/spmd/shardy/sdy_round_trip/pipelines.cc](xla/service/spmd/shardy/sdy_round_trip/pipelines.cc)
- [xla/service/spmd/shardy/sdy_round_trip/pipelines.h](xla/service/spmd/shardy/sdy_round_trip/pipelines.h)
- [xla/service/spmd/shardy/sdy_round_trip/shard_map_import.cc](xla/service/spmd/shardy/sdy_round_trip/shard_map_import.cc)
- [xla/service/spmd/shardy/sdy_round_trip/test_utils/BUILD](xla/service/spmd/shardy/sdy_round_trip/test_utils/BUILD)
- [xla/service/spmd/shardy/sdy_round_trip/test_utils/stablehlo_to_hlo_to_stablehlo.cc](xla/service/spmd/shardy/sdy_round_trip/test_utils/stablehlo_to_hlo_to_stablehlo.cc)
- [xla/service/spmd/shardy/sdy_round_trip/test_utils/testing_pipeline.cc](xla/service/spmd/shardy/sdy_round_trip/test_utils/testing_pipeline.cc)
- [xla/service/spmd/shardy/sdy_round_trip/test_utils/testing_pipeline.h](xla/service/spmd/shardy/sdy_round_trip/test_utils/testing_pipeline.h)
- [xla/service/spmd/shardy/shardy_xla_pass.cc](xla/service/spmd/shardy/shardy_xla_pass.cc)
- [xla/service/spmd/shardy/shardy_xla_pass.h](xla/service/spmd/shardy/shardy_xla_pass.h)
- [xla/service/spmd/shardy/shardy_xla_pass_test.cc](xla/service/spmd/shardy/shardy_xla_pass_test.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/BUILD](xla/service/spmd/shardy/stablehlo_round_trip/BUILD)
- [xla/service/spmd/shardy/stablehlo_round_trip/export_manual_reduction_collectives.cc](xla/service/spmd/shardy/stablehlo_round_trip/export_manual_reduction_collectives.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/export_manual_reduction_collectives.h](xla/service/spmd/shardy/stablehlo_round_trip/export_manual_reduction_collectives.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/export_shardings.cc](xla/service/spmd/shardy/stablehlo_round_trip/export_shardings.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/export_shardings.h](xla/service/spmd/shardy/stablehlo_round_trip/export_shardings.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/shard_map_export.cc](xla/service/spmd/shardy/stablehlo_round_trip/shard_map_export.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/shard_map_export.h](xla/service/spmd/shardy/stablehlo_round_trip/shard_map_export.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_export.cc](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_export.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_export.h](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_export.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import.cc](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import.cc)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import.h](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import.h)
- [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import_test.cc](xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import_test.cc)
- [xla/service/spmd/shardy/test/round_trip_pipeline.mlir](xla/service/spmd/shardy/test/round_trip_pipeline.mlir)
- [xla/service/spmd/shardy/test/sdy_round_trip_import_pipeline_hlo_sharding_v3.mlir](xla/service/spmd/shardy/test/sdy_round_trip_import_pipeline_hlo_sharding_v3.mlir)
- [xla/service/spmd/shardy/test/sdy_round_trip_import_pipeline_no_sharding.mlir](xla/service/spmd/shardy/test/sdy_round_trip_import_pipeline_no_sharding.mlir)
- [xla/service/spmd/shardy/test/sdy_round_trip_shard_map_import.mlir](xla/service/spmd/shardy/test/sdy_round_trip_shard_map_import.mlir)
- [xla/service/spmd/shardy/test/sdy_round_trip_shard_map_import_failure.mlir](xla/service/spmd/shardy/test/sdy_round_trip_shard_map_import_failure.mlir)
- [xla/service/spmd/shardy/test/stablehlo_export_manual_reduction_collectives.mlir](xla/service/spmd/shardy/test/stablehlo_export_manual_reduction_collectives.mlir)
- [xla/service/spmd/shardy/test/stablehlo_export_manual_reduction_collectives_reduce_scatter.mlir](xla/service/spmd/shardy/test/stablehlo_export_manual_reduction_collectives_reduce_scatter.mlir)
- [xla/service/spmd/shardy/test/stablehlo_export_pipeline.mlir](xla/service/spmd/shardy/test/stablehlo_export_pipeline.mlir)
- [xla/service/spmd/shardy/test/stablehlo_round_trip_shard_map_export.mlir](xla/service/spmd/shardy/test/stablehlo_round_trip_shard_map_export.mlir)
- [xla/service/spmd/shardy/utils.cc](xla/service/spmd/shardy/utils.cc)
- [xla/service/spmd/shardy/utils.h](xla/service/spmd/shardy/utils.h)
- [xla/service/spmd/spmd_partitioner.cc](xla/service/spmd/spmd_partitioner.cc)
- [xla/service/spmd/spmd_partitioner.h](xla/service/spmd/spmd_partitioner.h)
- [xla/service/spmd/spmd_partitioner_test.cc](xla/service/spmd/spmd_partitioner_test.cc)
- [xla/service/spmd/spmd_partitioner_util.cc](xla/service/spmd/spmd_partitioner_util.cc)
- [xla/service/spmd/spmd_partitioner_util.h](xla/service/spmd/spmd_partitioner_util.h)
- [xla/service/spmd/spmd_partitioner_util_internal.h](xla/service/spmd/spmd_partitioner_util_internal.h)
- [xla/service/spmd/spmd_partitioner_util_test.cc](xla/service/spmd/spmd_partitioner_util_test.cc)
- [xla/service/spmd/stateful_rng_spmd_partitioner.h](xla/service/spmd/stateful_rng_spmd_partitioner.h)

</details>



This page documents the representation and mechanisms for specifying how tensors are distributed across devices in XLA's SPMD (Single Program Multiple Data) execution model. It covers the `HloSharding` data structure, device assignment strategies, sharding propagation through the HLO graph, and integration with Shardy for advanced sharding optimizations.

**Scope:** This page focuses on the static representation of sharding and device assignment. For the dynamic partitioning transformation process that uses these representations, see page 7.1 (SPMD Partitioning).

**Related Components:**
- Sharding is applied during the SPMD pipeline in `SpmdPartitioner` [xla/service/spmd/spmd_partitioner.cc:137-141]()
- Device assignment information is stored in `GpuExecutable` [xla/service/gpu/gpu_executable.h:200-250]()
- Shardy integration provides advanced mesh-based sharding via MLIR [xla/service/spmd/shardy/shardy_xla_pass.cc:1-50]()

Sources: [xla/service/spmd/spmd_partitioner.cc:137-141](), [xla/hlo/ir/hlo_sharding.h:1-100]()

## HloSharding Representation

The `HloSharding` class [xla/hlo/ir/hlo_sharding.h:51]() is the fundamental data structure representing how a tensor is partitioned and replicated across devices. Each `HloInstruction` can optionally have an associated `HloSharding` that describes its distribution strategy.

### Sharding Types

```mermaid
graph TB
    subgraph "HloSharding Types [xla/hlo/ir/hlo_sharding.h]"
        Root["HloSharding"]
        Root --> Replicated["Replicated<br/>Full copy on each device"]
        Root --> SingleDev["SingleDevice<br/>Tile maximal placement"]
        Root --> Tiled["Tiled<br/>Partitioned across devices"]
        Root --> Tuple["Tuple<br/>Per-element sharding"]
        Root --> Manual["Manual<br/>User-controlled partitioning"]
        
        Tiled --> PartialTile["PartialTile<br/>Tiled + Replicated"]
        Tiled --> Subgroup["Subgroup<br/>Hierarchical sharding"]
    end
    
    subgraph "Key Components"
        Tiled --> TileAssign["TileAssignment<br/>Device mapping"]
        TileAssign --> Array["Array&lt;int64_t&gt;<br/>Explicit map"]
        TileAssign --> Iota["IotaTileAssignment<br/>Compact generator"]
    end
```

**Types of Sharding:**

1. **Replicated**: `HloSharding::Replicate()` [xla/hlo/ir/hlo_sharding.h:60]() - Full tensor copy exists on every device.
2. **Single Device**: `HloSharding::SingleDevice(device_id)` [xla/hlo/ir/hlo_sharding.h:88]() - Entire tensor placed on a single device (maximal sharding).
3. **Tiled**: Tensor is partitioned along dimensions. Created with `HloSharding::Tile()` [xla/hlo/ir/hlo_sharding.h:94]().
4. **Partial Replication**: Combines tiling with replication. The last dimension of the tile assignment represents replication groups. Created with `HloSharding::PartialTile()` [xla/hlo/ir/hlo_sharding.h:123]().
5. **Subgroup**: Hierarchical sharding where different dimensions have different sharding types (e.g., partitioned on some, replicated on others). Created with `HloSharding::Subgroup()` [xla/hlo/ir/hlo_sharding.h:137]().
6. **Manual**: `HloSharding::Manual()` [xla/hlo/ir/hlo_sharding.h:70]() - Indicates the op is already manually partitioned by the user.

Sources: [xla/hlo/ir/hlo_sharding.h:51-165](), [xla/hlo/ir/hlo_sharding.cc:1-100]()

### TileAssignment Structure

The `TileAssignment` class [xla/hlo/ir/tile_assignment.h]() maps tile coordinates to physical device IDs. It supports two formats:
- **Explicit Array**: An `Array<int64_t>` where the array shape matches the partitioning (e.g., `[2, 4]` for a 2x4 device grid) and values are device IDs.
- **Iota Format**: Uses `IotaTileAssignment` [xla/hlo/ir/tile_assignment.h]() to represent regular patterns compactly using a base iota sequence, reshape, and transpose.

For a sharding `devices=[2,4]<=[8]`, the tile assignment has shape `[2,4]` and maps tile `(i,j)` to device ID `array(i,j)`.

Sources: [xla/hlo/ir/tile_assignment.cc:1-100](), [xla/hlo/ir/hlo_sharding.h:94-118]()

## Device Assignment Mechanisms

### Partition ID and Runtime Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        Concept1["Current Device ID"]
        Concept2["Physical Device Mapping"]
        Concept3["Memory Layout"]
    end

    subgraph "Code Entity Space"
        Entity1["create_partition_id()<br/>[xla/service/spmd/spmd_partitioner.cc]"]
        Entity2["DeviceAssignment<br/>[xla/xla_data.pb]"]
        Entity3["TileAssignment<br/>[xla/hlo/ir/tile_assignment.h]"]
        Entity4["HloModuleConfig::num_partitions<br/>[xla/service/hlo_module_config.h]"]
    end

    Concept1 --> Entity1
    Concept2 --> Entity2
    Concept2 --> Entity3
    Concept3 --> Entity4
```

**Partition ID**: During SPMD partitioning, XLA inserts a `partition-id` instruction [xla/service/spmd/spmd_partitioner.cc:137-141](). At runtime, this evaluates to the index of the current device (0 to `num_partitions - 1`).

**Device Groups**: Organized via `DeviceGroupTileAssignment` [xla/hlo/utils/hlo_sharding_util.h]() for grouped operations like `AllReduce` within a subset of devices.
- `num_groups()`: Number of independent groups.
- `num_devices_per_group()`: Devices in each group.

Sources: [xla/service/spmd/spmd_partitioner.cc:137-141](), [xla/hlo/utils/hlo_sharding_util.cc:453-537]()

### Device Assignment in Compilation

XLA determines the device topology during the backend compilation phase:
1. **Visible Device Count**: Querying the platform via `StreamExecutor` [xla/service/gpu/gpu_compiler.cc:408-426]().
2. **HloModuleConfig**: Stores `num_partitions` and `num_replicas` [xla/service/hlo_module_config.h]().
3. **SPMDPartitioner**: Uses these counts to validate that `HloSharding` specifications do not exceed the physical device count [xla/service/spmd/spmd_partitioner.cc:137-141]().

Sources: [xla/service/gpu/gpu_compiler.cc:408-426](), [xla/service/gpu/gpu_executable.h:200-250]()

## Sharding Propagation

Sharding information flows through the HLO graph via propagation rules. If an instruction lacks sharding, the partitioner infers it from operands (forward) or users (backward).

### Propagation Strategies

| Strategy | Function/Pass | Logic |
|----------|---------------|-------|
| **Forward** | `SpmdPartitioner::Preprocess` | Infers output sharding from operands [xla/service/spmd/spmd_partitioner.cc:458-508]() |
| **Backward** | `SpmdPartitioner::Preprocess` | Infers operand sharding from output requirements |
| **Merging** | `hlo_sharding_util::MergeSharding` | Combines multiple sharding constraints into a single `HloSharding` [xla/hlo/utils/hlo_sharding_util.cc:424-470]() |
| **Resharding** | `PartitionedHlo::Reshard` | Inserts `AllToAll`, `AllGather`, or `CollectivePermute` to change distribution [xla/service/spmd/spmd_partitioner.cc:510-696]() |

**Operation-Specific Propagation Examples:**
- **Elementwise**: Preserves sharding across inputs and outputs.
- **Dot/Convolution**: Propagates batch dimension sharding; contracting dimensions may trigger all-reduces or windowed einsums [xla/service/spmd/dot_handler.cc:75-197]().
- **Gather/Scatter**: Supports `kIndexParallel` (partitioning indices) or `kOperandPassthrough` [xla/service/spmd/spmd_partitioner.h:57-63]().

Sources: [xla/service/spmd/spmd_partitioner.cc:458-696](), [xla/hlo/utils/hlo_sharding_util.cc:352-423]()

## Shardy Integration

XLA integrates with **Shardy** [third_party/shardy/workspace.bzl](), an MLIR-based sharding framework, to provide advanced optimizations and mesh-based sharding representations.

### ShardyXLA Pass Pipeline

```mermaid
graph LR
    subgraph "XLA SPMD Pipeline [xla/service/gpu/gpu_compiler.cc]"
        HLO["HloModule"] --> SdyRoundTrip["SdyRoundTrip<br/>HLO to SDY MLIR"]
        SdyRoundTrip --> SdyProp["Shardy Propagation<br/>Mesh-based inference"]
        SdyProp --> SdyExport["SdyExport<br/>SDY MLIR to HLO"]
        SdyExport --> SPMD["SPMDPartitioner<br/>HLO Partitioning"]
    end
    
    subgraph "Shardy Entities [xla/service/spmd/shardy/utils.cc]"
        MeshAttr["MeshAttr<br/>Named device grid"]
        SdySharding["TensorShardingAttr<br/>MLIR sharding repr"]
        SDY_Op["sdy.sharding<br/>MLIR Attribute"]
    end
    
    SdyProp -.uses.-> MeshAttr
    SdyProp -.uses.-> SdySharding
```

**Key Shardy Features in XLA:**
- **Mesh-based Sharding**: Uses `MeshAttr` [xla/service/spmd/shardy/utils.cc:84]() to define named axes (e.g., "data", "model") instead of raw device IDs.
- **Advanced Propagation**: Leverages the Shardy dialect for cross-operation sharding inference.
- **StableHLO Round-trip**: Converts between XLA `HloSharding` and Shardy `TensorShardingAttr` [xla/service/spmd/shardy/stablehlo_round_trip/stablehlo_import.cc]().

**Integration Points:**
- `ShardyXLA` pass: A wrapper that runs Shardy propagation within the XLA HLO pipeline [xla/service/spmd/shardy/shardy_xla_pass.cc]().
- `kShardingFrontendAttrName`: XLA uses the attribute `"xla.sdy.sharding"` [xla/hlo/ir/hlo_sharding.h:55]() to store Shardy-originated specifications.

Sources: [xla/service/spmd/shardy/shardy_xla_pass.cc:1-50](), [xla/service/spmd/shardy/utils.cc:1-160](), [xla/hlo/ir/hlo_sharding.h:53-56]()

## Sharding Utilities

The `hlo_sharding_util` namespace [xla/hlo/utils/hlo_sharding_util.h]() provides core functions for manipulating distributions:

- **Shape Formatting**: `FormatShape` and `ReverseFormatShape` [xla/hlo/utils/hlo_sharding_util.cc:72-165]() apply bitcasts, reshapes, and transposes to align data for sharding.
- **Gather/Scatter Dims**: `GatherScatterDims` [xla/hlo/utils/hlo_sharding_util.cc:167-174]() tracks dimension mapping for distributed gather/scatter.
- **Window Generation**: `GenNewWindow` [xla/service/spmd/spmd_partitioner_util.cc:75-157]() creates window configurations for windowed einsums in partitioned dots.
- **Resharding Cache**: `ReshardCache` [xla/service/spmd/spmd_partitioner.h:189]() avoids redundant collective operations by caching previously computed distributions.

Sources: [xla/hlo/utils/hlo_sharding_util.cc:72-174](), [xla/service/spmd/spmd_partitioner_util.cc:75-157](), [xla/service/spmd/spmd_partitioner.h:139-190]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/lint/tags.py](build_tools/lint/tags.py)
- [xla/backends/gpu/tests/hlo_pjrt_gpu_test_base.cc](xla/backends/gpu/tests/hlo_pjrt_gpu_test_base.cc)
- [xla/hlo/builder/lib/math_test.cc](xla/hlo/builder/lib/math_test.cc)
- [xla/hlo/builder/lib/svd_test.cc](xla/hlo/builder/lib/svd_test.cc)
- [xla/primitive_util.cc](xla/primitive_util.cc)
- [xla/primitive_util.h](xla/primitive_util.h)
- [xla/primitive_util_test.cc](xla/primitive_util_test.cc)
- [xla/service/gpu/intel_gpu_compiler_test.cc](xla/service/gpu/intel_gpu_compiler_test.cc)
- [xla/service/hlo_module_util.cc](xla/service/hlo_module_util.cc)
- [xla/service/hlo_runner.cc](xla/service/hlo_runner.cc)
- [xla/service/hlo_runner.h](xla/service/hlo_runner.h)
- [xla/service/hlo_runner_interface.h](xla/service/hlo_runner_interface.h)
- [xla/service/hlo_runner_pjrt.h](xla/service/hlo_runner_pjrt.h)
- [xla/service/hlo_runner_test.cc](xla/service/hlo_runner_test.cc)
- [xla/tests/BUILD](xla/tests/BUILD)
- [xla/tests/aot_utils.cc](xla/tests/aot_utils.cc)
- [xla/tests/aot_utils.h](xla/tests/aot_utils.h)
- [xla/tests/array_elementwise_ops_test.cc](xla/tests/array_elementwise_ops_test.cc)
- [xla/tests/batch_norm_grad_test.cc](xla/tests/batch_norm_grad_test.cc)
- [xla/tests/batch_norm_training_test.cc](xla/tests/batch_norm_training_test.cc)
- [xla/tests/bitcast_convert_test.cc](xla/tests/bitcast_convert_test.cc)
- [xla/tests/build_defs.bzl](xla/tests/build_defs.bzl)
- [xla/tests/collective_pipeliner_execution_test.cc](xla/tests/collective_pipeliner_execution_test.cc)
- [xla/tests/constants_test.cc](xla/tests/constants_test.cc)
- [xla/tests/convert_test.cc](xla/tests/convert_test.cc)
- [xla/tests/copy_test.cc](xla/tests/copy_test.cc)
- [xla/tests/dot_operation_test.cc](xla/tests/dot_operation_test.cc)
- [xla/tests/dynamic_reshape_test.cc](xla/tests/dynamic_reshape_test.cc)
- [xla/tests/get_dimension_size_test.cc](xla/tests/get_dimension_size_test.cc)
- [xla/tests/hlo_pjrt_interpreter_reference_mixin.h](xla/tests/hlo_pjrt_interpreter_reference_mixin.h)
- [xla/tests/hlo_pjrt_test_base.h](xla/tests/hlo_pjrt_test_base.h)
- [xla/tests/hlo_runner_agnostic_test_base.cc](xla/tests/hlo_runner_agnostic_test_base.cc)
- [xla/tests/hlo_runner_agnostic_test_base.h](xla/tests/hlo_runner_agnostic_test_base.h)
- [xla/tests/hlo_test_base.cc](xla/tests/hlo_test_base.cc)
- [xla/tests/hlo_test_base.h](xla/tests/hlo_test_base.h)
- [xla/tests/matrix_ops_simple_test.cc](xla/tests/matrix_ops_simple_test.cc)
- [xla/tests/numerics_test.cc](xla/tests/numerics_test.cc)
- [xla/tests/pjrt_gpu_client_registry.cc](xla/tests/pjrt_gpu_client_registry.cc)
- [xla/tests/reduce_window_test.cc](xla/tests/reduce_window_test.cc)
- [xla/tests/scalar_computations_test.cc](xla/tests/scalar_computations_test.cc)
- [xla/tests/while_test.cc](xla/tests/while_test.cc)
- [xla/tests/xla_test_backend_predicates.cc](xla/tests/xla_test_backend_predicates.cc)
- [xla/tests/xla_test_backend_predicates.h](xla/tests/xla_test_backend_predicates.h)
- [xla/types.h](xla/types.h)

</details>



## Purpose and Scope

This document describes XLA's comprehensive testing infrastructure, focusing on the `HloRunner` framework and test base classes that enable systematic validation of HLO module compilation and execution. This infrastructure supports backend-agnostic testing, reference implementation comparison, and specialized testing scenarios like multi-device collective operations.

For information about HLO IR structure and verification, see [HLO IR and Shape System](#2.1). For runtime execution details, see [Runtime Systems (PjRT and IFRT)](#6).

---

## HloRunner Framework

The HloRunner framework provides an abstract interface for executing HLO modules and comparing results across different backends. It is the foundation for XLA's testing infrastructure.

### Core Abstractions

```mermaid
graph TB
    HloRunnerInterface["HloRunnerInterface<br/>(Abstract Interface)"]
    HloRunner["HloRunner<br/>(PjRt-based Implementation)"]
    HloRunnerPjRt["HloRunnerPjRt<br/>(Deprecated Alias)"]
    
    OpaqueExecutable["OpaqueExecutable<br/>(Runner-specific executable)"]
    
    HloRunnerInterface --> HloRunner
    HloRunnerPjRt -.-> HloRunner
    
    HloRunnerInterface --> OpaqueExecutable

    style HloRunnerInterface fill:#e1f5ff
    style HloRunner fill:#ffe1e1
    style OpaqueExecutable fill:#e1ffe1
```

**Key Classes:**

| Class | Purpose | File Location |
|-------|---------|---------------|
| `HloRunnerInterface` | Abstract interface for HLO execution | [xla/service/hlo_runner_interface.h:50]() |
| `HloRunner` | Primary PjRt-based implementation | [xla/service/hlo_runner.h:48]() |
| `HloRunnerPjRt` | Deprecated alias for `HloRunner` | [xla/service/hlo_runner_pjrt.h:24]() |
| `OpaqueExecutable` | Backend-agnostic executable wrapper | [xla/service/hlo_runner_interface.h:92]() |

**Sources:** [xla/service/hlo_runner_interface.h:50-130](), [xla/service/hlo_runner.h:48-141](), [xla/service/hlo_runner_pjrt.h:24-26]()

---

### HloRunnerInterface API

The `HloRunnerInterface` defines methods for compilation and execution:

```mermaid
graph LR
    subgraph "Compilation"
        CreateExecutable["CreateExecutable()<br/>HloModule → OpaqueExecutable"]
        DeserializeExecutable["DeserializeExecutable()<br/>serialized → OpaqueExecutable"]
    end
    
    subgraph "Execution"
        Execute["Execute()<br/>Single device execution"]
        ExecuteReplicated["ExecuteReplicated()<br/>Multi-device execution"]
        ExecuteWithExecutable["ExecuteWithExecutable()<br/>Pre-compiled execution"]
    end
    
    subgraph "Utilities"
        HloModuleFromWrapped["HloModuleFromWrapped()<br/>Extract HloModule"]
        GetDefaultDeviceAssignment["GetDefaultDeviceAssignment()<br/>Device topology"]
    end
    
    CreateExecutable --> ExecuteWithExecutable
    Execute --> CreateExecutable
    ExecuteReplicated --> CreateExecutable
```

**Key Methods:**

- **`CreateExecutable(module, run_hlo_passes)`**: Compiles an HLO module to an executable [xla/service/hlo_runner_interface.h:150]().
- **`Execute(module, arguments, run_hlo_passes)`**: Compiles and executes in one step [xla/service/hlo_runner_interface.h:139]().
- **`ExecuteReplicated(module, options)`**: Executes on multiple devices with replica/partition support [xla/service/hlo_runner_interface.h:170]().
- **`ExecuteWithExecutable(executable, arguments)`**: Executes a pre-compiled executable [xla/service/hlo_runner_interface.h:163]().

**Sources:** [xla/service/hlo_runner_interface.h:134-237]()

---

### HloRunner Implementation

`HloRunner` is the primary runner implementation using the PjRt API:

```mermaid
graph TB
    subgraph "HloRunner Core"
        Client["pjrt_client_<br/>(std::unique_ptr&lt;PjRtClient&gt;)"]
        TransferLiterals["TransferLiteralsToDefaultDevice()<br/>Literals → PjRtBuffers"]
    end
    
    subgraph "Execution Flow"
        CreateExec["CreateExecutable()"]
        Compile["PjRtClient::Compile()"]
        ExecuteSharded["PjRtLoadedExecutable::Execute()"]
    end
    
    subgraph "Buffer Management"
        TransferToDevice["TransferLiteralsToDevice()"]
        TransferFromDevice["TransferLiteralsFromDevice()"]
    end
    
    CreateExec --> Compile
    Compile --> ExecuteSharded
    
    TransferLiterals --> TransferToDevice
    ExecuteSharded --> TransferFromDevice
```

**Key Features:**

- **Layout Handling**: Supports parameter layout validation via `SanityCheckParameterLayouts` [xla/service/hlo_runner.cc:80]().
- **Tuple Flattening**: Automatically flattens tuple parameters when required by PjRt via `MustFlattenInputTuple` [xla/service/hlo_runner.cc:108]().
- **Device Assignment**: Manages placement via `GetStaticDeviceAssignmentOrComputeDefault` [xla/service/hlo_runner.cc:173]().
- **Replicated Execution**: Supports multi-device execution with per-device arguments via `ExecuteReplicatedImpl` [xla/service/hlo_runner.cc:387]().

**Sources:** [xla/service/hlo_runner.cc:80-450](), [xla/service/hlo_runner.h:48-141]()

---

## Test Base Classes

XLA provides a hierarchy of test base classes that support different testing scenarios, from hardware-independent IR validation to full backend execution.

### Test Base Class Hierarchy

```mermaid
graph TB
    GoogleTest["::testing::Test<br/>(GoogleTest)"]
    
    HloHardwareIndep["HloHardwareIndependentTestBase<br/>(HLO verification only)"]
    
    RunnerAgnostic["HloRunnerAgnosticTestBase<br/>(Backend-agnostic execution)"]
    
    HloTestBase["HloTestBase<br/>(Primary PjRt-based)"]
    
    GoogleTest --> HloHardwareIndep
    HloHardwareIndep --> RunnerAgnostic
    RunnerAgnostic --> HloTestBase
    
    style HloHardwareIndep fill:#e1f5ff
    style RunnerAgnostic fill:#ffe1e1
    style HloTestBase fill:#e1ffe1
```

**Sources:** [xla/tests/hlo_runner_agnostic_test_base.h:99](), [xla/tests/hlo_test_base.h:35]()

---

### HloRunnerAgnosticTestBase

Extends `HloHardwareIndependentTestBase` with execution capabilities via `HloRunnerInterface`. It provides the infrastructure for building and running HLO code on a test backend and comparing results against a reference.

**Key Features:**
- **Module Creation**: `CreateNewVerifiedModule()` creates an `HloModule` that runs the verifier on destruction [xla/tests/hlo_runner_agnostic_test_base.h:130]().
- **HLO Parsing**: `ParseAndReturnVerifiedModule()` converts text IR to a verified module [xla/tests/hlo_runner_agnostic_test_base.h:140]().
- **Execution**: `Execute()` runs a module and returns a `Literal` [xla/tests/hlo_runner_agnostic_test_base.h:161]().
- **Replicated Execution**: `ExecuteReplicated()` handles multi-device workloads [xla/tests/hlo_runner_agnostic_test_base.h:168]().

**Sources:** [xla/tests/hlo_runner_agnostic_test_base.h:58-180](), [xla/tests/hlo_runner_agnostic_test_base.cc:63-165]()

---

### HloTestBase

The standard base class for tests requiring a PjRt-based backend. It automatically constructs an `HloRunner` using a registered `PjRtClient`.

**Construction Flow:**
1. Calls `GetPjRtClientForTest()` to obtain a client from the global factory [xla/tests/hlo_test_base.cc:32]().
2. Wraps the client in an AOT-aware `HloRunner` via `MakeAotAwareHloRunner` [xla/tests/hlo_test_base.cc:68]().
3. Configures layout sensitivity and precision options [xla/tests/hlo_test_base.cc:41]().

**Sources:** [xla/tests/hlo_test_base.cc:32-71](), [xla/tests/hlo_test_base.h:35-60]()

---

## Specialized Testing Support

### Reference Comparison

Tests often use the interpreter as a reference backend to ensure correctness. This is frequently achieved using mixins like `HloPjRtInterpreterReferenceMixin` which links the `HloEvaluator` based reference backend.

**Example Usage:**
```cpp
class DotOperationTest
    : public ClientLibraryTestRunnerMixin<
          HloPjRtInterpreterReferenceMixin<HloPjRtTestBase>> {
  ErrorSpec error_spec_{0.0001, 1e-5};
};
```
**Sources:** [xla/tests/dot_operation_test.cc:60-65](), [xla/tests/array_elementwise_ops_test.cc:107-115]()

### AOT Testing and Fingerprinting

XLA supports separating compilation and execution for AOT validation. This relies on fingerprinting the `HloModule` and its environment to cache/load executables.

**Sources:** [xla/tests/aot_utils.h:20-40](), [xla/tests/hlo_test_base.cc:49]()

### Backend Suites and Tags

The build system generates test suites for different backends using `generate_backend_suites()` [xla/tests/BUILD:34](). These are controlled by tags documenting hardware requirements:

| Tag | Documentation |
|-----|---------------|
| `requires-gpu-nvidia` | Requires NVIDIA GPU to execute [build_tools/lint/tags.py:66]() |
| `requires-gpu-sm80-only` | Requires exactly sm80 (A100) [build_tools/lint/tags.py:70]() |
| `xla_cpu` | Uses CPU backend [build_tools/lint/tags.py:86]() |

**Sources:** [xla/tests/build_defs.bzl:23-57](), [build_tools/lint/tags.py:29-119]()

---

## Child Pages

For more detailed technical documentation, see the following child pages:

- [HloRunner Framework](#8.1) — Detailed documentation of the `HloRunner` abstraction, `OpaqueExecutable` management, AOT support, and `HloRunnerInterface` implementations.
- [Collective Operations Testing](#8.2) — Explanation of specialized testing for multi-device collectives, including async verification and sharded vs. unsharded comparison logic.

---
**Sources:** [xla/tests/BUILD](), [xla/service/hlo_runner.h](), [xla/service/hlo_runner_interface.h](), [xla/tests/hlo_runner_agnostic_test_base.h](), [xla/tests/hlo_test_base.cc]()

---

# Page: HloRunner Framework

# HloRunner Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/lint/tags.py](build_tools/lint/tags.py)
- [docs/tools_multihost_hlo_runner.md](docs/tools_multihost_hlo_runner.md)
- [xla/backends/gpu/tests/hlo_pjrt_gpu_test_base.cc](xla/backends/gpu/tests/hlo_pjrt_gpu_test_base.cc)
- [xla/hlo/builder/lib/math_test.cc](xla/hlo/builder/lib/math_test.cc)
- [xla/hlo/builder/lib/self_adjoint_eig_test.cc](xla/hlo/builder/lib/self_adjoint_eig_test.cc)
- [xla/hlo/builder/lib/svd_test.cc](xla/hlo/builder/lib/svd_test.cc)
- [xla/primitive_util.cc](xla/primitive_util.cc)
- [xla/primitive_util.h](xla/primitive_util.h)
- [xla/primitive_util_test.cc](xla/primitive_util_test.cc)
- [xla/service/dynamic_padder_ir_test.cc](xla/service/dynamic_padder_ir_test.cc)
- [xla/service/dynamic_padder_test.cc](xla/service/dynamic_padder_test.cc)
- [xla/service/gpu/intel_gpu_compiler_test.cc](xla/service/gpu/intel_gpu_compiler_test.cc)
- [xla/service/hlo_module_util.cc](xla/service/hlo_module_util.cc)
- [xla/service/hlo_runner.cc](xla/service/hlo_runner.cc)
- [xla/service/hlo_runner.h](xla/service/hlo_runner.h)
- [xla/service/hlo_runner_interface.h](xla/service/hlo_runner_interface.h)
- [xla/service/hlo_runner_pjrt.h](xla/service/hlo_runner_pjrt.h)
- [xla/service/hlo_runner_test.cc](xla/service/hlo_runner_test.cc)
- [xla/tests/BUILD](xla/tests/BUILD)
- [xla/tests/aot_utils.cc](xla/tests/aot_utils.cc)
- [xla/tests/aot_utils.h](xla/tests/aot_utils.h)
- [xla/tests/array_elementwise_ops_test.cc](xla/tests/array_elementwise_ops_test.cc)
- [xla/tests/batch_norm_grad_test.cc](xla/tests/batch_norm_grad_test.cc)
- [xla/tests/batch_norm_training_test.cc](xla/tests/batch_norm_training_test.cc)
- [xla/tests/bitcast_convert_test.cc](xla/tests/bitcast_convert_test.cc)
- [xla/tests/build_defs.bzl](xla/tests/build_defs.bzl)
- [xla/tests/collective_pipeliner_execution_test.cc](xla/tests/collective_pipeliner_execution_test.cc)
- [xla/tests/constants_test.cc](xla/tests/constants_test.cc)
- [xla/tests/convert_test.cc](xla/tests/convert_test.cc)
- [xla/tests/convolution_test.cc](xla/tests/convolution_test.cc)
- [xla/tests/convolution_test_1d.cc](xla/tests/convolution_test_1d.cc)
- [xla/tests/copy_test.cc](xla/tests/copy_test.cc)
- [xla/tests/dot_operation_test.cc](xla/tests/dot_operation_test.cc)
- [xla/tests/dynamic_reshape_test.cc](xla/tests/dynamic_reshape_test.cc)
- [xla/tests/get_dimension_size_test.cc](xla/tests/get_dimension_size_test.cc)
- [xla/tests/hlo_pjrt_interpreter_reference_mixin.h](xla/tests/hlo_pjrt_interpreter_reference_mixin.h)
- [xla/tests/hlo_pjrt_test_base.h](xla/tests/hlo_pjrt_test_base.h)
- [xla/tests/hlo_runner_agnostic_test_base.cc](xla/tests/hlo_runner_agnostic_test_base.cc)
- [xla/tests/hlo_runner_agnostic_test_base.h](xla/tests/hlo_runner_agnostic_test_base.h)
- [xla/tests/hlo_test_base.cc](xla/tests/hlo_test_base.cc)
- [xla/tests/hlo_test_base.h](xla/tests/hlo_test_base.h)
- [xla/tests/matrix_ops_simple_test.cc](xla/tests/matrix_ops_simple_test.cc)
- [xla/tests/numerics_test.cc](xla/tests/numerics_test.cc)
- [xla/tests/pjrt_gpu_client_registry.cc](xla/tests/pjrt_gpu_client_registry.cc)
- [xla/tests/reduce_window_test.cc](xla/tests/reduce_window_test.cc)
- [xla/tests/scalar_computations_test.cc](xla/tests/scalar_computations_test.cc)
- [xla/tests/while_test.cc](xla/tests/while_test.cc)
- [xla/tests/xla_test_backend_predicates.cc](xla/tests/xla_test_backend_predicates.cc)
- [xla/tests/xla_test_backend_predicates.h](xla/tests/xla_test_backend_predicates.h)
- [xla/tools/multihost_hlo_runner/BUILD](xla/tools/multihost_hlo_runner/BUILD)
- [xla/tools/multihost_hlo_runner/functional_hlo_runner.cc](xla/tools/multihost_hlo_runner/functional_hlo_runner.cc)
- [xla/tools/multihost_hlo_runner/functional_hlo_runner.h](xla/tools/multihost_hlo_runner/functional_hlo_runner.h)
- [xla/tools/multihost_hlo_runner/functional_hlo_runner_test.cc](xla/tools/multihost_hlo_runner/functional_hlo_runner_test.cc)
- [xla/tools/multihost_hlo_runner/hlo_runner_main.cc](xla/tools/multihost_hlo_runner/hlo_runner_main.cc)
- [xla/tools/multihost_hlo_runner/profiler_interface.h](xla/tools/multihost_hlo_runner/profiler_interface.h)
- [xla/tools/multihost_hlo_runner/python_hlo_runner.cc](xla/tools/multihost_hlo_runner/python_hlo_runner.cc)
- [xla/types.h](xla/types.h)

</details>



The HloRunner Framework provides an abstract interface for executing HLO modules and a comprehensive testing infrastructure for validating XLA implementations across different backends. It enables backend-agnostic testing by abstracting execution details behind the `HloRunnerInterface`, with primary implementations using PjRt for modern backends and legacy StreamExecutor-based implementations.

For information about HLO IR structure and verification, see [HLO IR and Shape System (2.1)](). For details about PjRt runtime systems, see [Runtime Systems (PjRT) (6)]().

## Architecture Overview

The HloRunner framework consists of three primary layers: the runner interface abstraction, concrete runner implementations, and test base classes that provide convenience methods for writing tests.

**HloRunner Framework Architecture**

```mermaid
graph TB
    subgraph "Test Layer"
        TestCase["Test Cases<br/>(e.g., dot_operation_test.cc)"]
        HloRunnerAgnosticTestBase["HloRunnerAgnosticTestBase<br/>Backend-agnostic test infrastructure"]
        HloPjRtTestBase["HloPjRtTestBase<br/>PjRt-specific test base"]
        ReferenceMixin["HloRunnerAgnosticReferenceMixin<br/>Reference comparison support"]
    end
    
    subgraph "Runner Interface"
        HloRunnerInterface["HloRunnerInterface<br/>Abstract execution interface"]
        OpaqueExecutable["OpaqueExecutable<br/>Platform-agnostic executable wrapper"]
        ReplicatedExecuteOptions["ReplicatedExecuteOptions<br/>Multi-device execution config"]
    end
    
    subgraph "Runner Implementations"
        HloRunnerPjRt["HloRunner (alias HloRunnerPjRt)<br/>Main PjRt-based runner"]
        FunctionalHloRunner["FunctionalHloRunner<br/>Multi-host execution utility"]
        HloRunnerLegacy["HloRunnerLegacy<br/>StreamExecutor-based"]
    end
    
    subgraph "PjRt Layer"
        PjRtClient["PjRtClient<br/>Platform abstraction"]
        PjRtExecutable["PjRtExecutable<br/>Compiled executable"]
        PjRtBuffer["PjRtBuffer<br/>Device memory"]
    end
    
    TestCase --> HloRunnerAgnosticTestBase
    TestCase --> HloPjRtTestBase
    HloRunnerAgnosticTestBase --> ReferenceMixin
    HloRunnerAgnosticTestBase --> HloRunnerInterface
    HloPjRtTestBase --> HloRunnerAgnosticTestBase
    
    HloRunnerInterface --> OpaqueExecutable
    HloRunnerInterface --> ReplicatedExecuteOptions
    
    HloRunnerPjRt -.implements.-> HloRunnerInterface
    HloRunnerLegacy -.implements.-> HloRunnerInterface
    
    HloRunnerPjRt --> PjRtClient
    HloRunnerPjRt --> PjRtExecutable
    HloRunnerPjRt --> PjRtBuffer
    
    OpaqueExecutable -.wraps.-> PjRtExecutable
```

Sources: [xla/service/hlo_runner_interface.h:41-162](), [xla/service/hlo_runner_pjrt.h:24-26](), [xla/tests/hlo_runner_agnostic_test_base.h:99-271](), [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:105-180]()

## Core Abstractions

### HloRunnerInterface

`HloRunnerInterface` defines the abstract interface for executing HLO modules. It provides methods for both single-device and replicated multi-device execution, along with compilation and executable management.

**Key Methods:**

| Method | Purpose | Signature |
|--------|---------|-----------|
| `Execute` | Execute HLO module with arguments | `Execute(std::unique_ptr<HloModule>, absl::Span<const Literal*>, bool run_hlo_passes)` |
| `CreateExecutable` | Compile HLO to executable | `CreateExecutable(std::unique_ptr<HloModule>, bool run_hlo_passes)` |
| `ExecuteWithExecutable` | Run pre-compiled executable | `ExecuteWithExecutable(OpaqueExecutable*, absl::Span<const Literal*>, int64_t num_repeats)` |
| `ExecuteReplicated` | Execute on multiple devices | `ExecuteReplicated(std::unique_ptr<HloModule>, const ReplicatedExecuteOptions&)` |

Sources: [xla/service/hlo_runner_interface.h:164-255]()

### HloRunner (formerly HloRunnerPjRt)

`HloRunner` is the primary implementation of `HloRunnerInterface` that leverages the PjRt API. It is responsible for bridging High-Level Optimizer (HLO) structures with the portable runtime.

**Code Entity Mapping: HloRunner to PjRt**

```mermaid
classDiagram
    class HloRunner {
        -PjRtClient client_
        +Execute(HloModule, Literals)
        +CreateExecutable(HloModule)
    }
    class PjRtClient {
        <<interface>>
        +Compile(HloModule)
        +BufferFromHostLiteral(Literal)
    }
    class PjRtExecutable {
        <<interface>>
        +Execute(Buffers)
    }
    class PjRtBuffer {
        <<interface>>
        +ToLiteral()
    }
    HloRunner --> PjRtClient : uses
    HloRunner ..> PjRtExecutable : creates
    HloRunner ..> PjRtBuffer : manages
```

Sources: [xla/service/hlo_runner.h:35-150](), [xla/service/hlo_runner_pjrt.h:24-26]()

### FunctionalHloRunner

`FunctionalHloRunner` is a specialized utility designed for running HLO modules across multiple hosts. It provides advanced options for preprocessing, such as flattening while-loop trip counts and SPMD partitioning modes.

**Key Functional Options:**
*   **SpmdMode**: Controls whether to use GSPMD or Shardy partitioners [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:128-132]().
*   **ModuleArgumentMode**: Supports various input generation strategies including `kUseDeviceIdAsInput`, `kUseRandomInputs`, and `kUninitialized` for low-overhead testing [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:143-160]().
*   **PreprocessingOptions**: Allows annotating trip counts and handling SPMD partitioned modules [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:181-190]().

Sources: [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:105-200](), [xla/tools/multihost_hlo_runner/functional_hlo_runner.cc:103-151]()

## Test Base Class Hierarchy

XLA uses a sophisticated hierarchy of test classes to ensure that HLO operations behave consistently across backends.

### HloRunnerAgnosticTestBase

The `HloRunnerAgnosticTestBase` class is the modern foundation for backend-agnostic tests. Unlike the legacy `HloTestBase`, it relies on `HloRunnerInterface` rather than being hardcoded to StreamExecutor.

**Key Features:**
*   **Module Creation**: `CreateNewVerifiedModule` automatically populates debug options from flags and ensures the module is verified upon destruction [xla/tests/hlo_runner_agnostic_test_base.h:130-131]().
*   **Execution Wrappers**: Provides `Execute`, `ExecuteReplicated`, and `ExecuteWithExecutable` helpers [xla/tests/hlo_runner_agnostic_test_base.h:161-175]().
*   **Agnosticism**: It abstracts away device shape representation and size via functional hooks [xla/tests/hlo_runner_agnostic_test_base.h:109-112]().

Sources: [xla/tests/hlo_runner_agnostic_test_base.h:99-175](), [xla/tests/hlo_runner_agnostic_test_base.cc:63-100]()

### Reference Implementation Comparison

A common pattern in XLA testing is to run a computation on a "test" backend (e.g., GPU) and compare it against a "reference" backend (typically the Interpreter).

**Reference Comparison Flow**

```mermaid
sequenceDiagram
    participant T as Test Case
    participant M as ReferenceMixin
    participant TR as Test Runner (GPU)
    participant RR as Reference Runner (Interpreter)

    T->>M: RunAndCompare(hlo_text)
    M->>TR: Execute(module)
    TR-->>M: Result (Literal)
    M->>RR: Execute(module)
    RR-->>M: Reference (Literal)
    M->>M: LiteralTestUtil::Near(Result, Reference)
    M-->>T: AssertionResult
```

Sources: [xla/tests/hlo_runner_agnostic_reference_mixin.h:58-100](), [xla/tests/hlo_pjrt_interpreter_reference_mixin.h:30-49]()

## AOT Testing and Tooling

### AOT Support
The framework supports Ahead-of-Time (AOT) testing via specialized runners that can serialize and deserialize executables. This is critical for testing environments where the compiler and runtime are separated.
*   **aot_utils**: Provides `MakeHloRunnerPjRtAotAware` which wraps a PjRt client to handle AOT artifacts [xla/tests/aot_utils.h:43-48]().

### Multihost HLO Runner Tool
The `hlo_runner_main` tool provides a command-line interface to the `FunctionalHloRunner`. It is used to run HLO modules from files (text or proto format) and supports profiling via `HLORunnerProfiler`.

**Profiling Infrastructure:**
The `HLORunnerProfiler` uses `tsl::ProfilerSession` to capture CPU and GPU traces during execution [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:70-100](). It can dump results to a path or keep the `XSpace` proto for programmatic analysis [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:76-77]().

Sources: [xla/tools/multihost_hlo_runner/hlo_runner_main.cc:37-86](), [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:70-100](), [xla/tests/aot_utils.cc:43-50]()

## Build System Integration

The testing infrastructure is integrated into Bazel via `generate_backend_suites` and `xla_test` macros.

| Macro | Purpose |
|-------|---------|
| `generate_backend_suites` | Generates test suites for all configured backends (cpu, nvgpu, amdgpu, etc.) [xla/tests/BUILD:34](). |
| `xla_test` | Defines a test target that is automatically instantiated for multiple backends [xla/tests/build_defs.bzl:5-11](). |
| `pjrt_client_registry` | Allows tests to dynamically link against specific PjRt implementations based on the backend being tested [xla/tests/BUILD:150-185](). |

Sources: [xla/tests/BUILD:34-53](), [xla/tests/build_defs.bzl:23-57]()

---

# Page: Collective Operations Testing

# Collective Operations Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/backends/gpu/runtime/all_gather_thunk_test.cc](xla/backends/gpu/runtime/all_gather_thunk_test.cc)
- [xla/backends/gpu/tests/BUILD](xla/backends/gpu/tests/BUILD)
- [xla/backends/gpu/tests/all_reduce_e2e_test.cc](xla/backends/gpu/tests/all_reduce_e2e_test.cc)
- [xla/backends/gpu/tests/collective_ops_e2e_test.cc](xla/backends/gpu/tests/collective_ops_e2e_test.cc)
- [xla/backends/gpu/tests/collective_ops_ffi_test.cc](xla/backends/gpu/tests/collective_ops_ffi_test.cc)
- [xla/backends/gpu/tests/collective_pipeline_parallelism_test.cc](xla/backends/gpu/tests/collective_pipeline_parallelism_test.cc)
- [xla/backends/gpu/tests/command_buffer_profiling_test.cc](xla/backends/gpu/tests/command_buffer_profiling_test.cc)
- [xla/backends/gpu/tests/command_buffer_test.cc](xla/backends/gpu/tests/command_buffer_test.cc)
- [xla/backends/gpu/tests/gpu_kernel_tiling_test.cc](xla/backends/gpu/tests/gpu_kernel_tiling_test.cc)
- [xla/backends/gpu/tests/gpu_pjrt_codegen_test.cc](xla/backends/gpu/tests/gpu_pjrt_codegen_test.cc)
- [xla/backends/gpu/tests/hlo_pjrt_gpu_test_base.cc](xla/backends/gpu/tests/hlo_pjrt_gpu_test_base.cc)
- [xla/backends/gpu/tests/host_cross_compilation_test.cc](xla/backends/gpu/tests/host_cross_compilation_test.cc)
- [xla/backends/gpu/tests/matmul_test.cc](xla/backends/gpu/tests/matmul_test.cc)
- [xla/backends/gpu/tests/multioutput_fusion_test.cc](xla/backends/gpu/tests/multioutput_fusion_test.cc)
- [xla/backends/gpu/transforms/collectives/collective_backend_assigner.cc](xla/backends/gpu/transforms/collectives/collective_backend_assigner.cc)
- [xla/backends/gpu/transforms/collectives/collective_backend_assigner_test.cc](xla/backends/gpu/transforms/collectives/collective_backend_assigner_test.cc)
- [xla/service/hlo_module_util.cc](xla/service/hlo_module_util.cc)
- [xla/service/hlo_runner.cc](xla/service/hlo_runner.cc)
- [xla/service/hlo_runner.h](xla/service/hlo_runner.h)
- [xla/service/hlo_runner_interface.h](xla/service/hlo_runner_interface.h)
- [xla/service/hlo_runner_pjrt.h](xla/service/hlo_runner_pjrt.h)
- [xla/service/hlo_runner_test.cc](xla/service/hlo_runner_test.cc)
- [xla/tests/BUILD](xla/tests/BUILD)
- [xla/tests/aot_utils.cc](xla/tests/aot_utils.cc)
- [xla/tests/aot_utils.h](xla/tests/aot_utils.h)
- [xla/tests/hlo_pjrt_interpreter_reference_mixin.h](xla/tests/hlo_pjrt_interpreter_reference_mixin.h)
- [xla/tests/hlo_pjrt_test_base.h](xla/tests/hlo_pjrt_test_base.h)
- [xla/tests/hlo_runner_agnostic_test_base.cc](xla/tests/hlo_runner_agnostic_test_base.cc)
- [xla/tests/hlo_runner_agnostic_test_base.h](xla/tests/hlo_runner_agnostic_test_base.h)
- [xla/tests/hlo_test_base.cc](xla/tests/hlo_test_base.cc)
- [xla/tests/hlo_test_base.h](xla/tests/hlo_test_base.h)
- [xla/tests/while_test.cc](xla/tests/while_test.cc)

</details>



This page documents XLA's testing infrastructure for collective operations, which are multi-device communication primitives like `AllReduce`, `AllGather`, `AllToAll`, `CollectivePermute`, and `ReduceScatter`. This infrastructure validates both correctness and performance of collective implementations across different execution modes (synchronous vs. asynchronous) and transport mechanisms (NCCL vs. memcpy).

## Overview

Collective operations testing in XLA requires specialized infrastructure to:
- Execute HLO modules across multiple devices simultaneously using `ExecuteReplicated` [xla/service/hlo_runner.cc:95-103]().
- Manage per-device memory allocation including separate allocators for collective memory spaces [xla/backends/gpu/tests/collective_ops_ffi_test.cc:85-88]().
- Test both synchronous and asynchronous collective implementations [xla/backends/gpu/tests/collective_ops_e2e_test.cc:132-144]().
- Verify FFI-based collective operations and custom device-initiated communication [xla/backends/gpu/tests/collective_ops_ffi_test.cc:102-137]().

The testing framework is built on top of `HloRunner` and `HloRunnerAgnosticTestBase`, adding multi-device orchestration and custom memory management [xla/tests/hlo_runner_agnostic_test_base.h:99-105]().

## Test Base Classes

### HloRunnerAgnosticTestBase

`HloRunnerAgnosticTestBase` is the primary base class for tests that run HLO code on multiple devices [xla/tests/hlo_runner_agnostic_test_base.h:99-105](). It relies on `HloRunnerInterface` and supports comparing results between a test backend (e.g., GPU) and a reference backend (Interpreter) [xla/tests/hlo_runner_agnostic_test_base.h:72-80]().

```mermaid
classDiagram
    class HloHardwareIndependentTestBase {
        <<base>>
    }
    
    class HloRunnerAgnosticTestBase {
        -test_runner_: unique_ptr~HloRunnerInterface~
        +Execute(module, arguments) StatusOr~Literal~
        +ExecuteReplicated(module, arguments, num_devices) StatusOr~vector~Literal~~
        +CreateNewVerifiedModule(name, replica_count) unique_ptr~VerifiedHloModule~
    }
    
    class CollectiveOpsE2ETestBase {
        <<base>>
    }

    class CollectiveOpsTestFFI {
        +PrepareAllReduce() Status
        +PrepareDeviceAllReduce() Status
    }
    
    HloHardwareIndependentTestBase <|-- HloRunnerAgnosticTestBase
    HloRunnerAgnosticTestBase <|-- CollectiveOpsE2ETestBase
    CollectiveOpsE2ETestBase <|-- CollectiveOpsTestFFI
```
Sources: [xla/tests/hlo_runner_agnostic_test_base.h:99-165](), [xla/backends/gpu/tests/collective_ops_ffi_test.cc:83-98]()

### CollectiveOpsE2ETestBase

This base class specializes the agnostic runner for collective-specific end-to-end tests. It allows configuring memory sizes for both general device memory and dedicated collective memory pools [xla/backends/gpu/tests/collective_ops_ffi_test.cc:85-87]().

## Collective Ops FFI Testing

A significant portion of collective testing involves verifying the Foreign Function Interface (FFI) integration for GPU collectives. This validates that the XLA runtime correctly handles collective clique requests and memory synchronization [xla/backends/gpu/tests/collective_ops_ffi_test.cc:114-137]().

### Collective Request Lifecycle

The testing infrastructure verifies the "Prepare" and "Execute" phases of collective FFI handlers:

1.  **Prepare Phase**: The test verifies that `CollectiveCliqueRequests` correctly identifies the needed `GpuCliqueKey` [xla/backends/gpu/tests/collective_ops_ffi_test.cc:114-124]().
2.  **Memory Request**: For device-initiated collectives, the test ensures `CollectiveMemoryRequests` successfully requests symmetric addresses for source and destination buffers [xla/backends/gpu/tests/collective_ops_ffi_test.cc:168-172]().
3.  **Synchronization**: Tests use `absl::BlockingCounter` and `absl::Mutex` to synchronize between host-side verification and device-side kernel execution [xla/backends/gpu/tests/collective_ops_ffi_test.cc:68-79]().

```mermaid
sequenceDiagram
    participant Test as FFI Collective Test
    participant Runtime as XLA GPU Runtime
    participant Handler as FFI Prepare Handler
    participant Memory as CollectiveMemoryRequests

    Test->>Runtime: Execute Replicated HLO
    Runtime->>Handler: Call Prepare()
    Handler->>Runtime: RequestClique(GpuCliqueKey)
    Handler->>Memory: RequestSymmetricAddress(Buffer)
    Runtime->>Runtime: Initialize NCCL/NVSHMEM
    Runtime->>Test: Return Results
```
Sources: [xla/backends/gpu/tests/collective_ops_ffi_test.cc:114-174](), [xla/backends/gpu/tests/collective_ops_ffi_test.cc:68-79]()

## Multi-Device Execution and Verification

### Replicated Execution Flow

The `HloRunner::ExecuteReplicated` method is the core engine for collective tests [xla/service/hlo_runner.cc:95-103](). It handles:
- **Device Assignment**: Creating a `DeviceAssignment` mapping replicas and partitions to physical device IDs [xla/service/hlo_runner.cc:173-180]().
- **Literal Transfer**: Moving test data from host `Literal` objects to `PjRtBuffer` instances on the target devices [xla/service/hlo_runner.cc:54-60]().
- **Parallel Launch**: Using a thread pool to launch execution across multiple devices simultaneously [xla/service/hlo_runner.cc:70-71]().

Sources: [xla/service/hlo_runner.cc:54-180](), [xla/service/hlo_runner.h:95-113]()

### Command Buffer Verification

Collective operations are often tested within "Command Buffers" to ensure that communication thunks are correctly recorded and updated [xla/backends/gpu/tests/command_buffer_test.cc:102-133]().

The `ExecuteThreePhasesAndExpect` pattern is used to verify:
1.  **Warm-up**: Initial execution to trigger thunk preparation [xla/backends/gpu/tests/command_buffer_test.cc:107-111]().
2.  **Create**: Recording the collective operations into a GPU command buffer [xla/backends/gpu/tests/command_buffer_test.cc:113-117]().
3.  **Update**: Re-executing the command buffer with different buffer addresses to ensure pointers are updated correctly [xla/backends/gpu/tests/command_buffer_test.cc:119-133]().

Sources: [xla/backends/gpu/tests/command_buffer_test.cc:99-133]()

## Comparison Testing

Collective tests frequently use a "Reference Mixin" strategy where results from the GPU backend are compared against a reference implementation (usually the Interpreter) [xla/backends/gpu/tests/command_buffer_test.cc:49-51]().

| Test Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Test Runner** | Executes HLO on target hardware (GPU) | `test_runner()` [xla/tests/hlo_runner_agnostic_test_base.h:170]() |
| **Reference Runner** | Executes HLO on reference backend (Interpreter) | `reference_runner()` [xla/tests/hlo_runner_agnostic_test_base.h:171]() |
| **Result Comparator** | Validates numerical equality with error tolerances | `LiteralTestUtil::Equal` [xla/tests/literal_test_util.h:26]() |
| **Error Specification** | Defines absolute/relative error bounds | `ErrorSpec` [xla/error_spec.h:1-20]() |

Sources: [xla/tests/hlo_runner_agnostic_test_base.h:170-171](), [xla/backends/gpu/tests/command_buffer_test.cc:137-160](), [xla/tests/literal_test_util.h:26]()

## Summary of Testing Utilities

- **VerifiedHloModule**: An `HloModule` subclass that automatically runs the `HloVerifier` upon destruction to ensure IR consistency [xla/tests/hlo_runner_agnostic_test_base.h:130-131]().
- **PjRtClientRegistry**: Used to obtain the appropriate `PjRtClient` for the test environment (CPU, GPU, or Interpreter) [xla/tests/pjrt_client_registry.h:1-20]().
- **LiteralUtil::MakePointers**: Helper to convert a collection of `Literal` objects into a span of pointers for the runner interface [xla/backends/gpu/tests/command_buffer_test.cc:146]() .

Sources: [xla/tests/hlo_runner_agnostic_test_base.cc:93-100](), [xla/tests/pjrt_client_registry.cc:1-20](), [xla/backends/gpu/tests/command_buffer_test.cc:145-147]()

---

# Page: Developer Tools and Profiling

# Developer Tools and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/backends/gpu/BUILD](xla/backends/gpu/BUILD)
- [xla/backends/gpu/ffi.h](xla/backends/gpu/ffi.h)
- [xla/backends/gpu/runtime/custom_call_thunk.cc](xla/backends/gpu/runtime/custom_call_thunk.cc)
- [xla/backends/gpu/runtime/custom_call_thunk.h](xla/backends/gpu/runtime/custom_call_thunk.h)
- [xla/backends/gpu/runtime/custom_call_thunk_test.cc](xla/backends/gpu/runtime/custom_call_thunk_test.cc)
- [xla/backends/gpu/target_config/specs/rtx6000pro.txtpb](xla/backends/gpu/target_config/specs/rtx6000pro.txtpb)
- [xla/backends/profiler/gpu/BUILD](xla/backends/profiler/gpu/BUILD)
- [xla/backends/profiler/gpu/cuda_test.cu.cc](xla/backends/profiler/gpu/cuda_test.cu.cc)
- [xla/backends/profiler/gpu/cupti_buffer_events.cc](xla/backends/profiler/gpu/cupti_buffer_events.cc)
- [xla/backends/profiler/gpu/cupti_buffer_events.h](xla/backends/profiler/gpu/cupti_buffer_events.h)
- [xla/backends/profiler/gpu/cupti_collector.cc](xla/backends/profiler/gpu/cupti_collector.cc)
- [xla/backends/profiler/gpu/cupti_collector.h](xla/backends/profiler/gpu/cupti_collector.h)
- [xla/backends/profiler/gpu/cupti_collector_test.cc](xla/backends/profiler/gpu/cupti_collector_test.cc)
- [xla/backends/profiler/gpu/cupti_error_manager.cc](xla/backends/profiler/gpu/cupti_error_manager.cc)
- [xla/backends/profiler/gpu/cupti_error_manager.h](xla/backends/profiler/gpu/cupti_error_manager.h)
- [xla/backends/profiler/gpu/cupti_interface.h](xla/backends/profiler/gpu/cupti_interface.h)
- [xla/backends/profiler/gpu/cupti_marker_data_parser.cc](xla/backends/profiler/gpu/cupti_marker_data_parser.cc)
- [xla/backends/profiler/gpu/cupti_marker_data_parser.h](xla/backends/profiler/gpu/cupti_marker_data_parser.h)
- [xla/backends/profiler/gpu/cupti_marker_data_parser_ext.cc](xla/backends/profiler/gpu/cupti_marker_data_parser_ext.cc)
- [xla/backends/profiler/gpu/cupti_nvtx_ext_payload.cc](xla/backends/profiler/gpu/cupti_nvtx_ext_payload.cc)
- [xla/backends/profiler/gpu/cupti_nvtx_ext_payload.h](xla/backends/profiler/gpu/cupti_nvtx_ext_payload.h)
- [xla/backends/profiler/gpu/cupti_pm_sampler_impl.cc](xla/backends/profiler/gpu/cupti_pm_sampler_impl.cc)
- [xla/backends/profiler/gpu/cupti_pm_sampler_impl.h](xla/backends/profiler/gpu/cupti_pm_sampler_impl.h)
- [xla/backends/profiler/gpu/cupti_pm_sampler_utils.cc](xla/backends/profiler/gpu/cupti_pm_sampler_utils.cc)
- [xla/backends/profiler/gpu/cupti_pm_sampler_utils.h](xla/backends/profiler/gpu/cupti_pm_sampler_utils.h)
- [xla/backends/profiler/gpu/cupti_tracer.cc](xla/backends/profiler/gpu/cupti_tracer.cc)
- [xla/backends/profiler/gpu/cupti_tracer.h](xla/backends/profiler/gpu/cupti_tracer.h)
- [xla/backends/profiler/gpu/cupti_tracer_options_utils.cc](xla/backends/profiler/gpu/cupti_tracer_options_utils.cc)
- [xla/backends/profiler/gpu/cupti_wrapper.cc](xla/backends/profiler/gpu/cupti_wrapper.cc)
- [xla/backends/profiler/gpu/cupti_wrapper.h](xla/backends/profiler/gpu/cupti_wrapper.h)
- [xla/backends/profiler/gpu/cupti_wrapper_stub.cc](xla/backends/profiler/gpu/cupti_wrapper_stub.cc)
- [xla/backends/profiler/gpu/device_tracer_cuda.cc](xla/backends/profiler/gpu/device_tracer_cuda.cc)
- [xla/backends/profiler/gpu/mock_cupti.h](xla/backends/profiler/gpu/mock_cupti.h)
- [xla/backends/profiler/gpu/profile_with_cuda_kernels_test.cc](xla/backends/profiler/gpu/profile_with_cuda_kernels_test.cc)
- [xla/ffi/BUILD](xla/ffi/BUILD)
- [xla/ffi/api/api.h](xla/ffi/api/api.h)
- [xla/ffi/api/c_api.h](xla/ffi/api/c_api.h)
- [xla/ffi/api/c_api_internal.h](xla/ffi/api/c_api_internal.h)
- [xla/ffi/api/ffi.h](xla/ffi/api/ffi.h)
- [xla/ffi/api/ffi_test.cc](xla/ffi/api/ffi_test.cc)
- [xla/ffi/execution_state.cc](xla/ffi/execution_state.cc)
- [xla/ffi/execution_state.h](xla/ffi/execution_state.h)
- [xla/ffi/execution_state_test.cc](xla/ffi/execution_state_test.cc)
- [xla/ffi/ffi.h](xla/ffi/ffi.h)
- [xla/ffi/ffi_api.cc](xla/ffi/ffi_api.cc)
- [xla/ffi/ffi_api.h](xla/ffi/ffi_api.h)
- [xla/ffi/ffi_internal_api.cc](xla/ffi/ffi_internal_api.cc)
- [xla/ffi/ffi_registry.cc](xla/ffi/ffi_registry.cc)
- [xla/ffi/ffi_registry.h](xla/ffi/ffi_registry.h)
- [xla/ffi/ffi_structs.h](xla/ffi/ffi_structs.h)
- [xla/ffi/ffi_test.cc](xla/ffi/ffi_test.cc)
- [xla/ffi/type_registry.cc](xla/ffi/type_registry.cc)
- [xla/ffi/type_registry.h](xla/ffi/type_registry.h)
- [xla/ffi/type_registry_test.cc](xla/ffi/type_registry_test.cc)
- [xla/hlo/transforms/collectives/collectives_schedule_linearizer.cc](xla/hlo/transforms/collectives/collectives_schedule_linearizer.cc)
- [xla/pjrt/host_callback.cc](xla/pjrt/host_callback.cc)
- [xla/pjrt/host_callback.h](xla/pjrt/host_callback.h)
- [xla/pjrt/host_callback_test.cc](xla/pjrt/host_callback_test.cc)
- [xla/pjrt/pjrt_client.cc](xla/pjrt/pjrt_client.cc)
- [xla/pjrt/pjrt_client_test.cc](xla/pjrt/pjrt_client_test.cc)
- [xla/service/gpu/custom_call_test.cc](xla/service/gpu/custom_call_test.cc)
- [xla/service/gpu/gb200_cross_compilation_test.cc](xla/service/gpu/gb200_cross_compilation_test.cc)
- [xla/service/xla_aot_compile_cpu_test.cc](xla/service/xla_aot_compile_cpu_test.cc)
- [xla/service/xla_compile.bzl](xla/service/xla_compile.bzl)
- [xla/service/xla_compile_main.cc](xla/service/xla_compile_main.cc)
- [xla/tests/collective_ops_test.cc](xla/tests/collective_ops_test.cc)
- [xla/tools/BUILD](xla/tools/BUILD)
- [xla/tools/collective_perf_table_gen.cc](xla/tools/collective_perf_table_gen.cc)
- [xla/tools/collective_perf_table_gen.h](xla/tools/collective_perf_table_gen.h)
- [xla/tools/collective_perf_table_gen_main.cc](xla/tools/collective_perf_table_gen_main.cc)
- [xla/tools/collective_perf_table_gen_test.cc](xla/tools/collective_perf_table_gen_test.cc)
- [xla/tools/xla_compile_lib.cc](xla/tools/xla_compile_lib.cc)
- [xla/tools/xla_compile_lib.h](xla/tools/xla_compile_lib.h)
- [xla/tools/xla_cpu_compile_lib_test.cc](xla/tools/xla_cpu_compile_lib_test.cc)
- [xla/tools/xla_deviceless_compile_lib_test.cc](xla/tools/xla_deviceless_compile_lib_test.cc)
- [xla/tools/xla_gpu_compile_lib_test.cc](xla/tools/xla_gpu_compile_lib_test.cc)

</details>



XLA provides a robust ecosystem of tools and infrastructure designed for compiler development, performance analysis, and extensibility. This includes command-line utilities for HLO manipulation, a comprehensive profiling system for hardware tracing, and a Foreign Function Interface (FFI) for integrating custom kernels.

## HLO Developer Tools

XLA includes several standalone binaries that allow developers to isolate, optimize, and test HLO modules without running a full framework like TensorFlow or JAX.

*   **`hlo-opt`**: A compiler exploration tool used to run specific HLO optimization passes on an input HLO module [xla/tools/BUILD:83-96]().
*   **`hlo-extractor`**: A utility for extracting subgraphs or specific computations from a larger HLO module for isolated debugging [xla/tools/BUILD:70-74]().
*   **`xla_compile`**: A tool for Ahead-of-Time (AOT) compilation, supporting both CPU and GPU targets. It can produce serialized executables and HLO modules for specific hardware configurations (e.g., Nvidia H100, AMD MI200) without requiring the physical device to be present [xla/tools/xla_compile_lib.cc:110-120]().
*   **`dumped_computation_to_text`**: Converts serialized HLO protos into human-readable text format [xla/tools/BUILD:133-135]().

For details, see [HLO Developer Tools](#9.1).

## Profiling Infrastructure

The profiling infrastructure enables deep performance analysis of XLA computations, particularly on GPU backends. It leverages hardware-specific APIs to capture execution traces and correlates them with the high-level HLO IR.

*   **Device Tracers**: The `device_tracer` library provides a unified interface for GPU profiling. It uses `device_tracer_cuda.cc` (CUPTI-based) for NVIDIA GPUs and `device_tracer_rocm.cc` for AMD GPUs [xla/backends/profiler/gpu/BUILD:18-31]().
*   **CUPTI Integration**: For NVIDIA hardware, `CuptiTracer` captures driver and runtime API calls, kernel launches, and memory copies (H2D, D2H, D2D) [xla/backends/profiler/gpu/cupti_tracer.cc:112-126]().
*   **XPlane Model**: Profiling data is structured using the `XPlane` model, which allows performance data to be visualized in tools like TensorBoard (XProf) [xla/backends/profiler/gpu/cupti_tracer.cc:69-79]().

### Profiling Component Relationship
The following diagram illustrates how profiling events flow from the hardware driver to the XLA analysis tools.

```mermaid
graph TD
    subgraph "Hardware Layer"
        GPU["NVIDIA/AMD GPU"]
    end

    subgraph "Tracing Layer"
        CUPTI["cupti_interface.h"]
        TRACER["CuptiTracer"]
        COLL["CuptiCollector"]
    end

    subgraph "Data Space"
        XP["XPlane (xplane.pb.h)"]
        LOG["Event Logs"]
    end

    GPU -->|Activity Records| CUPTI
    CUPTI -->|Callbacks| TRACER
    TRACER --> COLL
    COLL -->|Serialize| XP
    XP -->|Visualize| XProf["XProf / TensorBoard"]

    style XP stroke-dasharray: 5 5
```
Sources: [xla/backends/profiler/gpu/cupti_tracer.h:1-20](), [xla/backends/profiler/gpu/BUILD:89-103](), [xla/backends/profiler/gpu/cupti_collector.cc:1-30]()

For details, see [Profiling Infrastructure](#9.2).

## Custom Calls and FFI

The XLA Foreign Function Interface (FFI) provides a type-safe mechanism for executing custom C++ or CUDA kernels as part of an XLA computation.

*   **C API/ABI**: A stable C API (`c_api.h`) ensures compatibility across different compiler versions and toolchains [xla/ffi/api/c_api.h:1-50]().
*   **Type-Safe Bindings**: The `ffi.h` header provides C++ templates for decoding call frames, allowing developers to define handlers with standard C++ types (e.g., `Span<const float>`) instead of raw pointers [xla/ffi/api/api.h:42-57]().
*   **Thunk Integration**: On GPUs, custom calls are executed via the `CustomCallThunk`, which manages the transition between XLA's runtime and the FFI handler [xla/backends/gpu/runtime/custom_call_thunk.cc:150-166]().

### FFI Invocation Flow
This diagram bridges the HLO instruction to the actual C++ handler implementation.

```mermaid
graph LR
    HLO["HloInstruction (kCustomCall)"] -->|Target Name| REG["FfiRegistry"]
    REG -->|Lookup| BUNDLE["XLA_FFI_Handler_Bundle"]
    
    subgraph "FFI Runtime"
        THUNK["CustomCallThunk::Execute"]
        FRAME["ffi::CallFrame"]
        INVOKE["ffi::InvokeHandler"]
    end

    BUNDLE --> THUNK
    THUNK --> FRAME
    FRAME --> INVOKE
    INVOKE -->|Decoded Args| USER["User C++ Handler"]

    style USER stroke-width:4px
```
Sources: [xla/backends/gpu/runtime/custom_call_thunk.cc:150-175](), [xla/ffi/api/api.h:42-60](), [xla/ffi/ffi_api.cc:64-73]()

For details, see [Custom Calls and FFI](#9.3).

## Host Offloading

Host offloading allows XLA to move specific parts of a computation from the accelerator (GPU/TPU) back to the host CPU. This is typically used for operations that are not supported on the accelerator or for memory-intensive tasks that benefit from host-side capacity.

*   **Host Callbacks**: Mechanisms in PjRT (`host_callback.h`) allow the device to signal the host to perform work [xla/pjrt/host_callback.h:1-25]().
*   **Layout Analysis**: The system ensures that data transferred between host and device during offloading maintains consistent memory layouts [xla/tools/xla_compile_lib.cc:63-75]().

For details, see [Host Offloading](#9.4).

## Summary of Tools

| Tool | Primary File | Purpose |
| :--- | :--- | :--- |
| `hlo-opt` | [xla/tools/BUILD:83]() | Run HLO passes for debugging. |
| `xla_compile` | [xla/tools/xla_compile_lib.cc:85]() | AOT compile HLO for specific targets. |
| `device_tracer` | [xla/backends/profiler/gpu/BUILD:19]() | Capture hardware execution traces. |
| `FfiRegistry` | [xla/ffi/ffi_api.cc:40]() | Manage custom call registrations. |
| `CustomCallThunk` | [xla/backends/gpu/runtime/custom_call_thunk.cc:150]() | Execute FFI calls on GPU. |

Sources: [xla/tools/BUILD:1-100](), [xla/backends/profiler/gpu/BUILD:1-50](), [xla/ffi/api/api.h:1-60](), [xla/backends/gpu/runtime/custom_call_thunk.cc:1-160]()

---

# Page: HLO Developer Tools

# HLO Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tools_multihost_hlo_runner.md](docs/tools_multihost_hlo_runner.md)
- [xla/backends/gpu/target_config/specs/rtx6000pro.txtpb](xla/backends/gpu/target_config/specs/rtx6000pro.txtpb)
- [xla/hlo/builder/lib/self_adjoint_eig_test.cc](xla/hlo/builder/lib/self_adjoint_eig_test.cc)
- [xla/hlo/ir/dfs_hlo_visitor.h](xla/hlo/ir/dfs_hlo_visitor.h)
- [xla/hlo/ir/hlo_opcode.h](xla/hlo/ir/hlo_opcode.h)
- [xla/hlo/tools/hlo_diff/BUILD](xla/hlo/tools/hlo_diff/BUILD)
- [xla/hlo/tools/hlo_diff/graph/BUILD](xla/hlo/tools/hlo_diff/graph/BUILD)
- [xla/hlo/tools/hlo_diff/graph/analysis/hlo_value_tracing.cc](xla/hlo/tools/hlo_diff/graph/analysis/hlo_value_tracing.cc)
- [xla/hlo/tools/hlo_diff/graph/hlo_gumgraph.cc](xla/hlo/tools/hlo_diff/graph/hlo_gumgraph.cc)
- [xla/hlo/tools/hlo_diff/graph/hlo_gumgraph.h](xla/hlo/tools/hlo_diff/graph/hlo_gumgraph.h)
- [xla/hlo/tools/hlo_diff/graph/hlo_gumgraph_node.h](xla/hlo/tools/hlo_diff/graph/hlo_gumgraph_node.h)
- [xla/hlo/tools/hlo_diff/graph/hlo_gumgraph_test.cc](xla/hlo/tools/hlo_diff/graph/hlo_gumgraph_test.cc)
- [xla/hlo/tools/hlo_diff/graph/utils/hlo_gumgraph_dfs.cc](xla/hlo/tools/hlo_diff/graph/utils/hlo_gumgraph_dfs.cc)
- [xla/hlo/tools/hlo_diff/graph/utils/hlo_gumgraph_dfs_test.cc](xla/hlo/tools/hlo_diff/graph/utils/hlo_gumgraph_dfs_test.cc)
- [xla/hlo/tools/hlo_diff/hlo_diff_eval.cc](xla/hlo/tools/hlo_diff/hlo_diff_eval.cc)
- [xla/hlo/tools/hlo_diff/hlo_diff_eval_test.cc](xla/hlo/tools/hlo_diff/hlo_diff_eval_test.cc)
- [xla/hlo/tools/hlo_diff/hlo_diff_main.cc](xla/hlo/tools/hlo_diff/hlo_diff_main.cc)
- [xla/hlo/tools/hlo_diff/hlo_diff_result.cc](xla/hlo/tools/hlo_diff/hlo_diff_result.cc)
- [xla/hlo/tools/hlo_diff/hlo_diff_result.h](xla/hlo/tools/hlo_diff/hlo_diff_result.h)
- [xla/hlo/tools/hlo_diff/hlo_diff_result_test.cc](xla/hlo/tools/hlo_diff/hlo_diff_result_test.cc)
- [xla/hlo/tools/hlo_diff/hlo_diff_summary.cc](xla/hlo/tools/hlo_diff/hlo_diff_summary.cc)
- [xla/hlo/tools/hlo_diff/hlo_diff_summary.h](xla/hlo/tools/hlo_diff/hlo_diff_summary.h)
- [xla/hlo/tools/hlo_diff/hlo_diff_summary_test.cc](xla/hlo/tools/hlo_diff/hlo_diff_summary_test.cc)
- [xla/hlo/tools/hlo_diff/hlo_gumgraph_diff.cc](xla/hlo/tools/hlo_diff/hlo_gumgraph_diff.cc)
- [xla/hlo/tools/hlo_diff/hlo_gumgraph_diff.h](xla/hlo/tools/hlo_diff/hlo_gumgraph_diff.h)
- [xla/hlo/tools/hlo_diff/hlo_gumgraph_diff_test.cc](xla/hlo/tools/hlo_diff/hlo_gumgraph_diff_test.cc)
- [xla/hlo/tools/hlo_diff/hlo_gumgraph_mappings.h](xla/hlo/tools/hlo_diff/hlo_gumgraph_mappings.h)
- [xla/hlo/tools/hlo_diff/matchers/BUILD](xla/hlo/tools/hlo_diff/matchers/BUILD)
- [xla/hlo/tools/hlo_diff/matchers/bipartite_matching.cc](xla/hlo/tools/hlo_diff/matchers/bipartite_matching.cc)
- [xla/hlo/tools/hlo_diff/matchers/bipartite_matching.h](xla/hlo/tools/hlo_diff/matchers/bipartite_matching.h)
- [xla/hlo/tools/hlo_diff/matchers/bipartite_matching_test.cc](xla/hlo/tools/hlo_diff/matchers/bipartite_matching_test.cc)
- [xla/hlo/tools/hlo_diff/matchers/bottom_up_matcher.cc](xla/hlo/tools/hlo_diff/matchers/bottom_up_matcher.cc)
- [xla/hlo/tools/hlo_diff/matchers/bottom_up_matcher.h](xla/hlo/tools/hlo_diff/matchers/bottom_up_matcher.h)
- [xla/hlo/tools/hlo_diff/matchers/bottom_up_matcher_test.cc](xla/hlo/tools/hlo_diff/matchers/bottom_up_matcher_test.cc)
- [xla/hlo/tools/hlo_diff/matchers/exact_subgraph_matcher.cc](xla/hlo/tools/hlo_diff/matchers/exact_subgraph_matcher.cc)
- [xla/hlo/tools/hlo_diff/matchers/exact_subgraph_matcher.h](xla/hlo/tools/hlo_diff/matchers/exact_subgraph_matcher.h)
- [xla/hlo/tools/hlo_diff/matchers/gumgraph_matcher.h](xla/hlo/tools/hlo_diff/matchers/gumgraph_matcher.h)
- [xla/hlo/tools/hlo_diff/matchers/hlo_call_graph_matcher.cc](xla/hlo/tools/hlo_diff/matchers/hlo_call_graph_matcher.cc)
- [xla/hlo/tools/hlo_diff/matchers/hlo_computation_graph_matcher.cc](xla/hlo/tools/hlo_diff/matchers/hlo_computation_graph_matcher.cc)
- [xla/hlo/tools/hlo_diff/matchers/hlo_computation_graph_matcher_test.cc](xla/hlo/tools/hlo_diff/matchers/hlo_computation_graph_matcher_test.cc)
- [xla/hlo/tools/hlo_diff/matchers/manual_matcher.cc](xla/hlo/tools/hlo_diff/matchers/manual_matcher.cc)
- [xla/hlo/tools/hlo_diff/matchers/manual_matcher.h](xla/hlo/tools/hlo_diff/matchers/manual_matcher.h)
- [xla/hlo/tools/hlo_diff/matchers/manual_matcher_test.cc](xla/hlo/tools/hlo_diff/matchers/manual_matcher_test.cc)
- [xla/hlo/tools/hlo_diff/matchers/similarity.cc](xla/hlo/tools/hlo_diff/matchers/similarity.cc)
- [xla/hlo/tools/hlo_diff/matchers/similarity.h](xla/hlo/tools/hlo_diff/matchers/similarity.h)
- [xla/hlo/tools/hlo_diff/matchers/similarity_test.cc](xla/hlo/tools/hlo_diff/matchers/similarity_test.cc)
- [xla/hlo/tools/hlo_diff/matchers/top_down_matcher.cc](xla/hlo/tools/hlo_diff/matchers/top_down_matcher.cc)
- [xla/hlo/tools/hlo_diff/matchers/top_down_matcher.h](xla/hlo/tools/hlo_diff/matchers/top_down_matcher.h)
- [xla/hlo/tools/hlo_diff/matchers/top_down_matcher_test.cc](xla/hlo/tools/hlo_diff/matchers/top_down_matcher_test.cc)
- [xla/hlo/tools/hlo_diff/proto/BUILD](xla/hlo/tools/hlo_diff/proto/BUILD)
- [xla/hlo/tools/hlo_diff/proto/diff_result.proto](xla/hlo/tools/hlo_diff/proto/diff_result.proto)
- [xla/hlo/tools/hlo_diff/render/BUILD](xla/hlo/tools/hlo_diff/render/BUILD)
- [xla/hlo/tools/hlo_diff/render/hlo_gumgraph_html_renderer.cc](xla/hlo/tools/hlo_diff/render/hlo_gumgraph_html_renderer.cc)
- [xla/hlo/tools/hlo_diff/render/hlo_gumgraph_html_renderer.h](xla/hlo/tools/hlo_diff/render/hlo_gumgraph_html_renderer.h)
- [xla/hlo/tools/hlo_diff/render/hlo_gumgraph_html_renderer_test.cc](xla/hlo/tools/hlo_diff/render/hlo_gumgraph_html_renderer_test.cc)
- [xla/hlo/tools/hlo_diff/render/hlo_gumgraph_renderer_util.cc](xla/hlo/tools/hlo_diff/render/hlo_gumgraph_renderer_util.cc)
- [xla/hlo/tools/hlo_diff/render/hlo_gumgraph_renderer_util.h](xla/hlo/tools/hlo_diff/render/hlo_gumgraph_renderer_util.h)
- [xla/hlo/tools/hlo_diff/render/hlo_gumgraph_renderer_util_test.cc](xla/hlo/tools/hlo_diff/render/hlo_gumgraph_renderer_util_test.cc)
- [xla/hlo/tools/hlo_diff/utils/BUILD](xla/hlo/tools/hlo_diff/utils/BUILD)
- [xla/hlo/tools/hlo_diff/utils/bidirectional_map.h](xla/hlo/tools/hlo_diff/utils/bidirectional_map.h)
- [xla/hlo/tools/hlo_diff/utils/text_diff.cc](xla/hlo/tools/hlo_diff/utils/text_diff.cc)
- [xla/hlo/tools/hlo_diff/utils/text_diff.h](xla/hlo/tools/hlo_diff/utils/text_diff.h)
- [xla/hlo/tools/hlo_diff/utils/text_diff_test.cc](xla/hlo/tools/hlo_diff/utils/text_diff_test.cc)
- [xla/hlo/transforms/collectives/collectives_schedule_linearizer.cc](xla/hlo/transforms/collectives/collectives_schedule_linearizer.cc)
- [xla/service/dynamic_padder_ir_test.cc](xla/service/dynamic_padder_ir_test.cc)
- [xla/service/dynamic_padder_test.cc](xla/service/dynamic_padder_test.cc)
- [xla/service/gpu/gb200_cross_compilation_test.cc](xla/service/gpu/gb200_cross_compilation_test.cc)
- [xla/service/hlo_module_util.h](xla/service/hlo_module_util.h)
- [xla/service/xla_aot_compile_cpu_test.cc](xla/service/xla_aot_compile_cpu_test.cc)
- [xla/service/xla_compile.bzl](xla/service/xla_compile.bzl)
- [xla/service/xla_compile_main.cc](xla/service/xla_compile_main.cc)
- [xla/tests/collective_ops_test.cc](xla/tests/collective_ops_test.cc)
- [xla/tests/convolution_test.cc](xla/tests/convolution_test.cc)
- [xla/tests/convolution_test_1d.cc](xla/tests/convolution_test_1d.cc)
- [xla/tools/BUILD](xla/tools/BUILD)
- [xla/tools/collective_perf_table_gen.cc](xla/tools/collective_perf_table_gen.cc)
- [xla/tools/collective_perf_table_gen.h](xla/tools/collective_perf_table_gen.h)
- [xla/tools/collective_perf_table_gen_main.cc](xla/tools/collective_perf_table_gen_main.cc)
- [xla/tools/collective_perf_table_gen_test.cc](xla/tools/collective_perf_table_gen_test.cc)
- [xla/tools/multihost_hlo_runner/BUILD](xla/tools/multihost_hlo_runner/BUILD)
- [xla/tools/multihost_hlo_runner/functional_hlo_runner.cc](xla/tools/multihost_hlo_runner/functional_hlo_runner.cc)
- [xla/tools/multihost_hlo_runner/functional_hlo_runner.h](xla/tools/multihost_hlo_runner/functional_hlo_runner.h)
- [xla/tools/multihost_hlo_runner/functional_hlo_runner_test.cc](xla/tools/multihost_hlo_runner/functional_hlo_runner_test.cc)
- [xla/tools/multihost_hlo_runner/hlo_runner_main.cc](xla/tools/multihost_hlo_runner/hlo_runner_main.cc)
- [xla/tools/multihost_hlo_runner/profiler_interface.h](xla/tools/multihost_hlo_runner/profiler_interface.h)
- [xla/tools/multihost_hlo_runner/python_hlo_runner.cc](xla/tools/multihost_hlo_runner/python_hlo_runner.cc)
- [xla/tools/xla_compile_lib.cc](xla/tools/xla_compile_lib.cc)
- [xla/tools/xla_compile_lib.h](xla/tools/xla_compile_lib.h)
- [xla/tools/xla_cpu_compile_lib_test.cc](xla/tools/xla_cpu_compile_lib_test.cc)
- [xla/tools/xla_deviceless_compile_lib_test.cc](xla/tools/xla_deviceless_compile_lib_test.cc)
- [xla/tools/xla_gpu_compile_lib_test.cc](xla/tools/xla_gpu_compile_lib_test.cc)

</details>



XLA provides a suite of command-line utilities and libraries designed to assist developers in debugging, optimizing, and validating High-Level Optimizer (HLO) IR. These tools bridge the gap between high-level framework code and low-level backend execution, allowing for isolated testing of compilation passes, execution of HLO modules across distributed hosts, and structural comparison of HLO graphs.

## hlo-opt: Compiler Exploration

The `hlo-opt` tool is a compiler driver used to run specific HLO optimization passes or pipelines on an input HLO module. It is primarily used for regression testing (via LLVM Lit) and for inspecting the effects of individual transformations on the IR.

### Implementation and Data Flow
`hlo-opt` acts as a wrapper around the `HloPassPipeline`. It parses HLO text, applies requested passes, and outputs the resulting HLO text. It supports both CPU and GPU backend-specific optimizations.

| Feature | Description |
| :--- | :--- |
| **Input Formats** | HLO Text, HLO Proto |
| **Backend Support** | CPU, NVPTX (NVIDIA), AMDGPU (ROCm) |
| **Pass Injection** | Allows running arbitrary `HloModulePass` or `HloPassPipeline` |

The tool's entry point is defined in `opt_main` [xla/tools/BUILD:87-87](), with platform-specific extensions provided by `cpu_opt` and `gpu_opt` [xla/tools/BUILD:88-90]().

**Sources:** [xla/tools/BUILD:83-96]()

## run_hlo_module and multihost_hlo_runner

While `hlo-opt` focuses on transformations, the HLO runner tools focus on execution. The `multihost_hlo_runner` (and its main binary `hlo_runner_main`) is the modern standard for executing HLO modules, particularly for SPMD (Single Program, Multiple Data) workloads.

### FunctionalHloRunner
The core logic resides in the `FunctionalHloRunner` namespace. It leverages the **PjRT** (Portable Runtime) API to manage device memory and execution [xla/tools/multihost_hlo_runner/functional_hlo_runner.cc:62-65]().

### Key Execution Modes
*   **Input Generation**: Supports various `ModuleArgumentMode` types:
    *   `kUseRandomInputs`: Generates random data for parameters [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:147-147]().
    *   `kUninitialized`: Uses raw device buffers without initialization to save host memory [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:157-157]().
    *   `kUseDeviceIdAsInput`: Useful for debugging collective operations [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:145-145]().
*   **Compilation Modes**: Controlled via `HloPassesMode`:
    *   `kStandardCompile`: Full pipeline including HLO passes and backend code generation [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:124-125]().
    *   `kRunXLABackendOnly`: Skips hardware-independent optimizations; used for testing post-optimization HLO dumps [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:119-120]().

### Multihost Execution Flow
For distributed workloads, the runner uses a `KeyValueStoreInterface` to coordinate between multiple hosts [xla/tools/multihost_hlo_runner/functional_hlo_runner.cc:59-59](). It utilizes `distributed::Client` to synchronize execution across nodes [xla/tools/multihost_hlo_runner/BUILD:50-52]().

### Code Entity Relationship: Execution
The following diagram illustrates how `hlo_runner_main` utilizes the PjRT client and the FunctionalHloRunner to execute modules.

Title: Multihost HLO Runner Execution Architecture
```mermaid
graph TD
    subgraph CLI_Space ["Command Line Space"]
        Main["hlo_runner_main.cc"]
    end

    subgraph Logic_Space ["Logic Space"]
        FHR["FunctionalHloRunner"]
        ClientCreator["create_client.cc"]
    end

    subgraph PjRT_Space ["Runtime Space"]
        PjClient["PjRtClient"]
        PjExec["PjRtExecutable"]
    end

    Main -->|"Calls"| FHR
    Main -->|"Calls"| ClientCreator
    ClientCreator -->|"Returns"| PjClient
    FHR -->|"Compiles via"| PjClient
    PjClient -->|"Produces"| PjExec
    FHR -->|"Executes"| PjExec
```
**Sources:** [xla/tools/multihost_hlo_runner/functional_hlo_runner.h:105-180](), [xla/tools/multihost_hlo_runner/functional_hlo_runner.cc:99-151](), [xla/tools/multihost_hlo_runner/BUILD:37-86]()

## hlo_diff: Comparing HLO Graphs

`hlo_diff` is a sophisticated tool for structural comparison of two HLO modules. Unlike a simple text diff, it understands the graph topology and semantics of HLO instructions.

### HloGumgraph
The tool constructs an `HloGumgraph`, which represents the HLO module as a graph where nodes are `HloInstructionNode` objects [xla/hlo/tools/hlo_diff/graph/hlo_gumgraph.cc:121-122](). This graph handles inlining of called computations (like fusions or conditionals) to provide a unified view for matching [xla/hlo/tools/hlo_diff/graph/hlo_gumgraph.cc:152-161]().

### Matching Algorithms
`hlo_diff` employs several matchers to find correspondences between the "left" and "right" graphs:
1.  **Bottom-Up Matcher**: Uses **Dice Similarity** on subgraphs to match nodes based on their operands and local neighborhood [xla/hlo/tools/hlo_diff/matchers/bottom_up_matcher.cc:74-116]().
2.  **Top-Down Matcher**: Propagates matches from roots down to leaves.
3.  **Instruction Fingerprinting**: Generates fingerprints for instructions to identify identical operations regardless of their names [xla/hlo/tools/hlo_diff/graph/hlo_gumgraph.cc:141-145]().

### Visualization
The tool can generate HTML reports using the `HloGumgraphHtmlRenderer` [xla/hlo/tools/hlo_diff/render/hlo_gumgraph_html_renderer.cc:15-15](). These reports highlight:
*   **Unchanged instructions** (Green)
*   **Changed instructions** (Yellow)
*   **Deleted/Inserted instructions** (Red)

**Sources:** [xla/hlo/tools/hlo_diff/graph/hlo_gumgraph.cc:128-173](), [xla/hlo/tools/hlo_diff/matchers/bottom_up_matcher.cc:165-189](), [xla/hlo/tools/hlo_diff/render/hlo_gumgraph_html_renderer.cc:229-240]()

## xla_compile: AOT Compilation

The `xla_compile` tool (and `xla_compile_lib`) provides a mechanism for Ahead-of-Time (AOT) compilation of HLO modules into executables.

### Deviceless Compilation
A key feature is the ability to compile for a target hardware without having that hardware physically attached to the host. This is achieved by providing a `GpuTargetConfig` or `CpuTargetConfig` [xla/tools/xla_compile_lib.cc:111-114]().

### Implementation Details
*   **CPU AOT**: Uses `CpuCompiler::Export` to produce a `CompiledModule` [xla/tools/xla_compile_lib.cc:94-95]().
*   **GPU AOT**: Utilizes `AotCompilationOptions` and `GpuTopology` to simulate the target environment [xla/tools/xla_compile_lib.cc:140-151](). It can load `GpuTargetConfigProto` from specification files (e.g., `h100_sxm.txtpb`) [xla/tools/xla_gpu_compile_lib_test.cc:120-130]().

### Code Entity Relationship: AOT Compilation
The following diagram maps the high-level compilation request to the specific backend compiler classes.

Title: xla_compile Backend Dispatch
```mermaid
graph LR
    subgraph API ["Entry Point"]
        XCL["xla_compile_lib.cc"]
    end

    subgraph Backend_CPU ["CPU Backend"]
        CC["cpu::CpuCompiler"]
        CM["CompiledModule"]
    end

    subgraph Backend_GPU ["GPU Backend"]
        GC["Compiler::GetForPlatform"]
        GT["GpuTopology"]
        ACO["AotCompilationOptions"]
    end

    XCL -->|"If CPU"| CC
    CC -->|"Exports"| CM
    XCL -->|"If GPU"| GC
    XCL -->|"Uses"| GT
    XCL -->|"Configures"| ACO
```
**Sources:** [xla/tools/xla_compile_lib.cc:85-97](), [xla/tools/xla_compile_lib.cc:110-160](), [xla/tools/xla_gpu_compile_lib_test.cc:122-138]()

## Summary Table of Developer Tools

| Tool | Primary Binary | Key Classes / Files | Use Case |
| :--- | :--- | :--- | :--- |
| **HLO Opt** | `hlo-opt` | `opt_main.cc` | Testing optimization passes. |
| **HLO Runner** | `hlo_runner_main` | `FunctionalHloRunner` | Executing HLO modules, SPMD debugging. |
| **HLO Diff** | `hlo_diff` | `HloGumgraph`, `BottomUpMatcher` | Structural comparison of HLO modules. |
| **XLA Compile** | `xla_compile` | `xla_compile_lib.cc` | AOT compilation and deviceless builds. |
| **Extractor** | `hlo-extractor` | `hlo_extractor.cc` | Extracting subgraphs from large HLO modules. |

**Sources:** [xla/tools/BUILD:70-96](), [xla/tools/multihost_hlo_runner/BUILD:88-116](), [xla/hlo/tools/hlo_diff/BUILD:100-115]()

---

# Page: Profiling Infrastructure

# Profiling Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/tsl/tsl/profiler/lib/BUILD](third_party/tsl/tsl/profiler/lib/BUILD)
- [third_party/tsl/tsl/profiler/lib/profiler_factory.cc](third_party/tsl/tsl/profiler/lib/profiler_factory.cc)
- [third_party/tsl/tsl/profiler/lib/profiler_lock.cc](third_party/tsl/tsl/profiler/lib/profiler_lock.cc)
- [third_party/tsl/tsl/profiler/lib/profiler_session.cc](third_party/tsl/tsl/profiler/lib/profiler_session.cc)
- [third_party/tsl/tsl/profiler/protobuf/BUILD](third_party/tsl/tsl/profiler/protobuf/BUILD)
- [third_party/tsl/tsl/profiler/protobuf/profiler_service.proto](third_party/tsl/tsl/profiler/protobuf/profiler_service.proto)
- [xla/backends/profiler/gpu/BUILD](xla/backends/profiler/gpu/BUILD)
- [xla/backends/profiler/gpu/cuda_test.cu.cc](xla/backends/profiler/gpu/cuda_test.cu.cc)
- [xla/backends/profiler/gpu/cupti_buffer_events.cc](xla/backends/profiler/gpu/cupti_buffer_events.cc)
- [xla/backends/profiler/gpu/cupti_buffer_events.h](xla/backends/profiler/gpu/cupti_buffer_events.h)
- [xla/backends/profiler/gpu/cupti_collector.cc](xla/backends/profiler/gpu/cupti_collector.cc)
- [xla/backends/profiler/gpu/cupti_collector.h](xla/backends/profiler/gpu/cupti_collector.h)
- [xla/backends/profiler/gpu/cupti_collector_test.cc](xla/backends/profiler/gpu/cupti_collector_test.cc)
- [xla/backends/profiler/gpu/cupti_error_manager.cc](xla/backends/profiler/gpu/cupti_error_manager.cc)
- [xla/backends/profiler/gpu/cupti_error_manager.h](xla/backends/profiler/gpu/cupti_error_manager.h)
- [xla/backends/profiler/gpu/cupti_interface.h](xla/backends/profiler/gpu/cupti_interface.h)
- [xla/backends/profiler/gpu/cupti_marker_data_parser.cc](xla/backends/profiler/gpu/cupti_marker_data_parser.cc)
- [xla/backends/profiler/gpu/cupti_marker_data_parser.h](xla/backends/profiler/gpu/cupti_marker_data_parser.h)
- [xla/backends/profiler/gpu/cupti_marker_data_parser_ext.cc](xla/backends/profiler/gpu/cupti_marker_data_parser_ext.cc)
- [xla/backends/profiler/gpu/cupti_nvtx_ext_payload.cc](xla/backends/profiler/gpu/cupti_nvtx_ext_payload.cc)
- [xla/backends/profiler/gpu/cupti_nvtx_ext_payload.h](xla/backends/profiler/gpu/cupti_nvtx_ext_payload.h)
- [xla/backends/profiler/gpu/cupti_pm_sampler_impl.cc](xla/backends/profiler/gpu/cupti_pm_sampler_impl.cc)
- [xla/backends/profiler/gpu/cupti_pm_sampler_impl.h](xla/backends/profiler/gpu/cupti_pm_sampler_impl.h)
- [xla/backends/profiler/gpu/cupti_pm_sampler_utils.cc](xla/backends/profiler/gpu/cupti_pm_sampler_utils.cc)
- [xla/backends/profiler/gpu/cupti_pm_sampler_utils.h](xla/backends/profiler/gpu/cupti_pm_sampler_utils.h)
- [xla/backends/profiler/gpu/cupti_tracer.cc](xla/backends/profiler/gpu/cupti_tracer.cc)
- [xla/backends/profiler/gpu/cupti_tracer.h](xla/backends/profiler/gpu/cupti_tracer.h)
- [xla/backends/profiler/gpu/cupti_tracer_options_utils.cc](xla/backends/profiler/gpu/cupti_tracer_options_utils.cc)
- [xla/backends/profiler/gpu/cupti_wrapper.cc](xla/backends/profiler/gpu/cupti_wrapper.cc)
- [xla/backends/profiler/gpu/cupti_wrapper.h](xla/backends/profiler/gpu/cupti_wrapper.h)
- [xla/backends/profiler/gpu/cupti_wrapper_stub.cc](xla/backends/profiler/gpu/cupti_wrapper_stub.cc)
- [xla/backends/profiler/gpu/device_tracer_cuda.cc](xla/backends/profiler/gpu/device_tracer_cuda.cc)
- [xla/backends/profiler/gpu/mock_cupti.h](xla/backends/profiler/gpu/mock_cupti.h)
- [xla/backends/profiler/gpu/profile_with_cuda_kernels_test.cc](xla/backends/profiler/gpu/profile_with_cuda_kernels_test.cc)
- [xla/backends/profiler/subprocess/BUILD](xla/backends/profiler/subprocess/BUILD)
- [xla/backends/profiler/subprocess/subprocess_main.cc](xla/backends/profiler/subprocess/subprocess_main.cc)
- [xla/backends/profiler/subprocess/subprocess_profiler.cc](xla/backends/profiler/subprocess/subprocess_profiler.cc)
- [xla/backends/profiler/subprocess/subprocess_profiler_test.cc](xla/backends/profiler/subprocess/subprocess_profiler_test.cc)
- [xla/backends/profiler/subprocess/subprocess_profiling_session.cc](xla/backends/profiler/subprocess/subprocess_profiling_session.cc)
- [xla/backends/profiler/subprocess/subprocess_profiling_session.h](xla/backends/profiler/subprocess/subprocess_profiling_session.h)
- [xla/backends/profiler/subprocess/subprocess_profiling_session_test.cc](xla/backends/profiler/subprocess/subprocess_profiling_session_test.cc)
- [xla/backends/profiler/subprocess/subprocess_registry.cc](xla/backends/profiler/subprocess/subprocess_registry.cc)
- [xla/backends/profiler/subprocess/subprocess_registry.h](xla/backends/profiler/subprocess/subprocess_registry.h)
- [xla/backends/profiler/subprocess/subprocess_registry_test.cc](xla/backends/profiler/subprocess/subprocess_registry_test.cc)
- [xla/tsl/profiler/utils/BUILD](xla/tsl/profiler/utils/BUILD)
- [xla/tsl/profiler/utils/group_events.cc](xla/tsl/profiler/utils/group_events.cc)
- [xla/tsl/profiler/utils/group_events.h](xla/tsl/profiler/utils/group_events.h)
- [xla/tsl/profiler/utils/group_events_test.cc](xla/tsl/profiler/utils/group_events_test.cc)
- [xla/tsl/profiler/utils/tf_xplane_visitor.h](xla/tsl/profiler/utils/tf_xplane_visitor.h)
- [xla/tsl/profiler/utils/timespan.h](xla/tsl/profiler/utils/timespan.h)
- [xla/tsl/profiler/utils/trace_utils.h](xla/tsl/profiler/utils/trace_utils.h)
- [xla/tsl/profiler/utils/xplane_builder.h](xla/tsl/profiler/utils/xplane_builder.h)
- [xla/tsl/profiler/utils/xplane_schema.cc](xla/tsl/profiler/utils/xplane_schema.cc)
- [xla/tsl/profiler/utils/xplane_schema.h](xla/tsl/profiler/utils/xplane_schema.h)
- [xla/tsl/profiler/utils/xplane_test_utils.cc](xla/tsl/profiler/utils/xplane_test_utils.cc)
- [xla/tsl/profiler/utils/xplane_test_utils.h](xla/tsl/profiler/utils/xplane_test_utils.h)
- [xla/tsl/profiler/utils/xplane_utils.cc](xla/tsl/profiler/utils/xplane_utils.cc)
- [xla/tsl/profiler/utils/xplane_utils.h](xla/tsl/profiler/utils/xplane_utils.h)
- [xla/tsl/profiler/utils/xplane_utils_test.cc](xla/tsl/profiler/utils/xplane_utils_test.cc)
- [xla/tsl/profiler/utils/xplane_visitor.h](xla/tsl/profiler/utils/xplane_visitor.h)
- [xla/tsl/profiler/utils/xplane_visitor_test.cc](xla/tsl/profiler/utils/xplane_visitor_test.cc)

</details>



XLA's profiling infrastructure provides a comprehensive framework for capturing, analyzing, and visualizing the performance of machine learning workloads across CPU and GPU backends. It leverages a unified data model called **XPlane** to represent traces and hardware metrics, integrating with platform-specific tools like NVIDIA's CUPTI and AMD's ROCm to provide deep visibility into device execution.

## XPlane Event Model

The core of XLA's profiling data representation is the `XPlane` protocol buffer model. This hierarchical structure allows the profiler to store events from different sources (host, device, runtime) in a standardized format that tools like TensorBoard's XProf can consume.

### Hierarchy and Components
*   **XSpace**: The top-level container representing a complete profiling session across multiple hosts or devices.
*   **XPlane**: Represents a specific execution context, such as a single GPU or a set of host CPU threads [xla/tsl/profiler/utils/xplane_schema.h:36-40]().
*   **XLine**: A horizontal timeline within a plane, often representing a specific stream, thread, or logical grouping of operations [xla/tsl/profiler/utils/xplane_schema.h:75-89]().
*   **XEvent**: A discrete duration-based event with an offset and duration, associated with metadata and statistics (stats) [xla/tsl/profiler/utils/xplane_utils.h:39-41]().

### Standardized Schema
XLA defines a rigorous schema for plane and line names to ensure interoperability:
*   **Planes**: `/host:CPU`, `/device:GPU:<id>`, `/host:CUPTI`, `/host:python-tracer` [xla/tsl/profiler/utils/xplane_schema.cc:30-52]().
*   **Lines**: `XLA Modules`, `XLA Ops`, `Launch Stats`, `Framework Ops` [xla/tsl/profiler/utils/xplane_schema.cc:56-68]().

### XPlane Logic Flow
The following diagram illustrates how raw execution data is transformed into the XPlane model.

**Data Flow to XPlane**
```mermaid
graph TD
    subgraph "Data Sources"
        CUPTI["CUPTI Activity API"]
        NVTX["NVTX Markers"]
        TM["TraceMe (Host)"]
    end

    subgraph "Collection Layer"
        CC["CuptiTraceCollector"]
        CT["CuptiTracer"]
    end

    subgraph "XPlane Infrastructure"
        XB["XPlaneBuilder"]
        XP["XPlane (Proto)"]
        XV["XPlaneVisitor"]
    end

    CUPTI --> CT
    NVTX --> CT
    CT --> CC
    TM --> XB
    CC --> XB
    XB --> XP
    XP --> XV
    XV --> "XProf Analysis"
```
Sources: [xla/backends/profiler/gpu/cupti_tracer.cc:71-89](), [xla/backends/profiler/gpu/cupti_collector.cc:160-193](), [xla/tsl/profiler/utils/xplane_builder.h:1-20]()

## GPU Profiling (CUPTI-based)

The GPU profiling infrastructure primarily targets NVIDIA GPUs using the CUDA Profiling Tools Interface (CUPTI). It captures kernel execution times, memory copies (H2D, D2H, D2D), and driver/runtime API calls.

### Key Classes
*   **`CuptiTracer`**: Manages the low-level CUPTI callbacks and activity buffer collection. It enables specific activity kinds such as `CUPTI_ACTIVITY_KIND_CONCURRENT_KERNEL` and `CUPTI_ACTIVITY_KIND_MEMCPY` [xla/backends/profiler/gpu/cupti_tracer.cc:91-103](), [xla/backends/profiler/gpu/device_tracer_cuda.cc:90-101]().
*   **`CuptiTraceCollector`**: Consumes raw CUPTI activity records and converts them into `XEvent` objects. It handles the correlation between host-side kernel launches and device-side execution [xla/backends/profiler/gpu/cupti_collector.cc:191-210]().
*   **`GpuTracer`**: Implements the `ProfilerInterface` to provide a high-level `Start`/`Stop`/`CollectData` API for the profiling system [xla/backends/profiler/gpu/device_tracer_cuda.cc:50-81]().

### Performance Metrics and Occupancy
The profiler calculates GPU occupancy by querying device properties and kernel attributes using `cudaOccMaxActiveBlocksPerMultiprocessor`. This data is attached to `XEvent` metadata as stats like `occupancy_pct` [xla/backends/profiler/gpu/cupti_collector.cc:162-189]().

### Code Entity Map: GPU Profiler
| System Name | Code Entity | File Path |
| :--- | :--- | :--- |
| Tracer Implementation | `xla::profiler::GpuTracer` | [xla/backends/profiler/gpu/device_tracer_cuda.cc:50]() |
| CUPTI Wrapper | `xla::profiler::CuptiInterface` | [xla/backends/profiler/gpu/cupti_interface.h:89]() |
| Activity Collector | `xla::profiler::PerDeviceCollector` | [xla/backends/profiler/gpu/cupti_collector.cc:160]() |
| Error Manager | `xla::profiler::CuptiErrorManager` | [xla/backends/profiler/gpu/cupti_error_manager.h:173]() |

Sources: [xla/backends/profiler/gpu/device_tracer_cuda.cc](), [xla/backends/profiler/gpu/cupti_collector.cc](), [xla/backends/profiler/gpu/cupti_interface.h]()

## Profiling Sessions and Subprocesses

XLA supports profiling sessions that can span across process boundaries, which is critical for distributed training workloads.

### `ProfilerSession`
The `ProfilerSession` class is the primary entry point for developers to profile a block of code. It manages the lifecycle of various backends (CPU, GPU, TPU) and ensures only one session is active at a time using a `ProfilerLock` [third_party/tsl/tsl/profiler/lib/profiler_session.h:179-202](), [third_party/tsl/tsl/profiler/lib/profiler_lock.h:148-165]().

### Subprocess Profiling
For multi-process workloads (e.g., using `multiprocessing` in Python), XLA uses a `SubprocessProfilingSession`. This mechanism:
1.  Registers subprocesses via a `SubprocessRegistry` [xla/backends/profiler/subprocess/subprocess_registry.h:1-10]().
2.  Collects `XSpace` data from child processes.
3.  Merges the child `XSpace` into the parent `XSpace` using `MergeSubprocessXSpace`, ensuring PIDs are correctly mapped to differentiate between processes [xla/tsl/profiler/utils/xplane_utils.h:91-93]().

**Subprocess Session Architecture**
```mermaid
graph LR
    subgraph "Parent Process"
        PS["ProfilerSession"]
        SR["SubprocessRegistry"]
        M["MergeSubprocessXSpace"]
    end

    subgraph "Child Process A"
        CA["GpuTracer (Child)"]
        SA["XSpace (A)"]
    end

    subgraph "Child Process B"
        CB["GpuTracer (Child)"]
        SB["XSpace (B)"]
    end

    SR -- "Tracks" --> CA
    SR -- "Tracks" --> CB
    SA -- "RPC/Pipe" --> M
    SB -- "RPC/Pipe" --> M
    M --> PS
```
Sources: [xla/tsl/profiler/utils/xplane_utils.cc:91-93](), [xla/backends/profiler/subprocess/subprocess_registry.cc:1-20]()

## Integration with XProf

The data collected in `XSpace` is designed for consumption by **XProf** (TensorBoard Profiler). Key integration points include:

### Event Grouping
The `group_events.cc` utility processes raw traces to identify logical "Steps." It uses `ContextType` and `CorrelationId` to link host-side activity (like an HLO module execution) to the corresponding device kernels [xla/tsl/profiler/utils/group_events.cc:61-82]().

### Memory Analysis
Memory allocation and deallocation events are captured via `kMemoryAllocation` and `kMemoryDeallocation` host event types [xla/tsl/profiler/utils/xplane_schema.h:116-117](). These are associated with stats like `bytes_reserved` and `bytes_allocated` to build memory usage profiles over time.

### Metadata Enrichment
The profiler attaches XLA-specific metadata, such as HLO instruction names and fusion information, to the `XPlane`. This allows XProf to map a 10ms GPU kernel back to the specific line of source code or HLO instruction that generated it [xla/tsl/profiler/utils/xplane_schema.cc:62-66]().

Sources: [xla/tsl/profiler/utils/group_events.cc:53-101](), [xla/tsl/profiler/utils/xplane_schema.cc:104-158](), [xla/tsl/profiler/utils/xplane_utils.cc:109-143]()

---

# Page: Custom Calls and FFI

# Custom Calls and FFI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/backends/gpu/BUILD](xla/backends/gpu/BUILD)
- [xla/backends/gpu/codegen/cudnn.cc](xla/backends/gpu/codegen/cudnn.cc)
- [xla/backends/gpu/ffi.h](xla/backends/gpu/ffi.h)
- [xla/backends/gpu/runtime/cudnn_thunk.cc](xla/backends/gpu/runtime/cudnn_thunk.cc)
- [xla/backends/gpu/runtime/cudnn_thunk.h](xla/backends/gpu/runtime/cudnn_thunk.h)
- [xla/backends/gpu/runtime/cudnn_thunk_test.cc](xla/backends/gpu/runtime/cudnn_thunk_test.cc)
- [xla/backends/gpu/runtime/custom_call_thunk.cc](xla/backends/gpu/runtime/custom_call_thunk.cc)
- [xla/backends/gpu/runtime/custom_call_thunk.h](xla/backends/gpu/runtime/custom_call_thunk.h)
- [xla/backends/gpu/runtime/custom_call_thunk_test.cc](xla/backends/gpu/runtime/custom_call_thunk_test.cc)
- [xla/backends/gpu/runtime/custom_kernel_thunk.cc](xla/backends/gpu/runtime/custom_kernel_thunk.cc)
- [xla/backends/gpu/runtime/custom_kernel_thunk.h](xla/backends/gpu/runtime/custom_kernel_thunk.h)
- [xla/backends/gpu/runtime/custom_kernel_thunk_test.cc](xla/backends/gpu/runtime/custom_kernel_thunk_test.cc)
- [xla/backends/gpu/runtime/kernel_thunk.cc](xla/backends/gpu/runtime/kernel_thunk.cc)
- [xla/backends/gpu/runtime/kernel_thunk.h](xla/backends/gpu/runtime/kernel_thunk.h)
- [xla/backends/gpu/runtime/kernel_thunk_test.cc](xla/backends/gpu/runtime/kernel_thunk_test.cc)
- [xla/codegen/emitters/kernel_arguments.cc](xla/codegen/emitters/kernel_arguments.cc)
- [xla/codegen/emitters/kernel_arguments.h](xla/codegen/emitters/kernel_arguments.h)
- [xla/codegen/emitters/kernel_arguments_test.cc](xla/codegen/emitters/kernel_arguments_test.cc)
- [xla/ffi/BUILD](xla/ffi/BUILD)
- [xla/ffi/api/api.h](xla/ffi/api/api.h)
- [xla/ffi/api/c_api.h](xla/ffi/api/c_api.h)
- [xla/ffi/api/c_api_internal.h](xla/ffi/api/c_api_internal.h)
- [xla/ffi/api/ffi.h](xla/ffi/api/ffi.h)
- [xla/ffi/api/ffi_test.cc](xla/ffi/api/ffi_test.cc)
- [xla/ffi/execution_state.cc](xla/ffi/execution_state.cc)
- [xla/ffi/execution_state.h](xla/ffi/execution_state.h)
- [xla/ffi/execution_state_test.cc](xla/ffi/execution_state_test.cc)
- [xla/ffi/ffi.h](xla/ffi/ffi.h)
- [xla/ffi/ffi_api.cc](xla/ffi/ffi_api.cc)
- [xla/ffi/ffi_api.h](xla/ffi/ffi_api.h)
- [xla/ffi/ffi_internal_api.cc](xla/ffi/ffi_internal_api.cc)
- [xla/ffi/ffi_registry.cc](xla/ffi/ffi_registry.cc)
- [xla/ffi/ffi_registry.h](xla/ffi/ffi_registry.h)
- [xla/ffi/ffi_structs.h](xla/ffi/ffi_structs.h)
- [xla/ffi/ffi_test.cc](xla/ffi/ffi_test.cc)
- [xla/ffi/type_registry.cc](xla/ffi/type_registry.cc)
- [xla/ffi/type_registry.h](xla/ffi/type_registry.h)
- [xla/ffi/type_registry_test.cc](xla/ffi/type_registry_test.cc)
- [xla/pjrt/host_callback.cc](xla/pjrt/host_callback.cc)
- [xla/pjrt/host_callback.h](xla/pjrt/host_callback.h)
- [xla/pjrt/host_callback_test.cc](xla/pjrt/host_callback_test.cc)
- [xla/pjrt/pjrt_client.cc](xla/pjrt/pjrt_client.cc)
- [xla/pjrt/pjrt_client_test.cc](xla/pjrt/pjrt_client_test.cc)
- [xla/service/gpu/custom_call_test.cc](xla/service/gpu/custom_call_test.cc)

</details>



XLA (Accelerated Linear Algebra) provides a Foreign Function Interface (FFI) to allow the execution of custom operations that are not natively supported by the XLA compiler or its standard library of HLO operations. The XLA FFI provides a stable C API/ABI for cross-language interoperability and a type-safe C++ layer for defining handlers that can be invoked during execution on various backends (CPU, GPU).

## Architecture and C API

The foundation of the XLA FFI is a stable C API defined in `xla/ffi/api/c_api.h`. This ensures that custom call handlers can be compiled separately from the main XLA binary, potentially using different toolchains or XLA versions, and still remain compatible.

### Core C API Structures
The interface relies on several key C structures to pass data between XLA and the foreign function:

| Structure | Purpose |
| :--- | :--- |
| `XLA_FFI_Api` | A table of function pointers providing access to FFI functionality (error creation, attribute decoding, etc.) [xla/ffi/api/c_api.h:1021-1050](). |
| `XLA_FFI_CallFrame` | Encapsulates the arguments (buffers/tokens) and results for a single invocation [xla/ffi/api/c_api.h:351-356](). |
| `XLA_FFI_Handler_Bundle` | A collection of function pointers for different execution stages: `instantiate`, `prepare`, `initialize`, and `execute` [xla/ffi/api/c_api.h:444-451](). |
| `XLA_FFI_Error` | An opaque handle to an error object containing a status code and message [xla/ffi/api/c_api.h:207-210](). |

### Execution Stages
The FFI supports a multi-stage lifecycle for custom calls, allowing for expensive setup to be performed once:
1.  **Instantiate**: Called once per HLO instruction to create long-lived state (e.g., loading a library).
2.  **Execute**: Called every time the HLO instruction is executed.

Sources: [xla/ffi/api/c_api.h:174-181](), [xla/ffi/api/api.h:181-193](), [xla/ffi/ffi_api.cc:74-153]()

## Type-Safe C++ Bindings

While the underlying layer is C, XLA provides a header-only C++ library to define handlers with type safety. This library handles the decoding of `XLA_FFI_CallFrame` into standard C++ types.

### Handler Definition
Handlers are defined using the `XLA_FFI_DEFINE_HANDLER` macro. The `Ffi::Bind()` syntax allows mapping HLO arguments and attributes to C++ function parameters.

```cpp
// Example: A handler that takes a buffer and an attribute
static absl::Status MyHandler(AnyBuffer input, int32_t scalar_attr) {
  // Implementation...
  return absl::OkStatus();
}

XLA_FFI_DEFINE_HANDLER(kMyHandler, MyHandler, 
                       Ffi::Bind().Arg<AnyBuffer>().Attr<int32_t>("attr_name"));
```

### Argument and Attribute Decoding
The FFI supports decoding various types:
*   **Buffers**: Represented as `AnyBuffer` or specialized `Buffer<DataType>`.
*   **Attributes**: Decoded from HLO opaque strings or dictionaries into C++ scalars, strings, or even complex structs using `XLA_FFI_REGISTER_STRUCT_ATTR_DECODING` [xla/ffi/api/ffi.h:1020-1040]().
*   **State**: Handlers can receive pointer-to-state created during the `instantiate` phase [xla/ffi/execution_state.h:32-45]().

### Data Flow: HLO to C++ Handler
The following diagram illustrates how an HLO Custom Call is dispatched through the FFI layers:

**FFI Dispatch Pipeline**
```mermaid
graph TD
    subgraph "HLO Space"
        HLO["HloInstruction (kCustomCall)"]
    end

    subgraph "XLA Runtime (Thunk)"
        TH["CustomCallThunk::ExecuteOnStream"]
        CFB["CallFrameBuilder"]
    end

    subgraph "FFI C API Layer"
        CAPI["XLA_FFI_Api (C Table)"]
        FRAME["XLA_FFI_CallFrame"]
    end

    subgraph "User Code Space"
        CPP["C++ Handler Function"]
        BIND["Ffi::Bind() / Decoding Templates"]
    end

    HLO -->|Target Name| TH
    TH -->|Populate| CFB
    CFB -->|Build| FRAME
    TH -->|Invoke| CAPI
    CAPI -->|Call Bundle.execute| BIND
    BIND -->|Unpack Frame| CPP
```
Sources: [xla/ffi/api/api.h:42-61](), [xla/ffi/api/ffi.h:52-106](), [xla/backends/gpu/runtime/custom_call_thunk.cc:72-128](), [xla/ffi/ffi_api.cc:341-380]()

## GPU Custom Call Thunks

On the GPU backend, custom calls are implemented via the `CustomCallThunk`.

### Thunk Implementation
The `CustomCallThunk` manages the interaction between the StreamExecutor and the FFI handler. 
*   **Creation**: During HLO lowering, `CustomCallThunk::Create` resolves the target name to a registered `XLA_FFI_Handler_Bundle` using `ffi::FindHandler` [xla/backends/gpu/runtime/custom_call_thunk.cc:150-166]().
*   **Execution**: In `ExecuteOnStream`, the thunk updates a `CallFrame` with the actual device addresses of the buffers and then calls the handler's execute function [xla/backends/gpu/runtime/custom_call_thunk.cc:200-240]().

### Registration
Handlers must be registered with a platform name (e.g., "CUDA", "ROCM") to be discoverable by the compiler.
*   **Static Registration**: Using `XLA_FFI_REGISTER_HANDLER` at global scope [xla/ffi/ffi_registry.h:45-55]().
*   **Registry**: The `FfiRegistry` maintains a mapping from `(target_name, platform_name)` to the handler bundle [xla/ffi/ffi_registry.cc:24-40]().

**Code Entity Relationship: GPU Custom Call**
```mermaid
classDiagram
    class CustomCallThunk {
        -std::string target_name_
        -XLA_FFI_Handler_Bundle bundle_
        -ffi::CallFrame call_frame_
        +ExecuteOnStream(ExecuteParams) absl::Status
    }
    class FfiRegistry {
        <<Singleton>>
        -absl::flat_hash_map handlers_
        +Register(target, platform, bundle)
        +FindHandler(target, platform)
    }
    class CallFrameBuilder {
        +AddBufferArg(DeviceAddressBase, DataType, Span)
        +Build() CallFrame
    }
    class XLA_FFI_Api {
        +Error_Create
        +Handler_Register
    }

    CustomCallThunk --> FfiRegistry : "FindHandler() at creation"
    CustomCallThunk --> CallFrameBuilder : "Builds prototype"
    CustomCallThunk ..> XLA_FFI_Api : "Calls through C API table"
```
Sources: [xla/backends/gpu/runtime/custom_call_thunk.h:45-70](), [xla/ffi/ffi_registry.h:25-40](), [xla/ffi/call_frame.h:45-80](), [xla/ffi/api/c_api.h:1021-1050]()

## Execution Context and State

The FFI provides mechanisms to pass auxiliary information and maintain state.

### ExecutionContext
The `ExecutionContext` allows the caller to pass user-defined data (e.g., profiling information or backend-specific handles) to the FFI handler. It uses a type-erased map to store objects [xla/ffi/execution_context.h:35-50]().

### ExecutionState
`ExecutionState` is used to store data across multiple executions of the same HLO instruction. 
1.  The `instantiate` callback creates the state and returns it as a pointer.
2.  XLA manages the lifecycle of this pointer.
3.  Subsequent `execute` calls receive this pointer back [xla/ffi/execution_state.h:60-85]().

Sources: [xla/ffi/execution_context.cc:25-45](), [xla/ffi/execution_state.cc:20-50]()

## Handling Errors
Errors in the FFI are managed via `XLA_FFI_Error`. The C++ bindings automatically convert `absl::Status` returned by handlers into `XLA_FFI_Error*` for the C API layer, and vice versa when XLA receives an error from a foreign function [xla/ffi/ffi_api.cc:98-153]().

| Action | C API Function | C++ Equivalent |
| :--- | :--- | :--- |
| Create Error | `XLA_FFI_Error_Create` | `absl::Status` |
| Get Message | `XLA_FFI_Error_GetMessage` | `status.message()` |
| Destroy Error | `XLA_FFI_Error_Destroy` | (Automatic) |

Sources: [xla/ffi/api/c_api.h:1025-1030](), [xla/ffi/ffi_api.cc:146-174]()

---

# Page: Host Offloading

# Host Offloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/core/host_offloading/BUILD](xla/core/host_offloading/BUILD)
- [xla/core/host_offloading/annotate_host_compute_offload.cc](xla/core/host_offloading/annotate_host_compute_offload.cc)
- [xla/core/host_offloading/annotate_host_compute_offload.h](xla/core/host_offloading/annotate_host_compute_offload.h)
- [xla/core/host_offloading/annotate_host_compute_offload_test.cc](xla/core/host_offloading/annotate_host_compute_offload_test.cc)
- [xla/core/host_offloading/hlo_host_device_type_call_wrapper.cc](xla/core/host_offloading/hlo_host_device_type_call_wrapper.cc)
- [xla/core/host_offloading/hlo_host_device_type_call_wrapper.h](xla/core/host_offloading/hlo_host_device_type_call_wrapper.h)
- [xla/core/host_offloading/host_compute_asyncifier.cc](xla/core/host_offloading/host_compute_asyncifier.cc)
- [xla/core/host_offloading/host_compute_asyncifier.h](xla/core/host_offloading/host_compute_asyncifier.h)
- [xla/core/host_offloading/host_offloading_executable.h](xla/core/host_offloading/host_offloading_executable.h)
- [xla/core/host_offloading/host_offloading_executable.proto](xla/core/host_offloading/host_offloading_executable.proto)
- [xla/core/host_offloading/host_offloading_executable_test.cc](xla/core/host_offloading/host_offloading_executable_test.cc)
- [xla/core/host_offloading/host_offloading_layout_analysis.cc](xla/core/host_offloading/host_offloading_layout_analysis.cc)
- [xla/core/host_offloading/host_offloading_layout_analysis.h](xla/core/host_offloading/host_offloading_layout_analysis.h)
- [xla/core/host_offloading/host_offloading_layout_analysis_test.cc](xla/core/host_offloading/host_offloading_layout_analysis_test.cc)
- [xla/core/host_offloading/host_offloading_nanort_executable.cc](xla/core/host_offloading/host_offloading_nanort_executable.cc)
- [xla/core/host_offloading/host_offloading_nanort_executable.h](xla/core/host_offloading/host_offloading_nanort_executable.h)
- [xla/core/host_offloading/host_offloading_pjrt_executable.cc](xla/core/host_offloading/host_offloading_pjrt_executable.cc)
- [xla/core/host_offloading/host_offloading_pjrt_executable.h](xla/core/host_offloading/host_offloading_pjrt_executable.h)
- [xla/core/host_offloading/host_offloading_transforms.cc](xla/core/host_offloading/host_offloading_transforms.cc)
- [xla/core/host_offloading/host_offloading_transforms.h](xla/core/host_offloading/host_offloading_transforms.h)
- [xla/core/host_offloading/host_offloading_transforms_test.cc](xla/core/host_offloading/host_offloading_transforms_test.cc)
- [xla/hlo/ir/hlo_module_metadata.cc](xla/hlo/ir/hlo_module_metadata.cc)
- [xla/hlo/transforms/BUILD](xla/hlo/transforms/BUILD)
- [xla/hlo/transforms/bfloat16_propagation.cc](xla/hlo/transforms/bfloat16_propagation.cc)
- [xla/hlo/transforms/bfloat16_propagation.h](xla/hlo/transforms/bfloat16_propagation.h)
- [xla/hlo/transforms/bfloat16_propagation_test.cc](xla/hlo/transforms/bfloat16_propagation_test.cc)
- [xla/hlo/transforms/call_splitter.cc](xla/hlo/transforms/call_splitter.cc)
- [xla/hlo/transforms/call_splitter.h](xla/hlo/transforms/call_splitter.h)
- [xla/hlo/transforms/call_splitter_test.cc](xla/hlo/transforms/call_splitter_test.cc)
- [xla/hlo/transforms/hlo_module_stitcher.cc](xla/hlo/transforms/hlo_module_stitcher.cc)
- [xla/hlo/transforms/hlo_module_stitcher.h](xla/hlo/transforms/hlo_module_stitcher.h)
- [xla/hlo/transforms/hlo_module_stitcher_test.cc](xla/hlo/transforms/hlo_module_stitcher_test.cc)
- [xla/hlo/transforms/host_offloader.cc](xla/hlo/transforms/host_offloader.cc)
- [xla/hlo/transforms/host_offloader.h](xla/hlo/transforms/host_offloader.h)
- [xla/hlo/transforms/host_offloader_test.cc](xla/hlo/transforms/host_offloader_test.cc)
- [xla/hlo/transforms/memory_space_propagation.cc](xla/hlo/transforms/memory_space_propagation.cc)
- [xla/hlo/transforms/memory_space_propagation.h](xla/hlo/transforms/memory_space_propagation.h)
- [xla/hlo/transforms/memory_space_propagation_test.cc](xla/hlo/transforms/memory_space_propagation_test.cc)
- [xla/hlo/transforms/offloaded_instruction_wrapper.cc](xla/hlo/transforms/offloaded_instruction_wrapper.cc)
- [xla/hlo/transforms/offloaded_instruction_wrapper.h](xla/hlo/transforms/offloaded_instruction_wrapper.h)
- [xla/service/cpu/ir_emitter_test.cc](xla/service/cpu/ir_emitter_test.cc)
- [xla/service/float_support.cc](xla/service/float_support.cc)
- [xla/service/multi_module_driver.cc](xla/service/multi_module_driver.cc)
- [xla/service/multi_module_driver_test.cc](xla/service/multi_module_driver_test.cc)

</details>



Host offloading in XLA allows the compiler to delegate parts of a computation—typically memory-intensive or sparse operations—to the host CPU while the primary computation runs on an accelerator (e.g., GPU or TPU). This mechanism involves HLO transformations to identify and isolate offloadable subgraphs, specialized runtime executables to manage host-side execution, and layout analysis to ensure data compatibility between the host and device.

## Overview and Transformation Pipeline

The host offloading process begins with HLO-to-HLO transformations that identify instructions marked for offloading. These instructions are partitioned into separate computations and replaced with asynchronous call mechanisms.

### Key Components

*   **HostOffloader**: A pass that identifies "MoveToHost" and "MoveToDevice" annotations and optimizes the data paths between them. It specifically handles patterns like `DynamicUpdateSlice` (DUS) on host memory and `DynamicSlice` (DS) for retrieval `[xla/hlo/transforms/host_offloader.cc:16-17]()`.
*   **HostComputeAsyncifier**: Converts synchronous host calls into asynchronous `AsyncStart` and `AsyncDone` pairs using the `kHostThread` execution thread `[xla/core/host_offloading/host_compute_asyncifier.cc:111-115]()`.
*   **HloModuleStitcher**: A utility that replaces `_xla_multi_module_call` custom calls with actual HLO `call` instructions by "stitching" pre-optimized sub-modules into a main module `[xla/hlo/transforms/hlo_module_stitcher.cc:70-71]()`.

### Code Entity Space: Transformation Flow

The following diagram illustrates how HLO instructions are transformed from high-level annotations to asynchronous host operations.

**Host Offloading Transformation Sequence**
```mermaid
graph TD
    subgraph "HLO Analysis & Partitioning"
        A["HloModule (Annotated)"] --> B["HostOffloader"]
        B --> C["CallSplitter"]
        C --> D["OffloadedInstructionWrapper"]
    end

    subgraph "Async Legalization"
        D --> E["HostComputeAsyncifier"]
        E --> F["AsyncStart/AsyncDone (kHostThread)"]
    end

    subgraph "Stitching & Optimization"
        F --> G["HloModuleStitcher"]
        G --> H["Final HloModule"]
    end

    style B stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```
Sources: `[xla/hlo/transforms/host_offloader.cc]()`, `[xla/core/host_offloading/host_compute_asyncifier.cc]()`, `[xla/hlo/transforms/hlo_module_stitcher.cc]()`, `[xla/hlo/transforms/call_splitter.cc]()`.

## Runtime Executables

XLA provides specialized `PjRtExecutable` wrappers to handle the execution of offloaded code on the CPU. These wrappers manage the lifecycle of host-side buffers and the interaction with CPU-specific runtimes.

### HostOffloadingNanoRtExecutable
This implementation uses `NanoRT`, a lightweight CPU runtime for XLA. It is designed for low-latency execution of offloaded kernels.
*   **Intra-op Parallelism**: Uses a dedicated thread pool `host-offloading-intra-op` for CPU execution `[xla/core/host_offloading/host_offloading_nanort_executable.cc:95-100]()`.
*   **Loading**: Can be initialized from a `HostOffloadingExecutableProto` containing either raw HLO or an `AotCompilationResult` `[xla/core/host_offloading/host_offloading_nanort_executable.cc:142-150]()`.

### HostOffloadingPjRtExecutable
A wrapper around a standard `PjRtLoadedExecutable` (usually the CPU backend).
*   **Destination-Passing Style**: Rewrites the HLO module to destination-passing style (DPS) before compilation to allow the host to write directly into pre-allocated memory `[xla/core/host_offloading/host_offloading_pjrt_executable.cc:170-172]()`.
*   **Aliasing Verification**: Ensures that result buffers correctly alias with input parameters when required by the `HloInputOutputAliasConfig` `[xla/core/host_offloading/host_offloading_pjrt_executable.cc:84-87]()`.

### Execution Interface
Both implementations inherit from the `HostOffloadingExecutable` base class and implement the `Execute` method:
`[xla/core/host_offloading/host_offloading_executable.h:60-65]()`
```cpp
virtual tsl::AsyncValueRef<ExecuteEvent> Execute(
    absl::Span<const ShapeTree<HostOffloadingBuffer>> parameters,
    ShapeTree<HostOffloadingBuffer>& result,
    const ExecuteOptions& options) = 0;
```

Sources: `[xla/core/host_offloading/host_offloading_nanort_executable.cc]()`, `[xla/core/host_offloading/host_offloading_pjrt_executable.cc]()`, `[xla/core/host_offloading/host_offloading_executable.h]()`.

## Layout Analysis and Data Flow

Data transferred between the accelerator and the host must have compatible layouts. The `HostOffloadingLayoutAnalysis` pass determines if layout conversions are necessary.

### Layout Compatibility
The system checks if the host-side computation expects a different layout than what the accelerator provides. If a mismatch is detected, `NeedsLayoutConversion` returns true, signaling that the runtime must perform a copy or transpose `[xla/core/host_offloading/host_offloading_layout_analysis.cc:23-25]()`.

### Memory Space Management
The `HostOffloader` uses `Layout::kHostMemorySpace` to tag buffers that should reside in host-accessible memory `[xla/hlo/transforms/host_offloader.cc:69-77]()`.

**Runtime Data Flow**
```mermaid
graph LR
    subgraph "Accelerator Device"
        DevBuf["Device Buffer"]
    end

    subgraph "Host Offloading Runtime"
        Exec["HostOffloadingExecutable"]
        HBuffer["HostOffloadingBuffer"]
    end

    subgraph "CPU Backend"
        NanoRT["NanoRtExecutable"]
        PjRtCPU["PjRtLoadedExecutable (CPU)"]
    end

    DevBuf -- "Async Copy" --> HBuffer
    HBuffer -- "Pointer Wrap" --> Exec
    Exec --> NanoRT
    Exec --> PjRtCPU
```
Sources: `[xla/core/host_offloading/host_offloading_layout_analysis.cc]()`, `[xla/core/host_offloading/host_offloading_buffer.h]()`, `[xla/core/host_offloading/host_offloading_nanort_executable.cc]()`.

## Key Implementation Details

| Component | File Path | Role |
| :--- | :--- | :--- |
| `HostOffloader` | `xla/hlo/transforms/host_offloader.cc` | Main HLO pass for identifying offload boundaries. |
| `CallSplitter` | `xla/hlo/transforms/call_splitter.cc` | Splits an HLO computation into two based on a boundary predicate. |
| `HostOffloadingBuffer` | `xla/core/host_offloading/host_offloading_buffer.h` | Lightweight wrapper for host memory pointers used during offload. |
| `HostComputeAsyncifier` | `xla/core/host_offloading/host_compute_asyncifier.cc` | Wraps offloaded calls in `async-start`/`async-done`. |
| `HloModuleStitcher` | `xla/hlo/transforms/hlo_module_stitcher.cc` | Merges external optimized HLO modules into the main graph. |

### Instruction Filtering
The `HostOffloader` applies strict rules on what can exist between a "MoveToHost" and a "MoveToDevice" operation. For example, it allows bitcasts and certain reshapes but forbids complex compute kernels that would defeat the purpose of the offload `[xla/hlo/transforms/host_offloader.cc:130-164]()`.

Sources: `[xla/hlo/transforms/host_offloader.cc]()`, `[xla/hlo/transforms/call_splitter.cc]()`, `[xla/core/host_offloading/host_compute_asyncifier.cc]()`.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_toc.yaml](docs/_toc.yaml)
- [docs/developer_environment.md](docs/developer_environment.md)
- [docs/error_codes.md](docs/error_codes.md)
- [docs/errors/error_0100.md](docs/errors/error_0100.md)
- [docs/errors/error_0101.md](docs/errors/error_0101.md)
- [docs/errors/error_0102.md](docs/errors/error_0102.md)
- [docs/errors/error_0200.md](docs/errors/error_0200.md)
- [docs/errors/error_1000.md](docs/errors/error_1000.md)
- [docs/errors/error_1001.md](docs/errors/error_1001.md)
- [docs/errors/error_1200.md](docs/errors/error_1200.md)
- [docs/errors/error_2001.md](docs/errors/error_2001.md)
- [docs/errors/error_2002.md](docs/errors/error_2002.md)
- [docs/errors/error_2003.md](docs/errors/error_2003.md)
- [docs/errors/error_3000.md](docs/errors/error_3000.md)
- [docs/errors/error_3001.md](docs/errors/error_3001.md)
- [docs/flags_guidance.md](docs/flags_guidance.md)
- [docs/images/oom_debugging_example_memory_viewer.png](docs/images/oom_debugging_example_memory_viewer.png)
- [docs/lhs_cost_model.md](docs/lhs_cost_model.md)
- [docs/oom_debugging.md](docs/oom_debugging.md)
- [xla/BUILD](xla/BUILD)
- [xla/backends/gpu/BUILD](xla/backends/gpu/BUILD)
- [xla/backends/gpu/codegen/BUILD](xla/backends/gpu/codegen/BUILD)
- [xla/backends/gpu/codegen/cudnn_test.cc](xla/backends/gpu/codegen/cudnn_test.cc)
- [xla/backends/gpu/codegen/custom.cc](xla/backends/gpu/codegen/custom.cc)
- [xla/backends/gpu/codegen/dynamic_slice_fusion_test.cc](xla/backends/gpu/codegen/dynamic_slice_fusion_test.cc)
- [xla/backends/gpu/codegen/fusion_emitter.cc](xla/backends/gpu/codegen/fusion_emitter.cc)
- [xla/backends/gpu/codegen/fusion_emitter.h](xla/backends/gpu/codegen/fusion_emitter.h)
- [xla/backends/gpu/codegen/triton/BUILD](xla/backends/gpu/codegen/triton/BUILD)
- [xla/backends/gpu/codegen/triton/collective_emitter.cc](xla/backends/gpu/codegen/triton/collective_emitter.cc)
- [xla/backends/gpu/codegen/triton/collective_emitter.h](xla/backends/gpu/codegen/triton/collective_emitter.h)
- [xla/backends/gpu/codegen/triton/collective_emitter_test.cc](xla/backends/gpu/codegen/triton/collective_emitter_test.cc)
- [xla/backends/gpu/codegen/triton/fusion.cc](xla/backends/gpu/codegen/triton/fusion.cc)
- [xla/backends/gpu/codegen/triton/fusion.h](xla/backends/gpu/codegen/triton/fusion.h)
- [xla/backends/gpu/codegen/triton/fusion_test.cc](xla/backends/gpu/codegen/triton/fusion_test.cc)
- [xla/backends/gpu/codegen/triton/support.cc](xla/backends/gpu/codegen/triton/support.cc)
- [xla/backends/gpu/codegen/triton/support_legacy.cc](xla/backends/gpu/codegen/triton/support_legacy.cc)
- [xla/backends/gpu/codegen/triton/support_legacy_test.cc](xla/backends/gpu/codegen/triton/support_legacy_test.cc)
- [xla/backends/gpu/codegen/triton/support_test.cc](xla/backends/gpu/codegen/triton/support_test.cc)
- [xla/backends/gpu/codegen/triton/test_utils.cc](xla/backends/gpu/codegen/triton/test_utils.cc)
- [xla/backends/gpu/codegen/triton/test_utils.h](xla/backends/gpu/codegen/triton/test_utils.h)
- [xla/backends/gpu/codegen/triton/triton_gemm_fusion_test.cc](xla/backends/gpu/codegen/triton/triton_gemm_fusion_test.cc)
- [xla/backends/gpu/codegen/triton/xtile_compiler.cc](xla/backends/gpu/codegen/triton/xtile_compiler.cc)
- [xla/backends/gpu/codegen/triton/xtile_compiler.h](xla/backends/gpu/codegen/triton/xtile_compiler.h)
- [xla/backends/gpu/ffi.h](xla/backends/gpu/ffi.h)
- [xla/backends/gpu/runtime/BUILD](xla/backends/gpu/runtime/BUILD)
- [xla/backends/gpu/runtime/custom_call_thunk.cc](xla/backends/gpu/runtime/custom_call_thunk.cc)
- [xla/backends/gpu/runtime/custom_call_thunk.h](xla/backends/gpu/runtime/custom_call_thunk.h)
- [xla/backends/gpu/runtime/custom_call_thunk_test.cc](xla/backends/gpu/runtime/custom_call_thunk_test.cc)
- [xla/backends/gpu/runtime/thunk.cc](xla/backends/gpu/runtime/thunk.cc)
- [xla/backends/gpu/runtime/thunk.h](xla/backends/gpu/runtime/thunk.h)
- [xla/backends/gpu/runtime/thunk.proto](xla/backends/gpu/runtime/thunk.proto)
- [xla/backends/gpu/runtime/thunk_kind.proto](xla/backends/gpu/runtime/thunk_kind.proto)
- [xla/backends/gpu/runtime/thunk_proto_deserialization.cc](xla/backends/gpu/runtime/thunk_proto_deserialization.cc)
- [xla/backends/gpu/runtime/thunk_proto_deserialization.h](xla/backends/gpu/runtime/thunk_proto_deserialization.h)
- [xla/backends/gpu/runtime/thunk_proto_deserialization_test.cc](xla/backends/gpu/runtime/thunk_proto_deserialization_test.cc)
- [xla/debug_options_flags.cc](xla/debug_options_flags.cc)
- [xla/debug_options_flags.h](xla/debug_options_flags.h)
- [xla/debug_options_flags_test.cc](xla/debug_options_flags_test.cc)
- [xla/debug_options_parsers.cc](xla/debug_options_parsers.cc)
- [xla/debug_options_parsers.h](xla/debug_options_parsers.h)
- [xla/debug_options_parsers_test.cc](xla/debug_options_parsers_test.cc)
- [xla/ffi/BUILD](xla/ffi/BUILD)
- [xla/ffi/api/api.h](xla/ffi/api/api.h)
- [xla/ffi/api/c_api.h](xla/ffi/api/c_api.h)
- [xla/ffi/api/c_api_internal.h](xla/ffi/api/c_api_internal.h)
- [xla/ffi/api/ffi.h](xla/ffi/api/ffi.h)
- [xla/ffi/api/ffi_test.cc](xla/ffi/api/ffi_test.cc)
- [xla/ffi/execution_state.cc](xla/ffi/execution_state.cc)
- [xla/ffi/execution_state.h](xla/ffi/execution_state.h)
- [xla/ffi/execution_state_test.cc](xla/ffi/execution_state_test.cc)
- [xla/ffi/ffi.h](xla/ffi/ffi.h)
- [xla/ffi/ffi_api.cc](xla/ffi/ffi_api.cc)
- [xla/ffi/ffi_api.h](xla/ffi/ffi_api.h)
- [xla/ffi/ffi_internal_api.cc](xla/ffi/ffi_internal_api.cc)
- [xla/ffi/ffi_registry.cc](xla/ffi/ffi_registry.cc)
- [xla/ffi/ffi_registry.h](xla/ffi/ffi_registry.h)
- [xla/ffi/ffi_structs.h](xla/ffi/ffi_structs.h)
- [xla/ffi/ffi_test.cc](xla/ffi/ffi_test.cc)
- [xla/ffi/type_registry.cc](xla/ffi/type_registry.cc)
- [xla/ffi/type_registry.h](xla/ffi/type_registry.h)
- [xla/ffi/type_registry_test.cc](xla/ffi/type_registry_test.cc)
- [xla/hlo/ir/BUILD](xla/hlo/ir/BUILD)
- [xla/hlo/ir/hlo_computation.cc](xla/hlo/ir/hlo_computation.cc)
- [xla/hlo/ir/hlo_computation.h](xla/hlo/ir/hlo_computation.h)
- [xla/hlo/ir/hlo_instruction.cc](xla/hlo/ir/hlo_instruction.cc)
- [xla/hlo/ir/hlo_instruction.h](xla/hlo/ir/hlo_instruction.h)
- [xla/hlo/ir/hlo_instruction_test.cc](xla/hlo/ir/hlo_instruction_test.cc)
- [xla/hlo/ir/hlo_instructions.cc](xla/hlo/ir/hlo_instructions.cc)
- [xla/hlo/ir/hlo_instructions.h](xla/hlo/ir/hlo_instructions.h)
- [xla/hlo/ir/hlo_module.cc](xla/hlo/ir/hlo_module.cc)
- [xla/hlo/ir/hlo_module.h](xla/hlo/ir/hlo_module.h)
- [xla/hlo/ir/hlo_module_metadata.h](xla/hlo/ir/hlo_module_metadata.h)
- [xla/hlo/ir/hlo_module_test.cc](xla/hlo/ir/hlo_module_test.cc)
- [xla/hlo/ir/hlo_schedule.cc](xla/hlo/ir/hlo_schedule.cc)
- [xla/hlo/ir/hlo_schedule.h](xla/hlo/ir/hlo_schedule.h)
- [xla/hlo/ir/hlo_sharding.cc](xla/hlo/ir/hlo_sharding.cc)
- [xla/hlo/ir/hlo_sharding.h](xla/hlo/ir/hlo_sharding.h)
- [xla/hlo/ir/mesh_and_axis.cc](xla/hlo/ir/mesh_and_axis.cc)
- [xla/hlo/ir/mesh_and_axis.h](xla/hlo/ir/mesh_and_axis.h)
- [xla/hlo/ir/mesh_and_axis_test.cc](xla/hlo/ir/mesh_and_axis_test.cc)
- [xla/hlo/ir/named_sharding.cc](xla/hlo/ir/named_sharding.cc)
- [xla/hlo/ir/named_sharding.h](xla/hlo/ir/named_sharding.h)
- [xla/hlo/ir/named_sharding_test.cc](xla/hlo/ir/named_sharding_test.cc)
- [xla/hlo/ir/replica_group.cc](xla/hlo/ir/replica_group.cc)
- [xla/hlo/ir/replica_group.h](xla/hlo/ir/replica_group.h)
- [xla/hlo/ir/replica_group_test.cc](xla/hlo/ir/replica_group_test.cc)
- [xla/hlo/ir/stack_frames.cc](xla/hlo/ir/stack_frames.cc)
- [xla/hlo/ir/stack_frames.h](xla/hlo/ir/stack_frames.h)
- [xla/hlo/ir/stack_frames_test.cc](xla/hlo/ir/stack_frames_test.cc)
- [xla/hlo/parser/hlo_parser.cc](xla/hlo/parser/hlo_parser.cc)
- [xla/hlo/parser/hlo_parser_test.cc](xla/hlo/parser/hlo_parser_test.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.cc](xla/hlo/transforms/simplifiers/flatten_call_graph.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.h](xla/hlo/transforms/simplifiers/flatten_call_graph.h)
- [xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc](xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc)
- [xla/hlo/utils/hlo_sharding_util.cc](xla/hlo/utils/hlo_sharding_util.cc)
- [xla/hlo/utils/hlo_sharding_util.h](xla/hlo/utils/hlo_sharding_util.h)
- [xla/hlo/utils/hlo_sharding_util_test.cc](xla/hlo/utils/hlo_sharding_util_test.cc)
- [xla/pjrt/BUILD](xla/pjrt/BUILD)
- [xla/pjrt/abstract_tracked_device_buffer.cc](xla/pjrt/abstract_tracked_device_buffer.cc)
- [xla/pjrt/abstract_tracked_device_buffer.h](xla/pjrt/abstract_tracked_device_buffer.h)
- [xla/pjrt/common_pjrt_client.cc](xla/pjrt/common_pjrt_client.cc)
- [xla/pjrt/common_pjrt_client.h](xla/pjrt/common_pjrt_client.h)
- [xla/pjrt/cpu/BUILD](xla/pjrt/cpu/BUILD)
- [xla/pjrt/cpu/cpu_client.cc](xla/pjrt/cpu/cpu_client.cc)
- [xla/pjrt/cpu/cpu_client.h](xla/pjrt/cpu/cpu_client.h)
- [xla/pjrt/cpu/cpu_client_test.cc](xla/pjrt/cpu/cpu_client_test.cc)
- [xla/pjrt/cpu/raw_buffer.cc](xla/pjrt/cpu/raw_buffer.cc)
- [xla/pjrt/cpu/raw_buffer.h](xla/pjrt/cpu/raw_buffer.h)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.cc](xla/pjrt/cpu/tracked_cpu_device_buffer.cc)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.h](xla/pjrt/cpu/tracked_cpu_device_buffer.h)
- [xla/pjrt/gpu/BUILD](xla/pjrt/gpu/BUILD)
- [xla/pjrt/gpu/se_gpu_pjrt_client.cc](xla/pjrt/gpu/se_gpu_pjrt_client.cc)
- [xla/pjrt/gpu/se_gpu_pjrt_client.h](xla/pjrt/gpu/se_gpu_pjrt_client.h)
- [xla/pjrt/gpu/se_gpu_pjrt_client_test.cc](xla/pjrt/gpu/se_gpu_pjrt_client_test.cc)
- [xla/pjrt/host_callback.cc](xla/pjrt/host_callback.cc)
- [xla/pjrt/host_callback.h](xla/pjrt/host_callback.h)
- [xla/pjrt/host_callback_test.cc](xla/pjrt/host_callback_test.cc)
- [xla/pjrt/infer_dispatch_info.cc](xla/pjrt/infer_dispatch_info.cc)
- [xla/pjrt/infer_dispatch_info.h](xla/pjrt/infer_dispatch_info.h)
- [xla/pjrt/pjrt_client.cc](xla/pjrt/pjrt_client.cc)
- [xla/pjrt/pjrt_client_test.cc](xla/pjrt/pjrt_client_test.cc)
- [xla/pjrt/pjrt_stream_executor_client.cc](xla/pjrt/pjrt_stream_executor_client.cc)
- [xla/pjrt/pjrt_stream_executor_client.h](xla/pjrt/pjrt_stream_executor_client.h)
- [xla/pjrt/plugin/xla_cpu/cpu_client_options.h](xla/pjrt/plugin/xla_cpu/cpu_client_options.h)
- [xla/pjrt/plugin/xla_cpu/cpu_memory.h](xla/pjrt/plugin/xla_cpu/cpu_memory.h)
- [xla/pjrt/raw_buffer.cc](xla/pjrt/raw_buffer.cc)
- [xla/pjrt/raw_buffer.h](xla/pjrt/raw_buffer.h)
- [xla/pjrt/se_raw_buffer.cc](xla/pjrt/se_raw_buffer.cc)
- [xla/pjrt/se_raw_buffer.h](xla/pjrt/se_raw_buffer.h)
- [xla/pjrt/tracked_device_buffer.cc](xla/pjrt/tracked_device_buffer.cc)
- [xla/pjrt/tracked_device_buffer.h](xla/pjrt/tracked_device_buffer.h)
- [xla/python/custom_call_batch_partitioner.cc](xla/python/custom_call_batch_partitioner.cc)
- [xla/python/ifrt/BUILD](xla/python/ifrt/BUILD)
- [xla/python/ifrt/attribute_map.cc](xla/python/ifrt/attribute_map.cc)
- [xla/python/ifrt/attribute_map.h](xla/python/ifrt/attribute_map.h)
- [xla/python/ifrt/attribute_map_test.cc](xla/python/ifrt/attribute_map_test.cc)
- [xla/python/ifrt/memory.cc](xla/python/ifrt/memory.cc)
- [xla/python/ifrt/memory.h](xla/python/ifrt/memory.h)
- [xla/python/ifrt/serdes.cc](xla/python/ifrt/serdes.cc)
- [xla/python/ifrt/test_util.cc](xla/python/ifrt/test_util.cc)
- [xla/python/ifrt/test_util.h](xla/python/ifrt/test_util.h)
- [xla/python/ifrt/user_context.cc](xla/python/ifrt/user_context.cc)
- [xla/python/ifrt/user_context.h](xla/python/ifrt/user_context.h)
- [xla/python/ifrt/user_context_registry.cc](xla/python/ifrt/user_context_registry.cc)
- [xla/python/ifrt/user_context_registry.h](xla/python/ifrt/user_context_registry.h)
- [xla/python/ifrt/user_context_registry_test.cc](xla/python/ifrt/user_context_registry_test.cc)
- [xla/python/ifrt/user_context_status_util.cc](xla/python/ifrt/user_context_status_util.cc)
- [xla/python/ifrt/user_context_status_util.h](xla/python/ifrt/user_context_status_util.h)
- [xla/python/ifrt/user_context_status_util_test.cc](xla/python/ifrt/user_context_status_util_test.cc)
- [xla/python/ifrt/user_context_test.cc](xla/python/ifrt/user_context_test.cc)
- [xla/python/ifrt/user_context_test_util.h](xla/python/ifrt/user_context_test_util.h)
- [xla/python/ifrt_proxy/contrib/pathways/BUILD](xla/python/ifrt_proxy/contrib/pathways/BUILD)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator.proto](xla/python/ifrt_proxy/contrib/pathways/status_annotator.proto)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.cc](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.cc)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.h](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.h)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util_test.cc](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util_test.cc)
- [xla/python/pjrt_ifrt/pjrt_attribute_map_util.cc](xla/python/pjrt_ifrt/pjrt_attribute_map_util.cc)
- [xla/python/pjrt_ifrt/pjrt_attribute_map_util_test.cc](xla/python/pjrt_ifrt/pjrt_attribute_map_util_test.cc)
- [xla/python/pjrt_ifrt/pjrt_memory.cc](xla/python/pjrt_ifrt/pjrt_memory.cc)
- [xla/service/executable.h](xla/service/executable.h)
- [xla/service/gpu/BUILD](xla/service/gpu/BUILD)
- [xla/service/gpu/amdgpu_compiler.cc](xla/service/gpu/amdgpu_compiler.cc)
- [xla/service/gpu/amdgpu_compiler.h](xla/service/gpu/amdgpu_compiler.h)
- [xla/service/gpu/custom_call_test.cc](xla/service/gpu/custom_call_test.cc)
- [xla/service/gpu/determinism_test.cc](xla/service/gpu/determinism_test.cc)
- [xla/service/gpu/dot_algorithm_support_test.cc](xla/service/gpu/dot_algorithm_support_test.cc)
- [xla/service/gpu/gpu_compiler.cc](xla/service/gpu/gpu_compiler.cc)
- [xla/service/gpu/gpu_compiler.h](xla/service/gpu/gpu_compiler.h)
- [xla/service/gpu/gpu_compiler_test.cc](xla/service/gpu/gpu_compiler_test.cc)
- [xla/service/gpu/gpu_executable.cc](xla/service/gpu/gpu_executable.cc)
- [xla/service/gpu/gpu_executable.h](xla/service/gpu/gpu_executable.h)
- [xla/service/gpu/gpu_executable.proto](xla/service/gpu/gpu_executable.proto)
- [xla/service/gpu/gpu_executable_test.cc](xla/service/gpu/gpu_executable_test.cc)
- [xla/service/gpu/nvptx_compiler.cc](xla/service/gpu/nvptx_compiler.cc)
- [xla/service/gpu/nvptx_compiler.h](xla/service/gpu/nvptx_compiler.h)
- [xla/service/hlo.proto](xla/service/hlo.proto)
- [xla/service/hlo_instruction_test.cc](xla/service/hlo_instruction_test.cc)
- [xla/service/hlo_module_test.cc](xla/service/hlo_module_test.cc)
- [xla/service/hlo_sharding_test.cc](xla/service/hlo_sharding_test.cc)
- [xla/service/hlo_verifier.cc](xla/service/hlo_verifier.cc)
- [xla/service/hlo_verifier.h](xla/service/hlo_verifier.h)
- [xla/service/hlo_verifier_test.cc](xla/service/hlo_verifier_test.cc)
- [xla/service/sharding_propagation.cc](xla/service/sharding_propagation.cc)
- [xla/service/spmd/BUILD](xla/service/spmd/BUILD)
- [xla/service/spmd/convolution_handler.cc](xla/service/spmd/convolution_handler.cc)
- [xla/service/spmd/convolution_handler.h](xla/service/spmd/convolution_handler.h)
- [xla/service/spmd/custom_call_handler.cc](xla/service/spmd/custom_call_handler.cc)
- [xla/service/spmd/custom_call_handler.h](xla/service/spmd/custom_call_handler.h)
- [xla/service/spmd/dot_handler.cc](xla/service/spmd/dot_handler.cc)
- [xla/service/spmd/dot_handler.h](xla/service/spmd/dot_handler.h)
- [xla/service/spmd/dot_handler_test.cc](xla/service/spmd/dot_handler_test.cc)
- [xla/service/spmd/fft_handler.cc](xla/service/spmd/fft_handler.cc)
- [xla/service/spmd/gather_scatter_handler.cc](xla/service/spmd/gather_scatter_handler.cc)
- [xla/service/spmd/sharding_format_picker.cc](xla/service/spmd/sharding_format_picker.cc)
- [xla/service/spmd/sharding_format_picker.h](xla/service/spmd/sharding_format_picker.h)
- [xla/service/spmd/spmd_partitioner.cc](xla/service/spmd/spmd_partitioner.cc)
- [xla/service/spmd/spmd_partitioner.h](xla/service/spmd/spmd_partitioner.h)
- [xla/service/spmd/spmd_partitioner_test.cc](xla/service/spmd/spmd_partitioner_test.cc)
- [xla/service/spmd/spmd_partitioner_util.cc](xla/service/spmd/spmd_partitioner_util.cc)
- [xla/service/spmd/spmd_partitioner_util.h](xla/service/spmd/spmd_partitioner_util.h)
- [xla/service/spmd/spmd_partitioner_util_internal.h](xla/service/spmd/spmd_partitioner_util_internal.h)
- [xla/service/spmd/spmd_partitioner_util_test.cc](xla/service/spmd/spmd_partitioner_util_test.cc)
- [xla/service/spmd/stateful_rng_spmd_partitioner.h](xla/service/spmd/stateful_rng_spmd_partitioner.h)
- [xla/xla.proto](xla/xla.proto)

</details>



This page provides definitions and technical details for core concepts, jargon, and abbreviations used throughout the XLA (Accelerated Linear Algebra) codebase. It serves as a reference for onboarding engineers to bridge the gap between high-level machine learning concepts and their specific implementations in XLA.

## Core Compilation & IR

### HLO (High-Level Optimizer)
The primary intermediate representation (IR) used by XLA. It represents a computation as a graph of instructions.
*   **HloModule**: The top-level container for an XLA computation, containing one or more `HloComputation`s [xla/hlo/ir/hlo_module.h:120-130]().
*   **HloComputation**: A collection of instructions that represent a functional block (e.g., the entry computation or a fusion) [xla/hlo/ir/hlo_computation.h:50-60]().
*   **HloInstruction**: A single operation in the HLO graph, such as `Dot`, `Convolution`, or `Add` [xla/hlo/ir/hlo_instruction.h:100-110]().

### Sharding
The specification of how a tensor's data is distributed across multiple devices.
*   **HloSharding**: The class representing sharding metadata [xla/hlo/ir/hlo_sharding.h:150-160]().
*   **SPMD (Single Program Multiple Data)**: A technique where the same program runs on all devices, but operates on different subsets of data based on the sharding spec [xla/service/spmd/spmd_partitioner.cc:16-30]().

### Buffer Assignment
The process of determining where in memory each HLO value will reside and for how long.
*   **BufferAssignment**: The result of the analysis that maps `HloValue`s to `BufferAllocation::Slice`s [xla/service/buffer_assignment.h:300-310]().

---

## GPU Backend Concepts

### Thunk
A runtime object that encapsulates a single unit of work to be executed on a GPU (or CPU). Thunks are emitted during compilation and executed by the runtime.
*   **Thunk**: The base class for all executable units in the GPU/CPU backends [xla/backends/gpu/runtime/thunk.h:110-120]().
*   **KernelThunk**: Wraps a GPU kernel launch [xla/backends/gpu/runtime/kernel_thunk.h:30-40]().
*   **SequentialThunk**: A container for a sequence of thunks executed in order [xla/backends/gpu/runtime/sequential_thunk.h:25-35]().

### Triton Code Generation
An alternative code generation path for GPU fusions using the Triton compiler.
*   **TritonFusionAnalysis**: Analyzes HLO fusions to determine if they can be lowered to Triton [xla/backends/gpu/codegen/triton/support.h:40-50]().
*   **XTile**: A dialect used within the Triton pipeline to represent tiled operations [xla/backends/gpu/codegen/triton/xtile_compiler.cc:20-30]().

### Command Buffer
A mechanism to record a sequence of GPU operations (kernels, copies) and replay them efficiently, reducing host-side overhead.
*   **CommandBuffer**: The abstraction for recording and executing GPU commands [xla/stream_executor/command_buffer.h:50-60]().
*   **ThunkExecutor**: Responsible for executing a set of thunks, potentially using command buffers for optimization [xla/backends/gpu/runtime/thunk_executor.h:40-50]().

### System Architecture: HLO to Execution
The following diagram illustrates the flow from HLO instructions to hardware execution via Thunks and StreamExecutor.

**Diagram: HLO to Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        HLO["HLO Instructions"]
        COMP["Compilation"]
        EXEC["Execution"]
    end

    subgraph "Code Entity Space"
        HloModule["HloModule"] --> GpuCompiler["GpuCompiler::Compile"]
        GpuCompiler --> ThunkEmitter["ThunkEmitter"]
        ThunkEmitter --> ThunkSequence["std::vector<std::unique_ptr<Thunk>>"]
        
        ThunkSequence --> ThunkExecutor["ThunkExecutor::Execute"]
        ThunkExecutor --> Stream["se::Stream"]
        Stream --> GPU["Hardware Device"]
    end

    HLO -.-> HloModule
    COMP -.-> GpuCompiler
    EXEC -.-> ThunkExecutor
```
Sources: [xla/service/gpu/gpu_compiler.cc:16-100](), [xla/backends/gpu/runtime/thunk.h:110-120](), [xla/backends/gpu/runtime/thunk_executor.h:40-50]()

---

## Runtime Systems (PjRT & IFRT)

### PjRT (Portable Runtime)
The standard interface for frameworks (like JAX or PyTorch) to interact with XLA backends.
*   **PjRtClient**: The main entry point for managing devices, buffers, and executing programs [xla/pjrt/pjrt_client.h:100-110]().
*   **PjRtBuffer**: Represents a tensor living on a device [xla/pjrt/pjrt_client.h:400-410]().
*   **PjRtExecutable**: A compiled program ready for execution [xla/pjrt/pjrt_executable.h:50-60]().

### IFRT (Interim Framework Runtime)
A higher-level, multi-device runtime abstraction built on top of PjRT.
*   **IfrtClient**: Manages multi-device programs and sharded arrays [xla/python/ifrt/client.h:30-40]().

### StreamExecutor
XLA's hardware abstraction layer that provides a unified API for different accelerators (CUDA, ROCm, SYCL).
*   **StreamExecutor**: The interface for managing a specific device [xla/stream_executor/stream_executor.h:100-110]().
*   **Stream**: Represents a queue of operations on a device [xla/stream_executor/stream.h:100-110]().

### System Architecture: PjRT and Hardware Abstraction
This diagram shows how the `PjRtClient` interacts with `StreamExecutor` to manage device-specific operations.

**Diagram: PjRT to StreamExecutor Mapping**
```mermaid
graph LR
    subgraph "PjRT Layer"
        PjRtClient["PjRtStreamExecutorClient"]
        PjRtBuffer["PjRtBuffer"]
        PjRtExec["PjRtExecutable"]
    end

    subgraph "StreamExecutor Layer"
        Executor["se::StreamExecutor"]
        DeviceMem["se::DeviceMemoryBase"]
        SE_Stream["se::Stream"]
    end

    PjRtClient --> Executor
    PjRtBuffer --> DeviceMem
    PjRtExec --> SE_Stream
```
Sources: [xla/pjrt/pjrt_stream_executor_client.h:65-80](), [xla/stream_executor/stream_executor.h:100-110](), [xla/pjrt/se_raw_buffer.cc:20-30]()

---

## Distributed & SPMD Concepts

### SPMD Partitioner
A set of HLO passes that transform a program with sharding metadata into a partitioned program that runs across multiple devices.
*   **SpmdPartitioner**: The primary pass implementing the transformation [xla/service/spmd/spmd_partitioner.cc:16-50]().
*   **Sharding Propagation**: The process of inferring shardings for instructions that don't have them [xla/hlo/utils/hlo_sharding_util.cc:50-60]().

### Collective Operations
Operations that involve communication between multiple devices.
*   **AllReduce**: Sums (or otherwise reduces) tensors across devices [xla/xla.proto:69-70]().
*   **AllGather**: Concatenates tensors from all devices onto each device [xla/xla.proto:70-71]().
*   **CollectivePermute**: Sends data between devices in a user-defined pattern [xla/xla.proto:74-75]().

---

## Developer Tooling Jargon

### HloRunner
A testing utility that allows compiling and running HLO modules on a specific backend.
*   **HloRunner**: Used in C++ unit tests to verify HLO correctness [xla/tests/hlo_runner.h:30-40]().

### Autotuning
The process of trying multiple compilation strategies (e.g., different tile sizes for a GPU kernel) and selecting the fastest one.
*   **Autotuner**: Manages the collection and persistence of autotuning results [xla/backends/gpu/autotuner/autotuner.h:30-40]().
*   **GpuAutotuneLevel**: A debug flag that controls the aggressiveness of autotuning [xla/debug_options_flags.cc:181-182]().

### DebugOptions
A collection of flags that control compiler behavior, optimization levels, and logging.
*   **DebugOptions**: Defined in protobuf and accessible throughout the compiler [xla/xla.proto:64-100]().
*   **xla_gpu_cuda_data_dir**: Flag specifying the path to the CUDA SDK [xla/debug_options_flags.cc:185-186]().

---

## Abbreviations Summary Table

| Abbreviation | Full Name | Description |
| :--- | :--- | :--- |
| **AOT** | Ahead-Of-Time | Compilation performed before execution time. |
| **JIT** | Just-In-Time | Compilation performed at runtime, right before execution. |
| **HLO** | High-Level Optimizer | XLA's internal IR. |
| **SPMD** | Single Program Multiple Data | Parallelism where all devices run the same code. |
| **NCCL** | NVIDIA Collective Communications Library | Library used for GPU-to-GPU communication. |
| **PTX** | Parallel Thread Execution | NVIDIA's low-level virtual ISA for GPU kernels. |
| **IR** | Intermediate Representation | A data structure used by the compiler to represent code. |

Sources: [xla/xla.proto:1-100](), [xla/service/gpu/gpu_compiler.cc:1-100](), [xla/pjrt/pjrt_client.h:1-100]()