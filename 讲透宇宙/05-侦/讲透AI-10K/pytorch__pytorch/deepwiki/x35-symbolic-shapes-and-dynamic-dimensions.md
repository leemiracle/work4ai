<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Symbolic Shapes and Dynamic Dimensions · fetched 2026-11-19 -->

# Symbolic Shapes and Dynamic Dimensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/distributed/tensor/test_dtensor_export.py](test/distributed/tensor/test_dtensor_export.py)
- [test/dynamo/test_exc.py](test/dynamo/test_exc.py)
- [test/dynamo/test_graph_deduplication.py](test/dynamo/test_graph_deduplication.py)
- [test/dynamo/test_subclasses.py](test/dynamo/test_subclasses.py)
- [test/dynamo/test_unspec.py](test/dynamo/test_unspec.py)
- [test/export/test_draft_export.py](test/export/test_draft_export.py)
- [test/export/test_export.py](test/export/test_export.py)
- [test/export/test_export_logging.py](test/export/test_export_logging.py)
- [test/inductor/pallas_expected_failures/CpuTests.test_index_ops_on_expanded_tensor_cpu](test/inductor/pallas_expected_failures/CpuTests.test_index_ops_on_expanded_tensor_cpu)
- [test/inductor/test_indexing.py](test/inductor/test_indexing.py)
- [test/inductor/test_inplacing_pass.py](test/inductor/test_inplacing_pass.py)
- [test/inductor/test_minifier.py](test/inductor/test_minifier.py)
- [test/inductor/test_strict_numerics.py](test/inductor/test_strict_numerics.py)
- [test/jit/test_recursive_script.py](test/jit/test_recursive_script.py)
- [test/test_dynamic_shapes.py](test/test_dynamic_shapes.py)
- [test/test_fx_experimental.py](test/test_fx_experimental.py)
- [test/test_sympy_utils.py](test/test_sympy_utils.py)
- [torch/_dynamo/decorators.py](torch/_dynamo/decorators.py)
- [torch/_export/non_strict_utils.py](torch/_export/non_strict_utils.py)
- [torch/_inductor/codegen/simd_kernel_features.py](torch/_inductor/codegen/simd_kernel_features.py)
- [torch/_inductor/fx_passes/reinplace.py](torch/_inductor/fx_passes/reinplace.py)
- [torch/_inductor/sizevars.py](torch/_inductor/sizevars.py)
- [torch/_subclasses/_fake_tensor_utils.py](torch/_subclasses/_fake_tensor_utils.py)
- [torch/_subclasses/meta_utils.py](torch/_subclasses/meta_utils.py)
- [torch/distributed/checkpoint/planner.py](torch/distributed/checkpoint/planner.py)
- [torch/distributed/checkpoint/storage.py](torch/distributed/checkpoint/storage.py)
- [torch/export/_draft_export.py](torch/export/_draft_export.py)
- [torch/export/_trace.py](torch/export/_trace.py)
- [torch/fx/experimental/recording.py](torch/fx/experimental/recording.py)
- [torch/fx/experimental/sym_node.py](torch/fx/experimental/sym_node.py)
- [torch/fx/experimental/symbolic_shapes.py](torch/fx/experimental/symbolic_shapes.py)
- [torch/fx/experimental/validator.py](torch/fx/experimental/validator.py)
- [torch/fx/passes/canonicalize.py](torch/fx/passes/canonicalize.py)
- [torch/fx/passes/dialect/common/cse_pass.py](torch/fx/passes/dialect/common/cse_pass.py)
- [torch/fx/passes/graph_manipulation.py](torch/fx/passes/graph_manipulation.py)
- [torch/fx/passes/infra/pass_manager.py](torch/fx/passes/infra/pass_manager.py)
- [torch/fx/passes/pass_manager.py](torch/fx/passes/pass_manager.py)
- [torch/fx/passes/split_module.py](torch/fx/passes/split_module.py)
- [torch/jit/_script.py](torch/jit/_script.py)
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

This page documents the symbolic shapes subsystem: the collection of types, classes, and algorithms that enable PyTorch's compilation stack to represent, reason about, and enforce constraints on tensor dimensions that might be dynamic (vary at runtime). This subsystem is a critical enabler for dynamic shape specialization, export/compile coordination, and guard emission for runtime correctness checks.

Key components covered include:

- Symbolic scalar types: `SymInt`, `SymBool`, `SymFloat`.
- The central `ShapeEnv` symbol registry, constraint tracker, and guard generator.
- Symbolic tensor metadata creation during tracing.
- Constraint specification and checking mechanisms.
- Guard production and the handling of constraint violations.
- Integration with export and compile pipelines for dynamic shape management.

Related pages:  
- [2.3.1 Export API and ExportedProgram]()  
- [2.2.3 Guard System and Recompilation]()  
- [2.3.3 FakeTensorMode and Metadata Propagation]()

Sources: [torch/fx/experimental/symbolic_shapes.py:10-16](), [test/test_dynamic_shapes.py:13-48]()

---

## Core Symbolic Types

The subsystem's foundation is a trio of Python-level scalar types representing symbolic values during tracing:

| Python Type    | Concrete Counterpart | Internal Representation |
| -------------- | --------------------| ----------------------- |
| `torch.SymInt` | `int`               | `sympy.Expr`            |
| `torch.SymFloat` | `float`            | `sympy.Expr`            |
| `torch.SymBool` | `bool`              | `sympy.logic.boolalg.Boolean` |

These types are thin wrappers around an underlying `SymNode` object, which encapsulates the relationship between the symbolic expression and the environment.

### SymNode and Hints
A `SymNode` [torch/fx/experimental/sym_node.py:21-113]() encapsulates:
- `_expr`: The sympy symbolic expression (e.g., `s0`, `s0 + s1`).
- `shape_env`: Reference to the associated `ShapeEnv` managing symbols.
- `pytype`: The Python native type (`int`, `float`, `bool`).
- `_hint`: The concrete value observed from the example input during tracing, used for guiding guard decisions.

This design facilitates transparent symbolic reasoning while still enabling concrete hints to accelerate guard evaluation and optimization decisions.

### Entity Association: Natural Language to Code Space
The following diagram maps symbolic concepts to their specific class implementations in the `torch` and `torch.fx` namespaces.

Natural Language to Code Entity Space: Symbolic Types
```mermaid
graph TD
  subgraph "Python User Space"
    SI["torch.SymInt"]
    SF["torch.SymFloat"]
    SB["torch.SymBool"]
  end

  subgraph "Internal Representation Space"
    SN["SymNode (torch.fx.experimental.sym_node.SymNode)"]
    EXPR["sympy.Expr / sympy.logic.boolalg.Boolean"]
    SE["ShapeEnv (torch.fx.experimental.symbolic_shapes.ShapeEnv)"]
  end

  SI --> SN
  SF --> SN
  SB --> SN
  SN --> EXPR
  SN --> SE
```
Sources: [torch/fx/experimental/symbolic_shapes.py:58-233](), [torch/fx/experimental/sym_node.py:21-113]()

Utility functions for working with these types include:

| Function               | Purpose                                                  |
|------------------------|----------------------------------------------------------|
| `guarding_hint_or_throw(a)` | Returns a concrete hint value for guarding decisions; may throw if hint is missing for unbacked symbols [torch/fx/experimental/symbolic_shapes.py:131-154](). |
| `optimization_hint(a)`  | Returns a concrete hint for optimizations without adding guards [torch/fx/experimental/symbolic_shapes.py:157-172](). |
| `is_concrete_int(a)`   | Checks if a symbolic integer is known to be constant [torch/fx/experimental/symbolic_shapes.py:201]().     |
| `has_symbolic_sizes_strides(t)` | Detects if a tensor has any symbolic dimensions or strides [torch/fx/experimental/symbolic_shapes.py:198](). |

Sources: [torch/fx/experimental/symbolic_shapes.py:58-233](), [torch/fx/experimental/sym_node.py:21-113](), [test/test_dynamic_shapes.py:17-23](), [torch/__init__.py:100-102]()

---

## ShapeEnv: The Central Registry and Symbol Manager

`ShapeEnv` is the core environment managing all symbolic variables during a trace session. It is responsible for allocating symbols, tracking value ranges, and producing guards [torch/fx/experimental/symbolic_shapes.py:200]().

### Primary Interfaces
- `create_symbol(val, source, dynamic_dim, ...)`: Creates a symbolic variable possibly backed by a concrete value.
- `create_symbolic_sizes_strides_storage_offset(tensor, source, symbolic_context)`: Converts tensor metadata into symbolic variables according to a symbolic context [test/test_dynamic_shapes.py:210-216]().
- `produce_guards()`: Emits guard strings for runtime verification of symbolic assumptions.

### Internal State Management
`ShapeEnv` holds collections to track metadata:

| Data Member           | Description                                    |
|-----------------------|------------------------------------------------|
| `guards`              | List of `ShapeGuard` instances representing symbolic comparisons to guard against invalid input changes [torch/_guards.py:62](). |
| `var_to_range`        | Maps symbolic variables to their known value ranges (`ValueRanges` objects) [torch/fx/experimental/symbolic_shapes.py:100-105](). |
| `backed_var_to_val`   | Maps backed symbolic variables to their concrete runtime values. |

Sources: [torch/fx/experimental/symbolic_shapes.py:60-233](), [torch/fx/experimental/sym_node.py:21-113](), [test/test_dynamic_shapes.py:38,225-231](), [torch/_dynamo/output_graph.py:78-85]()

---

## Dimension Dynamism Classification: `DimDynamic`

The enum `DimDynamic` [torch/fx/experimental/symbolic_shapes.py:32]() controls how each tensor dimension is symbolified:

| Value       | Description                                                                                   |
|-------------|------------------------------------------------------------------------------------------------|
| `DUCK`      | Duck-type specialization: attempt to share an existing symbol when dimension sizes match; otherwise allocate a new one. |
| `DYNAMIC`   | Always allocate a fresh "backed" symbolic variable with no reuse; dimension is fully dynamic.  |
| `STATIC`    | Dimension treated as static (concrete integer). No symbol allocated; value used directly.     |

Sources: [torch/fx/experimental/symbolic_shapes.py:28](), [test/test_dynamic_shapes.py:186,228](), [torch/_dynamo/eval_frame.py:106-109]()

---

## Symbolic Contexts

Per-tensor dimension configuration is encapsulated in symbolic contexts [torch/fx/experimental/symbolic_shapes.py:108]():

| Class                   | Usage                                        |
|-------------------------|----------------------------------------------|
| `StatelessSymbolicContext` | Indicates `DimDynamic` per dimension and optional range constraints [test/test_dynamic_shapes.py:213-215](). |
| `StatefulSymbolicContext`   | Used at re-tracing to bind existing symbols to specified dimensions.           |
| `SymIntSymbolicContext`     | Wraps pre-existing `SymInt` for scalar contexts (e.g., traced integer inputs). |

Sources: [torch/fx/experimental/symbolic_shapes.py:215-220](), [test/test_dynamic_shapes.py:39-40,194-196]()

---

## Backed vs Unbacked Symbolic Variables

The system distinguishes between symbols derived from inputs vs. those derived from data:

| Category  | How Created                                   | Concrete Hint | Guard Strategy                                |
|-----------|----------------------------------------------|--------------|----------------------------------------------|
| **Backed**| Created from tensor metadata (shapes, strides) at trace time. | Yes, recorded in `backed_var_to_val`. | Guarded statically with equality or range guards. |
| **Unbacked**| Created from data-dependent operations (e.g., `tensor.item()` call). | No hint available. | Static guards disallowed; instead, runtime assertions inserted dynamically. |

Attempting to generate static guards on unbacked symbols raises `GuardOnDataDependentSymNode` [torch/fx/experimental/symbolic_shapes.py:175-180]() as it may lead to incorrect specialization.

Sources: [torch/fx/experimental/symbolic_shapes.py:168-233](), [torch/fx/experimental/sym_node.py:148-164](), [test/test_dynamic_shapes.py:35-36](), [torch/_dynamo/convert_frame.py:73-76]()

---

## Guard Generation and Constraint Violation

During tracing, symbolic comparisons on symbolic scalars yield `ShapeGuard` instances.

### Guard Lifecycle
1. **Tracing**: Boolean comparisons involving `SymInt` or `SymBool` are intercepted.
2. **Recording**: `ShapeEnv` records the comparison as a `ShapeGuard` or updates `ValueRanges`.
3. **Production**: `ShapeEnv.produce_guards()` generates Python code snippets for runtime verification.
4. **Execution**: The `RootGuardManager` [torch/_dynamo/output_graph.py:204]() and `GuardManager` [torch/_dynamo/guards.py:64]() execute these checks.

### Entity Association: Data Flow for Guard Production
The following diagram maps the data flow from tracing comparisons to the C++ and Python guard managers.

Tracing to Guard Execution Flow
```mermaid
graph TD
  subgraph "Tracing Phase"
    OP["Symbolic Comparison (s0 > 5)"]
    SE["ShapeEnv (torch.fx.experimental.symbolic_shapes.ShapeEnv)"]
    SG["ShapeGuard (torch._guards.ShapeGuard)"]
  end

  subgraph "Compilation Phase"
    PG["ShapeEnv.produce_guards()"]
    GB["GuardBuilder (torch._dynamo.guards.GuardBuilder)"]
  end

  subgraph "Runtime Phase"
    RGM["RootGuardManager (torch._C._dynamo.guards.RootGuardManager)"]
    GM["GuardManager (torch._C._dynamo.guards.GuardManager)"]
  end

  OP --> SE
  SE --> SG
  SG --> PG
  PG --> GB
  GB --> RGM
  RGM --> GM
```
Sources: [torch/fx/experimental/symbolic_shapes.py:60-184](), [torch/fx/experimental/sym_node.py:170-182](), [torch/_dynamo/guards.py:46-77]()

**ConstraintViolationError** [torch/fx/experimental/symbolic_shapes.py:74]() is raised if runtime inputs violate constraints specified during export or if model control flow branches on a dynamic symbol.

Sources: [torch/fx/experimental/symbolic_shapes.py:60-184](), [torch/fx/experimental/sym_node.py:170-182](), [test/test_dynamic_shapes.py:24-43](), [torch/_dynamo/guards.py:46-77](), [torch/csrc/dynamo/guards.cpp:177-194]()

---

## Symbolic Specifications and `IntVar`

The `torch.fx.experimental.dynamic_spec` module enables defining symbolic shape constraints declaratively.

The core class is `IntVar`, a subclass of `SymInt`, representing dynamically parameterized symbolic integers. This mechanism enables specifying ahead-of-time constraints on input shapes for `torch.export`.

Sources: [torch/fx/experimental/dynamic_spec.py:1-205](), [test/dynamo/test_dynamic_spec.py:52-171](), [torch/fx/experimental/symbolic_shapes.py:115]()

---

## Integration in Export and Compile Pipelines

The symbolic shapes subsystem integrates with the stack as follows:

- **torch.export()**: Wraps inputs in `FakeTensorMode` [torch/_subclasses/fake_tensor.py]() with a `ShapeEnv` to generate symbolic metadata.
- **torch.compile()**: Uses symbolic reasoning via Dynamo to track dynamic input shapes and insert runtime guards [torch/_dynamo/output_graph.py:7-8]().
- **AOT Autograd**: Propagates symbolic shapes through forward and backward graphs.
- **TorchInductor**: Uses symbolic expressions for indexing and kernel dimension calculation [test/inductor/test_torchinductor_dynamic_shapes.py:1-150]().

Sources: [torch/_dynamo/output_graph.py:7-8](), [test/inductor/test_torchinductor_dynamic_shapes.py:1-150]()

---

## Summary Table of Core Types and Responsibilities

| Name          | Location | Role |
|---------------|----------|------|
| `ShapeEnv`    | `torch/fx/experimental/symbolic_shapes.py` | Environment managing symbolic variables, ranges, and guards. |
| `SymNode`     | `torch/fx/experimental/sym_node.py` | Implementation backing symbolic scalar types with sympy expressions. |
| `SymInt`, `SymBool`, `SymFloat` | `torch/__init__.py` | Types representing symbolic scalars in Python. |
| `DimDynamic`  | `torch/fx/experimental/symbolic_shapes.py` | Dimension dynamism classification enum (DUCK, DYNAMIC, STATIC). |
| `StatelessSymbolicContext` | `torch/fx/experimental/symbolic_shapes.py` | Configuration for symbolic size/stride creation. |
| `GuardManager` | `torch/_dynamo/guards.py` | C++-backed manager for executing runtime guards. |
| `IntVar`      | `torch/fx/experimental/dynamic_spec.py` | Specification-time symbolic integer variable for export. |

Sources: [torch/fx/experimental/symbolic_shapes.py:1-216](), [torch/fx/experimental/sym_node.py:21-113](), [torch/__init__.py:80-115](), [torch/_dynamo/guards.py:46-77](), [torch/fx/experimental/dynamic_spec.py:1-205]()

---

