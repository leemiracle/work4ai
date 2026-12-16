<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/xla · page 5 Hardware Abstraction Layer · fetched 2026-11-17 -->

# Hardware Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xla/service/algorithm_util.cc](xla/service/algorithm_util.cc)
- [xla/service/algorithm_util.h](xla/service/algorithm_util.h)
- [xla/service/change_op_data_type.h](xla/service/change_op_data_type.h)
- [xla/service/cpu/cpu_float_support.h](xla/service/cpu/cpu_float_support.h)
- [xla/service/cpu/cpu_float_support_test.cc](xla/service/cpu/cpu_float_support_test.cc)
- [xla/service/cpu/onednn_float_support.h](xla/service/cpu/onednn_float_support.h)
- [xla/service/cpu_gpu_shape_verifier_test.cc](xla/service/cpu_gpu_shape_verifier_test.cc)
- [xla/service/generic_transfer_manager_test.cc](xla/service/generic_transfer_manager_test.cc)
- [xla/service/gpu/model/gpu_collective_performance_model.cc](xla/service/gpu/model/gpu_collective_performance_model.cc)
- [xla/service/gpu/model/gpu_collective_performance_model.h](xla/service/gpu/model/gpu_collective_performance_model.h)
- [xla/stream_executor/BUILD](xla/stream_executor/BUILD)
- [xla/stream_executor/command_buffer.cc](xla/stream_executor/command_buffer.cc)
- [xla/stream_executor/command_buffer.h](xla/stream_executor/command_buffer.h)
- [xla/stream_executor/command_buffer_test.cc](xla/stream_executor/command_buffer_test.cc)
- [xla/stream_executor/cuda/BUILD](xla/stream_executor/cuda/BUILD)
- [xla/stream_executor/cuda/cuda_command_buffer.cc](xla/stream_executor/cuda/cuda_command_buffer.cc)
- [xla/stream_executor/cuda/cuda_command_buffer.h](xla/stream_executor/cuda/cuda_command_buffer.h)
- [xla/stream_executor/cuda/cuda_executor.cc](xla/stream_executor/cuda/cuda_executor.cc)
- [xla/stream_executor/cuda/cuda_executor.h](xla/stream_executor/cuda/cuda_executor.h)
- [xla/stream_executor/cuda/cuda_executor_multigpu_test.cc](xla/stream_executor/cuda/cuda_executor_multigpu_test.cc)
- [xla/stream_executor/cuda/cuda_executor_test.cc](xla/stream_executor/cuda/cuda_executor_test.cc)
- [xla/stream_executor/cuda/cuda_vmm_allocator.cc](xla/stream_executor/cuda/cuda_vmm_allocator.cc)
- [xla/stream_executor/cuda/cuda_vmm_allocator.h](xla/stream_executor/cuda/cuda_vmm_allocator.h)
- [xla/stream_executor/cuda/cuda_vmm_allocator_multigpu_test.cc](xla/stream_executor/cuda/cuda_vmm_allocator_multigpu_test.cc)
- [xla/stream_executor/cuda/cuda_vmm_allocator_test.cc](xla/stream_executor/cuda/cuda_vmm_allocator_test.cc)
- [xla/stream_executor/device_description.cc](xla/stream_executor/device_description.cc)
- [xla/stream_executor/device_description.h](xla/stream_executor/device_description.h)
- [xla/stream_executor/device_description.proto](xla/stream_executor/device_description.proto)
- [xla/stream_executor/device_description_test.cc](xla/stream_executor/device_description_test.cc)
- [xla/stream_executor/gpu/BUILD](xla/stream_executor/gpu/BUILD)
- [xla/stream_executor/gpu/context_map.h](xla/stream_executor/gpu/context_map.h)
- [xla/stream_executor/gpu/gpu_command_buffer.cc](xla/stream_executor/gpu/gpu_command_buffer.cc)
- [xla/stream_executor/gpu/gpu_command_buffer.h](xla/stream_executor/gpu/gpu_command_buffer.h)
- [xla/stream_executor/gpu/gpu_command_buffer_test.cc](xla/stream_executor/gpu/gpu_command_buffer_test.cc)
- [xla/stream_executor/gpu/gpu_cudamallocasync_allocator.cc](xla/stream_executor/gpu/gpu_cudamallocasync_allocator.cc)
- [xla/stream_executor/gpu/gpu_executor.h](xla/stream_executor/gpu/gpu_executor.h)
- [xla/stream_executor/kernel_args_packing_spec.cc](xla/stream_executor/kernel_args_packing_spec.cc)
- [xla/stream_executor/kernel_args_packing_spec.h](xla/stream_executor/kernel_args_packing_spec.h)
- [xla/stream_executor/kernel_args_packing_spec.proto](xla/stream_executor/kernel_args_packing_spec.proto)
- [xla/stream_executor/kernel_args_packing_spec_test.cc](xla/stream_executor/kernel_args_packing_spec_test.cc)
- [xla/stream_executor/rocm/BUILD](xla/stream_executor/rocm/BUILD)
- [xla/stream_executor/rocm/cub_sort_kernel_rocm.cc](xla/stream_executor/rocm/cub_sort_kernel_rocm.cc)
- [xla/stream_executor/rocm/cub_sort_kernel_rocm.h](xla/stream_executor/rocm/cub_sort_kernel_rocm.h)
- [xla/stream_executor/rocm/cub_sort_kernel_rocm_impl.cu.cc](xla/stream_executor/rocm/cub_sort_kernel_rocm_impl.cu.cc)
- [xla/stream_executor/rocm/rocm_command_buffer.cc](xla/stream_executor/rocm/rocm_command_buffer.cc)
- [xla/stream_executor/rocm/rocm_command_buffer.h](xla/stream_executor/rocm/rocm_command_buffer.h)
- [xla/stream_executor/rocm/rocm_compute_capability.h](xla/stream_executor/rocm/rocm_compute_capability.h)
- [xla/stream_executor/rocm/rocm_compute_capability_test.cc](xla/stream_executor/rocm/rocm_compute_capability_test.cc)
- [xla/stream_executor/rocm/rocm_executor.cc](xla/stream_executor/rocm/rocm_executor.cc)
- [xla/stream_executor/rocm/rocm_executor.h](xla/stream_executor/rocm/rocm_executor.h)
- [xla/stream_executor/rocm/rocm_stream.h](xla/stream_executor/rocm/rocm_stream.h)
- [xla/stream_executor/scratch_allocator.h](xla/stream_executor/scratch_allocator.h)
- [xla/stream_executor/stream.cc](xla/stream_executor/stream.cc)
- [xla/stream_executor/stream.h](xla/stream_executor/stream.h)
- [xla/stream_executor/stream_executor.cc](xla/stream_executor/stream_executor.cc)
- [xla/stream_executor/stream_executor.h](xla/stream_executor/stream_executor.h)
- [xla/stream_executor/stream_executor_common.cc](xla/stream_executor/stream_executor_common.cc)
- [xla/stream_executor/stream_executor_test.cc](xla/stream_executor/stream_executor_test.cc)
- [xla/stream_executor/stream_test.cc](xla/stream_executor/stream_test.cc)

</details>



## Purpose and Scope

The Hardware Abstraction Layer (HAL) in XLA is implemented through the **StreamExecutor** system, which provides a unified, platform-agnostic interface for interacting with different hardware accelerators including NVIDIA GPUs (CUDA), AMD GPUs (ROCm), Intel GPUs (SYCL), and CPUs. This abstraction enables XLA backends to manage memory, load kernels, and synchronize execution without being tied to specific driver APIs like `libcuda.so` or `libamdhip64.so`.

This page serves as a high-level overview of the StreamExecutor architecture and its core entities.

- For details on the abstract interface and platform-specific implementations, see [StreamExecutor Interface](#5.1).
- For details on memory space architecture and allocation strategies, see [Device Memory Management](#5.2).

## Architecture Overview

The StreamExecutor architecture follows a layered design where a hardware-agnostic client interface is backed by platform-specific implementations.

```mermaid
graph TB
    subgraph "Client Space (Natural Language Space)"
        PjRt["PjRt Client"]
        Compiler["XLA Compiler Backend"]
    end
    
    subgraph "StreamExecutor Interface (Code Entity Space)"
        SE["class StreamExecutor<br/>stream_executor.h"]
        Platform["class Platform<br/>platform.h"]
        Stream["class Stream<br/>stream.h"]
        Event["class Event<br/>event.h"]
        Kernel["class Kernel<br/>kernel.h"]
    end
    
    subgraph "Common GPU Logic"
        GpuExecutor["class GpuExecutor<br/>gpu_executor.h"]
        GpuCmdBuf["class GpuCommandBuffer<br/>gpu_command_buffer.h"]
    end
    
    subgraph "Platform Implementations"
        CudaExecutor["class CudaExecutor<br/>cuda/cuda_executor.cc"]
        RocmExecutor["class RocmExecutor<br/>rocm/rocm_executor.cc"]
    end
    
    subgraph "Hardware Drivers"
        CudaAPI["CUDA Driver API"]
        HipAPI["ROCm HIP API"]
    end
    
    PjRt --> SE
    Compiler --> SE
    SE --> Platform
    SE --> Stream
    
    CudaExecutor -- inherits --> GpuExecutor
    RocmExecutor -- inherits --> GpuExecutor
    GpuExecutor -- inherits --> SE
    
    CudaExecutor --> CudaAPI
    RocmExecutor --> HipAPI
```

**Sources:** [xla/stream_executor/stream_executor.h:67-67](), [xla/stream_executor/gpu/gpu_executor.h:35-35](), [xla/stream_executor/cuda/cuda_executor.h:72-72](), [xla/stream_executor/rocm/rocm_executor.h:46-46]()

## Core Abstractions

The HAL defines several key entities that map high-level execution concepts to hardware resources.

### StreamExecutor and Platform
A `Platform` (e.g., CUDA, ROCm, Host) identifies a type of hardware and manages multiple `StreamExecutor` instances, where each instance typically corresponds to a single physical device (e.g., GPU ordinal 0).

| Entity | Code Symbol | Role |
| :--- | :--- | :--- |
| **Platform** | `stream_executor::Platform` | Discovery and lifecycle management of executors for a specific backend. |
| **Executor** | `stream_executor::StreamExecutor` | The primary interface for device interaction (allocation, kernel loading). |
| **Device Description** | `stream_executor::DeviceDescription` | Metadata about hardware capabilities (compute capability, memory size). |

**Sources:** [xla/stream_executor/platform.h:30-30](), [xla/stream_executor/stream_executor.h:67-67](), [xla/stream_executor/device_description.h:234-234]()

### Streams and Events
Execution in XLA is asynchronous. `Stream` objects represent queues of work, while `Event` objects allow for fine-grained synchronization between streams or between the host and the device.

- **Streams**: Support kernel launches, memory copies, and collective operations.
- **Events**: Can be recorded into a stream and later polled or waited upon by other streams.

**Sources:** [xla/stream_executor/stream.h:56-56](), [xla/stream_executor/event.h:29-29]()

### Kernels and Modules
The HAL manages the loading of executable code onto the device through `Kernel` and `Module` abstractions.

```mermaid
graph LR
    subgraph "Kernel Loading (Code Entity Space)"
        Spec["class KernelLoaderSpec<br/>kernel_spec.h"]
        PtxSpec["CudaPtxInMemory"]
        CubinSpec["CudaCubinInMemory"]
        HsacoSpec["RocmHsacoInMemory"]
    end
    
    subgraph "Execution Entities"
        K["class Kernel<br/>kernel.h"]
        CK["class CudaKernel<br/>cuda/cuda_kernel.h"]
        RK["class RocmKernel<br/>rocm/rocm_kernel.h"]
    end
    
    Spec --> PtxSpec
    Spec --> CubinSpec
    Spec --> HsacoSpec
    
    PtxSpec -- loaded by CudaExecutor --> CK
    HsacoSpec -- loaded by RocmExecutor --> RK
    CK -- implements --> K
    RK -- implements --> K
```

**Sources:** [xla/stream_executor/kernel_spec.h:145-145](), [xla/stream_executor/cuda/cuda_executor.cc:146-176](), [xla/stream_executor/rocm/rocm_executor.cc:139-162]()

## Memory Management

The HAL provides a unified interface for managing different memory spaces. This includes standard device memory, pinned host memory, and more advanced concepts like unified memory or multicast memory for collectives.

- **DeviceAddress**: A platform-neutral wrapper around an opaque device pointer.
- **MemoryAllocator**: An abstraction for various allocation strategies (e.g., `CudaDeviceAllocator`, `CudaVmmAllocator`).

For details, see [Device Memory Management](#5.2).

**Sources:** [xla/stream_executor/device_address.h:30-30](), [xla/stream_executor/memory_allocator.h:30-30]()

## Specialized Library Support

StreamExecutor provides access to high-performance hardware-specific libraries through "Support" interfaces. These are implemented as plugins for each platform.

| Support Type | Code Interface | Implementation Examples |
| :--- | :--- | :--- |
| **BLAS** | `blas::BlasSupport` | cuBLAS (NVIDIA), rocBLAS (AMD) |
| **DNN** | `dnn::DnnSupport` | cuDNN (NVIDIA), MIOpen (AMD) |
| **FFT** | `fft::FftSupport` | cuFFT (NVIDIA), hipFFT (AMD) |

**Sources:** [xla/stream_executor/blas.h:41-41](), [xla/stream_executor/dnn.h:50-50](), [xla/stream_executor/fft.h:32-32](), [xla/stream_executor/cuda/cuda_executor.h:114-116]()

## Command Buffers

Modern GPUs support "Command Buffers" (or Graphs), which allow a sequence of operations to be recorded once and executed multiple times with low overhead. The HAL abstracts this via `CommandBuffer` and its platform-specific implementations like `CudaCommandBuffer`.

**Sources:** [xla/stream_executor/command_buffer.h:36-36](), [xla/stream_executor/cuda/cuda_command_buffer.h:43-43](), [xla/stream_executor/gpu/gpu_command_buffer.h:39-39]()

---

