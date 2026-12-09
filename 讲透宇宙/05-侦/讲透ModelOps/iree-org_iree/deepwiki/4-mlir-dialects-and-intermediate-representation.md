<!-- source: DeepWiki mcp.deepwiki.com · repo iree-org/iree · page 4 MLIR Dialects and Intermediate Representation · fetched 2026-11-28 -->

# MLIR Dialects and Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOpFolders.cpp](compiler/src/iree/compiler/Dialect/Flow/IR/FlowOpFolders.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp](compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.cpp)
- [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td](compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td)
- [compiler/src/iree/compiler/Dialect/Flow/IR/test/tensor_folding.mlir](compiler/src/iree/compiler/Dialect/Flow/IR/test/tensor_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Flow/IR/test/tensor_ops.mlir](compiler/src/iree/compiler/Dialect/Flow/IR/test/tensor_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning.cpp](compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning.h](compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning.h)
- [compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning/ReferencePartitioning.cpp](compiler/src/iree/compiler/Dialect/Stream/Analysis/Partitioning/ReferencePartitioning.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Analysis/ResourceUsage.h](compiler/src/iree/compiler/Dialect/Stream/Analysis/ResourceUsage.h)
- [compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/Patterns.cpp](compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/Patterns.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/test/tensor_ops.mlir](compiler/src/iree/compiler/Dialect/Stream/Conversion/FlowToStream/test/tensor_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOpFolders.cpp](compiler/src/iree/compiler/Dialect/Stream/IR/StreamOpFolders.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp](compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td](compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td)
- [compiler/src/iree/compiler/Dialect/Stream/IR/StreamTypes.td](compiler/src/iree/compiler/Dialect/Stream/IR/StreamTypes.td)
- [compiler/src/iree/compiler/Dialect/Stream/IR/test/async_folding.mlir](compiler/src/iree/compiler/Dialect/Stream/IR/test/async_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/IR/test/async_ops.mlir](compiler/src/iree/compiler/Dialect/Stream/IR/test/async_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/IR/test/tensor_folding.mlir](compiler/src/iree/compiler/Dialect/Stream/IR/test/tensor_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/IR/test/timepoint_folding.mlir](compiler/src/iree/compiler/Dialect/Stream/IR/test/timepoint_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/BUILD.bazel](compiler/src/iree/compiler/Dialect/Stream/Transforms/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Stream/Transforms/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/Passes.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/Passes.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/Passes.td](compiler/src/iree/compiler/Dialect/Stream/Transforms/Passes.td)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleAllocation.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleAllocation.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleExecution.cpp](compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleExecution.cpp)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/BUILD.bazel](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/BUILD.bazel](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/e2e/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/schedule_allocation.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/schedule_allocation.mlir)
- [compiler/src/iree/compiler/Dialect/Stream/Transforms/test/schedule_execution.mlir](compiler/src/iree/compiler/Dialect/Stream/Transforms/test/schedule_execution.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/BUILD.bazel](compiler/src/iree/compiler/Dialect/Util/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Util/IR/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Util/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilAttrs.cpp](compiler/src/iree/compiler/Dialect/Util/IR/UtilAttrs.cpp)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilAttrs.td](compiler/src/iree/compiler/Dialect/Util/IR/UtilAttrs.td)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilInterfaces.td](compiler/src/iree/compiler/Dialect/Util/IR/UtilInterfaces.td)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilOpFolders.cpp](compiler/src/iree/compiler/Dialect/Util/IR/UtilOpFolders.cpp)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.cpp](compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.cpp)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.h](compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.h)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.td](compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.td)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilTypes.cpp](compiler/src/iree/compiler/Dialect/Util/IR/UtilTypes.cpp)
- [compiler/src/iree/compiler/Dialect/Util/IR/UtilTypes.h](compiler/src/iree/compiler/Dialect/Util/IR/UtilTypes.h)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/BUILD.bazel](compiler/src/iree/compiler/Dialect/Util/IR/test/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/CMakeLists.txt](compiler/src/iree/compiler/Dialect/Util/IR/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/alignment_folding.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/alignment_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/assume_folding.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/assume_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/assume_ops.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/assume_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/attributes.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/attributes.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/buffer_folding.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/buffer_folding.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/buffer_ops.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/buffer_ops.mlir)
- [compiler/src/iree/compiler/Dialect/Util/IR/test/op_verification.mlir](compiler/src/iree/compiler/Dialect/Util/IR/test/op_verification.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/StandardToVM/test/structural_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/StandardToVM/test/structural_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/BUILD.bazel](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/CMakeLists.txt](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/ConvertBufferOps.cpp](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/ConvertBufferOps.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/ConvertStructuralOps.cpp](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/ConvertStructuralOps.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/Patterns.cpp](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/Patterns.cpp)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/BUILD.bazel](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/BUILD.bazel)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/CMakeLists.txt](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/buffer_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/buffer_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/structural_ops.mlir](compiler/src/iree/compiler/Dialect/VM/Conversion/UtilToVM/test/structural_ops.mlir)
- [compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/test/constant_encoding.mlir](compiler/src/iree/compiler/Dialect/VM/Target/Bytecode/test/constant_encoding.mlir)
- [compiler/src/iree/compiler/Dialect/VMVX/Transforms/test/materialize_constants.mlir](compiler/src/iree/compiler/Dialect/VMVX/Transforms/test/materialize_constants.mlir)

</details>



This document provides an overview of IREE's custom MLIR dialects that serve as intermediate representations throughout the compilation pipeline. These dialects provide abstractions for dispatching computations, managing resources, orchestrating asynchronous execution, and handling tensor layouts.

For detailed documentation on transformation passes, see [Flow Dialect Transformations](#4.1). For operation details and conversion patterns, see [Flow and Stream IR Operations](#4.2). For fusion heuristics and dispatch region formation, see [Dispatch Region Formation](#4.3). For extension operations and input frontends, see [LinalgExt Dialect Extensions](#4.4). For tensor layouts and encoding hints, see [Encoding Dialect and Tensor Layout](#4.5).

Sources: [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:10-24](), [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:10-23]()

## Overview and Architecture

IREE extends MLIR with several custom dialects that progressively lower high-level computations to hardware-specific execution models. The primary dialects form a layered abstraction where each dialect handles specific aspects of the compilation process, moving from high-level tensor operations down to buffer-level hardware abstractions.

### Dialect Hierarchy

The compilation pipeline moves IR through several distinct dialects. Each dialect handles a different level of abstraction in the lowering process.

**Staged Lowering: Dialect → Dialect**

```mermaid
graph TB
    subgraph "Input (Upstream Dialects)"
        Linalg["\"Linalg\n(linalg.generic, linalg.matmul)\""]
        StableHLO["\"StableHLO / Torch / TOSA\n(frontend ops)\""]
    end

    subgraph "IREE Dispatch Formation"
        LinalgExt["\"LinalgExt\niree_linalg_ext.*\""]
        Flow["\"Flow\nflow.dispatch.region\nflow.dispatch.workgroups\nflow.executable\""]
    end

    subgraph "IREE Resource Management"
        TensorExt["\"TensorExt\niree_tensor_ext.dispatch.tensor\""]
        Stream["\"Stream\nstream.async.execute\nstream.resource.*\nstream.timepoint\""]
    end

    subgraph "IREE Hardware Interface"
        HAL["\"HAL\nhal.device\nhal.buffer\nhal.fence\nhal.command_buffer\""]
    end

    subgraph "VM / Runtime"
        VM["\"VM Dialect\nvm.call, vm.func\""]
    end

    StableHLO --> LinalgExt
    Linalg --> LinalgExt
    LinalgExt --> Flow
    TensorExt --> Flow
    Flow --> Stream
    Stream --> HAL
    HAL --> VM
```

Sources: [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:10-24](), [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:10-23](), [compiler/src/iree/compiler/Dialect/HAL/IR/HALBase.td:30-36]()

## Flow Dialect

The Flow dialect (`compiler/src/iree/compiler/Dialect/Flow/IR/`) represents the core computational model of IREE, focusing on dispatch regions, executables, and workgroup-based execution. It serves as the primary abstraction for fusion and dispatch formation before hardware targets are bound.

For details on transformation pass pipelines such as `buildFlowTransformPassPipeline`, see [Flow Dialect Transformations](#4.1). For individual Flow operations and conversion patterns to the Stream dialect, see [Flow and Stream IR Operations](#4.2). For region formation, `FormDispatchRegionsPass`, and fusion heuristics, see [Dispatch Region Formation](#4.3).

**Flow Dialect Op Map**

| Op | TableGen name | Role |
|----|--------------|------|
| `flow.dispatch.region` | `FLOW_DispatchRegionOp` | Lightweight fusion container with implicit capture [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:36-56]() |
| `flow.dispatch.workgroups` | `FLOW_DispatchWorkgroupsOp` | Isolated-from-above grid dispatch [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:76-88]() |
| `flow.executable` | `FLOW_ExecutableOp` | Compiled code container |
| `flow.executable.export` | `FLOW_ExecutableExportOp` | Entry point + workgroup count region |
| `flow.dispatch.workgroup.id` | `FLOW_DispatchWorkgroupIDOp` | Per-workgroup grid coordinate |
| `flow.dispatch.workgroup.count` | `FLOW_DispatchWorkgroupCountOp` | Total grid size |
| `flow.tensor.empty` | `FLOW_TensorEmptyOp` | Uninitialized tensor placeholder [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOpFolders.cpp:101-102]() |

Sources: [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOps.td:36-161](), [compiler/src/iree/compiler/Dialect/Flow/IR/FlowOpFolders.cpp:101-102]()

## Stream Dialect

The Stream dialect (`compiler/src/iree/compiler/Dialect/Stream/IR/`) manages asynchronous execution, resource lifetimes, and timeline synchronization. It receives `flow.*` ops and converts them into resource-aware execution structures [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:29-35]().

For detailed operation semantics, resource usage analysis, and the Flow-to-Stream conversion patterns, see [Flow and Stream IR Operations](#4.2).

**Stream Resource Op Map**

| Op | TableGen name | Purpose |
|----|--------------|---------|
| `stream.resource.alloc` | `Stream_ResourceAllocOp` | Persistent (long-lived) allocation [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:87-110]() |
| `stream.resource.alloca` | `Stream_ResourceAllocaOp` | Transient allocation with timeline output [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:146-166]() |

Sources: [compiler/src/iree/compiler/Dialect/Stream/IR/StreamOps.td:80-188](), [compiler/src/iree/compiler/Dialect/Stream/Transforms/ScheduleAllocation.cpp:42-72]()

## HAL Dialect

The HAL dialect (`compiler/src/iree/compiler/Dialect/HAL/IR/`) is the Hardware Abstraction Layer. It provides device-agnostic types and operations that map directly onto runtime execution drivers and command buffers [compiler/src/iree/compiler/Dialect/HAL/IR/HALBase.td:30-36]().

For details on HAL types, operations, and Stream-to-HAL conversion patterns, see [Flow and Stream IR Operations](#4.2).

Sources: [compiler/src/iree/compiler/Dialect/HAL/IR/HALOps.td:98-202]()

## LinalgExt and Encoding Dialects

### LinalgExt Dialect
Extends MLIR's Linalg infrastructure with complex operations like `scatter`, `gather`, `sort`, `fft`, `scan`, `topk`, and attention variants. These operations implement `TilingInterface` to enable dispatch region formation. For details, see [LinalgExt Dialect Extensions](#4.4).

### Encoding Dialect and Tensor Layout
The Encoding dialect manages tensor layout transformations and data-tiling hints. It integrates with GPU and CPU encoding models and external models to materialize layouts during compilation. For details, see [Encoding Dialect and Tensor Layout](#4.5).

### Util Dialect
Provides common infrastructure shared across all IREE dialects, such as `Util_TiedOpInterface` for in-place operations and `Util_SizeAwareOp` for sizing [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.cpp:75-86](), [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.td:100-101]().

Sources: [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.td:57-85](), [compiler/src/iree/compiler/Dialect/Util/IR/UtilOps.cpp:33-61]()

---

