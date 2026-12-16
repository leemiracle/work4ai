<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Meta Kernels, Decompositions, and Stateless RNG · fetched 2026-11-19 -->

# Meta Kernels, Decompositions, and Stateless RNG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aten/src/ATen/cpu/StatelessPhilox4x32.h](aten/src/ATen/cpu/StatelessPhilox4x32.h)
- [aten/src/ATen/cuda/StatelessPhilox4x32.cuh](aten/src/ATen/cuda/StatelessPhilox4x32.cuh)
- [aten/src/ATen/native/Activation.cpp](aten/src/ATen/native/Activation.cpp)
- [aten/src/ATen/native/BinaryOps.cpp](aten/src/ATen/native/BinaryOps.cpp)
- [aten/src/ATen/native/BinaryOps.h](aten/src/ATen/native/BinaryOps.h)
- [aten/src/ATen/native/ComplexHelper.h](aten/src/ATen/native/ComplexHelper.h)
- [aten/src/ATen/native/Correlation.cpp](aten/src/ATen/native/Correlation.cpp)
- [aten/src/ATen/native/Integration.cpp](aten/src/ATen/native/Integration.cpp)
- [aten/src/ATen/native/Itertools.cpp](aten/src/ATen/native/Itertools.cpp)
- [aten/src/ATen/native/PhiloxStatelessRNG.cpp](aten/src/ATen/native/PhiloxStatelessRNG.cpp)
- [aten/src/ATen/native/PhiloxStatelessRNG.h](aten/src/ATen/native/PhiloxStatelessRNG.h)
- [aten/src/ATen/native/TensorCompare.cpp](aten/src/ATen/native/TensorCompare.cpp)
- [aten/src/ATen/native/TensorFactories.cpp](aten/src/ATen/native/TensorFactories.cpp)
- [aten/src/ATen/native/cuda/AbsKernel.cu](aten/src/ATen/native/cuda/AbsKernel.cu)
- [aten/src/ATen/native/cuda/ForeachUnaryOp.cu](aten/src/ATen/native/cuda/ForeachUnaryOp.cu)
- [aten/src/ATen/native/cuda/PhiloxDistribution.cu](aten/src/ATen/native/cuda/PhiloxDistribution.cu)
- [aten/src/ATen/native/cuda/PhiloxKeySplit.cu](aten/src/ATen/native/cuda/PhiloxKeySplit.cu)
- [aten/src/ATen/native/cuda/Sort.cpp](aten/src/ATen/native/cuda/Sort.cpp)
- [test/distributed/tensor/test_decompositions.py](test/distributed/tensor/test_decompositions.py)
- [test/expect/HasDecompTest.test_has_decomposition.expect](test/expect/HasDecompTest.test_has_decomposition.expect)
- [test/export/test_export_opinfo.py](test/export/test_export_opinfo.py)
- [test/jit/test_builtins.py](test/jit/test_builtins.py)
- [test/test_decomp.py](test/test_decomp.py)
- [test/test_meta.py](test/test_meta.py)
- [test/test_ops.py](test/test_ops.py)
- [test/test_privateuseone_python_backend.py](test/test_privateuseone_python_backend.py)
- [test/test_stateless_rng.py](test/test_stateless_rng.py)
- [test/test_unary_ufuncs.py](test/test_unary_ufuncs.py)
- [torch/_decomp/decompositions.py](torch/_decomp/decompositions.py)
- [torch/_meta_registrations.py](torch/_meta_registrations.py)
- [torch/_refs/__init__.py](torch/_refs/__init__.py)
- [torch/_refs/_conversions.py](torch/_refs/_conversions.py)
- [torch/_refs/nn/functional/__init__.py](torch/_refs/nn/functional/__init__.py)
- [torch/func/_random.py](torch/func/_random.py)

</details>



This page covers the technical architecture of PyTorch's meta kernel registry (`torch._meta_registrations`), the decomposition tables (`torch._decomp`), and the stateless Philox random number generation (RNG) subsystem (`torch.func._random`, `_philox_*` ATen ops, and `StatelessPhilox4x32` kernels). These three components are foundational to PyTorch's compilation stack, `torch.export`, `FakeTensorMode`, and functional transformations by decoupling symbolic shape/dtype propagation from physical device execution and stateful PRNG tracking.

---

## 1. Meta Kernel Registry (`torch._meta_registrations`)

Meta kernels (or "meta implementations") calculate the metadata (shape, dtype, layout, device, strides, and memory format) of an operation's output without allocating physical device memory or executing floating-point/integer compute. They are registered against ATen operators via the `register_meta` decorator or C++ `TORCH_META_FUNC` macros.

### Python Registration and Implementation
Python meta kernels reside primarily in `torch/_meta_registrations.py`. The `register_meta` helper maps operators to their metadata-only execution functions [torch/_meta_registrations.py:66-76]().

```python
# Conceptual flow of a Python meta registration
@register_meta([aten.linspace, aten.logspace])
@out_wrapper()
def meta_linspace_logspace(
    start,
    end,
    steps,
    base=None,
    dtype=None,
    device=None,
    layout=torch.strided,
    pin_memory=False,
    requires_grad=False,
):
    # Validates input dimensions and types, returning an empty meta tensor
    ...
    return torch.empty((steps,), dtype=dtype, device="meta", ...)
```
[torch/_meta_registrations.py:66-173]()

### C++ Meta Implementations
In the C++ ATen dispatch layer, meta functions are declared using `TORCH_META_FUNC` inside `at::meta` namespaces. For example, elementwise and reduction comparison operators like `clamp` implement their meta checks and tensor shape creation logic in `aten/src/ATen/native/TensorCompare.cpp` [aten/src/ATen/native/TensorCompare.cpp:79-135]().

```mermaid
graph TD
    OpCall["Operator Invocation"] --> Dispatcher["ATen Dispatcher"]
    Dispatcher --> MetaKey["DispatchKey::Meta"]
    MetaKey --> PyMeta["torch/_meta_registrations.py:register_meta"]
    MetaKey --> CppMeta["at::meta::TORCH_META_FUNC (TensorCompare.cpp)"]
    PyMeta --> MetaTensor["Meta Tensor Output (Shape/Dtype/Strides)"]
    CppMeta --> MetaTensor
```
*Figure 1: Dispatch flow to Python and C++ meta kernel implementations.*

**Sources:**
- `torch/_meta_registrations.py` [torch/_meta_registrations.py:1-174]()
- `aten/src/ATen/native/TensorCompare.cpp` [aten/src/ATen/native/TensorCompare.cpp:79-135]()

---

## 2. Decomposition Tables (`torch._decomp`)

Decompositions break down high-level, composite, or compound ATen operations into simpler core/primitive ATen operations (defined in `torch._prims`) or composition references (`torch._refs`). This reduction step simplifies downstream lowering in TorchInductor and ensures compatibility with statically exported graph requirements.

### Registration and Type Casting
Decompositions are registered using the `@register_decomposition` decorator found in `torch._decomp/decompositions.py`. They often wrap functions with type-promotion and computation-dtype cast helpers like `type_casts` [torch/_decomp/decompositions.py:58-97]() and `pw_cast_for_opmath` [torch/_decomp/decompositions.py:105-107]().

```python
@register_decomposition(aten.tanh_backward)
@out_wrapper("grad_input")
@pw_cast_for_opmath
def tanh_backward(out_grad: Tensor, y: Tensor):
    return out_grad * (1 - y * y).conj_physical()
```
[torch/_decomp/decompositions.py:125-130]()

### Core ATen Decompositions
The decomposition table `decomposition_table` maps `OpOverload` instances to their lowered Python implementations. Testing suites such as `test/test_decomp.py` verify consistency between native operator execution and their decomposed counterparts [test/test_decomp.py:60-80]().

```mermaid
graph TD
    ComplexOp["Composite ATen Op (e.g., aten.tanh_backward)"] --> DecompositionLookup["torch._decomp.decomposition_table"]
    DecompositionLookup --> TypeCast["Type Promotion & Opmath Cast (type_casts)"]
    TypeCast --> CoreOps["Primitive ATen / Core Ops (torch._prims / torch._refs)"]
    CoreOps --> InductorLowering["TorchInductor Low-Level Lowering"]
```
*Figure 2: Decomposition pipeline transforming compound operators into core primitives.*

**Sources:**
- `torch/_decomp/decompositions.py` [torch/_decomp/decompositions.py:58-130]()
- `test/test_decomp.py` [test/test_decomp.py:60-80]()

---

## 3. Stateless Philox RNG Subsystem

Traditional PyTorch random number generation relies on global generator state (`torch.Generator`), which is inherently stateful, side-effecting, and difficult to trace cleanly in static graphs or parallel execution environments. The stateless Philox RNG subsystem provides a functional, deterministic counter-based PRNG model using the Philox 4x32 algorithm.

### Python API (`torch.func._random`)
The `torch.func._random` module provides functional PRNG primitives [test/test_stateless_rng.py:40-63]():
* `random.key(seed, device=...)`: Initializes a 1D `torch.uint64` tensor of shape `(2,)` representing the base PRNG key state [test/test_stateless_rng.py:42-45]().
* `random.split(key, num_splits)`: Derives multiple independent sub-keys from a parent key, returning a tensor of shape `(*batch, num_splits, 2)` [test/test_stateless_rng.py:65-71]().
* `random.fold_in(key, data)`: Mixes additional entropy or step offsets into an existing key [test/test_stateless_rng.py:101-103]().

### ATen Ops and Hardware Kernels
Stateless RNG operations lower to `_philox_*` ATen operators. These operators are backed by hardware-optimized CPU and CUDA implementations:
* **CPU Kernel**: Implemented via `StatelessPhilox4x32.h` [aten/src/ATen/cpu/StatelessPhilox4x32.h]() using vectorized vector loads where applicable.
* **CUDA Kernel**: Implemented via `StatelessPhilox4x32.cuh` [aten/src/ATen/cuda/StatelessPhilox4x32.cuh]() and CUDA distribution sources (`PhiloxDistribution.cu`, `PhiloxKeySplit.cu`), executing parallel counter updates across thread blocks without synchronization bottlenecks.

```mermaid
graph TD
    UserCode["Python Code (torch.func._random)"] --> KeyGen["random.key(seed) -> uint64[2]"]
    KeyGen --> Split["random.split(key, N) -> uint64[N, 2]"]
    Split --> StatelessOp["ATen _philox_* Operators"]
    StatelessOp --> CPUEngine["CPU: StatelessPhilox4x32.h"]
    StatelessOp --> CUDAEngine["CUDA: StatelessPhilox4x32.cuh"]
    CPUEngine --> RandomTensor["Deterministic Random Tensor Output"]
    CUDAEngine --> RandomTensor
```
*Figure 3: Data flow for stateless Philox random number generation.*

**Sources:**
- `torch/func/_random.py` [torch/func/_random.py:1-100]()
- `test/test_stateless_rng.py` [test/test_stateless_rng.py:40-110]()
- `aten/src/ATen/cpu/StatelessPhilox4x32.h` [aten/src/ATen/cpu/StatelessPhilox4x32.h]()
- `aten/src/ATen/cuda/StatelessPhilox4x32.cuh` [aten/src/ATen/cuda/StatelessPhilox4x32.cuh]()

---

## 4. Interaction with Tracing, FakeTensors, and Export

During static graph capture (`torch.export`) and symbolic tracing, meta kernels and decompositions act in concert with `FakeTensorMode` to validate shapes, dtypes, and side effects without touching physical hardware memory.

### FakeTensor Integration
When `FakeTensorMode` intercepts execution, any operation invoked on a tensor delegates to its registered meta kernel to infer output metadata. If an operator lacks a native meta kernel, PyTorch checks the global decomposition table (`decomposition_table`) to decompose it into operators that do have meta implementations.

```python
# Example verification pattern in export tests
mode = FakeTensorMode(allow_non_fake_inputs=True)
with mode:
    args, kwargs = pytree.tree_map_only(torch.Tensor, to_fake_device, (args, kwargs))
    ep = torch.export.export(m, args)
```
[test/export/test_export_opinfo.py:86-115]()

### Summary of Interacting Subsystems
| Subsystem | Primary Role | Key Code Artifacts |
| :--- | :--- | :--- |
| **Meta Registrations** | Compute output shapes, dtypes, and strides without allocation. | `torch/_meta_registrations.py`, `at::meta` [torch/_meta_registrations.py:66-76](), [aten/src/ATen/native/TensorCompare.cpp:79-135]() |
| **Decompositions** | Reduce composite operations down to core primitive blocks. | `torch/_decomp/decompositions.py` [torch/_decomp/decompositions.py:58-130]() |
| **Stateless RNG** | Provide functional, seed-split PRNG streams suitable for export. | `torch.func._random`, `StatelessPhilox4x32.cuh` [test/test_stateless_rng.py:40-63](), [aten/src/ATen/cuda/StatelessPhilox4x32.cuh]() |

**Sources:**
- `test/export/test_export_opinfo.py` [test/export/test_export_opinfo.py:83-125]()
- `torch/_meta_registrations.py` [torch/_meta_registrations.py:66-76]()
- `torch/_decomp/decompositions.py` [torch/_decomp/decompositions.py:58-130]()

---

