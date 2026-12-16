<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Export API and ExportedProgram · fetched 2026-11-17 -->

# Export API and ExportedProgram

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/distributed/tensor/test_dtensor_export.py](test/distributed/tensor/test_dtensor_export.py)
- [test/dynamo/test_graph_deduplication.py](test/dynamo/test_graph_deduplication.py)
- [test/dynamo/test_subclasses.py](test/dynamo/test_subclasses.py)
- [test/dynamo/test_unspec.py](test/dynamo/test_unspec.py)
- [test/export/test_draft_export.py](test/export/test_draft_export.py)
- [test/export/test_export.py](test/export/test_export.py)
- [test/export/test_export_logging.py](test/export/test_export_logging.py)
- [test/inductor/test_indexing.py](test/inductor/test_indexing.py)
- [test/inductor/test_minifier.py](test/inductor/test_minifier.py)
- [test/inductor/test_strict_numerics.py](test/inductor/test_strict_numerics.py)
- [test/test_dynamic_shapes.py](test/test_dynamic_shapes.py)
- [test/test_sympy_utils.py](test/test_sympy_utils.py)
- [torch/_dynamo/decorators.py](torch/_dynamo/decorators.py)
- [torch/_export/non_strict_utils.py](torch/_export/non_strict_utils.py)
- [torch/_inductor/codegen/simd_kernel_features.py](torch/_inductor/codegen/simd_kernel_features.py)
- [torch/_inductor/sizevars.py](torch/_inductor/sizevars.py)
- [torch/_subclasses/meta_utils.py](torch/_subclasses/meta_utils.py)
- [torch/distributed/checkpoint/planner.py](torch/distributed/checkpoint/planner.py)
- [torch/distributed/checkpoint/storage.py](torch/distributed/checkpoint/storage.py)
- [torch/export/_draft_export.py](torch/export/_draft_export.py)
- [torch/export/_trace.py](torch/export/_trace.py)
- [torch/fx/experimental/symbolic_shapes.py](torch/fx/experimental/symbolic_shapes.py)
- [torch/fx/passes/canonicalize.py](torch/fx/passes/canonicalize.py)
- [torch/nested/_internal/nested_tensor.py](torch/nested/_internal/nested_tensor.py)
- [torch/utils/_sympy/functions.py](torch/utils/_sympy/functions.py)
- [torch/utils/_sympy/interp.py](torch/utils/_sympy/interp.py)
- [torch/utils/_sympy/numbers.py](torch/utils/_sympy/numbers.py)
- [torch/utils/_sympy/singleton_int.py](torch/utils/_sympy/singleton_int.py)
- [torch/utils/_sympy/solve.py](torch/utils/_sympy/solve.py)
- [torch/utils/_sympy/symbol.py](torch/utils/_sympy/symbol.py)
- [torch/utils/_sympy/value_ranges.py](torch/utils/_sympy/value_ranges.py)

</details>



## Purpose and Scope
This page documents PyTorch's **export API** and the **ExportedProgram** artifact. The export system is designed to produce a **static** and **portable** computation graph suitable for ahead-of-time deployment, model serialization, and consumption by inference runtimes such as NativeRT or AOTInductor. Unlike `torch.compile`, which performs dynamic compilation relying on runtime guards and recompilation, `torch.export` creates a fully traced graph with strict shape constraints and metadata, facilitating cross-process and cross-platform execution without Python dependencies.

Key topics covered:
- The `torch.export.export()` surface API and parameter processing (`dynamic_shapes`, `strict`).
- The structure and schema of `ExportedProgram`, including `graph_signature` (`ExportGraphSignature`), state dict, and range constraints.
- Tracing internals bridging TorchDynamo, AOT Autograd, and FX passes.
- Draft export (`torch.export.draft_export`) for quick inspection and non-strict workflows.
- Detailed comparison of strict vs. non-strict tracing behavior.

Sources: [torch/export/_trace.py:114-125](), [torch/export/exported_program.py:114-120](), [torch/export/_draft_export.py:1-30]()

---

## Export API Surface and Parameters

The primary entry point for static graph capture is `torch.export.export()`, which transforms a `torch.nn.Module` into an `ExportedProgram`.

### Signature and Parameters

```python
def export(
    mod: torch.nn.Module,
    args: tuple[Any, ...],
    kwargs: dict[str, Any] | None = None,
    *,
    dynamic_shapes: dict[str, Any] | tuple[Any] | list[Any] | None = None,
    strict: bool = True,
) -> ExportedProgram
```

- `mod`: The `torch.nn.Module` instance to be exported.
- `args` / `kwargs`: Example positional and keyword arguments used to trace the execution path.
- `dynamic_shapes`: Optional specifications (such as `torch.export.Dim`) defining which dimensions are dynamic (symbolic) versus static. These are processed via `_process_dynamic_shapes` [torch/export/_trace.py:89-89]().
- `strict`: Boolean flag controlling whether tracing enforces a single undivided graph with strict ATen operators (`True`, default) or permits graph breaks and non-strict tracking (`False`).

### Natural Language to Code Entity Mapping

Title: Export API Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Model[""PyTorch Module & Inputs""]
        NL_Dyn[""Dynamic Dimension Constraints""]
        NL_Mode[""Strict / Non-Strict Tracing Mode""]
    end

    subgraph "CodeEntitySpace"
        CE_Export[""torch.export.export()""]
        CE_ProcessDyn[""_process_dynamic_shapes()""]
        CE_Trace[""torch.export._trace._export()""]
        CE_Dynamo[""torch._dynamo""]
        CE_NonStrict[""_NonStrictTorchFunctionHandler""]
        CE_EP[""torch.export.ExportedProgram""]
    end

    NL_Model --> CE_Export
    NL_Dyn --> CE_ProcessDyn
    CE_ProcessDyn --> CE_Export
    NL_Mode --> CE_Export
    CE_Export --> CE_Trace
    CE_Trace --> CE_Dynamo
    CE_Trace --> CE_NonStrict
    CE_Dynamo --> CE_EP
    CE_NonStrict --> CE_EP
```
Sources: [torch/export/_trace.py:57-90](), [torch/export/exported_program.py:114-120]()

---

## ExportedProgram Structure and State

The `ExportedProgram` is the definitive self-contained artifact returned by `export()`. It encapsulates the FX graph, signature, state, and symbolic constraints.

### Core Components

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `graph_module` | `torch.fx.GraphModule` | The traced computation graph containing pure ATen operators. |
| `graph_signature` | `ExportGraphSignature` | Semantic categorization of inputs and outputs (`USER_INPUT`, `PARAMETER`, `BUFFER`, etc.). |
| `state_dict` | `Dict[str, Any]` | Captured parameters and buffers associated with the model. |
| `range_constraints` | `Dict[sympy.Symbol, ValueRanges]` | Bounded ranges for symbolic shape variables managed by `ShapeEnv`. |
| `constants` | `Dict[str, Any]` | Lifted constant tensors extracted via constant-folding passes. |

### Input and Output Semantic Kinds

`ExportGraphSignature` uses `InputKind` and `OutputKind` enums to delineate node roles:
- **InputKinds**: `USER_INPUT`, `PARAMETER`, `BUFFER`, `CONSTANT_TENSOR`, `CUSTOM_OBJ`.
- **OutputKinds**: `USER_OUTPUT`, `BUFFER_MUTATION`, `LOSS_OUTPUT`.

Sources: [torch/export/exported_program.py:114-120](), [torch/export/graph_signature.py:64-70]()

---

## Tracing Internals and Pipeline

The export pipeline orchestrates fakification, symbolic shape tracking, graph capture, functionalization, and post-processing.

### Pipeline Sequence

Title: Export Tracing Sequence
```mermaid
sequenceDiagram
    participant User as "UserCode"
    participant Trace as "torch.export._trace"
    participant Dynamo as "TorchDynamo"
    participant AOT as "AOTAutograd"
    participant Pass as "ExportPasses"

    User->>Trace: "export(mod, args, dynamic_shapes)"
    Trace->>Trace: "Fakify inputs via FakeTensorMode"
    Trace->>Dynamo: "_dynamo_graph_capture_for_export()"
    Dynamo-->>Trace: "Raw FX Graph & ShapeEnv"
    Trace->>AOT: "aot_export_joint_with_descriptors()"
    AOT-->>Trace: "Functionalized ATen Graph"
    Trace->>Pass: "lift_constants_pass & clean_export_root()"
    Pass-->>User: "ExportedProgram"
```
Sources: [torch/export/_trace.py:59-73](), [torch/_dynamo/functional_export.py:184-185](), [torch/_export/passes/lift_constants_pass.py:24-24]()

---

## Draft Export (`torch.export.draft_export`)

`torch.export.draft_export()` provides a lightweight, experimental variant of export designed for rapid prototyping and validation without enforcing strict downstream graph constraints.

- Implemented via underlying draft tracing utilities [torch/export/_draft_export.py:1-30]().
- Allows inspecting intermediate graph structures or testing non-strict modules more leniently before committing to strict `export()`.

Sources: [torch/export/_draft_export.py:1-30]()

---

## Strict vs. Non-Strict Behavior

The export subsystem supports two primary modes of tracing:

- **Strict Mode (`strict=True`, Default)**:
  - Enforces that the model runs under `TorchDynamo` without graph breaks.
  - Requires all operations to be expressible as pure ATen operators with known schemas.
  - Generates comprehensive symbolic shape guards and range constraints (`ShapeEnv`).
- **Non-Strict Mode (`strict=False`)**:
  - Relaxes the requirement for undivided Dynamo tracing, allowing graph breaks and fallback via non-strict dispatch tracing mechanisms [torch/export/_trace.py:32-41]().
  - Useful for models incorporating unsupported Python constructs or dynamic control flow that cannot be strictly statically analyzed.
  - Tracks fake tensors using thread-local non-strict trackers [torch/_subclasses/fake_tensor.py:199-203]().

Sources: [torch/export/_trace.py:32-41](), [torch/export/_trace.py:140-165](), [torch/_subclasses/fake_tensor.py:199-203]()

---

## Key Functions and Classes

| Entity | Location | Role |
| :--- | :--- | :--- |
| `export` | [torch/export/_trace.py:133-133]() | Public API entry point for static graph export. |
| `draft_export` | [torch/export/_draft_export.py:1-20]() | Lightweight experimental export variant. |
| `ExportedProgram` | [torch/export/exported_program.py:116-120]() | Final artifact containing graph, signature, and state. |
| `ExportGraphSignature` | [torch/export/graph_signature.py:64-67]() | Schema describing graph inputs and outputs. |
| `FakeTensorMode` | [torch/_subclasses/fake_tensor.py:40-40]() | Dispatch mode for metadata-only tensor propagation. |
| `ShapeEnv` | [torch/fx/experimental/symbolic_shapes.py:104-109]() | Environment managing symbolic dimensions and constraints. |

Sources: [torch/export/_trace.py:133-133](), [torch/export/exported_program.py:116-120](), [torch/_subclasses/fake_tensor.py:40-40](), [torch/fx/experimental/symbolic_shapes.py:104-109]()

---

