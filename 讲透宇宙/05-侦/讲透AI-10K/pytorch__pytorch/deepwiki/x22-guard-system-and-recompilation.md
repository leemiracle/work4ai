<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Guard System and Recompilation · fetched 2026-11-19 -->

# Guard System and Recompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/redirects.py](docs/source/redirects.py)
- [docs/source/user_guide/torch_compiler/advanced.md](docs/source/user_guide/torch_compiler/advanced.md)
- [docs/source/user_guide/torch_compiler/torch.compiler_aot_compile.md](docs/source/user_guide/torch_compiler/torch.compiler_aot_compile.md)
- [docs/source/user_guide/torch_compiler/torch.compiler_complex_number_support.md](docs/source/user_guide/torch_compiler/torch.compiler_complex_number_support.md)
- [test/dynamo/test_aot_compile.py](test/dynamo/test_aot_compile.py)
- [test/dynamo/test_bytecode_utils.py](test/dynamo/test_bytecode_utils.py)
- [test/dynamo/test_decorators.py](test/dynamo/test_decorators.py)
- [test/dynamo/test_flat_apply.py](test/dynamo/test_flat_apply.py)
- [test/dynamo/test_guard_manager.py](test/dynamo/test_guard_manager.py)
- [test/dynamo/test_guard_serialization.py](test/dynamo/test_guard_serialization.py)
- [test/dynamo/test_package.py](test/dynamo/test_package.py)
- [test/dynamo/test_precompile_package.py](test/dynamo/test_precompile_package.py)
- [test/dynamo/test_python_autograd.py](test/dynamo/test_python_autograd.py)
- [test/dynamo/test_recompiles.py](test/dynamo/test_recompiles.py)
- [test/dynamo/test_regional_inductor_config.py](test/dynamo/test_regional_inductor_config.py)
- [test/dynamo/test_skip_non_tensor.py](test/dynamo/test_skip_non_tensor.py)
- [test/dynamo/test_view.py](test/dynamo/test_view.py)
- [test/higher_order_ops/test_invoke_subgraph.py](test/higher_order_ops/test_invoke_subgraph.py)
- [tools/experimental/torchfuzz/operators/gather.py](tools/experimental/torchfuzz/operators/gather.py)
- [tools/experimental/torchfuzz/operators/index_select.py](tools/experimental/torchfuzz/operators/index_select.py)
- [torch/_C/_dynamo/guards.pyi](torch/_C/_dynamo/guards.pyi)
- [torch/_dynamo/aot_compile.py](torch/_dynamo/aot_compile.py)
- [torch/_dynamo/bytecode_transformation.py](torch/_dynamo/bytecode_transformation.py)
- [torch/_dynamo/graph_utils.py](torch/_dynamo/graph_utils.py)
- [torch/_dynamo/guards.py](torch/_dynamo/guards.py)
- [torch/_dynamo/package.py](torch/_dynamo/package.py)
- [torch/_dynamo/precompile_package.py](torch/_dynamo/precompile_package.py)
- [torch/_dynamo/source.py](torch/_dynamo/source.py)
- [torch/_dynamo/variables/invoke_subgraph.py](torch/_dynamo/variables/invoke_subgraph.py)
- [torch/_guards.py](torch/_guards.py)
- [torch/_higher_order_ops/flat_apply.py](torch/_higher_order_ops/flat_apply.py)
- [torch/_higher_order_ops/invoke_subgraph.py](torch/_higher_order_ops/invoke_subgraph.py)
- [torch/compiler/__init__.py](torch/compiler/__init__.py)
- [torch/csrc/dynamo/guards.cpp](torch/csrc/dynamo/guards.cpp)
- [torch/fx/passes/_tensorify_python_scalars.py](torch/fx/passes/_tensorify_python_scalars.py)

</details>



## Purpose and Scope

The Guard System in PyTorch's TorchDynamo is a critical runtime mechanism that enforces the validity of assumptions made during graph capture and compilation. Guards are runtime predicates that, when checked at execution time, verify whether cached compiled code can be safely reused or if recompilation is required due to changes in program state, tensor metadata, or environment. This page systematically documents how guards are generated, structured, evaluated, serialized, and how their failure leads to recompilation and cache misses.

This documentation details:
- The generation of guards during symbolic tracing and variable tracking.
- The representation and organization of guards in the Python and C++ `GuardManager` hierarchy.
- The runtime evaluation of guards, including tensor metadata checks and shape constraints.
- Guard serialization and precompilation support for ahead-of-time loading.
- Failure reporting and how guard invalidation triggers recompilation and cache misses.
- Optimization strategies for efficient guard evaluation.

Sources: [torch/_dynamo/output_graph.py:1-20](), [torch/_dynamo/guards.py:1-16](), [torch/csrc/dynamo/guards.cpp:129-163]()

---

## Guard Fundamentals

### What Are Guards?

Guards are Boolean conditions inserted at the entry of compiled functions to verify that execution assumptions remain valid. These ensure that compiled graphs yield results consistent with eager execution even when program state changes (e.g., tensor shapes, types, control flow).

A guard set corresponds to a compiled graph and all guards must pass to reuse the cached compiled code. Any guard failure causes the compiled code to be invalidated and triggers recompilation.

Typical guard conditions include:
- Tensor identity, dtype, device, shape, strides, and `requires_grad` flags.
- Object identity (using `id()`).
- Type checks (ensuring an object's class matches expectations).
- Equality on constants.
- Dictionary versioning as a fast check for dict mutations.

These guards verify that the environment and inputs remain equivalent to their state during compilation [torch/_dynamo/guards.py:1-16](), [torch/csrc/dynamo/guards.cpp:141-163]().

Sources: [torch/_dynamo/guards.py:1-16](), [torch/csrc/dynamo/guards.cpp:141-163]()

---

### Guard Generation Flow

The creation of guards is deeply integrated into symbolic execution and variable tracking during TorchDynamo tracing. The flow passes through multiple abstraction layers:

Diagram: Dynamo Guard Generation Pipeline
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Tracing["Tracing / Symbolic Execution"]
        VariableTracking["Variable Tracking"]
        GuardBuilderInvoking["GuardBuilder Invocation"]
        GuardStorage["Guard Storage in OutputGraph"]
        RuntimeValidation["Runtime Guard Evaluation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        InstructionTranslator["torch._dynamo.symbolic_convert.InstructionTranslator"]
        VariableBuilder["torch._dynamo.variables.builder.VariableBuilder"]
        SourceEntities["torch._guards.Source"]
        GuardBuilder["torch._guards.GuardBuilderBase"]
        OutputGraphGuards["torch._dynamo.output_graph.OutputGraph.guards"]
        RootGuardManager["torch::dynamo::RootGuardManager"]
    end

    Tracing --> InstructionTranslator
    InstructionTranslator --> VariableBuilder
    VariableBuilder --> SourceEntities
    SourceEntities --> GuardBuilder
    GuardBuilder --> OutputGraphGuards
    OutputGraphGuards --> RootGuardManager
    RuntimeValidation --> RootGuardManager
```
Sources: [torch/_dynamo/output_graph.py:5-20](), [torch/_dynamo/guards.py:50-89]()

**Explanation:**
- `InstructionTranslator` analyzes Python bytecode frames and translates instructions to symbolic variables [torch/_dynamo/symbolic_convert.py:46-50]().
- `VariableBuilder` wraps values with metadata, associating them with `Source` objects representing origins [torch/_dynamo/guards.py:84-95]().
- `Source` instances describe how to reconstruct values and generate appropriate guards [torch/_dynamo/guards.py:78-89]().
- `GuardBuilder` is invoked to construct concrete guard predicates for these `Source` values [torch/_guards.py:101-105]().
- The generated guards are stored in an `OutputGraph`'s `guards` list [torch/_dynamo/guards.py:69-77]().
- At runtime, the C++ `RootGuardManager` validates these guards before executing cached compiled code [torch/csrc/dynamo/guards.cpp:1-50]().

Sources: [torch/_dynamo/output_graph.py:5-20](), [torch/_dynamo/guards.py:50-89](), [torch/csrc/dynamo/guards.cpp:1-50]()

---

### Sources: Tracking Value Origins

A `Source` represents the origin of a value used for guard reasoning and code reconstruction [torch/_guards.py:104-105](). They form hierarchical trees describing how a value is accessed or derived.

Common `Source` subclasses include:
- `LocalSource`: Represents a local variable or function parameter [torch/_dynamo/source.py:158]().
- `GlobalSource`: Represents a global variable access [torch/_dynamo/source.py:152]().
- `AttrSource`: Represents access to an attribute of an object (e.g., `.weight`) [torch/_dynamo/source.py:130]().
- `GetItemSource`: Represents indexing operations, e.g., `obj[key]` [torch/_dynamo/source.py:151]().
- `TensorPropertySource`: Tracking specific tensor properties like size or shape [torch/_dynamo/source.py:94]().
- `NNModuleSource`: Specialized tracking to handle `nn.Module` instances [torch/_dynamo/source.py:160]().

Sources enable the guard system to reconstruct the value's origin and to instrument precise guards for correctness.

Sources: [torch/_dynamo/source.py:130-177](), [torch/_guards.py:104-105]()

---

## Guard Types and Structure

### Guard Predicates

Guards embody predicates that affirm certain conditions about guarded values. These predicates are created by `GuardBuilder` and are finally implemented as `LeafGuard` objects in C++ for efficient evaluation.

Representative guard predicates:

| Predicate Name                 | Description                                                                                  | Implementation Reference          |
|-------------------------------|----------------------------------------------------------------------------------------------|----------------------------------|
| `check_obj_id`                | Tests if Python `id(obj)` matches expected id.                                              | [torch/_dynamo/guards.py:51]()    |
| `check_type_id`               | Tests if Python `type(obj)` matches expected type object.                                   | [torch/_dynamo/guards.py:52]()    |
| `dict_version`                | Uses CPython dictionary version number to detect mutations efficiently.                      | [torch/_dynamo/guards.py:55]()    |
| `install_symbolic_shape_guard`| Checks symbolic shape constraints to validate dynamic shape conditions.                    | [torch/_dynamo/guards.py:68]()    |
| `install_no_tensor_aliasing_guard` | Ensures no aliasing occurs between tensors to maintain correctness.                      | [torch/_dynamo/guards.py:65]()    |
| `GlobalStateGuard`            | Guards global PyTorch states like grad mode and default dtype.                               | [torch/_dynamo/guards.py:153]() |

Each guard is associated with a `GuardSource` and is part of a hierarchy modeling the input object tree.

Sources: [torch/_dynamo/guards.py:50-77](), [torch/csrc/dynamo/guards.cpp:177-208]()

---

### Hierarchical Guard Manager Structure

The runtime guard checking is implemented in a tree structure of guard managers and guards in C++ [torch/_dynamo/guards.py:50-77](). The main components are:

- **RootGuardManager**: The root manager that corresponds to the entire guarded environment (frame locals/globals) [torch/_dynamo/guards.py:72]().
- **GuardManager**: Represents guards for a single object at some source location [torch/_dynamo/guards.py:64]().
- **LeafGuard**: Concrete guard checks such as identity or value equality [torch/_dynamo/guards.py:69]().
- **GuardAccessor**: Accessor types that descend from an object to a member or element, e.g., `GetAttrGuardAccessor`, `TupleGetItemGuardAccessor` [torch/_dynamo/guards.py:60-73]().

Diagram: Guard Manager Architecture
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Root["RootGuardManager"]
        GuardMgr["GuardManager"]
        LeafGuardNode["LeafGuard"]
        AccessorNode["GuardAccessor"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RootCpp["torch::dynamo::RootGuardManager"]
        GuardMgrCpp["torch::dynamo::GuardManager"]
        LeafGuardCpp["torch::dynamo::LeafGuard"]
        GetAttrCpp["GetAttrGuardAccessor"]
        TupleGetItemCpp["TupleGetItemGuardAccessor"]
    end

    Root --> RootCpp
    GuardMgr --> GuardMgrCpp
    LeafGuardNode --> LeafGuardCpp
    AccessorNode --> GetAttrCpp
    AccessorNode --> TupleGetItemCpp
```
Sources: [torch/_dynamo/guards.py:50-77](), [torch/csrc/dynamo/guards.cpp:1-50]()

This structured approach enables efficient hierarchical validation of complex guard sets with nested object graphs.

Sources: [torch/_dynamo/guards.py:50-77](), [torch/csrc/dynamo/guards.cpp:1-50]()

---

## Guard Checking and Recompilation

### Runtime Guard Validation Flow

At runtime, when a compiled function is invoked, the guard system checks all guards against the current input state before executing cached compiled code:

1. **Locals and Globals Captured:**
   The `RootGuardManager` receives the current frame's locals and globals.

2. **Traversing Guard Tree:**
   The `RootGuardManager` recursively traverses `GuardManager` nodes and invokes `LeafGuard` checks. Accessors extract child objects during traversal.

3. **Tensor Metadata Checks:**
   Specialized `TensorCheck` objects validate tensor dispatch keys, dtype, device index, requires_grad, and optionally symbolic dynamic dim information [torch/csrc/dynamo/guards.cpp:211-216]().

4. **Symbolic Shape Guards:**
   Complex symbolic shape constraints are validated using `ShapeEnv` to ensure dynamic shapes conform to expected symbolic constraints [torch/fx/experimental/symbolic_shapes.py:113-119]().

5. **Global State Guards:**
   Checks on global PyTorch state variables such as grad enabled and default dtype.

6. **Guard Failures:**
   If any guard fails, the entire guard validation returns false, causing Dynamo to trigger recompilation [torch/_dynamo/guards.py:175-186]().

Sources: [torch/csrc/dynamo/guards.cpp:211-216](), [torch/_dynamo/guards.py:175-186](), [torch/fx/experimental/symbolic_shapes.py:113-119]()

---

### Guard Failure Reporting and Recompilation Trigger

- On guard failure, a `GuardFail` object tracks the failure reason [torch/_dynamo/guards.py:183]().
- Detailed debug info including the failed guard condition are collected for diagnostics [torch/_dynamo/guards.py:63]().
- The current cache entry is invalidated, and Dynamo searches the list of compiled cache entries for another that matches.
- If no valid cache exists, recompilation occurs to produce a new specialized graph [torch/_dynamo/convert_frame.py:47-50]().
- Recompilation limits are enforced via `recompile_limit` to prevent excessive compilation [torch/_dynamo/config.py:1-50]().

Sources: [torch/_dynamo/guards.py:63](), [torch/_dynamo/guards.py:175-186](), [torch/_dynamo/convert_frame.py:47-50]()

---

### Compilation Cache and Cache Misses

Dynamo maintains a cache of `CacheEntry` objects for each code object [torch/_dynamo/guards.py:179]().

- At runtime, Dynamo tests each cache entry's guard set using `RootGuardManager`.
- On the first cache entry whose guards all pass, the cached compiled code is executed.
- If no entry matches, a cache miss occurs, prompting compilation via `ConvertFrame` [torch/_dynamo/convert_frame.py:47-50]().
- The number of recompilations is tracked; exceeding `recompile_limit` triggers a fallback to eager execution or a warning.

Sources: [torch/_dynamo/guards.py:179-186](), [torch/_dynamo/convert_frame.py:47-50]()

---

## Guard Serialization and Precompilation

To support ahead-of-time compilation, caching across process boundaries, and precompiled execution artifact packaging, the guard system supports guard serialization and precompilation infrastructure [torch/_dynamo/precompile_package.py:1-24](), [test/dynamo/test_guard_serialization.py:30-44]().

- **Guard Serialization:** Guards and their associated `GuardManager` trees can be serialized alongside compiled artifacts via `GuardsStatePickler` and `pickle_guards_state` [test/dynamo/test_guard_serialization.py:31-37](). This allows saved models or precompiled graph packages (`CompilePackage`) to restore guard checks without re-running Python tracing.
- **Precompilation Driver:** Utilities in `torch/_dynamo/precompile_package.py` manage capture configuration, guard filters (`default_guard_filter_fn`), and bundling of autograd and inductor caches for ahead-of-time runtime distribution [torch/_dynamo/precompile_package.py:82-131]().

Sources: [torch/_dynamo/precompile_package.py:1-131](), [test/dynamo/test_guard_serialization.py:30-44]()

---

## Optimization: Version-Based and Tag-Safe Guards

To minimize overhead and improve guard evaluation speed, several optimizations exist:

- **`dict_version`:** Uses CPython dictionary internal version numbers to quickly detect dictionary mutations, allowing skipping deep rechecks if versions remain unchanged [torch/_dynamo/guards.py:55]().

- **Type MRO Guards:** Instead of checking every base class, `TypeMROGuardAccessor` ensures the method resolution order (MRO) is unchanged [torch/_dynamo/guards.py:76]().

- **Leaf Guard Deduplication:** When adding guards, the system skips adding duplicates to the manager [torch/csrc/dynamo/guards.cpp:144-149]().

- **Symbolic Shape Hints:** Helper classes like `_ShapeGuardsHelper` provide concrete hints for symbolic values to avoid unnecessary symbolic reasoning when possible [torch/fx/experimental/symbolic_shapes.py:113-116]().

Sources: [torch/_dynamo/guards.py:55-76](), [torch/csrc/dynamo/guards.cpp:144-149](), [torch/fx/experimental/symbolic_shapes.py:113-116]()

---

## Debugging and Observability

### Recompilation Logging

Detailed logs of guard failures including the `Source` origin and failure condition allow users to diagnose recompilation causes. This logging is controlled via structured artifact loggers.

### Guard Inspection Tools

- **`GuardDebugInfo`:** A structure that bundles detailed results about guard checks [torch/_dynamo/guards.py:63]().

- **`set_guard_error_hook`:** A hook function that users can register to be invoked on every guard failure to trigger custom debugging or diagnostics [torch/_dynamo/guards.py:128]().

- **`guard_failures`:** Utility to retrieve and inspect why a frame failed guards and triggered recompilation [torch/_dynamo/utils.py:196]().

Sources: [torch/_dynamo/guards.py:63](), [torch/_dynamo/guards.py:128](), [torch/_dynamo/utils.py:196]()

---

## Summary Diagram: From Natural Language Guards to Code Entities and Runtime

Diagram: Guard System End-to-End Architecture
```mermaid
flowchart LR
  subgraph TracingPhase["Tracing Phase (Python Symbolic Execution)"]
    IT["InstructionTranslator"]
    VB["VariableBuilder"]
    Src["Source instances"]
    GB["GuardBuilder"]
    OG["OutputGraphGuards"]
  end

  subgraph RuntimeValidationPhase["Runtime Validation Phase (C++ GuardManager)"]
    RGM["RootGuardManager"]
    GM["GuardManager"]
    LG["LeafGuard"]
    GA["GuardAccessor"]
    TC["TensorCheck"]
    SG["ShapeEnv"]
  end

  IT --> VB
  VB --> Src
  Src --> GB
  GB --> OG
  OG --> RGM
  RGM --> GM
  GM --> GA
  GA --> LG
  LG --> TC
  LG --> SG
```
Sources: [torch/_dynamo/guards.py:50-77](), [torch/csrc/dynamo/guards.cpp:1-50]()

---

