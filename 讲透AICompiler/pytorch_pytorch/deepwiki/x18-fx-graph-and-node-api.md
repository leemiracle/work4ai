<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page FX Graph and Node API · fetched 2026-11-17 -->

# FX Graph and Node API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/distributed/tensor/test_compile_on_one_rank.py](test/distributed/tensor/test_compile_on_one_rank.py)
- [test/dynamo/test_exc.py](test/dynamo/test_exc.py)
- [test/expect/TestFXAPIBackwardCompatibility.test_class_member_back_compat-fx_backcompat_class_members.expect](test/expect/TestFXAPIBackwardCompatibility.test_class_member_back_compat-fx_backcompat_class_members.expect)
- [test/expect/TestFXAPIBackwardCompatibility.test_function_back_compat-fx_backcompat_function_signatures.expect](test/expect/TestFXAPIBackwardCompatibility.test_function_back_compat-fx_backcompat_function_signatures.expect)
- [test/functorch/test_memory_efficient_fusion.py](test/functorch/test_memory_efficient_fusion.py)
- [test/inductor/pallas_expected_failures/CpuTests.test_index_ops_on_expanded_tensor_cpu](test/inductor/pallas_expected_failures/CpuTests.test_index_ops_on_expanded_tensor_cpu)
- [test/inductor/test_cuda_repro.py](test/inductor/test_cuda_repro.py)
- [test/inductor/test_inductor_freezing.py](test/inductor/test_inductor_freezing.py)
- [test/inductor/test_inplacing_pass.py](test/inductor/test_inplacing_pass.py)
- [test/jit/test_recursive_script.py](test/jit/test_recursive_script.py)
- [test/test_fx.py](test/test_fx.py)
- [test/test_fx_experimental.py](test/test_fx_experimental.py)
- [torch/_export/passes/add_runtime_assertions_for_constraints_pass.py](torch/_export/passes/add_runtime_assertions_for_constraints_pass.py)
- [torch/_functorch/compile_utils.py](torch/_functorch/compile_utils.py)
- [torch/_inductor/freezing.py](torch/_inductor/freezing.py)
- [torch/_inductor/fx_passes/joint_graph.py](torch/_inductor/fx_passes/joint_graph.py)
- [torch/_inductor/fx_passes/reinplace.py](torch/_inductor/fx_passes/reinplace.py)
- [torch/_inductor/loop_body.py](torch/_inductor/loop_body.py)
- [torch/_subclasses/_fake_tensor_utils.py](torch/_subclasses/_fake_tensor_utils.py)
- [torch/fx/_symbolic_trace.py](torch/fx/_symbolic_trace.py)
- [torch/fx/experimental/proxy_tensor.py](torch/fx/experimental/proxy_tensor.py)
- [torch/fx/experimental/recording.py](torch/fx/experimental/recording.py)
- [torch/fx/experimental/sym_node.py](torch/fx/experimental/sym_node.py)
- [torch/fx/experimental/validator.py](torch/fx/experimental/validator.py)
- [torch/fx/graph.py](torch/fx/graph.py)
- [torch/fx/graph_module.py](torch/fx/graph_module.py)
- [torch/fx/passes/dialect/common/cse_pass.py](torch/fx/passes/dialect/common/cse_pass.py)
- [torch/fx/passes/fake_tensor_prop.py](torch/fx/passes/fake_tensor_prop.py)
- [torch/fx/passes/graph_drawer.py](torch/fx/passes/graph_drawer.py)
- [torch/fx/passes/graph_manipulation.py](torch/fx/passes/graph_manipulation.py)
- [torch/fx/passes/infra/pass_manager.py](torch/fx/passes/infra/pass_manager.py)
- [torch/fx/passes/pass_manager.py](torch/fx/passes/pass_manager.py)
- [torch/fx/passes/runtime_assert.py](torch/fx/passes/runtime_assert.py)
- [torch/fx/passes/split_module.py](torch/fx/passes/split_module.py)
- [torch/jit/_script.py](torch/jit/_script.py)

</details>



The `torch.fx` toolkit is a library in PyTorch for capturing and transforming the structure of PyTorch programs. It converts `nn.Module`s and Python functions into an intermediate representation (IR) composed of `Graph`, `Node`, and `GraphModule` objects. This page details these core APIs, including how FX constructs, manipulates, serializes, and ensures backward compatibility of computation graphs.

---

## Core Data Structures

The FX IR exposes three fundamental classes:

### Node

A `Node` defines one intermediate value in the graph linked to a specific operation [torch/fx/node.py:53-58]().

- **Operation types (`op`):**
  - `placeholder`: Input to the graph.
  - `call_function`: Call to a standalone Python function, e.g., `torch.add`.
  - `call_method`: Call to a method of a tensor or object.
  - `call_module`: Call to a submodule within a `GraphModule`.
  - `get_attr`: Access to a module attribute such as a parameter or buffer.
  - `output`: The output from the graph.

- Each node tracks its input values (`args`, `kwargs`) and users (other nodes consuming its output) [torch/fx/node.py:53-58]().

- Metadata (`meta` dictionary) stores extra information such as example tensor values (`val` or `example_value`) or symbolic shapes to aid graph analysis and transformation [torch/fx/passes/runtime_assert.py:34-45]().

- Side-effects are identified via `@torch.fx.has_side_effect` annotations and are preserved during optimizations like Dead Code Elimination (DCE) [test/test_fx.py:213-218](), [torch/_functorch/compile_utils.py:174-178]().

### Graph

`Graph` is a doubly-linked list container of `Node`s representing the DAG of operations for the computation.

- Offers creation methods like `create_node`, `call_function`, `call_method`, `call_module`, `placeholder`, and `output` for building graphs [torch/fx/graph.py:68-70](), [test/expect/TestFXAPIBackwardCompatibility.test_function_back_compat-fx_backcompat_function_signatures.expect:10-24]().

- Maintains name uniqueness via an internal `_Namespace` that avoids Python keyword and builtin shadowing, ensuring valid and meaningful variable names during code generation [torch/fx/graph.py:94-98](), [torch/fx/graph.py:164-206]().

- Supports graph transformations: node copying, erasing, dead code elimination (`eliminate_dead_code`), and deep inspection APIs like `print_tabular` [test/expect/TestFXAPIBackwardCompatibility.test_function_back_compat-fx_backcompat_function_signatures.expect:15-25]().

### GraphModule

`GraphModule` subclasses PyTorch `nn.Module`, combining:

- An FX `Graph` that defines the computation.

- A hierarchy of submodules corresponding to the original model.

- Dynamic source code generation via `_forward_from_src` enabling `GraphModule` to behave like a normal PyTorch module while preserving symbolic structure [torch/fx/graph_module.py:148-167]().

- Recompilation support via `recompile()`, which updates the `forward` method based on the current state of the `Graph` [torch/fx/graph_module.py:31]().

---

### FX IR Class Hierarchy and Data Flow

```mermaid
graph TD
    subgraph "GraphModule"
        GM["GraphModule"] -->|owns| G["Graph"]
        GM -->|generates source| Code["Python source code"]
    end

    subgraph "Graph"
        G --> N1["NodePlaceholder"]
        N1 --> N2["NodeCallFunction"]
        N2 --> N3["NodeOutput"]
    end

    subgraph "Node Detail"
        N2 -->|target| T["torch.add"]
        N2 -->|args| A["TupleArgs"]
        N2 -->|meta| M["MetaDict"]
    end
```

Sources: [torch/fx/graph.py:35-42](), [torch/fx/graph_module.py:49-53](), [torch/fx/node.py:53-58](), [test/test_fx.py:32-33]()

---

## Tracing and Graph Construction

FX graphs are produced via **Symbolic Tracing**, a mechanism that dynamically records operations performed by modules or functions.

### Symbolic Tracing Workflow

1. **Proxy Wrap:** Inputs are wrapped in `Proxy` objects that override Python operators [torch/fx/experimental/proxy_tensor.py:67]().

2. **Operation Intercept:** When operations are invoked on `Proxy`s, the `Tracer` intercepts them.

3. **Node Creation:** The tracer creates a corresponding `Node` in the `Graph` to represent the operation [torch/fx/_symbolic_trace.py:163-165]().

4. **Leaf Modules Control:** `is_leaf_module` determines if a module should be traced through or treated as a single `call_module` node [test/expect/TestFXAPIBackwardCompatibility.test_function_back_compat-fx_backcompat_function_signatures.expect:5]().

### Proxy Tensor and Functional Tracing

Beyond basic symbolic tracing, `proxy_tensor.py` provides `make_fx`, which uses `Proxy` objects combined with `FakeTensor` to capture graphs that include autograd and dispatch-level information [torch/fx/experimental/proxy_tensor.py:115]().

Sources: [torch/fx/experimental/proxy_tensor.py:115](), [torch/fx/_symbolic_trace.py:1-217]()

---

## Serialization and Pickling of FX Graphs

Serialization of FX `GraphModule` objects is handled by graph pickling utilities, which manage complex PyTorch-specific objects like symbolic shapes and fake tensors.

### GraphPickler

FX introduces pickling extensions that subclass Python's `pickle.Pickler` to support PyTorch-specific objects.

- **Reducer Override:** Customizes pickling for `FakeTensor`, `GraphModule`, `ShapeEnv`, `SymInt`, and operator objects.

- **Safe Op Filter:** Allows only a whitelist of picklable ops (e.g., `torch.ops.aten`) to ensure robustness.

- **Metadata Filtering:** Strips non-serializable or noisy metadata fields such as `source_fn_stack` or `nn_module_stack`.

Sources: [torch/fx/_graph_pickler.py:44-186]()

---

### GraphPickler Serialization Flow

```mermaid
sequenceDiagram
    participant User as User
    participant GP as GraphPickler
    participant MetaDesc as MetaTensorDescriber
    participant Stream as BytesIOStream

    User->>GP: dumps(GraphModule)
    GP->>GP: reducer_override(obj)
    alt obj is FakeTensor
        GP->>MetaDesc: describe_tensor(obj)
        MetaDesc-->>GP: MetaTensorDesc
        GP->>Stream: write metadata
    else obj is OperatorBase
        GP->>GP: _OpPickleData
        GP->>Stream: write qualified name
    else obj is SymInt
        GP->>GP: _SymNodePickleData
        GP->>Stream: write SymNode data
    end
    GP-->>User: serialized bytes
```

Sources: [torch/fx/_graph_pickler.py:44-186]()

---

## Backward Compatibility and Implementation Notes

### Backward Compatibility Guarantees

FX uses the `@compatibility` decorator to define API stability. Core classes and methods are marked as backward-compatible, while internal utilities are not [torch/fx/graph.py:33](), [torch/fx/graph_module.py:33]().

### C++ Acceleration Integration

FX utilizes C++ for performance in argument mapping. The `torch._C._fx_map_arg` and `_fx_map_aggregate` functions accelerate recursive traversal over nested node arguments (lists, dicts, tuples) [torch/fx/graph.py:27](), [torch/fx/node.py:27]().

| Python API | C++ Entity | Role |
| :--- | :--- | :--- |
| `Node` | `torch._C._NodeIter` | Efficient node iteration [torch/fx/graph.py:27]() |
| `map_arg` | `torch._C._fx_map_arg` | Fast argument tree traversal [torch/fx/node.py:27]() |
| `GraphModule` | `GraphModule` | High-level module wrapper [torch/fx/graph_module.py:49]() |

### Common Subexpression Elimination (CSE)

The `fx_graph_cse` utility provides a pass to deduplicate nodes that perform identical operations, while respecting side-effects and mutation regions [torch/_functorch/compile_utils.py:69-89]().

Sources: [torch/fx/graph.py:27](), [torch/fx/node.py:27](), [torch/fx/graph_module.py:49](), [torch/_functorch/compile_utils.py:69-89]()

---

