<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/xla · page 3 GPU Backend · fetched 2026-11-17 -->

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

