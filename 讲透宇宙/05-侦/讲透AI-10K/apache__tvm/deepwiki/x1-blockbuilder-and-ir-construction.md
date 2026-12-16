<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · extra page BlockBuilder and IR Construction · fetched 2026-11-19 -->

# BlockBuilder and IR Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/relax/block_builder.h](include/tvm/relax/block_builder.h)
- [python/tvm/__init__.py](python/tvm/__init__.py)
- [python/tvm/relax/block_builder.py](python/tvm/relax/block_builder.py)
- [python/tvm/relax/op/base.py](python/tvm/relax/op/base.py)
- [python/tvm/relax/script/ir_builder/op.py](python/tvm/relax/script/ir_builder/op.py)
- [python/tvm/relax/utils.py](python/tvm/relax/utils.py)
- [python/tvm/runtime/__init__.py](python/tvm/runtime/__init__.py)
- [python/tvm/s_tir/script/ir_builder/ir.py](python/tvm/s_tir/script/ir_builder/ir.py)
- [python/tvm/te/__init__.py](python/tvm/te/__init__.py)
- [python/tvm/te/operation.py](python/tvm/te/operation.py)
- [python/tvm/te/tensor.py](python/tvm/te/tensor.py)
- [src/relax/ir/block_builder.cc](src/relax/ir/block_builder.cc)
- [src/relax/op/op.cc](src/relax/op/op.cc)
- [tests/python/relax/test_blockbuilder_core.py](tests/python/relax/test_blockbuilder_core.py)
- [tests/python/relax/test_blockbuilder_emit_te.py](tests/python/relax/test_blockbuilder_emit_te.py)
- [tests/python/relax/test_op_misc.py](tests/python/relax/test_op_misc.py)
- [tests/python/te/test_te_tensor.py](tests/python/te/test_te_tensor.py)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details of `relax.BlockBuilder`, binding emission, expression normalization, and Tensor Expression (TE) integration within TVM's Relax graph IR. The `BlockBuilder` provides the programmatic infrastructure for constructing Relax ASTs, managing lexical/dataflow scoping, normalizing bindings, and integrating low-level schedulable TIR computations via `emit_te` and `call_tir`.

---

## 1. `BlockBuilder` Architecture and Scope Management

The Relax `BlockBuilder` is implemented across a C++ core backend (`[src/relax/ir/block_builder.cc:62-184]()`, `[include/tvm/relax/block_builder.h]()`) and a Python developer-facing wrapper (`[python/tvm/relax/block_builder.py:38-153]()`). 

The C++ implementation splits responsibilities into two internal classes:
- **`BlockBuilderImpl`**: Manages global context (`IRModule`), scope stacks, variable definition tables, and block state with no normalization logic (`[src/relax/ir/block_builder.cc:62-184]()`).
- **`BlockBuilderImplWithNormalize`**: Subclasses `BlockBuilderImpl` to handle automatic type inference, struct info derivation, and variable normalization upon binding emission.

### Scope and Context Stack

The builder maintains two primary stacks during IR construction:
1. **Function Stack (`_func_stack`)**: Tracks active functions being constructed, their parameters, attributes, and collected binding blocks (`[python/tvm/relax/block_builder.py:38-60]()`).
2. **Block and Scope Stack (`block_stack_`, `scope_stack_`)**: Manages nested binding blocks (regular vs. dataflow) and lexical variable visibility (`[src/relax/ir/block_builder.cc:152-192]()`).

| Scope Class / Method | Role & Description |
| :--- | :--- |
| `rx.BlockBuilder` | Main entry object holding the target `IRModule` and building state (`[python/tvm/relax/block_builder.py:106-153]()`). |
| `FunctionScope` | Context manager that initializes parameters and finalizes function emission (`[python/tvm/relax/block_builder.py:38-60]()`). |
| `DataflowScope` | Context manager that opens a `DataflowBlock` where intermediate non-global bindings reside (`[python/tvm/relax/block_builder.py:64-80]()`). |
| `begin_scope()` / `end_scope()` | Manages lexical variables and shape parameters (`[src/relax/ir/block_builder.cc:162-176]()`). |

Title: BlockBuilder Scope Stack and Execution Flow
```mermaid
graph TD
    BB[BlockBuilder] --> FS["FunctionScope (with bb.function)"]
    FS --> BS["begin_scope(params)"]
    BS --> BB_Block["_begin_binding_block()"]
    BB_Block --> DF["DataflowScope (with bb.dataflow)"]
    DF --> Emit["bb.emit(...) / bb.emit_output(...)"]
    Emit --> EndDF["_end_block() -> DataflowBlock"]
    EndDF --> EmitOut["bb.emit_func_output(...)"]
    EmitOut --> Finalize["bb.finalize() -> IRModule"]
```
Sources: `[src/relax/ir/block_builder.cc:62-184](), [python/tvm/relax/block_builder.py:38-153]()`

---

## 2. Emitting Bindings and Expression Normalization

When expressions are constructed programmatically, they must be wrapped into bindings (`VarBinding`) inside a `BindingBlock` or `DataflowBlock`. The `emit()` method takes a Relax expression, normalizes it, assigns a unique variable name (`lv`, `lv1`, `gv`, etc.), and appends it to the active block (`[python/tvm/relax/block_builder.py:172-197]()`, `[tests/python/relax/test_blockbuilder_core.py:46-70]()`).

### Normalization Pipeline

Normalization enforces the following invariants:
1. **Struct Info Inference**: Every emitted expression is evaluated to compute its `StructInfo` (e.g., `TensorStructInfo`, `ShapeStructInfo`, `TupleStructInfo`).
2. **Variable Uniqueness**: All bound variables are registered in the current scope to prevent shadowing or duplicate bindings.
3. **Dataflow Restrictions**: Within a `DataflowBlock`, bindings can reference local variables (`lv`) freely, but global variables or function outputs crossing out of the block must be explicitly emitted using `emit_output()`.

| Operation | Target Block Type | Variable Prefix | Purpose |
| :--- | :--- | :--- | :--- |
| `bb.emit(expr)` | Any active block | `lv` (local variable) | Emits an intermediate computation. |
| `bb.emit_output(expr)` | `DataflowBlock` | `gv` or `lv` | Exposes a dataflow result outside the block. |
| `bb.emit_func_output(expr)` | Function body | N/A | Sets the return value of the `relax.Function`. |

Sources: `[python/tvm/relax/block_builder.py:172-197](), [tests/python/relax/test_blockbuilder_core.py:46-111]()`

---

## 3. Tensor Expression (TE) Integration and `emit_te`

To bridge high-level Relax operators with low-level Tensor Expression (TE) kernels, `BlockBuilder` provides `emit_te`. This utility allows users to write compute declarations using `tvm.te` and automatically lowers them into a destination-passing `relax.call_tir` invocation (`[python/tvm/relax/utils.py:137-192](), [python/tvm/te/operation.py:63-144]()`).

### Data Flow of `emit_te`

When `emit_te(te_func, *args, **kwargs)` is invoked:
1. **Argument Translation**: Relax expressions and symbolic shapes in `args` are translated into TE tensors and TIR variables via `gen_call_tir_inputs` (`[python/tvm/relax/utils.py:137-192]`).
2. **TE Computation**: The user-supplied `te_func` runs, producing one or more `te.Tensor` objects (`[python/tvm/te/operation.py:63-144]()`).
3. **TIR Function Generation**: TVM generates a schedulable TIR `tvm_tirx.tirx.Function` corresponding to the TE compute graph (`[python/tvm/relax/utils.py:137-192]()`).
4. **Module Registration**: The generated TIR function is added to the active `IRModule` using `BlockBuilder.add_func()`.
5. **Call Emission**: A `relax.call_tir` node referencing the new TIR `GlobalVar` is emitted into the active block (`[python/tvm/relax/op/base.py:124-142]()`).

Title: emit_te and TIR Lowering Pipeline
```mermaid
graph TD
    EmitTE["emit_te(te_add, x, y)"] --> GenInputs["gen_call_tir_inputs(x, y)"]
    GenInputs --> TECompute["te_add(tensor_x, tensor_y) -> te.Tensor"]
    TECompute --> CreateFunc["create_function(te_tensors) -> tirx.Function"]
    CreateFunc --> AddFunc["bb.add_func(tir_func, name_hint) -> GlobalVar"]
    AddFunc --> EmitCall["relax.call_tir(gvar, [x, y], ty_args=...)"]
    EmitCall --> FinalBlock["Emitted VarBinding in BindingBlock"]
```
Sources: `[python/tvm/relax/utils.py:137-192](), [python/tvm/te/operation.py:63-144](), [python/tvm/relax/op/base.py:124-142]()`

---

## 4. Programmatic IR Construction Workflow

Below is an end-to-end programmatic construction example demonstrating `BlockBuilder`, dataflow blocks, `emit`, and `emit_func_output` without relying on TVMScript (`[tests/python/relax/test_blockbuilder_core.py:87-111]()`).

```python
import tvm
from tvm import relax as rx
from tvm import te, topi
from tvm_tirx.script import tirx as T

def test_programmatic_construction():
    m = T.dynamic("m", "int64")
    n = T.dynamic("n", "int64")
    x = rx.Var("x", rx.TensorType([m, n], "float16"))
    y = rx.Var("y", rx.TensorType([n], "float16"))
    bb = rx.BlockBuilder()

    with bb.function("func", [x, y]):
        with bb.dataflow():
            lv0 = bb.emit(rx.op.add(x, y))
            lv1 = bb.emit(rx.op.multiply(lv0, y))
            gv0 = bb.emit_output(lv1)
        bb.emit_func_output(gv0)

    mod = bb.finalize()
```

Sources: `[tests/python/relax/test_blockbuilder_core.py:87-111]()`

---

