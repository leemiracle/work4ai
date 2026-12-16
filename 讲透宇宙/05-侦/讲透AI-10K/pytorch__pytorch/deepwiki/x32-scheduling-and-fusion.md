<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Scheduling and Fusion · fetched 2026-11-19 -->

# Scheduling and Fusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aten/src/ATen/detail/MTIAHooksInterface.h](aten/src/ATen/detail/MTIAHooksInterface.h)
- [docs/source/mtia.mtia_graph.md](docs/source/mtia.mtia_graph.md)
- [test/cpp_extensions/mtia_extension.cpp](test/cpp_extensions/mtia_extension.cpp)
- [test/export/test_torchbind.py](test/export/test_torchbind.py)
- [test/inductor/custom_ops.cpp](test/inductor/custom_ops.cpp)
- [test/inductor/test_aot_inductor.py](test/inductor/test_aot_inductor.py)
- [test/inductor/test_aot_inductor_arrayref.py](test/inductor/test_aot_inductor_arrayref.py)
- [test/inductor/test_aot_inductor_custom_ops.py](test/inductor/test_aot_inductor_custom_ops.py)
- [test/inductor/test_benchmark_fusion.py](test/inductor/test_benchmark_fusion.py)
- [test/inductor/test_codegen_triton.py](test/inductor/test_codegen_triton.py)
- [test/inductor/test_combo_kernels.py](test/inductor/test_combo_kernels.py)
- [test/inductor/test_control_deps.py](test/inductor/test_control_deps.py)
- [test/inductor/test_control_flow.py](test/inductor/test_control_flow.py)
- [test/inductor/test_custom_lowering.py](test/inductor/test_custom_lowering.py)
- [test/inductor/test_fp8.py](test/inductor/test_fp8.py)
- [test/inductor/test_halide.py](test/inductor/test_halide.py)
- [test/inductor/test_inductor_scheduler.py](test/inductor/test_inductor_scheduler.py)
- [test/inductor/test_inplace_padding.py](test/inductor/test_inplace_padding.py)
- [test/inductor/test_kernel_benchmark.py](test/inductor/test_kernel_benchmark.py)
- [test/inductor/test_loop_ordering.py](test/inductor/test_loop_ordering.py)
- [test/inductor/test_memory.py](test/inductor/test_memory.py)
- [test/inductor/test_mix_order_reduction.py](test/inductor/test_mix_order_reduction.py)
- [test/inductor/test_multi_kernel.py](test/inductor/test_multi_kernel.py)
- [test/inductor/test_nested_reduction.py](test/inductor/test_nested_reduction.py)
- [test/inductor/test_pallas.py](test/inductor/test_pallas.py)
- [test/inductor/test_pattern_matcher.py](test/inductor/test_pattern_matcher.py)
- [test/inductor/test_static_triton_launcher.py](test/inductor/test_static_triton_launcher.py)
- [test/inductor/test_torchinductor.py](test/inductor/test_torchinductor.py)
- [test/inductor/test_torchinductor_codegen_dynamic_shapes.py](test/inductor/test_torchinductor_codegen_dynamic_shapes.py)
- [test/inductor/test_torchinductor_strided_blocks.py](test/inductor/test_torchinductor_strided_blocks.py)
- [test/inductor/test_triton_cpu_backend.py](test/inductor/test_triton_cpu_backend.py)
- [test/inductor/test_triton_heuristics.py](test/inductor/test_triton_heuristics.py)
- [test/inductor/test_unbacked_symints.py](test/inductor/test_unbacked_symints.py)
- [test/inductor/test_utils.py](test/inductor/test_utils.py)
- [test/inductor/test_wrapper_codegen.py](test/inductor/test_wrapper_codegen.py)
- [test/test_cpp_extensions_mtia_backend.py](test/test_cpp_extensions_mtia_backend.py)
- [test/test_triton_utils.py](test/test_triton_utils.py)
- [torch/_dynamo/device_interface.py](torch/_dynamo/device_interface.py)
- [torch/_functorch/_aot_autograd/graph_capture.py](torch/_functorch/_aot_autograd/graph_capture.py)
- [torch/_inductor/choices.py](torch/_inductor/choices.py)
- [torch/_inductor/codegen/cpp_wrapper_cpu.py](torch/_inductor/codegen/cpp_wrapper_cpu.py)
- [torch/_inductor/codegen/cpp_wrapper_cpu_array_ref.py](torch/_inductor/codegen/cpp_wrapper_cpu_array_ref.py)
- [torch/_inductor/codegen/multi_kernel.py](torch/_inductor/codegen/multi_kernel.py)
- [torch/_inductor/codegen/rocm/rocm_cpp_scheduling.py](torch/_inductor/codegen/rocm/rocm_cpp_scheduling.py)
- [torch/_inductor/codegen/simd.py](torch/_inductor/codegen/simd.py)
- [torch/_inductor/codegen/triton.py](torch/_inductor/codegen/triton.py)
- [torch/_inductor/codegen/triton_combo_kernel.py](torch/_inductor/codegen/triton_combo_kernel.py)
- [torch/_inductor/codegen/triton_utils.py](torch/_inductor/codegen/triton_utils.py)
- [torch/_inductor/codegen/wrapper.py](torch/_inductor/codegen/wrapper.py)
- [torch/_inductor/config.py](torch/_inductor/config.py)
- [torch/_inductor/fx_passes/control_dependencies.py](torch/_inductor/fx_passes/control_dependencies.py)
- [torch/_inductor/fx_passes/freezing_patterns.py](torch/_inductor/fx_passes/freezing_patterns.py)
- [torch/_inductor/fx_passes/post_grad.py](torch/_inductor/fx_passes/post_grad.py)
- [torch/_inductor/fx_utils.py](torch/_inductor/fx_utils.py)
- [torch/_inductor/graph.py](torch/_inductor/graph.py)
- [torch/_inductor/invert_expr_analysis.py](torch/_inductor/invert_expr_analysis.py)
- [torch/_inductor/ir.py](torch/_inductor/ir.py)
- [torch/_inductor/lowering.py](torch/_inductor/lowering.py)
- [torch/_inductor/runtime/hints.py](torch/_inductor/runtime/hints.py)
- [torch/_inductor/runtime/triton_heuristics.py](torch/_inductor/runtime/triton_heuristics.py)
- [torch/_inductor/scheduler.py](torch/_inductor/scheduler.py)
- [torch/_inductor/tiling_utils.py](torch/_inductor/tiling_utils.py)
- [torch/_inductor/utils.py](torch/_inductor/utils.py)
- [torch/csrc/inductor/aoti_runtime/utils.h](torch/csrc/inductor/aoti_runtime/utils.h)
- [torch/csrc/mtia/Module.cpp](torch/csrc/mtia/Module.cpp)
- [torch/mtia/__init__.py](torch/mtia/__init__.py)
- [torch/mtia/mtia_graph.py](torch/mtia/mtia_graph.py)
- [torch/testing/_internal/inductor_utils.py](torch/testing/_internal/inductor_utils.py)
- [torch/utils/_triton.py](torch/utils/_triton.py)

</details>



## Purpose and Scope

This document describes the TorchInductor scheduling and fusion subsystem, explaining how the scheduler builds dependency graphs from Inductor IR nodes, selects fusion groups, plans memory reuse, orders loops for efficient execution, and emits scheduled nodes for downstream code generation.

Scheduling in TorchInductor is the critical phase between IR lowering and codegen. It transforms a graph of tensor buffer operations into a sequence of kernels optimized for the target backend (e.g., Triton for GPUs or C++ for CPUs). Fusion combines multiple operations into single kernels to reduce memory bandwidth pressure and kernel launch overhead.

For foundational concepts of the Inductor IR and lowering, see [2.5.1 Inductor IR and Lowering](). For next steps and kernel selection, see [2.5.3 Kernel Selection and Autotuning]().

Sources: [torch/_inductor/scheduler.py:1-150](), [torch/_inductor/ir.py:189-220]()

---

## Overview

The scheduling phase operates on a lowered graph where nodes represent buffer computations (e.g., `ComputedBuffer`, `Pointwise`, `Reduction`). The scheduler constructs a dependency graph capturing how operations read and write tensor buffers, then uses heuristics to fuse compatible nodes.

**Key Responsibilities:**
- **Dependency Analysis:** Utilizing precise memory read-write dependencies to verify safe execution order.
- **Fusion Grouping:** Identifying operations that can be merged to improve data locality.
- **Memory Planning:** Allocating and reusing buffer storage to minimize memory footprint.
- **Loop Ordering:** Deciding iteration order for kernel loops to improve cache locality and tiling.
- **Emission:** Producing a scheduled sequence of fused nodes ready for backends like `TritonScheduling` or `SIMDScheduling`.

### Scheduling Flow Diagram

```mermaid
graph TB
  subgraph InputInductorIR ["Input: Inductor IR"]
    IRNodes["BufferOps"]
    Deps["Dependencies"]
  end

  subgraph SchedulingProcess ["Scheduling Process"]
    CreateNodes["CreateSchedulerNodes"]
    ComputeDeps["ComputeDependencies"]
    Score["ScoreNodesAndEdges"]
    TryFuse["AttemptFusion"]
    Flush["FlushScheduledNodes"]
    MemoryPlan["MemoryPlanningAndReuse"]
    LoopOrder["LoopOrderingAndScheduling"]
  end

  subgraph OutputScheduled ["Output: Scheduled Fused Kernels"]
    ScheduledNodes["FusedSchedulerNodes"]
    CodegenReady["CodegenReadyNodes"]
  end

  IRNodes --> CreateNodes
  Deps --> CreateNodes
  CreateNodes --> ComputeDeps
  ComputeDeps --> Score
  Score --> TryFuse
  TryFuse --> Flush
  Flush --> MemoryPlan
  MemoryPlan --> LoopOrder
  LoopOrder --> ScheduledNodes
  ScheduledNodes --> CodegenReady
```

Sources: [torch/_inductor/scheduler.py:1-150](), [torch/_inductor/ir.py:189-220]()

---

## Scheduler Architecture

The scheduler is managed by the `Scheduler` class, which maintains the global state of nodes and orchestrates fusion passes.

### Core Scheduler Classes

| Class | File & Lines | Purpose |
| :--- | :--- | :--- |
| `Scheduler` | [torch/_inductor/scheduler.py:1196-1350]() | Main controller managing global scheduling state, fusion, and node execution order. |
| `BaseSchedulerNode` | [torch/_inductor/scheduler.py:269-468]() | Abstract base class representing a node in the schedule with dependencies and users. |
| `SchedulerNode` | [torch/_inductor/scheduler.py:469-807]() | Represents a single operation/buffer node (e.g., Pointwise). Tracks dependencies and fusion groups. |
| `FusedSchedulerNode` | [torch/_inductor/scheduler.py:808-914]() | Represents a group of fused operations as a single unit for codegen. |
| `ExternKernelSchedulerNode` | [torch/_inductor/scheduler.py:915-1000]() | Nodes representing external kernel calls (e.g., cuBLAS, ATen fallbacks). |

### Scheduler State and Data Structures

The `Scheduler` holds collections of nodes (`self.nodes`), available buffers, and maps from buffer names to nodes. Each node tracks outgoing `users` and `unmet_dependencies` for scheduling constraints.

```mermaid
graph LR
  subgraph SchedulerEntity ["Scheduler Class"]
    Nodes["nodes"]
    Available["available_buffer_names"]
    NameMap["name_to_node"]
  end
  
  subgraph NodeEntity ["BaseSchedulerNode Class"]
    Unmet["unmet_dependencies"]
    Users["users"]
    Group["group"]
  end

  Nodes --> Unmet
  Nodes --> Users
  Users --> Group
  Available --> NameMap
```

Sources: [torch/_inductor/scheduler.py:1196-1350](), [torch/_inductor/scheduler.py:269-500]()

---

## Dependency Analysis

Dependencies are fundamental to ensuring legal execution order. Inductor uses a specialized dependency system to track memory access patterns.

### Dependency Types

| Class | File & Lines | Description |
| :--- | :--- | :--- |
| `MemoryDep` | [torch/_inductor/scheduler.py:63-63]() | Read/write dependency on a buffer region with symbolic indexing constraints. |
| `StarDep` | [torch/_inductor/scheduler.py:63-63]() | Unbounded dependency, typically for whole-buffer writes or opaque operations. |
| `WeakDep` | [torch/_inductor/scheduler.py:63-63]() | Ordering-only dependency that does not represent a physical memory read/write. |

The scheduler computes these via dependency collection helpers that extract read/write sets across all IR nodes.

Sources: [torch/_inductor/scheduler.py:63-63](), [torch/_inductor/ir.py:189-220]()

---

## Fusion Strategy

Fusion is the primary optimization for reducing memory traffic. The `Scheduler` greedily attempts to fuse nodes based on compatibility and performance heuristics.

### Fusion Decision Flow

The core logic resides in `can_fuse(node1, node2)`. A fusion is "legal" if it does not introduce a cycle in the dependency graph and "beneficial" if it reduces overhead.

```mermaid
graph TB
  Start["can_fuse"]
  DeviceCheck["SameDevice?"]
  GroupCheck["CompatibleGroups?"]
  DepCheck["DependenciesAllow?"]
  BenefitCheck["FusionImprovesPerformance?"]
  NoFuse["ReturnFalse"]
  YesFuse["ReturnTrue"]

  Start --> DeviceCheck
  DeviceCheck -->|No| NoFuse
  DeviceCheck -->|Yes| GroupCheck
  GroupCheck -->|No| NoFuse
  GroupCheck -->|Yes| DepCheck
  DepCheck -->|No| NoFuse
  DepCheck -->|Yes| BenefitCheck
  BenefitCheck -->|No| NoFuse
  BenefitCheck -->|Yes| YesFuse
```

### Specialized Fusion Types

1.  **Pointwise Fusion:** Merges operations with identical iteration domains (`numel`).
2.  **Reduction Fusion:** Fuses reductions that share the same input and reduction dimensions.
3.  **Mix Order Reduction:** Fuses reductions reducing across different dimensions of the same input tensor [torch/_inductor/scheduler.py:196-202]().
4.  **Combo Kernels:** Horizontal fusion of independent kernels to reduce launch overhead, enabled by `config.combo_kernels` [torch/_inductor/scheduler.py:162-168]().

Sources: [torch/_inductor/scheduler.py:162-202](), [torch/_inductor/scheduler.py:1196-1350]()

---

## Memory Planning and Buffer Reuse

Memory planning identifies opportunities to reuse allocated buffers to minimize peak memory consumption. This logic is integrated into the wrapper codegen and scheduler passes.

### Reuse Criteria
A buffer can be reused for another if:
- They share the same `device` and `dtype` [torch/_inductor/codegen/wrapper.py:190-194]().
- The symbolic storage sizes are compatible [torch/_inductor/codegen/wrapper.py:196-202]().
- Alignment and stream affinity match [torch/_inductor/codegen/wrapper.py:154-169]().

The `buffer_reuse_key` function generates a unique identifier for grouping compatible buffers [torch/_inductor/codegen/wrapper.py:154-170]().

Sources: [torch/_inductor/codegen/wrapper.py:139-204](), [torch/_inductor/scheduler.py:74-75]()

---

## Code Generation Emission

After scheduling and fusion are finalized, the `Scheduler` flushes the `FusedSchedulerNode` instances to the backend-specific codegen.

| Backend | Code Entity | Role |
| :--- | :--- | :--- |
| **Triton** | `TritonScheduling` | Generates Triton GPU kernels [torch/_inductor/codegen/triton.py:65-71](). |
| **CPU SIMD** | `SIMDScheduling` | Generates vectorized C++ code [torch/_inductor/codegen/simd.py:1-1](). |
| **Wrapper** | `PythonWrapperCodegen` | Emits host-side Python code to manage allocations and kernel launches [torch/_inductor/codegen/wrapper.py:56-84](). |
| **C++ Wrapper** | `CppWrapperCpu` | Emits C++ wrapper code for AOTInductor or CPU-only deployments [torch/_inductor/codegen/cpp_wrapper_cpu.py:56-59](). |

Sources: [torch/_inductor/codegen/triton.py:65-71](), [torch/_inductor/codegen/wrapper.py:56-84](), [torch/_inductor/codegen/cpp_wrapper_cpu.py:56-59]()

---

## Configuration and Tuning

The scheduler behavior is highly configurable via `torch._inductor.config`:

- `aggressive_fusion`: Forces fusion even when there are no shared reads.
- `combo_kernels`: Enables horizontal fusion [torch/_inductor/scheduler.py:162-168]().
- `cpp_wrapper`: Switches from Python to C++ host code generation.
- `autotune_at_compile_time`: Controls whether Triton autotuning happens during the scheduling/codegen phase [torch/_inductor/config.py:52-53]().

Sources: [torch/_inductor/config.py:1-195](), [torch/_inductor/scheduler.py:162-168]()

---

