<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tfjs · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tfjs-backend-cpu/src/backend_cpu.ts](tfjs-backend-cpu/src/backend_cpu.ts)
- [tfjs-backend-cpu/src/base.ts](tfjs-backend-cpu/src/base.ts)
- [tfjs-backend-cpu/src/index.ts](tfjs-backend-cpu/src/index.ts)
- [tfjs-backend-cpu/src/register_all_kernels.ts](tfjs-backend-cpu/src/register_all_kernels.ts)
- [tfjs-backend-cpu/src/shared.ts](tfjs-backend-cpu/src/shared.ts)
- [tfjs-backend-webgl/src/backend_webgl.ts](tfjs-backend-webgl/src/backend_webgl.ts)
- [tfjs-backend-webgl/src/index.ts](tfjs-backend-webgl/src/index.ts)
- [tfjs-backend-webgl/src/kernel_utils/shared.ts](tfjs-backend-webgl/src/kernel_utils/shared.ts)
- [tfjs-backend-webgl/src/register_all_kernels.ts](tfjs-backend-webgl/src/register_all_kernels.ts)
- [tfjs-core/src/backends/backend.ts](tfjs-core/src/backends/backend.ts)
- [tfjs-core/src/backends/kernel_impls.ts](tfjs-core/src/backends/kernel_impls.ts)
- [tfjs-core/src/base.ts](tfjs-core/src/base.ts)
- [tfjs-core/src/base_side_effects.ts](tfjs-core/src/base_side_effects.ts)
- [tfjs-core/src/debug_mode_test.ts](tfjs-core/src/debug_mode_test.ts)
- [tfjs-core/src/engine.ts](tfjs-core/src/engine.ts)
- [tfjs-core/src/engine_test.ts](tfjs-core/src/engine_test.ts)
- [tfjs-core/src/kernel_names.ts](tfjs-core/src/kernel_names.ts)
- [tfjs-core/src/kernel_registry.ts](tfjs-core/src/kernel_registry.ts)
- [tfjs-core/src/kernel_registry_test.ts](tfjs-core/src/kernel_registry_test.ts)
- [tfjs-core/src/ops/ops.ts](tfjs-core/src/ops/ops.ts)
- [tfjs-core/src/ops/square.ts](tfjs-core/src/ops/square.ts)
- [tfjs-core/src/ops/tensor.ts](tfjs-core/src/ops/tensor.ts)
- [tfjs-core/src/ops/tensor_ops_util.ts](tfjs-core/src/ops/tensor_ops_util.ts)
- [tfjs-core/src/profiler.ts](tfjs-core/src/profiler.ts)
- [tfjs-core/src/profiler_test.ts](tfjs-core/src/profiler_test.ts)
- [tfjs-core/src/public/chained_ops/register_all_chained_ops.ts](tfjs-core/src/public/chained_ops/register_all_chained_ops.ts)
- [tfjs-core/src/public/chained_ops/register_all_chained_ops_test.ts](tfjs-core/src/public/chained_ops/register_all_chained_ops_test.ts)
- [tfjs-core/src/register_all_gradients.ts](tfjs-core/src/register_all_gradients.ts)
- [tfjs-core/src/tape.ts](tfjs-core/src/tape.ts)
- [tfjs-core/src/tape_test.ts](tfjs-core/src/tape_test.ts)
- [tfjs-core/src/tensor.ts](tfjs-core/src/tensor.ts)
- [tfjs-core/src/tensor_util_env.ts](tfjs-core/src/tensor_util_env.ts)
- [tfjs-core/src/test_async_backends.ts](tfjs-core/src/test_async_backends.ts)
- [tfjs-core/src/types.ts](tfjs-core/src/types.ts)
- [tfjs-node/src/run_tests.ts](tfjs-node/src/run_tests.ts)

</details>



This document covers the fundamental architectural components of TensorFlow.js that enable tensor operations across different execution backends. It focuses on the core execution engine, backend abstraction layer, tensor management system, and operation dispatch mechanisms that form the foundation of the entire TensorFlow.js ecosystem.

For information about specific backend implementations, see [WebGL Backend](#2.1), [WebGPU Backend](#2.2), [WebAssembly Backend](#2.3), and [Node.js Backends](#2.4). For high-level APIs built on top of this core architecture, see [High-Level APIs](#3).

---

## Core Engine and Execution Model

TensorFlow.js uses a centralized engine (`engine()`) that manages tensor lifecycle, operation dispatch, and backend selection. The engine abstracts away the complexity of different execution environments while providing a unified interface for tensor operations.

At a high level:

- **User Code** calls TensorFlow.js operations such as `tf.add()`, `tf.matMul()`.
- These operations delegate execution to the **Core Engine**, which controls:
  - Tensor tracking and lifecycle via `TensorTracker`
  - Operation dispatch through an `OpHandler`
  - Kernel lookups from the registry and backend invocation
- Backends execute low-level computations via their backend classes (e.g. `MathBackendWebGL`, `MathBackendCPU`).

```mermaid
graph TD
    subgraph "User Space"
        UserCode["User Application"]
        OpsAPI["tf.* Operations"]
    end
    
    subgraph "Core Engine"
        Engine["engine()"]
        TensorTracker["TensorTracker"]
        OpHandler["OpHandler"]
    end
    
    subgraph "Kernel System"
        KernelRegistry["KernelRegistry"]
        KernelBackend["KernelBackend"]
    end
    
    subgraph "Backend Implementations"
        MathBackendWebGL["MathBackendWebGL"]
        MathBackendCPU["MathBackendCPU"] 
        NodeJSKernelBackend["NodeJSKernelBackend"]
    end
    
    UserCode --> OpsAPI
    OpsAPI --> Engine
    Engine --> TensorTracker
    Engine --> OpHandler
    OpHandler --> KernelRegistry
    KernelRegistry --> KernelBackend
    KernelBackend --> MathBackendWebGL
    KernelBackend --> MathBackendCPU
    KernelBackend --> NodeJSKernelBackend
```

The engine tracks all tensor instances, manages reference counting, monitors memory usage, and coordinates kernel execution request routing to the selected backend. The core engine acts as the central coordinator of TensorFlow.js runtime.

**Sources:**  
[tfjs-core/src/tensor.ts:205-222](),  
[tfjs-core/src/engine.ts](),  
[tfjs-backend-webgl/src/backend_webgl.ts:104-173]()

---

## Backend Abstraction Layer

TensorFlow.js supports a modular, pluggable backend system that allows seamless usage of different compute platforms (GPU, CPU, etc.) through a common interface.

- The abstract class `KernelBackend` defines the required methods for all backends such as:  
  `write()`, `read()`, `readSync()`, `disposeData()`, `time()`, and `memory()`.
- Multiple backends extend `KernelBackend` to implement platform-specific logic:
  - **WebGL Backend (`MathBackendWebGL`)**: Uses WebGL context to run GPU-accelerated kernels via GLSL programs, managing GPU resources with `GPGPUContext` and `TextureManager`.
  - **CPU Backend (`MathBackendCPU`)**: Executes kernels on the CPU using typed arrays and JavaScript implementations.
  - **Node.js Backend (`NodeJSKernelBackend`)**: Provides native TensorFlow bindings for improved performance on server-side Node.js.

```mermaid
graph TB
    subgraph "Backend Interface"
        KernelBackend["KernelBackend (abstract)"]
        BackendMethods["write()<br/>read()<br/>readSync()<br/>disposeData()<br/>time()<br/>memory()"]
    end
    
    subgraph "WebGL Backend"
        MathBackendWebGL["MathBackendWebGL"]
        GPGPUContext["GPGPUContext"]
        TextureManager["TextureManager"]
        WebGLPrograms["WebGL GPU Programs"]
    end
    
    subgraph "CPU Backend"
        MathBackendCPU["MathBackendCPU"]
        CPUKernels["CPU Kernel Implementations"]
        DataStorage_CPU["DataStorage<TensorData>"]
    end
    
    subgraph "Node Backend"
        NodeJSKernelBackend["NodeJSKernelBackend"]
        TensorFlowBinding["TensorFlow C++ Binding"]
    end
    
    KernelBackend --> BackendMethods
    MathBackendWebGL --> KernelBackend
    MathBackendCPU --> KernelBackend  
    NodeJSKernelBackend --> KernelBackend
    
    MathBackendWebGL --> GPGPUContext
    MathBackendWebGL --> TextureManager
    MathBackendWebGL --> WebGLPrograms
    
    MathBackendCPU --> CPUKernels
    MathBackendCPU --> DataStorage_CPU
    
    NodeJSKernelBackend --> TensorFlowBinding
```

Each backend exposes kernel implementations optimized for their platform, and the engine dynamically routes operations to the selected backend. Backends are lazily initialized and can be switched using `tf.setBackend()`.

**Sources:**  
[tfjs-backend-webgl/src/backend_webgl.ts:104-144](),  
[tfjs-backend-cpu/src/backend_cpu.ts:37-50](),  
[tfjs-node/src/run_tests.ts:30]()

---

## Tensor Data Management

In TensorFlow.js, tensors are lightweight handles referencing data stored remotely on backends keyed by `DataId`s. This design supports efficient backend switching and memory management without copying data unnecessarily.

Key components involved:

| Component       | Description                                 | Key Methods                    |
|-----------------|---------------------------------------------|-------------------------------|
| `Tensor`        | User-facing immutable tensor object         | `data()`, `dataSync()`, `dispose()` |
| `TensorInfo`    | Descriptor holding `dataId`, shape, dtype   | N/A                           |
| `DataStorage`   | Backend container mapping `DataId` → data   | `get()`, `set()`, `delete()`  |
| `TensorData`    | Actual stored data with dtype and ref count | Managed by backend             |

Tensors internally hold a `TensorInfo` object linking to a `DataId`. The `KernelBackend` stores actual data against `DataId` instances in `DataStorage` containers. Reference counting is used to track how many tensor objects share the data; memory is released when ref count reaches zero.

To ease mutation, `TensorBuffer` objects allow temporary mutable access before instantiating immutable `Tensor` objects.

```mermaid
graph LR
    subgraph "User Space"
        TensorHandle["Tensor<R>"]
        TensorBuffer["TensorBuffer<R,D>"]
    end
    
    subgraph "Core System"  
        TensorInfo["TensorInfo"]
        DataId["DataId"]
        TensorTracker["TensorTracker"]
    end
    
    subgraph "Backend Storage"
        DataStorage["DataStorage<TensorData>"]
        TensorData["TensorData<D>"]
        BackendValues["BackendValues"]
    end
    
    TensorHandle --> TensorInfo
    TensorInfo --> DataId
    DataId --> TensorData
    TensorTracker --> DataStorage
    DataStorage --> TensorData
    TensorData --> BackendValues
    TensorBuffer --> BackendValues
```

This layered indirection allows backend implementations to flexibly manage data in platform-native formats (e.g. GPU textures or CPU typed arrays) transparently to the user-facing API.

**Sources:**  
[tfjs-core/src/tensor.ts:257-296](),  
[tfjs-backend-cpu/src/backend_cpu.ts:25-35](),  
[tfjs-backend-webgl/src/backend_webgl.ts:229-236]()

---

## Operation Dispatch System

TensorFlow.js uses a kernel-based dispatch system to map high-level API calls to backend-specific implementations.

The layers include:

1. **Operations API Layer**: Functions like `tf.add()`, `tf.matMul()`, etc.
2. **Kernel Registry**: Maps operation names and backend names to registered kernel configurations.
3. **Kernel Implementations**: Backend-specific functions implementing the computation.
4. **Backend Execution**: The backend executes kernels, managing data movement and actual computation.

When an operation is called, the engine finds the kernel implementation for the active backend in the registry and then dispatches to it.

```mermaid
graph TD
    subgraph "Operations API"
        AddOp["add()"]
        MatMulOp["matMul()"]
        ConvOp["conv2d()"]
    end
    
    subgraph "Kernel Registry"
        KernelConfigs["KernelConfig[]"]
        RegisterKernel["registerKernel()"]
        KernelRegistry["kernel registry"]
    end
    
    subgraph "Backend Kernels"
        WebGLKernels["WebGL Kernels<br/>addConfig<br/>matMulConfig<br/>conv2DConfig"]
        CPUKernels["CPU Kernels<br/>addConfig<br/>matMulConfig<br/>conv2DConfig"]
    end
    
    AddOp --> KernelRegistry
    MatMulOp --> KernelRegistry  
    ConvOp --> KernelRegistry
    
    KernelConfigs --> RegisterKernel
    RegisterKernel --> KernelRegistry
    
    WebGLKernels --> KernelConfigs
    CPUKernels --> KernelConfigs
```

Each backend package registers its own set of kernels during initialization to cover all supported operations. For example, the WebGL backend alone registers over 200 kernels for operations ranging from element-wise arithmetic to complex convolution gradients.

**Sources:**  
[tfjs-core/src/ops/ops.ts:18-227](),  
[tfjs-core/src/kernel_names.ts:27-982](),  
[tfjs-backend-webgl/src/register_all_kernels.ts:17-372](),  
[tfjs-backend-cpu/src/register_all_kernels.ts:20-373]()

---

## Memory Management Architecture

TensorFlow.js implements an automatic and explicit memory management system that combines:

- **Reference Counting:** Tracks how many tensors share backing data and disposes when no longer used.
- **Explicit Disposal:** Users can call `.dispose()` or use scopes with automatic cleanup.
- **Backend Resource Management:** Each backend tracks memory and releases platform-specific resources such as GPU textures or CPU arrays.

The memory management operates on these layers:

```mermaid
graph TB
    subgraph "Memory Tracking"
        Engine["engine()"]
        TensorTracker["TensorTracker"]  
        RefCounting["Reference Counting"]
    end
    
    subgraph "Backend Memory"
        WebGLMemory["WebGL Memory<br/>TextureManager<br/>GPU Buffers"]
        CPUMemory["CPU Memory<br/>TypedArrays<br/>JavaScript Objects"] 
        NodeMemory["Node Memory<br/>Native TensorFlow<br/>C++ Memory"]
    end
    
    subgraph "Disposal System"
        AutoDisposal["Automatic Disposal"]
        ExplicitDisposal["tensor.dispose()"]
        ScopeDisposal["tf.dispose()"]
    end
    
    Engine --> TensorTracker
    TensorTracker --> RefCounting
    RefCounting --> AutoDisposal
    
    AutoDisposal --> WebGLMemory
    ExplicitDisposal --> WebGLMemory
    ScopeDisposal --> WebGLMemory
    
    AutoDisposal --> CPUMemory
    ExplicitDisposal --> CPUMemory
    ScopeDisposal --> CPUMemory
    
    AutoDisposal --> NodeMemory
    ExplicitDisposal --> NodeMemory
    ScopeDisposal --> NodeMemory
```

The WebGL backend in particular maintains detailed memory accounting with metrics such as:

- `numBytesInGPU`: Current GPU memory usage
- `numBytesInGPUAllocated`: Total allocated texture bytes
- `numBytesInGPUFree`: Bytes freed and ready for reuse

This tracking helps prevent GPU memory exhaustion by issuing warnings and managing texture reuse aggressively.

**Sources:**  
[tfjs-core/src/tensor.ts:439-452](),  
[tfjs-backend-webgl/src/backend_webgl.ts:607-614](),  
[tfjs-backend-webgl/src/backend_webgl.ts:175-177](),  
[tfjs-backend-cpu/src/backend_cpu.ts:206-214]()

---

## Gradient System Integration

The core architecture integrates automatic differentiation capabilities via a gradient registry system closely coupled with the kernel registry.

- Each operation can optionally register a gradient function that describes how to backpropagate gradients.
- The engine records forward operations and their saved data in a tape for backwards gradient computation.
- The kernel registry also maintains gradient kernel configs registered similarly to forward kernels.

This design allows automatic gradient calculation for complex models and custom operations seamlessly.

**Sources:**  
[tfjs-core/src/register_all_gradients.ts:17-119](),  
[tfjs-core/src/register_all_gradients.ts:122-220]()

---

# References to Child Pages for Detailed Backend Implementations:

- For an in-depth look at the **WebGL backend** architecture and GPU program execution, see [WebGL Backend](#2.1).
- To understand the next-generation **WebGPU backend** with shader programs and compute kernels, see [WebGPU Backend](#2.2).
- For the **WebAssembly backend** implementation for high-performance CPU compute, see [WebAssembly Backend](#2.3).
- To explore **Node.js backends** including native TensorFlow integration, see [Node.js Backends](#2.4).

---

This page provides the foundational overview of TensorFlow.js core architecture. For deeper technical insight into individual backends or kernel implementations, consult the linked child pages.

# End of Core Architecture

---

**Sources:**  
- [tfjs-backend-webgl/src/backend_webgl.ts:1-173,175-177,229-236,607-614]()  
- [tfjs-core/src/tensor.ts:205-222,257-296,439-452]()  
- [tfjs-core/src/engine.ts]()  
- [tfjs-core/src/ops/ops.ts:18-227]()  
- [tfjs-core/src/kernel_names.ts:27-982]()  
- [tfjs-backend-webgl/src/register_all_kernels.ts:17-372]()  
- [tfjs-backend-cpu/src/backend_cpu.ts:25-50,206-214]()  
- [tfjs-backend-cpu/src/register_all_kernels.ts:20-373]()  
- [tfjs-node/src/run_tests.ts:30]()  
- [tfjs-core/src/register_all_gradients.ts:17-119,122-220]()

---

