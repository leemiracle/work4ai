<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/xla · page 4 CPU Backend · fetched 2026-11-17 -->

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

