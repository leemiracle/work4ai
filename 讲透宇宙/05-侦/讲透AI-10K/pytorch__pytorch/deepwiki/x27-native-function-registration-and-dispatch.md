<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Native Function Registration and Dispatch · fetched 2026-11-19 -->

# Native Function Registration and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aten/src/ATen/core/boxing/BoxedKernel.h](aten/src/ATen/core/boxing/BoxedKernel.h)
- [aten/src/ATen/core/boxing/BoxedKernel_impl.h](aten/src/ATen/core/boxing/BoxedKernel_impl.h)
- [aten/src/ATen/core/boxing/KernelFunction.h](aten/src/ATen/core/boxing/KernelFunction.h)
- [aten/src/ATen/core/boxing/KernelFunction_impl.h](aten/src/ATen/core/boxing/KernelFunction_impl.h)
- [aten/src/ATen/core/dispatch/DispatchKeyExtractor.h](aten/src/ATen/core/dispatch/DispatchKeyExtractor.h)
- [aten/src/ATen/core/dispatch/Dispatcher.h](aten/src/ATen/core/dispatch/Dispatcher.h)
- [aten/src/ATen/native/BatchLinearAlgebra.cpp](aten/src/ATen/native/BatchLinearAlgebra.cpp)
- [aten/src/ATen/native/Distributions.h](aten/src/ATen/native/Distributions.h)
- [aten/src/ATen/native/mps/kernels/BinaryKernel.metal](aten/src/ATen/native/mps/kernels/BinaryKernel.metal)
- [aten/src/ATen/native/mps/kernels/Distributions.metal](aten/src/ATen/native/mps/kernels/Distributions.metal)
- [aten/src/ATen/native/mps/kernels/LinearAlgebra.h](aten/src/ATen/native/mps/kernels/LinearAlgebra.h)
- [aten/src/ATen/native/mps/kernels/LinearAlgebra.metal](aten/src/ATen/native/mps/kernels/LinearAlgebra.metal)
- [aten/src/ATen/native/mps/operations/BinaryKernel.mm](aten/src/ATen/native/mps/operations/BinaryKernel.mm)
- [aten/src/ATen/native/mps/operations/BinaryOps.mm](aten/src/ATen/native/mps/operations/BinaryOps.mm)
- [aten/src/ATen/native/mps/operations/Distributions.mm](aten/src/ATen/native/mps/operations/Distributions.mm)
- [aten/src/ATen/native/mps/operations/LinearAlgebra.mm](aten/src/ATen/native/mps/operations/LinearAlgebra.mm)
- [aten/src/ATen/native/native_functions.yaml](aten/src/ATen/native/native_functions.yaml)
- [c10/core/impl/LocalDispatchKeySet.cpp](c10/core/impl/LocalDispatchKeySet.cpp)
- [c10/core/impl/LocalDispatchKeySet.h](c10/core/impl/LocalDispatchKeySet.h)
- [c10/metal/error.h](c10/metal/error.h)
- [c10/metal/random.h](c10/metal/random.h)
- [test/distributions/test_distributions.py](test/distributions/test_distributions.py)
- [test/test_custom_ops.py](test/test_custom_ops.py)
- [test/test_mps.py](test/test_mps.py)
- [test/test_python_dispatch.py](test/test_python_dispatch.py)
- [torch/_dynamo/polyfills/__init__.py](torch/_dynamo/polyfills/__init__.py)
- [torch/_inductor/runtime/debug_utils.py](torch/_inductor/runtime/debug_utils.py)
- [torch/_library/autograd.py](torch/_library/autograd.py)
- [torch/_library/custom_ops.py](torch/_library/custom_ops.py)
- [torch/_library/fake_impl.py](torch/_library/fake_impl.py)
- [torch/_ops.py](torch/_ops.py)
- [torch/_strobelight/cli_function_profiler.py](torch/_strobelight/cli_function_profiler.py)
- [torch/csrc/utils/python_dispatch.cpp](torch/csrc/utils/python_dispatch.cpp)
- [torch/library.py](torch/library.py)
- [torch/testing/_internal/common_methods_invocations.py](torch/testing/_internal/common_methods_invocations.py)
- [torch/testing/_internal/common_mps.py](torch/testing/_internal/common_mps.py)
- [torch/testing/_internal/opinfo/definitions/linalg.py](torch/testing/_internal/opinfo/definitions/linalg.py)

</details>



## Purpose and Scope

This document provides an in-depth technical explanation of the PyTorch ATen native function registration and dispatch system. It covers the structure and fields of `aten/src/ATen/native/native_functions.yaml` (`[aten/src/ATen/native/native_functions.yaml:1-50]()`), the dynamic dispatch key selection mechanism implemented via `c10::impl::computeDispatchKeySet` (`[aten/src/ATen/core/dispatch/DispatchKeyExtractor.h:24-47]()`), the `c10::Dispatcher` and boxing layers (`[torch/csrc/utils/python_dispatch.cpp:87-184](), [aten/src/ATen/core/dispatch/Dispatcher.h]()`), and an end-to-end workflow for adding a custom operator using `torch.library` (`[torch/_library/custom_ops.py:67-76](), [torch/library.py:28-44]()`).

---

## Native Functions YAML: Operator Definition

PyTorch native operators are centrally defined in `native_functions.yaml` within `aten/src/ATen/native/`. This file is the primary authoritative source parsed by `torchgen` (`[torchgen/gen.py:110-116]()`) to generate C++ signatures, dispatch tables, and Python bindings.

### Structure and Key Fields

```yaml
- func: add.Tensor(Tensor self, Tensor other, *, Scalar alpha=1) -> Tensor
  variants: function, method
  dispatch:
    CPU: add_cpu_kernel
    CUDA: add_cuda_kernel
  manual_cpp_binding: False
  tags: [out_variant, functionalize]
```

- **`func`**: Declares the operator signature, including namespace, operator name, overload name, input parameters, mutability annotations (e.g., `Tensor(a!)` for in-place modifications), and default values. Parsed by `torchgen` (`[torchgen/gen.py:110-116]()`).
- **`variants`**: Dictates whether the operator is bound as a free function (`torch.ops.aten.add.Tensor`), a tensor method (`Tensor.add`), or both (`[aten/src/ATen/native/native_functions.yaml:9-11]()`).
- **`dispatch`**: Maps individual dispatch keys (`CPU`, `CUDA`, `MPS`) to backend-specific C++ kernel function symbols (`[aten/src/ATen/native/native_functions.yaml:96-104]()`).
- **`manual_cpp_binding`**: Boolean flag instructing the generator whether to bypass automatic C++ wrapper generation (`[aten/src/ATen/native/native_functions.yaml:41-44]()`).
- **`tags`**: Supplemental metadata tags (such as `pt2_compliant_tag`, `out_variant`, `inplace`) that guide compiler transformations, functionalization, and autograd rule generation.

Sources: [aten/src/ATen/native/native_functions.yaml:1-50](), [torchgen/gen.py:110-116]()

---

## Dispatch Key System and Key Selection

The dispatch key system allows PyTorch to route operator calls dynamically based on tensor properties (device type, layout, wrapper subclass state) and execution contexts (Autograd, Functionalization, tracing modes).

### Dispatch Key Selection Mechanics

When an operator is invoked, `c10::impl::computeDispatchKeySet` computes the active dispatch key set by combining the tensor's native key set with thread-local storage (`TLS`) state (included and excluded keys) (`[aten/src/ATen/core/dispatch/DispatchKeyExtractor.h:24-47]()`):

```cpp
inline DispatchKeySet computeDispatchKeySet(
    DispatchKeySet ks,
    DispatchKeySet key_mask) {
  c10::impl::LocalDispatchKeySet local =
      c10::impl::tls_local_dispatch_key_set();
  return (((ks | local.included_) - local.excluded_) & key_mask);
}
```

### Core Dispatch Keys

| Dispatch Key                      | Description                              | Example Function        |
|----------------------------------|------------------------------------------|------------------------|
| `CPU`                            | CPU backend kernel                      | `add_cpu`               |
| `CUDA`                           | CUDA GPU kernel                        | `add_cuda`              |
| `MPS`                            | Apple Metal GPU backend                | `add_mps`               |
| `Meta`                           | Meta backend for shape/dtype inference | `meta_take()`           |
| `CompositeExplicitAutograd`      | Fallback explicit Autograd composite   | `_fw_primal`            |
| `CompositeImplicitAutograd`      | Functional decompositions               | `fill_scalar`           |

Sources: [aten/src/ATen/core/dispatch/DispatchKeyExtractor.h:24-47](), [c10/core/impl/LocalDispatchKeySet.h]()

---

## Dispatch Architecture, Boxing Layer, and Data Flow

The `c10::Dispatcher` manages operator registration, caching, and routing. Depending on the invocation source, calls flow through either unboxed C++ entry points or boxed interpreter paths (`[aten/src/ATen/core/dispatch/Dispatcher.h](), [aten/src/ATen/core/boxing/BoxedKernel.h]()`).

### Natural Language Space to Code Entity Space: Dispatch Dataflow

Diagram mapping user invocation concepts to concrete dispatcher classes and execution paths:

```mermaid
graph TB
    subgraph NaturalLanguageSpace[""Natural Language Space""]
        UserPythonCall[""Python Operator Invocation (e.g. torch.ops.aten.add.Tensor)""]
    end

    subgraph CodeEntitySpaceDispatchAndBoxing[""Code Entity Space""]
        OpOverload[""OpOverload (__call__ in torch/_ops.py)""]
        Dispatcher[""c10::Dispatcher (aten/src/ATen/core/dispatch/Dispatcher.h)""]
        DispatchKeyExtractor[""c10::DispatchKeyExtractor (aten/src/ATen/core/dispatch/DispatchKeyExtractor.h)""]
        BoxedKernel[""c10::BoxedKernel / PythonKernelHolder (torch/csrc/utils/python_dispatch.cpp)""]
    end

    subgraph BackendImplementationsSpace[""Backend Implementations Space""]
        CPUImpl[""at::native::add_cpu_kernel""]
        CUDAImpl[""at::native::add_cuda_kernel""]
    end

    UserPythonCall --> OpOverload
    OpOverload --> Dispatcher
    Dispatcher --> DispatchKeyExtractor
    DispatchKeyExtractor --> BoxedKernel
    BoxedKernel --> CPUImpl
    BoxedKernel --> CUDAImpl
```

Sources: [aten/src/ATen/core/dispatch/Dispatcher.h](), [aten/src/ATen/core/dispatch/DispatchKeyExtractor.h:128-179](), [torch/csrc/utils/python_dispatch.cpp:87-118](), [torch/_ops.py:110-112]()

---

## Adding an Operator End-to-End

Adding a custom operator involves defining its schema, implementing the forward pass, and registering it with the PyTorch dispatch machinery via `torch.library` (`[torch/_library/custom_ops.py:67-76](), [torch/library.py:28-44]()`).

### Natural Language Space to Code Entity Space: Custom Op Authoring

```mermaid
graph LR
    subgraph NaturalLanguageSpace[""Natural Language Space""]
        OpDefinition[""Define Custom Operator with Type Annotations""]
    end

    subgraph CodeEntitySpaceCustomOps[""Code Entity Space""]
        CustomOpDecorator[""torch.library.custom_op (torch/_library/custom_ops.py)""]
        InferSchema[""torch.library.infer_schema (torch/_library/infer_schema.py)""]
        LibraryRegistration[""torch.library.Library (torch/library.py)""]
        DispatcherRegistry[""c10::Dispatcher::singleton().define()""]
    end

    OpDefinition --> CustomOpDecorator
    CustomOpDecorator --> InferSchema
    InferSchema --> LibraryRegistration
    LibraryRegistration --> DispatcherRegistry
```

- **Definition**: Use `@custom_op` to wrap a Python function, specifying mutated arguments via `mutates_args` (`[torch/_library/custom_ops.py:67-76]()`).
- **Schema Inference**: PyTorch automatically inspects type hints to build a function schema unless an explicit schema string is provided (`[torch/_library/custom_ops.py:103-107]()`).
- **Registration**: The operator is registered in the global dispatcher registry, making it accessible through `torch.ops.<namespace>.<name>` (`[test/test_custom_ops.py:214-219]()`).

Sources: [torch/_library/custom_ops.py:67-138](), [torch/library.py:28-44](), [test/test_custom_ops.py:214-219]()

---

## Testing Framework Integration: OpInfo System

Operators are validated across devices, datatypes, and gradient modes using the `OpInfo` and `op_db` testing infrastructure (`[test/test_custom_ops.py:42-49]()`).

- **OpInfo**: Defines sample inputs, expected properties, and reference implementations for operators (`[test/test_custom_ops.py:42-49]()`).
- **Device-Type Tests**: Instantiated across CPU, CUDA, and other backends using `instantiate_device_type_tests` (`[test/test_custom_ops.py:44-46]()`).

Sources: [test/test_custom_ops.py:42-49](), [test/test_meta.py:49-54]()

---

## Summary

This page outlined the native function registration and dispatch subsystem:
- Operators are declared in `native_functions.yaml` and parsed by `torchgen` (`[torchgen/gen.py:110-116]()`).
- Dispatch keys are computed dynamically using `c10::impl::computeDispatchKeySet` (`[aten/src/ATen/core/dispatch/DispatchKeyExtractor.h:24-47]()`).
- The `c10::Dispatcher` routes execution between unboxed and boxed (`c10::BoxedKernel`) implementations (`[aten/src/ATen/core/dispatch/Dispatcher.h](), [torch/csrc/utils/python_dispatch.cpp:87-118]()`).
- Custom operators are authored and registered via `torch.library.custom_op` (`[torch/_library/custom_ops.py:67-76]()`).

---

## Sources
- [aten/src/ATen/native/native_functions.yaml:1-50]()
- [torchgen/gen.py:110-116]()
- [aten/src/ATen/core/dispatch/DispatchKeyExtractor.h:24-47]()
- [aten/src/ATen/core/dispatch/DispatchKeyExtractor.h:128-179]()
- [c10/core/impl/LocalDispatchKeySet.h]()
- [c10/core/TensorImpl.cpp:143-165]()
- [aten/src/ATen/core/dispatch/Dispatcher.h]()
- [aten/src/ATen/core/boxing/BoxedKernel.h]()
- [torch/csrc/utils/python_dispatch.cpp:87-184]()
- [torch/_ops.py:110-112]()
- [torch/_library/custom_ops.py:67-138]()
- [torch/library.py:28-44]()
- [test/test_custom_ops.py:42-49]()
- [test/test_custom_ops.py:214-219]()
- [test/test_meta.py:49-54]()

---

