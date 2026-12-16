<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · extra page Device Management and Command Encoding · fetched 2026-11-19 -->

# Device Management and Command Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/python/memory_management.rst](docs/src/python/memory_management.rst)
- [docs/src/python/metal.rst](docs/src/python/metal.rst)
- [mlx/allocator.h](mlx/allocator.h)
- [mlx/backend/metal/allocator.cpp](mlx/backend/metal/allocator.cpp)
- [mlx/backend/metal/allocator.h](mlx/backend/metal/allocator.h)
- [mlx/backend/metal/device.cpp](mlx/backend/metal/device.cpp)
- [mlx/backend/metal/device.h](mlx/backend/metal/device.h)
- [mlx/backend/metal/metal.cpp](mlx/backend/metal/metal.cpp)
- [mlx/backend/metal/metal.h](mlx/backend/metal/metal.h)
- [mlx/backend/metal/resident.cpp](mlx/backend/metal/resident.cpp)
- [mlx/backend/metal/resident.h](mlx/backend/metal/resident.h)
- [mlx/backend/no_gpu/allocator.cpp](mlx/backend/no_gpu/allocator.cpp)
- [mlx/memory.cpp](mlx/memory.cpp)
- [python/src/metal.cpp](python/src/metal.cpp)
- [tests/allocator_tests.cpp](tests/allocator_tests.cpp)
- [tests/residency_tests.cpp](tests/residency_tests.cpp)

</details>



## Purpose and Scope

This document details the Metal backend's device management and command encoding systems. These components manage the Metal GPU device singleton, organize work into streams with command queues, encode GPU operations into command buffers, and ensure correct execution ordering through dependency tracking and fence-based synchronization.

For information about kernel compilation and caching, see [Kernel Management and JIT Compilation](4.2.2). For the abstract device and stream interfaces that all backends implement, see [Device and Stream Abstraction](4.1).

---

## Device Singleton Architecture

The Metal backend uses a singleton `Device` class that manages all Metal resources for the application. The device is initialized once and accessed through the `metal::device(mlx::core::Device)` function.

```mermaid
graph TB
    subgraph SingletonAccess["Singleton Access"]
        DeviceFunc["device(mlx::core::Device)"]
        StaticDevice["static Device metal_device"]
    end
    
    subgraph DeviceState["Device Class State"]
        MTLDevice["MTL::Device* device_"]
        ResidencySet["ResidencySets residency_sets_"]
        StreamMap["stream_map_<br/>unordered_map<int32_t, DeviceStream>"]
        LibraryMap["library_map_<br/>unordered_map<string, MTL::Library*>"]
        KernelCache["library_kernels_<br/>MTL::Library* to kernel cache"]
        ArchInfo["arch_, arch_gen_<br/>max_ops_per_buffer_<br/>max_mb_per_buffer_"]
    end
    
    subgraph PerStream["Per-Stream State"]
        Stream1["DeviceStream index=0"]
        Stream2["DeviceStream index=1"]
        StreamN["DeviceStream index=N"]
    end
    
    DeviceFunc --> StaticDevice
    StaticDevice --> MTLDevice
    StaticDevice --> ResidencySet
    StaticDevice --> StreamMap
    StaticDevice --> LibraryMap
    StaticDevice --> KernelCache
    StaticDevice --> ArchInfo
    
    StreamMap --> Stream1
    StreamMap --> Stream2
    StreamMap --> StreamN
```

**Device Singleton and Resource Management**

Sources: [mlx/backend/metal/device.h:147-215](), [mlx/backend/metal/device.cpp:31-102]()

### Initialization and Architecture Detection

The `Device` constructor performs several initialization tasks:

1.  **Device Loading**: Attempts to load the first Metal device or system default device using `load_device()` [mlx/backend/metal/device.cpp:82-102]().
2.  **Architecture Detection**: Extracts generation and variant information from the device architecture [mlx/backend/metal/device.h:158-163]().
3.  **Residency Management**: Initializes a `ResidencySets` container to optimize memory management for Metal 3 compatible GPUs [mlx/backend/metal/resident.cpp:15-46]().

Sources: [mlx/backend/metal/device.cpp:82-102](), [mlx/backend/metal/resident.cpp:15-46]()

---

## Stream and Queue Management

The Metal backend organizes work into multiple streams, each backed by an `MTL::CommandQueue`.

### DeviceStream Structure

Each stream contains the state required for command encoding, synchronization, and buffer tracking [mlx/backend/metal/device.h:24-145]():

*   **`MTL::CommandQueue* queue`**: The underlying Metal command queue.
*   **`MTL::CommandBuffer* buffer`**: Current active command buffer.
*   **`std::unique_ptr<CommandEncoder> encoder`**: Current encoder wrapping the buffer.
*   **`std::shared_ptr<MTL::Fence>`**: Fence for the current encoder to signal completion.
*   **`std::unordered_map<const void*, std::shared_ptr<MTL::Fence>> prev_ce_outputs_`**: Maps buffer pointers to fences signaling when buffers are written.
*   **`std::vector<array> temporaries_`**: Temporary arrays tied to current encoder lifetime.

Sources: [mlx/backend/metal/device.h:24-145]()

---

## Command Encoder

The `CommandEncoder` class wraps `MTL::ComputeCommandEncoder` and provides automatic barrier insertion, temporary resource management, and hazard tracking.

```mermaid
graph TB
    subgraph EncoderCreation["CommandEncoder Creation"]
        GetEncoder["Device::get_command_encoder(index)"]
        CreateEncoder["new CommandEncoder(...)"]
        MTLEnc["buffer->computeCommandEncoder()"]
    end
    
    subgraph EncoderState["CommandEncoder State"]
        InputSet["all_inputs_<br/>unordered_set<const void*>"]
        OutputSet["all_outputs_<br/>unordered_set<const void*>"]
        PrevInputs["prev_inputs_<br/>unordered_set<MTL::Resource*>"]
        PrevOutputs["prev_outputs_<br/>unordered_set<MTL::Resource*>"]
        NeedsBarrier["bool needs_barrier_"]
    end
    
    subgraph EncodingOps["Encoding Operations"]
        SetInput["set_input_array(array, idx)"]
        SetOutput["set_output_array(array, idx)"]
        DispatchThreadgroups["dispatch_threadgroups()"]
        MaybeBarrier["maybeInsertBarrier()"]
    end
    
    GetEncoder --> CreateEncoder
    CreateEncoder --> MTLEnc
    
    SetInput --> InputSet
    SetOutput --> OutputSet
    DispatchThreadgroups --> MaybeBarrier
```

**CommandEncoder Architecture and State Tracking**

Sources: [mlx/backend/metal/device.h:24-145](), [mlx/backend/metal/device.cpp:236-316]()

### Input/Output Tracking and Barriers

The encoder maintains sets to track memory dependencies and handle hazards [mlx/backend/metal/device.h:130-141](). 

*   **`set_input_array` / `set_output_array`**: Records resource usage and populates input/output sets to check for Read-After-Write hazards [mlx/backend/metal/device.h:48-50]().
*   **`maybeInsertBarrier`**: Inserts memory barriers when resource transitions require explicit synchronization scopes [mlx/backend/metal/device.h:57]().

Sources: [mlx/backend/metal/device.h:24-145](), [mlx/backend/metal/device.cpp:236-316]()

---

## Memory Residency Management

The `ResidencySets` class manages collections of allocations (`MTL::Allocation`) that remain resident in GPU memory to reduce overhead on Metal 3 compatible hardware [mlx/backend/metal/resident.cpp:15-46]().

*   **`insert`**: Adds an allocation to the residency set, tracking wired capacity limits [mlx/backend/metal/resident.cpp:136-155]().
*   **`resize`**: Adjusts working set capacity, moving allocations between active residency sets and unwired tracking maps [mlx/backend/metal/resident.cpp:175-215]().

The `MetalAllocator` uses `ResidencySets` to automatically register newly allocated `MTL::Buffer` instances and release them upon deallocation [mlx/backend/metal/allocator.cpp:45-77]().

Sources: [mlx/backend/metal/resident.cpp:15-215](), [mlx/backend/metal/allocator.cpp:45-77]()

---

## Allocator and Buffer Commit Policies

The `MetalAllocator` manages device memory with buffer caching and heap integration [mlx/backend/metal/allocator.h:17-76]().

*   **Caching Allocator**: Utilizes `BufferCache<MTL::Buffer>` to recycle buffers and avoid frequent kernel-space allocation overhead [mlx/backend/metal/allocator.cpp:130-176]().
*   **Heaps**: Small allocations are placed into an `MTL::Heap` (`heap_`) to maximize memory utilization and stay within resource limits [mlx/backend/metal/allocator.cpp:148-150]().
*   **Memory Limits**: Enforces block limits, garbage collection thresholds (`gc_limit_`), and cache size caps [mlx/backend/metal/allocator.cpp:58-77]().

Sources: [mlx/backend/metal/allocator.h:17-76](), [mlx/backend/metal/allocator.cpp:45-225]()

---

