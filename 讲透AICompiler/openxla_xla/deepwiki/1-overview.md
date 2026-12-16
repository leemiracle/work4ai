<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/xla · page 1 Overview · fetched 2026-11-17 -->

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

