<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/thinc · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [thinc/backends/__init__.py](thinc/backends/__init__.py)
- [thinc/model.py](thinc/model.py)
- [thinc/tests/layers/test_linear.py](thinc/tests/layers/test_linear.py)
- [thinc/tests/model/test_model.py](thinc/tests/model/test_model.py)
- [thinc/tests/model/test_validation.py](thinc/tests/model/test_validation.py)
- [thinc/tests/test_serialize.py](thinc/tests/test_serialize.py)
- [thinc/tests/test_types.py](thinc/tests/test_types.py)
- [thinc/types.py](thinc/types.py)
- [thinc/util.py](thinc/util.py)
- [website/docs/_quickstart.json](website/docs/_quickstart.json)
- [website/docs/_tutorials.json](website/docs/_tutorials.json)
- [website/docs/_type_links.json](website/docs/_type_links.json)
- [website/docs/index.md](website/docs/index.md)
- [website/docs/install.md](website/docs/install.md)

</details>



This page describes the three foundational abstractions that everything else in thinc is built on: the `Model` class, the `Ops` backend, and the type system. Understanding how these three components interact is essential to understanding any other part of the codebase.

- For detailed coverage of the `Model` class API, see [The Model Class](#3.1).
- For detailed coverage of the backend implementations, see [Backends](#4) and its subsections.
- For detailed coverage of the type system, see [Types and Data Structures](#3.2).

---

## The Three Central Abstractions

All computation in thinc passes through the interaction of three components:

| Abstraction | Primary File | Role |
|---|---|---|
| `Model` | `thinc/model.py` | A composable computation node that holds parameters, child layers, and a forward function |
| `Ops` | `thinc/backends/ops.py` | A backend object that executes array operations on CPU or GPU |
| Type system | `thinc/types.py` | Typed array aliases and structured data containers that all layers agree on |

The diagram below shows the static relationships between these three.

**Core Abstraction Relationships**

```mermaid
graph TD
    ModelCls["Model[InT, OutT]\nthinc/model.py"]
    OpsCls["Ops\nthinc/backends/ops.py"]
    TypesMod["thinc/types.py\nFloatsXd, IntsXd, Ragged, Padded, ArgsKwargs"]
    ParamServer["ParamServer\nthinc/backends/_param_server.py"]
    ShimCls["Shim\nthinc/shims/shim.py"]

    ModelCls -->|"model.ops"| OpsCls
    ModelCls -->|"model._params"| ParamServer
    ModelCls -->|"model._shims"| ShimCls
    ModelCls -->|"InT / OutT / FloatsXd"| TypesMod
    OpsCls -->|"operates on arrays matching"| TypesMod
    ParamServer -->|"stores FloatsXd"| TypesMod
```

Sources: [thinc/model.py:1-40](), [thinc/backends/__init__.py:1-30](), [thinc/types.py:40-60]()

---

## The `Model` Class

`Model` is a generic class parameterized by its input type `InT` and output type `OutT` [thinc/model.py:49]():

```
Model[InT, OutT]
```

Every layer in thinc — whether a simple linear transform or a composed pipeline — is an *instance* of `Model`, not a subclass. Layers are distinguished by the `name` string and the `forward` callable passed at construction time.

### Constructor Arguments

[thinc/model.py:85-123]()

| Argument | Type | Purpose |
|---|---|---|
| `name` | `str` | Human-readable identifier for the layer |
| `forward` | `Callable` | The forward function `(model, X, is_train) -> (Y, backprop)` |
| `init` | `Optional[Callable]` | Shape inference / parameter allocation callback |
| `dims` | `Dict[str, Optional[int]]` | Named integer dimensions (e.g. `nI`, `nO`) |
| `params` | `Dict[str, Optional[FloatsXd]]` | Named weight arrays |
| `layers` | `Sequence[Model]` | Child layers in the computation graph |
| `shims` | `List[Shim]` | Bridges to external frameworks (PyTorch, TF, MXNet) |
| `attrs` | `Dict[str, Any]` | Arbitrary per-model metadata (e.g. dropout rate) |
| `refs` | `Dict[str, Optional[Model]]` | Named references to other nodes in the tree |
| `ops` | `Optional[Union[NumpyOps, CupyOps]]` | Backend; defaults to `get_current_ops()` |

### Slots

`Model` uses `__slots__` to prevent accidental attribute assignment [thinc/model.py:70-83]():

```
name, id, ops, _func, init, _params, _dims, _attrs, _refs, _layers, _shims, _has_params
```

### Unique Identity

Each `Model` instance receives a globally unique integer `id` assigned from the class-level `global_id` counter under a `threading.Lock` [thinc/model.py:52-53, 115-117](). This ID is used as a key in `ParamServer` lookups and in `finish_update`.

### Lifecycle Methods

**Forward pass and training data flow**

```mermaid
sequenceDiagram
    participant "Caller" as C
    participant "Model._func" as F
    participant "Ops" as O

    C->>F: "begin_update(X)"
    F->>O: "array ops (gemm, relu, etc.)"
    O-->>F: "computed array"
    F-->>C: "(Y, backprop_callback)"
    C->>F: "backprop_callback(dY)"
    F-->>C: "dX"
    C->>F: "finish_update(optimizer)"
```

Sources: [thinc/model.py:321-349]()

| Method | Signature | Behavior |
|---|---|---|
| `__call__` | `(X, is_train) -> (Y, Callable)` | Delegates to `self._func` |
| `begin_update` | `(X) -> (Y, Callable)` | Calls `_func` with `is_train=True`; returns output and backprop callback |
| `predict` | `(X) -> Y` | Calls `_func` with `is_train=False`; returns only output |
| `initialize` | `(X=None, Y=None) -> Model` | Calls `self.init` for shape inference and parameter allocation |
| `finish_update` | `(optimizer) -> None` | Walks the tree; calls `optimizer(key, param, grad)` for every parameter with a gradient |

### Parameter and Gradient Management

Parameters are stored in a shared `ParamServer` instance keyed by `(model.id, param_name)`. All parameter access goes through the `Model` API rather than directly:

| Method | Description |
|---|---|
| `has_param(name)` | Returns `True` / `None` (registered but unset) / `False` |
| `get_param(name)` | Retrieves the array; raises `KeyError` if unset |
| `set_param(name, value)` | Sets the array in `ParamServer` |
| `maybe_get_param(name)` | Returns the array or `None` |
| `has_grad(name)` | Returns `True` if a non-zero gradient exists |
| `get_grad(name)` | Retrieves the gradient array |
| `set_grad(name, value)` | Sets the gradient |
| `inc_grad(name, value)` | Adds `value` to the existing gradient (accumulation) |
| `get_gradients()` | Returns `Dict[(id, name), (param, grad)]` for all non-zero gradients in the tree |

Sources: [thinc/model.py:218-276]()

### Dimension Management

Dimensions are named integers (`nI`, `nO`, etc.) that may be `None` before shape inference:

| Method | Description |
|---|---|
| `has_dim(name)` | `True` / `None` (registered, unset) / `False` |
| `get_dim(name)` | Returns the integer or raises |
| `set_dim(name, value, force=False)` | Sets the dimension; prevents changing after parameters exist |
| `maybe_get_dim(name)` | Returns value or `None` |

Sources: [thinc/model.py:176-216]()

### Graph Traversal

`Model.walk()` iterates all nodes in the computation tree [thinc/model.py:374-421]():

| Order | Method | Description |
|---|---|---|
| `"bfs"` (default) | `_walk_bfs` | Breadth-first, deduplicates shared nodes |
| `"dfs_pre"` | `_walk_dfs(post_order=False)` | Depth-first preorder |
| `"dfs_post"` | `_walk_dfs(post_order=True)` | Depth-first postorder |

`walk` is used internally by `finish_update`, `to_dict`, `from_dict`, `_to_ops`, and `get_gradients`.

### Operator Overloading

`Model.define_operators` is a class-method context manager that binds Python binary operators to arbitrary callables [thinc/model.py:162-174]():

```python
with Model.define_operators({">>": chain, "|": concatenate}):
    model = Relu(512) >> Relu(512) >> Softmax()
```

The active operator table is stored in a `ContextVar` (`context_operators`), making it thread-safe. All supported operators (`+`, `-`, `*`, `@`, `/`, `//`, `%`, `**`, `<<`, `>>`, `&`, `^`, `|`) delegate to this table [thinc/model.py:749-831]().

### Serialization

`Model` serializes to a structured dictionary with four aligned lists keyed to `self.walk()` order:

```
{ "nodes": [...], "attrs": [...], "params": [...], "shims": [...] }
```

| Method | Format |
|---|---|
| `to_dict()` / `from_dict(msg)` | Python dict |
| `to_bytes()` / `from_bytes(data)` | msgpack-encoded bytes (via `srsly`) |
| `to_disk(path)` / `from_disk(path)` | File containing `to_bytes()` output |
| `can_from_bytes(data, strict=True)` | Compatibility check without loading |
| `can_from_dict(msg, strict=True)` | Compatibility check against a dict |

References (cross-node pointers) are serialized as indices into the flat walk list, which is why references must point to nodes within the same tree [thinc/model.py:571-626]().

Attribute serialization uses a `singledispatch` mechanism. Custom types can register serializers via `@serialize_attr.register(MyType)` and deserializers via `@deserialize_attr.register(MyType)` [thinc/model.py:834-856]().

### Device Transfer

[thinc/model.py:527-548]()

| Method | Effect |
|---|---|
| `to_gpu(gpu_id)` | Replaces `node.ops` with `CupyOps()` and moves all params/grads to GPU |
| `to_cpu()` | Replaces `node.ops` with `NumpyOps()` and moves all params/grads to CPU |

Both delegate to `_to_ops(ops)`, which walks the tree and calls `ops.asarray_f` on every parameter and gradient.

---

## The `Ops` Backend

`Ops` is the abstract base class for all array computation. A model does not call NumPy or CuPy directly; it calls methods on `self.ops`. This makes the same layer code run on CPU or GPU without modification.

**How `Model` selects a backend**

```mermaid
flowchart TD
    A["Model.__init__(\n  ops=None\n)"]
    B["get_current_ops()\nthinc/backends/__init__.py"]
    C["context_ops ContextVar"]
    D["NumpyOps (default)\nthinc/backends/numpy_ops.pyx"]
    E["CupyOps\nthinc/backends/cupy_ops.py"]
    F["MPSOps\nthinc/backends/mps_ops.py"]

    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
```

Sources: [thinc/model.py:106](), [thinc/backends/__init__.py:134-138]()

### Backend Selection API

Defined in `thinc/backends/__init__.py` and `thinc/util.py`:

| Function | Effect |
|---|---|
| `get_current_ops()` | Returns the active `Ops` from `context_ops` ContextVar |
| `set_current_ops(ops)` | Sets `context_ops` and thread-local state |
| `use_ops(name)` | Context manager that temporarily switches the backend |
| `get_ops(name)` | Instantiates an `Ops` subclass by name (`"cpu"`, `"numpy"`, `"cupy"`) |
| `require_cpu()` | Forces the CPU backend |
| `prefer_gpu(gpu_id)` | Switches to GPU if available, otherwise stays on CPU |
| `require_gpu(gpu_id)` | Switches to GPU; raises if unavailable |

Sources: [thinc/backends/__init__.py:93-131](), [thinc/util.py:200-235]()

### Backend Dispatch

The `context_ops` value is a `ContextVar`, providing per-thread and per-async-task isolation. A thread-local shadow (`_GLOBAL_STATE`) is also maintained to detect Jupyter notebook cells that break async context propagation [thinc/backends/__init__.py:22-27]().

When `Model` is constructed, it captures the *current* backend at that moment. Switching backends after construction requires calling `model.to_gpu()` or `model.to_cpu()`, or rebuilding the model inside a `use_ops` context.

---

## The Type System

`thinc/types.py` defines the typed array abstractions that serve as the interface contract between layers, backends, and the broader system.

### Array Type Hierarchy

**Class hierarchy in `thinc/types.py`**

```mermaid
graph TD
    ArrayBase["_Array\n(abstract protocol)"]
    Floats["_Floats"]
    Ints["_Ints"]
    Array1d["_Array1d"]
    Array2d["_Array2d"]
    Array3d["_Array3d"]
    Array4d["_Array4d"]
    Floats1d["Floats1d"]
    Floats2d["Floats2d"]
    Floats3d["Floats3d"]
    Floats4d["Floats4d"]
    Ints1d["Ints1d"]
    Ints2d["Ints2d"]
    Ints3d["Ints3d"]
    Ints4d["Ints4d"]

    ArrayBase --> Floats
    ArrayBase --> Ints
    ArrayBase --> Array1d
    ArrayBase --> Array2d
    ArrayBase --> Array3d
    ArrayBase --> Array4d
    Array1d --> Floats1d
    Floats --> Floats1d
    Array1d --> Ints1d
    Ints --> Ints1d
    Array2d --> Floats2d
    Floats --> Floats2d
    Array2d --> Ints2d
    Ints --> Ints2d
    Array3d --> Floats3d
    Floats --> Floats3d
    Array3d --> Ints3d
    Ints --> Ints3d
    Array4d --> Floats4d
    Floats --> Floats4d
    Array4d --> Ints4d
    Ints --> Ints4d
```

Sources: [thinc/types.py:130-365]()

These are structural (Protocol-like) abstract classes. At runtime, actual `numpy.ndarray` or `cupy.ndarray` objects satisfy them via duck typing. Pydantic schema hooks are registered via `__get_pydantic_core_schema__` [thinc/types.py:132-134]().

### Type Aliases

[thinc/types.py:40-59]()

| Alias | Definition |
|---|---|
| `FloatsXd` | `Union[Floats1d, Floats2d, Floats3d, Floats4d]` |
| `IntsXd` | `Union[Ints1d, Ints2d, Ints3d, Ints4d]` |
| `ArrayXd` | `Union[FloatsXd, IntsXd]` |
| `Xp` | `Union[numpy, cupy]` — the array module |
| `DeviceTypes` | `Literal["cpu", "gpu", "tpu"]` |
| `DTypes` | Literal union of dtype strings (`"f"`, `"i"`, `"float32"`, etc.) |
| `Batchable` | `Union[Pairs, Ragged, Padded, ArrayXd, List, Tuple]` |

### Structured Sequence Containers

Beyond plain arrays, thinc defines two dataclasses for handling variable-length sequences:

**`Ragged`** — for packed, variable-length sequences [thinc/types.py]():

| Field | Type | Description |
|---|---|---|
| `data` | `ArrayXd` | All items concatenated along axis 0 |
| `lengths` | `Ints1d` | Number of items per sequence |

Used when all items need to be processed together (e.g. by `reduce_mean`, `reduce_sum`). Avoids padding overhead.

**`Padded`** — for uniformly padded sequences [thinc/types.py]():

| Field | Type | Description |
|---|---|---|
| `data` | `FloatsXd` | Shape `(max_len, batch, ...)` — padded to common length |
| `size_at_t` | `Ints1d` | Number of sequences still active at each time step |
| `lengths` | `Ints1d` | Original length per sequence |
| `indices` | `Ints1d` | Original sort order (sequences sorted longest-first) |

Used by LSTM layers and other recurrent computations that require fixed-length batches.

**`ArgsKwargs`** — a simple wrapper for passing arbitrary positional and keyword arguments through the graph, used primarily by framework shim layers (PyTorch, TensorFlow) [thinc/types.py]().

---

## How the Three Abstractions Interact

The following diagram maps the full data path for a single training step, associating each step with the class or function responsible.

**Training step data flow**

```mermaid
sequenceDiagram
    participant "Training Loop" as T
    participant "Model.begin_update" as BU
    participant "Model._func (forward)" as FF
    participant "model.ops (Ops subclass)" as OPS
    participant "backprop_callback" as BP
    participant "Model.finish_update" as FU
    participant "Optimizer.__call__" as OPT

    T->>BU: "X: FloatsXd / Ragged / Padded"
    BU->>FF: "model, X, is_train=True"
    FF->>OPS: "gemm / relu / softmax / ..."
    OPS-->>FF: "computed Y: FloatsXd"
    FF-->>BU: "(Y, backprop_callback)"
    BU-->>T: "(Y, backprop_callback)"
    T->>BP: "dY: FloatsXd"
    BP->>OPS: "gradient computations"
    BP-->>T: "dX: FloatsXd"
    T->>FU: "optimizer: Optimizer"
    FU->>OPT: "(node.id, name), param, grad"
    OPT-->>FU: "updated param"
    FU->>BU: "node.set_param(name, param)"
```

Sources: [thinc/model.py:321-349](), [thinc/model.py:336-349]()

### Key Design Properties

- **No subclassing.** All layers are instances of `Model` with different `forward` callables. There is no `Linear(Model)` subclass.
- **Backend-agnostic layers.** Layers call `self.ops.gemm(...)`, `self.ops.relu(...)`, etc. The `Ops` instance on `model.ops` determines whether execution happens on CPU or GPU.
- **Shared parameters.** Multiple `Model` nodes can share the same `ParamServer`. The `refs` mechanism allows one node to hold a named pointer to another node in the tree.
- **Thread safety.** `global_id` is incremented under `Model.global_id_lock`. The operator table and current backend use `ContextVar`, so each thread and async context gets its own state [thinc/model.py:52-54](), [thinc/backends/__init__.py:22-23]().

---

