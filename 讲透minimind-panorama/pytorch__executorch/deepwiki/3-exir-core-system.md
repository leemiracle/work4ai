<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/executorch · page 3 EXIR Core System · fetched 2026-11-26 -->

# EXIR Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/apple/coreml/compiler/torch_ops.py](backends/apple/coreml/compiler/torch_ops.py)
- [backends/apple/coreml/test/test_torch_ops.py](backends/apple/coreml/test/test_torch_ops.py)
- [backends/arm/operator_support/clone_dim_order_support.py](backends/arm/operator_support/clone_dim_order_support.py)
- [backends/arm/test/misc/test_partition_decomposed_quantized_ops.py](backends/arm/test/misc/test_partition_decomposed_quantized_ops.py)
- [backends/arm/test/passes/test_remove_clone_pass.py](backends/arm/test/passes/test_remove_clone_pass.py)
- [backends/cuda/tests/test_device_placement.py](backends/cuda/tests/test_device_placement.py)
- [docs/source/backends-overview.md](docs/source/backends-overview.md)
- [docs/source/backends/cuda/cuda-overview.md](docs/source/backends/cuda/cuda-overview.md)
- [docs/source/backends/tensorrt/tensorrt-overview.md](docs/source/backends/tensorrt/tensorrt-overview.md)
- [exir/backend/canonical_partitioners/group_partitioner.py](exir/backend/canonical_partitioners/group_partitioner.py)
- [exir/backend/test/test_group_partitioner.py](exir/backend/test/test_group_partitioner.py)
- [exir/capture/_config.py](exir/capture/_config.py)
- [exir/passes/BUCK](exir/passes/BUCK)
- [exir/passes/__init__.py](exir/passes/__init__.py)
- [exir/passes/constant_prop_pass.py](exir/passes/constant_prop_pass.py)
- [exir/passes/convert_constant_dim_order_pass.py](exir/passes/convert_constant_dim_order_pass.py)
- [exir/passes/dim_order_ops_registry.py](exir/passes/dim_order_ops_registry.py)
- [exir/passes/legalize_portable_dim_order_pass.py](exir/passes/legalize_portable_dim_order_pass.py)
- [exir/passes/memory_format_ops_pass.py](exir/passes/memory_format_ops_pass.py)
- [exir/passes/propagate_device_config.py](exir/passes/propagate_device_config.py)
- [exir/passes/propagate_device_pass.py](exir/passes/propagate_device_pass.py)
- [exir/passes/scalar_to_tensor_pass.py](exir/passes/scalar_to_tensor_pass.py)
- [exir/program/_program.py](exir/program/_program.py)
- [exir/tests/targets.bzl](exir/tests/targets.bzl)
- [exir/tests/test_legalize_portable_dim_order_pass.py](exir/tests/test_legalize_portable_dim_order_pass.py)
- [exir/tests/test_memory_format_ops_pass.py](exir/tests/test_memory_format_ops_pass.py)
- [exir/tests/test_memory_format_ops_pass_utils.py](exir/tests/test_memory_format_ops_pass_utils.py)
- [exir/tests/test_passes.py](exir/tests/test_passes.py)
- [exir/tests/test_propagate_device_pass.py](exir/tests/test_propagate_device_pass.py)
- [exir/tracer.py](exir/tracer.py)

</details>



## Purpose and Scope

The EXIR (ExecuTorch Intermediate Representation) Core System is the central compilation infrastructure that transforms PyTorch models from their exported form through various optimization and lowering stages to the final ExecuTorch runtime format. This system manages the entire pipeline including graph transformations (`[exir/pass_manager.py]`), memory planning (`[exir/memory_planning.py]()`), verification (`[exir/verification/verifier.py]()`), and serialization (`[exir/emit/_emitter.py]()`).

**Scope**: This document covers the core EXIR compilation pipeline, pass management system, memory planning, emission/serialization, and verification mechanisms. For details on related systems, see:
- [Program Structure and Compilation Flow](#3.1)
- [Graph Transformation Pass System](#3.2)
- [Memory Planning and Allocation](#3.3)
- [Program Emission and Serialization](#3.4)
- [Verification and Dialect System](#3.5)

---

## Program Structure and Compilation Flow

The EXIR system centers around three primary program representations that form a sequential compilation pipeline: `ExportedProgram` (`[torch/export/exported_program.py]()`), `EdgeProgramManager` (`[exir/program/_program.py]()`), and `ExecutorchProgramManager` (`[exir/program/_program.py]()`).

### Core Program Classes and Flow

```mermaid
graph TD
    EP["torch.export.ExportedProgram"]
    EPM["exir.EdgeProgramManager<br/>exir/program/_program.py"]
    EPM_Edge["exir.EdgeProgramManager<br/>(after to_edge transformation)"]
    ExecPM["exir.ExecutorchProgramManager<br/>exir/program/_program.py"]
    
    EP -->|"wrapped by"| EPM
    EPM -->|"to_edge()"| EPM_Edge
    EPM_Edge -->|"to_executorch()"| ExecPM
    
    EPM -->|"contains"| methods["self._methods<br/>(Dict[str, ExportedProgram])"]
    
    ExecPM -->|"generates"| PTE[".pte File<br/>(serialized binary)"]
    ExecPM -->|"contains"| emitter_output["self._emitter_output<br/>(EmitterOutput)"]
```

The compilation flow is driven by two key transformation methods: `to_edge()`, which transforms an `ExportedProgram` from ATen dialect to Edge dialect `[exir/program/_program.py:28-38]()`, and `to_executorch()`, which converts an Edge dialect program to the final ExecuTorch format with memory planning `[exir/program/_program.py:217-224]()`.

For details, see [Program Structure and Compilation Flow](#3.1).

Sources: `[exir/program/_program.py:197-236]()`, `[exir/capture/_config.py:35-53]()`

---

## Graph Transformation Pass System

The EXIR system uses a flexible pass infrastructure based on `torch.fx` to transform graphs through multiple optimization and lowering stages.

### Pass Management Architecture

```mermaid
graph TD
    PassBase["torch.fx.passes.infra.pass_base.PassBase"]
    PassManager["torch.fx.passes.infra.pass_manager.PassManager"]
    ExportPass["exir.pass_base.ExportPass<br/>exir/pass_base.py"]
    
    PassBase -->|extends| ExportPass
    
    ExportPass -->|implements| Methods["call_operator()<br/>call_module()<br/>call_function()"]
    
    PassManager -->|manages| PassList["List[PassType]"]
    PassList -->|contains| ExportPass
    
    Transform["_transform()<br/>exir/program/_program.py"]
    Transform -->|uses| PassManager
```

Key passes include `SpecPropPass` for propagating tensor specifications `[exir/passes/spec_prop_pass.py]()`, `constant_prop_pass` for constant propagation `[exir/passes/constant_prop_pass.py:111-136]()`, and `ToOutVarPass` for converting operators to their functional out-variants `[exir/capture/_config.py:69]()`.

For details, see [Graph Transformation Pass System](#3.2).

Sources: `[exir/program/_program.py:40-51]()`, `[exir/tests/test_passes.py:43-78]()`, `[exir/passes/constant_prop_pass.py:111-136]()`

---

## Memory Planning and Allocation

Memory planning determines the memory layout and allocation strategy for tensors during runtime execution. The system assigns `mem_id` (memory pool) and `mem_offset` (byte offset within pool) to each tensor `[exir/memory_planning.py:70-86]()`.

### Memory Planning Pipeline

```mermaid
graph LR
    Input["torch.fx.GraphModule<br/>with TensorSpec"]
    
    Config["executorch.exir.capture._config.ExecutorchBackendConfig"]
    Config -->|selects| Algo["exir.passes.MemoryPlanningPass<br/>exir/passes/memory_planning_pass.py"]
    
    Input --> Collect["collect_specs_from_nodes()"]
    Collect --> LifeTime["Assign lifetime:<br/>spec.lifetime = [start, end]"]
    
    LifeTime --> AlgoExec["apply_algo()<br/>exir/memory_planning.py"]
    AlgoExec --> Assign["Assign mem_id, mem_offset"]
    
    Assign --> Verify["Verifier.verify_storage_reuse()"]
```

The system defaults to a greedy algorithm that minimizes total memory usage by reusing memory from tensors whose lifetimes have ended `[exir/memory_planning.py:34-37]()`.

For details, see [Memory Planning and Allocation](#3.3).

Sources: `[exir/memory_planning.py:48-145]()`, `[exir/tests/test_memory_planning.py:30-40]`, `[exir/capture/_config.py:60-63]()`

---

## Program Emission and Serialization

The emission system converts the transformed `ExportedProgram` into the ExecuTorch runtime format (`.pte`) by walking the FX graph and generating serialized instructions and values.

### Emitter System

```mermaid
graph TD
    EmitProg["emit_program()<br/>exir/emit/_emitter.py"]
    
    EmitProg --> State["_ProgramState<br/>(constant_buffer, mutable_buffer)"]
    
    State --> EmitMethod["_TopLevelEmitter"]
    
    EmitMethod --> Walk["Walk FX nodes"]
    
    Walk --> EmitValues["_emit_evalue():<br/>Convert to EValue schema"]
    Walk --> EmitInstr["Emit Instruction:<br/>KernelCall/DelegateCall"]
    
    EmitValues --> Serialize["serialize_for_executorch()<br/>exir/exir/_serialize/_serialize.py"]
    EmitInstr --> Serialize
```

The emitter uses `_ProgramState` to manage global state like constant buffers `[exir/emit/_emitter.py:103-136]()` and `EValue` objects to represent runtime values including Tensors, Ints, and Lists `[exir/emit/_emitter.py:50-83]()`.

For details, see [Program Emission and Serialization](#3.4).

Sources: `[exir/emit/_emitter.py:103-136]()`, `[exir/emit/test/test_emit.py:153-178]()`, `[exir/lowered_backend_module.py:153-177]()`

---

## Verification and Dialect System

The EXIR verification system ensures that graphs conform to specific operator dialects (ATen or Edge) and semantic constraints at each stage of the compilation pipeline.

### Dialect Verifiers

| Verifier | Target Dialect | Primary Checks |
|----------|----------------|----------------|
| `EXIRATenDialectVerifier` | ATen Dialect | Core ATen opset, no mutation/view in preserved ops `[exir/verification/verifier.py:84-176]()` |
| `EXIREdgeDialectVerifier` | Edge Dialect | EdgeOpOverload usage, contiguous tensors, dtype validation `[exir/verification/verifier.py:18-24]()` |

The `EdgeOpArgValidator` performs detailed validation of operator arguments to ensure they match the ExecuTorch operator specifications `[exir/verification/arg_validator.py:24-27]()`.

For details, see [Verification and Dialect System](#3.5).

Sources: `[exir/verification/verifier.py:61-188]()`, `[exir/program/test/test_program.py:208-215]()`, `[exir/capture/_config.py:37-53]()`

---

