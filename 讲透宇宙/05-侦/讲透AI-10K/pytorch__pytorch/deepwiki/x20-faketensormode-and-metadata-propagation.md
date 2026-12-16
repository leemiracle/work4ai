<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page FakeTensorMode and Metadata Propagation · fetched 2026-11-19 -->

# FakeTensorMode and Metadata Propagation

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
- [aten/src/ATen/native/tags.yaml](aten/src/ATen/native/tags.yaml)
- [test/custom_operator/test_infer_schema_annotation.py](test/custom_operator/test_infer_schema_annotation.py)
- [test/custom_operator/test_inplace_tag.py](test/custom_operator/test_inplace_tag.py)
- [test/custom_operator/test_out_variant.py](test/custom_operator/test_out_variant.py)
- [test/distributed/tensor/test_decompositions.py](test/distributed/tensor/test_decompositions.py)
- [test/expect/HasDecompTest.test_has_decomposition.expect](test/expect/HasDecompTest.test_has_decomposition.expect)
- [test/export/test_export_opinfo.py](test/export/test_export_opinfo.py)
- [test/inductor/test_mkldnn_pattern_matcher.py](test/inductor/test_mkldnn_pattern_matcher.py)
- [test/jit/test_builtins.py](test/jit/test_builtins.py)
- [test/test_decomp.py](test/test_decomp.py)
- [test/test_fake_tensor.py](test/test_fake_tensor.py)
- [test/test_meta.py](test/test_meta.py)
- [test/test_ops.py](test/test_ops.py)
- [test/test_privateuseone_python_backend.py](test/test_privateuseone_python_backend.py)
- [test/test_stateless_rng.py](test/test_stateless_rng.py)
- [test/test_unary_ufuncs.py](test/test_unary_ufuncs.py)
- [tools/testing/discover_tests.py](tools/testing/discover_tests.py)
- [torch/_decomp/decompositions.py](torch/_decomp/decompositions.py)
- [torch/_dynamo/polyfills/itertools.py](torch/_dynamo/polyfills/itertools.py)
- [torch/_higher_order_ops/auto_functionalize.py](torch/_higher_order_ops/auto_functionalize.py)
- [torch/_higher_order_ops/base_hop.py](torch/_higher_order_ops/base_hop.py)
- [torch/_higher_order_ops/while_loop.py](torch/_higher_order_ops/while_loop.py)
- [torch/_inductor/fx_passes/ddp_fusion.py](torch/_inductor/fx_passes/ddp_fusion.py)
- [torch/_inductor/runtime/runtime_utils.py](torch/_inductor/runtime/runtime_utils.py)
- [torch/_library/utils.py](torch/_library/utils.py)
- [torch/_meta_registrations.py](torch/_meta_registrations.py)
- [torch/_refs/__init__.py](torch/_refs/__init__.py)
- [torch/_refs/_conversions.py](torch/_refs/_conversions.py)
- [torch/_refs/nn/functional/__init__.py](torch/_refs/nn/functional/__init__.py)
- [torch/_subclasses/fake_impls.py](torch/_subclasses/fake_impls.py)
- [torch/_subclasses/fake_tensor.py](torch/_subclasses/fake_tensor.py)
- [torch/_subclasses/functional_tensor.py](torch/_subclasses/functional_tensor.py)
- [torch/csrc/distributed/autograd/engine/dist_engine.cpp](torch/csrc/distributed/autograd/engine/dist_engine.cpp)
- [torch/func/_random.py](torch/func/_random.py)
- [torch/sparse/__init__.py](torch/sparse/__init__.py)
- [torch/utils/_pytree.py](torch/utils/_pytree.py)
- [torchgen/model.py](torchgen/model.py)
- [torchgen/native_function_generation.py](torchgen/native_function_generation.py)

</details>



## Purpose and Scope

This page documents `FakeTensorMode` and `FakeTensor`, key constructs in PyTorch's infrastructure for tracing tensor operations using only tensor metadata like shape, stride, dtype, and device, without performing real memory allocation or computation. This mechanism is fundamental to the `torch.export` and `torch.compile` pipelines, enabling shape and dtype propagation via metadata-only kernels.

The page explains:
- The design and internals of `FakeTensorMode` and `FakeTensor`.
- How metadata-only kernels are registered and used for shape/dtype inference via `torch._meta_registrations` and `torch._decomp`.
- The integration of symbolic shapes for dynamic dimension tracking.
- The role of `FakeTensor` in export, compilation, and AOT Autograd.
- Performance considerations including caching (`_CacheKeyState`).

For details on symbolic shapes themselves, see [Symbolic Shapes and Dynamic Dimensions (2.3.2)](). For the broader export API, see [Export API and ExportedProgram (2.3.1)](). For AOT Autograd’s use of `FakeTensorMode`, see [AOT Autograd Pipeline (2.4.1)]().

Sources: [torch/_subclasses/fake_tensor.py:34-47](), [test/test_fake_tensor.py:48-58]()

---

## Core Components

`FakeTensorMode` is a `TorchDispatchMode` that intercepts all tensor operations (`aten` ops) and redirects them to **meta implementations** that produce output tensor metadata only, without executing real kernels. Operations under `FakeTensorMode` return `FakeTensor` instances — tensor subclasses that contain metadata but no actual storage or data.

### Key classes and roles

| Component | Location | Role |
| :--- | :--- | :--- |
| `FakeTensorMode` | [torch/_subclasses/fake_tensor.py:34-47]() | Dispatch mode intercepting ops and managing fake tensors. |
| `FakeTensor` | [torch/_subclasses/fake_tensor.py:39-47]() | Tensor subclass holding metadata only. |
| `FakeTensorConverter` | [torch/_subclasses/fake_tensor.py:40-40]() | Converts real tensors to `FakeTensor`. |
| `MetaConverter` | [torch/_subclasses/meta_utils.py:30-36]() | Converts storage and tensors to meta device equivalents. |
| `FakeTensorProp` | [test/test_fake_tensor.py:59-59]() | FX pass for propagating metadata in graphs. |
| `ShapeEnv` | [test/test_fake_tensor.py:49-58]() | Manages symbolic dimensions and constraints. |
| `StatelessSymbolicContext` | [test/test_fake_tensor.py:49-58]() | Context for creating symbolic dimension annotations. |

### Diagram: Core Classes and Code Entities

```mermaid
classDiagram
    class FakeTensorMode {
        +ShapeEnv shape_env
        +FakeTensorConverter fake_tensor_converter
        +from_tensor(tensor, source, symbolic_context)
        +__torch_dispatch__(func, types, args, kwargs)
    }
    class FakeTensorConverter {
        +WeakIdKeyDictionary tensor_memo
        +from_real_tensor(fake_mode, t, make_constant)
    }
    class MetaConverter {
        +__call__(t)
    }
    class FakeTensor {
        +FakeTensorMode fake_mode
        +Tensor constant
        +shape
        +stride()
    }
    class ShapeEnv {
        +list guards
        +evaluate_expr(expr)
        +create_symbol()
    }
    class StatelessSymbolicContext {
        +list dynamic_sizes
        +list dynamic_strides
    }

    FakeTensorMode --> FakeTensorConverter : "manages"
    FakeTensorConverter --> MetaConverter : "uses"
    FakeTensorMode ..> FakeTensor : "instantiates"
    FakeTensor --> FakeTensorMode : "references"
    FakeTensorMode --> ShapeEnv : "coordinates symbols"
    FakeTensorMode --> StatelessSymbolicContext : "annotates tensors"
```
Sources: [torch/_subclasses/fake_tensor.py:34-47](), [torch/_subclasses/meta_utils.py:30-36](), [test/test_fake_tensor.py:48-60]()

---

## Interception of Operations and Metadata-only Execution

When `FakeTensorMode` is enabled, every ATen operation triggers `FakeTensorMode.__torch_dispatch__`. Instead of running the real kernel, the mode attempts to find a **meta kernel** or registered implementation that computes output metadata (shape, dtype, strides) from input metadata alone.

- Meta kernels are registered using decorators like `register_meta` in [torch/_meta_registrations.py:66-76]() and internal dispatch tables.
- When the meta kernel is found, it constructs an output tensor on the `"meta"` device with appropriate metadata shape but without data allocation.
- The output is wrapped in a `FakeTensor` referencing the current `FakeTensorMode` instance, maintaining symbolic information.

### Exception handling for limitations

Certain operations are not representable by metadata-only reasoning:
- `DynamicOutputShapeException`: Output shape depends on actual tensor values (e.g., `torch.nonzero`) — cannot be traced symbolically [torch/_subclasses/fake_tensor.py:190-192]().
- `DataDependentOutputException`: Operation requires data to produce results, no meta kernel available [torch/_subclasses/fake_tensor.py:195-197]().
- `UnsupportedOperatorException`: No meta kernel or decomposition found; the op is unsupported in `FakeTensorMode` [torch/_subclasses/fake_tensor.py:200-202]().

### Diagram: Operation Dispatch and Fallback Flow

```mermaid
sequenceDiagram
    participant User as "UserCode"
    participant FTM as "FakeTensorMode"
    participant Meta as "register_meta"
    participant Fallback as "run_fallback_kernel"
    participant FE as "FakeTensor"

    User->>FTM: "aten.op(args...)"
    FTM->>Meta: "lookup_meta_kernel(aten.op)"
    alt "meta_kernel found"
        Meta->>FTM: "output metadata tensor (meta device)"
        FTM->>FE: "wrap output tensor as FakeTensor"
        FE-->>User: "output FakeTensor"
    else "no_meta_kernel"
        FTM->>Fallback: "run_fallback_kernel(op, args)"
        Fallback-->>User: "fallback result"
    end
```
Sources: [torch/_subclasses/fake_tensor.py:34-47](), [torch/_subclasses/fake_impls.py:40-48](), [torch/_meta_registrations.py:66-76]()

---

## Metadata Propagation and Symbolic Shapes

FakeTensorMode heavily integrates with the symbolic shape system (`SymInt`, `SymFloat`, `SymBool`), enabling dynamic dimension tracking during tracing.

- `FakeTensor`'s `shape` and `stride` members contain symbolic expressions managed by the associated `ShapeEnv`.
- `ShapeEnv` maintains guards and constraints on symbolic variables representing dynamic tensor sizes [test/test_fake_tensor.py:49-58]().
- Meta kernels operate on symbolic shapes rather than concrete integers to propagate symbolic dimensionality.

### Metadata extraction and symbolic conversion

Key methods include `extract_tensor_metadata` which extracts shape, strides, dtype, and device from a tensor [test/test_fake_tensor.py:38-38](). Creating symbolic tensors during tracing involves `StatelessSymbolicContext` which annotates tensors to mark which dimensions are dynamic/unbacked [test/test_fake_tensor.py:119-125]().

### Diagram: Metadata Flow During Symbolic Execution

```mermaid
sequenceDiagram
    participant User as "UserCodeOrTorchDynamo"
    participant FTM as "FakeTensorMode"
    participant Decomp as "register_decomposition"
    participant SE as "ShapeEnv"

    User->>FTM: "aten.add(x, y) with symbolic shapes"
    FTM->>Decomp: "apply decomposition or meta kernel"
    Decomp->>FTM: "output tensor metadata (on meta device)"
    FTM->>SE: "update symbolic constraints with broadcasted shapes"
    FTM-->>User: "return FakeTensor wrapping output metadata"
```
Sources: [test/test_fake_tensor.py:48-127](), [torch/_decomp/decompositions.py:21-35]()

---

## Meta Kernel Registrations and Decompositions

All meta kernels and decompositions are registered via infrastructure mechanisms such as `register_meta` in [torch/_meta_registrations.py:66-76]() and `@register_decomposition` in [torch/_decomp/decompositions.py:21-21]().

These functions:
- Validate input arguments for shape and dtype.
- Perform broadcasting, type promotion (e.g., `elementwise_meta` in [torch/_meta_registrations.py:79-96]()), and arithmetic on symbolic sizes.
- Return a tensor created on the `"meta"` device with the computed shape and dtype.

### Decompositions in `decompositions.py` and `_meta_registrations.py`

Decompositions transform complex ops into simpler primitive ops with existing meta kernels, enabling shape inference in composite operations [torch/_decomp/decompositions.py:125-130]().

Sources: [torch/_meta_registrations.py:66-96](), [torch/_decomp/decompositions.py:21-35](), [torch/_decomp/decompositions.py:125-130]()

---

## Role of FakeTensor in Export and Compilation

### Export Pipeline (`torch.export`)

During export, `FakeTensorMode`:
- Creates symbolic placeholders for tensors to trace purely shape/dtype computation.
- Enables building static FX graphs with symbolic shape tracking [test/test_fake_tensor.py:108-127]().
- Interacts with symbolic constraints and guards to represent arbitrary dynamic shapes.

### `torch.compile` (Dynamo) and AOT Autograd

- Dynamo uses `FakeTensorMode` to materialize metadata for inputs and outputs while tracing kernels.
- AOT Autograd traces joint forward-backward graphs inside `FakeTensorMode` to collect metadata and mutation information.

Sources: [test/test_fake_tensor.py:108-127](), [torch/_subclasses/fake_tensor.py:34-47]()

---

## Performance and Caching Considerations

Creating fake tensors for every operation during large graph tracing can be costly. PyTorch provides caching mechanisms to expedite `FakeTensor` creation:

- The flag `fake_tensor_cache_enabled` toggles caching and cross-checks [test/test_fake_tensor.py:96-97]().
- `_CacheKeyState` keys cached fake tensor results to avoid redundant computations [torch/_subclasses/fake_tensor.py:53-53]().
- When no meta kernel exists, `run_fallback_kernel` can execute a representative real kernel on small inputs to infer metadata [torch/_subclasses/fake_impls.py:45-47]().

### Diagram: Caching Architecture

```mermaid
classDiagram
    class _CacheKeyState {
        +op
        +inputs_metadata
        +hash()
    }
    class FakeTensorCache {
        +dict cache
        +get(op, inputs)
        +put(op, inputs, output)
    }

    FakeTensorMode --> FakeTensorCache : "uses for caching"
    FakeTensorCache --> _CacheKeyState : "indexes by"
```
Sources: [test/test_fake_tensor.py:96-98](), [torch/_subclasses/fake_tensor.py:53-54](), [torch/_subclasses/fake_impls.py:45-47]()

---

## References

- `torch/_subclasses/fake_tensor.py:34-47` — `FakeTensorMode` and `FakeTensor` implementation.
- `torch/_subclasses/fake_impls.py:40-48` — Fallback kernel execution and exceptions.
- `torch/_meta_registrations.py:66-76` — `register_meta` decorator and meta registrations.
- `torch/_decomp/decompositions.py:21-35` — Decompositions supporting meta propagation.
- `test/test_fake_tensor.py:48-60` — Tests and utilities illustrating `FakeTensorMode` and `ShapeEnv`.

---

