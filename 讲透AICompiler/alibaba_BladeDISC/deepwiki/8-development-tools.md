<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/BladeDISC · page 8 Development Tools · fetched 2026-11-17 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tao_compiler/mlir/disc/tests/disc-transform/data/matmul_nn_s_f16_gpu_schedule_1.mlir](tao_compiler/mlir/disc/tests/disc-transform/data/matmul_nn_s_f16_gpu_schedule_1.mlir)
- [tao_compiler/mlir/disc/tests/disc-transform/default_schedule_matmul.cc](tao_compiler/mlir/disc/tests/disc-transform/default_schedule_matmul.cc)
- [tao_compiler/mlir/disc/tools/disc-opt/disc-opt.cc](tao_compiler/mlir/disc/tools/disc-opt/disc-opt.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/BUILD](tao_compiler/mlir/disc/tools/disc-transform/BUILD)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtDialect.h](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtDialect.h)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.cc](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.h](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.h)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.td](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.td)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/tests/ops.mlir](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/tests/ops.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/GPUPipeline.cc](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/GPUPipeline.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/OptimizeShareMemory.cc](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/OptimizeShareMemory.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.h](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.h)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.td](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.td)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/apply-patterns-canonicalization.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/apply-patterns-canonicalization.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/conditional-generic.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/conditional-generic.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/disc-bufferize.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/disc-bufferize.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/vectorize-conditional-generic.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/vectorize-conditional-generic.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc](tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/utils.cc](tao_compiler/mlir/disc/tools/disc-transform/utils.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/utils.h](tao_compiler/mlir/disc/tools/disc-transform/utils.h)
- [tao_compiler/mlir/disc/transforms/disc_lower_gpu_ops_to_nvvm_ops.cc](tao_compiler/mlir/disc/transforms/disc_lower_gpu_ops_to_nvvm_ops.cc)
- [tao_compiler/mlir/disc/transforms/disc_shape_propagate.cc](tao_compiler/mlir/disc/transforms/disc_shape_propagate.cc)
- [tao_compiler/mlir/disc/transforms/disc_transform_schedule.cc](tao_compiler/mlir/disc/transforms/disc_transform_schedule.cc)
- [tao_compiler/mlir/disc/transforms/revise_kernel_outlining.cc](tao_compiler/mlir/disc/transforms/revise_kernel_outlining.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-shape-propagate.mlir](tao_compiler/mlir/disc/transforms/tests/disc-shape-propagate.mlir)

</details>



This document covers the development utilities and debugging tools provided by BladeDISC for compiler engineers and developers working on deep learning model optimization. These tools facilitate MLIR transformation development, debugging compilation pipelines, and performance analysis.

For information about the core compilation pipeline, see [Core Compiler (DISC)](#2). For details about testing infrastructure, see [Testing and Benchmarking](#7).

## DISC Optimization Tool (disc-opt)

The primary development tool in BladeDISC is `disc-opt`, an MLIR optimization utility that extends the standard `mlir-opt` tool with BladeDISC-specific dialects, passes, and transform operations.

### Tool Architecture

```mermaid
graph TB
    CLI["disc-opt CLI"] --> Registry["Dialect Registry"]
    Registry --> MLIR_Dialects["Standard MLIR Dialects"]
    Registry --> DISC_Dialects["BladeDISC Dialects"]
    Registry --> Transform_Dialects["Transform Dialects"]
    
    DISC_Dialects --> RAL["disc_ral::RalDialect"]
    DISC_Dialects --> Shape["disc_shape::DISCShapeDialect"] 
    DISC_Dialects --> LinalgExt["disc_linalg_ext::DISCLinalgExtDialect"]
    DISC_Dialects --> HloDisc["mhlo_disc::MhloDiscDialect"]
    
    Transform_Dialects --> IREE_Transform["IREE LinalgExt Transform"]
    Transform_Dialects --> DISC_Transform["DISC Transform Extensions"]
    
    CLI --> Passes["Pass Registration"]
    Passes --> DISC_Passes["registerAllDiscPasses()"]
    Passes --> Transform_Passes["registerAllDiscTransformPasses()"]
    Passes --> MHLO_Passes["registerAllMhloPasses()"]
```

**DISC-opt Tool Registration**

The main entry point registers all necessary dialects and passes:

Sources: [tao_compiler/mlir/disc/tools/disc-opt/disc-opt.cc:43-79]()

### Key Capabilities

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Transform Dialect Support** | Custom transform operations for optimization | `registerTransformDialectCommonExtension()` |
| **DISC-specific Passes** | Specialized optimization passes | `registerAllDiscPasses()` |
| **Multi-backend Support** | GPU/CPU optimization pipelines | Conditional pass registration |
| **Debug Integration** | Extensive debugging and profiling hooks | Built-in MLIR debugging facilities |

### Usage Patterns

```bash
# Basic optimization with DISC passes
disc-opt --disc-shape-propagate input.mlir

# Transform dialect interpretation
disc-opt --disc-transform-dialect-interpreter input.mlir

# Custom transform schedule application
disc-opt --disc-transform-dialect-interpreter=schedule.mlir input.mlir
```

Sources: [tao_compiler/mlir/disc/tools/disc-opt/disc-opt.cc:43-79]()

## Transform Dialect Infrastructure

BladeDISC provides an extensive transform dialect infrastructure for expressing optimization schedules and code generation strategies.

### Transform Operations Hierarchy

```mermaid
graph TB
    Transform_Base["TransformOpInterface"] --> DISC_Ops["DISC Transform Ops"]
    Transform_Base --> IREE_Ops["IREE Transform Ops"]
    
    DISC_Ops --> Bufferization["DISCBufferizeOp"]
    DISC_Ops --> Patterns["ApplyPatternsOp"] 
    DISC_Ops --> Fusion["LinalgFuseProducersOp"]
    DISC_Ops --> Vectorization["DecomposeVectorsOp"]
    DISC_Ops --> GPU_Ops["GPU Transform Ops"]
    
    GPU_Ops --> Mapping["DISCForallToGPUCTAsOp"]
    GPU_Ops --> Memory["DISCLowerGmemToSmemOp"]
    GPU_Ops --> Pipeline["GPU Pipeline Ops"]
    
    Bufferization --> Options["BufferizationOptions"]
    Options --> CPU_Config["CPU Configuration"]
    Options --> GPU_Config["GPU Configuration"]
```

**Transform Operation Registration**

The transform dialect extensions are registered through a centralized system:

Sources: [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc:68-73]()

### Core Transform Operations

| Operation | Purpose | Key Parameters |
|-----------|---------|----------------|
| `DISCBufferizeOp` | Tensor to memref conversion | `target_gpu` flag |
| `ApplyPatternsOp` | Pattern-based rewrites | `canonicalization` option |
| `LinalgFuseProducersOp` | Producer-consumer fusion | `producers` list |
| `DecomposeVectorsOp` | Vector operation decomposition | `vector_size` parameter |

### Transform Schedule Files

Transform schedules are defined in separate `.mlir` files using the transform dialect syntax:

```mlir
transform.sequence failures(propagate) {
^bb0(%arg0: !transform.any_op):
  %0 = transform.structured.match attributes {disc.transform.name = "matmul"} in %arg0
  %1 = transform.disc.bufferize %arg0 : (!transform.any_op) -> !transform.any_op
  transform.disc.apply_patterns %1 {canonicalization}
}
```

Sources: [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.td:31-62](), [tao_compiler/mlir/disc/tests/disc-transform/data/matmul_nn_s_f16_gpu_schedule_1.mlir:1-7]()

### Transform Interpreter

The transform dialect interpreter applies transformation schedules to MLIR modules:

```mermaid
graph LR
    Input["Input MLIR Module"] --> Interpreter["DiscTransformDialectInterpreterPass"]
    Schedule["Transform Schedule"] --> Interpreter
    Interpreter --> Validation["Transform Validation"]
    Validation --> Output["Transformed Module"]
    
    Interpreter --> FileMode["File-based Schedule"]
    Interpreter --> EmbeddedMode["Embedded Schedule"]
```

**Interpreter Implementation**

Sources: [tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc:125-167]()

## Development Utilities

BladeDISC provides several utility classes and functions to support development workflows.

### Transform Name Assignment

The `TransformNameAssigner` class provides unique naming for operations in transform schedules:

```mermaid
graph TB
    Ops["Operation List"] --> Assigner["TransformNameAssigner"]
    Assigner --> Counter["nameCounterMap_"]
    Assigner --> Names["nameMap_"]
    
    Counter --> UniqueNames["Unique Operation Names"]
    Names --> OpMapping["Operation → Name Mapping"]
    
    UniqueNames --> Transform["Transform Scheduling"]
    OpMapping --> Debugging["Debug Information"]
```

**Key Methods:**
- `nameNewOperation(Operation* op)` - Assigns unique names
- `getNameMap()` - Returns operation-to-name mapping

Sources: [tao_compiler/mlir/disc/tools/disc-transform/utils.h:32-49](), [tao_compiler/mlir/disc/tools/disc-transform/utils.cc:29-47]()

### Linalg Copy Operations

Utility for creating vectorizable copy operations:

```cpp
Operation* createLinalgCopyOp(OpBuilder& b, Location loc, 
                              Value from, Value to,
                              ArrayRef<NamedAttribute> attributes = {})
```

This function creates `linalg::GenericOp` versions of copies that can be further tiled, vectorized, or lowered to loops.

Sources: [tao_compiler/mlir/disc/tools/disc-transform/utils.cc:53-77]()

### Transform Module Parsing

For loading external transform schedules:

```cpp
LogicalResult parseTransformModuleFromFile(
    MLIRContext* context, 
    llvm::StringRef transformFileName,
    OwningOpRef<ModuleOp>& transformModule)
```

Sources: [tao_compiler/mlir/disc/tools/disc-transform/utils.cc:80-97]()

## Debugging and Profiling

### Debug Configuration

BladeDISC integrates with MLIR's debugging infrastructure and provides additional debugging capabilities:

```mermaid
graph TB
    Debug_Config["Debug Configuration"] --> LLVM_Debug["LLVM Debug Infrastructure"]
    Debug_Config --> Transform_Debug["Transform Debugging"]
    Debug_Config --> Pass_Debug["Pass-level Debugging"]
    
    Transform_Debug --> Schedule_Validation["Schedule Validation"]
    Transform_Debug --> Operation_Tracking["Operation Tracking"]
    
    Pass_Debug --> IR_Dumping["IR Dumping"]
    Pass_Debug --> Timing["Pass Timing"]
    
    LLVM_Debug --> Debug_Types["DEBUG_TYPE Macros"]
    Debug_Types --> disc_transform_utils["disc-transform-utils"]
    Debug_Types --> disc_transform_interpreter["disc-transform-dialect-interpreter"]
```

**Debug Type Registration**

Sources: [tao_compiler/mlir/disc/tools/disc-transform/utils.cc:22](), [tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc:50]()

### Test Infrastructure Integration

The development tools integrate with BladeDISC's testing infrastructure:

- **Transform dialect tests** - Validate transform operations
- **Schedule validation tests** - Verify optimization schedules
- **End-to-end integration tests** - Complete compilation pipelines

Sources: [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/disc-bufferize.mlir:1-15](), [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/apply-patterns-canonicalization.mlir:1-21]()

### GPU Memory Analysis

Specialized utilities for GPU development:

```cpp
bool hasSharedMemoryAddressSpace(MemRefType memrefType)
```

This function identifies shared memory allocations for GPU optimization analysis.

Sources: [tao_compiler/mlir/disc/tools/disc-transform/utils.cc:99-104]()

The development tools in BladeDISC provide a comprehensive environment for compiler development, from high-level optimization scheduling through detailed debugging and profiling capabilities.

---

