<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/thinc · page 4 Backends · fetched 2026-11-19 -->

# Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/backends/__init__.py](thinc/backends/__init__.py)
- [thinc/backends/_custom_kernels.cu](thinc/backends/_custom_kernels.cu)
- [thinc/backends/_custom_kernels.py](thinc/backends/_custom_kernels.py)
- [thinc/backends/cpu_kernels.hh](thinc/backends/cpu_kernels.hh)
- [thinc/backends/cupy_ops.py](thinc/backends/cupy_ops.py)
- [thinc/backends/numpy_ops.pxd](thinc/backends/numpy_ops.pxd)
- [thinc/backends/numpy_ops.pyx](thinc/backends/numpy_ops.pyx)
- [thinc/backends/ops.py](thinc/backends/ops.py)
- [thinc/tests/backends/test_ops.py](thinc/tests/backends/test_ops.py)
- [thinc/tests/model/test_validation.py](thinc/tests/model/test_validation.py)
- [thinc/tests/test_types.py](thinc/tests/test_types.py)
- [thinc/types.py](thinc/types.py)
- [thinc/util.py](thinc/util.py)
- [website/docs/api-backends.md](website/docs/api-backends.md)

</details>



This page introduces thinc's hardware-abstraction layer: the `Ops` class hierarchy, the concrete CPU and GPU backend implementations, and the API for selecting and switching backends at runtime. The information here is a summary; detailed documentation for each topic is in the sub-pages:

- For the full `Ops` method reference, see [The Ops Interface](#4.1).
- For CPU-specific kernels and BLIS integration, see [NumpyOps: CPU Backend](#4.2).
- For GPU-specific CUDA kernels and CuPy integration, see [CupyOps: GPU Backend](#4.3).
- For backend selection functions and context managers, see [Backend Management](#4.4).

---

## Purpose

Every `Model` in thinc performs array operations through an `Ops` instance attached to it as `model.ops`. The `Ops` abstraction decouples layer code from the underlying hardware: a layer that calls `model.ops.gemm(...)` works identically whether the model is running on a CPU with NumPy or a GPU with CuPy. The backend system also manages which backend is active globally, and provides utilities for switching between them.

---

## Class Hierarchy

**Diagram: Ops class hierarchy and their source files**

```mermaid
graph TD
    Ops["Ops\nthinc/backends/ops.py\nBase class"]
    NumpyOps["NumpyOps\nthinc/backends/numpy_ops.pyx\nCPU backend"]
    CupyOps["CupyOps\nthinc/backends/cupy_ops.py\nCUDA GPU backend"]
    MPSOps["MPSOps\nthinc/backends/mps_ops.py\nApple MPS backend"]
    AppleOps["AppleOps\nthinc_apple_ops (external)\nApple CPU backend"]

    Ops --> NumpyOps
    Ops --> CupyOps
    Ops --> MPSOps
    NumpyOps --> AppleOps
```

Sources: [thinc/backends/ops.py:60-66](), [thinc/backends/numpy_ops.pyx:47-63](), [thinc/backends/cupy_ops.py:20-31](), [thinc/backends/__init__.py:82-112]()

| Class | File | Device | Array Module |
|---|---|---|---|
| `Ops` | `thinc/backends/ops.py` | base/CPU | `numpy` |
| `NumpyOps` | `thinc/backends/numpy_ops.pyx` | CPU | `numpy` |
| `CupyOps` | `thinc/backends/cupy_ops.py` | CUDA GPU | `cupy` |
| `MPSOps` | `thinc/backends/mps_ops.py` | Apple MPS | `numpy`/torch |
| `AppleOps` | `thinc_apple_ops` (plugin) | Apple CPU | `numpy` |

---

## The `Ops` Base Class

`Ops` is defined in [thinc/backends/ops.py:60-66](). It sets two class-level attributes:

- `name = "base"` — a string identifier used by the registry.
- `xp = numpy` — the array module. Subclasses override this (`cupy` for `CupyOps`).

Every method on `Ops` has a default implementation that uses `self.xp`. Subclasses selectively override methods to provide faster implementations using Cython, BLIS, or CUDA kernels.

**Diagram: How Models access and use the Ops interface**

```mermaid
flowchart LR
    ModelInstance["model.ops\nOps instance"]
    xp["ops.xp\nnumpy or cupy"]
    alloc["ops.alloc / ops.alloc2f\narray allocation"]
    gemm["ops.gemm\nmatrix multiply"]
    activations["ops.relu / ops.gelu\n/ ops.softmax / ..."]
    seq["ops.seq2col\n/ ops.flatten\n/ ops.pad"]
    batch["ops.minibatch\n/ ops.multibatch"]

    ModelInstance --> xp
    ModelInstance --> alloc
    ModelInstance --> gemm
    ModelInstance --> activations
    ModelInstance --> seq
    ModelInstance --> batch
```

Sources: [thinc/backends/ops.py:60-265]()

### Key Method Categories

| Category | Representative Methods |
|---|---|
| Allocation | `alloc`, `alloc1f`, `alloc2f`, `alloc3f`, `alloc4f`, `alloc_f`, `alloc1i`, `alloc2i` |
| Array conversion | `asarray`, `asarray2f`, `asarray1i`, `as_contig`, `to_numpy` |
| Linear algebra | `gemm`, `affine` |
| Activations (forward) | `relu`, `gelu`, `gelu_approx`, `softmax`, `sigmoid`, `mish`, `swish`, `dish`, `maxout` |
| Activations (backward) | `backprop_relu`, `backprop_gelu`, `backprop_softmax`, `backprop_mish`, ... |
| Sequence ops | `seq2col`, `backprop_seq2col`, `flatten`, `unflatten`, `pad`, `unpad` |
| Padded sequences | `list2padded`, `padded2list` |
| Reduction | `reduce_mean`, `reduce_sum`, `reduce_max`, `reduce_first`, `reduce_last` |
| Batching | `minibatch`, `multibatch` |
| Misc | `get_dropout_mask`, `hash`, `scatter_add`, `gather_add`, `adam`, `position_encode` |

---

## NumpyOps: CPU Backend

`NumpyOps` is compiled from [thinc/backends/numpy_ops.pyx](). It overrides performance-critical methods with:

1. **BLIS** — single-threaded GEMM via `blis.py.gemm`, activated when `use_blis=True` (the default). Controlled by the `use_blis` attribute. Falls back to `super().gemm()` if BLIS is unavailable.
2. **Cython kernels** — typed, low-level implementations of `relu`, `backprop_relu`, `mish`, `backprop_mish`, `maxout`, `backprop_maxout`, `seq2col`, `backprop_seq2col`, `reduce_mean`, `reduce_sum`, `reduce_max`, `hash`.
3. **C++ kernels** — the Cython code calls into [thinc/backends/cpu_kernels.hh](), a templated C++ header with functions like `cpu_relu`, `cpu_mish`, `cpu_maxout`, `cpu_reduce_mean`, `seq2col`, etc.

The `cblas()` method returns a `CBlas` object (from [thinc/backends/cblas.pyx]()), which provides a table of C BLAS function pointers used in the sparse linear layer.

**Diagram: NumpyOps kernel dispatch**

```mermaid
flowchart TD
    NumpyOpsMethod["NumpyOps method\ne.g. relu, gemm, seq2col"]
    dtypeCheck{"dtype == float32\nor float64?"}
    BlisCheck{"use_blis == True?"}
    CythonKernel["Cython kernel\nnumpy_ops.pyx"]
    CppKernel["C++ template\ncpu_kernels.hh"]
    BlisGemm["blis.py.gemm"]
    BaseOps["Ops base class\nnumpy fallback"]

    NumpyOpsMethod --> dtypeCheck
    dtypeCheck -- yes --> BlisCheck
    dtypeCheck -- no --> BaseOps
    BlisCheck -- gemm + yes --> BlisGemm
    BlisCheck -- other methods --> CythonKernel
    CythonKernel --> CppKernel
    BlisCheck -- gemm + no --> BaseOps
```

Sources: [thinc/backends/numpy_ops.pyx:91-103](), [thinc/backends/numpy_ops.pyx:104-116](), [thinc/backends/cpu_kernels.hh:1-50]()

---

## CupyOps: GPU Backend

`CupyOps` is defined in [thinc/backends/cupy_ops.py:20-31](). It sets `xp = cupy` and overrides methods to dispatch to custom CUDA kernels when the input dtype is `float32` or `float64`. For other dtypes it falls back to `super()` (i.e., the `Ops` base).

Custom CUDA kernels are written in [thinc/backends/_custom_kernels.cu]() and compiled via `cupy.RawModule` in [thinc/backends/_custom_kernels.py:64-70](). Each kernel is wrapped by a `LazyKernel` object that defers compilation to first use.

**Diagram: CupyOps kernel dispatch**

```mermaid
flowchart TD
    CupyOpsMethod["CupyOps method\ne.g. gelu, maxout, seq2col"]
    dtypeCheck{"dtype in\nfloat32 / float64?"}
    CustomKernel["cupy.RawKernel\n_custom_kernels.cu"]
    LazyKernel["LazyKernel wrapper\n_custom_kernels.py"]
    BaseOps["Ops base class\ncupy fallback"]
    CublasNorm["cublas.nrm2\nfor clip_gradient"]

    CupyOpsMethod --> dtypeCheck
    dtypeCheck -- yes --> LazyKernel
    LazyKernel --> CustomKernel
    dtypeCheck -- no --> BaseOps
    CupyOpsMethod -- clip_gradient --> CublasNorm
```

Sources: [thinc/backends/cupy_ops.py:46-284](), [thinc/backends/_custom_kernels.py:73-172](), [thinc/backends/_custom_kernels.cu:1-60]()

### Kernels provided by `_custom_kernels.cu`

| Kernel | Forward | Backward |
|---|---|---|
| `seq2col` | ✓ | ✓ |
| `pad` | ✓ | — |
| `gather_add` | ✓ | — |
| `maxout` | ✓ | ✓ |
| `clipped_linear` | ✓ | ✓ |
| `dish` | ✓ | ✓ |
| `gelu` | ✓ | ✓ |
| `mish` | ✓ | ✓ |
| `swish` | ✓ | ✓ |
| `hard_swish` | — | ✓ |
| `hard_swish_mobilenet` | — | ✓ |
| `reduce_sum` | ✓ | ✓ |
| `reduce_mean` | ✓ | ✓ |
| `reduce_max` | ✓ | ✓ |

`CupyOps` also uses cuBLAS via the `cublas` import for computing the Frobenius norm inside `clip_gradient` [thinc/backends/cupy_ops.py:254-264]().

The `adam` optimizer step is implemented as a `cupy.ElementwiseKernel` defined at [thinc/backends/cupy_ops.py:351-358]().

---

## Backend Management

The active backend is stored in a `ContextVar` called `context_ops` defined in [thinc/backends/__init__.py:22](). All functions for inspecting or changing the backend live in [thinc/backends/__init__.py]() and [thinc/util.py]().

**Diagram: Backend management function relationships**

```mermaid
flowchart LR
    get_current_ops["get_current_ops()\nreturns active Ops"]
    set_current_ops["set_current_ops(ops)\nsets context_ops ContextVar"]
    get_ops["get_ops(name)\nlooks up by ops.name in registry"]
    use_ops["use_ops(name)\ncontext manager, restores on exit"]
    require_cpu["require_cpu()\nsets NumpyOps as active"]
    prefer_gpu["prefer_gpu(gpu_id)\nuses GPU if available"]
    require_gpu["require_gpu(gpu_id)\nraises if no GPU"]
    set_active_gpu["set_active_gpu(gpu_id)\nsets cupy + torch device"]
    context_ops["context_ops\nContextVar[Optional[Ops]]"]

    get_current_ops --> context_ops
    set_current_ops --> context_ops
    get_ops --> registry["registry.ops\n(all registered backends)"]
    use_ops --> get_ops
    use_ops --> set_current_ops
    require_cpu --> set_current_ops
    require_gpu --> set_current_ops
    require_gpu --> set_active_gpu
    prefer_gpu --> require_gpu
```

Sources: [thinc/backends/__init__.py:93-143](), [thinc/util.py:200-235]()

### Function Reference

| Function | Location | Description |
|---|---|---|
| `get_current_ops()` | `thinc/backends/__init__.py` | Returns the currently active `Ops` instance. Initializes to CPU if not set. |
| `set_current_ops(ops)` | `thinc/backends/__init__.py` | Sets the active `Ops` instance in the `ContextVar`. |
| `get_ops(name)` | `thinc/backends/__init__.py` | Instantiates an `Ops` by name. The special name `"cpu"` returns the best CPU backend (including `AppleOps` if installed). |
| `use_ops(name)` | `thinc/backends/__init__.py` | Context manager that temporarily sets the active backend and restores it on exit. |
| `require_cpu()` | `thinc/util.py` | Forces CPU execution. |
| `prefer_gpu(gpu_id)` | `thinc/util.py` | Enables GPU if available, returns `True`/`False`. |
| `require_gpu(gpu_id)` | `thinc/util.py` | Enables GPU, raises `ValueError` if unavailable. |
| `set_active_gpu(gpu_id)` | `thinc/util.py` | Sets the active CUDA device in both CuPy and PyTorch. |
| `get_array_ops(arr)` | `thinc/backends/__init__.py` | Returns `CupyOps` for a CuPy array, `NumpyOps` otherwise. |

### GPU Memory Allocators

When running PyTorch and CuPy together, their separate memory pools can cause out-of-memory errors. Two functions in [thinc/backends/__init__.py:44-79]() route CuPy's allocator through PyTorch or TensorFlow:

- `use_pytorch_for_gpu_memory()` — sets `cupy.cuda.set_allocator` to a PyTorch-backed pool (`cupy_pytorch_allocator` from `thinc/backends/_cupy_allocators.py`).
- `use_tensorflow_for_gpu_memory()` — sets `cupy.cuda.set_allocator` to a TensorFlow-backed pool.
- `set_gpu_allocator("pytorch" | "tensorflow")` — dispatches to one of the above.

---

## Backend Registration

All concrete `Ops` subclasses are registered in `registry.ops` using the `@registry.ops("Name")` decorator. This means `get_ops("numpy")` will return a `NumpyOps()` instance, and `get_ops("cupy")` will return a `CupyOps()` instance.

```
@registry.ops("NumpyOps")   # thinc/backends/numpy_ops.pyx:47
class NumpyOps(Ops): ...

@registry.ops("CupyOps")   # thinc/backends/cupy_ops.py:20
class CupyOps(Ops): ...
```

The `get_ops("cpu")` function also checks for optionally-installed backends by name, preferring `"apple"` or `"bigendian"` over plain `"numpy"` when they are present [thinc/backends/__init__.py:93-112]().

---

## How Models Pick Up the Backend

When a `Model` is constructed, it receives the `Ops` instance that was current at construction time. After construction, the model's `ops` attribute is fixed to that instance. Device transfer methods (`to_gpu`, `to_cpu`) replace the `ops` attribute and move parameter arrays to the target device.

This means `set_current_ops` (or `require_gpu`) should be called *before* constructing models if GPU execution is desired. See [The Model Class](#3.1) for how `model.ops` is set and used.

Sources: [thinc/backends/__init__.py:22-28](), [thinc/backends/ops.py:60-70]()

---

