<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mscclpp · page 11 GPU Resource Management · fetched 2026-11-24 -->

# GPU Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/gpu.hpp](include/mscclpp/gpu.hpp)
- [include/mscclpp/gpu_data_types.hpp](include/mscclpp/gpu_data_types.hpp)
- [include/mscclpp/gpu_utils.hpp](include/mscclpp/gpu_utils.hpp)
- [python/mscclpp/utils.py](python/mscclpp/utils.py)
- [src/core/executor/execution_kernel.cu](src/core/executor/execution_kernel.cu)
- [src/core/include/execution_kernel.hpp](src/core/include/execution_kernel.hpp)
- [src/ext/collectives/allreduce/allreduce_packet.cu](src/ext/collectives/allreduce/allreduce_packet.cu)
- [src/ext/collectives/include/allreduce/common.hpp](src/ext/collectives/include/allreduce/common.hpp)
- [src/ext/nccl/datatype_conversion.hpp](src/ext/nccl/datatype_conversion.hpp)
- [test/torch/memory_report.py](test/torch/memory_report.py)

</details>



This document covers GPU memory allocation, stream management, and cross-platform GPU utilities that form the foundation of MSCCL++'s device resource management. This includes RAII-based memory allocation, stream pooling, NVLS physical memory support, and cross-platform abstractions for CUDA and ROCm (HIP). For transport-specific memory registration, see [Memory Registration and Management](#2.3). For device-side synchronization primitives, see [Device Synchronization Primitives](#4.2).

## Memory Allocation Architecture

MSCCL++ provides a comprehensive memory allocation system with automatic resource management, cross-platform support, and specialized allocation types for different use cases.

### Memory Allocation Types and RAII Wrappers

The allocation system uses template functions that combine allocation with automatic cleanup via smart pointers and custom deleters.

| Function Template | Purpose | Deleter Type |
|------------------|---------|-------------|
| `gpuCallocShared<T>()` | GPU memory with shared ownership | `GpuDeleter<T>` |
| `gpuCallocUnique<T>()` | GPU memory with unique ownership | `GpuDeleter<T>` |
| `gpuCallocHostShared<T>()` | Host-pinned memory with shared ownership | `GpuHostDeleter<T>` |
| `gpuCallocPhysicalShared<T>()` | NVLS-compatible physical memory | `GpuPhysicalDeleter<T>` |

The implementation provides low-level allocation functions in the `mscclpp::detail` namespace, such as `gpuCalloc` [include/mscclpp/gpu_utils.hpp:149](), `gpuCallocHost` [include/mscclpp/gpu_utils.hpp:150](), and `gpuCallocPhysical` [include/mscclpp/gpu_utils.hpp:156]().

### GpuBuffer Memory Management

The `GpuBuffer<T>` class [include/mscclpp/gpu_utils.hpp:300]() acts as a high-level wrapper that automatically selects the optimal allocation strategy based on the hardware environment.

```mermaid
graph LR
    subgraph "GpuBuffer Selection Logic"
        CTOR["GpuBuffer[T](nelems)"]
        CHECK_NVLS["isNvlsSupported()"]
        NVLS_ALLOC["gpuCallocPhysicalShared"]
        UNCACHED_CHECK["#ifdef MSCCLPP_DEVICE_HIP"]
        UNCACHED_ALLOC["gpuCallocUncachedShared"]
        REGULAR_ALLOC["gpuCallocShared"]
    end
    
    subgraph "Internal Code Entities"
        PHYS_ALLOC_FUNC["mscclpp::detail::gpuCallocPhysical"]
        UNCACHED_ALLOC_FUNC["mscclpp::detail::gpuCallocUncached"]
        STD_ALLOC_FUNC["mscclpp::detail::gpuCalloc"]
    end
    
    CTOR --> CHECK_NVLS
    CHECK_NVLS -->|"True"| NVLS_ALLOC
    CHECK_NVLS -->|"False"| UNCACHED_CHECK
    UNCACHED_CHECK -->|"HIP"| UNCACHED_ALLOC
    UNCACHED_CHECK -->|"CUDA"| REGULAR_ALLOC
    
    NVLS_ALLOC -.-> PHYS_ALLOC_FUNC
    UNCACHED_ALLOC -.-> UNCACHED_ALLOC_FUNC
    REGULAR_ALLOC -.-> STD_ALLOC_FUNC
```

Sources: [include/mscclpp/gpu_utils.hpp:300-356](), [src/gpu_utils.cc:214-233]()

## Stream Management System

MSCCL++ implements a pooled stream management system to efficiently reuse GPU streams across operations, avoiding the overhead of frequent `cudaStreamCreate` and `cudaStreamDestroy` calls.

### Stream Pool Architecture

The `GpuStreamPool` [include/mscclpp/gpu_utils.hpp:124]() manages a collection of `CudaStreamWithFlags` [include/mscclpp/gpu_utils.hpp:65](). It provides `GpuStream` [include/mscclpp/gpu_utils.hpp:100]() objects which are non-owning handles that return the underlying stream to the pool upon destruction.

```mermaid
graph TB
    subgraph "mscclpp::GpuStreamPool"
        STREAMS_MAP["streams_: unordered_map[int, vector[shared_ptr[CudaStreamWithFlags]]]"]
        GET_STREAM["getStream()"]
    end
    
    subgraph "Stream Lifecycle"
        RET_VAL["GpuStream Handle"]
        POOL_REF["pool_: shared_ptr[GpuStreamPool]"]
        STREAM_REF["stream_: shared_ptr[CudaStreamWithFlags]"]
        DTOR["~GpuStream()"]
    end
    
    GET_STREAM --> RET_VAL
    RET_VAL --> POOL_REF
    RET_VAL --> STREAM_REF
    DTOR -->|"Returns to"| STREAMS_MAP
```

All streams in the pool are created with the `cudaStreamNonBlocking` flag [include/mscclpp/gpu_utils.hpp:130](). For details on stream usage, see [GPU Memory Allocation and Utilities](#11.1).

Sources: [include/mscclpp/gpu_utils.hpp:65-142](), [src/gpu_utils.cc:31-74]()

## Cross-Platform GPU Abstractions

MSCCL++ provides a unified API across CUDA and ROCm (HIP) platforms through a header-only abstraction layer in `gpu.hpp`.

### Platform Abstraction Layer

The abstraction maps HIP functions and types to CUDA equivalents when `MSCCLPP_DEVICE_HIP` is defined [include/mscclpp/gpu.hpp:9]().

| Unified MSCCL++ Type/Macro | CUDA Implementation | HIP Implementation |
|---------------------------|---------------------|--------------------|
| `cudaStream_t`            | `cudaStream_t`      | `hipStream_t`      |
| `cudaMalloc(...)`         | `cudaMalloc`        | `hipMalloc`        |
| `cuMemCreate(...)`        | `cuMemCreate`       | `hipMemCreate`     |
| `cudaError_t`             | `cudaError_t`       | `hipError_t`       |

This allows the core logic of MSCCL++ to remain platform-agnostic while supporting both NVIDIA and AMD GPUs.

Sources: [include/mscclpp/gpu.hpp:9-130](), [include/mscclpp/gpu_data_types.hpp:9-65]()

## NVLS Physical Memory Support

NVLS (NVLink Switch) requires specialized memory allocation for multicast operations, utilizing the CUDA low-level virtual memory management API.

### NVLS Memory Allocation Flow

The system determines NVLS compatibility via `isNvlsSupported()` [src/gpu_utils.cc:106](), which checks for environment overrides like `MSCCLPP_FORCE_DISABLE_NVLS` [src/gpu_utils.cc:111]() and queries `CU_DEVICE_ATTRIBUTE_MULTICAST_SUPPORTED` [src/gpu_utils.cc:116]().

Physical memory handles are managed using either `CU_MEM_HANDLE_TYPE_FABRIC` or `CU_MEM_HANDLE_TYPE_POSIX_FILE_DESCRIPTOR` [src/gpu_utils.cc:124-138](). The allocation granularity is calculated using `cuMulticastGetGranularity` [src/gpu_utils.cc:144]().

Sources: [src/gpu_utils.cc:106-198](), [include/mscclpp/gpu_utils.hpp:154-163]()

## Error Handling and Utilities

MSCCL++ provides robust error handling macros and synchronization guards for GPU operations.

- **`MSCCLPP_CUDATHROW(cmd)`**: Throws `mscclpp::CudaError` if a CUDA Runtime API call fails [include/mscclpp/gpu_utils.hpp:17]().
- **`MSCCLPP_CUTHROW(cmd)`**: Throws `mscclpp::CuError` if a CUDA Driver API call fails [include/mscclpp/gpu_utils.hpp:28]().
- **`AvoidCudaGraphCaptureGuard`**: A RAII guard that sets the stream capture mode to `cudaStreamCaptureModeRelaxed` to prevent certain operations from being captured into CUDA/HIP graphs [include/mscclpp/gpu_utils.hpp:41]().
- **`CudaDeviceGuard`**: Ensures the correct GPU device is set and restored during scoped operations [include/mscclpp/gpu_utils.hpp:53]().

For details on NUMA-aware host memory management, see [NUMA and Platform Utilities](#11.2).

Sources: [include/mscclpp/gpu_utils.hpp:15-62](), [src/gpu_utils.cc:10-29]()

---

