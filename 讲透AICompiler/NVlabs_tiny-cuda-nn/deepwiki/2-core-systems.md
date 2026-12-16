<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/tiny-cuda-nn · page 2 Core Systems · fetched 2026-11-17 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/common.h](include/tiny-cuda-nn/common.h)
- [include/tiny-cuda-nn/common_device.h](include/tiny-cuda-nn/common_device.h)
- [include/tiny-cuda-nn/gpu_memory.h](include/tiny-cuda-nn/gpu_memory.h)
- [include/tiny-cuda-nn/multi_stream.h](include/tiny-cuda-nn/multi_stream.h)
- [src/network.cu](src/network.cu)

</details>



## Purpose and Scope

This document describes the foundational infrastructure that powers Tiny-CUDA-NN. These core systems provide the essential building blocks upon which the neural network implementations, input encodings, and training systems are built. This includes memory management, multi-stream processing, and common mathematical utilities used throughout the library.

For information about specific neural network implementations, see [Neural Networks](#3). For input encodings, see [Input Encodings](#4). For the training system, see [Training System](#5).

```mermaid
graph TD
    subgraph "Core Systems"
        GPUMem["GPUMemory<T>"]
        GPUArena["GPUMemoryArena"]
        MultiStream["MultiStream"]
        Common["Common Utilities"]
        Math["Math Operations"]
    end

    GPUMem --> GPUArena
    MultiStream --> Streams["Stream Synchronization"]
    Common --> Math
    Common --> Macros["CUDA Macros"]
    
    subgraph "Higher-Level Systems"
        NN["Neural Networks"]
        Encodings["Input Encodings"]
        Training["Training System"]
    end
    
    GPUMem --> NN
    GPUMem --> Encodings
    GPUMem --> Training
    GPUArena --> NN
    GPUArena --> Training
    MultiStream --> Training
    Math --> NN
    Math --> Encodings
    Common --> NN
    Common --> Encodings
    Common --> Training
```

Sources: [include/tiny-cuda-nn/common.h:1-342](), [include/tiny-cuda-nn/gpu_memory.h:1-96](), [include/tiny-cuda-nn/multi_stream.h:1-38]()

## Memory Management

Tiny-CUDA-NN provides two primary classes for memory management: `GPUMemory<T>` for long-term allocations and `GPUMemoryArena` for efficient temporary allocations.

### GPUMemory

`GPUMemory<T>` is a templated RAII class that manages GPU memory allocations. It automatically handles allocation and deallocation of GPU memory, providing a safe interface for CUDA memory operations.

Key features:
- Automatic memory management (RAII pattern)
- Methods for resizing and enlarging memory as needed
- Utilities for copying data between host and device
- Support for managed memory (with optional CUDA unified memory)

```mermaid
classDiagram
    class GPUMemory~T~ {
        -T* m_data
        -size_t m_size
        -bool m_managed
        +GPUMemory()
        +GPUMemory(size_t size, bool managed)
        +resize(size_t size)
        +enlarge(size_t size)
        +memset(int value)
        +copy_from_host(const T* data)
        +copy_to_host(T* data)
        +copy_from_device(const GPUMemory~T~& other)
        +T* data()
        +size_t size()
        +size_t bytes()
    }
```

Sources: [include/tiny-cuda-nn/gpu_memory.h:59-392]()

### GPUMemoryArena

`GPUMemoryArena` provides efficient management of temporary memory allocations, particularly useful for operations that require scratch space. It uses CUDA virtual memory (when available) to minimize fragmentation and avoid costly reallocations.

Key features:
- Stream-ordered allocation of temporary memory
- Virtual memory support for efficient memory growth
- Memory recycling to avoid repeated allocations
- Fallback mechanism for platforms without virtual memory support

```mermaid
graph TD
    subgraph "GPUMemoryArena"
        Allocate["allocate(size_t n_bytes)"]
        Free["free(size_t offset)"]
        Enlarge["enlarge(size_t n_bytes)"]
        ArenaData["data()"]
    end

    subgraph "Allocation"
        AllocClass["Allocation Class"]
        Data["data()"]
        Stream["stream()"]
    end

    subgraph "Global Functions"
        AllocWorkspace["allocate_workspace(stream, n_bytes)"]
        AllocDistribute["allocate_workspace_and_distribute<T...>()"]
        FreeArena["free_gpu_memory_arena(stream)"]
        FreeAll["free_all_gpu_memory_arenas()"]
    end

    Allocate --> ArenaData
    Allocate --> AllocClass
    Free --> ArenaData
    AllocWorkspace --> Allocate
    AllocDistribute --> AllocWorkspace
    AllocClass --> Data
    AllocClass --> Stream
    AllocClass --> Free
```

The arena operates by tracking free intervals of memory and finding the best fit for new allocations, which helps minimize fragmentation and maximize memory utilization.

Sources: [include/tiny-cuda-nn/gpu_memory.h:394-754]()

## Multi-Stream Processing

Tiny-CUDA-NN provides utilities for parallel execution across multiple CUDA streams, allowing efficient utilization of GPU resources.

### StreamAndEvent

`StreamAndEvent` provides a wrapper around CUDA streams and events for synchronization operations. It simplifies stream creation, destruction, and synchronization.

### MultiStream

`MultiStream` manages multiple CUDA streams with synchronization capabilities. It allows operations to be executed in parallel across multiple streams and provides facilities to synchronize these streams with each other.

### SyncedMultiStream

`SyncedMultiStream` is a RAII wrapper around `MultiStream` that automatically handles synchronization when the object is created and destroyed. This simplifies the use of multiple streams while ensuring proper synchronization.

```mermaid
classDiagram
    class StreamAndEvent {
        -cudaStream_t m_stream
        -cudaEvent_t m_event
        +wait_for(cudaEvent_t event)
        +wait_for(cudaStream_t stream)
        +signal(cudaStream_t stream)
        +cudaStream_t get()
    }
    
    class MultiStream {
        -std::vector~StreamAndEvent~ m_streams
        -size_t m_n_streams
        -cudaEvent_t m_event
        +signal(cudaStream_t outer_stream)
        +wait_for(cudaStream_t stream)
        +resize(size_t n_streams)
        +cudaStream_t get(size_t idx)
    }
    
    class SyncedMultiStream {
        -std::shared_ptr~MultiStream~ m_multi_stream
        -cudaStream_t m_main_stream
        -size_t m_n_streams
        +SyncedMultiStream(cudaStream_t stream, size_t n_streams)
        +cudaStream_t get(size_t idx)
    }
    
    MultiStream o-- StreamAndEvent : Contains
    SyncedMultiStream --> MultiStream : Manages
```

Global functions for multi-stream management:
- `reserve_multi_stream`: Obtains a `MultiStream` object from a pool
- `return_multi_stream`: Returns a `MultiStream` object to the pool for reuse
- `free_multi_streams`: Frees all `MultiStream` objects associated with a parent stream

Sources: [include/tiny-cuda-nn/multi_stream.h:38-254]()

## Common Utilities

The library includes a variety of common utilities and mathematical functions used throughout the codebase.

### CUDA Macros and Constants

Tiny-CUDA-NN defines a set of macros to simplify CUDA programming:
- `TCNN_HOST_DEVICE`, `TCNN_DEVICE`, `TCNN_HOST` for function qualifiers
- `TCNN_PRAGMA_UNROLL`, `TCNN_PRAGMA_NO_UNROLL` for loop unrolling control
- Constants like `BATCH_SIZE_GRANULARITY`, `N_THREADS_LINEAR`, and `WARP_SIZE`

### Precision and Compatibility

The library supports different precision modes based on the target GPU architecture:
- For SM 80-90 and 75: `__half` precision with tensor cores
- For SM 70, 53-60, 62: `__half` precision without tensor cores
- For SM <= 52 and 61: `float` precision without tensor cores

```mermaid
graph TD
    subgraph "Precision Selection"
        Check["Check GPU Architecture"]
        Check -->|"SM >= 75"| Half["__half with tensor cores"]
        Check -->|"SM 70, 53-60, 62"| HalfNoTC["__half without tensor cores"]
        Check -->|"SM <= 52, 61"| Float["float without tensor cores"]
    end

    Half --> Network["network_precision_t"]
    HalfNoTC --> Network
    Float --> Network
```

Sources: [include/tiny-cuda-nn/common.h:99-124]()

### Mathematical Structures

Several helper structures facilitate mathematical operations:

- `MatrixView`: Provides a 2D view of a 1D array with custom strides
- `PitchedPtr`: Assists with accessing data with non-uniform strides
- Vector math via the `vec.h` header (templated vector classes)

```mermaid
classDiagram
    class PitchedPtr~T~ {
        +T* ptr
        +uint32_t stride_in_bytes
        +T* operator()(uint32_t y)
        +void operator+=(uint32_t y)
        +void operator-=(uint32_t y)
    }
    
    class MatrixView~T~ {
        +T* data
        +uint32_t stride_i
        +uint32_t stride_j
        +T& operator()(uint32_t i, uint32_t j)
        +void advance(uint32_t m, uint32_t n)
        +void advance_rows(uint32_t m)
        +void advance_cols(uint32_t n)
        +tvec~T, N~ row(uint32_t m)
        +tvec~T, N~ col(uint32_t n)
    }
```

Sources: [include/tiny-cuda-nn/common.h:276-340]()

### Device Functions

A comprehensive set of device functions is provided for neural network operations:

- Activation functions (ReLU, LeakyReLU, Exponential, Sine, Sigmoid, etc.)
- Activation function derivatives for backpropagation
- Mathematical utilities such as softmax, logistic, and logit functions
- Spherical harmonics encoding functions

```mermaid
graph TD
    subgraph "Activation Functions"
        Act["warp_activation<T>()"]
        ActBackIn["warp_activation_backward_in<T>()"]
        ActBack["warp_activation_backward<T>()"]
    end
    
    subgraph "Math Utilities"
        LogisticFn["logistic()"]
        LogitFn["logit()"]
        SoftmaxFn["softmax<N>()"]
        ReluFn["relu<T>()"]
    end
    
    subgraph "Spherical Harmonics"
        SHEnc["sh_enc<T>()"]
        SHGrad["sh_enc_grad<T>()"]
    end
    
    Act --> ActTypes["ReLU, LeakyReLU, Exponential, Sine, Sigmoid, Squareplus, Softplus, Tanh, None"]
    ActBackIn --> ActTypes
    ActBack --> ActTypes
```

Sources: [include/tiny-cuda-nn/common_device.h:42-631]()

## Working with the Core Systems

### Memory Allocation Patterns

Typical memory allocation patterns in Tiny-CUDA-NN:

1. Long-term storage using `GPUMemory`:
```cpp
GPUMemory<float> weights(n_weights); // Allocate memory
weights.copy_from_host(host_weights, n_weights); // Copy data from host
```

2. Temporary allocations using `GPUMemoryArena`:
```cpp
auto allocation = allocate_workspace(stream, bytes_needed);
// Use allocation.data() for temporary storage
// Automatically freed when allocation goes out of scope
```

3. Multi-stream processing with `SyncedMultiStream`:
```cpp
SyncedMultiStream multi_stream(main_stream, n_streams);
for (size_t i = 0; i < n_streams; ++i) {
    // Launch kernels on different streams
    some_kernel<<<blocks, threads, 0, multi_stream.get(i)>>>();
}
// Automatically synchronized when multi_stream goes out of scope
```

### Common Pitfalls and Best Practices

1. **Memory Management**:
   - Always use `GPUMemory` for automatic memory management
   - Use `GPUMemoryArena` for temporary allocations to avoid frequent malloc/free cycles
   - Avoid manual `cudaMalloc`/`cudaFree` when possible

2. **Stream Synchronization**:
   - Use `SyncedMultiStream` for automatic stream synchronization
   - Be cautious about stream ordering to avoid deadlocks
   - Remember that memory can't be freed until all streams using it are finished

3. **Precision Control**:
   - Be aware of the precision used based on GPU architecture
   - Use the `network_precision_t` type for network operations to get optimal performance
   - Mixed-precision operations are supported for inference

Sources: [include/tiny-cuda-nn/gpu_memory.h:219-275](), [include/tiny-cuda-nn/multi_stream.h:197-252](), [include/tiny-cuda-nn/common.h:99-124]()

---

