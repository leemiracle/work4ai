<!-- source: DeepWiki mcp.deepwiki.com · repo tinygrad/tinygrad · page 2 Tensor System · fetched 2026-11-19 -->

# Tensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/null/test_schedule.py](test/null/test_schedule.py)
- [test/null/test_tensor_uop_mixin.py](test/null/test_tensor_uop_mixin.py)
- [tinygrad/mixin/__init__.py](tinygrad/mixin/__init__.py)
- [tinygrad/mixin/elementwise.py](tinygrad/mixin/elementwise.py)
- [tinygrad/mixin/rand.py](tinygrad/mixin/rand.py)
- [tinygrad/tensor.py](tinygrad/tensor.py)

</details>



## Purpose and Scope

This page provides a high-level overview of tinygrad's core `Tensor` abstraction. It explains what a `Tensor` is, its architecture, construction, lazy evaluation model, and the mixin-based design that composes its rich functionality. Details on specific tensor operations, data types, and shape management are delegated to child pages:
- [Tensor Operations and Autograd](#2.1) — Mathematical operations, broadcasting, and gradient computation.
- [Data Types and Quantization](#2.2) — DType system, type promotion lattice, and quantized formats.
- [Shape Management and Movement Ops](#2.3) — Shape manipulation via `MovementMixin`, broadcasting, and device placement.

Sources: [tinygrad/tensor.py:44-112](), [tinygrad/mixin/elementwise.py:15-18]()

---

## What Is a Tensor?

A `Tensor` in tinygrad is the fundamental multi-dimensional array abstraction representing data and computation. However, unlike eager tensor implementations, it **does not own data directly**. Instead, each `Tensor` references a `UOp` node, which is a lazy computation graph node encoding how to produce its values [tinygrad/tensor.py:44-112](), [tinygrad/uop/ops.py:1-12]().

Operations on `Tensor` objects build and combine `UOp` graphs without immediately performing any computation. Computation is triggered explicitly through the `.realize()` method (or implicitly when accessing data via `.numpy()` or `.item()`), which schedules, compiles, and runs optimized kernels to produce device buffers corresponding to the lazy graph.

The `Tensor` class maintains minimal key state:

| Attribute  | Type                  | Description                                                         |
|------------|-----------------------|---------------------------------------------------------------------|
| `uop`      | `UOp`                 | The lazy computation graph node representing this tensor's data    |
| `is_param` | `bool`                | Indicates if the tensor is a model parameter for gradient tracking  |
| `grad`     | `Tensor | None`       | Tensor holding accumulated gradients after backpropagation         |

```mermaid
flowchart LR
  A["Tensor State"] --> B["Tensor.uop: UOp node (tinygrad/tensor.py)"]
  A --> C["Tensor.is_param: bool flag"]
  A --> D["Tensor.grad: Tensor or None"]
  B -. "lazy evaluation graph node" .-> E["UOp: computation graph node"]
  D -. "gradient stored as Tensor" .-> F["Tensor"]
```

Sources: [tinygrad/tensor.py:44-112](), [tinygrad/uop/ops.py:1-12]()

---

## Tensor Class Architecture

tinygrad uses a **mixin-based design** to compose `Tensor` functionality. The `Tensor` class inherits from mixins such as `RandMixin` [tinygrad/tensor.py:10-44](), which themselves include operation definitions. This modular design ensures implementations are reusable and shared between `Tensor` and backend `UOp` objects, enabling a unified interface where calls on `Tensor` map naturally to `UOp` operations, and tests confirm that `Tensor().func().uop == UOp.func()` [test/null/test_tensor_uop_mixin.py:19-21]().

Key mixins include:
- **CreationMixin**: Static and instance methods for tensor creation (`zeros()`, `ones()`, `full()`, `arange()`, `eye()`).
- **DTypeMixin**: Data type conversions, casting, and properties (`cast()`, `bitcast()`).
- **MovementMixin**: Shape and indexing operations (`reshape()`, `expand()`, `permute()`, `pad()`, `shrink()`).
- **ElementwiseMixin**: Arithmetic, logical, and bitwise operators (`add()`, `mul()`, `bitwise_and()`, `lt()`, etc.) [tinygrad/mixin/elementwise.py:15-18]().
- **ReduceMixin**: Reduction operations on axes (`sum()`, `max()`, `mean()`).
- **RandMixin**: Random tensor generation (`rand()`, `randn()`, `randint()`) [tinygrad/mixin/rand.py:10-137]().

```mermaid
classDiagram
  class "Tensor" {
    +uop: UOp
    +is_param: bool
    +grad: Tensor|None
    +realize()
    +backward()
    +assign(x)
    +numpy()
  }
  class "RandMixin" {
    <<mixin>>
    +rand()
    +randn()
    +randint()
  }
  class "OpMixin" {
    <<mixin>>
    +data()
    +item()
    +__getitem__()
  }
  class "CreationMixin" {
    <<mixin>>
    +const()
    +full()
    +zeros()
    +ones()
  }
  class "ElementwiseMixin" {
    <<mixin>>
    +alu(op, *src)
    +add(x)
    +mul(x)
    +bitwise_and(x)
  }
  class "ReduceMixin" {
    <<mixin>>
    +sum(axis)
    +max(axis)
  }
  class "MovementMixin" {
    <<mixin>>
    +reshape(shape)
    +expand(shape)
    +permute(order)
  }
  class "UOp" {
    +op: Ops
    +dtype: DType
    +src: tuple[UOp,...]
    +arg: Any
  }
  class "DType" {
    +priority: int
    +bitsize: int
    +name: str
  }
  "Tensor" --|> "RandMixin"
  "RandMixin" --|> "OpMixin"
  "OpMixin" --|> "CreationMixin"
  "CreationMixin" --|> "ElementwiseMixin"
  "CreationMixin" --|> "ReduceMixin"
  "OpMixin" --|> "MovementMixin"
  "Tensor" --> "UOp" : wraps
  "UOp" --> "DType" : typed by
```

Sources: [tinygrad/tensor.py:10-115](), [tinygrad/mixin/elementwise.py:15-18](), [tinygrad/mixin/rand.py:10-137](), [test/null/test_tensor_uop_mixin.py:19-21]()

---

## Tensor Construction and Initialization

`Tensor` construction is versatile, accepting inputs such as:
- A `UOp` node, representing an existing lazy computation graph.
- `None`, which creates a tensor initialized to zero constant.
- Python scalars (`int`, `float`, `bool`) converted into constant `UOp`s.
- `numpy.ndarray`s, transformed internally into `UOp` buffers.
- `pathlib.Path` objects mapped to disk-based buffers with `Ops.BUFFER` on a `DISK` device [tinygrad/tensor.py:56-88]().

The constructor canonicalizes the device representation (e.g., normalizes device specifiers like `"DISK:..."`) [tinygrad/tensor.py:57-94](). If the input `UOp` resides on a different device than requested, it performs device copy via `copy_to_device` [tinygrad/tensor.py:90-96]().

```mermaid
flowchart TD
  input["Input data (various types)"]
  check_uop{"Is input a UOp?"}
  input --> check_uop
  check_uop -- no --> infer["Infer DType (via dtypes.from_py)"]
  infer --> const["Create UOp.const or buffer"]
  check_uop -- yes --> dev_can["Canonicalize device"]
  const --> dev_can
  dev_can --> check_dev{"Device mismatch?"}
  check_dev -- yes --> copy_op["Create copy_to_device to target device"]
  copy_op --> assign["Assign to Tensor.uop"]
  check_dev -- no --> assign
```

Sources: [tinygrad/tensor.py:56-96](), [tinygrad/dtype.py:20-40]()

---

## Lazy Evaluation and Realization Model

tinygrad employs a **lazy evaluation** strategy. Operations on `Tensor` do not compute immediately; instead, they produce new `UOp` nodes describing the computation.

The `.realize()` method triggers execution:
- The system collects all tensors in scope [tinygrad/tensor.py:17-34]().
- Applies pattern rewrite optimizations to the `UOp` graph (via `graph_rewrite` and `PatternMatcher`) [tinygrad/tensor.py:9-13]().
- Converts the optimized expression into an executable schedule [tinygrad/tensor.py:11-13]().
- Compiles and runs the schedule on the specified device, allocating buffers as needed [tinygrad/tensor.py:13]().

Sources: [tinygrad/tensor.py:17-34](), [tinygrad/tensor.py:90-110]()

---

## Automatic Differentiation and Gradient System

tinygrad implements automatic differentiation by associating each `Tensor` with a `UOp` computation graph node.
- Calling `.backward()` on a scalar output tensor triggers gradient computation.
- The `UOp.gradient()` method symbolically computes gradients of expressions [test/null/test_tensor_uop_mixin.py:69-75]() mirroring `Tensor.gradient()`.
- Calculated gradients are stored in the `.grad` attribute of tensors [tinygrad/tensor.py:66]().

For details, see [Tensor Operations and Autograd](#2.1).

Sources: [tinygrad/tensor.py:66-70](), [test/null/test_tensor_uop_mixin.py:69-75]()

---

## Data Types and Shape Management

### Data Types and Quantization
Tensors have a strongly typed data system implemented via the `DType` abstraction, which governs precision, bit size, and type promotion. Operations compute the least upper type (promotion lattice) between inputs to find the compatible output type [tinygrad/mixin/elementwise.py:27-34](). tinygrad supports weak types that allow for deferred precision resolution (`weakint`, `weakfloat`) and supports quantization formats (`int8`, `nf4`, `fp8`, `MXFP4/8`).

For details, see [Data Types and Quantization](#2.2).

### Shape Management and Movement Ops
Shape and dimension management is provided by `MovementMixin`. It handles reshaping, expanding, permuting tensor axes, advanced indexing, slicing, broadcasting rules, and shape inference.

For details, see [Shape Management and Movement Ops](#2.3).

Sources: [tinygrad/mixin/elementwise.py:27-34](), [tinygrad/mixin/rand.py:10-38]()

---

## Summary

The `Tensor` system is a thin wrapper around a Unified Operation (`UOp`) graph. By using a flexible and modular mixin architecture, tinygrad provides a rich, PyTorch-like API while maintaining a clear abstraction between the user-facing frontend and the lazily compiled backend.

- [Tensor Operations and Autograd](#2.1) — Mathematical operations and automatic differentiation.
- [Data Types and Quantization](#2.2) — DType system and support for quantization formats.
- [Shape Management and Movement Ops](#2.3) — Advanced shape manipulations and indexing.

Sources: [tinygrad/tensor.py:1-130](), [tinygrad/dtype.py:1-135](), [tinygrad/mixin/elementwise.py:15-60](), [test/null/test_tensor_uop_mixin.py:15-126]()

---

