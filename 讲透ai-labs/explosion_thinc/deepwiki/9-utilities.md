<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/thinc · page 9 Utilities · fetched 2026-11-19 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/backends/__init__.py](thinc/backends/__init__.py)
- [thinc/tests/model/test_validation.py](thinc/tests/model/test_validation.py)
- [thinc/tests/test_types.py](thinc/tests/test_types.py)
- [thinc/types.py](thinc/types.py)
- [thinc/util.py](thinc/util.py)

</details>



This page documents `thinc/util.py`, which provides cross-cutting helper functions used throughout the thinc codebase: array type detection predicates, framework tensor conversion routines, device management helpers, data transformation utilities, and internal infrastructure for validation and profiling.

For backend selection and the `Ops` abstraction, see [Backends](#4). For the type aliases (`FloatsXd`, `IntsXd`, `Ragged`, `Padded`) that many of these utilities operate on, see [Types and Data Structures](#3.2). For how framework shims use the conversion functions, see [External Framework Integration](#8).

---

## Overview

`thinc/util.py` is a flat module — it exports plain functions and a few small classes. All public symbols are re-exported through `thinc.api`, so user code typically accesses them from there.

**Functional groups:**

| Group | Functions |
|---|---|
| Array type predicates | `is_xp_array`, `is_numpy_array`, `is_cupy_array`, `is_torch_array`, `is_tensorflow_array`, `is_mxnet_array`, and GPU-specific variants |
| Framework conversions | `xp2torch`, `torch2xp`, `xp2tensorflow`, `tensorflow2xp`, `xp2mxnet`, `mxnet2xp` |
| Device management | `require_cpu`, `prefer_gpu`, `require_gpu`, `set_active_gpu`, `get_torch_default_device` |
| Array utilities | `copy_array`, `to_categorical`, `get_width`, `get_array_module`, `to_numpy` |
| Reproducibility | `fix_random_seed` |
| Recursive traversal | `convert_recursive`, `iterate_recursive` |
| Partial application | `partial` |
| Validation | `DataValidationError`, `validate_fwd_input_output`, `data_validation` |
| Profiling | `use_nvtx_range` |
| Internal | `ArrayInfo`, `make_tempfile`, `DATA_VALIDATION` |

Sources: [thinc/util.py:642-667]()

---

## Array Type Predicates

These functions answer "what framework does this array belong to?" Each function gracefully returns `False` if the corresponding library is not installed.

**Dependency diagram:**

```mermaid
graph TD
    is_xp_array["is_xp_array(obj)"]
    is_numpy_array["is_numpy_array(obj)"]
    is_cupy_array["is_cupy_array(obj)"]
    is_torch_array["is_torch_array(obj)"]
    is_torch_cuda_array["is_torch_cuda_array(obj)"]
    is_torch_mps_array["is_torch_mps_array(obj)"]
    is_torch_gpu_array["is_torch_gpu_array(obj)"]
    is_tensorflow_array["is_tensorflow_array(obj)"]
    is_tensorflow_gpu_array["is_tensorflow_gpu_array(obj)"]
    is_mxnet_array["is_mxnet_array(obj)"]
    is_mxnet_gpu_array["is_mxnet_gpu_array(obj)"]

    is_xp_array --> is_numpy_array
    is_xp_array --> is_cupy_array
    is_torch_cuda_array --> is_torch_array
    is_torch_mps_array --> is_torch_array
    is_torch_gpu_array --> is_torch_cuda_array
    is_torch_gpu_array --> is_torch_mps_array
    is_tensorflow_gpu_array --> is_tensorflow_array
    is_mxnet_gpu_array --> is_mxnet_array
```

Sources: [thinc/util.py:107-174]()

| Function | Returns `True` when |
|---|---|
| `is_xp_array` | numpy or cupy array |
| `is_numpy_array` | `isinstance(obj, numpy.ndarray)` |
| `is_cupy_array` | `has_cupy` and `isinstance(obj, cupy.ndarray)` |
| `is_torch_array` | `has_torch` and `isinstance(obj, torch.Tensor)` |
| `is_torch_cuda_array` | torch tensor with `.is_cuda == True` |
| `is_torch_mps_array` | torch tensor with `.is_mps == True` |
| `is_torch_gpu_array` | CUDA or MPS torch tensor |
| `is_tensorflow_array` | `has_tensorflow` and `isinstance(obj, tf.Tensor)` |
| `is_tensorflow_gpu_array` | TF tensor whose `.device` contains `"GPU:"` |
| `is_mxnet_array` | `has_mxnet` and `isinstance(obj, mx.nd.NDArray)` |
| `is_mxnet_gpu_array` | MXNet array on non-CPU context |

Sources: [thinc/util.py:107-174]()

---

## Framework Tensor Conversion

Six paired functions convert between numpy/cupy arrays and framework-specific tensors. All conversion functions call the corresponding `assert_*_installed()` guard before proceeding.

**Conversion flow:**

```mermaid
graph LR
    xp["numpy / cupy\n(ArrayXd)"]
    torch_tensor["torch.Tensor"]
    tf_tensor["tf.Tensor / tf.Variable"]
    mx_tensor["mx.nd.NDArray"]

    xp -- "xp2torch()" --> torch_tensor
    torch_tensor -- "torch2xp()" --> xp
    xp -- "xp2tensorflow()" --> tf_tensor
    tf_tensor -- "tensorflow2xp()" --> xp
    xp -- "xp2mxnet()" --> mx_tensor
    mx_tensor -- "mxnet2xp()" --> xp
```

Sources: [thinc/util.py:383-511]()

### `xp2torch` / `torch2xp`

[thinc/util.py:383-429]()

`xp2torch(xp_tensor, requires_grad=False, device=None)` converts a numpy or cupy array to a `torch.Tensor`. The conversion strategy:

1. If the array has `.toDlpack()` (older cupy), use `torch.utils.dlpack.from_dlpack`.
2. If the array has `.__dlpack__()` (newer DLPack protocol), use `torch.utils.dlpack.from_dlpack`.
3. Otherwise, fall back to `torch.from_numpy`.

The device defaults to `get_torch_default_device()`, which inspects the currently active `Ops` backend: `CupyOps` → `cuda:<id>`, `MPSOps` → `mps`, otherwise `cpu`.

`torch2xp(torch_tensor, ops=None)` converts back:
- CUDA tensor + `NumpyOps` → `.detach().cpu().numpy()`
- CUDA tensor + other → `cupy_from_dlpack(...)`
- CPU tensor + `NumpyOps` or `ops=None` → `.detach().cpu().numpy()`
- CPU tensor + other → `cupy.asarray(...)`

### `xp2tensorflow` / `tensorflow2xp`

[thinc/util.py:431-476]()

`xp2tensorflow(xp_tensor, requires_grad=False, as_variable=False)` converts a numpy/cupy array to a TF tensor. Supports the DLPack protocol for GPU-resident cupy arrays. Optionally wraps in `tf.Variable` (for trainable parameters) or applies `tf.stop_gradient`.

`tensorflow2xp(tf_tensor, ops=None)` converts back. For GPU TF tensors, uses `tf.experimental.dlpack.to_dlpack` if the target is cupy, otherwise calls `.numpy()`.

### `xp2mxnet` / `mxnet2xp`

[thinc/util.py:479-510]()

`xp2mxnet(xp_tensor, requires_grad=False)` converts a numpy/cupy array to an MXNet NDArray using DLPack if available, otherwise `mx.nd.from_numpy`.

`mxnet2xp(mx_tensor, ops=None)` converts back, using DLPack for GPU arrays or `.asnumpy()` for CPU.

---

## Device Management

These functions manage which hardware backend is active. They are documented in more detail in [Backend Management](#4.4); they are implemented here in `util.py` and re-exported.

```mermaid
graph TD
    require_cpu["require_cpu()"]
    prefer_gpu["prefer_gpu(gpu_id)"]
    require_gpu["require_gpu(gpu_id)"]
    set_active_gpu["set_active_gpu(gpu_id)"]
    get_torch_default_device["get_torch_default_device()"]

    set_current_ops["backends.set_current_ops(ops)"]
    get_current_ops["backends.get_current_ops()"]

    require_cpu --> set_current_ops
    prefer_gpu --> require_gpu
    require_gpu --> set_current_ops
    require_gpu --> set_active_gpu
    get_torch_default_device --> get_current_ops
```

Sources: [thinc/util.py:57-235]()

| Function | Behaviour |
|---|---|
| `require_cpu()` | Sets backend to best available CPU ops via `get_ops("cpu")` |
| `prefer_gpu(gpu_id=0)` | Calls `require_gpu` if `has_gpu`, otherwise does nothing; returns `bool` |
| `require_gpu(gpu_id=0)` | Asserts GPU is available; sets `CupyOps` (Linux/Windows) or `MPSOps` (macOS); raises `ValueError` on failure |
| `set_active_gpu(gpu_id)` | Calls `cupy.cuda.device.Device(gpu_id).use()` and `torch.cuda.set_device(gpu_id)` if torch is available |
| `get_torch_default_device()` | Inspects the current `Ops` instance to return the matching `torch.device` |

Sources: [thinc/util.py:57-235]()

---

## Array Utilities

### `copy_array`

[thinc/util.py:238-245]()

`copy_array(dst, src)` copies data from `src` into the pre-allocated `dst` in-place. Dispatches:
- Both numpy: `dst[:] = src`
- `dst` is cupy: `cupy.copyto(dst, cupy.array(src, copy=False))`
- Otherwise: `numpy.copyto(dst, src)`

### `to_categorical`

[thinc/util.py:248-285]()

`to_categorical(Y, n_classes=None, *, label_smoothing=0.0)` converts an integer class array to a float one-hot matrix.

- `Y`: `IntsXd` — array of class indices.
- `n_classes`: if `None`, inferred as `max(Y) + 1`.
- `label_smoothing`: distributes `label_smoothing / (n_classes - 1)` probability mass to non-gold classes and assigns `1 - label_smoothing` to the gold class.

Raises `ValueError` if `label_smoothing < 0`, or if `label_smoothing >= (n_classes - 1) / n_classes`, or if `n_classes <= 1` when smoothing is enabled.

Implementation: builds an `n_classes × n_classes` label distribution matrix once, then indexes it with `Y`.

### `get_width`

[thinc/util.py:288-313]()

`get_width(X, *, dim=-1)` infers the feature width of a batch, accepting any of the common thinc batch types:

| Input type | Returns |
|---|---|
| `Ragged` | `get_width(X.data, dim=dim)` |
| `Padded` | `get_width(X.data, dim=dim)` |
| Array with `.shape` | `X.shape[dim]` (or `0` for 0-d, `max + 1` for 1-d) |
| `list` / `tuple` | `get_width(X[0], dim=dim)` |

### `get_array_module`

[thinc/util.py:75-86]()

`get_array_module(arr)` returns `numpy` for numpy arrays and `cupy` for cupy arrays. Raises `ValueError` for other types.

### `to_numpy`

[thinc/util.py:177-183]()

`to_numpy(data)` converts a cupy array to numpy via `.get()`, passes numpy arrays through unchanged, and falls back to `numpy.array(data)` for other types.

### `fix_random_seed`

[thinc/util.py:93-103]()

`fix_random_seed(seed=0)` sets random seeds across all active frameworks:
- `random.seed(seed)`
- `numpy.random.seed(seed)`
- `torch.manual_seed(seed)` (if torch available)
- `cupy.random.seed(seed)` (if CuPy GPU available)
- `torch.cuda.manual_seed_all(seed)` + deterministic cuDNN flags (if both torch CUDA and cupy GPU available)

---

## Recursive Traversal

These two functions walk arbitrarily nested Python data structures (lists, tuples, dicts, and `ArgsKwargs`) and apply a predicate.

### `convert_recursive`

[thinc/util.py:337-362]()

```
convert_recursive(is_match, convert_item, obj) -> obj (same structure)
```

If `is_match(obj)` is true, returns `convert_item(obj)`. Otherwise recursively descends into dicts, lists, tuples, and `ArgsKwargs`, rebuilding the container of the same type with converted leaves.

Used by framework shims (e.g. `PyTorchShim`) to convert all arrays inside an `ArgsKwargs` batch.

### `iterate_recursive`

[thinc/util.py:365-380]()

```
iterate_recursive(is_match, obj) -> generator of matching items
```

Yields all items anywhere in the nested structure for which `is_match` returns `True`. Same traversal rules as `convert_recursive`.

---

## `partial`

[thinc/util.py:517-525]()

A thin wrapper around `functools.partial` that copies the original function's `__doc__` onto the partial object. This preserves docstrings when layer factory functions create specialised variants of generic layers.

---

## Validation Infrastructure

### `DataValidationError`

[thinc/util.py:528-544]()

A `ValueError` subclass raised when model forward pass input/output types fail validation. The constructor formats a table of field-level errors using `wasabi.table`. Fields:

| Argument | Description |
|---|---|
| `name` | Model name string |
| `X` | Input object (used for `type(X)` display) |
| `Y` | Output object |
| `errors` | List of dicts with `loc` and `msg` keys (Pydantic error format) |

### `validate_fwd_input_output`

[thinc/util.py:547-588]()

Called during `Model.initialize` to check that the forward function signature has exactly 3 parameters (`model, X, is_train`). The type-annotation validation against actual data is currently disabled pending Pydantic v2 compatibility work (see comments at [thinc/util.py:561-587]()).

### `data_validation` context manager

[thinc/util.py:599-605]()

`data_validation(validation: bool)` is a thread-safe context manager that temporarily sets the `DATA_VALIDATION` context variable. When `True`, models attempt to validate forward pass types. Backed by a `ContextVar[bool]` named `"DATA_VALIDATION"`.

### `ArrayInfo`

[thinc/util.py:620-638]()

A `@dataclass` holding a `shape` and `dtype`. Used during backpropagation to assert that the gradient array matches the forward output's shape and dtype. Methods:

- `ArrayInfo.from_array(arr)` — construct from an existing array.
- `check_consistency(arr)` — raises `ValueError` if shape or dtype differs.

---

## Profiling

### `use_nvtx_range`

[thinc/util.py:608-617]()

`use_nvtx_range(message, id_color=-1)` is a context manager that, when CuPy is available, wraps the enclosed code in an NVTX range marker using `cupy.cuda.nvtx.RangePush` / `RangePop`. NVTX ranges appear as labelled regions in CUDA profiling tools (Nsight Systems, nvprof). When CuPy is not installed, the context manager is a no-op.

---

## Internal Helpers

### `make_tempfile`

[thinc/util.py:591-596]()

`make_tempfile(mode="r")` is a context manager that creates a named temporary file, yields it, then closes and deletes it. Used in serialisation tests.

### `DATA_VALIDATION` context variable

[thinc/util.py:46]()

A `ContextVar[bool]` initialised to `False`. Controls whether runtime type validation is active. Manipulated through the `data_validation` context manager.

---

## Dependency Map

The diagram below shows how `util.py` relates to other thinc modules and external libraries.

```mermaid
graph TD
    util["thinc/util.py"]

    compat["thinc/compat.py\nhas_cupy, has_torch,\ncupy, torch, tf, mx"]
    backends["thinc/backends/__init__.py\nget_current_ops\nset_current_ops\nget_ops"]
    types["thinc/types.py\nArrayXd, FloatsXd,\nIntsXd, Ragged, Padded,\nArgsKwargs"]
    api["thinc/api.py\n(re-exports util symbols)"]

    numpy_lib["numpy"]
    cupy_lib["cupy"]
    torch_lib["torch"]
    tf_lib["tensorflow"]
    mx_lib["mxnet"]

    util --> compat
    util --> backends
    util --> types
    util --> numpy_lib
    api --> util

    is_cupy_array["is_cupy_array()"] --> cupy_lib
    xp2torch["xp2torch()"] --> torch_lib
    xp2tensorflow["xp2tensorflow()"] --> tf_lib
    xp2mxnet["xp2mxnet()"] --> mx_lib

    util --> is_cupy_array
    util --> xp2torch
    util --> xp2tensorflow
    util --> xp2mxnet
```

Sources: [thinc/util.py:1-54](), [thinc/backends/__init__.py:1-20]()

---

