<!-- source: DeepWiki mcp.deepwiki.com · repo MegEngine/MegEngine · page 4 Device Abstraction · fetched 2026-11-17 -->

# Device Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/__init__.py](imperative/python/megengine/__init__.py)
- [imperative/python/megengine/device.py](imperative/python/megengine/device.py)
- [imperative/python/src/common.cpp](imperative/python/src/common.cpp)
- [imperative/python/test/conftest.py](imperative/python/test/conftest.py)
- [src/cambricon/include/megbrain/cambricon/cambricon_runtime_opr.h](src/cambricon/include/megbrain/cambricon/cambricon_runtime_opr.h)
- [src/core/impl/comp_node/atlas/comp_node.h](src/core/impl/comp_node/atlas/comp_node.h)
- [src/core/impl/comp_node/cambricon/comp_node.cpp](src/core/impl/comp_node/cambricon/comp_node.cpp)
- [src/core/impl/comp_node/cambricon/comp_node.h](src/core/impl/comp_node/cambricon/comp_node.h)
- [src/core/impl/comp_node/comp_node.cpp](src/core/impl/comp_node/comp_node.cpp)
- [src/core/impl/comp_node/cpu/comp_node.cpp](src/core/impl/comp_node/cpu/comp_node.cpp)
- [src/core/impl/comp_node/cpu/comp_node.h](src/core/impl/comp_node/cpu/comp_node.h)
- [src/core/impl/comp_node/cuda/comp_node.cpp](src/core/impl/comp_node/cuda/comp_node.cpp)
- [src/core/impl/comp_node/cuda/comp_node.h](src/core/impl/comp_node/cuda/comp_node.h)
- [src/core/impl/comp_node/mem_alloc/impl.cpp](src/core/impl/comp_node/mem_alloc/impl.cpp)
- [src/core/impl/comp_node/mem_alloc/impl.h](src/core/impl/comp_node/mem_alloc/impl.h)
- [src/core/impl/comp_node/rocm/comp_node.h](src/core/impl/comp_node/rocm/comp_node.h)
- [src/core/impl/comp_node_env.cpp](src/core/impl/comp_node_env.cpp)
- [src/core/impl/exception.cpp](src/core/impl/exception.cpp)
- [src/core/impl/tensor.cpp](src/core/impl/tensor.cpp)
- [src/core/include/megbrain/comp_node.h](src/core/include/megbrain/comp_node.h)
- [src/core/include/megbrain/comp_node/alloc.h](src/core/include/megbrain/comp_node/alloc.h)
- [src/core/include/megbrain/comp_node_env.h](src/core/include/megbrain/comp_node_env.h)
- [src/core/include/megbrain/exception.h](src/core/include/megbrain/exception.h)
- [src/core/test/comp_node.cpp](src/core/test/comp_node.cpp)
- [src/core/test/comp_node_helper.cpp](src/core/test/comp_node_helper.cpp)
- [src/core/test/graph/multi_thread.cpp](src/core/test/graph/multi_thread.cpp)
- [src/core/test/mem_alloc.cpp](src/core/test/mem_alloc.cpp)
- [src/plugin/test/opr_io_dump.cpp](src/plugin/test/opr_io_dump.cpp)

</details>



## Purpose and Scope

The Device Abstraction system in MegEngine provides a unified interface for interacting with different computing hardware (CPUs, GPUs, and specialized AI accelerators). It abstracts away device-specific details and offers consistent APIs for memory management, computation execution, and synchronization across heterogeneous computing environments. This page focuses on the core abstractions that enable MegEngine to run on multiple hardware platforms seamlessly.

For information about specific optimizations for individual device types, see [CUDA Optimization](#5.3).

## Core Concepts

MegEngine's device abstraction is built around several key components:

```mermaid
graph TB
    subgraph "User-Facing API"
        PyDevice["Python Device Module"]
        TensorDevice["Tensor.device"]
    end
    
    subgraph "Device Abstraction Layer"
        CompNode["CompNode"]
        CompNodeEnv["CompNodeEnv"]
        Event["Event System"]
        Locator["Device Locators"]
    end
    
    subgraph "Device-Specific Implementations"
        CPUImpl["CPU Implementation"]
        CUDAImpl["CUDA Implementation"]
        ROCMImpl["ROCm Implementation"]
        CambriconImpl["Cambricon Implementation"]
        AtlasImpl["Atlas Implementation"]
        MultiThreadImpl["MultiThread Implementation"]
    end
    
    subgraph "Memory Management"
        MemAlloc["Memory Allocators"]
        MemPool["Memory Pools"]
        DevMemAlloc["Device Memory"]
        HostMemAlloc["Host Memory"]
    end
    
    PyDevice --> CompNode
    TensorDevice --> CompNode
    CompNode --> CompNodeEnv
    CompNode --> Event
    CompNode --> Locator
    
    CompNodeEnv --> CPUImpl
    CompNodeEnv --> CUDAImpl
    CompNodeEnv --> ROCMImpl
    CompNodeEnv --> CambriconImpl
    CompNodeEnv --> AtlasImpl
    CompNodeEnv --> MultiThreadImpl
    
    CPUImpl --> MemAlloc
    CUDAImpl --> MemAlloc
    ROCMImpl --> MemAlloc
    CambriconImpl --> MemAlloc
    AtlasImpl --> MemAlloc
    
    MemAlloc --> MemPool
    MemPool --> DevMemAlloc
    MemPool --> HostMemAlloc
```

Sources:
- [src/core/include/megbrain/comp_node.h]()
- [src/core/include/megbrain/comp_node_env.h]()
- [imperative/python/megengine/device.py]()

## CompNode: The Core Abstraction

The `CompNode` class is the fundamental abstraction for all computing devices in MegEngine. It represents a streaming computing resource that can execute operations asynchronously.

### Device Types

MegEngine supports several device types through the `CompNode::DeviceType` enum:

```cpp
enum class DeviceType {
    UNSPEC = 0,  // Automatically mapped to available device
    CUDA = 1,    // NVIDIA GPU
    CPU = 2,     // CPU
    CAMBRICON = 3, // Cambricon AI accelerator
    ROCM = 8,    // AMD GPU
    ATLAS = 9,   // Huawei Atlas
    MULTITHREAD = 11, // Multi-threaded CPU
    MAX_DEVICE_ID,
};
```

Source: [src/core/include/megbrain/comp_node.h:56-67]()

### Device Locator

Devices are identified by a `CompNode::Locator` which consists of:

1. `type`: The device type (CPU, GPU, etc.)
2. `device`: The device number (-1 means default)
3. `stream`: The stream number for parallel execution

Device locators can be specified using a string format:
- `"gpu0"`: GPU device 0, stream 0
- `"cpu1:2"`: CPU device 1, stream 2
- `"xpux"`: Any available device (x = unspecified)
- `"cpu:default"`: Default CPU implementation

```mermaid
classDiagram
    class CompNode {
        +DeviceType device_type()
        +Locator locator()
        +Locator locator_logical()
        +void* alloc_device(size_t)
        +void free_device(void*)
        +void* alloc_host(size_t)
        +void free_host(void*)
        +copy_to_device(void*, const void*, size_t)
        +copy_to_host(void*, const void*, size_t)
        +sync()
        +Event create_event()
    }
    
    class Locator {
        +DeviceType type
        +int device
        +int stream
        +to_string()
        +to_physical()
        +static parse(string)
    }
    
    class DeviceType {
        <<enumeration>>
        UNSPEC
        CUDA
        CPU
        CAMBRICON
        ROCM
        ATLAS
        MULTITHREAD
    }
    
    CompNode --> Locator: contains
    Locator --> DeviceType: uses
```

Source: 
- [src/core/include/megbrain/comp_node.h:96-166]()
- [src/core/impl/comp_node/comp_node.cpp:122-308]()

### Creating and Using CompNodes

CompNodes can be created using the `CompNode::load()` method:

```cpp
// Load a CompNode from a string identifier
CompNode cn = CompNode::load("gpu0");

// Access the default CPU node
CompNode cpu_default = CompNode::default_cpu();
```

All device operations are performed through the CompNode interface:

```cpp
// Allocate memory on device
void* device_ptr = cn.alloc_device(size);

// Copy data to device
cn.copy_to_device(device_ptr, host_ptr, size);

// Synchronize device
cn.sync();

// Free device memory
cn.free_device(device_ptr);
```

Source: [src/core/include/megbrain/comp_node.h:187-450]()

## CompNodeEnv

Every CompNode is associated with a `CompNodeEnv` that contains the necessary information to launch kernels or call libraries on a specific device. It has common fields for all CompNodes and device-specific fields.

```mermaid
classDiagram
    class CompNodeEnv {
        +Property property()
        +CompNode comp_node()
        +void activate()
        +CudaEnv cuda_env()
        +ROCmEnv rocm_env()
        +CnrtEnv cnrt_env()
        +AtlasEnv atlas_env()
        +CpuEnv cpu_env()
    }
    
    class Property {
        +DeviceType type
        +size_t mem_alignment
    }
    
    class CudaEnv {
        +int device
        +cudaStream_t stream
        +cudaDeviceProp device_prop
        +void activate()
    }
    
    class ROCmEnv {
        +int device
        +hipStream_t stream
        +hipDeviceProp_t device_prop
        +void activate()
    }
    
    class CpuEnv {
        +std::shared_ptr~CPUDispatcher~ dispatcher
        +dispatch(Task)
        +dispatch(MultiThreadingTask, size_t)
    }
    
    CompNodeEnv --> Property: contains
    CompNodeEnv --> CudaEnv: contains if CUDA
    CompNodeEnv --> ROCmEnv: contains if ROCm
    CompNodeEnv --> CpuEnv: contains if CPU
```

Source: [src/core/include/megbrain/comp_node_env.h:259-561]()

Key features of CompNodeEnv:
1. Device-specific environment structures (CudaEnv, ROCmEnv, etc.)
2. Activation methods to set the current device
3. User data storage for device-specific resources
4. Initialization and finalization logic for each device type

## Memory Management

Memory management is a critical part of the device abstraction system, providing efficient allocation, deallocation, and transfer of memory across different devices.

### Memory Allocation Hierarchy

```mermaid
graph TB
    subgraph "CompNode Interface"
        AllocDevice["alloc_device()"]
        FreeDevice["free_device()"]
        AllocHost["alloc_host()"]
        FreeHost["free_host()"]
    end
    
    subgraph "Memory Management"
        StreamMemAlloc["StreamMemAlloc"]
        DevMemAlloc["DevMemAlloc"]
        RawAllocator["RawAllocator"]
        SimpleCachingAlloc["SimpleCachingAlloc"]
    end
    
    subgraph "Device-Specific Allocators"
        CudaRawAllocator["CudaRawAllocator"]
        CpuRawAllocator["CpuRawAllocator"]
        CambriconRawAllocator["CambriconRawAllocator"]
        AtlasRawAllocator["AtlasRawAllocator"]
    end
    
    AllocDevice --> StreamMemAlloc
    FreeDevice --> StreamMemAlloc
    AllocHost --> SimpleCachingAlloc
    FreeHost --> SimpleCachingAlloc
    
    StreamMemAlloc --> DevMemAlloc
    DevMemAlloc --> RawAllocator
    
    RawAllocator --> CudaRawAllocator
    RawAllocator --> CpuRawAllocator
    RawAllocator --> CambriconRawAllocator
    RawAllocator --> AtlasRawAllocator
```

Source:
- [src/core/include/megbrain/comp_node/alloc.h:10-97]()
- [src/core/impl/comp_node/cuda/comp_node.cpp:54-136]()
- [src/core/impl/comp_node/cambricon/comp_node.cpp:38-66]()

### Memory Operations

CompNode provides several memory operations:

1. **Device Memory**:
   - `alloc_device(size_t size)`: Allocate memory on the device
   - `free_device(void* ptr)`: Free device memory

2. **Host Memory**:
   - `alloc_host(size_t size)`: Allocate pinned host memory
   - `free_host(void* ptr)`: Free host memory

3. **Memory Transfer**:
   - `copy_to_device(void* dst, const void* src, size_t size)`: Host to device
   - `copy_to_host(void* dst, const void* src, size_t size)`: Device to host
   - `peer_copy_to(CompNode dst, void* dst_ptr, const void* src_ptr, size_t size)`: Device to device

Source: [src/core/include/megbrain/comp_node.h:211-283]()

### Memory Pools

MegEngine uses memory pools to efficiently manage device memory:

1. `DevMemAlloc`: Device memory allocation with pooling
2. `StreamMemAlloc`: Per-stream memory allocation
3. `SimpleCachingAlloc`: Simple caching allocator for host memory

These pools reduce allocation overhead by reusing memory blocks instead of constantly allocating and freeing memory from the device.

Source: [src/core/impl/comp_node/mem_alloc/impl.h:16-117]()

## Synchronization

MegEngine provides several mechanisms for synchronization:

### Events

`CompNode::Event` allows for cross-device synchronization:

```cpp
// Create an event
auto event = cn.create_event();

// Record an event after operations are queued
event->record();

// Wait for the event to complete on the host
event->host_wait();

// Make another device wait for this event
other_cn.device_wait_event(*event);
```

Source: [src/core/include/megbrain/comp_node.h:351-357](), [src/core/include/megbrain/comp_node.h:718-790]()

### Synchronization Methods

1. `CompNode::sync()`: Block until all operations on the device are complete
2. `CompNode::sync_all()`: Synchronize all devices
3. `Event::host_wait()`: Wait for a specific event on the host
4. `CompNode::device_wait_event()`: Make a device wait for an event

Source: [src/core/include/megbrain/comp_node.h:359-370]()

## Python API

The device abstraction is exposed to Python through the `megengine.device` module.

### Device Selection and Management

```python
import megengine as mge
from megengine.device import get_default_device, set_default_device

# Get current default device
current_device = get_default_device()  # e.g., "xpux"

# Set default device
set_default_device("gpu0")

# Check device availability
is_cuda = mge.is_cuda_available()
is_rocm = mge.is_rocm_available()

# Get device count
gpu_count = mge.get_device_count("gpu")
```

Source: [imperative/python/megengine/device.py:126-144](), [imperative/python/megengine/device.py:89-123]()

### Memory Status

```python
from megengine.device import get_mem_status_bytes, get_allocated_memory, get_reserved_memory

# Get total and free memory on the device
total, free = get_mem_status_bytes("gpu0")

# Get memory used by tensors
used = get_allocated_memory("gpu0")

# Get memory managed by the allocator
reserved = get_reserved_memory("gpu0")
```

Source: [imperative/python/megengine/device.py:154-240]()

## Implementation Details

### Device Type Resolution

When a device is specified as "xpux" (unspecified), MegEngine resolves it to an available device type in the following order:
1. CUDA (if available)
2. ROCm (if available)
3. Cambricon (if available)
4. CPU (fallback)

Source: [src/core/impl/comp_node/comp_node.cpp:64-81]()

### Device-Specific Implementations

Each device type has its own implementation of the CompNode interface:

1. **CPU**: [src/core/impl/comp_node/cpu/comp_node.cpp]()
   - Single-threaded and multi-threaded execution
   - Task dispatching and thread management

2. **CUDA**: [src/core/impl/comp_node/cuda/comp_node.cpp]()
   - CUDA stream management
   - Peer memory access
   - CUDA event handling

3. **Cambricon**: [src/core/impl/comp_node/cambricon/comp_node.cpp]()
   - Cambricon Neural Network Runtime (CNRT) integration
   - Queue management
   - Memory management

4. **ROCm**: Integration with AMD's ROCm platform
5. **Atlas**: Integration with Huawei Atlas AI accelerators

Source:
- [src/core/impl/comp_node/comp_node.cpp:15-121]()
- [src/core/impl/comp_node/cuda/comp_node.cpp:155-225]()
- [src/core/impl/comp_node/cambricon/comp_node.cpp:90-123]()

### Asynchronous Initialization

Some device types (e.g., CUDA) initialize asynchronously for better performance:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant CN as "CompNode"
    participant CNE as "CompNodeEnv"
    participant Worker as "Worker Thread"
    participant Device as "Device API"
    
    User->>CN: CompNode::load("gpu0")
    CN->>CNE: init_cuda_async
    CNE->>Worker: Launch async init
    CNE-->>CN: Return CompNode immediately
    
    Worker->>Device: Initialize CUDA
    Worker->>Device: Create stream
    Worker->>Device: Set up context
    
    User->>CN: alloc_device()
    CN->>CNE: ensure_async_init_finished()
    CNE->>Worker: Wait for initialization
    Worker-->>CNE: Initialization complete
    CNE->>Device: Allocate memory
    Device-->>CN: Return allocated memory
```

Source: [src/core/include/megbrain/comp_node_env.h:588-604](), [src/core/impl/comp_node_env.cpp:167-223]()

## Error Handling

MegEngine provides device-specific error handling:

1. `CudaError`: CUDA-specific errors
2. `ROCmError`: ROCm-specific errors
3. `CnrtError`: Cambricon-specific errors
4. `AtlasError`: Atlas-specific errors

These errors include additional device-specific information to help with debugging.

Source: [src/core/include/megbrain/exception.h:114-168](), [src/core/impl/exception.cpp:37-116]()

## Conclusion

The Device Abstraction system in MegEngine provides a unified interface for working with diverse computing hardware. It enables writing device-agnostic code that can run efficiently on CPUs, GPUs, and specialized AI accelerators while handling the complexities of memory management, synchronization, and device-specific optimizations.

This foundation lets MegEngine support a wide range of hardware platforms while maintaining a consistent API for users, which is critical for flexibility in both development and deployment environments.

Sources:
- [src/core/include/megbrain/comp_node.h]()
- [src/core/include/megbrain/comp_node_env.h]()
- [src/core/impl/comp_node/comp_node.cpp]()
- [imperative/python/megengine/device.py]()

---

