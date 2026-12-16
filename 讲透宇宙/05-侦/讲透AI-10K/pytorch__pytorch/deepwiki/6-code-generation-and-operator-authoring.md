<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · page 6 Code Generation and Operator Authoring · fetched 2026-11-19 -->

# Code Generation and Operator Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aten/src/ATen/Version.cpp](aten/src/ATen/Version.cpp)
- [aten/src/ATen/core/boxing/BoxedKernel.h](aten/src/ATen/core/boxing/BoxedKernel.h)
- [aten/src/ATen/core/boxing/BoxedKernel_impl.h](aten/src/ATen/core/boxing/BoxedKernel_impl.h)
- [aten/src/ATen/core/boxing/KernelFunction.h](aten/src/ATen/core/boxing/KernelFunction.h)
- [aten/src/ATen/core/boxing/KernelFunction_impl.h](aten/src/ATen/core/boxing/KernelFunction_impl.h)
- [aten/src/ATen/core/dispatch/DispatchKeyExtractor.h](aten/src/ATen/core/dispatch/DispatchKeyExtractor.h)
- [aten/src/ATen/core/dispatch/Dispatcher.h](aten/src/ATen/core/dispatch/Dispatcher.h)
- [aten/src/ATen/cpu/vec/sve/vec_float.h](aten/src/ATen/cpu/vec/sve/vec_float.h)
- [aten/src/ATen/cpu/vec/vec.h](aten/src/ATen/cpu/vec/vec.h)
- [aten/src/ATen/cpu/vec/vec128/vec128_bfloat16_neon.h](aten/src/ATen/cpu/vec/vec128/vec128_bfloat16_neon.h)
- [aten/src/ATen/cpu/vec/vec128/vec128_float_neon.h](aten/src/ATen/cpu/vec/vec128/vec128_float_neon.h)
- [aten/src/ATen/cpu/vec/vec256/vsx/vec256_float_vsx.h](aten/src/ATen/cpu/vec/vec256/vsx/vec256_float_vsx.h)
- [aten/src/ATen/cpu/vml.h](aten/src/ATen/cpu/vml.h)
- [aten/src/ATen/native/DispatchStub.cpp](aten/src/ATen/native/DispatchStub.cpp)
- [aten/src/ATen/native/DispatchStub.h](aten/src/ATen/native/DispatchStub.h)
- [aten/src/ATen/native/cpu/LerpKernel.cpp](aten/src/ATen/native/cpu/LerpKernel.cpp)
- [aten/src/ATen/native/cpu/UnaryOpsKernel.cpp](aten/src/ATen/native/cpu/UnaryOpsKernel.cpp)
- [aten/src/ATen/test/vec_test_all_types.cpp](aten/src/ATen/test/vec_test_all_types.cpp)
- [c10/core/impl/LocalDispatchKeySet.cpp](c10/core/impl/LocalDispatchKeySet.cpp)
- [c10/core/impl/LocalDispatchKeySet.h](c10/core/impl/LocalDispatchKeySet.h)
- [cmake/Codegen.cmake](cmake/Codegen.cmake)
- [cmake/Modules/FindARM.cmake](cmake/Modules/FindARM.cmake)
- [test/test_custom_ops.py](test/test_custom_ops.py)
- [test/test_python_dispatch.py](test/test_python_dispatch.py)
- [torch/_inductor/runtime/debug_utils.py](torch/_inductor/runtime/debug_utils.py)
- [torch/_library/autograd.py](torch/_library/autograd.py)
- [torch/_library/custom_ops.py](torch/_library/custom_ops.py)
- [torch/_library/fake_impl.py](torch/_library/fake_impl.py)
- [torch/_ops.py](torch/_ops.py)
- [torch/_strobelight/cli_function_profiler.py](torch/_strobelight/cli_function_profiler.py)
- [torch/csrc/utils/python_dispatch.cpp](torch/csrc/utils/python_dispatch.cpp)
- [torch/library.py](torch/library.py)
- [torchgen/gen.py](torchgen/gen.py)

</details>



This page provides an overview of the systems used to define, generate, and extend operators within the PyTorch ecosystem. It covers the `torchgen` infrastructure for internal ATen operations, the `torch.library` system for custom user extensions, and the Stable ABI for version-agnostic C++ development.

## torchgen: ATen Code Generator

`torchgen` is the core code generation engine that powers the ATen library. It consumes `native_functions.yaml`, which serves as the single source of truth for operator schemas, variants (function, method, inplace), and dispatch configurations.

The system automates the creation of:
*   **C++ Dispatcher Boilerplate**: Code that routes calls from the `at::` namespace to specific backend implementations like CPU, CUDA, or XPU via the `c10::Dispatcher` [aten/src/ATen/core/dispatch/Dispatcher.h:1-50]().
*   **Functionalization and Decompositions**: Generation of functional versions of in-place and view operations to support AOTAutograd, and the registration of Python-based decompositions.
*   **NativeFunction Model**: A rich Python object model used during generation to represent operator properties like aliasing, mutability, and dispatch keys [torchgen/model.py:1-100](), [torchgen/native_function_generation.py:1-30]().
*   **C Shims**: Automatic generation of stable C interfaces for ATen ops, used by AOTInductor to bridge the gap between compiled artifacts and C++ execution [torchgen/gen_aoti_c_shim.py:39-42]().

Title: "Code Entity Mapping: YAML Definitions to C++ Dispatcher"
```mermaid
graph TD
    subgraph "Natural Language / YAML Space"
        YAML_DEF["native_functions.yaml"] -- "Defines operator" --> OP_SCHEMA["Operator Schema"]
    end

    subgraph "Python Entity Space"
        OP_SCHEMA -- "Parsed by" --> PARSED_YAML["torchgen.gen.parse_native_yaml_struct"]
        PARSED_YAML -- "Instantiates" --> NAT_FUNC["torchgen.model.NativeFunction"]
    end

    subgraph "C++ Entity Space (Generated)"
        NAT_FUNC -- "Codegen via" --> DISP_REG["c10::Dispatcher::registerSymbol"]
        DISP_REG -- "Routes to" --> C10_DISP["c10::Dispatcher"]
    end

    style NAT_FUNC stroke-width:2px
    style C10_DISP stroke-width:2px
```
Sources: [torchgen/model.py:1-100](), [torchgen/native_function_generation.py:1-30](), [aten/src/ATen/core/dispatch/Dispatcher.h:1-50](), [torchgen/gen_aoti_c_shim.py:39-42](), [torchgen/gen.py:176-200]()

For details on the generator's internals, the `NativeFunction` model, and how it handles decompositions and functionalization, see [torchgen: ATen Code Generator](#6.1).

Sources: [torchgen/model.py:1-100](), [torchgen/native_function_generation.py:1-30](), [aten/src/ATen/core/dispatch/Dispatcher.h:1-50](), [torchgen/gen_aoti_c_shim.py:39-42]()

## Custom Operators and Library Extension

PyTorch provides the `torch.library` API to allow users to author new operators that integrate seamlessly with the compilation stack. This system ensures that custom ops support features like `FakeTensor` (for tracing without data), Autograd, and hardware acceleration.

Key components include:
*   **`@custom_op`**: A high-level decorator for defining new operators in Python with support for schema inference and mutation tracking [torch/_library/custom_ops.py:67-130](), [torch/library.py:40]().
*   **`register_fake` / `register_meta`**: Essential for providing meta-functions that allow `torch.compile` and `FakeTensorMode` to reason about output shapes and dtypes without executing the kernel [torch/library.py:35](), [torch/_library/fake_impl.py:1-20]().
*   **Schema Inference**: Tools to automatically derive operator schemas from Python function signatures and type hints [torch/library.py:22](), [torch/_library/custom_ops.py:132-138]().
*   **Autograd Integration**: Mechanics for registering backward formulas that hook into PyTorch's `autograd.Function` logic [torch/_library/autograd.py:24-50](), [torch/_library/autograd.py:132-150]().
*   **Validation**: Utilities to ensure custom operators correctly implement aliasing and mutation rules as defined in their schema [torch/library.py:67-149](), [test/test_custom_ops.py:214-219]().

For details on authoring and registering extensions, see [Custom Operators and Library Extension](#6.2).

Sources: [torch/library.py:1-176](), [torch/_library/custom_ops.py:67-173](), [torch/_library/autograd.py:24-150](), [torch/_library/fake_impl.py:1-20](), [test/test_custom_ops.py:1-219]()

## AOTI C Shim and Stable ABI

The **LibTorch Stable ABI** and the **AOTInductor C Shim** are designed to decouple extensions and compiled models from specific versions of the PyTorch C++ runtime. This is achieved through a multi-layered shim architecture that translates between rich C++ types and stable C primitives.

### The Shim Architecture
The system transitions from high-level C++ types to stable C types to ensure binary compatibility across releases.

Title: "Code Entity Mapping: Python to Stable C ABI"
```mermaid
graph TD
    subgraph "Natural Language / Python Space"
        PY_OP["torch.library.custom_op"] -- "Defines" --> SCHEMA["c10::FunctionSchema"]
        PY_REG["register_fake"] -- "Provides" --> META["Meta Implementation"]
    end

    subgraph "C++ Entity Space (Internal)"
        SCHEMA -- "Parsed by" --> DISP["c10::Dispatcher"]
        DISP -- "Invokes" --> KERNEL["c10::OperatorKernel"]
        KERNEL -- "Calls" --> PY_KERN["torch::impl::dispatch::PythonKernelHolder"]
    end

    subgraph "Stable ABI Layer (Binary Boundary)"
        PY_KERN -- "Dispatches to" --> SHIM_C["aoti_torch_aten_add_Tensor"]
        SHIM_C -- "Uses" --> S_IVALUE["StableIValue"]
        S_IVALUE -- "Points to" --> T_HANDLE["AtenTensorHandle"]
    end

    style SHIM_C stroke-width:2px
    style T_HANDLE stroke-width:2px
```
Sources: [torch/csrc/utils/python_dispatch.cpp:87-104](), [torch/csrc/utils/python_dispatch.cpp:173-184](), [torch/_library/custom_ops.py:77-113]()

### Key Components
*   **Python Kernel Dispatch**: The `PythonKernelHolder` class manages the transition from the C++ dispatcher back into Python-defined kernels or through to C shims [torch/csrc/utils/python_dispatch.cpp:87-117]().
*   **Stable Representation**: Using `SafePyObject` and `IValue` stacks to maintain state across different interpreter boundaries [torch/csrc/utils/python_dispatch.cpp:15-20](), [torch/csrc/utils/python_dispatch.cpp:173-177]().

Title: "Operator Registration Mapping"
| Component | Responsibility | Code Entity |
| :--- | :--- | :--- |
| **Schema** | Defines Op Signature | `torch.library.define` [torch/library.py:31]() |
| **Meta/Fake** | Shape/Dtype Prop | `torch.library.register_fake` [torch/library.py:35]() |
| **Autograd** | Backward Formula | `make_autograd_impl` [torch/_library/autograd.py:24]() |
| **Dispatch** | Backend Routing | `c10::Dispatcher` [aten/src/ATen/core/dispatch/Dispatcher.h:10]() |

Sources: [torch/csrc/utils/python_dispatch.cpp:1-184](), [torch/library.py:1-44](), [torch/_library/autograd.py:1-150]()

For details on building version-agnostic extensions and using the AOTInductor C shim, see [AOTI C Shim and Stable ABI](#6.3).

## Python-Native Ops and DSL Kernels (torch/_native)

The `torch/_native` subsystem enables authoring PyTorch operators directly in Python, often leveraging Domain-Specific Languages (DSLs) for GPU kernels. This approach allows for rapid prototyping and flexible implementation strategies.

Key aspects include:
*   **Conditional Dispatcher Override Registry**: This system allows Python-defined implementations to override C++ kernels based on specific conditions, enabling dynamic routing of operations [torch/library.py:53](), [torch/library.py:191-196]().
*   **Lazy Import Rules**: To avoid unnecessary overhead, DSLs and CUDA initialization are lazily imported, ensuring they are only loaded when required by an active kernel [torch/_C/__init__.pyi.in:31-45]().
*   **DSL Registry**: A mechanism to register and manage various DSLs like Triton, CuteDSL, FlyDSL, Helion, and nvmath, providing a unified interface for kernel development.
*   **JIT vs. AOT Implementations**: Operators can have both Just-In-Time (JIT) and Ahead-Of-Time (AOT) compiled implementations, allowing for optimization based on deployment scenarios.

For detailed examples and usage of this subsystem, see [Python-Native Ops and DSL Kernels (torch/_native)](#6.4).

Sources: [torch/library.py:53](), [torch/library.py:191-196]()

## Native AOT Build Pipeline

The Native AOT (Ahead-Of-Time) build pipeline, primarily managed by `tools/native_aot` and `torchgen/native_aot_decl`, is a two-stage process for generating highly optimized, standalone C-ABI compatible artifacts. This pipeline is crucial for deploying PyTorch models in environments where Python or JIT compilation is not feasible or desired.

The pipeline involves:
*   **Stage 1 Codegen**: During this initial stage, declaration modules are parsed. These declarations define the interfaces for the AOT-compiled kernels without requiring the full PyTorch runtime.
*   **Stage 2 Export**: This stage expands spec grids and compiles DSL kernels for specific architectures. It generates C-ABI headers, object files, and JSON marshalling sidecars, which facilitate data exchange between the compiled kernels and the calling environment.
*   **Toolchain Contracts**: Each kind of artifact (e.g., for different DSLs or hardware targets) adheres to specific toolchain contracts, ensuring compatibility and correct compilation.
*   **Artifact Linking**: The generated artifacts are eventually linked into `libtorch_cuda` or other target libraries, making them available for deployment.

For a comprehensive understanding of the Native AOT build process, including its two stages, toolchain contracts, and artifact linking, see [Native AOT Build Pipeline](#6.5).

Sources: [cmake/Codegen.cmake:1-180](), [torchgen/native_aot.py:1-20]()

---
**Child Pages:**
*   [torchgen: ATen Code Generator](#6.1)
*   [Custom Operators and Library Extension](#6.2)
*   [AOTI C Shim and Stable ABI](#6.3)
*   [Python-Native Ops and DSL Kernels (torch/_native)](#6.4)
*   [Native AOT Build Pipeline](#6.5)

---

