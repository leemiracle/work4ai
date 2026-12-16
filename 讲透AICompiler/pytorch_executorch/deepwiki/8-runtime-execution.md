<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/executorch · page 8 Runtime Execution · fetched 2026-11-17 -->

# Runtime Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/native/extension/module/BUCK](backends/native/extension/module/BUCK)
- [backends/native/extension/module/MethodMetaBridge.cpp](backends/native/extension/module/MethodMetaBridge.cpp)
- [backends/native/extension/module/MethodMetaBridge.h](backends/native/extension/module/MethodMetaBridge.h)
- [backends/native/runtime/MethodMeta.cpp](backends/native/runtime/MethodMeta.cpp)
- [backends/native/runtime/TensorInfo.cpp](backends/native/runtime/TensorInfo.cpp)
- [backends/native/runtime/TensorInfo.h](backends/native/runtime/TensorInfo.h)
- [backends/native/runtime/test/MethodMetaTest.cpp](backends/native/runtime/test/MethodMetaTest.cpp)
- [devtools/size_analysis_tool/size_analysis_tool_test.py](devtools/size_analysis_tool/size_analysis_tool_test.py)
- [exir/passes/external_constants_pass.py](exir/passes/external_constants_pass.py)
- [extension/android/executorch_android/consumer-proguard-rules.pro](extension/android/executorch_android/consumer-proguard-rules.pro)
- [extension/android/executorch_android/src/main/java/org/pytorch/executorch/Tensor.kt](extension/android/executorch_android/src/main/java/org/pytorch/executorch/Tensor.kt)
- [extension/android/executorch_android/src/test/java/org/pytorch/executorch/EValueTest.kt](extension/android/executorch_android/src/test/java/org/pytorch/executorch/EValueTest.kt)
- [extension/android/executorch_android/src/test/java/org/pytorch/executorch/TensorTest.kt](extension/android/executorch_android/src/test/java/org/pytorch/executorch/TensorTest.kt)
- [runtime/backend/backend_execution_context.h](runtime/backend/backend_execution_context.h)
- [runtime/backend/backend_init_context.h](runtime/backend/backend_init_context.h)
- [runtime/backend/backend_option_context.h](runtime/backend/backend_option_context.h)
- [runtime/backend/backend_options_map.h](runtime/backend/backend_options_map.h)
- [runtime/backend/options.h](runtime/backend/options.h)
- [runtime/backend/targets.bzl](runtime/backend/targets.bzl)
- [runtime/backend/test/backend_init_context_test.cpp](runtime/backend/test/backend_init_context_test.cpp)
- [runtime/backend/test/backend_options_map_test.cpp](runtime/backend/test/backend_options_map_test.cpp)
- [runtime/backend/test/backend_options_test.cpp](runtime/backend/test/backend_options_test.cpp)
- [runtime/backend/test/targets.bzl](runtime/backend/test/targets.bzl)
- [runtime/core/portable_type/tensor_impl.h](runtime/core/portable_type/tensor_impl.h)
- [runtime/executor/method.cpp](runtime/executor/method.cpp)
- [runtime/executor/method.h](runtime/executor/method.h)
- [runtime/executor/method_meta.cpp](runtime/executor/method_meta.cpp)
- [runtime/executor/method_meta.h](runtime/executor/method_meta.h)
- [runtime/executor/test/CMakeLists.txt](runtime/executor/test/CMakeLists.txt)
- [runtime/executor/test/backend_integration_test.cpp](runtime/executor/test/backend_integration_test.cpp)
- [runtime/executor/test/method_meta_factory_test.cpp](runtime/executor/test/method_meta_factory_test.cpp)
- [runtime/executor/test/method_meta_test.cpp](runtime/executor/test/method_meta_test.cpp)
- [runtime/executor/test/method_test.cpp](runtime/executor/test/method_test.cpp)
- [runtime/executor/test/targets.bzl](runtime/executor/test/targets.bzl)
- [schema/targets.bzl](schema/targets.bzl)
- [test/end2end/exported_module.py](test/end2end/exported_module.py)
- [test/end2end/test_end2end.py](test/end2end/test_end2end.py)
- [test/models/export_delegated_program.py](test/models/export_delegated_program.py)
- [test/models/export_program.py](test/models/export_program.py)
- [test/models/generate_linear_out_bundled_program.py](test/models/generate_linear_out_bundled_program.py)
- [test/models/targets.bzl](test/models/targets.bzl)

</details>



## Purpose and Scope

The ExecuTorch runtime is a lightweight C++ library designed to execute exported PyTorch models on resource-constrained devices. It provides a consistent interface for program loading, method execution, and kernel dispatch while maintaining a minimal binary footprint through selective build and platform abstraction.

This page provides a high-level overview of the runtime execution system, which consists of:
- **Core Runtime**: The primary classes (`Program`, `Method`) that manage model lifecycle and state.
- **Vulkan Runtime**: A high-performance GPU backend implementation using a graph-based execution model.
- **Kernel Dispatch**: The mechanism for selecting and executing operator implementations via the `OperatorRegistry`.
- **Developer Tools**: Utilities for profiling (ETDump), debugging, and inspecting runtime behavior.

---

## Core Runtime Architecture

The core runtime is built around two primary entities: the `Program` and the `Method`.

### Program and Method Lifecycle

A `Program` represents a serialized ExecuTorch model loaded via a `DataLoader` [runtime/executor/method_test.cpp:48-60](). A `Method` is an executable unit within that program, corresponding to a Python function like `forward()`.

Diagram: Core Runtime Program Loading and Method Execution Flow
```mermaid
graph TD
    DataLoader["FileDataLoader::from()"] --> Program_load["Program::load()"]
    Program_load --> Method_load["Program::load_method()"]
    MemoryManager["ManagedMemoryManager"] -.-> Method_load
    Method_load --> EValue["EValue Table"]
    
    subgraph "Execution"
    Execute["Method::execute()"]
    BackendDelegate["BackendDelegate::Init()"]
    Execute --> BackendDelegate
    BackendDelegate --> BackendInterface["BackendInterface::execute()"]
    end
```
**Sources:** [runtime/executor/method.cpp:75-140](), [runtime/executor/test/method_test.cpp:45-61](), [runtime/executor/method.h:63-108]()

### Key Components

| Component | Description |
|-----------|-------------|
| `Program` | Manages the lifetime of serialized FlatBuffer data and handles segment loading. [runtime/executor/program.cpp:64-194]() |
| `Method` | Holds execution state, including the `EValue` table, instruction chains, and backend delegates. [runtime/executor/method.cpp:61-133]() |
| `BackendDelegate` | Manages runtime state and initialization for delegated subgraphs via `BackendInterface`. [runtime/executor/method.cpp:61-140]() |
| `DataLoader` | Abstract interface for reading program data (e.g., `FileDataLoader`, `BufferDataLoader`). [runtime/executor/test/backend_integration_test.cpp:168-207]() |
| `BackendInitContext` | Injects runtime information (allocator, event tracer, named data map) during delegate initialization. [runtime/backend/backend_init_context.h:35-54]() |
| `MethodMeta` | Provides access to method metadata like input/output tags and tensor shapes without loading the full method. [runtime/executor/method_meta.h:155-230]() |

For details, see [Core Runtime Architecture](#8.1).

---

## Vulkan Runtime Architecture

The Vulkan runtime provides a high-performance GPU execution path. Unlike the core runtime's instruction-based execution, the Vulkan backend uses a compute graph to represent operations as a dependency graph of GPU kernels.

Diagram: Vulkan Compute Graph and Execution Flow
```mermaid
graph LR
    subgraph "Host(CPU)"
    Input["InputTensor"]
    Staging["StagingBuffer"]
    end
    
    subgraph "Device(GPU)"
    vTensor["vTensorStorage"]
    Shader["ComputeShader"]
    Output["OutputTensor"]
    end
    
    Input -->|"memcpy"| Staging
    Staging -->|"PrepackNode"| vTensor
    vTensor -->|"ExecuteNode"| Shader
    Shader --> Output
```
**Sources:** [runtime/executor/method.cpp:167-172](), [runtime/backend/backend_init_context.h:60-71]()

### Features
- **vTensor**: Specialized tensor representation supporting Vulkan-specific memory layouts and storage types.
- **Shader Dispatch**: Uses specialized GLSL shaders for operations like NCHW-to-Image conversion and compute kernels.
- **Context Management**: Handles Vulkan instance, device, and queue management.

For details, see [Vulkan Runtime Architecture](#8.2).

---

## Kernel Registration and Dispatch

ExecuTorch uses a selective registration system to minimize binary size. Only the kernels required by a specific model are linked into the final binary via generated metadata.

### Dispatch Mechanism

When `Method::execute()` runs, it iterates through instructions that call into the operator registry.

| Entity | Role |
|--------|------|
| `OpFunction` | The C++ function signature for a kernel implementation (`void (*)(KernelRuntimeContext&, Span<EValue*>)`). [runtime/executor/method.h:53-53]() |
| `OperatorRegistry` | A registry mapping operator names (e.g., `aten::add.out`) to `OpFunction` pointers. [runtime/executor/method.cpp:29-29]() |
| `KernelRuntimeContext` | Provides kernels with access to error reporting and temporary memory allocation. [runtime/executor/method.cpp:28-28]() |

For details, see [Kernel Registration and Dispatch](#8.3).

---

## Developer Tools (DevTools)

The runtime is supported by a suite of tools for performance analysis, debugging, and model inspection.

### Observability Stack

Diagram: ETDump and Event Tracer Observability Flow
```mermaid
graph TD
    Runtime["Method::execute()"] --> EventTracer["EventTracer::record_event()"]
    EventTracer --> ETDump["etdump_flatcc.cpp"]
    ETDump -->|"Binary Log"| Inspector["Inspector Python API"]
    Inspector -->|"Dataframe"| User["Performance Analysis"]
```
**Sources:** [runtime/executor/method.cpp:19-33](), [runtime/backend/backend_init_context.h:65-71]()

### Key Tools
- **ETDump**: A lightweight binary format for recording runtime events and profiling data. [runtime/backend/backend_init_context.h:65-71]()
- **Inspector**: A Python library used to visualize ETDump logs and correlate performance with the original PyTorch model.
- **Bundled Program**: A utility for bundling test inputs and expected outputs with a `.pte` file for on-device verification. [test/models/targets.bzl:20-39]()
- **pte_tool**: Command-line utility for inspecting and validating `.pte` files.

For details, see [Developer Tools (DevTools)](#8.4).

---

## Platform Abstraction Layer (PAL)

To ensure portability across mobile, embedded, and DSP platforms, ExecuTorch abstracts OS-specific functionality through a Platform Abstraction Layer (PAL).

- **Logging**: Controlled via `ET_LOG` macros and platform-specific implementations. [runtime/executor/method.cpp:32-32]()
- **Memory**: Custom allocators like `PlatformMemoryAllocator` for specialized hardware memory pools. [runtime/executor/method.cpp:39-40]()
- **Compiler Utilities**: Macros for cross-compiler support (GCC, Clang, MSVC) and optimization hints (`ET_INLINE`, `ET_UNLIKELY`). [runtime/platform/compiler.h:27-31]()

**Sources:** [runtime/platform/compiler.h:25-35](), [runtime/executor/method.cpp:25-40]()

---

