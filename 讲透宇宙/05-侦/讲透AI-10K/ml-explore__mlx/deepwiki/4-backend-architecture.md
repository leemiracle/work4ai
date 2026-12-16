<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · page 4 Backend Architecture · fetched 2026-11-19 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/metal.rst](docs/src/python/metal.rst)
- [mlx/allocator.h](mlx/allocator.h)
- [mlx/backend/common/CMakeLists.txt](mlx/backend/common/CMakeLists.txt)
- [mlx/backend/common/reduce.cpp](mlx/backend/common/reduce.cpp)
- [mlx/backend/common/reduce.h](mlx/backend/common/reduce.h)
- [mlx/backend/cuda/allocator.cpp](mlx/backend/cuda/allocator.cpp)
- [mlx/backend/cuda/allocator.h](mlx/backend/cuda/allocator.h)
- [mlx/backend/cuda/cuda_utils.h](mlx/backend/cuda/cuda_utils.h)
- [mlx/backend/cuda/device.cpp](mlx/backend/cuda/device.cpp)
- [mlx/backend/cuda/device.h](mlx/backend/cuda/device.h)
- [mlx/backend/cuda/eval.cpp](mlx/backend/cuda/eval.cpp)
- [mlx/backend/cuda/event.cu](mlx/backend/cuda/event.cu)
- [mlx/backend/cuda/event.h](mlx/backend/cuda/event.h)
- [mlx/backend/cuda/fence.cpp](mlx/backend/cuda/fence.cpp)
- [mlx/backend/cuda/worker.cpp](mlx/backend/cuda/worker.cpp)
- [mlx/backend/cuda/worker.h](mlx/backend/cuda/worker.h)
- [mlx/backend/metal/allocator.cpp](mlx/backend/metal/allocator.cpp)
- [mlx/backend/metal/allocator.h](mlx/backend/metal/allocator.h)
- [mlx/backend/metal/device.cpp](mlx/backend/metal/device.cpp)
- [mlx/backend/metal/device.h](mlx/backend/metal/device.h)
- [mlx/backend/metal/metal.cpp](mlx/backend/metal/metal.cpp)
- [mlx/backend/metal/metal.h](mlx/backend/metal/metal.h)
- [mlx/backend/metal/resident.cpp](mlx/backend/metal/resident.cpp)
- [mlx/backend/metal/resident.h](mlx/backend/metal/resident.h)
- [mlx/backend/no_cpu/CMakeLists.txt](mlx/backend/no_cpu/CMakeLists.txt)
- [python/src/metal.cpp](python/src/metal.cpp)
- [tests/residency_tests.cpp](tests/residency_tests.cpp)

</details>



## Purpose and Scope

This page documents the backend architecture of MLX, which provides the abstraction and dispatch mechanisms required to execute operations across multiple hardware platforms including CPU, Metal (Apple Silicon GPUs), and CUDA (NVIDIA GPUs). The backend layer bridges high-level mathematical operations with hardware-specific runtime APIs.

For detailed technical specifications, implementation internals, and sub-components, refer to the child pages:
- [Device and Stream Abstraction](#4.1)
- [Metal Backend](#4.2)
- [CUDA Backend](#4.3)
- [CPU Backend and Common Utilities](#4.4)

For the core array and primitive dispatch mechanisms that invoke these backends, see [Primitives System and Backend Dispatch](#2.3).

Sources: [mlx/backend/metal/device.h:1-226](), [mlx/backend/cuda/device.h:1-220](), [mlx/backend/cuda/eval.cpp:1-98]()

---

## Device and Stream Abstraction

MLX abstracts hardware execution targets using `Device` and `Stream` structures. A `Device` specifies the hardware category (`Device::Type::cpu` or `Device::Type::gpu`), while a `Stream` couples a device with a specific execution stream index to support multi-stream concurrent execution and synchronization.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Stream["Stream struct<br/>(mlx/stream.h)"]
        CPUDev["Device::cpu<br/>(mlx/device.h)"]
        GPUDev["Device::gpu<br/>(mlx/device.h)"]
        MetalDev["metal::Device<br/>(mlx/backend/metal/device.h)"]
        CudaDev["cu::Device<br/>(mlx/backend/cuda/device.h)"]
    end
    
    Stream --> CPUDev
    Stream --> GPUDev
    GPUDev -->|"Metal Backend"| MetalDev
    GPUDev -->|"CUDA Backend"| CudaDev
```

For details on stream management, event/fence synchronization, and cross-backend interfaces, see [Device and Stream Abstraction](#4.1).

Sources: [mlx/backend/metal/device.h:147-215](), [mlx/backend/cuda/device.h:168-212]()

---

## Metal Backend

The Metal backend provides high-performance GPU execution on Apple Silicon hardware. It centers around a singleton device management model via `metal::Device` [mlx/backend/metal/device.h:147-215]() and resource allocation through `MetalAllocator` [mlx/backend/metal/allocator.h:17-76]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        EvalGPU["gpu::eval()<br/>(mlx/backend/cuda/eval.cpp)"]
        MetalDev["metal::Device<br/>(mlx/backend/metal/device.h)"]
        CommandEnc["metal::CommandEncoder<br/>(mlx/backend/metal/device.h)"]
        Allocator["metal::MetalAllocator<br/>(mlx/backend/metal/allocator.h)"]
    end

    EvalGPU -->|"Dispatches"| MetalDev
    MetalDev -->|"Manages"| CommandEnc
    Allocator -->|"Caches Buffers"| MetalDev
```

For details on Metal device management, command encoding, kernel JIT compilation, and the Steel GEMM/attention library, see [Metal Backend](#4.2).

Sources: [mlx/backend/metal/device.h:24-145](), [mlx/backend/metal/device.h:147-215](), [mlx/backend/metal/allocator.h:17-76]()

---

## CUDA Backend

The CUDA backend targets NVIDIA GPUs, implementing device execution, memory pooling, and CUDA Graph capture. The `cu::Device` class [mlx/backend/cuda/device.h:168-212]() maintains device attributes and compute capabilities, while `CommandEncoder` [mlx/backend/cuda/device.h:21-166]() records kernel launches and captures them into executable CUDA graphs.

```mermaid
graph TD
    subgraph "Code Entity Space"
        EvalGPU["gpu::eval()<br/>(mlx/backend/cuda/eval.cpp)"]
        CudaDev["cu::Device<br/>(mlx/backend/cuda/device.h)"]
        CudaEncoder["cu::CommandEncoder<br/>(mlx/backend/cuda/device.h)"]
        CudaAllocator["cu::CudaAllocator<br/>(mlx/backend/cuda/allocator.h)"]
    end

    EvalGPU -->|"Calls Device::make_current()"| CudaDev
    CudaDev -->|"Uses Stream"| CudaEncoder
    CudaEncoder -->|"Allocates via"| CudaAllocator
```

For details on CUDA graph recording, asynchronous workers, unified memory allocators, and hardware-optimized kernels, see [CUDA Backend](#4.3).

Sources: [mlx/backend/cuda/eval.cpp:43-79](), [mlx/backend/cuda/device.h:21-166](), [mlx/backend/cuda/device.h:168-212]()

---

## CPU Backend and Common Utilities

The CPU backend executes operations directly on host threads without intermediate command queue encoding. It shares a common utility layer located under `mlx/backend/common/` [mlx/backend/common/CMakeLists.txt:1-10]() that handles array broadcasting [mlx/backend/common/CMakeLists.txt:3](), buffer caching [mlx/backend/common/buffer_cache.h](), slicing [mlx/backend/common/CMakeLists.txt:9](), and reduction planning [mlx/backend/common/CMakeLists.txt:8]().

For a full description of CPU implementations, SIMD abstractions, LAPACK-based linear algebra, and shared utilities, see [CPU Backend and Common Utilities](#4.4).

Sources: [mlx/backend/common/CMakeLists.txt:1-10]()

---

