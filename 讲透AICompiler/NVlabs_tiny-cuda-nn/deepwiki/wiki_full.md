# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCUMENTATION.md](DOCUMENTATION.md)
- [README.md](README.md)
- [include/tiny-cuda-nn/common.h](include/tiny-cuda-nn/common.h)
- [include/tiny-cuda-nn/config.h](include/tiny-cuda-nn/config.h)
- [include/tiny-cuda-nn/gpu_memory.h](include/tiny-cuda-nn/gpu_memory.h)
- [include/tiny-cuda-nn/multi_stream.h](include/tiny-cuda-nn/multi_stream.h)

</details>



Tiny-CUDA-NN is a high-performance neural network framework focused on GPU acceleration through CUDA. It provides a compact, self-contained implementation that enables both training and inference of neural networks with a specific emphasis on speed and efficiency for small-to-medium sized architectures.

This document provides a high-level overview of the Tiny-CUDA-NN library, its purpose, capabilities, and architecture. For more details on specific components, see the dedicated pages on [Core Systems](#2), [Neural Networks](#3), [Input Encodings](#4), and [Training System](#5).

## Purpose and Key Features

Tiny-CUDA-NN was designed to provide lightning-fast neural network primitives that leverage the full power of NVIDIA GPUs, particularly specialized for:

- **Performance-critical applications** like real-time rendering where milliseconds matter
- **Small to medium-sized neural networks** that can benefit from specialized implementations
- **Applications requiring input encoding techniques** such as those used in NeRF and similar fields

The framework's key features include:

- A "fully fused" MLP implementation that significantly outperforms general-purpose frameworks
- Multiresolution hash encoding for efficient representation of spatial data
- Various input encodings optimized for different use cases
- Efficient memory management tailored for GPU computation
- Support for multiple optimizers and loss functions
- Integration with PyTorch through extension modules

Performance is a primary focus, with the fully fused MLP implementation demonstrating significantly faster execution than equivalent TensorFlow implementations:

```mermaid
graph LR
    subgraph "Performance Comparison"
        direction LR
        FF["Fully Fused MLP"] -->|"~10-20x faster"| TF["TensorFlow w/ XLA"]
    end
```

Sources: [README.md:5-8]()

## Architecture Overview

Tiny-CUDA-NN follows a modular architecture designed around several key abstractions:

```mermaid
graph TD
    subgraph "Tiny-CUDA-NN Main Components"
        API["JSON Configuration API"] --> Model["TrainableModel"]
        
        Model --> Network["Network Classes"]
        Model --> Encoding["Input Encodings"]
        Model --> Loss["Loss Functions"]
        Model --> Optimizer["Optimizers"]
        Model --> Trainer["Training System"]
        
        Network --> FFMLP["FullyFusedMLP"]
        Network --> CMLP["CutlassMLP"]
        
        Encoding --> GridEnc["Grid Encoding"]
        Encoding --> FreqEnc["Frequency Encoding"]
        Encoding --> OtherEnc["Other Encodings"]
        
        CoreInfra["Core Infrastructure"] --> Network
        CoreInfra --> Encoding
        CoreInfra --> Trainer
        
        GPUMem["GPU Memory Management"] --> CoreInfra
        MultiStream["Multi-Stream Processing"] --> CoreInfra
        MathUtils["Math Utilities"] --> CoreInfra
    end
```

Sources: [include/tiny-cuda-nn/common.h](), [include/tiny-cuda-nn/config.h](), [README.md:10-66]()

The architecture is built around a hierarchical organization of components:

1. **Core Infrastructure** provides the foundation with memory management, multi-stream processing, and mathematical utilities
2. **Neural Networks** and **Input Encodings** form the computational pipeline
3. **Training System** combines networks with optimizers and loss functions
4. **API Layer** provides a consistent interface for configuration and usage

## Core Infrastructure

### Memory Management

Tiny-CUDA-NN implements specialized memory management to maximize GPU performance:

```mermaid
classDiagram
    class GPUMemory~T~ {
        -T* m_data
        -size_t m_size
        -bool m_managed
        +resize(size_t)
        +enlarge(size_t)
        +copy_from_host()
        +copy_to_host()
        +memset()
    }
    
    class GPUMemoryArena {
        -CUdeviceptr m_base_address
        -size_t m_size
        -std::vector~CUmemGenericAllocationHandle~ m_handles
        +allocate(size_t)
        +free(size_t)
        +enlarge(size_t)
    }
    
    class Allocation {
        -uint8_t* m_data
        -cudaStream_t m_stream
        -size_t m_offset
        -std::shared_ptr~GPUMemoryArena~ m_workspace
        +data()
        +stream()
    }
    
    GPUMemoryArena --> Allocation : creates
    Allocation --> GPUMemoryArena : references
```

The memory management system consists of:

- `GPUMemory<T>`: Template class for type-safe GPU memory allocation and manipulation
- `GPUMemoryArena`: Efficient memory arena that minimizes allocation overhead during training
- `Allocation`: RAII wrapper for temporary allocations from the arena

Sources: [include/tiny-cuda-nn/gpu_memory.h:59-392](), [include/tiny-cuda-nn/gpu_memory.h:426-697]()

### Multi-Stream Processing

To leverage parallelism on the GPU, Tiny-CUDA-NN provides tools for managing multiple CUDA streams:

```mermaid
classDiagram
    class StreamAndEvent {
        -cudaStream_t m_stream
        -cudaEvent_t m_event
        +wait_for(cudaEvent_t)
        +wait_for(cudaStream_t)
        +signal(cudaStream_t)
        +get()
    }
    
    class MultiStream {
        -std::vector~StreamAndEvent~ m_streams
        -size_t m_n_streams
        -cudaEvent_t m_event
        +wait_for(cudaStream_t)
        +signal(cudaStream_t)
        +resize(size_t)
        +get(size_t)
    }
    
    class SyncedMultiStream {
        -std::shared_ptr~MultiStream~ m_multi_stream
        -cudaStream_t m_main_stream
        -size_t m_n_streams
        +get(size_t)
    }
    
    SyncedMultiStream --> MultiStream : contains
    MultiStream --> StreamAndEvent : contains
```

This system enables:
- Parallel execution of neural network operations
- Efficient synchronization between streams
- Resource sharing across multiple operations

Sources: [include/tiny-cuda-nn/multi_stream.h:41-94](), [include/tiny-cuda-nn/multi_stream.h:96-148](), [include/tiny-cuda-nn/multi_stream.h:196-252]()

## Neural Networks

Tiny-CUDA-NN provides two primary neural network implementations:

1. **FullyFusedMLP**: A highly optimized implementation for small MLPs that fuses operations for maximum throughput. Limited to hidden layers of size 16, 32, 64, or 128.

2. **CutlassMLP**: A more flexible implementation based on CUTLASS matrix multiplications. Supports arbitrary network sizes while still maintaining good performance.

```mermaid
classDiagram
    class DifferentiableObject {
        <<abstract>>
        +forward()
        +backward()
        +inference()
        +n_params()
    }
    
    class Network {
        <<abstract>>
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
    }
    
    class FullyFusedMLP {
        -n_neurons: uint32_t
        -n_hidden_layers: uint32_t
        -activation: Activation
        -output_activation: Activation
        +forward_impl()
        +backward_impl()
    }
    
    class CutlassMLP {
        -n_neurons: uint32_t
        -n_hidden_layers: uint32_t
        -activation: Activation
        -output_activation: Activation
        +forward_impl()
        +backward_impl()
    }
    
    DifferentiableObject <|-- Network
    Network <|-- FullyFusedMLP
    Network <|-- CutlassMLP
```

The neural networks are designed to work with different precision types depending on GPU architecture, automatically selecting the optimal configuration.

Sources: [README.md:175-178](), [DOCUMENTATION.md:31-58]()

## Input Encodings

Input encodings transform raw input data into more expressive representations before feeding it into neural networks. Tiny-CUDA-NN offers several encodings:

```mermaid
classDiagram
    class Encoding {
        <<abstract>>
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
    }
    
    class GridEncoding {
        -resolution: uint32_t
        -n_levels: uint32_t
        -n_features_per_level: uint32_t
        -per_level_scale: float
        +forward_impl()
        +backward_impl()
    }
    
    class FrequencyEncoding {
        -n_frequencies: uint32_t
        +forward_impl()
        +backward_impl()
    }
    
    class OneBlob {
        -n_bins: uint32_t
        +forward_impl()
        +backward_impl()
    }
    
    class CompositeEncoding {
        -encodings: vector~Encoding~
        -reduction_type: ReductionType
        +forward_impl()
        +backward_impl()
    }
    
    Encoding <|-- GridEncoding
    Encoding <|-- FrequencyEncoding
    Encoding <|-- OneBlob
    Encoding <|-- CompositeEncoding
```

Notable encodings include:

- **Grid Encoding**: Multiresolution hash encoding for efficient spatial representation, key to the performance of Instant Neural Graphics Primitives
- **Frequency Encoding**: Sinusoidal encoding popularized by NeRF
- **OneBlob Encoding**: Optimized for inputs with limited dynamic range
- **Composite Encoding**: Combines multiple encodings, useful for heterogeneous inputs

Sources: [README.md:180-188](), [DOCUMENTATION.md:60-191]()

## Network with Input Encoding

A key design pattern in Tiny-CUDA-NN is combining networks with input encodings:

```mermaid
classDiagram
    class DifferentiableObject {
        <<abstract>>
        +forward()
        +backward()
        +inference()
        +n_params()
    }
    
    class NetworkWithInputEncoding {
        -encoding: std::shared_ptr~Encoding~
        -network: std::shared_ptr~Network~
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
    }
    
    DifferentiableObject <|-- NetworkWithInputEncoding
    NetworkWithInputEncoding --> "1" Encoding : contains
    NetworkWithInputEncoding --> "1" Network : contains
```

This composition allows for flexible combinations of input encodings and network architectures, enabling adaptation to different problem domains.

Sources: [include/tiny-cuda-nn/config.h:46-51](), [include/tiny-cuda-nn/config.h:53-63]()

## Training System

The training system ties together networks, optimizers, and loss functions:

```mermaid
classDiagram
    class Trainer {
        -model: DifferentiableObject
        -optimizer: Optimizer
        -loss: Loss
        +training_step()
        +forward()
        +backward()
    }
    
    class Optimizer {
        <<abstract>>
        +step()
        +learning_rate()
        +set_learning_rate()
    }
    
    class Loss {
        <<abstract>>
        +evaluate()
        +gradient()
    }
    
    Trainer --> "1" DifferentiableObject : trains
    Trainer --> "1" Optimizer : uses
    Trainer --> "1" Loss : uses
```

Tiny-CUDA-NN provides multiple optimizers and loss functions:

- **Optimizers**: Adam, SGD, Shampoo, Novograd, and more
- **Loss Functions**: L1, L2, Relative L2, Cross Entropy, and others

Sources: [README.md:190-213](), [DOCUMENTATION.md:194-284](), [DOCUMENTATION.md:287-449]()

## Configuration System

Tiny-CUDA-NN uses a JSON-based configuration system to create and configure all components:

```mermaid
graph TD
    subgraph "Configuration System"
        JSON["JSON Configuration"] --> |"create_from_config()"| Model["TrainableModel"]
        
        Model --> Network["Network"]
        Model --> Encoding["Encoding"]
        Model --> Loss["Loss"]
        Model --> Optimizer["Optimizer"]
        Model --> Trainer["Trainer"]
    end
```

This allows for flexible creation of complete training setups with minimal code:

```cpp
// JSON configuration
nlohmann::json config = {
    {"loss", {"otype", "L2"}},
    {"optimizer", {"otype", "Adam", "learning_rate", 1e-3}},
    {"encoding", {"otype", "HashGrid", "n_levels", 16, /*...*/}},
    {"network", {"otype", "FullyFusedMLP", /*...*/}}
};

// Create trainable model
auto model = tcnn::create_from_config(n_input_dims, n_output_dims, config);

// Training step
model.trainer->training_step(inputs, targets, &loss);
```

Sources: [README.md:11-66](), [include/tiny-cuda-nn/config.h:46-65]()

## Integration with PyTorch

Tiny-CUDA-NN can be used as a PyTorch extension, providing its efficient implementations while integrating with the PyTorch ecosystem:

```mermaid
graph TD
    subgraph "PyTorch Integration"
        PythonAPI["PyTorch Python Classes"] --> CPPBindings["C++ Binding Layer"]
        CPPBindings --> TCNNCore["Tiny-CUDA-NN Library"]
        
        Encoder["tcnn.Encoding"] --> PythonAPI
        Network["tcnn.Network"] --> PythonAPI
        Combined["tcnn.NetworkWithInputEncoding"] --> PythonAPI
    end
```

The integration allows using the components either as a combined network with encoding or as separate modules in a PyTorch pipeline.

Sources: [README.md:125-166]()

## Applications

Tiny-CUDA-NN has been used in several significant research projects, particularly in the field of neural rendering:

- Instant Neural Graphics Primitives (hash encoding + fast MLP)
- Neural Radiance Caching for real-time rendering
- Various NeRF-related frameworks like NerfAcc and Nerfstudio

Its efficiency has made it a popular choice for performance-critical applications where rapid neural network evaluation is required.

Sources: [README.md:236-266]()

---

# Page: Core Systems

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

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/common.h](include/tiny-cuda-nn/common.h)
- [include/tiny-cuda-nn/gpu_matrix.h](include/tiny-cuda-nn/gpu_matrix.h)
- [include/tiny-cuda-nn/gpu_memory.h](include/tiny-cuda-nn/gpu_memory.h)
- [include/tiny-cuda-nn/gpu_memory_json.h](include/tiny-cuda-nn/gpu_memory_json.h)
- [include/tiny-cuda-nn/multi_stream.h](include/tiny-cuda-nn/multi_stream.h)
- [include/tiny-cuda-nn/trainer.h](include/tiny-cuda-nn/trainer.h)

</details>



This document details the GPU memory management systems in the Tiny-CUDA-NN library. It covers the core memory allocation classes, memory arenas for temporary allocations, matrix memory abstractions, and memory management best practices. For multi-stream processing that relates to memory management, see [Multi-Stream Processing](#2.2).

## Overview

Tiny-CUDA-NN employs a sophisticated memory management system designed to efficiently handle GPU memory allocations for neural network operations. The system provides two primary mechanisms:

1. **Persistent memory management** - Handled by `GPUMemory<T>` for long-lived allocations
2. **Temporary memory management** - Handled by `GPUMemoryArena` for stream-ordered, short-lived allocations

These components work together to minimize memory fragmentation, reduce allocation overhead, and optimize GPU memory usage across both training and inference operations.

```mermaid
graph TD
    subgraph "Memory Management System"
        GPUMem["GPUMemory<T>"]
        GPUArena["GPUMemoryArena"]
        GPUMatrix["GPUMatrix<T>"]
        
        GPUMem -->|"provides base for"| GPUMatrix
        GPUArena -->|"provides temporary memory for"| GPUMatrix
        GPUArena -->|"creates"| Alloc["GPUMemoryArena::Allocation"]
        
        GPUMem -->|"manages"| PersistMem["Persistent GPU Memory"]
        GPUArena -->|"manages"| TempMem["Temporary GPU Memory"]
        
        Stream["CUDA Streams"] -->|"has dedicated"| GPUArena
    end
```

Sources: [include/tiny-cuda-nn/gpu_memory.h:58-392](), [include/tiny-cuda-nn/gpu_memory.h:394-697](), [include/tiny-cuda-nn/gpu_matrix.h:43-521]()

## Core Memory Classes

### GPUMemory

The `GPUMemory<T>` template class provides a fundamental interface for managing memory on the GPU. It's similar to `std::vector` for CPU memory but operates on GPU memory.

Key features include:

- Automatic memory management (allocation/deallocation)
- Resizing capabilities
- Host-device memory transfers
- Optional use of CUDA managed memory

```mermaid
classDiagram
    class GPUMemory~T~ {
        -T* m_data
        -size_t m_size
        -bool m_managed
        +GPUMemory(size_t size, bool managed)
        +resize(size_t)
        +enlarge(size_t)
        +memset(int value)
        +copy_from_host(T* data, size_t num_elements)
        +copy_to_host(T* data, size_t num_elements)
        +data() T*
        +size() size_t
        +get_bytes() size_t
    }
```

#### Basic Usage:

1. **Creation**: Instantiate with size or default constructor
2. **Resizing**: Use `resize()` or `enlarge()` methods
3. **Data Transfer**: Use `copy_from_host()` and `copy_to_host()` methods
4. **Access**: Use `data()` to get the raw pointer
5. **Cleanup**: Automatic in destructor

Sources: [include/tiny-cuda-nn/gpu_memory.h:58-392]()

### GPUMemoryArena

The `GPUMemoryArena` class provides an efficient mechanism for temporary allocations with several advantages over direct allocations:

- **Virtual memory usage** - Allows efficient growth without reallocation
- **Memory pooling** - Reuses memory to reduce fragmentation
- **Stream-specific allocations** - Each CUDA stream can have its own arena

```mermaid
classDiagram
    class GPUMemoryArena {
        -vector~Interval~ m_free_intervals
        -map m_allocated_intervals
        -CUdeviceptr m_base_address
        -size_t m_size
        -vector~CUmemGenericAllocationHandle~ m_handles
        +allocate(size_t) size_t
        +free(size_t)
        +enlarge(size_t)
        +data() uint8_t*
        +size() size_t
    }
    
    class Interval {
        +size_t start
        +size_t end
        +bool overlaps(Interval)
        +Interval intersect(Interval)
        +size_t size()
    }
    
    class Allocation {
        -cudaStream_t m_stream
        -uint8_t* m_data
        -size_t m_offset
        -shared_ptr~GPUMemoryArena~ m_workspace
        +data() uint8_t*
        +stream() cudaStream_t
    }
    
    GPUMemoryArena o-- Interval
    GPUMemoryArena --> Allocation : "creates"
```

The arena works by managing a set of free intervals and providing portions of memory when requested. When memory is freed, it's returned to the free intervals and can be merged with adjacent free intervals to prevent fragmentation.

Sources: [include/tiny-cuda-nn/gpu_memory.h:394-697]()

### Memory Allocation Flow

The following diagram illustrates how memory is allocated and freed using the `GPUMemoryArena`:

```mermaid
sequenceDiagram
    participant Client
    participant allocate_workspace as allocate_workspace()
    participant Arena as GPUMemoryArena
    participant Alloc as GPUMemoryArena::Allocation
    
    Client->>allocate_workspace: Request memory(stream, bytes)
    allocate_workspace->>allocate_workspace: Get or create arena for stream
    allocate_workspace->>Arena: allocate(bytes)
    
    Arena->>Arena: Find best free interval
    
    alt Insufficient space
        Arena->>Arena: enlarge(needed_bytes)
    end
    
    Arena->>Arena: Mark interval as allocated
    Arena->>Alloc: Create allocation
    Alloc->>Client: Return allocation
    
    Note over Client,Alloc: Use memory...
    
    Client->>Alloc: Destructor called
    Alloc->>Arena: free(offset)
    Arena->>Arena: Mark interval as free
    Arena->>Arena: Merge adjacent free intervals
```

Sources: [include/tiny-cuda-nn/gpu_memory.h:426-663](), [include/tiny-cuda-nn/gpu_memory.h:699-720]()

## Matrix Memory Management

The library provides matrix abstractions over the underlying memory system:

- `GPUMatrixDynamic<T>` - Base matrix class
- `GPUMatrix<T, layout>` - Matrix with static layout (RowMajor or ColumnMajor)

These matrix classes can own their memory through either:
1. A `GPUMemory<uint8_t>` allocation
2. A `GPUMemoryArena::Allocation` for temporary usage

```mermaid
classDiagram
    class GPUMatrixBase {
        +n_bytes() size_t
        +set_data_unsafe(void* data)
        +allocate_shared_memory() static
    }
    
    class GPUMatrixDynamic~T~ {
        -T* m_data
        -uint32_t m_rows, m_cols, m_stride
        -MatrixLayout m_layout
        -shared_ptr~GPUMemory~ m_malloc_allocation
        -shared_ptr~GPUMemoryArena::Allocation~ m_arena_allocation
        +resize(uint32_t rows, uint32_t cols)
        +slice(...) GPUMatrixDynamic~T~
        +view() MatrixView~T~
        +data() T*
    }
    
    class GPUMatrix~T,layout~ {
        +static const MatrixLayout static_layout
        +slice(...) GPUMatrix~T,layout~
        +transposed() GPUMatrix~T,transposed_layout~
    }
    
    GPUMatrixBase <|-- GPUMatrixDynamic~T~
    GPUMatrixDynamic~T~ <|-- GPUMatrix~T,layout~
```

### Memory Layout

Matrices support two different memory layouts:

| Layout | Description | Access Pattern |
|--------|-------------|----------------|
| ColumnMajor (CM) | Elements in the same column are contiguous | `data[row + col * stride]` |
| RowMajor (RM) | Elements in the same row are contiguous | `data[col + row * stride]` |

```mermaid
graph TD
    subgraph "ColumnMajor (CM)"
        CM_00["(0,0)"] --> CM_10["(1,0)"]
        CM_10 --> CM_20["(2,0)"]
        CM_20 --> CM_01["(0,1)"]
        CM_01 --> CM_11["(1,1)"]
        CM_11 --> CM_21["(2,1)"]
    end
    
    subgraph "RowMajor (RM)"
        RM_00["(0,0)"] --> RM_01["(0,1)"]
        RM_01 --> RM_02["(0,2)"]
        RM_02 --> RM_10["(1,0)"]
        RM_10 --> RM_11["(1,1)"]
        RM_11 --> RM_12["(1,2)"]
    end
```

Sources: [include/tiny-cuda-nn/gpu_matrix.h:43-521](), [include/tiny-cuda-nn/common.h:157-167]()

## Memory Optimization Techniques

### Shared Memory Allocation

The library provides mechanisms to allocate shared memory across multiple matrices, reducing memory fragmentation:

```cpp
// Allocate shared memory for multiple matrices
GPUMemory<char> shared_memory;
std::vector<GPUMatrix<float>> matrices = {...};
GPUMatrixBase::allocate_shared_memory(shared_memory, matrices);
```

This is particularly useful for complex operations that need multiple temporary matrices.

### Stream-specific Memory Management

Memory arenas are organized by CUDA stream to maximize parallelism and reduce synchronization:

```mermaid
graph TD
    subgraph "Stream Memory Management"
        Stream1["CUDA Stream 1"] --> Arena1["Memory Arena 1"]
        Stream2["CUDA Stream 2"] --> Arena2["Memory Arena 2"]
        null["nullptr (Default Stream)"] --> GlobalArena["Global Arena"]
        
        Arena1 --> Alloc1A["Allocation 1A"]
        Arena1 --> Alloc1B["Allocation 1B"]
        Arena2 --> Alloc2A["Allocation 2A"]
        GlobalArena --> GlobalAlloc["Global Allocation"]
    end
```

The `allocate_workspace()` function automatically selects the appropriate arena based on the provided stream:

```cpp
// Get arena for specific stream
auto allocation = allocate_workspace(stream, bytes_needed);

// Get arena for default stream
auto allocation = allocate_workspace(nullptr, bytes_needed);
```

Sources: [include/tiny-cuda-nn/gpu_memory.h:699-720](), [include/tiny-cuda-nn/multi_stream.h:38-254]()

### Memory Management in Trainer

The `Trainer` class demonstrates a typical usage pattern of memory management for neural network operations:

```mermaid
graph TD
    Trainer["Trainer<T,PARAMS_T>"] --> GPUMemory["GPUMemory<char> m_params_buffer"]
    Trainer --> Model["DifferentiableObject (Model)"]
    Trainer --> Optimizer["Optimizer<PARAMS_T>"]
    
    GPUMemory --> Params["m_params: PARAMS_T*"]
    GPUMemory --> ParamsFP["m_params_full_precision: float*"]
    GPUMemory --> Gradients["m_param_gradients: PARAMS_T*"]
    
    Model -->|"uses"| Params
    Model -->|"uses"| ParamsFP
    Optimizer -->|"updates"| Params
    
    ForwardContext["ForwardContext"] -->|"contains"| OutputMatrix["GPUMatrix<COMPUTE_T> output"]
    ForwardContext -->|"contains"| GradMatrix["GPUMatrix<COMPUTE_T> dL_doutput"]
```

The trainer allocates a single buffer to store parameters, full-precision parameters, and gradients, maximizing memory efficiency.

Sources: [include/tiny-cuda-nn/trainer.h:48-361]()

## Best Practices

1. **Use `GPUMemory` for persistent allocations** that need to exist for the lifetime of objects

2. **Use `allocate_workspace` for temporary allocations** that are only needed during computations:
   ```cpp
   auto allocation = allocate_workspace(stream, bytes_needed);
   // Use allocation.data() for computations
   // Memory automatically freed when allocation goes out of scope
   ```

3. **Prefer stream-specific allocations** to enable better parallelism:
   ```cpp
   // Each stream gets its own arena
   auto allocation1 = allocate_workspace(stream1, bytes);
   auto allocation2 = allocate_workspace(stream2, bytes);
   ```

4. **Use `GPUMatrix` shared allocations** for multiple related matrices:
   ```cpp
   std::vector<GPUMatrix<float>> matrices = {...};
   auto allocation = GPUMatrixBase::allocate_shared_memory(stream, matrices);
   ```

5. **Clean up stream resources** when streams are destroyed:
   ```cpp
   // Free stream-specific resources
   free_gpu_memory_arena(stream);
   free_multi_streams(stream);
   ```

Sources: [include/tiny-cuda-nn/gpu_memory.h:699-754](), [include/tiny-cuda-nn/multi_stream.h:164-193]()

## Memory Management Architecture

The following diagram shows the overall architecture of the memory management system:

```mermaid
graph TD
    subgraph "Application Layer"
        Network["Neural Network"]
        Trainer["Trainer"]
        Encoding["Input Encoding"]
    end
    
    subgraph "Memory Abstractions"
        GPUMatrix["GPUMatrix Classes"]
        MatrixView["MatrixView"]
        PitchedPtr["PitchedPtr"]
    end
    
    subgraph "Memory Management"
        GPUMemory["GPUMemory<T>"]
        GPUArena["GPUMemoryArena"]
        Workspace["allocate_workspace()"]
    end
    
    subgraph "CUDA Resources"
        CUDAMem["CUDA Memory"]
        CUDAStream["CUDA Streams"]
        VirtualMem["Virtual Memory"]
    end
    
    Network --> GPUMatrix
    Trainer --> GPUMatrix
    Encoding --> GPUMatrix
    
    GPUMatrix --> GPUMemory
    GPUMatrix --> GPUArena
    GPUMatrix --> MatrixView
    MatrixView --> PitchedPtr
    
    GPUMemory --> CUDAMem
    GPUArena --> CUDAMem
    GPUArena --> VirtualMem
    
    Workspace --> GPUArena
    
    CUDAStream --> GPUArena
```

Sources: [include/tiny-cuda-nn/gpu_memory.h](), [include/tiny-cuda-nn/gpu_matrix.h](), [include/tiny-cuda-nn/common.h:276-339]()

---

# Page: Multi-Stream Processing

# Multi-Stream Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/common.h](include/tiny-cuda-nn/common.h)
- [include/tiny-cuda-nn/gpu_memory.h](include/tiny-cuda-nn/gpu_memory.h)
- [include/tiny-cuda-nn/multi_stream.h](include/tiny-cuda-nn/multi_stream.h)

</details>



This document describes the multi-stream processing system in Tiny-CUDA-NN, which enables efficient parallel execution of GPU workloads across multiple CUDA streams. The multi-stream system provides abstractions for stream synchronization, management, and resource allocation. For information about memory management, see [Memory Management](#2.1).

## Overview

Tiny-CUDA-NN implements a multi-stream processing system to parallelize computations across multiple CUDA streams. CUDA streams are sequences of operations that execute in order on the GPU, but operations in different streams may execute concurrently. This system allows Tiny-CUDA-NN to:

1. Parallelize independent workloads
2. Manage synchronization between streams
3. Efficiently allocate and use GPU resources per stream
4. Provide clean RAII (Resource Acquisition Is Initialization) abstractions for stream management

```mermaid
flowchart TB
    subgraph "Multi-Stream System"
        StreamAndEvent["StreamAndEvent
        - Single stream with event
        - Basic synchronization"]

        MultiStream["MultiStream
        - Collection of streams
        - Group synchronization"]

        SyncedMultiStream["SyncedMultiStream
        - RAII wrapper
        - Automatic synchronization"]

        StreamPools["Stream Pools
        - Per-parent-stream stacks
        - Resource reuse"]
        
        MemoryArenas["GPU Memory Arenas
        - Stream-specific memory
        - Efficient allocation"]
    end

    StreamAndEvent --> MultiStream
    MultiStream --> SyncedMultiStream
    StreamPools --> MultiStream
    MultiStream --> StreamPools
    SyncedMultiStream --> MemoryArenas
    
    style StreamAndEvent stroke-width:2px
    style MultiStream stroke-width:2px
    style SyncedMultiStream stroke-width:2px
```

Sources: [include/tiny-cuda-nn/multi_stream.h:41-94](), [include/tiny-cuda-nn/multi_stream.h:96-148](), [include/tiny-cuda-nn/multi_stream.h:196-252]()

## Core Components

### StreamAndEvent

`StreamAndEvent` is the basic building block of the multi-stream system. It pairs a CUDA stream with a CUDA event to enable synchronization operations.

Key functionalities:
- Creates and manages a CUDA stream and event pair
- Provides methods for waiting on events from other streams
- Allows signaling other streams with its event

```mermaid
classDiagram
    class StreamAndEvent {
        -cudaStream_t m_stream
        -cudaEvent_t m_event
        +wait_for(cudaEvent_t event)
        +wait_for(cudaStream_t stream)
        +signal(cudaStream_t stream)
        +get()
    }
```

Sources: [include/tiny-cuda-nn/multi_stream.h:41-94]()

### MultiStream

`MultiStream` manages multiple `StreamAndEvent` instances for parallel workloads. It provides operations to synchronize all managed streams with a parent stream.

Key functionalities:
- Contains a collection of `StreamAndEvent` instances
- Provides bulk synchronization operations
- Efficiently resizes to accommodate varying numbers of streams

```mermaid
classDiagram
    class MultiStream {
        -vector~StreamAndEvent~ m_streams
        -size_t m_n_streams
        -cudaEvent_t m_event
        +signal(cudaStream_t outer_stream)
        +wait_for(cudaStream_t stream)
        +resize(size_t n_streams)
        +get(size_t idx)
    }
    
    class StreamAndEvent {
        -cudaStream_t m_stream
        -cudaEvent_t m_event
    }
    
    MultiStream *-- StreamAndEvent : Contains
```

Sources: [include/tiny-cuda-nn/multi_stream.h:96-148]()

### SyncedMultiStream

`SyncedMultiStream` is a RAII wrapper around `MultiStream` that automatically handles synchronization when created and destroyed. It's the recommended interface for most use cases.

Key functionalities:
- Automatically synchronizes streams when created and destroyed
- Provides a simple interface for accessing managed streams
- Ensures proper resource cleanup

```mermaid
classDiagram
    class SyncedMultiStream {
        -shared_ptr~MultiStream~ m_multi_stream
        -cudaStream_t m_main_stream
        -size_t m_n_streams
        +get(size_t idx)
    }
    
    class MultiStream {
        -vector~StreamAndEvent~ m_streams
        -size_t m_n_streams
    }
    
    SyncedMultiStream --> MultiStream : Owns
```

Sources: [include/tiny-cuda-nn/multi_stream.h:196-252]()

## Stream Pool Management

Tiny-CUDA-NN maintains pools of streams for efficient resource reuse. This system prevents frequent creation and destruction of CUDA streams, which can be expensive operations.

The library uses two main structures to manage stream pools:
1. **Stream-specific multi-streams**: Streams associated with a parent stream
2. **Global multi-streams**: Streams not tied to a specific parent stream

```mermaid
flowchart TD
    subgraph "Stream Pool Management"
        direction TB
        Stream["Parent Stream"] --> StreamStack["Stream-specific Stack"]
        StreamStack --> MultiStreams["MultiStream Instances"]
        
        Device["CUDA Device"] --> GlobalStack["Global Stream Stack"]
        GlobalStack --> GlobalMulti["Global MultiStream Instances"]
    end
    
    Reserve["reserve_multi_stream()"] --> |"Get from pool"| StreamStack
    Return["return_multi_stream()"] --> |"Return to pool"| StreamStack
    
    style Stream stroke-width:2px
    style Device stroke-width:2px
```

Key functions:
- `reserve_multi_stream(stream, n_streams)`: Gets a `MultiStream` from the appropriate pool
- `return_multi_stream(stream, multi_stream)`: Returns a `MultiStream` to the pool
- `free_multi_streams(stream)`: Clears all streams associated with a parent stream

Sources: [include/tiny-cuda-nn/multi_stream.h:150-193]()

## Integration with Memory Management

The multi-stream system integrates with Tiny-CUDA-NN's memory management to provide stream-specific memory arenas. This enables efficient memory allocation that follows the same lifetime as the stream operations.

```mermaid
flowchart LR
    subgraph "Stream-Specific Resources"
        Stream["CUDA Stream"] --> Memory["GPUMemoryArena"]
        Stream --> MultiStream["MultiStream Pool"]
    end
    
    allocate["allocate_workspace(stream, bytes)"] --> Memory
    SyncedMS["SyncedMultiStream"] --> Stream
    
    subgraph "Memory Operations"
        Memory --> Allocation["GPUMemoryArena::Allocation"]
        Allocation --> |"Automatic cleanup"| StreamEnd["Stream completion"]
    end
    
    style Stream stroke-width:2px
    style Memory stroke-width:2px
```

Stream-specific memory functions:
- `allocate_workspace(stream, n_bytes)`: Allocates memory tied to a specific stream
- `free_gpu_memory_arena(stream)`: Frees memory arenas associated with a stream

Each stream has its own memory arena to prevent resource contention between parallel operations.

Sources: [include/tiny-cuda-nn/gpu_memory.h:699-720](), [include/tiny-cuda-nn/gpu_memory.h:743-749]()

## Usage Patterns

### Basic Multi-Stream Usage

When using multiple streams for parallel processing, the typical pattern is:

1. Create a `SyncedMultiStream` with the desired number of streams
2. Use the streams for parallel operations
3. Let the `SyncedMultiStream` handle synchronization automatically

```
// Create a synced multi-stream with 4 streams
SyncedMultiStream multi_stream(main_stream, 4);

// Get individual streams
cudaStream_t stream0 = multi_stream.get(0); // Main stream
cudaStream_t stream1 = multi_stream.get(1); // Additional stream 1
cudaStream_t stream2 = multi_stream.get(2); // Additional stream 2
cudaStream_t stream3 = multi_stream.get(3); // Additional stream 3

// Use streams for parallel operations
// ...

// SyncedMultiStream destructor automatically synchronizes
```

The `SyncedMultiStream` constructor waits for the main stream before starting operations on child streams, and its destructor ensures that the main stream waits for all child streams to complete before continuing.

Sources: [include/tiny-cuda-nn/multi_stream.h:196-252]()

### Stream Synchronization

The system provides several synchronization primitives:

1. **Wait for an event**: `stream_and_event.wait_for(event)`
2. **Wait for a stream**: `stream_and_event.wait_for(stream)`
3. **Signal a stream**: `stream_and_event.signal(stream)`
4. **Bulk synchronization**: `multi_stream.wait_for(stream)` and `multi_stream.signal(stream)`

These primitives enable fine-grained control over execution order when needed.

Sources: [include/tiny-cuda-nn/multi_stream.h:41-94](), [include/tiny-cuda-nn/multi_stream.h:96-148]()

## Memory Considerations

When working with multiple streams, memory management requires special attention:

1. **Stream-specific allocations**: Use `allocate_workspace(stream, size)` to allocate memory associated with a specific stream
2. **Automatic cleanup**: Memory allocations are automatically freed when the allocation object goes out of scope
3. **Memory arena reuse**: Arenas are pooled by stream for efficient reuse

The `GPUMemoryArena::Allocation` class provides RAII semantics for stream-specific memory, ensuring proper cleanup even in the presence of exceptions.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant SMS as "SyncedMultiStream"
    participant MS as "MultiStream Pool"
    participant MA as "Memory Arena"
    
    App->>SMS: Create(stream, n_streams)
    SMS->>MS: reserve_multi_stream(stream, n-1)
    SMS->>SMS: wait_for(main_stream)
    
    App->>MA: allocate_workspace(stream1, size)
    MA->>App: Return Allocation
    
    Note over App: Use streams and memory
    
    App->>SMS: Destroy
    SMS->>MS: Signal main_stream
    SMS->>MS: return_multi_stream()
    App->>MA: Allocation destroyed
    MA->>MA: Free memory
```

Sources: [include/tiny-cuda-nn/gpu_memory.h:613-663](), [include/tiny-cuda-nn/multi_stream.h:196-215]()

## Best Practices

1. **Use `SyncedMultiStream` when possible**: It handles synchronization automatically and follows RAII principles
2. **Allocate stream-specific memory**: Use `allocate_workspace(stream, size)` for memory used by a specific stream
3. **Avoid excessive streams**: Creating too many streams can harm performance due to scheduling overhead
4. **Be aware of dependencies**: Ensure operations that depend on each other run in the same stream or are properly synchronized
5. **Release resources**: Ensure `free_multi_streams(stream)` is called when a parent stream is destroyed

The system is designed to automatically handle most synchronization and resource management concerns, but understanding the underlying mechanisms helps in building efficient parallel GPU algorithms.

Sources: [include/tiny-cuda-nn/multi_stream.h:196-252](), [include/tiny-cuda-nn/multi_stream.h:150-193]()

---

# Page: Math Utilities

# Math Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [include/tiny-cuda-nn/common_device.h](include/tiny-cuda-nn/common_device.h)
- [include/tiny-cuda-nn/common_host.h](include/tiny-cuda-nn/common_host.h)
- [include/tiny-cuda-nn/vec.h](include/tiny-cuda-nn/vec.h)
- [src/network.cu](src/network.cu)

</details>



The Math Utilities module provides a comprehensive set of mathematical operations and data structures used throughout the Tiny-CUDA-NN library. These utilities are designed for high-performance GPU computation and form the foundation for vector/matrix operations, activations, and various mathematical functions needed for neural network inference and training.

## Overview

The Math Utilities module consists of several key components:

1. Vector operations and data structures
2. Matrix operations and transformations
3. Basic mathematical functions and constants
4. Activation functions and their derivatives
5. Specialized functions (e.g., spherical harmonics)

```mermaid
classDiagram
    class "Math Utilities" {
        <<module>>
    }
    class "Vector Math" {
        tvec template
        vector operations
        type aliases
    }
    class "Matrix Math" {
        tmat template
        matrix operations
        transformations
    }
    class "Quaternion Math" {
        tquat template
        quaternion operations
    }
    class "Activation Functions" {
        ReLU/LeakyReLU
        Exponential/Sine
        Sigmoid/Tanh
        Softplus/Squareplus
    }
    class "Common Functions" {
        softmax
        logistic/logit
        constants (PI, SQRT2)
    }
    class "Specialized Functions" {
        spherical harmonics
        random number generation
    }
    
    "Math Utilities" --> "Vector Math"
    "Math Utilities" --> "Matrix Math"
    "Math Utilities" --> "Quaternion Math"
    "Math Utilities" --> "Activation Functions"
    "Math Utilities" --> "Common Functions"
    "Math Utilities" --> "Specialized Functions"
```

Sources: [include/tiny-cuda-nn/vec.h:29-1198](), [include/tiny-cuda-nn/common_device.h:31-418]()

## Vector Math

The vector mathematics functionality is implemented through a templated vector class `tvec<T, N, A>`, where:
- `T` is the element type (float, double, etc.)
- `N` is the number of elements
- `A` is the alignment (defaults to sizeof(T))

### Vector Classes and Types

The library provides specialized implementations for common vector dimensions (1D, 2D, 3D, 4D) with convenient member access (x, y, z, w).

```mermaid
classDiagram
    class "tvec~T, N, A~" {
        <<template>>
        +T data[N]
        +operator[]()
        +slice~OFFSET, M~()
        +xy()/xyz()/xyzw()
    }
    class "tvec~T, 1, A~" {
        +T x/r
    }
    class "tvec~T, 2, A~" {
        +T x/r
        +T y/g
    }
    class "tvec~T, 3, A~" {
        +T x/r
        +T y/g
        +T z/b
    }
    class "tvec~T, 4, A~" {
        +T x/r
        +T y/g
        +T z/b
        +T w/a
    }
    class "Type Aliases" {
        vec1, vec2, vec3, vec4
        ivec1, ivec2, ivec3, ivec4
        uvec1, uvec2, uvec3, uvec4
        bvec1, bvec2, bvec3, bvec4
    }
    
    "tvec~T, N, A~" <|-- "tvec~T, 1, A~"
    "tvec~T, N, A~" <|-- "tvec~T, 2, A~"
    "tvec~T, N, A~" <|-- "tvec~T, 3, A~"
    "tvec~T, N, A~" <|-- "tvec~T, 4, A~"
    "tvec~T, N, A~" --> "Type Aliases"
```

Sources: [include/tiny-cuda-nn/vec.h:117-173](), [include/tiny-cuda-nn/vec.h:493-509]()

### Vector Operations

The vector class provides a rich set of component-wise and vector-specific operations:

1. **Basic Arithmetic Operations**:
   - Addition, subtraction, multiplication, division
   - Component-wise min/max
   - Component-wise clamp

2. **Vector-Specific Operations**:
   - Dot product: `dot(a, b)`
   - Cross product: `cross(a, b)`
   - Normalization: `normalize(v)`
   - Length: `length(v)` and `length2(v)`
   - Distance: `distance(a, b)`

3. **Component-wise Mathematical Functions**:
   - `abs`, `sin`, `cos`, `tan`
   - `asin`, `acos`, `atan`
   - `sqrt`, `exp`, `log`
   - `floor`, `ceil`, `pow`

```cpp
// Example usage patterns:
vec3 a = {1.0f, 2.0f, 3.0f};
vec3 b = {4.0f, 5.0f, 6.0f};
float dot_product = dot(a, b);
vec3 normalized = normalize(a);
vec3 result = a + b * 2.0f;
```

Sources: [include/tiny-cuda-nn/vec.h:178-198](), [include/tiny-cuda-nn/vec.h:222-296](), [include/tiny-cuda-nn/vec.h:426-463]()

### Atomic Operations

For parallel computation, the vector class supports atomic operations on GPU memory:

- `atomic_add(dst, vec)` - Atomic addition to global memory
- `atomic_add_gmem(dst, vec)` - Optimized atomic addition to global memory

Sources: [include/tiny-cuda-nn/vec.h:299-351]()

## Matrix Math

Matrix operations are provided through the templated matrix class `tmat<T, N, M>`, where:
- `T` is the element type
- `N` is the number of rows
- `M` is the number of columns

### Matrix Class and Operations

The matrix class stores data in row-major order and provides various operations:

1. **Basic Operations**:
   - Element access: `m[i][j]`
   - Construction with scalar, vectors, or individual elements
   - Matrix-vector multiplication: `m * v`
   - Matrix-matrix multiplication: `m * n`

2. **Matrix Transformations**:
   - Transpose: `transpose(m)`
   - Determinant: `determinant(m)`
   - Adjoint: `adjoint(m)`
   - Inverse: `inverse(m)`
   - Matrix exponential: `mat_exp(m)`
   - Matrix logarithm: `mat_log(m)`

3. **Specialized Operations**:
   - Rotation matrices: `rotmat(angle, axis)`
   - Orthogonalization: `orthogonalize(m)`
   - SO(3) operations: `so3_log(m)`, `so3_exp(m)`
   - SE(3) operations: `se3_log(m)`, `se3_exp(m)`

```mermaid
classDiagram
    class "tmat~T, N, M~" {
        <<template>>
        +tvec~T, M~ m[N]
        +T d[M*N]
        +operator[]()
        +static identity()
        +static zero()
    }
    class "Matrix Operations" {
        +determinant(m)
        +adjoint(m)
        +inverse(m)
        +transpose(m)
        +mat_sqrt(m)
        +mat_log(m)
        +mat_exp(m)
        +rotmat(angle, axis)
    }
    class "Type Aliases" {
        mat2, mat3, mat4
        mat2x2, mat3x3, mat4x4
        mat2x3, mat3x2, mat4x3
        dmat2, dmat3, dmat4
    }
    
    "tmat~T, N, M~" --> "Matrix Operations"
    "tmat~T, N, M~" --> "Type Aliases"
```

Sources: [include/tiny-cuda-nn/vec.h:520-653](), [include/tiny-cuda-nn/vec.h:765-939](), [include/tiny-cuda-nn/vec.h:1040-1060]()

## Quaternion Math

The quaternion class `tquat<T>` provides operations for 3D rotations and related transformations:

### Quaternion Class and Operations

1. **Basic Operations**:
   - Construction from components or rotation matrix
   - Addition, subtraction, multiplication
   - Dot product, normalization

2. **Rotation Operations**:
   - Spherical linear interpolation: `slerp(a, b, t)`
   - Conversion to matrix: `to_mat3(q)`
   - Extraction of angle and axis: `angle(q)`, `axis(q)`

```mermaid
classDiagram
    class "tquat~T~" {
        <<template>>
        +T w, x, y, z
        +tquat(w, x, y, z)
        +tquat(tmat~T, 3, 3~)
    }
    class "Quaternion Operations" {
        +dot(a, b)
        +length(a)
        +normalize(a)
        +cross(a, b)
        +slerp(a, b, t)
        +angle(a)
        +axis(a)
        +to_mat3(a)
    }
    class "Type Aliases" {
        quat
    }
    
    "tquat~T~" --> "Quaternion Operations"
    "tquat~T~" --> "Type Aliases"
```

Sources: [include/tiny-cuda-nn/vec.h:1062-1196]()

## Common Mathematical Functions

The library provides a variety of mathematical functions optimized for GPU computation:

### Constants

```cpp
static constexpr float PI = 3.14159265358979323846f;
static constexpr float SQRT2 = 1.41421356237309504880f;
```

Sources: [include/tiny-cuda-nn/common_device.h:39-40]()

### Basic Math Functions

- `logistic(x)`: Sigmoid function (1.0f / (1.0f + expf(-x)))
- `logit(x)`: Inverse of logistic function (-logf(1.0f / (fminf(fmaxf(x, 1e-9f), 1.0f - 1e-9f)) - 1.0f))
- `softmax(vals)`: Softmax normalization for arrays

Sources: [include/tiny-cuda-nn/common_device.h:42-78]()

### Activation Functions

The library implements various activation functions and their derivatives:

```mermaid
flowchart TD
    subgraph "Activation Functions"
        A["Input x"] --> B{"Activation Type"}
        B -->|"ReLU"| C["max(x, 0)"]
        B -->|"LeakyReLU"| D["x > 0 ? x : 0.01x"]
        B -->|"Exponential"| E["exp(x)"]
        B -->|"Sine"| F["sin(x)"]
        B -->|"Sigmoid"| G["logistic(x)"]
        B -->|"Squareplus"| H["0.5(x + sqrt(x² + 4))/K_ACT"]
        B -->|"Softplus"| I["log(exp(x*K_ACT) + 1)/K_ACT"]
        B -->|"Tanh"| J["tanh(x)"]
        B -->|"None"| K["x"]
    end
```

The activation functions are implemented in the `warp_activation` template function, with corresponding backward functions for gradient computation:

- `warp_activation<T>`: Forward pass for activation functions
- `warp_activation_backward_in<T>`: Backward pass for activation functions (using input)
- `warp_activation_backward<T>`: Backward pass for activation functions (using output)

Sources: [include/tiny-cuda-nn/common_device.h:102-304]()

## Random Number Generation

The library includes utilities for random number generation:

- `iqrand`: Fast pseudorandom number generator based on integer state
- `pcg32`: PCG random number generator (used as the default)
- `random_val(seed, idx)`: Function to generate a random float value

Sources: [include/tiny-cuda-nn/common_device.h:306-337]()

## Specialized Functions: Spherical Harmonics

The library provides specialized functions for spherical harmonics computation:

- `sh_enc<T>`: Computes spherical harmonics basis functions up to a given degree
- `sh_enc_grad<T>`: Computes gradients of spherical harmonics basis functions

These functions are particularly useful for encoding directional data in neural network inputs.

Sources: [include/tiny-cuda-nn/common_device.h:339-631]()

## Integration with Neural Networks

The Math Utilities module forms the foundation for neural network operations throughout the codebase:

```mermaid
flowchart TD
    subgraph "Neural Network Operations"
        direction LR
        A["Input Data"] --> B["Encoding Layer"]
        B --> C["Network Layer"]
        C --> D["Output Layer"]
        
        E["Math Utilities"] -.-> B
        E -.-> C
        E -.-> D
    end
    
    subgraph "Math Utilities Components"
        direction TB
        E -.-> F["Vector Operations"]
        E -.-> G["Matrix Operations"]
        E -.-> H["Activation Functions"]
        E -.-> I["Specialized Functions"]
    end
```

The neural network components leverage these math utilities in various ways:

1. **Encodings**: Use vector operations and specialized functions like spherical harmonics
2. **Network Layers**: Use matrix operations for transformations and activation functions
3. **Training**: Use gradient computations from activation backward functions

Sources: [src/network.cu:30-32]()

## Numerical Precision Considerations

The library is designed to work with different numerical precision types, including:

- `float`: Single-precision floating point
- `double`: Double-precision floating point
- `__half`: Half-precision floating point (on CUDA devices with appropriate support)

Special optimizations are available for half-precision types on supported hardware, particularly for vector and matrix operations.

Sources: [include/tiny-cuda-nn/vec.h:356-391]()

---

# Page: Neural Networks

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/common_device.h](include/tiny-cuda-nn/common_device.h)
- [src/network.cu](src/network.cu)

</details>



This document details the neural network components within the Tiny-CUDA-NN library. It covers the core network architecture, available implementations, and how networks can be configured and used. For information about input encodings that transform network inputs, see [Input Encodings](#4).

## Overview

Tiny-CUDA-NN provides optimized neural network implementations designed for high-performance inference and training on NVIDIA GPUs. The library focuses on fully connected multi-layer perceptrons (MLPs) with specialized implementations that leverage CUDA optimizations.

```mermaid
flowchart TD
    subgraph "Neural Network System"
        Network["Network Abstract Base Class"]
        DiffObj["DifferentiableObject"]
        FFMLP["FullyFusedMLP"]
        CMLP["CutlassMLP"]
        ActFunc["Activation Functions"]
        Creation["Network Creation Factory"]
        
        DiffObj --> Network
        Network --> FFMLP
        Network --> CMLP
        ActFunc --> Network
        Network --> Creation
    end
    
    subgraph "External Integration"
        JSON["JSON Configuration"]
        InputEnc["Input Encodings"]
        Train["Training System"]
        
        JSON --> Creation
        Network --> InputEnc
        Network --> Train
    end
```

Sources: [src/network.cu:28-74]()/[include/tiny-cuda-nn/common_device.h:38-167]()

## Network Base Class

All neural networks in Tiny-CUDA-NN derive from the `Network` abstract base class, which itself inherits from `DifferentiableObject`. This common interface enables consistent training and inference across different network implementations.

```mermaid
classDiagram
    class DifferentiableObject {
        <<abstract>>
        +forward()
        +backward()
        +inference()
        +n_params()
    }
    
    class Network {
        <<abstract>>
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
        +n_input_dims() : uint32_t
        +n_output_dims() : uint32_t
        +input_layout() : MatrixLayout
        +output_layout() : MatrixLayout
    }
    
    DifferentiableObject <|-- Network
    Network <|-- FullyFusedMLP
    Network <|-- CutlassMLP
    
    class FullyFusedMLP {
        +N_NEURONS : template parameter
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
    }
    
    class CutlassMLP {
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
    }
```

The `Network` interface defines the following key operations:
- `forward_impl()` - Compute network outputs from inputs
- `backward_impl()` - Compute gradients for backpropagation
- `inference_mixed_precision_impl()` - Perform inference with potentially lower precision

Sources: [src/network.cu:30-47]()

## Network Implementations

Tiny-CUDA-NN provides two primary MLP implementations:

### FullyFusedMLP

The `FullyFusedMLP` implementation uses a "megakernel" approach where the entire network evaluation is performed in a single CUDA kernel. This high-performance implementation:

- Only supports fixed neuron counts (16, 32, 64, or 128 neurons per layer)
- Requires half precision (`__half`) format
- Needs GPU architecture SM 75 or higher (Turing architecture and above)
- Uses CUDA Warp Matrix Multiply-Accumulate (WMMA) operations for maximum throughput
- Offers the highest performance when constraints are met

```mermaid
flowchart LR
    subgraph "FullyFusedMLP Processing"
        Input["Input"] --> WMMA["WMMA Operations"]
        WMMA --> SharedMem["Shared Memory"]
        SharedMem --> Activation["Activation Functions"]
        Activation --> NextLayer["Next Layer or Output"]
    end
```

Sources: [src/network.cu:100-125]()

### CutlassMLP

The `CutlassMLP` is a more flexible implementation based on NVIDIA's CUTLASS template library:

- Supports any number of neurons per layer
- Works with both half (`__half`) and single precision (`float`) formats
- Compatible with all supported CUDA architectures
- Uses optimized matrix multiplication routines from CUTLASS
- Provides a balance between flexibility and performance

```mermaid
flowchart LR
    subgraph "CutlassMLP Processing"
        Input["Input"] --> MatMul["CUTLASS MatMul"]
        MatMul --> Bias["Bias Addition"]
        Bias --> Activation["Activation Functions"]
        Activation --> NextLayer["Next Layer or Output"]
    end
```

Sources: [src/network.cu:126-135]()

## Activation Functions

The library supports various activation functions that can be applied to hidden layers and outputs. These are implemented as GPU device functions in `common_device.h`.

```mermaid
classDiagram
    class Activation {
        <<enumeration>>
        None
        ReLU
        Exponential
        Sine
        Sigmoid
        Squareplus
        Softplus
        Tanh
        LeakyReLU
    }
    
    class ActivationOps {
        +warp_activation() : Forward pass
        +warp_activation_backward() : Backward pass using output values
        +warp_activation_backward_in() : Backward pass using input values
    }
    
    Activation -- ActivationOps
```

Each activation function has:
- Forward implementation for inference
- Backward implementations for gradient computation
- Specialized CUDA kernels for efficient evaluation

Table of activation functions and their properties:

| Activation | Formula | Derivative | Notes |
|------------|---------|------------|-------|
| ReLU | max(x, 0) | x > 0 ? 1 : 0 | Fast, sparse activations |
| Sigmoid | 1/(1+e^(-x)) | s(x) * (1-s(x)) | Output range [0, 1] |
| Tanh | tanh(x) | 1 - tanh^2(x) | Output range [-1, 1] |
| Sine | sin(x) | cos(x) | Periodic, useful for certain tasks |
| Exponential | e^x | e^x | Unbounded positive range |
| Squareplus | 0.5 * (x + sqrt(x² + 4))/K | y²/(y² + 1) | Smooth ReLU approximation |
| Softplus | log(1+e^(x*K))/K | sigmoid(x*K) | Smooth ReLU approximation |
| LeakyReLU | x > 0 ? x : 0.01*x | x > 0 ? 1 : 0.01 | Prevents "dead" neurons |

Sources: [include/tiny-cuda-nn/common_device.h:86-304]()

## Network Creation and Configuration

Networks are created through a factory pattern in the `create_network` function, which accepts a JSON configuration. This allows for flexible specification of network architecture via configuration files.

```mermaid
flowchart TD
    JSON["JSON Configuration"] --> Parser["select_network()"]
    Parser --> Factory["create_network()"]
    
    Factory --> FFMLP["FullyFusedMLP"]
    Factory --> CMLP["CutlassMLP"]
    
    subgraph "JSON Example"
        direction TB
        json["{
            'otype': 'FullyFusedMLP',
            'n_neurons': 128,
            'n_hidden_layers': 5,
            'n_input_dims': 32,
            'n_output_dims': 3,
            'activation': 'ReLU',
            'output_activation': 'None'
        }"]
    end
    
    JSON --- json
```

Key network configuration parameters:
- `otype`: Network type ("FullyFusedMLP", "CutlassMLP", or "MLP" which auto-selects)
- `n_neurons`: Number of neurons per hidden layer
- `n_hidden_layers`: Number of hidden layers in the network
- `n_input_dims`: Dimensionality of the input
- `n_output_dims`: Dimensionality of the output
- `activation`: Activation function for hidden layers
- `output_activation`: Activation function for the output layer

The `select_network` function ([src/network.cu:48-74]()) handles the automatic selection of the appropriate network implementation based on:
- The requested network type
- The GPU architecture
- The precision requirements

Sources: [src/network.cu:48-147]()

## Data Flow

The following diagram illustrates the data flow through a neural network during forward and backward passes:

```mermaid
flowchart TD
    subgraph "Forward Pass"
        Input["Input Data"] -->|"GPUMatrix"| Network
        Network -->|"Layer 1"| Act1["Activation 1"]
        Act1 -->|"Layer 2"| Act2["Activation 2"]
        Act2 -->|"..."| ActN["Activation N"]
        ActN -->|"Output Layer"| Output["Output Data"]
    end
    
    subgraph "Backward Pass"
        GradOut["Output Gradients"] --> BackLayer["Backward Output Layer"]
        BackLayer --> BackActN["Backward Activation N"]
        BackActN --> BackAct2["Backward Activation 2"]
        BackAct2 --> BackAct1["Backward Activation 1"]
        BackAct1 --> GradIn["Input Gradients"]
        
        BackLayer -.->|"Update Weights"| WeightsN["Output Layer Weights"]
        BackActN -.->|"Update Weights"| WeightsNm1["Layer N Weights"]
        BackAct2 -.->|"Update Weights"| Weights2["Layer 2 Weights"]
        BackAct1 -.->|"Update Weights"| Weights1["Layer 1 Weights"]
    end
    
    Output --> GradOut
```

Neural networks in Tiny-CUDA-NN are fully-connected MLPs that operate on batches of data stored in GPU memory. The core computation is a series of matrix multiplications followed by element-wise activation functions. The library uses specialized CUDA kernels to optimize these operations for neural networks.

Sources: [include/tiny-cuda-nn/common_device.h:724-757]()

## Integration with Other Components

Neural networks integrate with other components in the Tiny-CUDA-NN ecosystem, particularly:

```mermaid
flowchart TD
    subgraph "System Integration"
        Network["Network"]
        NetworkWithEnc["NetworkWithInputEncoding"]
        Encoding["Input Encoding"]
        Trainer["Trainer"]
        Optimizer["Optimizer"]
        JSON["JSON Configuration"]
        
        Network --- NetworkWithEnc
        Encoding --- NetworkWithEnc
        Network --- Trainer
        Trainer --- Optimizer
        JSON --> Network
        JSON --> Encoding
        JSON --> Trainer
        JSON --> Optimizer
    end
```

1. **Input Encodings**: Networks can be combined with input encodings through the `NetworkWithInputEncoding` class, which transforms raw inputs before feeding them to the network. For details, see [Input Encodings](#4) and [NetworkWithInputEncoding](#3.3).

2. **Training System**: Networks implement the `DifferentiableObject` interface, allowing them to be used with the training system. This enables automatic computation of gradients for backpropagation. For more information, see [Training System](#5).

3. **JSON Configuration**: Networks can be configured via JSON, making them easy to integrate into configuration-driven applications.

Sources: [src/network.cu:39-47]()

## Summary

Tiny-CUDA-NN provides highly optimized neural network implementations that balance performance and flexibility:

- `FullyFusedMLP`: Maximum performance with fixed neuron counts and half precision
- `CutlassMLP`: Flexible architecture with broader compatibility

The library offers a comprehensive set of activation functions and integrates seamlessly with other Tiny-CUDA-NN components through a consistent interface and JSON-based configuration system.

---

# Page: FullyFusedMLP

# FullyFusedMLP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/networks/cutlass_mlp.h](include/tiny-cuda-nn/networks/cutlass_mlp.h)
- [include/tiny-cuda-nn/networks/fully_fused_mlp.h](include/tiny-cuda-nn/networks/fully_fused_mlp.h)
- [src/cutlass_mlp.cu](src/cutlass_mlp.cu)
- [src/fully_fused_mlp.cu](src/fully_fused_mlp.cu)

</details>



The FullyFusedMLP is a high-performance implementation of a multi-layer perceptron (MLP) neural network designed for maximum efficiency on NVIDIA GPUs. It leverages Tensor Core operations through CUDA WMMA (Warp Matrix Multiply-Accumulate) API to achieve optimal throughput for both training and inference. This implementation prioritizes speed through kernel fusion and shared memory optimization at the cost of flexibility.

For a more flexible but potentially slower implementation, see [CutlassMLP](#3.2).

## 1. Overview

The FullyFusedMLP is a templated class that provides a fully fused implementation of a multi-layer perceptron with a fixed network width. It uses a combination of techniques to achieve maximum performance:

- Fully fused kernels that process entire layers in a single kernel launch
- Shared memory optimization for data locality
- Tensor Core operations (WMMA) for matrix multiplications
- Half-precision (FP16) operations for maximum throughput

The implementation is specifically optimized for networks where all hidden layers have the same width, which is specified as a template parameter.

```mermaid
classDiagram
    class Network {
        <<abstract>>
        +forward()
        +backward()
        +inference()
        +n_params()
    }
    
    class FullyFusedMLP~T,WIDTH~ {
        -m_input_width: uint32_t
        -m_network_width: uint32_t
        -m_output_width: uint32_t
        -m_n_hidden_layers: uint32_t
        -m_activation: Activation
        -m_output_activation: Activation
        -m_weight_matrices: vector~GPUMatrix~
        +inference_mixed_precision_impl()
        +forward_impl()
        +backward_impl()
        +set_params_impl()
        +initialize_params()
    }
    
    class ForwardContext {
        -hidden: vector~GPUMatrix~
        -alloc: GPUMemoryArena::Allocation
    }
    
    Network <|-- FullyFusedMLP
    FullyFusedMLP --> ForwardContext
```

Sources: [include/tiny-cuda-nn/networks/fully_fused_mlp.h:42-171](). [src/fully_fused_mlp.cu:636-853]()

## 2. Architecture

The FullyFusedMLP implements a standard multi-layer perceptron architecture with several optimization constraints:

1. The network width must be fixed for all hidden layers and be a multiple of 16 (required for Tensor Core operations)
2. Only half-precision (FP16) is supported for maximum performance
3. The implementation requires at least one hidden layer

```mermaid
flowchart LR
    subgraph "FullyFusedMLP Architecture"
        direction LR
        Input["Input Layer\n(Variable Width)"] --> 
        Hidden1["Hidden Layer 1\n(Fixed WIDTH)"] --> 
        HiddenN["Hidden Layers\n(Same WIDTH)"] --> 
        Output["Output Layer\n(Variable Width)"]
        
        Weights1["Weight Matrix 1\n(WIDTH × input_width)"] --> Hidden1
        WeightsN["Weight Matrices\n(WIDTH × WIDTH)"] --> HiddenN
        WeightsOut["Output Weights\n(output_width × WIDTH)"] --> Output
    end
```

Sources: [src/fully_fused_mlp.cu:636-649](). [include/tiny-cuda-nn/networks/fully_fused_mlp.h:43-145]()

### 2.1 Memory Layout

The FullyFusedMLP organizes its weights and gradients as a collection of matrices stored contiguously in memory:

```mermaid
flowchart TD
    subgraph "Weight Memory Layout"
        direction TB
        Params["GPU Memory Block"] -->
        InputWeights["Input Weights\n(WIDTH × input_width)"] --> 
        HiddenWeights["Hidden Weights\n(WIDTH × WIDTH) × n_hidden_matmuls"] -->
        OutputWeights["Output Weights\n(output_width × WIDTH)"]
    end
```

Sources: [src/fully_fused_mlp.cu:853-862](). [src/fully_fused_mlp.cu:659-672]()

## 3. Implementation Details

### 3.1 Forward Pass

The forward pass is implemented as a fully fused CUDA kernel that processes the entire network in a single kernel launch. It uses Tensor Core operations to accelerate matrix multiplications and shared memory for efficient data reuse.

```mermaid
flowchart TD
    subgraph "Forward Pass Execution"
        direction TB
        Input["Input Data"] --> Kernel["kernel_mlp_fused"] --> Output["Output Data"]
        
        subgraph "Within Kernel"
            direction TB
            LoadInput["Load Input to Shared Memory"] --> 
            ProcessLayers["Process Hidden Layers\n(threadblock_layer)"] -->
            LastLayer["Process Output Layer\n(threadblock_last_layer_forward)"]
        end
        
        Kernel --- Within
    end
```

The forward pass kernel handles several cases:
- Dynamic input width (different from hidden layer width)
- Different input and output layouts
- Storage of intermediate activations for training

The core computational unit is `threadblock_layer`, which processes one layer using WMMA Tensor Core operations.

Sources: [src/fully_fused_mlp.cu:499-557](). [src/fully_fused_mlp.cu:47-129](). [src/fully_fused_mlp.cu:714-730]()

### 3.2 Backward Pass

The backward pass computes gradients for both the network parameters and inputs. Like the forward pass, it's implemented as a fused kernel that maximizes parallelism using Tensor Cores.

```mermaid
flowchart TD
    subgraph "Backward Pass Execution"
        direction TB
        dLdOutput["dL/dOutput"] --> Kernel["kernel_mlp_fused_backward"] 
        ForwardActivations["Forward Activations"] --> Kernel
        Kernel --> dLdInput["dL/dInput"]
        Kernel --> dLdWeights["dL/dWeights"]
        
        subgraph "Within Kernel"
            direction TB
            BackpropOutput["Backpropagate Output Layer"] --> 
            BackpropHidden["Backpropagate Hidden Layers\n(threadblock_layer, backward=true)"] -->
            BackpropInput["Compute Input Gradients"]
        end
        
        Kernel --- Within
    end
```

The backward pass:
1. Computes the gradient transfer through the output activation
2. Backpropagates through the last layer
3. Uses the `threadblock_layer` with `BACKWARD=true` to backpropagate through hidden layers
4. Optionally computes input gradients

Sources: [src/fully_fused_mlp.cu:150-259](). [src/fully_fused_mlp.cu:736-836]()

### 3.3 Tensor Core Optimization

The implementation heavily utilizes NVIDIA's Tensor Core operations through the WMMA API:

```mermaid
flowchart LR
    subgraph "Tensor Core Operation Flow"
        direction LR
        LoadA["wmma::load_matrix_sync\n(Activations)"] --> 
        LoadB["wmma::load_matrix_sync\n(Weights)"] --> 
        MMA["wmma::mma_sync\n(Matrix Multiply-Add)"] -->
        Activation["warp_activation\n(Apply Activation)"] -->
        Store["wmma::store_matrix_sync\n(Output to Shared Memory)"]
    end
```

Key optimization techniques:
1. **Matrix Skewing**: Adds padding to matrices to avoid shared memory bank conflicts
2. **Shared Memory**: Uses shared memory for intermediate results and weight matrices
3. **Warp-Level Parallelism**: Distributes computation across warps for maximum utilization
4. **Tensor Core Scheduling**: Careful scheduling of matrix multiplication operations

Sources: [src/fully_fused_mlp.cu:56-112](). [src/fully_fused_mlp.cu:434-476]()

## 4. Performance Considerations

### 4.1 Memory Management

The FullyFusedMLP is carefully designed to optimize memory access patterns:

1. Weight matrices are stored contiguously in memory
2. Forward activations are allocated in contiguous blocks using `GPUMatrixBase::allocate_shared_memory`
3. Shared memory is used to cache data for tensor core operations

```mermaid
flowchart TD
    subgraph "Memory Hierarchy"
        direction TB
        GlobalMem["Global Memory\n(Weights, Inputs, Outputs)"] -->
        SharedMem["Shared Memory\n(Intermediate Activations, Current Layer Weights)"] -->
        Registers["Registers\n(Matrix Fragments for WMMA)"] -->
        TensorCores["Tensor Cores\n(Matrix Multiplication)"]
    end
```

Sources: [src/fully_fused_mlp.cu:839-852](). [src/fully_fused_mlp.cu:515-516]()

### 4.2 Batch Size Requirements

The implementation requires the batch size to meet specific alignment requirements:

- For networks with WIDTH ≥ 256, batch size must be a multiple of 32
- For networks with WIDTH < 256, batch size must be a multiple of 128

This is due to the thread block organization and shared memory usage in the CUDA kernels.

Sources: [src/fully_fused_mlp.cu:290-302](). [src/fully_fused_mlp.cu:598-602]()

## 5. Limitations and Requirements

The FullyFusedMLP implementation has several important limitations and requirements:

| Limitation | Requirement | Reason |
|------------|-------------|--------|
| Precision | FP16 only | Optimized for Tensor Cores |
| Network Width | Multiple of 16 | WMMA operation size (16×16×16) |
| Batch Size | Multiple of 32 or 128 | Thread block organization |
| Shared Memory | Sufficient for WIDTH | Stores intermediate activations |
| Minimum Layers | At least 1 hidden layer | Architecture assumption |
| GPU Compatibility | Tensor Core support | Uses WMMA operations |

If the GPU doesn't have enough shared memory, the implementation will throw an error suggesting to use CutlassMLP instead.

Sources: [src/fully_fused_mlp.cu:41-45](). [src/fully_fused_mlp.cu:583-602](). [src/fully_fused_mlp.cu:650-652]()

## 6. Comparison with CutlassMLP

The FullyFusedMLP is one of two MLP implementations in Tiny-CUDA-NN. Here's how it compares to CutlassMLP:

| Feature | FullyFusedMLP | CutlassMLP |
|---------|---------------|------------|
| Performance | Higher (when compatible) | Lower but more flexible |
| Precision | FP16 only | Supports multiple precisions |
| Network Width | Fixed (template parameter) | Variable |
| Shared Memory | Higher requirements | Lower requirements |
| GPU Compatibility | Requires Tensor Cores | Broader compatibility |
| Kernel Fusion | Full fusion of layers | Less aggressive fusion |
| Activation Support | Limited set | Supports more activations |
| Zero Hidden Layers | Not supported | Supported |

The primary advantage of FullyFusedMLP is performance, while CutlassMLP offers better compatibility and flexibility.

Sources: [src/fully_fused_mlp.cu:41-45](). [include/tiny-cuda-nn/networks/fully_fused_mlp.h:137-145](). [include/tiny-cuda-nn/networks/cutlass_mlp.h:46-156]()

## 7. Usage

The FullyFusedMLP is instantiated with specific network widths:

```cpp
// Available instantiations
template class FullyFusedMLP<network_precision_t, 128>;
template class FullyFusedMLP<network_precision_t, 64>;
template class FullyFusedMLP<network_precision_t, 32>;
template class FullyFusedMLP<network_precision_t, 16>;
```

When creating an instance, you specify:
1. Input width
2. Output width
3. Number of hidden layers
4. Activation function
5. Output activation function

The template parameter WIDTH determines the width of all hidden layers.

Sources: [src/fully_fused_mlp.cu:893-896](). [src/fully_fused_mlp.cu:636-649]()

---

# Page: CutlassMLP

# CutlassMLP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/cutlass_matmul.h](include/tiny-cuda-nn/cutlass_matmul.h)
- [include/tiny-cuda-nn/networks/cutlass_mlp.h](include/tiny-cuda-nn/networks/cutlass_mlp.h)
- [include/tiny-cuda-nn/networks/fully_fused_mlp.h](include/tiny-cuda-nn/networks/fully_fused_mlp.h)
- [src/cutlass_mlp.cu](src/cutlass_mlp.cu)
- [src/fully_fused_mlp.cu](src/fully_fused_mlp.cu)

</details>



## Purpose and Scope

The CutlassMLP class provides a CUDA/CUTLASS-based implementation of a multi-layer perceptron (MLP) that balances performance with flexibility and compatibility. It serves as a robust alternative to the [FullyFusedMLP](#3.1) implementation, trading some performance for broader hardware compatibility and support for more activation types. This document explains the architecture, implementation details, and usage of the CutlassMLP module.

Sources: [include/tiny-cuda-nn/networks/cutlass_mlp.h:24-29](), [src/cutlass_mlp.cu:24-29]()

## Overview

CutlassMLP implements a fully-connected neural network using NVIDIA's CUTLASS library (CUDA Templates for Linear Algebra Subroutines) for high-performance matrix multiplications. Unlike FullyFusedMLP which uses specialized CUDA kernels with shared memory optimizations, CutlassMLP relies on optimized GEMM (General Matrix Multiplication) operations to achieve efficient computation while maintaining compatibility across a wider range of GPU architectures.

The implementation supports:
- Forward and backward passes for training
- Mixed-precision inference
- Various activation functions including those not supported by FullyFusedMLP (like Sine)
- Flexible network configurations with arbitrary widths

```mermaid
flowchart TD
    subgraph "CutlassMLP Architecture"
        input["Input Layer"]
        hidden["Hidden Layers"]
        output["Output Layer"]
        
        input --> hidden
        hidden --> output
        
        weights["Weight Matrices"] -.-> input
        weights -.-> hidden
        weights -.-> output
        
        cutlass["CUTLASS Matrix Multiply"] -.-> input
        cutlass -.-> hidden
        cutlass -.-> output
        
        activations["Activation Functions"] -.-> hidden
        activations -.-> output
    end
```

Sources: [include/tiny-cuda-nn/networks/cutlass_mlp.h:44-156](), [src/cutlass_mlp.cu:39-89]()

## Class Structure and Components

CutlassMLP is implemented as a templated class that inherits from the base `Network<T>` class, where `T` is the precision type (typically `__half` for half-precision or `float` for single-precision).

```mermaid
classDiagram
    class Network {
        <<abstract>>
        +forward()
        +backward()
        +inference()
        +n_params()
    }
    
    class CutlassMLP {
        -m_weight_matrices: vector~GPUMatrix~
        -m_weight_matrices_inference: vector~GPUMatrix~
        -m_gradient_matrices: vector~GPUMatrix~
        -m_network_width: uint32_t
        -m_n_hidden_layers: uint32_t
        -m_activation: Activation
        -m_output_activation: Activation
        -m_can_fuse_activation: bool
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
        +set_params_impl()
        +initialize_params()
    }
    
    class ForwardContext {
        +hidden: vector~GPUMatrix~
    }
    
    Network <|-- CutlassMLP
    CutlassMLP *-- ForwardContext
```

Sources: [include/tiny-cuda-nn/networks/cutlass_mlp.h:44-160]()

### Key Properties

| Property | Description |
|----------|-------------|
| `m_input_width` | Width of the input layer |
| `m_network_width` | Width of the hidden layers |
| `m_output_width` | Width of the output layer |
| `m_padded_output_width` | Padded output width aligned to REQUIRED_ALIGNMENT() |
| `m_n_hidden_layers` | Number of hidden layers in the network |
| `m_n_hidden_matmuls` | Number of matrix multiplications between hidden layers |
| `m_activation` | Activation function used for hidden layers |
| `m_output_activation` | Activation function used for the output layer |
| `m_can_fuse_activation` | Whether activation can be fused with matrix multiplication |

Sources: [include/tiny-cuda-nn/networks/cutlass_mlp.h:164-174](), [src/cutlass_mlp.cu:46-53]()

### Weight and Gradient Matrices

CutlassMLP maintains three sets of matrices:

1. `m_weight_matrices`: Weight matrices used during training
2. `m_weight_matrices_inference`: Weight matrices used during inference (typically quantized or optimized)
3. `m_gradient_matrices`: Matrices to store gradients during backpropagation

These matrices are arranged as:
- First matrix: Input layer weights (connecting input to first hidden layer)
- Middle matrices: Hidden layer weights (connecting hidden layers)
- Last matrix: Output layer weights (connecting last hidden layer to output)

Sources: [include/tiny-cuda-nn/networks/cutlass_mlp.h:177-184](), [src/cutlass_mlp.cu:63-88]()

## Forward Pass Implementation

The forward pass computes the network's output for a given input, while optionally storing intermediate activations for the backward pass. The implementation consists of the following steps:

```mermaid
flowchart LR
    subgraph "Forward Pass"
        direction LR
        input["Input"] --> fc1["Input Layer Matmul"]
        fc1 --> act1["Activation"]
        act1 --> hidden["Hidden Layers..."]
        hidden --> fcN["Output Layer Matmul"]
        fcN --> actN["Output Activation"]
        actN --> output["Output"]
    end
```

For hidden layers, the CutlassMLP uses the `compute_layer` function, which:
1. Performs matrix multiplication using CUTLASS (`fc_multiply`)
2. Applies activation function, either fused with the matrix multiplication or separately

The forward pass creates a `ForwardContext` that stores the intermediate activations, which are later used in the backward pass for gradient computation.

Sources: [src/cutlass_mlp.cu:91-207]()

## Backward Pass Implementation

The backward pass computes gradients with respect to the network parameters and optionally with respect to the input. This implementation:

1. Computes the gradient of the loss with respect to the output activations
2. Propagates the gradients backward through the network
3. Computes gradients for all weight matrices
4. Optionally computes gradients with respect to the input

```mermaid
flowchart RL
    subgraph "Backward Pass"
        direction RL
        dL_doutput["dL/dOutput"] --> backActN["Output Activation Backprop"]
        backActN --> backFcN["Output Layer Backprop"]
        backFcN --> backHidden["Hidden Layers Backprop..."]
        backHidden --> backFc1["Input Layer Backprop"]
        backFc1 --> dL_dinput["dL/dInput (optional)"]
        
        backFcN --> |"weight gradients"| dL_dW_out["dL/dW_output"]
        backHidden --> |"weight gradients"| dL_dW_hidden["dL/dW_hidden"]
        backFc1 --> |"weight gradients"| dL_dW_in["dL/dW_input"]
    end
```

Key optimizations in the backward pass:
- Uses `SyncedMultiStream` to parallelize gradient computations
- Uses `split_k_factor` to optimize large batch processing
- Conditionally computes input gradients only when needed

Sources: [src/cutlass_mlp.cu:210-314]()

## CUTLASS Integration

CutlassMLP leverages CUTLASS for efficient matrix multiplication operations. The integration is primarily through these functions:

1. `fc_multiply`: General matrix multiplication with optional activation
2. `fc_multiply_split_k`: Matrix multiplication with split-K algorithm for better performance with large matrices

The CUTLASS configuration adapts to the GPU architecture and precision type using template specialization. The library selects optimal configurations based on:
- Data type (float or half precision)
- GPU compute capability
- Matrix dimensions

```mermaid
flowchart TD
    subgraph "CUTLASS Matrix Multiply Pipeline"
        input1["Matrix A"] --> gemm["CUTLASS GEMM"]
        input2["Matrix B"] --> gemm
        gemm --> epilogue["Activation Epilogue"]
        epilogue --> output["Output Matrix"]
    end
```

Sources: [include/tiny-cuda-nn/cutlass_matmul.h:315-407](), [src/cutlass_mlp.cu:91-116]()

## Custom Epilogue Operations

CutlassMLP uses custom CUTLASS epilogue operations to handle activation functions efficiently:

1. `ActivationEpilogue`: Applies activation function after matrix multiplication
2. `ActivationTransferEpilogue`: Used in the backward pass to compute activation derivatives

These custom epilogues allow for:
- Fusing activation with matrix multiplication when possible
- Supporting various activation functions
- Optional accumulation with existing matrices

Sources: [include/tiny-cuda-nn/cutlass_matmul.h:119-263]()

## Comparison with FullyFusedMLP

CutlassMLP and FullyFusedMLP represent different trade-offs in the tiny-cuda-nn library:

| Feature | CutlassMLP | FullyFusedMLP |
|---------|------------|---------------|
| Performance | Good | Better (on supported hardware) |
| GPU Compatibility | Broader | More restricted (requires shared memory) |
| Activation Support | All types including Sine | Limited by fused kernels |
| Memory Usage | Standard | More efficient |
| Width Constraints | Flexible | Must be multiple of 16 |
| Implementation | CUTLASS GEMM | Custom CUDA kernels with tensor cores |

When to choose CutlassMLP:
- When running on GPUs with limited shared memory
- When using activation functions not supported by FullyFusedMLP
- When network width is not a multiple of 16
- For better backward compatibility across GPU architectures

Sources: [src/fully_fused_mlp.cu:41-44](), [include/tiny-cuda-nn/networks/cutlass_mlp.h:151-156]()

## Memory Management

CutlassMLP carefully manages GPU memory for efficient execution:

1. Weight matrices and gradients are stored as `GPUMatrix` objects
2. Intermediate activations are allocated as needed based on batch size
3. The forward pass allocates memory for `hidden` activations, which are reused in the backward pass

The number of intermediate activations depends on the activation function and network structure:
- With fusible activations: `m_n_hidden_layers` matrices
- With non-fusible activations (like Sine): `m_n_hidden_layers * 2` matrices

Sources: [src/cutlass_mlp.cu:318-327](), [include/tiny-cuda-nn/networks/cutlass_mlp.h:138-146]()

## Parameter Initialization

CutlassMLP supports specialized initialization strategies for different activation functions:

- For Sine activation: SIREN initialization (first layer and subsequent layers have different scale)
- For other activations: Xavier uniform initialization

The initialization process:
1. Creates full-precision matrices even for half-precision networks
2. Applies the appropriate initialization based on the activation type
3. The parameters are then converted to the network's precision type when set

Sources: [src/cutlass_mlp.cu:341-371]()

## Usage and Configuration

CutlassMLP is typically configured through JSON parameters:

```json
{
  "otype": "CutlassMLP",
  "activation": "ReLU",
  "output_activation": "None",
  "n_neurons": 128,
  "n_hidden_layers": 4
}
```

This configuration is then translated into:
- Activation functions: `m_activation` and `m_output_activation`
- Network structure: `m_network_width` and `m_n_hidden_layers`

The CutlassMLP can be used directly through the C++ API or via the PyTorch bindings, making it accessible for both standalone CUDA applications and PyTorch-based deep learning pipelines.

Sources: [include/tiny-cuda-nn/networks/cutlass_mlp.h:148-156]()

---

# Page: NetworkWithInputEncoding

# NetworkWithInputEncoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/network.h](include/tiny-cuda-nn/network.h)
- [include/tiny-cuda-nn/network_with_input_encoding.h](include/tiny-cuda-nn/network_with_input_encoding.h)

</details>



The `NetworkWithInputEncoding` class provides a way to combine input encoding techniques with neural networks in the Tiny-CUDA-NN library. This integration enables networks to operate on transformed inputs, which is particularly valuable for applications like neural radiance fields (NeRF), signed distance functions (SDF), and other tasks that benefit from input feature transformations.

For information about specific neural network implementations, see [FullyFusedMLP](#3.1) and [CutlassMLP](#3.2). For details on input encoding methods, see the [Input Encodings](#4) section.

## Overview

The `NetworkWithInputEncoding` template class wraps both an encoding module and a neural network, creating a composite differentiable object that applies the encoding before feeding data into the network.

```mermaid
graph TD
    subgraph "NetworkWithInputEncoding"
        Input["Input Data"] --> Encoding["Encoding Module"]
        Encoding --> EncodedInput["Encoded Features"]
        EncodedInput --> Network["Neural Network"]
        Network --> Output["Output"]
    end
```

Sources: [include/tiny-cuda-nn/network_with_input_encoding.h:41-190]()

## Architecture

The `NetworkWithInputEncoding` class inherits from `Network<float, T>` and composes an `Encoding<T>` with a `Network<T>`. This structure enables input data transformation (encoding) before neural network processing while presenting a unified interface to the rest of the system.

```mermaid
classDiagram
    class DifferentiableObject {
        <<abstract>>
        +forward()
        +backward()
        +inference()
        +n_params()
    }
    
    class Network {
        <<abstract>>
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
        +width()
        +num_forward_activations()
        +forward_activations()
    }
    
    class Encoding {
        <<abstract>>
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
        +n_params()
    }
    
    class NetworkWithInputEncoding {
        -m_encoding: Encoding~T~
        -m_network: Network~T~
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
        +width()
        +num_forward_activations()
        +forward_activations()
        +n_params()
        +encoding()
    }
    
    DifferentiableObject <|-- Network
    DifferentiableObject <|-- Encoding
    Network <|-- NetworkWithInputEncoding
    NetworkWithInputEncoding o-- Encoding : contains
    NetworkWithInputEncoding o-- Network : contains
```

Sources: [include/tiny-cuda-nn/network_with_input_encoding.h:41-43](), [include/tiny-cuda-nn/network.h:40-57]()

## Constructors

The class provides three constructors for different initialization scenarios:

1. **Direct composition**: Initialize with pre-created encoding and network objects
2. **Network creation**: Initialize with a pre-created encoding and parameters to create a network
3. **Full creation**: Initialize with parameters to create both the encoding and network

```mermaid
graph TD
    subgraph "Constructor Options"
        Constructor1["Constructor 1
        Direct Composition"] --> Components["Pre-created
        Encoding and Network"]
        
        Constructor2["Constructor 2
        Network Creation"] --> PreEncoding["Pre-created
        Encoding"]
        Constructor2 --> NetworkParams["Network JSON Config
        + Output Dimensions"]
        
        Constructor3["Constructor 3
        Full Creation"] --> EncodingParams["Encoding JSON Config
        + Dims to Encode"]
        Constructor3 --> NetworkParams
    end
```

Sources: [include/tiny-cuda-nn/network_with_input_encoding.h:44-56]()

## Data Flow

The following diagram illustrates the data flow through `NetworkWithInputEncoding` during forward and backward passes:

```mermaid
sequenceDiagram
    participant Client
    participant NetworkWithInputEncoding
    participant Encoding
    participant Network
    
    Note over Client,NetworkWithInputEncoding: Forward Pass
    Client->>NetworkWithInputEncoding: forward(input)
    NetworkWithInputEncoding->>NetworkWithInputEncoding: Create ForwardContext
    NetworkWithInputEncoding->>Encoding: forward(input)
    Encoding-->>NetworkWithInputEncoding: encoded_input, encoding_ctx
    NetworkWithInputEncoding->>Network: forward(encoded_input)
    Network-->>NetworkWithInputEncoding: output, network_ctx
    NetworkWithInputEncoding-->>Client: forward_ctx
    
    Note over Client,NetworkWithInputEncoding: Backward Pass
    Client->>NetworkWithInputEncoding: backward(ctx, input, output, dL_doutput)
    NetworkWithInputEncoding->>Network: backward(network_ctx, encoded_input, output, dL_doutput)
    Network-->>NetworkWithInputEncoding: dL_dnetwork_input
    NetworkWithInputEncoding->>Encoding: backward(encoding_ctx, input, encoded_input, dL_dnetwork_input)
    Encoding-->>NetworkWithInputEncoding: dL_dinput
    NetworkWithInputEncoding-->>Client: dL_dinput
```

Sources: [include/tiny-cuda-nn/network_with_input_encoding.h:70-113]()

## Forward Pass Implementation

During the forward pass, `NetworkWithInputEncoding` performs these key steps:

1. Creates a temporary buffer for the encoded input
2. Invokes the encoding's forward method to transform inputs
3. Passes the encoded inputs to the network's forward method
4. Returns a composite context containing both the encoding and network contexts

```
forward_impl(input):
    1. Allocate network_input buffer
    2. encoding_ctx = encoding.forward(input, network_input)
    3. network_ctx = network.forward(network_input, output)
    4. Return composite context
```

Sources: [include/tiny-cuda-nn/network_with_input_encoding.h:70-81]()

## Backward Pass Implementation

The backward pass propagates gradients in reverse order:

1. Propagates gradients through the network first
2. Then propagates gradients through the encoding
3. Properly handles parameter gradients through both components

```
backward_impl(ctx, input, output, dL_doutput, dL_dinput):
    1. Allocate dL_dnetwork_input buffer (if needed)
    2. Extract ForwardContext from ctx
    3. network.backward(network_ctx, network_input, output, dL_doutput, dL_dnetwork_input)
    4. If encoding has parameters or dL_dinput is needed:
       encoding.backward(encoding_ctx, input, network_input, dL_dnetwork_input, dL_dinput)
```

Sources: [include/tiny-cuda-nn/network_with_input_encoding.h:83-113]()

## Parameter Management

`NetworkWithInputEncoding` manages two sets of parameters: network parameters and encoding parameters. The class handles:

1. Setting parameters (including inference parameters and gradients)
2. Initializing parameters
3. Counting total number of parameters

Parameter data is organized sequentially with network parameters first, followed by encoding parameters.

```mermaid
graph TD
    subgraph "Parameter Memory Layout"
        direction LR
        Network["Network Parameters"] --- Encoding["Encoding Parameters"]
    end
```

Sources: [include/tiny-cuda-nn/network_with_input_encoding.h:115-134]()

## Mixed-Precision Inference

The class supports mixed-precision inference through the `inference_mixed_precision_impl` method, which:

1. Creates a temporary buffer for encoded inputs
2. Calls the encoding's mixed-precision inference method
3. Forwards the encoded inputs to the network's mixed-precision inference method

Sources: [include/tiny-cuda-nn/network_with_input_encoding.h:60-64]()

## Key Methods

| Method | Purpose |
|--------|---------|
| `forward_impl` | Implements the forward pass through encoding and network |
| `backward_impl` | Implements the backward pass for gradient propagation |
| `inference_mixed_precision_impl` | Performs inference with potentially different precision |
| `set_params_impl` | Sets the parameters for both network and encoding |
| `initialize_params` | Initializes parameters for both components |
| `n_params` | Returns the total number of parameters |
| `encoding()` | Returns the underlying encoding object |
| `width` | Returns the width of a given layer |
| `num_forward_activations` | Returns the number of activations in the forward pass |
| `forward_activations` | Returns activations from a specific layer |

Sources: [include/tiny-cuda-nn/network_with_input_encoding.h:60-179]()

## ForwardContext Inner Structure

The class uses a private `ForwardContext` structure to maintain state during forward and backward passes:

```mermaid
classDiagram
    class Context {
        <<abstract>>
    }
    
    class ForwardContext {
        +network_input: GPUMatrixDynamic~T~
        +encoding_ctx: unique_ptr~Context~
        +network_ctx: unique_ptr~Context~
    }
    
    Context <|-- ForwardContext
```

Sources: [include/tiny-cuda-nn/network_with_input_encoding.h:185-189]()

## Usage Example

To use `NetworkWithInputEncoding`, you need to:

1. Create or configure an encoding
2. Create or configure a network
3. Combine them using one of the constructors

The following is a conceptual representation of how to instantiate a `NetworkWithInputEncoding`:

```cpp
// Create via full parameters
auto network_with_encoding = std::make_shared<NetworkWithInputEncoding<float>>(
    n_dims_to_encode,       // Number of dimensions to encode
    n_output_dims,          // Network output dimensions
    encoding_config,        // JSON configuration for encoding
    network_config          // JSON configuration for network
);

// Or create with pre-existing components
auto encoding = create_encoding<float>(n_dims_to_encode, encoding_config);
auto network = create_network<float>(network_config);
auto network_with_encoding = std::make_shared<NetworkWithInputEncoding<float>>(
    encoding,
    network
);
```

Sources: [include/tiny-cuda-nn/network_with_input_encoding.h:44-56]()

## JSON Configuration

`NetworkWithInputEncoding` supports JSON-based configuration through its `hyperparams` method, which returns a structured representation of both the encoding and network configurations:

```json
{
    "otype": "NetworkWithInputEncoding",
    "encoding": { /* encoding configuration */ },
    "network": { /* network configuration */ }
}
```

Sources: [include/tiny-cuda-nn/network_with_input_encoding.h:173-179]()

---

# Page: Input Encodings

# Input Encodings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/encoding.h](include/tiny-cuda-nn/encoding.h)
- [include/tiny-cuda-nn/encodings/composite.h](include/tiny-cuda-nn/encodings/composite.h)
- [include/tiny-cuda-nn/encodings/empty.h](include/tiny-cuda-nn/encodings/empty.h)
- [src/encoding.cu](src/encoding.cu)

</details>



## Purpose and Scope

Input encodings in Tiny-CUDA-NN transform raw input data (such as spatial coordinates) into higher-dimensional representations that neural networks can process more effectively. This page documents the encoding system architecture, available encoding types, and how they integrate with networks. For information on how to combine encodings with neural networks, see [NetworkWithInputEncoding](#3.3).

Sources: [include/tiny-cuda-nn/encoding.h:25-28]()

## Core Architecture

All encodings inherit from the base `Encoding<T>` class, which itself inherits from `DifferentiableObject<float, T, T>`. This inheritance structure ensures encodings support forward and backward passes, making them compatible with automatic differentiation during training.

```mermaid
classDiagram
    class DifferentiableObject {
        <<abstract>>
        +forward()
        +backward()
        +inference()
        +n_params()
    }
    
    class Encoding {
        <<abstract>>
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
        +set_padded_output_width()
        +required_output_alignment()
        +preferred_output_layout()
        +n_nested()
        +nested()
    }
    
    class GridEncoding {
        +forward_impl()
        +backward_impl()
        -m_hashmap
        -m_n_levels
    }
    
    class FrequencyEncoding {
        +forward_impl()
        +backward_impl()
        -m_n_frequencies
    }
    
    class SphericalHarmonicsEncoding {
        +forward_impl()
        +backward_impl()
        -m_degree
    }
    
    class OneBlobEncoding {
        +forward_impl()
        +backward_impl()
        -m_n_bins
    }
    
    class CompositeEncoding {
        +forward_impl()
        +backward_impl()
        -m_nested
        -m_reduction_type
    }
    
    class IdentityEncoding {
        +forward_impl()
        +backward_impl()
        -m_scale
        -m_offset
    }
    
    class TriangleWaveEncoding {
        +forward_impl()
        +backward_impl()
        -m_n_frequencies
    }
    
    class EmptyEncoding {
        +forward_impl()
        +backward_impl()
        -m_n_to_pad
    }
    
    DifferentiableObject <|-- Encoding
    Encoding <|-- GridEncoding
    Encoding <|-- FrequencyEncoding
    Encoding <|-- SphericalHarmonicsEncoding
    Encoding <|-- OneBlobEncoding
    Encoding <|-- CompositeEncoding
    Encoding <|-- IdentityEncoding
    Encoding <|-- TriangleWaveEncoding
    Encoding <|-- EmptyEncoding
```

Sources: [include/tiny-cuda-nn/encoding.h:39-73](), [src/encoding.cu:54-115]()

### Encoding Interface

The base `Encoding<T>` class defines several key methods that all implementations must provide:

| Method | Purpose |
|--------|---------|
| `forward_impl` | Transforms input data into encoded representation |
| `backward_impl` | Computes gradients during backpropagation |
| `input_width` | Returns the number of input dimensions |
| `output_width` | Returns the number of output dimensions |
| `set_padded_output_width` | Sets the padded output width for memory alignment |
| `required_output_alignment` | Returns the required alignment for outputs |
| `preferred_output_layout` | Returns the preferred memory layout (AoS or SoA) |

Sources: [include/tiny-cuda-nn/encoding.h:39-73]()

### Data Flow Through Encodings

```mermaid
flowchart LR
    subgraph "Input Data Flow"
        Input["Raw Input\n(e.g., coordinates)"] --> Encoding["Encoding Transform"]
        Encoding --> EncodedFeatures["Encoded Features"]
        EncodedFeatures --> Network["Neural Network"]
    end
    
    subgraph "Gradient Flow"
        dL_doutput["dL/dOutput"] --> Backward["Encoding Backward Pass"]
        Backward --> dL_dinput["dL/dInput"]
    end
    
    Network --> dL_doutput
```

Sources: [include/tiny-cuda-nn/encoding.h:44-51]()

## Available Encodings

Tiny-CUDA-NN provides several built-in encodings, each with different characteristics and applications:

| Encoding | Description | Primary Use Cases |
|----------|-------------|-------------------|
| Grid (HashGrid) | Multi-resolution hash/tiled/dense grid | Spatial locations, high-frequency details |
| Frequency | Sinusoidal functions at different frequencies | Continuous signals, positional encoding |
| Spherical Harmonics | Specialized functions for spherical coordinates | Directional data (normals, view directions) |
| OneBlob | One-hot-like encoding of scalar values | Categorical or discretized inputs |
| Composite | Combines multiple different encodings | Complex input types requiring multiple encoding strategies |
| Identity | Passes input through (optional scaling) | Baseline or when raw input is sufficient |
| TriangleWave | Triangle waves at different frequencies | Alternative to sinusoidal encoding |
| Empty | Swallows inputs without producing outputs | Placeholder or when inputs should be ignored |

Sources: [src/encoding.cu:54-115]()

### Encoding Factory System

The library uses a factory pattern to instantiate encodings based on JSON configuration:

```mermaid
flowchart TD
    JSON["JSON Configuration"] --> Factory["Encoding Factory System"]
    Factory --> EncodingType["Determine Encoding Type ('otype')"]
    
    EncodingType --> |"'Composite'"| CreateComposite["Create CompositeEncoding"]
    EncodingType --> |"'Frequency'"| CreateFrequency["Create FrequencyEncoding"]
    EncodingType --> |"'HashGrid'"| CreateGrid["Create GridEncoding"]
    EncodingType --> |"'Identity'"| CreateIdentity["Create IdentityEncoding"]
    EncodingType --> |"'OneBlob'"| CreateOneBlob["Create OneBlobEncoding"]
    EncodingType --> |"'SphericalHarmonics'"| CreateSH["Create SphericalHarmonicsEncoding"]
    EncodingType --> |"'TriangleWave'"| CreateTriangle["Create TriangleWaveEncoding"]
    EncodingType --> |"'Empty'"| CreateEmpty["Create EmptyEncoding"]
    
    CreateComposite --> Result["Encoding<T>*"]
    CreateFrequency --> Result
    CreateGrid --> Result
    CreateIdentity --> Result
    CreateOneBlob --> Result
    CreateSH --> Result
    CreateTriangle --> Result
    CreateEmpty --> Result
```

Sources: [src/encoding.cu:43-159]()

## Composite Encoding

The `CompositeEncoding` deserves special mention as it allows combining multiple encodings to handle complex input structures. It can operate in two reduction modes:

1. **Concatenation** (default): Outputs from different encodings are concatenated
2. **Sum**: Outputs from different encodings are summed element-wise
3. **Product**: Outputs from different encodings are multiplied element-wise

```mermaid
flowchart TD
    Input["Input Vector"] --> Split["Split Input Dimensions"]
    
    Split --> Enc1["Encoding 1"]
    Split --> Enc2["Encoding 2"]
    Split --> Enc3["Encoding 3"]
    
    Enc1 --> Out1["Encoded Output 1"]
    Enc2 --> Out2["Encoded Output 2"]
    Enc3 --> Out3["Encoded Output 3"]
    
    subgraph "Reduction Modes"
        Out1 --> |"Concatenation"| Concat["[Out1, Out2, Out3]"]
        Out2 --> |"Concatenation"| Concat
        Out3 --> |"Concatenation"| Concat
        
        Out1 --> |"Sum"| Sum["Out1 + Out2 + Out3"]
        Out2 --> |"Sum"| Sum
        Out3 --> |"Sum"| Sum
        
        Out1 --> |"Product"| Prod["Out1 * Out2 * Out3"]
        Out2 --> |"Product"| Prod
        Out3 --> |"Product"| Prod
    end
    
    Concat --> FinalOutput["Final Encoded Output"]
    Sum --> FinalOutput
    Prod --> FinalOutput
```

Sources: [include/tiny-cuda-nn/encodings/composite.h:25-29](), [include/tiny-cuda-nn/encodings/composite.h:136-459]()

### Nested Encodings in Composite

The `CompositeEncoding` constructs and manages multiple nested encodings:

```mermaid
classDiagram
    class CompositeEncoding {
        -m_nested: vector<shared_ptr<Encoding<T>>>
        -m_dims_to_encode_begin: vector<uint32_t>
        -m_n_dims_to_encode: uint32_t
        -m_reduction_type: ReductionType
        +forward_impl()
        +backward_impl()
        +padded_output_width()
        +n_nested()
        +nested(idx)
    }
    
    class ForwardContext {
        +nested: vector<unique_ptr<Context>>
        +to_reduce: GPUMatrixDynamic<T>
    }
    
    CompositeEncoding --> ForwardContext: creates
    CompositeEncoding --> "0..*" Encoding: contains
```

Sources: [include/tiny-cuda-nn/encodings/composite.h:135-461]()

## JSON Configuration

Input encodings are typically configured using JSON. Here are examples for various encoding types:

### Basic Encodings

```json
{
  "otype": "Frequency",
  "n_frequencies": 12
}
```

```json
{
  "otype": "HashGrid",
  "n_levels": 16,
  "n_features_per_level": 2,
  "log2_hashmap_size": 19,
  "base_resolution": 16
}
```

```json
{
  "otype": "OneBlob",
  "n_bins": 16
}
```

### Composite Encoding Example

```json
{
  "otype": "Composite",
  "nested": [
    {
      "n_dims_to_encode": 3,
      "otype": "HashGrid",
      "n_levels": 8
    },
    {
      "n_dims_to_encode": 3,
      "otype": "Frequency",
      "n_frequencies": 4
    }
  ],
  "reduction": "Concatenation"
}
```

Sources: [src/encoding.cu:54-115](), [include/tiny-cuda-nn/encodings/composite.h:138-211]()

## Memory Management and Alignment

Encodings handle memory alignment for optimal GPU performance. The `set_alignment` method ensures that output widths are properly aligned:

```mermaid
flowchart TD
    Encoding["Encoding::set_alignment(alignment)"] --> Calculation["Calculate padded_width = next_multiple(output_width, lcm(alignment, required_alignment))"]
    Calculation --> SetPadded["set_padded_output_width(padded_width)"]
```

Different encodings may prefer different memory layouts (AoS or SoA) based on their access patterns. The `preferred_output_layout()` method specifies this preference for each implementation.

Sources: [include/tiny-cuda-nn/encoding.h:70-72]()

## Integration with Neural Networks

Encodings are typically used with neural networks through the `NetworkWithInputEncoding` class, which combines an encoding with a network. This allows end-to-end training of both the encoding parameters (if trainable) and the network parameters.

```mermaid
flowchart LR
    Input["Input Data"] --> Encoder["Input Encoding"]
    Encoder --> EncodedFeatures["Encoded Features"]
    EncodedFeatures --> Network["Neural Network"]
    Network --> Output["Output"]
    
    subgraph "NetworkWithInputEncoding"
        Encoder
        EncodedFeatures
        Network
    end
```

For more details on this integration, see [NetworkWithInputEncoding](#3.3).

Sources: [include/tiny-cuda-nn/encoding.h:39-73]()

---

# Page: Grid Encoding

# Grid Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/common_device.h](include/tiny-cuda-nn/common_device.h)
- [include/tiny-cuda-nn/encodings/grid.h](include/tiny-cuda-nn/encodings/grid.h)
- [include/tiny-cuda-nn/object.h](include/tiny-cuda-nn/object.h)
- [src/network.cu](src/network.cu)

</details>



Grid Encoding is a feature transformation mechanism in Tiny-CUDA-NN that converts low-dimensional spatial inputs into higher-dimensional feature representations using a multi-resolution grid structure. This technique is particularly effective for representing spatial coordinates and is commonly used in applications like neural radiance fields (NeRF), signed distance functions (SDFs), and other spatial machine learning tasks.

For general information about other encoding types available in the library, see [Input Encodings](#4).

## 1. Overview

Grid Encoding represents each input point as a collection of features extracted from a hierarchical grid structure. The implementation supports different grid storage patterns (hash-based, dense, or tiled) and provides differentiable interpolation between grid vertices, making it suitable for gradient-based optimization.

The primary implementation is the `GridEncodingTemplated` class defined in [`include/tiny-cuda-nn/encodings/grid.h`](/include/tiny-cuda-nn/encodings/grid.h), which inherits from `GridEncoding`, which in turn inherits from the base `Encoding` class.

```mermaid
classDiagram
    class DifferentiableObject {
        <<abstract>>
        +forward()
        +backward()
        +inference()
        +n_params()
    }
    
    class Encoding {
        <<abstract>>
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
    }
    
    class GridEncoding {
        <<abstract>>
        +grid_offset_table()
        +level_params_offset()
        +level_n_params()
        +n_pos_dims()
        +n_features_per_level()
    }
    
    class GridEncodingTemplated {
        -m_n_features: uint32_t
        -m_n_levels: uint32_t
        -m_n_params: uint32_t
        -m_offset_table: GridOffsetTable
        -m_log2_hashmap_size: uint32_t
        -m_base_resolution: uint32_t
        -m_per_level_scale: float
        -m_interpolation_type: InterpolationType
        -m_grid_type: GridType
        +forward_impl()
        +backward_impl()
        +backward_backward_input_impl()
    }
    
    DifferentiableObject <|-- Encoding
    Encoding <|-- GridEncoding
    GridEncoding <|-- GridEncodingTemplated
```

Sources: [`include/tiny-cuda-nn/encodings/grid.h:652-1141`](/include/tiny-cuda-nn/encodings/grid.h:652-1141), [`include/tiny-cuda-nn/object.h:121-374`](/include/tiny-cuda-nn/object.h:121-374)

## 2. Multi-Resolution Grid Structure

The Grid Encoding uses a hierarchical structure of grids at different resolutions to provide a multi-scale representation of input coordinates. Each level of the hierarchy has:

1. A specific resolution determined by the base resolution and per-level scale
2. A fixed number of features per grid vertex
3. A specific storage pattern (hash table, dense array, or tiled structure)

```mermaid
graph TD
    subgraph "Grid Encoding Structure"
        Input["Input Coordinates"]
        Level1["Level 1: Base Resolution"]
        Level2["Level 2: Base × Scale"]
        Level3["Level 3: Base × Scale²"]
        LevelN["Level N: Base × Scale^(n-1)"]
        Features["Concatenated Features"]
        
        Input --> Level1
        Input --> Level2
        Input --> Level3
        Input --> LevelN
        
        Level1 --> |"N features"| Features
        Level2 --> |"N features"| Features
        Level3 --> |"N features"| Features
        LevelN --> |"N features"| Features
    end
```

The grid scale for each level is computed using:

```
scale = base_resolution * pow(per_level_scale, level)
```

This creates a hierarchy where each level represents the input space at increasing resolution, allowing the network to capture both coarse and fine features of the input domain.

Sources: [`include/tiny-cuda-nn/encodings/grid.h:692-717`](/include/tiny-cuda-nn/encodings/grid.h:692-717), [`include/tiny-cuda-nn/encodings/grid.h:709-713`](/include/tiny-cuda-nn/encodings/grid.h:709-713)

## 3. Grid Types

The Grid Encoding supports three different grid types, each with its own storage pattern and memory usage characteristics:

```mermaid
graph TB
    subgraph "Grid Types"
        direction TB
        
        subgraph "Dense Grid"
            direction LR
            Dense["Dense Storage"] --> DenseDesc["Full n-dimensional array\nMemory: O(resolution^dims)"]
        end
        
        subgraph "Hash Grid"
            direction LR
            Hash["Hash-based Storage"] --> HashDesc["Fixed-size hash table\nMemory: O(2^log2_hashmap_size)"]
        end
        
        subgraph "Tiled Grid"
            direction LR
            Tiled["Tiled Storage"] --> TiledDesc["Repeating pattern\nMemory: O(base_resolution^dims)"]
        end
    end
```

1. **Dense Grid**: 
   - Stores all grid vertices in a full n-dimensional array
   - Memory usage scales with `resolution^dims`
   - Provides direct access to any grid vertex
   - Best when grid resolution is low

2. **Hash Grid**: 
   - Stores grid vertices in a hash table of fixed size
   - Memory usage is controlled by `log2_hashmap_size`
   - Maps grid coordinates to hash table entries using a hash function
   - Allows high-resolution grids with limited memory
   - May have hash collisions where different grid points map to the same entry

3. **Tiled Grid**: 
   - Stores a small grid pattern that repeats in space
   - Memory usage is limited to `base_resolution^dims`
   - Grid coordinates are mapped to the grid pattern by modulo arithmetic
   - Very memory-efficient but spatially repetitive

The selection of grid type is done in the constructor based on configuration parameters.

Sources: [`include/tiny-cuda-nn/encodings/grid.h:696-712`](/include/tiny-cuda-nn/encodings/grid.h:696-712)

## 4. Feature Storage and Indexing

Each level of the grid hierarchy stores features at grid vertices. The number of parameters per level depends on the grid type and resolution:

```mermaid
graph LR
    subgraph "Feature Storage"
        GridIndex["Grid Index Calculation"] --> |"grid_index()"| HashMapIndex["Hash Map Index"]
        HashMapIndex --> |"× N_FEATURES_PER_LEVEL"| FeatureOffset["Feature Offset"]
        FeatureOffset --> |"+ grid"| FeaturePtr["Feature Pointer"]
    end
```

The storage offset for each level is tracked in an offset table, allowing the encoding to locate the features for a specific level. The grid indexing function maps n-dimensional grid coordinates to a one-dimensional index in the parameter array:

```
index = grid_index<N_DIMS, HASH_TYPE>(grid_type, hashmap_size, resolution, local_pos)
```

For hash grids, this involves applying a hash function to the grid coordinates. Different hash functions are available:

1. **Prime**: Uses prime number multiplication for hashing
2. **CoherentPrime**: Similar to Prime but with more spatial coherence
3. **ReversedPrime**: Reverses the order of prime factors
4. **Rng**: Uses a random number generator for hashing

Sources: [`include/tiny-cuda-nn/encodings/grid.h:116-118`](/include/tiny-cuda-nn/encodings/grid.h:116-118), [`include/tiny-cuda-nn/common_device.h:631-688`](/include/tiny-cuda-nn/common_device.h:631-688)

## 5. Forward Pass Operation

The forward pass takes input coordinates and produces encoded features by:

1. Transforming input coordinates to grid coordinates for each level
2. Looking up or interpolating features from the grid
3. Concatenating features from all levels

```mermaid
flowchart TD
    subgraph "Forward Pass"
        Input["Input Coordinates"]
        ScaleCoords["Scale to Current Level"]
        ComputeGridPos["Compute Grid Position"]
        ComputeFractPos["Compute Fractional Position"]
        InterpolateFeatures["Interpolate Grid Features"]
        ConcatFeatures["Concatenate Features"]
        Output["Encoded Output"]
        
        Input --> |"For each level"| ScaleCoords
        ScaleCoords --> ComputeGridPos
        ScaleCoords --> ComputeFractPos
        ComputeGridPos --> InterpolateFeatures
        ComputeFractPos --> InterpolateFeatures
        InterpolateFeatures --> ConcatFeatures
        ConcatFeatures --> Output
    end
```

The interpolation method depends on the `interpolation_type` parameter:

1. **Nearest**: Use feature from nearest grid vertex
2. **Linear**: Linear interpolation between grid vertices
3. **Smoothstep**: Smooth interpolation with cubic Hermite function

For Linear and Smoothstep interpolation, the code performs N-linear interpolation over the 2^N neighboring grid vertices, where N is the number of input dimensions.

Sources: [`include/tiny-cuda-nn/encodings/grid.h:49-212`](/include/tiny-cuda-nn/encodings/grid.h:49-212), [`include/tiny-cuda-nn/encodings/grid.h:732-807`](/include/tiny-cuda-nn/encodings/grid.h:732-807)

## 6. Backward Pass (Gradient Computation)

The backward pass computes gradients for two purposes:

1. Gradients with respect to grid parameters (for training the grid)
2. Gradients with respect to input coordinates (for optimizing input positions)

```mermaid
flowchart TD
    subgraph "Backward Pass"
        dL_doutput["dL/doutput"]
        ComputedL_dparams["Compute dL/dparams"]
        ComputedL_dinput["Compute dL/dinput"]
        GridGradients["Update Grid Parameters"]
        InputGradients["Return Input Gradients"]
        
        dL_doutput --> ComputedL_dparams
        dL_doutput --> ComputedL_dinput
        ComputedL_dparams --> GridGradients
        ComputedL_dinput --> InputGradients
    end
```

For grid parameter gradients, the code:
1. Uses atomic operations to accumulate gradients from multiple inputs
2. Computes interpolation weights based on fractional position
3. Updates grid gradients by applying these weights to output gradients

For input gradients, the code:
1. Computes derivatives of the interpolation function
2. Uses chain rule to propagate gradients from output to input coordinates

The backward pass supports stochastic interpolation (randomly selecting a single grid vertex) as an alternative to full interpolation, which can be useful for certain optimization strategies.

Sources: [`include/tiny-cuda-nn/encodings/grid.h:214-320`](/include/tiny-cuda-nn/encodings/grid.h:214-320), [`include/tiny-cuda-nn/encodings/grid.h:819-900`](/include/tiny-cuda-nn/encodings/grid.h:819-900)

## 7. Configuration Parameters

Grid Encoding is highly configurable through various parameters. Here's a summary of the key configuration options:

| Parameter | Type | Description |
|-----------|------|-------------|
| `n_features` | uint32_t | Total number of output features (must be a multiple of `n_features_per_level`) |
| `n_features_per_level` | uint32_t | Number of features per grid level (1, 2, 4, or 8) |
| `n_levels` | uint32_t | Number of grid levels (only used if `n_features` is not specified) |
| `log2_hashmap_size` | uint32_t | Log2 of hash table size (for hash grids) |
| `base_resolution` | uint32_t | Resolution of the coarsest grid level |
| `per_level_scale` | float | Scale factor between adjacent grid levels |
| `interpolation` | string | Interpolation type ("Nearest", "Linear", or "Smoothstep") |
| `type` | string | Grid type ("Hash", "Dense", or "Tiled") |
| `hash` | string | Hash function type ("Prime", "CoherentPrime", "ReversedPrime", or "Rng") |

These parameters are specified in a JSON configuration object when creating the encoding.

Sources: [`include/tiny-cuda-nn/encodings/grid.h:1099-1115`](/include/tiny-cuda-nn/encodings/grid.h:1099-1115), [`include/tiny-cuda-nn/encodings/grid.h:1145-1170`](/include/tiny-cuda-nn/encodings/grid.h:1145-1170)

## 8. Integration with Neural Networks

Grid Encoding is typically used with `NetworkWithInputEncoding` to create a network that operates on encoded inputs:

```mermaid
graph LR
    subgraph "Network with Grid Encoding"
        Input["Raw Input\n(Coordinates)"]
        GridEnc["Grid Encoding"]
        Network["Neural Network\n(MLP)"]
        Output["Network Output"]
        
        Input --> GridEnc
        GridEnc --> Network
        Network --> Output
    end
```

The encoded features from the grid provide a higher-dimensional and more expressive representation of spatial locations, allowing simpler network architectures (like MLPs) to learn complex spatial functions.

When used in a NetworkWithInputEncoding:

1. The raw input coordinates are first passed through the Grid Encoding
2. The encoded features are then fed into the network
3. During backpropagation, gradients flow through both the network and the encoding

This allows joint optimization of both the network weights and the grid parameters.

Sources: [`src/network.cu:98-138`](/src/network.cu:98-138), [`include/tiny-cuda-nn/encodings/grid.h:1143-1208`](/include/tiny-cuda-nn/encodings/grid.h:1143-1208)

## 9. Performance Considerations

Grid Encoding is designed for high-performance GPU execution with several optimizations:

1. **Template Parameters**: Uses C++ templates for dimensions and feature count for compile-time optimization
2. **CUDA Kernels**: Implements operations as CUDA kernels for parallel execution
3. **Coalesced Memory Access**: Organizes data for optimal GPU memory access patterns
4. **Precision Control**: Supports both half-precision and full-precision operation
5. **Memory Efficiency**: Hash grids provide compact representation of high-resolution grids

Depending on the grid type, resolution, and feature count, the memory usage and computational complexity vary:

- **Hash Grids**: O(2^log2_hashmap_size) memory, constant time lookup
- **Dense Grids**: O(resolution^dims) memory, constant time lookup
- **Tiled Grids**: O(base_resolution^dims) memory, constant time lookup

Sources: [`include/tiny-cuda-nn/encodings/grid.h:652-689`](/include/tiny-cuda-nn/encodings/grid.h:652-689), [`include/tiny-cuda-nn/encodings/grid.h:1057-1067`](/include/tiny-cuda-nn/encodings/grid.h:1057-1067)

## 10. Example Configuration

Here's an example JSON configuration for creating a Grid Encoding:

```json
{
  "otype": "Grid",
  "n_levels": 16,
  "n_features_per_level": 2,
  "log2_hashmap_size": 19,
  "base_resolution": 16,
  "per_level_scale": 2.0,
  "interpolation": "Linear",
  "type": "Hash"
}
```

This configuration creates a hash-based grid encoding with 16 levels, 2 features per level (total 32 features), a hash table size of 2^19, a base resolution of 16, and linear interpolation.

Sources: [`include/tiny-cuda-nn/encodings/grid.h:1099-1115`](/include/tiny-cuda-nn/encodings/grid.h:1099-1115)

---

# Page: Frequency & Spherical Harmonics

# Frequency & Spherical Harmonics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/encodings/frequency.h](include/tiny-cuda-nn/encodings/frequency.h)
- [include/tiny-cuda-nn/encodings/identity.h](include/tiny-cuda-nn/encodings/identity.h)
- [include/tiny-cuda-nn/encodings/oneblob.h](include/tiny-cuda-nn/encodings/oneblob.h)
- [include/tiny-cuda-nn/encodings/spherical_harmonics.h](include/tiny-cuda-nn/encodings/spherical_harmonics.h)
- [include/tiny-cuda-nn/encodings/triangle_wave.h](include/tiny-cuda-nn/encodings/triangle_wave.h)

</details>



This document describes two specialized input encoding techniques in Tiny-CUDA-NN: Frequency Encoding and Spherical Harmonics Encoding. These encodings transform low-dimensional input data into higher-dimensional feature spaces, enabling neural networks to more effectively represent complex functions, particularly in 3D graphics applications.

## Overview of Input Encodings

Input encodings are transformations applied to raw input data before feeding it to neural networks. In the context of Tiny-CUDA-NN, these encodings help neural networks better represent continuous functions by mapping inputs to higher-dimensional spaces with specific properties.

```mermaid
graph LR
    Input["Raw Input Data"] --> Encoding["Input Encoding"]
    Encoding --> Network["Neural Network"]
    Network --> Output["Output"]
    
    subgraph "Encoding Types"
        FE["FrequencyEncoding"]
        SH["SphericalHarmonicsEncoding"]
    end
    
    Encoding --- FE
    Encoding --- SH
```

**Diagram: Position of Input Encodings in Neural Network Pipeline**

Sources: [include/tiny-cuda-nn/encodings/frequency.h](), [include/tiny-cuda-nn/encodings/spherical_harmonics.h]()

## Class Hierarchy

Both frequency and spherical harmonics encodings inherit from the base `Encoding<T>` class, which in turn inherits from `DifferentiableObject`.

```mermaid
classDiagram
    class DifferentiableObject {
        <<abstract>>
        +forward()
        +backward()
        +inference()
        +n_params()
    }
    
    class Encoding {
        <<abstract>>
        +forward_impl()
        +backward_impl()
        +input_width()
        +output_width()
        +padded_output_width()
    }
    
    class FrequencyEncoding {
        -m_n_frequencies: uint32_t
        -m_n_dims_to_encode: uint32_t
        -m_n_output_dims: uint32_t
        +forward_impl()
        +backward_impl()
    }
    
    class SphericalHarmonicsEncoding {
        -m_degree: uint32_t
        -m_n_dims_to_encode: uint32_t
        -m_n_output_dims: uint32_t
        +forward_impl()
        +backward_impl()
    }
    
    DifferentiableObject <|-- Encoding
    Encoding <|-- FrequencyEncoding
    Encoding <|-- SphericalHarmonicsEncoding
```

**Diagram: Encoding Class Hierarchy**

Sources: [include/tiny-cuda-nn/encodings/frequency.h:106-216](), [include/tiny-cuda-nn/encodings/spherical_harmonics.h:102-211]()

## Frequency Encoding

The Frequency Encoding (also known as positional encoding) is an implementation of the encoding technique introduced in the Neural Radiance Fields (NeRF) paper by Mildenhall et al. 2020. It maps each input dimension to a higher-dimensional space using sine and cosine functions at different frequencies.

### Mathematical Formulation

For each input value x ∈ [0,1], the frequency encoding produces:
- sin(2^l × π × x)
- cos(2^l × π × x)

Where l ranges from 0 to n_frequencies-1.

```mermaid
graph TD
    Input["Input x ∈ [0,1]"] --> Process["For each frequency level l=0...(n_frequencies-1):
    Compute sin(2^l × π × x) and cos(2^l × π × x)"]
    Process --> Output["Output: 2×n_frequencies dimensions per input dimension"]
```

**Diagram: Frequency Encoding Transformation**

Sources: [include/tiny-cuda-nn/encodings/frequency.h:46-79]()

### Implementation

The `FrequencyEncoding` class takes two parameters:
- `n_frequencies`: Number of frequency bands to use
- `n_dims_to_encode`: Number of input dimensions to encode

Each input dimension is encoded into 2×n_frequencies output dimensions (sine and cosine components at each frequency), resulting in a total of n_dims_to_encode × n_frequencies × 2 output dimensions.

The forward pass is implemented in the `frequency_encoding<T>` CUDA kernel, which:
1. Calculates the appropriate frequency using binary scaling (2^l)
2. Computes sine values with appropriate phase shifts (0 for sine, π/2 for cosine) 
3. Optionally computes derivatives for backpropagation

The backward pass is implemented in `frequency_encoding_backward<T>` kernel, which computes gradients with respect to the input using the chain rule.

```
// Output dimensions calculation
m_n_output_dims = m_n_dims_to_encode * m_n_frequencies * 2;
```

Sources: [include/tiny-cuda-nn/encodings/frequency.h:108-111](), [include/tiny-cuda-nn/encodings/frequency.h:46-103]()

## Spherical Harmonics Encoding

Spherical Harmonics Encoding is specialized for encoding 3D direction vectors. It projects direction vectors onto spherical harmonic basis functions, providing an efficient representation for directional data.

### Mathematical Basis

Spherical harmonics are a set of orthogonal functions defined on the unit sphere, analogous to Fourier series on a circle. They provide a natural basis for representing functions defined on the sphere, making them particularly useful for encoding directions.

```mermaid
graph TD
    Input["Input (x,y,z) ∈ [0,1]³"] --> Transform["Transform to [-1,1]³"]
    Transform --> SH["Apply spherical harmonics
    transformation of degree n"]
    SH --> Output["Output: n² coefficients"]
```

**Diagram: Spherical Harmonics Encoding Transformation**

Sources: [include/tiny-cuda-nn/encodings/spherical_harmonics.h:46-72]()

### Implementation

The `SphericalHarmonicsEncoding` class takes two parameters:
- `degree`: Maximum degree of spherical harmonics (must be between 1 and 8)
- `n_dims_to_encode`: Must be 3, as spherical harmonics operate only on 3D directions

The encoding produces degree² output dimensions.

The forward pass is implemented in the `kernel_sh<T>` CUDA kernel, which:
1. Rescales the input from [0,1]³ to [-1,1]³
2. Applies the `sh_enc` function to compute spherical harmonic coefficients
3. Optionally applies padding

The backward pass is implemented in the `kernel_sh_backward<T>` kernel, which uses the `sh_enc_grad` function to compute derivatives.

```
// Output dimensions calculation
m_n_output_dims = degree * degree;
```

### Constraints and Limitations

- Can only encode 3D direction vectors (`n_dims_to_encode` must be 3)
- Limited to degrees from 1 to 8
- Expects inputs in [0,1]³ range, which are internally rescaled to [-1,1]³

Sources: [include/tiny-cuda-nn/encodings/spherical_harmonics.h:105-119](), [include/tiny-cuda-nn/encodings/spherical_harmonics.h:46-100]()

## Integration with Neural Networks

Both encodings can be combined with neural networks using the `NetworkWithInputEncoding` class, which applies the encoding to inputs before passing them to a neural network.

```mermaid
graph LR
    subgraph "Input Encodings"
        FE["FrequencyEncoding"]
        SH["SphericalHarmonicsEncoding"]
    end
    
    subgraph "Neural Networks"
        FFMLP["FullyFusedMLP"]
        CMLP["CutlassMLP"]
    end
    
    Input["Raw Input"] --> InpEnc["Input Encoding"]
    InpEnc -- "encoded input" --> Net["Network"]
    Net --> Output["Prediction"]
    
    FE --> InpEnc
    SH --> InpEnc
    
    FFMLP --> Net
    CMLP --> Net
    
    NWE["NetworkWithInputEncoding"] -.-> InpEnc
    NWE -.-> Net
```

**Diagram: Integration with Neural Networks**

Sources: [include/tiny-cuda-nn/encodings/frequency.h](), [include/tiny-cuda-nn/encodings/spherical_harmonics.h]()

## Usage via JSON Configuration

Both encodings can be configured using JSON:

For Frequency Encoding:
```json
{
    "otype": "Frequency",
    "n_frequencies": 10
}
```

For Spherical Harmonics Encoding:
```json
{
    "otype": "SphericalHarmonics",
    "degree": 4
}
```

Sources: [include/tiny-cuda-nn/encodings/frequency.h:198-203](), [include/tiny-cuda-nn/encodings/spherical_harmonics.h:197-202]()

## Comparison Table

| Feature | Frequency Encoding | Spherical Harmonics Encoding |
|---------|-------------------|-----------------------------|
| **Primary Use** | General coordinate encoding | 3D direction encoding |
| **Input Dimensions** | Any | Must be 3 |
| **Parameters** | `n_frequencies` | `degree` (1-8) |
| **Output Size** | 2 × n_frequencies × n_dims | degree² |
| **Transformation** | Sinusoidal | Spherical harmonic basis projection |
| **Input Range** | [0,1] | [0,1]³ (internally mapped to [-1,1]³) |
| **Preferred Layout** | Array of Structures (AoS) | Structure of Arrays (SoA) |

Sources: [include/tiny-cuda-nn/encodings/frequency.h:194-196](), [include/tiny-cuda-nn/encodings/spherical_harmonics.h:193-195]()

## Performance Considerations

Both encodings are implemented as CUDA kernels optimized for GPU execution, with careful attention to:

1. Memory access patterns
2. Parallel computation
3. Support for both forward and backward passes for training
4. Ability to compute gradients for backpropagation

The implementation also supports padding the output to achieve specific alignment requirements, which can improve performance in subsequent operations.

Sources: [include/tiny-cuda-nn/encodings/frequency.h:153-166](), [include/tiny-cuda-nn/encodings/spherical_harmonics.h:144-166]()

## Typical Use Cases

- **Frequency Encoding**: Commonly used for encoding spatial coordinates in neural implicit representations, including NeRF (Neural Radiance Fields).
- **Spherical Harmonics Encoding**: Particularly useful for encoding view directions in view-dependent rendering, lighting, and any application requiring directional features.

When working with 3D scenes, these encodings are often used together - frequency encoding for positions and spherical harmonics for directions.

---

# Page: Composite Encoding

# Composite Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/encoding.h](include/tiny-cuda-nn/encoding.h)
- [include/tiny-cuda-nn/encodings/composite.h](include/tiny-cuda-nn/encodings/composite.h)
- [include/tiny-cuda-nn/encodings/empty.h](include/tiny-cuda-nn/encodings/empty.h)
- [src/encoding.cu](src/encoding.cu)

</details>



## Purpose and Scope

The Composite Encoding system provides a mechanism for combining multiple encoding methods and applying them to different dimensions of the input data. This enables complex input transformations by allowing different encoding strategies to be applied to different parts of the input vector. 

The Composite Encoding serves as a container that manages how multiple encodings are applied and how their outputs are combined, supporting operations like concatenation, summation, or multiplication of the encoded results.

## Overview and Architecture

Composite Encoding allows for flexible combinations of different encoding methods, each potentially operating on distinct dimensions of the input. This enables sophisticated encoding strategies where, for example, spatial coordinates could use one encoding while color information uses another.

```mermaid
classDiagram
    class Encoding {
        <<abstract>>
        +forward_impl()
        +backward_impl()
        +n_params()
        +output_width()
        +padded_output_width()
    }
    
    class CompositeEncoding {
        -nested: vector~Encoding~
        -dims_to_encode_begin: vector~uint32_t~
        -n_dims_to_encode: uint32_t
        -reduction_type: ReductionType
        +forward_impl()
        +backward_impl()
        +nested(idx): Encoding
        +n_nested(): size_t
    }
    
    class ReductionType {
        <<enumeration>>
        Concatenation
        Sum
        Product
    }
    
    Encoding <|-- CompositeEncoding
    CompositeEncoding --> ReductionType
    CompositeEncoding *-- Encoding : contains
```

Sources: [include/tiny-cuda-nn/encodings/composite.h:136-459]()

### Key Components

The Composite Encoding system consists of these primary components:

1. **Nested Encodings**: A collection of encoding objects that are managed by the composite encoding
2. **Dimension Mapping**: Specifies which dimensions of the input each nested encoding processes
3. **Reduction Method**: Determines how the outputs of nested encodings are combined

```mermaid
flowchart TD
    subgraph "CompositeEncoding"
        Input["Input Vector"] --> DimSelect["Dimension Selection"]
        DimSelect --> E1["Nested Encoding 1"]
        DimSelect --> E2["Nested Encoding 2"]
        DimSelect --> E3["Nested Encoding 3"]
        E1 --> Reduce["Reduction Operation\n(Concatenate/Sum/Product)"]
        E2 --> Reduce
        E3 --> Reduce
        Reduce --> Output["Output Vector"]
    end
```

Sources: [include/tiny-cuda-nn/encodings/composite.h:215-279](), [include/tiny-cuda-nn/encodings/composite.h:282-353]()

## Reduction Types

The Composite Encoding supports three methods for combining the outputs of nested encodings:

1. **Concatenation** (default): Appends the outputs of each nested encoding sequentially
2. **Sum**: Adds corresponding elements of the outputs of nested encodings
3. **Product**: Multiplies corresponding elements of the outputs of nested encodings

```mermaid
flowchart LR
    subgraph "Reduction Methods"
        direction TB
        
        subgraph "Concatenation"
            C1["[1, 2]"] --> CR["[1, 2, 3, 4]"]
            C2["[3, 4]"] --> CR
        end
        
        subgraph "Sum"
            S1["[1, 2]"] --> SR["[4, 6]"]
            S2["[3, 4]"] --> SR
        end
        
        subgraph "Product"
            P1["[1, 2]"] --> PR["[3, 8]"]
            P2["[3, 4]"] --> PR
        end
    end
```

Sources: [include/tiny-cuda-nn/encodings/composite.h:48-133]()

## Configuration

The Composite Encoding is configured using a JSON object with the following structure:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `otype` | string | Must be "Composite" | Required |
| `nested` | array | Array of JSON objects configuring nested encodings | Required |
| `reduction` | string | How to combine outputs ("Concatenation", "Sum", "Product") | "Concatenation" |

### Nested Encoding Configuration

Each object in the `nested` array can have the following parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `otype` | string | Type of encoding (e.g., "Identity", "OneBlob", etc.) | Required |
| `n_dims_to_encode` | integer | Number of dimensions this encoding processes | Optional |
| `dims_to_encode_begin` | integer | Index of first dimension to encode | Optional |
| (other parameters) | various | Specific to the nested encoding type | Varies |

Sources: [include/tiny-cuda-nn/encodings/composite.h:138-186]()

## Initialization and Forward Process

When a Composite Encoding is initialized, it:

1. Parses the nested encodings configuration
2. Determines which dimensions each nested encoding processes
3. Sets up the necessary memory layouts and alignments
4. Configures the reduction method

During the forward pass, the Composite Encoding:

1. For each nested encoding:
   - Slices the relevant portion of the input
   - Calls the nested encoding's forward method
   - Stores the result in the corresponding portion of the output
2. If using Sum or Product reduction, applies the appropriate reduction kernel

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CE as "CompositeEncoding"
    participant NE as "Nested Encodings"
    participant Kernel as "CUDA Kernels"
    
    App->>CE: forward(input)
    loop For each nested encoding
        CE->>CE: slice input dimensions
        CE->>NE: forward(sliced_input)
        NE-->>CE: encoded output
    end
    
    alt Reduction = Concatenation
        CE->>CE: Arrange outputs sequentially
    else Reduction = Sum
        CE->>Kernel: reduce_sum_forward
    else Reduction = Product
        CE->>Kernel: reduce_product_forward
    end
    
    CE-->>App: final output
```

Sources: [include/tiny-cuda-nn/encodings/composite.h:214-279]()

## Backward Process

The backward pass computes gradients with respect to the input dimensions and parameters. For Composite Encoding, this involves:

1. If using Sum or Product reduction, applying the corresponding backward reduction kernel
2. For each nested encoding:
   - Slicing the relevant portion of the output gradient
   - Calling the nested encoding's backward method
   - Storing the result in the corresponding portion of the input gradient

This process is parallelized across multiple CUDA streams for better performance.

Sources: [include/tiny-cuda-nn/encodings/composite.h:282-353]()

## Memory Management and Alignment

Composite Encoding handles memory alignment concerns to ensure efficient GPU operations:

1. Padded output width is managed based on the reduction type:
   - For Concatenation: sum of all nested encodings' padded output widths
   - For Sum/Product: matching the padded output width of all nested encodings

2. Alignment requirements are calculated:
   - For Concatenation: ensures each nested encoding's output aligns properly with the next
   - For Sum/Product: ensures all nested encodings share the same alignment

Sources: [include/tiny-cuda-nn/encodings/composite.h:356-403]()

## Example Use Cases

### Multi-dimensional Input with Different Encoding Strategies

A common use case is processing different aspects of input data with specialized encodings:

```json
{
  "otype": "Composite",
  "nested": [
    {
      "otype": "HashGrid",
      "n_dims_to_encode": 3,
      "n_levels": 16
    },
    {
      "otype": "Frequency",
      "n_dims_to_encode": 3,
      "n_frequencies": 12
    },
    {
      "otype": "OneBlob",
      "n_dims_to_encode": 1,
      "n_bins": 4
    }
  ]
}
```

This configuration would:
1. Apply HashGrid encoding to the first 3 dimensions (e.g., xyz position)
2. Apply Frequency encoding to the next 3 dimensions (e.g., normal vector)
3. Apply OneBlob encoding to the next dimension (e.g., time)

### Predefined Composite Encodings

The library includes predefined composite encodings such as "NRC" and "OneBlobFrequency" which use Composite Encoding internally:

```mermaid
flowchart TD
    subgraph "NRC/OneBlobFrequency Encoding"
        Input["Input"] --> Split["Split Dimensions"]
        Split --> TW["TriangleWave (dim 0-2)\nn_frequencies=12"]
        Split --> OB["OneBlob (dim 3-7)\nn_bins=4"]
        Split --> ID["Identity (remaining dims)"]
        TW --> Concat["Concatenate Results"]
        OB --> Concat
        ID --> Concat
        Concat --> Output["Output"]
    end
```

Sources: [src/encoding.cu:93-115]()

## Implementation Details

### CUDA Kernels

The Composite Encoding implements specialized CUDA kernels for:

1. `reduce_sum_forward`: Sum reduction in the forward pass
2. `reduce_sum_backward`: Gradient calculation for sum reduction
3. `reduce_product_forward`: Product reduction in the forward pass
4. `reduce_product_backward`: Gradient calculation for product reduction

These kernels efficiently compute the reduction operations on the GPU.

Sources: [include/tiny-cuda-nn/encodings/composite.h:48-133]()

### Forward and Backward Context

During the forward pass, Composite Encoding creates a `ForwardContext` that stores:
- References to contexts from all nested encodings
- Temporary storage for intermediate results before reduction

This context is then used during the backward pass to properly compute gradients.

Sources: [include/tiny-cuda-nn/encodings/composite.h:450-453]()

## Performance Considerations

1. **Memory Layout**: Composite Encoding respects the preferred output layout of nested encodings (typically that of the first nested encoding)

2. **Stream Parallelism**: The backward pass uses `SyncedMultiStream` to process nested encodings in parallel across multiple CUDA streams

3. **Alignment Management**: Careful handling of memory alignment ensures efficient memory access patterns for all nested encodings

Sources: [include/tiny-cuda-nn/encodings/composite.h:326-353](), [include/tiny-cuda-nn/encodings/composite.h:400-403]()

## Related Systems

For details about other encoding types available in tiny-cuda-nn, see:
- [Grid Encoding](#4.1) for hash-grid based spatial encoding
- [Frequency & Spherical Harmonics](#4.2) for frequency-based and directional encodings

For information about how encodings are used with neural networks, see [NetworkWithInputEncoding](#3.3).

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/gpu_matrix.h](include/tiny-cuda-nn/gpu_matrix.h)
- [include/tiny-cuda-nn/gpu_memory_json.h](include/tiny-cuda-nn/gpu_memory_json.h)
- [include/tiny-cuda-nn/trainer.h](include/tiny-cuda-nn/trainer.h)

</details>



The Training System in Tiny-CUDA-NN provides a flexible, high-performance infrastructure for training neural networks on GPUs. This system orchestrates the coordination between models, optimizers, loss functions, and parameter management for efficient neural network training.

This page covers the core training components and workflow. For information about specific optimizers, see [Optimizers](#5.2), and for loss functions, see [Loss Functions](#5.3).

## Overview

The Training System is built around the `Trainer` class, which manages the training cycle for differentiable models. It handles parameter initialization, forward/backward passes, optimization steps, and parameter management, all optimized for GPU execution.

```mermaid
graph TD
    subgraph "Training System"
        Trainer["Trainer&lt;T, PARAMS_T, COMPUTE_T&gt;"]
        ForwardContext["ForwardContext"]
        
        Trainer -->|"uses"| ForwardContext
        Trainer -->|"manages"| Parameters["Parameter Buffers<br>- Full precision<br>- Working precision<br>- Inference"]
    end

    subgraph "External Components"
        Model["DifferentiableObject"]
        Optimizer["Optimizer"]
        Loss["Loss Function"]
    end

    Trainer -->|"trains"| Model
    Trainer -->|"uses"| Optimizer
    Trainer -->|"uses"| Loss

    Input["Input Data<br>(GPUMatrix)"] -->|"fed to"| Trainer
    Target["Target Data<br>(GPUMatrix)"] -->|"compared with"| Trainer
    Trainer -->|"produces"| TrainedModel["Trained Model"]
```

Sources: [include/tiny-cuda-nn/trainer.h:46-363]()

## Trainer Class

The core of the Training System is the `Trainer` class, which is templated to support different precision formats:

```mermaid
classDiagram
    class Trainer~T, PARAMS_T, COMPUTE_T~ {
        -model: DifferentiableObject
        -optimizer: Optimizer
        -loss: Loss
        -params_full_precision: float*
        -params: PARAMS_T*
        -params_inference: PARAMS_T*
        -param_gradients: PARAMS_T*
        +Trainer(model, optimizer, loss, seed, perturbation_sigma)
        +forward()
        +backward()
        +optimizer_step()
        +training_step()
        +initialize_params()
        +serialize()
        +deserialize()
    }

    class ForwardContext {
        +perturbed_output: GPUMatrix
        +output: GPUMatrix
        +dL_doutput: GPUMatrix
        +L: GPUMatrix
        +model_ctx: Context
    }

    Trainer o-- ForwardContext
```

Sources: [include/tiny-cuda-nn/trainer.h:48-361]()

### Template Parameters

- `T`: Data type used for input/output (typically `float`)
- `PARAMS_T`: Data type used for parameters (typically `float` or `__half`)
- `COMPUTE_T`: Data type used for internal computation (defaults to `T`)

These template parameters allow the Trainer to support mixed-precision training, where different precision formats can be used for different aspects of the training process to balance performance and numerical stability.

Sources: [include/tiny-cuda-nn/trainer.h:47]()

## Training Workflow

The training workflow in Tiny-CUDA-NN follows these steps:

```mermaid
sequenceDiagram
    participant App as Application
    participant Trainer as Trainer
    participant Model as DifferentiableObject
    participant Optimizer as Optimizer
    participant Loss as Loss Function

    App->>Trainer: Create with model, optimizer, loss
    Trainer->>Model: initialize_params()
    Trainer->>Optimizer: allocate()
    
    loop For each training iteration
        App->>Trainer: training_step(input, target)
        activate Trainer
        
        Trainer->>Model: forward(input)
        Model-->>Trainer: output, model_ctx
        
        Trainer->>Loss: evaluate(output, target)
        Loss-->>Trainer: loss values, gradients
        
        Trainer->>Model: backward(model_ctx, gradients)
        Model-->>Trainer: parameter gradients
        
        Trainer->>Optimizer: step(params, gradients)
        Optimizer-->>Trainer: updated parameters
        
        Trainer-->>App: ForwardContext (containing loss, etc.)
        deactivate Trainer
    end
```

Sources: [include/tiny-cuda-nn/trainer.h:162-203]()

### Key Operations

1. **Forward Pass**: Processes input data through the model to produce predictions
2. **Loss Calculation**: Compares predictions with targets to compute loss
3. **Backward Pass**: Computes gradients of the loss with respect to model parameters
4. **Optimizer Step**: Updates model parameters based on gradients

The entire process can be executed with a single call to `training_step()`, which also supports optional CUDA graph capture for maximum performance.

Sources: [include/tiny-cuda-nn/trainer.h:97-145](), [include/tiny-cuda-nn/trainer.h:147-153](), [include/tiny-cuda-nn/trainer.h:155-161](), [include/tiny-cuda-nn/trainer.h:162-203]()

## Parameter Management

The Trainer manages several sets of parameters:

| Parameter Array | Type | Purpose |
|-----------------|------|---------|
| `m_params_full_precision` | `float*` | High-precision parameters for stable accumulation |
| `m_params` | `PARAMS_T*` | Working parameters used during forward/backward |
| `m_params_inference` | `PARAMS_T*` | Parameters used for inference (may point to custom optimizer weights) |
| `m_param_gradients` | `PARAMS_T*` | Gradients of the loss with respect to parameters |

These parameter arrays are managed in GPU memory for efficient access during training operations.

Sources: [include/tiny-cuda-nn/trainer.h:326-335](), [include/tiny-cuda-nn/trainer.h:350-354]()

## ForwardContext

The `ForwardContext` struct stores intermediate results from a forward pass, which are needed for the backward pass:

```
ForwardContext
├── perturbed_output: Output with optional noise (for regularization)
├── output: Raw model output
├── dL_doutput: Gradient of loss with respect to output
├── L: Loss values
└── model_ctx: Model-specific context for backward pass
```

This context is returned from forward pass operations and can be used to compute the final loss.

Sources: [include/tiny-cuda-nn/trainer.h:89-95]()

## CUDA Integration

The Training System is optimized for GPU execution with several performance features:

1. **CUDA Streams**: All operations accept an optional CUDA stream parameter for concurrent execution
2. **CUDA Graphs**: Training operations can be captured in CUDA graphs for reduced CPU overhead
3. **GPU Memory Management**: Efficient handling of GPU memory for parameters and intermediate results

Sources: [include/tiny-cuda-nn/trainer.h:179-183]()

## Serialization and Deserialization

The Trainer provides methods to save and load model parameters and optimizer state:

- `serialize()`: Converts model parameters (and optionally optimizer state) to JSON
- `deserialize()`: Loads model parameters (and optionally optimizer state) from JSON

This allows trained models to be saved and later restored for inference or continued training.

```mermaid
graph TD
    subgraph "Serialization"
        Trainer["Trainer"] -->|"serialize()"| JSON["JSON Data"]
        JSON -->|"deserialize()"| RestoredTrainer["Restored Trainer"]
    end

    subgraph "JSON Contents"
        Params["Parameter Data"]
        OptimizerState["Optimizer State<br>(optional)"]
        Metadata["Metadata<br>(parameter count, type)"]
    end
    
    JSON --- Params
    JSON --- OptimizerState
    JSON --- Metadata
```

Sources: [include/tiny-cuda-nn/trainer.h:275-315](), [include/tiny-cuda-nn/gpu_memory_json.h:36-46]()

## Usage Examples

A typical usage of the Training System involves:

1. Creating a model, optimizer, and loss function
2. Creating a Trainer with these components
3. Repeatedly calling `training_step()` with input/target data
4. Optionally saving the trained model with `serialize()`

The training loop can be as simple as:

```cpp
// Create a trainer with model, optimizer, and loss
auto trainer = std::make_shared<tcnn::Trainer<float, tcnn::network_precision_t>>(
    model, optimizer, loss_function);

// Training loop
for (uint32_t i = 0; i < n_training_steps; ++i) {
    auto ctx = trainer->training_step(input_batch, target_batch);
    float loss_value = trainer->loss(*ctx);
    
    // Optional: track progress
    if (i % 100 == 0) {
        std::cout << "Step " << i << ", loss: " << loss_value << std::endl;
    }
}

// Save the trained model
nlohmann::json serialized_model = trainer->serialize();
```

Sources: [include/tiny-cuda-nn/trainer.h:162-203](), [include/tiny-cuda-nn/trainer.h:205-211](), [include/tiny-cuda-nn/trainer.h:275-288]()

## Integration with Other Systems

The Training System interacts with several other components of Tiny-CUDA-NN:

```mermaid
graph TD
    subgraph "Training System"
        Trainer["Trainer"]
    end

    subgraph "Neural Networks"
        Network["Network"]
        FFMLP["FullyFusedMLP"]
        CMLP["CutlassMLP"]
    end

    subgraph "Encodings"
        InputEnc["Input Encodings"]
    end

    subgraph "Training Components"
        Optimizer["Optimizers"]
        Loss["Loss Functions"]
    end

    subgraph "Memory Management"
        GPUMatrix["GPUMatrix"]
        GPUMem["GPU Memory"]
    end

    Trainer -->|"trains"| Network
    Network --- FFMLP
    Network --- CMLP
    Network -->|"can include"| InputEnc
    Trainer -->|"uses"| Optimizer
    Trainer -->|"uses"| Loss
    Trainer -->|"uses"| GPUMatrix
    GPUMatrix -->|"manages"| GPUMem
```

Sources: [include/tiny-cuda-nn/trainer.h:32-41]()

## Summary

The Training System in Tiny-CUDA-NN provides a powerful yet flexible framework for neural network training on GPUs. Through the `Trainer` class, it coordinates the interactions between models, optimizers, and loss functions while efficiently managing GPU resources. The template-based design allows for mixed-precision training, balancing computational performance with numerical stability.

---

# Page: Trainer

# Trainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/gpu_matrix.h](include/tiny-cuda-nn/gpu_matrix.h)
- [include/tiny-cuda-nn/gpu_memory_json.h](include/tiny-cuda-nn/gpu_memory_json.h)
- [include/tiny-cuda-nn/trainer.h](include/tiny-cuda-nn/trainer.h)

</details>



## Purpose and Scope

The Trainer is a core component of Tiny-CUDA-NN's training infrastructure that orchestrates the training process for differentiable neural network models. It implements and manages the full training loop by coordinating the interaction between a neural network model, an optimizer, and a loss function. The Trainer is responsible for parameter management, forward and backward passes, and parameter updates through the optimizer.

This document covers the Trainer class design, functionality, and integration with other components. For information about specific optimization algorithms, see [Optimizers](#5.2). For loss functions, see [Loss Functions](#5.3).

Sources: [include/tiny-cuda-nn/trainer.h:25-28]()

## Class Overview

The Trainer class is templated to support different data types for inputs, parameters, and computation:

```mermaid
classDiagram
    class Trainer~T, PARAMS_T, COMPUTE_T~ {
        +Trainer(model, optimizer, loss, seed, perturbation_sigma)
        +initialize_params()
        +forward()
        +backward()
        +optimizer_step()
        +training_step()
        +loss()
        +update_hyperparams()
        +serialize()
        +deserialize()
        -model: DifferentiableObject
        -optimizer: Optimizer
        -loss: Loss
        -params_buffer: GPUMemory
        -params_full_precision: float*
        -params: PARAMS_T*
        -params_inference: PARAMS_T*
        -param_gradients: PARAMS_T*
    }
    
    class DifferentiableObject {
        <<interface>>
        +forward()
        +backward()
        +n_params()
    }
    
    class Optimizer {
        <<interface>>
        +step()
        +allocate()
    }
    
    class Loss {
        <<interface>>
        +evaluate()
    }
    
    Trainer --> DifferentiableObject : trains
    Trainer --> Optimizer : updates parameters
    Trainer --> Loss : computes loss
```

The Trainer class manages the complete training lifecycle for neural networks in Tiny-CUDA-NN. It coordinates between three main components:
- A differentiable model (usually a neural network)
- An optimizer for parameter updates
- A loss function for computing training errors

Sources: [include/tiny-cuda-nn/trainer.h:48-49](), [include/tiny-cuda-nn/trainer.h:343-345]()

## Training Workflow

The Trainer orchestrates the following workflow during training:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Trainer
    participant Model as "DifferentiableObject"
    participant Loss
    participant Optimizer
    
    App->>Trainer: training_step(input, target)
    Note over Trainer: CUDA graph capture begins
    
    Trainer->>Model: forward(input)
    Model-->>Trainer: output, context
    
    Trainer->>Loss: evaluate(output, target)
    Loss-->>Trainer: loss, gradients
    
    Trainer->>Model: backward(context, gradients)
    Model-->>Trainer: parameter gradients
    
    Note over Trainer: CUDA graph capture ends
    
    Trainer->>Optimizer: step(params, gradients)
    Optimizer-->>Trainer: updated parameters
    
    Trainer-->>App: forward context (with loss)
```

The `training_step()` method encapsulates this entire workflow, executing forward and backward passes within a CUDA graph for maximum performance.

Sources: [include/tiny-cuda-nn/trainer.h:163-203]()

## Parameter Management

The Trainer manages neural network parameters in multiple formats to support both training and inference efficiently:

```mermaid
flowchart TD
    subgraph "Trainer Parameter Management"
        params_buffer["params_buffer (GPU Memory)"]
        
        params_fp["params_full_precision\n(float*)"]
        params_training["params\n(PARAMS_T*)"]
        params_inference["params_inference\n(PARAMS_T*)"]
        param_gradients["param_gradients\n(PARAMS_T*)"]
        
        params_buffer --> params_fp
        params_buffer --> params_training
        params_buffer --> param_gradients
        
        optimizer["Optimizer"]
        optimizer -.-> params_inference
        
        model["Neural Network Model"]
        
        params_fp --> params_training
        params_training --> params_fp
        
        params_training --> model
        params_inference --> model
        param_gradients --> model
        optimizer --> params_training
    end
```

Key aspects of parameter management:
- Parameters are stored in both full precision (`float`) and potentially reduced precision (`PARAMS_T`) for training efficiency
- Separate buffers are maintained for training and inference
- The optimizer can provide custom inference weights through its `custom_weights()` method
- Parameter initialization and serialization/deserialization are handled by the Trainer

Sources: [include/tiny-cuda-nn/trainer.h:67-86](), [include/tiny-cuda-nn/trainer.h:322-336]()

## Forward and Backward Passes

The Trainer implements `forward()` and `backward()` methods that manage the full data flow through the neural network:

### Forward Pass

The `forward()` method:
1. Allocates output matrices based on input batch size
2. Executes the model's forward method
3. Optionally applies perturbation (if `perturbation_sigma > 0`)
4. Evaluates the loss function (unless external gradients are provided)
5. Returns a `ForwardContext` containing all relevant information for the backward pass

### Backward Pass

The `backward()` method:
1. Uses the model's backward method to compute parameter gradients
2. Optionally computes input gradients if needed
3. Can operate in different gradient modes (overwrite vs. accumulate)

Sources: [include/tiny-cuda-nn/trainer.h:97-151]()

## ForwardContext

The Trainer uses a `ForwardContext` structure to maintain state between forward and backward passes:

```mermaid
classDiagram
    class Context {
        <<interface>>
    }
    
    class ForwardContext {
        +perturbed_output: GPUMatrix~COMPUTE_T~
        +output: GPUMatrix~COMPUTE_T~
        +dL_doutput: GPUMatrix~COMPUTE_T~
        +L: GPUMatrix~float~
        +model_ctx: Context
    }
    
    Context <|-- ForwardContext
```

This context contains:
- Network outputs (original and optionally perturbed)
- Loss gradients with respect to outputs (`dL_doutput`)
- Loss values (`L`)
- The model's internal context for the backward pass

Sources: [include/tiny-cuda-nn/trainer.h:89-95]()

## CUDA Graph Optimization

The Trainer uses CUDA graphs to optimize performance by capturing and replaying the forward and backward passes:

```mermaid
flowchart TB
    subgraph "CUDA Graph Optimization"
        capture["CUDA Graph Capture"]
        forward["Forward Pass"]
        backward["Backward Pass"]
        replay["Graph Replay"]
        
        capture --> forward
        forward --> backward
        backward --> replay
    end
    
    subgraph "Optimization Step"
        optim["Optimizer Step"]
    end
    
    replay --> optim
```

CUDA graphs eliminate CPU overhead between GPU operations, allowing for significantly faster training iterations, especially with small batches.

Sources: [include/tiny-cuda-nn/trainer.h:177-183]()

## Serialization and Deserialization

The Trainer provides methods for saving and loading model parameters:

- `serialize()`: Saves parameters to a JSON object, optionally including optimizer state
- `deserialize()`: Loads parameters from a JSON object

The serialization format supports both full-precision and half-precision parameters, and can include optimizer state for resuming training.

Sources: [include/tiny-cuda-nn/trainer.h:275-315](), [include/tiny-cuda-nn/gpu_memory_json.h:36-71]()

## Hyperparameter Management

The Trainer inherits from `ObjectWithMutableHyperparams`, allowing dynamic updates to training configuration:

- `update_hyperparams()`: Updates optimizer and loss hyperparameters
- `hyperparams()`: Returns the current hyperparameter configuration

This enables dynamic adjustment of learning rates, loss scaling, and other parameters during training.

Sources: [include/tiny-cuda-nn/trainer.h:213-224]()

## Usage Example

A typical usage pattern for the Trainer is:

1. Create a neural network model, optimizer, and loss function
2. Instantiate a Trainer with these components
3. In a training loop:
   - Prepare input and target data as GPU matrices
   - Call `training_step()` to perform forward/backward/optimizer steps
   - Extract loss values if needed

Once training is complete, the model parameters can be:
- Serialized for later use
- Accessed for inference via `params_inference()`
- Used directly by calling the model's forward method with `use_inference_params=true`

Sources: [include/tiny-cuda-nn/trainer.h:163-203]()

## Integration with Other Components

The Trainer integrates with several other components in Tiny-CUDA-NN:

```mermaid
flowchart TD
    subgraph "Training System"
        Trainer
        Optimizer["Optimizers (Adam, Shampoo, etc.)"]
        Loss["Loss Functions (L2, Relative L2, etc.)"]
    end
    
    subgraph "Neural Networks"
        DiffObj["DifferentiableObject"]
        Network["Network Base Class"]
        FFMLP["FullyFusedMLP"]
        NetWithEnc["NetworkWithInputEncoding"]
    end
    
    subgraph "GPU Memory"
        GPUMatrix["GPUMatrix/GPUMatrixDynamic"]
        GPUMem["GPUMemory"]
    end
    
    Trainer --> DiffObj
    Trainer --> Optimizer
    Trainer --> Loss
    
    DiffObj <|-- Network
    Network <|-- FFMLP
    Network <|-- NetWithEnc
    
    Trainer --> GPUMatrix
    Trainer --> GPUMem
```

This integration allows the Trainer to efficiently work with various network architectures, optimizers, and loss functions while leveraging GPU acceleration.

Sources: [include/tiny-cuda-nn/trainer.h:32-41]()

---

# Page: Optimizers

# Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/optimizer.h](include/tiny-cuda-nn/optimizer.h)
- [include/tiny-cuda-nn/optimizers/novograd.h](include/tiny-cuda-nn/optimizers/novograd.h)
- [include/tiny-cuda-nn/optimizers/shampoo.h](include/tiny-cuda-nn/optimizers/shampoo.h)

</details>



This page documents the optimizer system in Tiny-CUDA-NN, which provides various gradient-based optimization algorithms for training neural networks. Optimizers are responsible for updating network weights based on computed gradients. For information about the overall training process, see [Trainer](#5.1).

## Overview

Tiny-CUDA-NN includes a flexible optimizer system with multiple implementations that leverage GPU acceleration for efficient neural network training. All optimizers share a common interface, allowing them to be easily swapped and configured through the JSON configuration system.

```mermaid
classDiagram
    class ObjectWithMutableHyperparams {
        <<interface>>
        +update_hyperparams(json)
        +hyperparams() json
    }
    
    class Optimizer~T~ {
        <<interface>>
        +allocate(n_weights, layer_sizes)
        +step(stream, loss_scale, weights_fp, weights, gradients)
        +learning_rate() float
        +set_learning_rate(val)
        +step() uint32_t
        +n_weights() uint32_t
        +serialize() json
        +deserialize(json)
    }
    
    class AdamOptimizer~T~ {
        -m_first_moments
        -m_second_moments
        -m_beta1
        -m_beta2
        -m_epsilon
        +step(...)
    }
    
    class NovogradOptimizer~T~ {
        -m_first_moments
        -m_per_layer_second_moments
        -m_beta1
        -m_beta2
        -m_epsilon
        +step(...)
    }
    
    class ShampooOptimizer~T~ {
        -m_first_moments
        -m_second_moments
        -m_L, m_R matrices
        -m_beta1, m_beta2, m_beta3
        -m_epsilon
        +step(...)
    }
    
    ObjectWithMutableHyperparams <|-- Optimizer
    Optimizer <|-- AdamOptimizer
    Optimizer <|-- NovogradOptimizer
    Optimizer <|-- ShampooOptimizer
```

Sources: [include/tiny-cuda-nn/optimizer.h:38-63](), [include/tiny-cuda-nn/optimizers/novograd.h:93-112](), [include/tiny-cuda-nn/optimizers/shampoo.h:286-303]()

## Optimizer Interface

The `Optimizer<T>` abstract class defines the interface that all optimizer implementations must follow:

```mermaid
classDiagram
    class Optimizer~T~ {
        <<interface>>
        +allocate(n_weights, layer_sizes) void
        +allocate(target) void
        +step(stream, loss_scale, weights_fp, weights, gradients) void
        +learning_rate() float
        +set_learning_rate(val) void
        +step() uint32_t
        +n_weights() uint32_t
        +custom_weights() T*
        +n_nested() size_t
        +nested(idx) const shared_ptr<Optimizer<T>>&
        +serialize() json
        +deserialize(json) void
    }
```

### Key Methods

- **allocate**: Initializes memory for optimizer states based on the number of weights and layer structure
- **step**: Performs a single optimization step, updating weights based on gradients
- **learning_rate/set_learning_rate**: Access and modify the learning rate
- **step**: Returns the current optimization step count
- **n_weights**: Returns the total number of weights being optimized
- **serialize/deserialize**: Serialization support for saving and loading optimizer state

Sources: [include/tiny-cuda-nn/optimizer.h:40-63]()

## Optimizer Integration

The optimizer is a core component of the training system, working alongside the model and loss function:

```mermaid
flowchart TD
    subgraph "Training Loop"
        Model["DifferentiableObject\n(Network/Encoding)"]
        Gradients["Gradients"]
        Optimizer["Optimizer"]
        Weights["Weights"]
        
        Model -->|"Forward Pass"| Loss["Loss Function"]
        Loss -->|"Compute Gradients"| Gradients
        Gradients -->|"Input to step()"| Optimizer
        Optimizer -->|"Update"| Weights
        Weights -->|"Used by"| Model
    end
    
    subgraph "Configuration"
        JSON["JSON Config"] -->|"Creates"| Optimizer
        JSON -->|"learning_rate, beta1, beta2..."| OptParams["Optimizer Parameters"]
        OptParams -->|"Controls"| Optimizer
    end
```

Sources: [include/tiny-cuda-nn/optimizer.h:48-49](), [include/tiny-cuda-nn/optimizers/novograd.h:148-161](), [include/tiny-cuda-nn/optimizers/shampoo.h:633-670]()

## Available Optimizers

### Adam Optimizer

The standard Adam optimizer maintains exponentially decaying averages of gradients (first moments) and squared gradients (second moments).

### Novograd Optimizer

Novograd is an optimization algorithm introduced in the paper ["Stochastic Gradient Methods with Layer-wise Adaptive Moments for Training of Deep Networks"](https://arxiv.org/pdf/1905.11286.pdf). Its key difference from Adam is that it computes second-moment normalization at the layer level rather than per parameter.

Key features:
- Layer-wise second moment calculation for more efficient computation
- First moment vectors per parameter
- Supports weight decay (both relative and absolute)

```mermaid
flowchart TD
    subgraph "Novograd Update"
        direction LR
        Grads["Gradients"] -->|"Square"| GradSq["Squared Gradients"]
        GradSq -->|"Reduce Sum\nper Layer"| LayerNorm["Layer Gradient Norm"]
        LayerNorm -->|"Update"| SecMoment["Second Moment\n(per layer)"]
        
        Grads -->|"Normalize by\nSecond Moment"| NormGrads["Normalized Gradients"]
        NormGrads -->|"Update"| FirstMoment["First Moment\n(per parameter)"]
        FirstMoment -->|"Scale by\nLearning Rate"| Update["Weight Update"]
        Update -->|"Apply"| Weights["Updated Weights"]
    end
```

Sources: [include/tiny-cuda-nn/optimizers/novograd.h:93-263]()

### Shampoo Optimizer

Shampoo is a preconditioned gradient optimization algorithm proposed by Gupta et al. It uses matrix preconditioning to accelerate optimization, treating parameters as matrices and computing preconditioners for rows and columns separately.

Key features:
- Matrix preconditioning for improved convergence
- Compute-efficient approximation using matrix roots
- Parallel computation using multiple CUDA streams
- Frobenius normalization option
- Advanced weight update scheduling

```mermaid
flowchart TD
    subgraph "Shampoo Optimizer"
        Grads["Gradients"] --> MomUpdate["Momentum Update"]
        MomUpdate --> FirstMom["First Moments"]
        MomUpdate --> SecMom["Second Moments"]
        
        Grads -->|"Reshape as\nMatrices"| MatGrads["Matrix Gradients"]
        MatGrads -->|"Compute"| LMat["Left Preconditioner\n(L Matrices)"]
        MatGrads -->|"Compute"| RMat["Right Preconditioner\n(R Matrices)"]
        
        LMat -->|"Compute\nInverse Root"| LRoot["L^(-1/4)"]
        RMat -->|"Compute\nInverse Root"| RRoot["R^(-1/4)"]
        
        FirstMom --> AdamUpdate["Adam-style Update"]
        SecMom --> AdamUpdate
        
        LRoot -->|"Precondition"| PreGrads["Preconditioned\nGradients"]
        RRoot -->|"Precondition"| PreGrads
        PreGrads -->|"Combine with\nAdam Update"| ShampooUpdate["Shampoo Update"]
        ShampooUpdate -->|"Apply"| Weights["Updated Weights"]
    end
```

Sources: [include/tiny-cuda-nn/optimizers/shampoo.h:286-1048]()

## Configuring Optimizers

Optimizers are configured via JSON and created through the factory pattern. Each optimizer has specific hyperparameters that can be adjusted.

### Common Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `otype` | Type of optimizer ("Adam", "Novograd", "Shampoo") | Required |
| `learning_rate` | Base learning rate | 1e-3 |
| `epsilon` | Small constant for numerical stability | 1e-8 |
| `relative_decay` | Relative weight decay factor | 0.0 |
| `absolute_decay` | Absolute weight decay factor | 0.0 |

### Adam-specific Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `beta1` | Exponential decay rate for first moment | 0.9 |
| `beta2` | Exponential decay rate for second moment | 0.999 |

### Novograd-specific Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `beta1` | Exponential decay rate for first moment | 0.9 |
| `beta2` | Exponential decay rate for second moment | 0.999 |

### Shampoo-specific Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `beta1` | Exponential decay rate for first moment | 0.9 |
| `beta2` | Exponential decay rate for second moment | 0.99 |
| `beta3` | Exponential decay rate for matrix statistics | 0.9 |
| `beta_shampoo` | Exponential decay for Shampoo update | 0.9 |
| `identity` | Identity matrix strength | 0.01 |
| `cg_on_momentum` | Whether to compute statistics on momentum | true |
| `frobenius_normalization` | Whether to use Frobenius normalization | true |

Sources: [include/tiny-cuda-nn/optimizers/novograd.h:187-210](), [include/tiny-cuda-nn/optimizers/shampoo.h:893-941]()

## Implementation Details

### Optimizer Step Process

When an optimizer's `step` method is called, it updates the weights based on the provided gradients:

```mermaid
sequenceDiagram
    participant Trainer
    participant Optimizer
    participant CUDA as CUDA Kernels
    
    Trainer->>Optimizer: step(stream, loss_scale, weights_fp, weights, gradients)
    Optimizer->>CUDA: Launch kernels to compute moment updates
    CUDA-->>Optimizer: Updated moments
    Optimizer->>CUDA: Launch kernels to compute weight updates
    CUDA-->>Optimizer: Updated weights
    Optimizer-->>Trainer: Completed step
```

Sources: [include/tiny-cuda-nn/optimizers/novograd.h:121-164](), [include/tiny-cuda-nn/optimizers/shampoo.h:633-870]()

### Memory Management

Optimizers manage their own state memory, which is allocated based on the network size and structure:

1. **First Moments**: Store the exponentially decaying average of gradients
2. **Second Moments**: Store the exponentially decaying average of squared gradients
3. **Additional Buffers**: For intermediate computations

For matrix-based optimizers like Shampoo, additional matrix-structured memory is allocated for preconditioning.

Sources: [include/tiny-cuda-nn/optimizers/novograd.h:99-119](), [include/tiny-cuda-nn/optimizers/shampoo.h:323-432]()

## Extending with Custom Optimizers

To create a custom optimizer, implement the `Optimizer<T>` interface and provide implementations for all virtual methods. Key steps include:

1. Define optimizer state variables
2. Implement memory allocation in `allocate`
3. Implement the update rule in `step`
4. Provide serialization support
5. Register hyperparameter management

Sources: [include/tiny-cuda-nn/optimizer.h:40-63]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCUMENTATION.md](DOCUMENTATION.md)
- [README.md](README.md)
- [include/tiny-cuda-nn/config.h](include/tiny-cuda-nn/config.h)

</details>



## Purpose and Scope

This document covers the loss functions available in the tiny-cuda-nn library. Loss functions are a critical component of the training system as they quantify the difference between network predictions and target values, guiding the optimization process. For information about the overall training system, see [Training System](#5) and for details about optimizers that work alongside loss functions, see [Optimizers](#5.2).

## Overview of Loss Functions in tiny-cuda-nn

Loss functions in tiny-cuda-nn are implemented as templated C++ classes that conform to a common interface. They are used by the Trainer component to evaluate model performance and compute gradients during backpropagation.

```mermaid
graph TD
    subgraph "Loss Function System"
        Loss["Loss<T> Interface"]
        L1Loss["L1<T>"]
        L2Loss["L2<T>"]
        RelL1Loss["RelativeL1<T>"]
        RelL2Loss["RelativeL2<T>"]
        RelL2Lum["RelativeL2Luminance<T>"]
        MAPELoss["MAPE<T>"]
        SMAPELoss["SMAPE<T>"]
        CrossEntropyLoss["CrossEntropy<T>"]
        VarianceLoss["Variance<T>"]
        
        Loss --> L1Loss
        Loss --> L2Loss
        Loss --> RelL1Loss
        Loss --> RelL2Loss
        Loss --> RelL2Lum
        Loss --> MAPELoss
        Loss --> SMAPELoss
        Loss --> CrossEntropyLoss
        Loss --> VarianceLoss
    end

    subgraph "Training Pipeline"
        NetworkOutput["Network Output"]
        TargetValues["Target Values"]
        LossValue["Loss Value"]
        Gradients["Gradients"]
        Optimizer["Optimizer"]
        
        NetworkOutput --> |"forward()"| LossValue
        TargetValues --> |"forward()"| LossValue
        LossValue --> |"backward()"| Gradients
        Gradients --> Optimizer
    end

    Loss -.- |"Used in"| LossValue
```

Sources: [README.md:190-201](), [DOCUMENTATION.md:194-284](), [include/tiny-cuda-nn/config.h:46-64]()

## Integration with the Training System

Loss functions are instantiated as part of the training setup and are passed to the Trainer component along with the network and optimizer. The following diagram illustrates how loss functions are integrated into the training workflow:

```mermaid
sequenceDiagram
    participant User
    participant TrainableModel
    participant Trainer
    participant Network
    participant Loss
    participant Optimizer

    User->>TrainableModel: create_from_config()
    TrainableModel->>Loss: create_loss()
    TrainableModel->>Optimizer: create_optimizer()
    TrainableModel->>Network: create_network()
    TrainableModel->>Trainer: create_trainer(network, optimizer, loss)
    
    User->>Trainer: training_step(inputs, targets)
    Trainer->>Network: forward(inputs)
    Network-->>Trainer: predictions
    Trainer->>Loss: forward(predictions, targets)
    Loss-->>Trainer: loss_value
    Trainer->>Loss: backward(predictions, targets)
    Loss-->>Trainer: gradients
    Trainer->>Network: backward(gradients)
    Trainer->>Optimizer: step()
```

Sources: [include/tiny-cuda-nn/config.h:46-64](), [README.md:14-66]()

## Available Loss Functions

### L1 Loss

The standard L1 loss, also known as Mean Absolute Error (MAE), calculates the average absolute difference between predictions and targets.

**Mathematical formula**: `L = mean(|prediction - target|)`

**Configuration**:
```json
{
    "otype": "L1"
}
```

**Use case**: General purpose loss function, more robust to outliers than L2.

Sources: [DOCUMENTATION.md:196-204]()

### Relative L1 Loss

Similar to L1 loss, but normalized by the network prediction to give more weight to errors when predictions are small.

**Mathematical formula**: `L = mean(|prediction - target| / (|prediction| + epsilon))`

**Configuration**:
```json
{
    "otype": "RelativeL1"
}
```

**Use case**: When errors at small prediction values should be considered more significant.

Sources: [DOCUMENTATION.md:206-214]()

### Mean Absolute Percentage Error (MAPE)

Similar to Relative L1, but normalized by the target rather than the prediction.

**Mathematical formula**: `L = mean(|prediction - target| / (|target| + epsilon))`

**Configuration**:
```json
{
    "otype": "MAPE"
}
```

**Use case**: When the relative error compared to the target value is important.

Sources: [DOCUMENTATION.md:216-224]()

### Symmetric Mean Absolute Percentage Error (SMAPE)

A variant of MAPE that normalizes by the average of prediction and target, making it symmetric.

**Mathematical formula**: `L = mean(|prediction - target| / (0.5 * (|prediction| + |target|) + epsilon))`

**Configuration**:
```json
{
    "otype": "SMAPE"
}
```

**Use case**: When you want a symmetric relative error measure that treats over-predictions and under-predictions equally.

Sources: [DOCUMENTATION.md:226-234]()

### L2 Loss

The standard L2 loss, also known as Mean Squared Error (MSE), calculates the average squared difference between predictions and targets.

**Mathematical formula**: `L = mean((prediction - target)²)`

**Configuration**:
```json
{
    "otype": "L2"
}
```

**Use case**: General purpose loss function, particularly effective when larger errors should be penalized more heavily.

Sources: [DOCUMENTATION.md:236-244]()

### Relative L2 Loss

Similar to L2 loss, but normalized by the squared network prediction to give more weight to errors when predictions are small.

**Mathematical formula**: `L = mean((prediction - target)² / (prediction² + epsilon))`

**Configuration**:
```json
{
    "otype": "RelativeL2"
}
```

**Use case**: Used in Noise2Noise training and scenarios where relative squared error is more important than absolute.

Sources: [DOCUMENTATION.md:246-254]()

### Relative L2 Luminance Loss

A specialized version of Relative L2 for RGB predictions, normalizing by the luminance of the prediction.

**Mathematical formula**: `L = mean((prediction - target)² / (luminance(prediction) + epsilon))`

Where `luminance(rgb) = 0.299*r + 0.587*g + 0.114*b`

**Configuration**:
```json
{
    "otype": "RelativeL2Luminance"
}
```

**Use case**: For RGB image predictions, especially in Neural Radiance Caching as described by Müller et al. 2021.

Sources: [DOCUMENTATION.md:256-264]()

### Cross Entropy Loss

Standard cross entropy loss for classification tasks or when the network output represents a probability distribution.

**Mathematical formula**: `L = -mean(target * log(prediction))`

**Configuration**:
```json
{
    "otype": "CrossEntropy"
}
```

**Use case**: When the network output is a probability density function, common in classification tasks.

Sources: [DOCUMENTATION.md:266-274]()

### Variance Loss

Standard variance loss for when the network output represents a probability distribution.

**Mathematical formula**: `L = variance(prediction)`

**Configuration**:
```json
{
    "otype": "Variance"
}
```

**Use case**: When the network prediction is a PDF and minimizing its variance is desirable.

Sources: [DOCUMENTATION.md:276-284]()

## Usage Examples

Loss functions are specified in the JSON configuration when creating a trainable model. Here's an example of how to configure a model with an L2 loss:

```cpp
nlohmann::json config = {
    {"loss", {
        {"otype", "L2"}
    }},
    // Other configuration options like optimizer, encoding, network...
};

auto model = tcnn::create_from_config(n_input_dims, n_output_dims, config);
```

The loss function is automatically used during training steps:

```cpp
float loss_value;
model.trainer->training_step(training_batch_inputs, training_batch_targets, &loss_value);
```

Sources: [README.md:14-66](), [include/tiny-cuda-nn/config.h:53-63]()

## Loss Function Selection Guide

The following table provides guidance on which loss function to choose based on your use case:

| Loss Function | Best For | Special Considerations |
|---------------|----------|------------------------|
| L1 | General regression, robustness to outliers | Less sensitive to large errors than L2 |
| L2 | General regression, smoothness | Penalizes large errors more heavily |
| Relative L1 | When relative error matters, small predictions | Avoid when predictions can be close to zero |
| Relative L2 | Noise2Noise training, small predictions | Avoid when predictions can be close to zero |
| Relative L2 Luminance | RGB image predictions | Only applicable for 3-channel RGB output |
| MAPE | When percentage error relative to target matters | Target values should not be close to zero |
| SMAPE | When symmetric percentage error matters | More stable than MAPE when values are near zero |
| Cross Entropy | Classification, probability distributions | Network output should sum to 1 |
| Variance | Probability distribution optimization | Network output should be a valid PDF |

Sources: [DOCUMENTATION.md:194-284](), [README.md:190-201]()

## Implementation Details

Loss functions in tiny-cuda-nn follow a common template interface that requires implementing forward and backward operations. The loss functions are typically used with network_precision_t as the precision type.

```mermaid
classDiagram
    class Loss {
        <<Interface>>
        +forward(prediction, target, loss_output)
        +backward(prediction, target, gradient_output)
    }
    
    class L1Loss {
        +forward(prediction, target, loss_output)
        +backward(prediction, target, gradient_output)
    }
    
    class L2Loss {
        +forward(prediction, target, loss_output)
        +backward(prediction, target, gradient_output)
    }
    
    class RelativeL2Loss {
        +forward(prediction, target, loss_output)
        +backward(prediction, target, gradient_output)
    }
    
    Loss <|-- L1Loss
    Loss <|-- L2Loss
    Loss <|-- RelativeL2Loss
    Loss <|-- CrossEntropyLoss
    Loss <|-- VarianceLoss
    
    class TrainerClass {
        -loss: Loss<T>
        -optimizer: Optimizer<T>
        -network: Network<T>
        +training_step(inputs, targets, loss_output)
    }
    
    TrainerClass --> Loss : uses
```

Sources: [include/tiny-cuda-nn/config.h:46-64]()

## Summary

Loss functions play a crucial role in the tiny-cuda-nn training system, providing a measure of how well the network is performing and guiding the optimization process. The library offers a variety of loss functions suitable for different types of problems, from general regression tasks to specialized image processing applications.

When implementing a neural network solution with tiny-cuda-nn, selecting the appropriate loss function can significantly impact training quality and convergence speed. The JSON configuration system makes it easy to experiment with different loss functions without modifying code.

---

# Page: API & Integration

# API & Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCUMENTATION.md](DOCUMENTATION.md)
- [README.md](README.md)
- [bindings/torch/tinycudann/bindings.cpp](bindings/torch/tinycudann/bindings.cpp)
- [include/tiny-cuda-nn/config.h](include/tiny-cuda-nn/config.h)
- [include/tiny-cuda-nn/cpp_api.h](include/tiny-cuda-nn/cpp_api.h)
- [src/cpp_api.cu](src/cpp_api.cu)

</details>



This document details the integration points and API interfaces for Tiny-CUDA-NN, explaining how to use the library in your applications. It covers the C++ API, PyTorch integration, and JSON configuration system. For information about the specific components like networks, encodings, and optimizers that you can use through these APIs, see [Core Systems](#2) and [Neural Networks](#3).

## Overview

Tiny-CUDA-NN offers three primary methods of integration:

1. **C++ API** - Direct integration with C++ applications through a clean interface
2. **PyTorch Bindings** - Integration with Python via PyTorch for machine learning workflows
3. **JSON Configuration** - A declarative approach to create networks and training systems

```mermaid
graph TD
    subgraph "Integration Options"
        CPPAPI["C++ API"]
        PyTorch["PyTorch Bindings"]
        JSON["JSON Configuration"]
    end
    
    subgraph "Core Library"
        Network["Neural Networks"]
        Encoding["Input Encodings"]
        Training["Training System"]
    end
    
    CPPAPI --> Network
    CPPAPI --> Encoding
    CPPAPI --> Training
    
    PyTorch --> CPPAPI
    JSON --> CPPAPI
    
    subgraph "Applications"
        CppApp["C++ Applications"]
        PythonApp["Python Applications"]
        Sample["Sample Applications"]
    end
    
    CPPAPI --> CppApp
    PyTorch --> PythonApp
    JSON --> Sample
```

Sources: [README.md:12-66](). [include/tiny-cuda-nn/config.h:1-64]()

## C++ API

The C++ API provides a direct interface to Tiny-CUDA-NN's functionality through a simple object-oriented design.

### Module Interface

The core of the C++ API is the `Module` class, which provides a unified interface for all differentiable components (networks and encodings):

```mermaid
classDiagram
    class Module {
        <<interface>>
        +inference(stream, n_elements, input, output, params)
        +forward(stream, n_elements, input, output, params, prepare_input_gradients)
        +backward(stream, ctx, n_elements, dL_dinput, dL_doutput, dL_dparams, input, output, params)
        +n_input_dims()
        +n_output_dims()
        +n_params()
        +param_precision()
        +output_precision()
        +initialize_params(seed, params_full_precision, scale)
        +hyperparams()
        +name()
    }
    
    class DifferentiableObject {
        -model
        +inference()
        +forward()
        +backward()
    }
    
    Module <|-- DifferentiableObject
    
    class Context {
        +ctx
    }
```

Sources: [include/tiny-cuda-nn/cpp_api.h:86-111](). [src/cpp_api.cu:65-144]()

### Creating Components

The API provides factory functions to create networks and encodings:

```mermaid
graph LR
    subgraph "Factory Functions"
        CreateNetwork["create_network(...)"]
        CreateNetworkWithEncoding["create_network_with_input_encoding(...)"]
        CreateEncoding["create_encoding(...)"]
    end
    
    subgraph "Returned Modules"
        Network["Network Module"]
        NetworkWithEncoding["NetworkWithInputEncoding Module"]
        Encoding["Encoding Module"]
    end
    
    CreateNetwork --> Network
    CreateNetworkWithEncoding --> NetworkWithEncoding
    CreateEncoding --> Encoding
```

Sources: [include/tiny-cuda-nn/cpp_api.h:113-115](). [src/cpp_api.cu:147-165]()

### Usage Example

The API is designed to be simple to use:

1. Create a model using factory functions
2. Initialize parameters 
3. Perform inference or training using the Module interface

```
// Example workflow (not actual code)
1. Create a model with `create_network_with_input_encoding()`
2. Initialize parameters
3. For inference: call `model->inference()`
4. For training:
   a. Forward pass with `model->forward()`
   b. Compute loss
   c. Backward pass with `model->backward()`
   d. Update parameters
```

Sources: [README.md:15-66]()

## PyTorch Integration

The PyTorch extension provides a bridge between Tiny-CUDA-NN's high-performance CUDA implementations and Python's user-friendly ecosystem.

### Architecture

The PyTorch integration wraps the C++ API through pybind11, exposing it as a PyTorch extension:

```mermaid
graph TD
    subgraph "PyTorch Python Layer"
        PythonModules["Python Module Classes"]
        TorchInterface["PyTorch Interface"]
        Autograd["PyTorch Autograd Function"]
    end
    
    subgraph "C++ Binding Layer"
        PyBindModule["Module Class (CPP)"]
        BindingFunctions["Factory Functions"]
        TensorConversion["Tensor Conversion Logic"]
    end
    
    subgraph "Tiny-CUDA-NN Core"
        CPP_API["C++ API"]
        CoreLibrary["Core Library Functions"]
    end
    
    PythonModules --> TorchInterface
    TorchInterface --> Autograd
    Autograd --> PyBindModule
    PyBindModule --> BindingFunctions
    BindingFunctions --> CPP_API
    PyBindModule --> TensorConversion
    CPP_API --> CoreLibrary
```

Sources: [bindings/torch/tinycudann/bindings.cpp:75-266](). [README.md:125-144]()

### Using the PyTorch Extension

The PyTorch extension exposes three main module types:

1. **NetworkWithInputEncoding** - Combined network and encoding
2. **Network** - Just the neural network component
3. **Encoding** - Just the encoding component

Example usage pattern:

```
# Option 1: Efficient combined encoding and network
model = tcnn.NetworkWithInputEncoding(
    n_input_dims, n_output_dims,
    encoding_config, network_config
)

# Option 2: Separate components
encoding = tcnn.Encoding(n_input_dims, encoding_config)
network = tcnn.Network(encoding.n_output_dims, n_output_dims, network_config)
model = torch.nn.Sequential(encoding, network)
```

Sources: [README.md:146-166]()

### Implementation Details

The bindings handle tensor conversion between PyTorch and Tiny-CUDA-NN formats, manage CUDA streams and contexts, and implement PyTorch's autograd interface for backpropagation:

```mermaid
graph TB
    subgraph "PyTorch Forward Pass"
        Input["PyTorch Input Tensor"]
        Params["PyTorch Parameters"]
        CTX["PyTorch Context"]
        Output["PyTorch Output Tensor"]
    end
    
    subgraph "Binding Layer"
        fwd["Module::fwd()"]
        CheckInput["Check Input Validity"]
        Convert["Convert Tensors"]
        CPPForward["Call C++ forward"]
    end
    
    subgraph "PyTorch Backward Pass"
        dL_doutput["Output Gradient"]
        dL_dinput["Input Gradient"]
        dL_dparams["Parameter Gradient"]
    end
    
    subgraph "Binding Layer Backward"
        bwd["Module::bwd()"]
        CheckContext["Check Context Validity"]
        ConvertGrad["Convert Gradient Tensors"]
        CPPBackward["Call C++ backward"]
    end
    
    Input --> CheckInput
    Params --> CheckInput
    CheckInput --> Convert
    Convert --> CPPForward
    CPPForward --> CTX
    CPPForward --> Output
    
    dL_doutput --> CheckContext
    CTX --> CheckContext
    CheckContext --> ConvertGrad
    ConvertGrad --> CPPBackward
    CPPBackward --> dL_dinput
    CPPBackward --> dL_dparams
```

Sources: [bindings/torch/tinycudann/bindings.cpp:112-242]()

## JSON Configuration

Tiny-CUDA-NN includes a JSON-based configuration system that allows creating complex network architectures and training pipelines declaratively.

### Configuration Structure

The JSON configuration follows a component-based structure:

```mermaid
graph TD
    subgraph "JSON Configuration"
        Root["Root Configuration"]
        Loss["Loss Configuration"]
        Optimizer["Optimizer Configuration"]
        Encoding["Encoding Configuration"]
        Network["Network Configuration"]
    end
    
    Root --> Loss
    Root --> Optimizer
    Root --> Encoding
    Root --> Network
    
    subgraph "Created Components"
        LossObj["Loss Object"]
        OptimizerObj["Optimizer Object"]
        EncodingObj["Encoding Object"]
        NetworkObj["Network Object"]
        TrainerObj["Trainer Object"]
    end
    
    Loss --> LossObj
    Optimizer --> OptimizerObj
    Encoding --> EncodingObj
    Network --> NetworkObj
    
    EncodingObj --> CombinedNetwork["NetworkWithInputEncoding"]
    NetworkObj --> CombinedNetwork
    
    CombinedNetwork --> TrainerObj
    OptimizerObj --> TrainerObj
    LossObj --> TrainerObj
```

Sources: [include/tiny-cuda-nn/config.h:53-63](). [README.md:18-42]()

### Example Configuration

A typical configuration for a neural network with input encoding looks like:

```json
{
  "loss": {
    "otype": "L2"
  },
  "optimizer": {
    "otype": "Adam",
    "learning_rate": 1e-3
  },
  "encoding": {
    "otype": "HashGrid",
    "n_levels": 16,
    "n_features_per_level": 2,
    "log2_hashmap_size": 19,
    "base_resolution": 16,
    "per_level_scale": 2.0
  },
  "network": {
    "otype": "FullyFusedMLP",
    "activation": "ReLU",
    "output_activation": "None",
    "n_neurons": 64,
    "n_hidden_layers": 2
  }
}
```

Sources: [README.md:19-42](). [DOCUMENTATION.md:1-100]()

### From Configuration to Runtime

The configuration is processed through the `create_from_config` function, which instantiates all necessary components:

```mermaid
graph LR
    subgraph "Configuration Process"
        JSON["JSON Config"]
        Parse["Parse Configuration"]
        CreateLoss["Create Loss"]
        CreateOptimizer["Create Optimizer"]
        CreateNetwork["Create Network with Encoding"]
        CreateTrainer["Create Trainer"]
        ReturnModel["Return Trainable Model"]
    end
    
    JSON --> Parse
    Parse --> CreateLoss
    Parse --> CreateOptimizer
    Parse --> CreateNetwork
    CreateLoss --> CreateTrainer
    CreateOptimizer --> CreateTrainer
    CreateNetwork --> CreateTrainer
    CreateTrainer --> ReturnModel
```

Sources: [include/tiny-cuda-nn/config.h:53-63]()

## Integration Workflows

The following diagram illustrates the typical workflows when integrating Tiny-CUDA-NN into applications:

```mermaid
graph TD
    subgraph "C++ Integration"
        CppConfig["JSON Config"]
        CreateModel["create_from_config()"]
        CppTraining["Training Loop"]
        CppInference["Inference"]
    end
    
    subgraph "PyTorch Integration"
        PyConfig["Python Dict/JSON"]
        PyModel["tcnn.NetworkWithInputEncoding"]
        PyTraining["PyTorch Training Loop"]
        PyInference["PyTorch Inference"]
    end
    
    subgraph "Sample Application"
        SampleConfig["Config File"]
        LoadConfig["Load Config"]
        SampleModel["Create Model"]
        SampleRun["Run Sample"]
    end
    
    CppConfig --> CreateModel
    CreateModel --> CppTraining
    CppTraining --> CppInference
    
    PyConfig --> PyModel
    PyModel --> PyTraining
    PyTraining --> PyInference
    
    SampleConfig --> LoadConfig
    LoadConfig --> SampleModel
    SampleModel --> SampleRun
```

Sources: [README.md:69-80](). [README.md:146-166]()

## Performance Considerations

When integrating Tiny-CUDA-NN, consider these performance factors:

1. **Batch Size** - Processing in multiples of `BATCH_SIZE_GRANULARITY` (typically 128) is most efficient
2. **PyTorch Overhead** - The PyTorch bindings introduce some overhead, especially with small batch sizes
3. **Precision** - Half-precision (FP16) operations are faster but may reduce accuracy
4. **GPU Memory** - The fully fused MLP requires significant shared memory

Sources: [README.md:48-66](). [README.md:130-133]()

## API Reference

### C++ API Key Functions

| Function | Description |
|----------|-------------|
| `create_network(...)` | Creates a neural network without encoding |
| `create_network_with_input_encoding(...)` | Creates a neural network with input encoding |
| `create_encoding(...)` | Creates an input encoding |
| `batch_size_granularity()` | Returns the recommended batch size multiple |
| `free_temporary_memory()` | Frees GPU memory arenas |

Sources: [include/tiny-cuda-nn/cpp_api.h:113-115](). [src/cpp_api.cu:41-45]()

### PyTorch API Key Classes

| Class | Description |
|-------|-------------|
| `NetworkWithInputEncoding` | Combined network and encoding (fastest) |
| `Network` | Neural network without encoding |
| `Encoding` | Input encoding only |

Sources: [README.md:146-166](). [bindings/torch/tinycudann/bindings.cpp:282-336]()

---

# Page: JSON Configuration

# JSON Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCUMENTATION.md](DOCUMENTATION.md)
- [README.md](README.md)
- [include/tiny-cuda-nn/common.h](include/tiny-cuda-nn/common.h)
- [include/tiny-cuda-nn/config.h](include/tiny-cuda-nn/config.h)
- [include/tiny-cuda-nn/gpu_memory.h](include/tiny-cuda-nn/gpu_memory.h)
- [include/tiny-cuda-nn/multi_stream.h](include/tiny-cuda-nn/multi_stream.h)

</details>



The JSON Configuration system in tiny-cuda-nn provides a flexible method to configure neural networks, encodings, optimizers, and loss functions through a consistent JSON interface. This approach enables rapid experimentation without modifying code and simplifies integration with various applications.

## Purpose and Scope

This document explains how to use the JSON Configuration system to create fully-configured neural network models for training and inference. It covers:
- The structure and processing of JSON configurations
- How configurations map to code entities
- Available configuration options for all components
- Advanced usage patterns and composition

For information about the direct C++ API, see [C++ API](#6.2). For information about PyTorch bindings, see [PyTorch Integration](#6.3).

## Configuration Structure and Processing

### Configuration to Code Flow

```mermaid
graph TD
    JSONConfig["JSON Configuration"] --> Parser["create_from_config()"]
    Parser --> TrainableModel["TrainableModel struct"]
    
    subgraph "TrainableModel Components"
        Loss["std::shared_ptr<Loss>"]
        Optimizer["std::shared_ptr<Optimizer>"]
        Network["std::shared_ptr<NetworkWithInputEncoding>"]
        Trainer["std::shared_ptr<Trainer>"]
    end
    
    TrainableModel --> Loss
    TrainableModel --> Optimizer
    TrainableModel --> Network
    TrainableModel --> Trainer
    
    subgraph "Usage"
        Network --> UseNetwork["network->inference()"]
        Trainer --> UseTrainer["trainer->training_step()"]
    end
```

Sources: [include/tiny-cuda-nn/config.h:53-63]()

### JSON Structure to Component Creation

```mermaid
graph TD
    JSON["JSON Configuration"] --> LossConfig["loss: {...}"]
    JSON --> OptimizerConfig["optimizer: {...}"]
    JSON --> EncodingConfig["encoding: {...}"]
    JSON --> NetworkConfig["network: {...}"]
    
    LossConfig --> CreateLoss["create_loss<network_precision_t>()"]
    OptimizerConfig --> CreateOptimizer["create_optimizer<network_precision_t>()"]
    
    EncodingConfig --> CreateEncoding["Encoding Constructor"]
    NetworkConfig --> CreateNetwork["Network Constructor"]
    
    CreateEncoding --> EncodingObj["Encoding Object"]
    CreateNetwork --> NetworkObj["Network Object"]
    
    EncodingObj --> CreateNetworkWithEncoding["NetworkWithInputEncoding Constructor"]
    NetworkObj --> CreateNetworkWithEncoding
    
    CreateNetworkWithEncoding --> NetworkWithEncoding["NetworkWithInputEncoding Object"]
    
    CreateLoss --> LossObj["Loss Object"]
    CreateOptimizer --> OptimizerObj["Optimizer Object"]
    
    LossObj --> CreateTrainer["Trainer Constructor"]
    OptimizerObj --> CreateTrainer
    NetworkWithEncoding --> CreateTrainer
    
    CreateTrainer --> TrainerObj["Trainer Object"]
```

Sources: [include/tiny-cuda-nn/config.h:53-63](), [README.md:15-42]()

## Basic Usage

The `create_from_config` function transforms a JSON configuration into a fully assembled model:

```cpp
// Configure the model with JSON
nlohmann::json config = {
    {"loss", {
        {"otype", "L2"}
    }},
    {"optimizer", {
        {"otype", "Adam"},
        {"learning_rate", 1e-3}
    }},
    {"encoding", {
        {"otype", "HashGrid"},
        {"n_levels", 16},
        {"n_features_per_level", 2},
        {"log2_hashmap_size", 19},
        {"base_resolution", 16},
        {"per_level_scale", 2.0}
    }},
    {"network", {
        {"otype", "FullyFusedMLP"},
        {"activation", "ReLU"},
        {"output_activation", "None"},
        {"n_neurons", 64},
        {"n_hidden_layers", 2}
    }}
};

// Create model with configured components
auto model = tcnn::create_from_config(n_input_dims, n_output_dims, config);

// Use the model
model.trainer->training_step(training_batch_inputs, training_batch_targets, &loss);
model.network->inference(inference_inputs, inference_outputs);
```

Sources: [README.md:15-66](), [include/tiny-cuda-nn/config.h:53-63]()

### TrainableModel Structure

The `create_from_config` function returns a `TrainableModel` struct containing these components:

| Component | Type | Description |
|-----------|------|-------------|
| loss | `std::shared_ptr<Loss<network_precision_t>>` | Loss function for training |
| optimizer | `std::shared_ptr<Optimizer<network_precision_t>>` | Optimizer for parameter updates |
| network | `std::shared_ptr<NetworkWithInputEncoding<network_precision_t>>` | Neural network with input encoding |
| trainer | `std::shared_ptr<Trainer<float, network_precision_t, network_precision_t>>` | Trainer that orchestrates training |

Sources: [include/tiny-cuda-nn/config.h:46-51]()

## Component Configuration

Every component requires an `otype` field specifying its type, followed by component-specific parameters.

### Networks

#### FullyFusedMLP

A highly optimized MLP implementation with restrictions on hidden layer sizes.

```json
{
    "otype": "FullyFusedMLP",    // Component type
    "activation": "ReLU",        // Activation function for hidden layers
    "output_activation": "None", // Activation function for output layer
    "n_neurons": 128,            // Neurons per hidden layer (16, 32, 64, or 128 only)
    "n_hidden_layers": 5         // Number of hidden layers
}
```

Sources: [DOCUMENTATION.md:31-44](), [README.md:177-178]()

#### CutlassMLP

More flexible MLP implementation that supports arbitrary layer sizes.

```json
{
    "otype": "CutlassMLP",       // Component type
    "activation": "ReLU",        // Activation function for hidden layers
    "output_activation": "None", // Activation function for output layer
    "n_neurons": 128,            // Neurons per hidden layer (any size supported)
    "n_hidden_layers": 5         // Number of hidden layers
}
```

Sources: [DOCUMENTATION.md:50-57](), [README.md:179]()

### Encodings

```mermaid
graph TD
    subgraph "JSON Configuration to Encoding Types"
        GridJSON["encoding: { otype: 'Grid', ... }"] --> GridEncoding["GridEncoding"]
        FreqJSON["encoding: { otype: 'Frequency', ... }"] --> FrequencyEncoding["FrequencyEncoding"]
        OneBlobJSON["encoding: { otype: 'OneBlob', ... }"] --> OneBlobEncoding["OneBlobEncoding"]
        CompositeJSON["encoding: { otype: 'Composite', ... }"] --> CompositeEncoding["CompositeEncoding"]
    end
    
    subgraph "Implementation Hierarchy"
        DiffObject["DifferentiableObject"]
        Encoding["Encoding (abstract)"]
        DiffObject --> Encoding
        Encoding --> GridEnc["GridEncoding"]
        Encoding --> FreqEnc["FrequencyEncoding"]
        Encoding --> BlobEnc["OneBlobEncoding"]
        Encoding --> CompEnc["CompositeEncoding"]
    end
```

Sources: [README.md:180-188](), [DOCUMENTATION.md:60-191]()

#### Grid Encoding

Multiresolution grid encoding used in Instant Neural Graphics Primitives.

```json
{
    "otype": "Grid",             // Component type
    "type": "Hash",              // Storage type: "Hash", "Tiled", or "Dense"
    "n_levels": 16,              // Number of resolution levels
    "n_features_per_level": 2,   // Features stored per grid point
    "log2_hashmap_size": 19,     // Log2 of hash table size (for "Hash" type)
    "base_resolution": 16,       // Resolution of coarsest level
    "per_level_scale": 2.0,      // Growth factor between levels
    "interpolation": "Linear"    // Interpolation: "Nearest", "Linear", "Smoothstep"
}
```

Sources: [DOCUMENTATION.md:112-135](), [README.md:184]()

#### Frequency Encoding

Sinusoidal encoding from NeRF that works well for inputs with high dynamic range.

```json
{
    "otype": "Frequency",        // Component type
    "n_frequencies": 12          // Number of frequency bands per dimension
}
```

Sources: [DOCUMENTATION.md:98-102](), [README.md:183]()

#### OneBlob Encoding

Encoding that assigns input to bins with smooth interpolation.

```json
{
    "otype": "OneBlob",          // Component type
    "n_bins": 16                 // Number of bins per encoded dimension
}
```

Sources: [DOCUMENTATION.md:156-159](), [README.md:186]()

#### Composite Encoding

Combines multiple encodings for different input dimensions.

```json
{
    "otype": "Composite",
    "nested": [
        {
            "n_dims_to_encode": 3,   // Encode first 3 dimensions with this
            "otype": "TriangleWave",
            "n_frequencies": 12
        },
        {
            "n_dims_to_encode": 5,   // Encode next 5 dimensions with this
            "otype": "OneBlob",
            "n_bins": 4
        },
        {
            "otype": "Identity"      // Encode remaining dimensions with identity
        }
    ]
}
```

Sources: [DOCUMENTATION.md:65-86](), [README.md:182]()

### Losses

```mermaid
graph TD
    subgraph "JSON Config to Loss Implementation"
        L1JSON["loss: { otype: 'L1' }"] --> L1Loss["L1Loss"]
        L2JSON["loss: { otype: 'L2' }"] --> L2Loss["L2Loss"]
        RelL2JSON["loss: { otype: 'RelativeL2' }"] --> RelL2Loss["RelativeL2Loss"]
        CrossEntJSON["loss: { otype: 'CrossEntropy' }"] --> CrossEntLoss["CrossEntropyLoss"]
    end
    
    subgraph "Usage in Training"
        Loss["Loss<T>"] --> ForwardFn["forward()"]
        Loss --> BackwardFn["backward()"]
        ForwardFn --> LossVal["Loss Value"]
        BackwardFn --> Gradients["Gradients"]
    end
```

Sources: [DOCUMENTATION.md:194-284](), [README.md:190-200]()

#### L1 Loss

Standard L1 loss.

```json
{
    "otype": "L1"                // Component type
}
```

Sources: [DOCUMENTATION.md:200-203](), [README.md:192-193]()

#### L2 Loss

Standard L2 loss.

```json
{
    "otype": "L2"                // Component type
}
```

Sources: [DOCUMENTATION.md:238-243](), [README.md:196-197]()

#### Relative L2 Loss

L2 loss normalized by the network prediction.

```json
{
    "otype": "RelativeL2"        // Component type
}
```

Sources: [DOCUMENTATION.md:248-253](), [README.md:197]()

#### Cross Entropy Loss

For probability distributions.

```json
{
    "otype": "CrossEntropy"      // Component type
}
```

Sources: [DOCUMENTATION.md:267-273](), [README.md:199]()

### Optimizers

```mermaid
graph TD
    subgraph "JSON Config to Optimizer Implementation"
        AdamJSON["optimizer: { otype: 'Adam', ... }"] --> AdamOpt["AdamOptimizer"]
        SGDJSON["optimizer: { otype: 'SGD', ... }"] --> SGDOpt["SGDOptimizer"]
        ShampooJSON["optimizer: { otype: 'Shampoo', ... }"] --> ShampooOpt["ShampooOptimizer"]
        MetaJSON["optimizer: { otype: 'Lookahead', ... }"] --> MetaOpt["LookaheadOptimizer"]
    end
    
    subgraph "Meta-Optimizers"
        MetaOpt --> NestedOpt["nested: { otype: 'Adam', ... }"]
        NestedOpt --> AdamOpt
    end
    
    subgraph "Optimizer Interface"
        Optimizer["Optimizer<T>"] --> StepFn["step()"]
        Optimizer --> LearningRateFn["learning_rate()"]
        Optimizer --> SetLearningRateFn["set_learning_rate()"]
    end
```

Sources: [DOCUMENTATION.md:287-449](), [README.md:202-213]()

#### Adam

Implementation of Adam optimizer with AdaBound option.

```json
{
    "otype": "Adam",             // Component type
    "learning_rate": 1e-3,       // Learning rate
    "beta1": 0.9,                // Exponential decay rate for first moment
    "beta2": 0.999,              // Exponential decay rate for second moment
    "epsilon": 1e-8,             // Small constant for numerical stability
    "l2_reg": 1e-8,              // L2 regularization strength
    "relative_decay": 0,         // Percentage of weights lost per step
    "absolute_decay": 0,         // Amount of weights lost per step
    "adabound": false            // Whether to enable AdaBound
}
```

Sources: [DOCUMENTATION.md:294-306](), [README.md:204]()

#### SGD

Standard stochastic gradient descent.

```json
{
    "otype": "SGD",              // Component type
    "learning_rate": 1e-3,       // Learning rate
    "l2_reg": 1e-8               // L2 regularization strength
}
```

Sources: [DOCUMENTATION.md:329-333](), [README.md:206]()

#### Meta-Optimizers

Tiny-cuda-nn supports meta-optimizers that modify the behavior of other optimizers:

```json
{
    "otype": "Lookahead",        // Meta-optimizer type
    "alpha": 0.5,                // Fraction of lookahead distance
    "n_steps": 16,               // Steps between lookahead updates
    "nested": {                  // Nested optimizer
        "otype": "Adam",
        "learning_rate": 1e-3
    }
}
```

Sources: [DOCUMENTATION.md:438-448](), [README.md:209-213]()

## Implementation Details

The JSON configuration system is implemented in [include/tiny-cuda-nn/config.h]() with the `create_from_config` function:

```cpp
inline TrainableModel create_from_config(
    uint32_t n_input_dims,
    uint32_t n_output_dims,
    json config
) {
    std::shared_ptr<Loss<network_precision_t>> loss{
        create_loss<network_precision_t>(config.value("loss", json::object()))
    };
    
    std::shared_ptr<Optimizer<network_precision_t>> optimizer{
        create_optimizer<network_precision_t>(config.value("optimizer", json::object()))
    };
    
    auto network = std::make_shared<NetworkWithInputEncoding<network_precision_t>>(
        n_input_dims, 
        n_output_dims, 
        config.value("encoding", json::object()), 
        config.value("network", json::object())
    );
    
    auto trainer = std::make_shared<Trainer<float, network_precision_t, network_precision_t>>(
        network, 
        optimizer, 
        loss
    );
    
    return {loss, optimizer, network, trainer};
}
```

Sources: [include/tiny-cuda-nn/config.h:53-63]()

### Factory Pattern

The configuration system uses a factory pattern to create components based on the `otype` field. Each component type has corresponding factory functions, like `create_loss`, `create_optimizer`, and constructors that take JSON configuration.

## Advanced Usage

### Training and Inference Example

```cpp
// Create model from JSON configuration
auto model = tcnn::create_from_config(n_input_dims, n_output_dims, config);

// Training loop
for (int i = 0; i < n_training_steps; ++i) {
    // Prepare training batch
    generate_training_batch(&training_batch_inputs, &training_batch_targets);

    // Single training step
    float loss;
    model.trainer->training_step(training_batch_inputs, training_batch_targets, &loss);
}

// Inference
model.network->inference(inference_inputs, inference_outputs);
```

Sources: [README.md:52-65]()

### Image Learning Example

The JSON configuration system is used in the example application for learning a 2D image:

```bash
./build/mlp_learning_an_image data/images/albert.jpg data/config_hash.json
```

The `data/config_hash.json` contains a configuration with a hash grid encoding and fully fused MLP, which is particularly effective for spatial data.

Sources: [README.md:73-79]()

### Best Practices

- Start with simpler configurations and add complexity as needed
- Use `FullyFusedMLP` for networks with 16, 32, 64, or 128 neurons per layer
- Use `CutlassMLP` for larger networks or when tensor cores aren't available
- Choose encoding based on input characteristics:
  - `Grid` for spatial data
  - `Frequency` for high dynamic range inputs
  - `OneBlob` for limited range inputs with less aliasing
  - `Composite` to combine encodings for different input dimensions
- Refer to [DOCUMENTATION.md]() for detailed parameter descriptions

Sources: [README.md:175-188](), [DOCUMENTATION.md:1-450]()

## Integration with Other Systems

The JSON configuration system serves as a foundation for both the C++ API and the PyTorch integration. The same JSON structure can be used across different interfaces:

```mermaid
graph TD
    JSONConfig["JSON Configuration"] --> CPPAPI["C++ API"]
    JSONConfig --> TorchAPI["PyTorch Bindings"]
    JSONConfig --> SampleApps["Sample Applications"]
    
    subgraph "Configuration Types"
        NetworkConfig["Network Configuration"]
        EncodingConfig["Encoding Configuration"]
        OptimizerConfig["Optimizer Configuration"]
        LossConfig["Loss Configuration"]
    end
    
    JSONConfig --> NetworkConfig
    JSONConfig --> EncodingConfig
    JSONConfig --> OptimizerConfig
    JSONConfig --> LossConfig
```

Sources: [README.md:124-166]()

For PyTorch integration, the same configuration can be used with the `tinycudann` module:

```python
import tinycudann as tcnn
import json

with open("config.json") as f:
    config = json.load(f)

# Create a combined encoding+network model
model = tcnn.NetworkWithInputEncoding(
    n_input_dims, n_output_dims,
    config["encoding"], config["network"]
)
```

Sources: [README.md:146-164]()

---

# Page: C++ API

# C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/torch/tinycudann/bindings.cpp](bindings/torch/tinycudann/bindings.cpp)
- [include/tiny-cuda-nn/cpp_api.h](include/tiny-cuda-nn/cpp_api.h)
- [src/cpp_api.cu](src/cpp_api.cu)

</details>



The C++ API in Tiny-CUDA-NN provides an interface for non-CUDA C++ programs to utilize the library's neural network and encoding capabilities. This documentation covers the core components, usage patterns, and integration approaches for the C++ API. For information about PyTorch integration, see [PyTorch Integration](#6.3).

## Overview

The C++ API serves as a bridge between standard C++ applications and Tiny-CUDA-NN's CUDA-accelerated neural network functionality. It encapsulates the complexity of GPU memory management and CUDA kernel execution while providing a clean interface for creating, training, and using neural networks and encodings.

```mermaid
graph TD
    subgraph "C++ Application"
        App["User Application"]
        JSONConfig["JSON Configuration"]
    end
    
    subgraph "C++ API Layer"
        CPPModule["Module Interface"]
        Context["Context Object"]
        CreateFunctions["Factory Functions"]
        Utilities["Utility Functions"]
    end
    
    subgraph "Core Library"
        CoreObjects["DifferentiableObjects"]
        Networks["Neural Networks"]
        Encodings["Input Encodings"]
        GPUMemory["GPU Memory Management"]
    end
    
    App --> JSONConfig
    App --> CPPModule
    App --> CreateFunctions
    App --> Utilities
    
    CPPModule --> CoreObjects
    CreateFunctions --> Networks
    CreateFunctions --> Encodings
    Context --> CoreObjects
    
    CoreObjects --> GPUMemory
```

Sources: [include/tiny-cuda-nn/cpp_api.h:30-117](), [src/cpp_api.cu:30-167]()

## Core Components

### Module Interface

The `Module` class serves as the primary interface for interacting with neural networks and encodings. It provides methods for forward and backward passes, parameter management, and querying properties of the underlying model.

```mermaid
classDiagram
    class Module {
        +inference(stream, n_elements, input, output, params)
        +forward(stream, n_elements, input, output, params, prepare_input_gradients)
        +backward(stream, ctx, n_elements, dL_dinput, dL_doutput, dL_dparams, input, output, params)
        +backward_backward_input(stream, ctx, n_elements, dL_ddLdinput, input, dL_doutput, dL_dparams, dL_ddLdoutput, dL_dinput, params)
        +n_input_dims()
        +n_output_dims()
        +output_precision()
        +n_params()
        +param_precision()
        +initialize_params(seed, params_full_precision, scale)
        +hyperparams()
        +name()
    }
    
    class DifferentiableObject {
        -model: tcnn::DifferentiableObject
        +inference(stream, n_elements, input, output, params)
        +forward(stream, n_elements, input, output, params, prepare_input_gradients)
        +backward(stream, ctx, n_elements, dL_dinput, dL_doutput, dL_dparams, input, output, params)
    }
    
    Module <|-- DifferentiableObject
```

Sources: [include/tiny-cuda-nn/cpp_api.h:86-111](), [src/cpp_api.cu:65-144]()

### Context

The `Context` class encapsulates the state information that needs to be passed between forward and backward operations. It effectively stores the computational graph needed for gradient computation.

```mermaid
graph TD
    subgraph "Forward Operation"
        Input["Input Data"]
        Forward["forward()"]
        Output["Output Data"]
        CTX["Context Object"]
    end
    
    subgraph "Backward Operation"
        Gradients["Output Gradients"]
        Backward["backward()"]
        InputGrads["Input Gradients"]
        ParamGrads["Parameter Gradients"]
    end
    
    Input --> Forward
    Forward --> Output
    Forward --> CTX
    
    Gradients --> Backward
    CTX --> Backward
    Backward --> InputGrads
    Backward --> ParamGrads
```

Sources: [include/tiny-cuda-nn/cpp_api.h:40-48](), [include/tiny-cuda-nn/cpp_api.h:82-84]()

## Using the C++ API

### Creating Models

The API provides factory functions to create different types of models:

| Function | Description | Source |
|----------|-------------|--------|
| `create_network_with_input_encoding` | Creates a network with an input encoding | [include/tiny-cuda-nn/cpp_api.h:113]() |
| `create_network` | Creates a standalone neural network | [include/tiny-cuda-nn/cpp_api.h:114]() |
| `create_encoding` | Creates a standalone encoding | [include/tiny-cuda-nn/cpp_api.h:115]() |

These functions accept JSON configurations to specify the model architecture and hyperparameters. For more details on JSON configuration, see [JSON Configuration](#6.1).

Sources: [src/cpp_api.cu:147-165]()

### Execution Flow

The typical execution flow involves:

1. Creating a model using one of the factory functions
2. Initializing parameters
3. Running forward passes (with optional context for backward passes)
4. Running backward passes using the context from the forward pass

```mermaid
sequenceDiagram
    participant Application
    participant Module
    participant CoreLibrary
    
    Application->>Module: create_network(...) or create_encoding(...)
    Module->>CoreLibrary: Create internal representation
    CoreLibrary-->>Module: Return model instance
    Module-->>Application: Return wrapped model
    
    Application->>Module: initialize_params(seed, params_ptr)
    Module->>CoreLibrary: Initialize parameters
    
    Note over Application,CoreLibrary: Training Loop
    
    Application->>Module: forward(input, output, params)
    Module->>CoreLibrary: Execute forward pass
    CoreLibrary-->>Module: Return results and context
    Module-->>Application: Return context and output tensor
    
    Application->>Module: backward(ctx, input, output, dL_doutput)
    Module->>CoreLibrary: Execute backward pass
    CoreLibrary-->>Module: Return gradients
    Module-->>Application: Return input and parameter gradients
```

Sources: [src/cpp_api.cu:72-109](), [src/cpp_api.cu:112-127]()

### Precision Control

The API supports both single precision (FP32) and half precision (FP16) for parameters and computations:

```mermaid
graph TD
    subgraph "Precision Options"
        FP32["Precision::Fp32"]
        FP16["Precision::Fp16"]
    end
    
    subgraph "Module Properties"
        ParamPrecision["param_precision()"]
        OutputPrecision["output_precision()"]
    end
    
    subgraph "Creation Functions"
        CreateEncoding["create_encoding()"]
    end
    
    FP32 --> CreateEncoding
    FP16 --> CreateEncoding
    CreateEncoding --> ParamPrecision
    CreateEncoding --> OutputPrecision
```

Sources: [include/tiny-cuda-nn/cpp_api.h:71-74](), [src/cpp_api.cu:55-60]()

## Memory Management

### Temporary Memory

The API provides functions to manage GPU memory:

```cpp
void free_temporary_memory();
```

This function releases all temporary GPU memory allocated by the library, which is useful for managing memory pressure in applications.

Sources: [include/tiny-cuda-nn/cpp_api.h:67](), [src/cpp_api.cu:45]()

### Batch Size Considerations

The API enforces a specific granularity for batch sizes:

```cpp
uint32_t batch_size_granularity();
```

This function returns the required batch size granularity, which is important for optimal performance on GPU hardware.

Sources: [include/tiny-cuda-nn/cpp_api.h:62](), [src/cpp_api.cu:41]()

## CUDA Device Management

The API provides functions to query and set the CUDA device:

```cpp
int cuda_device();
void set_cuda_device(int device);
```

These functions allow applications to control which GPU the library uses.

Sources: [include/tiny-cuda-nn/cpp_api.h:64-65](), [src/cpp_api.cu:43-44]()

## Logging System

The API includes a customizable logging system:

```mermaid
graph TD
    subgraph "Log Severities"
        Info["LogSeverity::Info"]
        Debug["LogSeverity::Debug"]
        Warning["LogSeverity::Warning"]
        Error["LogSeverity::Error"]
        Success["LogSeverity::Success"]
    end
    
    subgraph "Log Configuration"
        SetLogCallback["set_log_callback()"]
        UserCallback["User-provided Callback Function"]
    end
    
    SetLogCallback --> UserCallback
    Info --> UserCallback
    Debug --> UserCallback
    Warning --> UserCallback
    Error --> UserCallback
    Success --> UserCallback
```

The `set_log_callback` function allows applications to provide a custom handler for log messages with different severity levels.

Sources: [include/tiny-cuda-nn/cpp_api.h:52-58](), [include/tiny-cuda-nn/cpp_api.h:80](), [src/cpp_api.cu:61-63]()

## Integration Example

Below is a conceptual example of how an application would integrate with the C++ API:

```mermaid
sequenceDiagram
    participant App as Application
    participant API as C++ API
    participant GPU as GPU Memory & Computation
    
    App->>API: set_cuda_device(0)
    App->>API: create_network_with_input_encoding(3, 1, encoding_config, network_config)
    API->>GPU: Allocate network and encoding on GPU
    API-->>App: Return Module object
    
    App->>API: Module.initialize_params(seed, params_ptr)
    API->>GPU: Initialize parameters with random values
    
    loop Training
        App->>API: Module.forward(stream, batch_size, input, output, params)
        API->>GPU: Execute forward computation
        GPU-->>API: Return results and context
        API-->>App: Return context and output
        
        App->>API: Module.backward(stream, ctx, batch_size, dL_dinput, dL_doutput, dL_dparams, ...)
        API->>GPU: Execute backward computation
        GPU-->>API: Compute gradients
        API-->>App: Return input and parameter gradients
        
        App->>App: Update parameters using gradients
    end
    
    App->>API: Module.inference(stream, batch_size, input, output, params)
    API->>GPU: Execute inference computation
    GPU-->>API: Return results
    API-->>App: Return output
    
    App->>API: free_temporary_memory()
    API->>GPU: Release temporary GPU memory
```

Sources: [src/cpp_api.cu:72-109](), [src/cpp_api.cu:112-127](), [src/cpp_api.cu:45]()

## Implementation Details

Under the hood, the C++ API wraps the `DifferentiableObject` template class that powers both networks and encodings in Tiny-CUDA-NN. The implementation creates type-aware wrappers that handle the conversion between the C++ API's interface and the core library's implementation.

Sources: [src/cpp_api.cu:65-144]()

The API also provides utility functions to check for the availability of networks:

```cpp
bool has_networks();
```

This function returns whether Tiny-CUDA-NN was compiled with network support.

Sources: [include/tiny-cuda-nn/cpp_api.h:69](), [src/cpp_api.cu:47-53]()

## Summary

The C++ API provides a clean interface for using Tiny-CUDA-NN's neural network and encoding capabilities from standard C++ applications. It handles the complexities of GPU memory management and CUDA execution while exposing the key functionality of the library in a type-safe manner. The API supports both training and inference workflows, with flexible precision control and efficient memory management.

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/torch/setup.py](bindings/torch/setup.py)
- [bindings/torch/tinycudann/bindings.cpp](bindings/torch/tinycudann/bindings.cpp)
- [bindings/torch/tinycudann/modules.py](bindings/torch/tinycudann/modules.py)
- [include/tiny-cuda-nn/cpp_api.h](include/tiny-cuda-nn/cpp_api.h)
- [src/cpp_api.cu](src/cpp_api.cu)

</details>



This document details the PyTorch integration for the Tiny-CUDA-NN library, explaining how to use Tiny-CUDA-NN's high-performance CUDA neural network primitives within PyTorch applications. The integration provides PyTorch-compatible modules that wrap around the native CUDA implementations, allowing seamless inclusion within PyTorch model architectures and training pipelines.

For information about the core C++ API, see [C++ API](#6.2). For details about JSON configuration used with both the PyTorch and C++ interfaces, see [JSON Configuration](#6.1).

## 1. Architecture Overview

The PyTorch integration consists of several layers that bridge PyTorch's Python interface with the native CUDA code in Tiny-CUDA-NN.

```mermaid
flowchart TD
    subgraph "Python API Layer"
        PythonModules["PyTorch Module Classes<br>(Module, Network, NetworkWithInputEncoding, Encoding)"]
        AutogradFunc["Custom Autograd Functions<br>(_module_function, _module_function_backward)"]
    end

    subgraph "C++ Binding Layer"
        CPPBinding["C++ Binding Module Class<br>(bindings.cpp)"]
        ContextManagement["Context Management<br>(forward/backward state)"]
        TensorConversion["Tensor Type Conversion<br>(torch::Tensor ↔ native types)"]
    end

    subgraph "C++ API Layer"
        CPPAPI["tcnn::cpp::Module Interface"]
        DiffObjects["DifferentiableObject<T><br>Template Wrapper"]
    end

    subgraph "Native CUDA Implementation"
        Encoding["Input Encoding"]
        Network["Neural Network"]
        NetworkWithEnc["Network with Encoding"]
    end

    PythonModules --> AutogradFunc
    AutogradFunc --> CPPBinding
    CPPBinding --> ContextManagement
    CPPBinding --> TensorConversion
    TensorConversion --> CPPAPI
    CPPAPI --> DiffObjects
    DiffObjects --> Encoding
    DiffObjects --> Network
    DiffObjects --> NetworkWithEnc
```

Sources: [bindings/torch/tinycudann/modules.py:166-333](), [bindings/torch/tinycudann/bindings.cpp:75-266](), [src/cpp_api.cu:65-145]()

## 2. Integration Components

### 2.1 PyTorch Module Classes

The PyTorch integration provides three main module classes that inherit from `torch.nn.Module`:

```mermaid
classDiagram
    class torch.nn.Module {
        +forward()
        +parameters()
    }
    
    class Module {
        -native_tcnn_module
        -params: Parameter
        -loss_scale: float
        +forward(x)
        #_native_tcnn_module()
    }
    
    class Network {
        -n_input_dims: int
        -n_output_dims: int
        -network_config: dict
        +_native_tcnn_module()
    }
    
    class NetworkWithInputEncoding {
        -n_input_dims: int
        -n_output_dims: int
        -encoding_config: dict
        -network_config: dict
        +_native_tcnn_module()
    }
    
    class Encoding {
        -n_input_dims: int
        -encoding_config: dict
        -precision: Precision
        +_native_tcnn_module()
    }
    
    torch.nn.Module <|-- Module
    Module <|-- Network
    Module <|-- NetworkWithInputEncoding
    Module <|-- Encoding
```

Sources: [bindings/torch/tinycudann/modules.py:166-333]()

| Class | Description | Usage |
|-------|-------------|-------|
| `Module` | Base class for all Tiny-CUDA-NN PyTorch modules | Not used directly |
| `Network` | Neural network without input encoding | When input doesn't need encoding |
| `NetworkWithInputEncoding` | Combined neural network and input encoding | Most common use case |
| `Encoding` | Input encoding only | For custom network architectures |

Sources: [bindings/torch/tinycudann/modules.py:166-212](), [bindings/torch/tinycudann/modules.py:213-254](), [bindings/torch/tinycudann/modules.py:255-288](), [bindings/torch/tinycudann/modules.py:290-333]()

### 2.2 Configuration and Initialization

All modules are configured using JSON-compatible dictionaries. The constructor accepts configuration parameters and initializes the necessary native CUDA components:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PyModule as "PyTorch Module"
    participant NativeModule as "Native TCNN Module"
    participant CUDA as "CUDA Implementation"
    
    User->>PyModule: Create(n_input_dims, n_output_dims, config)
    PyModule->>PyModule: __init__()
    PyModule->>NativeModule: _native_tcnn_module() 
    NativeModule->>CUDA: Create native implementation
    CUDA-->>NativeModule: Return handle
    NativeModule-->>PyModule: Return wrapped native module
    PyModule->>NativeModule: initial_params(seed)
    NativeModule->>CUDA: Generate random parameters
    CUDA-->>NativeModule: Return parameters
    NativeModule-->>PyModule: Return as torch.Tensor
    PyModule->>PyModule: Create parameter
    PyModule-->>User: Return initialized module
```

Sources: [bindings/torch/tinycudann/modules.py:166-183](), [bindings/torch/tinycudann/bindings.cpp:244-248](), [src/cpp_api.cu:133-140]()

## 3. Custom AutoGrad Implementation

The PyTorch integration uses custom autograd functions to handle forward and backward passes efficiently with CUDA:

```mermaid
flowchart TD
    subgraph "PyTorch Forward"
        Forward["Module.forward()"]
        ModuleFunc["_module_function.apply()"]
        NativeForward["native_tcnn_module.fwd()"]
    end
    
    subgraph "PyTorch Backward"
        Backward["autograd.Function.backward()"]
        BackwardFunc["_module_function_backward.apply()"]
        NativeBackward["native_tcnn_module.bwd()"]
    end
    
    subgraph "2nd-Order Gradients"
        BackwardBackward["_module_function_backward.backward()"]
        NativeBwdBwd["native_tcnn_module.bwd_bwd_input()"]
    end
    
    Forward --> ModuleFunc
    ModuleFunc --> NativeForward
    NativeForward --> |"Save context"| Backward
    
    Backward --> BackwardFunc
    BackwardFunc --> NativeBackward
    
    BackwardBackward --> NativeBwdBwd
```

Sources: [bindings/torch/tinycudann/modules.py:95-164]()

### 3.1 Forward Pass

The forward pass is handled by `_module_function.apply()` which:
1. Takes input tensor and parameters tensor
2. Calls into the native module's forward function
3. Returns output and saves context for backward pass

### 3.2 Backward Pass

The backward pass is triggered automatically by PyTorch's autograd when computing gradients:
1. Gradients flow from subsequent operations to `_module_function.backward()`
2. This delegates to `_module_function_backward.apply()` to compute gradients w.r.t inputs and parameters
3. The native backward implementation is called with the saved context

### 3.3 Second-Order Gradients

The integration also supports second-order gradients, which are used for techniques like meta-learning:
1. `_module_function_backward.backward()` handles gradients of gradients
2. This calls `native_tcnn_module.bwd_bwd_input()` to compute the appropriate derivatives

Sources: [bindings/torch/tinycudann/modules.py:95-123](), [bindings/torch/tinycudann/modules.py:124-164](), [bindings/torch/tinycudann/bindings.cpp:173-242]()

## 4. C++ Binding Layer

The C++ binding layer connects the PyTorch extension with the Tiny-CUDA-NN library:

```mermaid
classDiagram
    class CPPModule {
        -m_module: std::unique_ptr<tcnn::cpp::Module>
        +fwd(input, params)
        +bwd(ctx, input, params, output, dL_doutput)
        +bwd_bwd_input(ctx, input, params, dL_ddLdinput, dL_doutput)
        +initial_params(seed)
        +n_input_dims()
        +n_output_dims()
        +n_params()
    }
    
    class tcnn_cpp_Module {
        <<interface>>
        +inference()
        +forward()
        +backward()
        +backward_backward_input()
        +n_input_dims()
        +n_output_dims()
        +n_params()
    }
    
    class DifferentiableObject~T~ {
        -m_model: std::shared_ptr<tcnn::DifferentiableObject>
        +inference()
        +forward()
        +backward()
        +backward_backward_input()
    }
    
    CPPModule o-- tcnn_cpp_Module
    tcnn_cpp_Module <|.. DifferentiableObject~T~
```

Sources: [bindings/torch/tinycudann/bindings.cpp:75-266](), [src/cpp_api.cu:65-145]()

The binding layer handles:
1. Converting PyTorch tensors to native data types
2. Managing CUDA streams
3. Context preservation between forward and backward passes
4. Type checking and validation

## 5. Installation and Building

The PyTorch extension is built using PyTorch's `BuildExtension` system, which compiles the CUDA code with the appropriate flags:

```mermaid
flowchart TD
    Setup["setup.py"]
    Detect["Detect CUDA architecture"]
    CompFlags["Set compiler flags"]
    BuildExt["Create CUDAExtension"]
    Compile["Compile bindings"]
    Package["Create PyTorch package"]
    
    Setup --> Detect
    Detect --> CompFlags
    CompFlags --> BuildExt
    BuildExt --> Compile
    Compile --> Package
```

Sources: [bindings/torch/setup.py:1-259]()

Important aspects of the build process:
1. Detection of compute capability for optimal code generation
2. Support for multiple CUDA architectures
3. Conditional compilation with or without neural network support
4. Dynamic loading of the appropriate extension based on GPU capabilities

## 6. Usage Examples

### Basic Network with Input Encoding

```python
import torch
import tinycudann as tcnn

# Create network with grid encoding
encoding_config = {
    "otype": "HashGrid",
    "n_levels": 16,
    "n_features_per_level": 2,
    "log2_hashmap_size": 19,
    "base_resolution": 16,
    "per_level_scale": 1.5
}

network_config = {
    "otype": "FullyFusedMLP",
    "activation": "ReLU",
    "output_activation": "None",
    "n_neurons": 64,
    "n_hidden_layers": 2
}

# Create the network (3D input -> 4D output)
model = tcnn.NetworkWithInputEncoding(
    n_input_dims=3,
    n_output_dims=4,
    encoding_config=encoding_config,
    network_config=network_config
)

# Use like any PyTorch module
inputs = torch.rand(1024, 3, device="cuda")
outputs = model(inputs)  # Shape: [1024, 4]

# Train with standard PyTorch
loss_fn = torch.nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)

target = torch.rand_like(outputs)
loss = loss_fn(outputs, target)
loss.backward()
optimizer.step()
```

Sources: [bindings/torch/tinycudann/modules.py:213-254](), [bindings/torch/tinycudann/modules.py:180-196]()

## 7. GPU Compatibility and Performance Considerations

### 7.1 Compute Capability Detection

The extension automatically selects the compatible version based on the GPU's compute capability:

```mermaid
flowchart TD
    Start["Load Module"] --> Detect["Detect System's Compute Capability"]
    Detect --> Find["Find compatible tcnn version"]
    Find --> |"Success"| Import["Import _C module"]
    Find --> |"Failure"| Error["Raise compatibility error"]
    Import --> Use["Use for all module operations"]
```

Sources: [bindings/torch/tinycudann/modules.py:16-63]()

### 7.2 Half-Precision Support

The library supports both full and half precision operations:

| Precision | PyTorch Type | TCNN Type | Notes |
|-----------|--------------|-----------|-------|
| Full (32-bit) | `torch.float32` | `Fp32` | Always supported |
| Half (16-bit) | `torch.float16` | `Fp16` | Requires GPU support |

Half-precision is often preferred for performance, while full precision may be needed for numerical stability in some cases.

Sources: [bindings/torch/tinycudann/modules.py:73-79](), [bindings/torch/tinycudann/bindings.cpp:57-63]()

### 7.3 Memory Management

The integration includes careful memory management to optimize GPU resources:

1. Temporary allocations are managed through a memory arena
2. Memory can be explicitly freed with `tcnn.free_temporary_memory()`
3. Batch sizes are padded to the appropriate granularity for efficient execution

Sources: [bindings/torch/tinycudann/modules.py:81-85](), [bindings/torch/tinycudann/modules.py:186-189]()

## 8. Advanced Features

### 8.1 Loss Scaling

For numerical stability, especially with half-precision, the integration uses loss scaling:

```python
# Default loss scale depends on precision
loss_scale = tcnn.default_loss_scale(precision)
```

Loss scaling is handled automatically during forward and backward passes.

Sources: [bindings/torch/tinycudann/modules.py:178](), [bindings/torch/tinycudann/modules.py:130-133](), [bindings/torch/tinycudann/modules.py:157-161]()

### 8.2 Serialization Support

The PyTorch modules support Python's pickle protocol for serialization:

```python
# Save model with standard PyTorch methods
torch.save(model, "model.pt")

# Or directly
import pickle
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)
```

Sources: [bindings/torch/tinycudann/modules.py:198-208]()

## 9. Limitations and Considerations

1. **CUDA Requirement**: The extension requires CUDA and cannot run on CPU-only systems
2. **Multiple GPU Support**: When using multiple GPUs with different compute capabilities, the extension targets the lowest capability for compatibility
3. **Mixed Precision**: Input is always in full precision (`float32`), while internal operations and outputs may use half precision
4. **Gradient Computation**: Second-order gradients are only supported for specific paths in the computation graph

Sources: [bindings/torch/tinycudann/modules.py:16-63](), [bindings/torch/tinycudann/modules.py:137-164]()

---

# Page: Building & Deployment

# Building & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [dependencies/cuda-cmake-github-actions/LICENSE](dependencies/cuda-cmake-github-actions/LICENSE)
- [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh](dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh)
- [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1](dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/optimizer.cu](src/optimizer.cu)

</details>



This document provides comprehensive instructions on building Tiny-CUDA-NN from source and deploying it in various environments. It covers build system requirements, CUDA compatibility considerations, platform-specific instructions, and CI integration. For using the library API after building, see [API & Integration](#6).

## 1. Build System Requirements

Before building Tiny-CUDA-NN, ensure your system meets the following requirements:

### Prerequisites

- **CMake**: Version 3.18 or higher
- **CUDA Toolkit**: Version 10.2 or higher
- **C++ Compiler**: Supporting C++14 standard
- **Git**: For cloning the repository with submodules

### Supported Platforms

Tiny-CUDA-NN has been tested on the following platforms:

| Platform | Tested Versions | Notes |
|----------|----------------|-------|
| Ubuntu | 20.04, 22.04, 24.04 | Primary development platform |
| Windows | 2019, 2025 | Using Visual Studio 2019 or 2022 |

Sources: [.github/workflows/main.yml:12-136](), [CMakeLists.txt:23-30]()

## 2. CUDA Compatibility

### CUDA Version Requirements

Tiny-CUDA-NN requires CUDA 10.2 or higher. Different CUDA versions support different GPU architectures:

```mermaid
flowchart TD
    subgraph "CUDA Version Compatibility"
        cuda10.2["CUDA 10.2+"]
        cuda11.0["CUDA 11.0+"]
        cuda11.1["CUDA 11.1+"]
        cuda11.8["CUDA 11.8+"]
        cuda12.0["CUDA 12.0+"]
    end
    
    subgraph "GPU Architecture Support"
        sm37["Compute 37 (Kepler)"]
        sm53["Compute 53 (Maxwell)"]
        sm61["Compute 61 (Pascal)"]
        sm70["Compute 70 (Volta)"]
        sm75["Compute 75 (Turing)"]
        sm80["Compute 80 (Ampere)"]
        sm86["Compute 86 (Ampere)"]
        sm89["Compute 89 (Ada Lovelace)"]
        sm90["Compute 90 (Hopper)"]
    end

    cuda10.2 --> sm37
    cuda10.2 --> sm53
    cuda10.2 --> sm61
    cuda10.2 --> sm70
    cuda10.2 --> sm75
    
    cuda11.0 --> sm80
    cuda11.1 --> sm86
    cuda11.8 --> sm89
    cuda12.0 --> sm90
    
    style cuda10.2 stroke-width:2px
    style cuda12.0 stroke-width:2px
```

Sources: [CMakeLists.txt:143-151]()

### GPU Architecture Considerations

The library automatically detects GPU architectures during the build process. Notable considerations:

- **Fully Fused MLPs**: GPU architectures above 70 (Turing and newer) support fully fused MLPs, which offer superior performance. Lower architectures fall back to CUTLASS MLPs.
- **CUDA 12.0 and later**: Only support compute capability 50 and higher.

Sources: [CMakeLists.txt:198-199](), [CMakeLists.txt:153-157]()

## 3. Building the Library

### Obtaining the Source Code

Clone the repository with submodules:

```bash
git clone --recursive https://github.com/NVlabs/tiny-cuda-nn.git
cd tiny-cuda-nn
```

If you forgot the `--recursive` flag, you can initialize submodules separately:

```bash
git submodule update --init --recursive
```

Sources: [CMakeLists.txt:48-53]()

### Build System Overview

```mermaid
flowchart TD
    subgraph "Build Process"
        direction TB
        cmake["CMake Configuration"]
        detect["GPU Architecture Detection"]
        src["Source Files Compilation"]
        lib["Static Library Generation"]
        examples["Optional Examples Build"]
        benchmark["Optional Benchmark Build"]
    end
    
    subgraph "Configuration Options"
        direction TB
        option1["TCNN_BUILD_BENCHMARK (ON)"]
        option2["TCNN_BUILD_EXAMPLES (ON)"]
        option3["TCNN_ALLOW_CUBLAS_CUSOLVER (OFF)"]
        option4["TCNN_CUDA_ARCHITECTURES (Auto)"]
    end
    
    subgraph "Dependencies"
        fmt["fmt Library"]
        cutlass["CUTLASS Library"]
    end

    cmake --> detect
    detect --> src
    src --> lib
    lib --> examples
    lib --> benchmark
    
    option1 --> cmake
    option2 --> cmake
    option3 --> cmake
    option4 --> cmake
    
    fmt --> lib
    cutlass --> lib
```

Sources: [CMakeLists.txt:32-35](), [CMakeLists.txt:237-286]()

### CMake Configuration Options

| Option | Default | Description |
|--------|---------|-------------|
| `TCNN_BUILD_BENCHMARK` | ON | Build the benchmarking application |
| `TCNN_BUILD_EXAMPLES` | ON | Build example applications |
| `TCNN_ALLOW_CUBLAS_CUSOLVER` | OFF | Enable cuBLAS/cuSolver support (needed for Shampoo optimizer) |
| `TCNN_CUDA_ARCHITECTURES` | Auto-detected | Manually specify GPU architectures to target |

Sources: [CMakeLists.txt:32-35]()

### Basic Build Commands

#### Linux

```bash
mkdir build
cd build
cmake ..
make -j
```

#### Windows

```bash
mkdir build
cd build
cmake .. -G "Visual Studio 17 2022" -A x64
cmake --build . --config Release
```

Sources: [.github/workflows/main.yml:69-73](), [.github/workflows/main.yml:132-135]()

## 4. Platform-Specific Considerations

### Linux

The build has been tested on Ubuntu 20.04, 22.04, and 24.04. The CUDA installation method depends on your distribution:

```bash
# Example for Ubuntu (replace XX.X with your CUDA version)
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2004/x86_64/cuda-keyring_1.1-1_all.deb
sudo dpkg -i cuda-keyring_1.1-1_all.deb
sudo apt-get update
sudo apt-get install -y cuda-toolkit-XX-X
```

Sources: [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh:70-94]()

### Windows

Windows builds are supported with Visual Studio 2019 and 2022. There are CUDA version compatibility requirements:

| Visual Studio Version | Minimum CUDA Version |
|-----------------------|----------------------|
| Visual Studio 2019 | CUDA 10.1 |
| Visual Studio 2017 | CUDA 10.0 |
| Visual Studio 2015 | CUDA 8.0 |

For installation, download the CUDA network installer from NVIDIA's website for your specific version.

Sources: [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1:36-40]()

## 5. Advanced Configuration

### Manual CUDA Architecture Selection

By default, the build system detects your GPU's architecture and targets it. You can manually specify architectures:

```bash
# Option 1: CMake command line
cmake .. -DTCNN_CUDA_ARCHITECTURES="75;86"

# Option 2: Environment variable
export TCNN_CUDA_ARCHITECTURES="75;86"
cmake ..
```

This is useful when:
- Building for deployment on different GPUs than your build machine
- Testing compatibility with specific architectures
- Optimizing for a specific target GPU

Sources: [CMakeLists.txt:130-139]()

### Optional Features

#### Shampoo Optimizer

To enable the Shampoo optimizer, build with the `TCNN_ALLOW_CUBLAS_CUSOLVER` option:

```bash
cmake .. -DTCNN_ALLOW_CUBLAS_CUSOLVER=ON
```

This requires CUDA 11.0 or higher and will link against cuBLAS and cuSOLVER.

Sources: [CMakeLists.txt:34](), [src/optimizer.cu:42-44](), [CMakeLists.txt:207-212]()

## 6. Continuous Integration

Tiny-CUDA-NN uses GitHub Actions for CI, testing multiple configurations:

```mermaid
flowchart LR
    subgraph "CI Testing Matrix"
        subgraph "Linux Tests"
            ubuntu2404["Ubuntu 24.04"]
            ubuntu2204["Ubuntu 22.04"]
            ubuntu2004["Ubuntu 20.04"]
        end
        
        subgraph "Windows Tests"
            win2025["Windows 2025"]
            win2019["Windows 2019"]
        end
        
        subgraph "CUDA Versions"
            cuda128["CUDA 12.8"]
            cuda126["CUDA 12.6"]
            cuda125["CUDA 12.5"]
            cuda118["CUDA 11.8"]
            cuda117["CUDA 11.7"]
            cuda113["CUDA 11.3"]
        end
        
        subgraph "GPU Architectures"
            arch120["Compute 120"]
            arch100["Compute 100"]
            arch89["Compute 89"]
            arch86["Compute 86"]
            arch75["Compute 75"]
            arch70["Compute 70"]
            arch61["Compute 61"]
            arch53["Compute 53"]
            arch37["Compute 37"]
        end
    end
```

The CI workflow verifies that the library builds correctly across various operating systems, CUDA versions, and GPU architectures. You can use it as a reference for compatible configurations.

Sources: [.github/workflows/main.yml:16-116]()

## 7. Troubleshooting

### Common Build Issues

| Issue | Solution |
|-------|----------|
| Missing CUDA | Ensure CUDA is installed and in PATH |
| Submodule errors | Run `git submodule update --init --recursive` |
| CPU-only build failure | This library requires CUDA - it cannot be built for CPU-only usage |
| GPU architecture not supported | Use a supported CUDA version for your GPU architecture |
| Shampoo optimizer unavailable | Build with `-DTCNN_ALLOW_CUBLAS_CUSOLVER=ON` |

### Verifying Your Build

After building, verify the library by running one of the examples:

```bash
# Run the image learning example (if built)
./imgui_test
```

Sources: [CMakeLists.txt:282-286]()

## 8. Deployment Considerations

When deploying applications that use Tiny-CUDA-NN:

1. **Runtime CUDA Dependencies**: Ensure target systems have the appropriate CUDA runtime libraries installed
2. **GPU Architecture Compatibility**: Build for architectures compatible with deployment targets
3. **Integration Options**:
   - Use as a static library in C++ applications
   - Use through the PyTorch bindings (see [PyTorch Integration](#6.3))

Sources: [CMakeLists.txt:269-279]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/optimizer.cu](src/optimizer.cu)

</details>



This document explains the CMake-based build system used by Tiny-CUDA-NN. It covers the configuration options, CUDA architecture detection, dependency management, and the build process.

For information on setting up a development environment, see [Development Environment](#7.3). For CUDA version compatibility details, see [CUDA Compatibility](#7.2).

## Overview

Tiny-CUDA-NN uses CMake as its build system to create a static library and optionally build examples and benchmarks. The build system handles CUDA architecture detection, sets appropriate compiler flags, and manages dependencies.

```mermaid
flowchart TD
    subgraph "Build System Components"
        cmake["CMakeLists.txt"] --> cuda_detect["CUDA Architecture Detection"]
        cmake --> build_config["Build Configuration"]
        cmake --> dependencies["Dependencies Management"]
        cmake --> compilation["Compilation Process"]
        
        cuda_detect --> arch_list["Target Architecture List"]
        build_config --> options["Build Options"]
        build_config --> output_config["Output Configuration"]
        dependencies --> fmt["fmt Library"]
        dependencies --> cutlass["CUTLASS Library"]
        
        compilation --> lib["tiny-cuda-nn Static Library"]
        compilation --> examples["Example Applications"]
        compilation --> benchmarks["Benchmarks"]
    end
```

Sources: [CMakeLists.txt:23-287]()

## Build Configuration Options

The build system provides several configuration options that control what gets built and how.

| Option | Default | Description |
|--------|---------|-------------|
| `TCNN_BUILD_BENCHMARK` | ON | Build the example benchmark |
| `TCNN_BUILD_EXAMPLES` | ON | Build the example applications |
| `TCNN_ALLOW_CUBLAS_CUSOLVER` | OFF | Allow the use of cuBLAS and cuSolver (required for Shampoo optimizer) |
| `TCNN_CUDA_ARCHITECTURES` | (auto-detected) | Build for specific GPU architecture(s) |

These options can be set when running CMake with the `-D` flag, for example:

```
cmake -DTCNN_BUILD_EXAMPLES=OFF -DTCNN_ALLOW_CUBLAS_CUSOLVER=ON ..
```

Sources: [CMakeLists.txt:32-35]()

## CUDA Architecture Detection

The build system can automatically detect the CUDA architecture of installed GPUs. This process ensures that the compiled code is optimized for the available hardware.

```mermaid
flowchart TD
    subgraph "CUDA Architecture Detection"
        start["Start Detection"] --> env_var{"Check Environment\nVariable"}
        env_var -->|Found| use_env["Use TCNN_CUDA_ARCHITECTURES\nfrom environment"]
        env_var -->|Not Found| cmake_var{"Check CMake\nVariable"}
        
        cmake_var -->|Found| use_cmake["Use TCNN_CUDA_ARCHITECTURES\nfrom CMake"]
        cmake_var -->|Not Found| auto_detect["Auto-detect from\ninstalled GPUs"]
        
        auto_detect --> create_file["Create detection source file"]
        create_file --> compile_run["Compile and run\ndetection code"]
        compile_run -->|Success| parse_output["Parse GPU\narchitecture codes"]
        compile_run -->|Failure| fallback["Fallback to\ndefault architectures\n(75;86)"]
        
        parse_output --> remove_duplicates["Remove duplicate\narchitectures"]
        remove_duplicates --> set_arch["Set CMAKE_CUDA_ARCHITECTURES"]
        fallback --> set_arch
        
        use_env --> compat_check["Check compatibility\nwith CUDA version"]
        use_cmake --> compat_check
        set_arch --> compat_check
        
        compat_check --> adjust["Adjust architectures\nif incompatible"]
        adjust --> sort["Sort architectures\nascending"]
        sort --> min_arch["Determine minimum\narchitecture (MIN_GPU_ARCH)"]
    end
```

The build system follows these steps for CUDA architecture detection:

1. Check if `TCNN_CUDA_ARCHITECTURES` is specified in an environment variable
2. If not, check if it's specified as a CMake variable
3. If not, auto-detect from installed GPUs
4. Check compatibility with the current CUDA version
5. Adjust architectures if incompatible
6. Sort architectures and determine the minimum architecture

The minimum architecture is used to conditionally compile certain features, such as the Fully Fused MLP, which requires compute capability greater than 70.

Sources: [CMakeLists.txt:80-186](), [CMakeLists.txt:261-263]()

## Build Process Components

The build system is responsible for compiling the Tiny-CUDA-NN library and its examples.

```mermaid
classDiagram
    class CMakeBuildSystem {
        +configure()
        +build()
    }
    
    class DependencyManager {
        +fmt library
        +CUTLASS library
        +handleDependencies()
    }
    
    class SourceFiles {
        +common_host.cu
        +cpp_api.cu
        +cutlass_mlp.cu
        +encoding.cu
        +loss.cu
        +network.cu
        +object.cu
        +optimizer.cu
        +reduce_sum.cu
        +fully_fused_mlp.cu (conditional)
    }
    
    class CompilerFlags {
        +CUDA_NVCC_FLAGS
        +C++ flags
        +TCNN_DEFINITIONS
    }
    
    class BuildTargets {
        +tiny-cuda-nn (static library)
        +examples (conditional)
        +benchmarks (conditional)
    }
    
    CMakeBuildSystem --> DependencyManager: manages
    CMakeBuildSystem --> SourceFiles: compiles
    CMakeBuildSystem --> CompilerFlags: configures
    CMakeBuildSystem --> BuildTargets: produces
```

Sources: [CMakeLists.txt:249-286](), [src/CMakeLists.txt:27-42]()

## Conditional Compilation

The build system conditionally compiles certain features based on the detected CUDA architectures and available libraries.

### Fully Fused MLP Compilation

The Fully Fused MLP component, which offers higher performance, is only compiled when the minimum GPU architecture is greater than 70.

```mermaid
flowchart TD
    subgraph "Fully Fused MLP Compilation"
        check_arch{"MIN_GPU_ARCH > 70?"}
        check_arch -->|Yes| include["Include fully_fused_mlp.cu\nin compilation"]
        check_arch -->|No| skip["Skip fully_fused_mlp.cu,\nfall back to CUTLASS MLP"]
        include --> compile["Compile with fully fused\nMLP support"]
        skip --> warn["Issue warning about\nperformance limitation"]
    end
```

When targeting GPUs with compute capability 70 or lower, the build system displays a warning that Fully Fused MLPs are not supported and falls back to CUTLASS MLPs.

Sources: [CMakeLists.txt:193-199](), [CMakeLists.txt:261-263]()

### Shampoo Optimizer Support

The Shampoo optimizer is only compiled when `TCNN_ALLOW_CUBLAS_CUSOLVER` is enabled and the CUDA version is 11.0 or higher.

```mermaid
flowchart TD
    subgraph "Shampoo Optimizer Compilation"
        check_option{"TCNN_ALLOW_CUBLAS_CUSOLVER\nenabled?"}
        check_option -->|Yes| check_cuda{"CUDA version >= 11.0?"}
        check_option -->|No| skip_shampoo["Skip Shampoo optimizer"]
        
        check_cuda -->|Yes| enable_shampoo["Define TCNN_SHAMPOO\nLink cublas library"]
        check_cuda -->|No| skip_shampoo
        
        enable_shampoo --> include_header["Include shampoo.h\nwhen optimizer.cu\nis compiled"]
        skip_shampoo --> error_runtime["Throw runtime error\nif Shampoo is requested\nbut not compiled"]
    end
```

When the Shampoo optimizer is requested but not compiled, a runtime error is thrown with a helpful message.

Sources: [CMakeLists.txt:207-212](), [src/optimizer.cu:42-76]()

## Directory Structure and Output

The build system configures the output directories and compiles the static library along with optional examples and benchmarks.

```mermaid
flowchart TD
    subgraph "Build Directory Structure"
        build_dir["Build Directory"] --> cmake_files["CMake Files"]
        build_dir --> lib["tiny-cuda-nn.a\n(Static Library)"]
        build_dir --> examples["Example Executables\n(if TCNN_BUILD_EXAMPLES=ON)"]
        build_dir --> benchmarks["Benchmark Executables\n(if TCNN_BUILD_BENCHMARK=ON)"]
    end
```

The compiled static library includes the following source files:
- common_host.cu
- cpp_api.cu
- cutlass_mlp.cu
- encoding.cu
- loss.cu
- network.cu
- object.cu
- optimizer.cu
- reduce_sum.cu
- fully_fused_mlp.cu (if MIN_GPU_ARCH > 70)

Sources: [CMakeLists.txt:244-286](), [CMakeLists.txt:249-264]()

## Build Process Walkthrough

To build Tiny-CUDA-NN, follow these steps:

1. **Clone the repository with submodules**:
   The build will fail if submodules are not initialized, as it depends on the CUTLASS library.

2. **Create a build directory and run CMake**:
   ```
   mkdir build
   cd build
   cmake ..
   ```

3. **Build the library**:
   ```
   make
   ```

4. **Run examples or benchmarks** (if built):
   The executables will be in the build directory.

If you're integrating Tiny-CUDA-NN into another CMake project, you can use it as a subproject and access it through the `tiny-cuda-nn` target.

Sources: [CMakeLists.txt:48-54](), [CMakeLists.txt:269-286]()

## Compiler Flags and Definitions

The build system sets up various compiler flags and definitions:

| Flag/Definition | Purpose |
|-----------------|---------|
| `TCNN_MIN_GPU_ARCH` | Defined to the minimum GPU architecture being targeted |
| `TCNN_SHAMPOO` | Defined when Shampoo optimizer support is enabled |
| `--extended-lambda` | Enables CUDA extended lambda features |
| `--expt-relaxed-constexpr` | Relaxes constexpr requirements for CUDA code |

For MSVC (Windows), additional flags are added:
- `/D_CRT_SECURE_NO_WARNINGS`
- `/MP` (multiprocessor compilation)

For other compilers, flags like `-Wno-float-conversion` are added to suppress specific warnings.

Sources: [CMakeLists.txt:218-226](), [CMakeLists.txt:60-67](), [CMakeLists.txt:206-212]()

## Dependencies Management

Tiny-CUDA-NN has dependencies that are handled by the build system:

```mermaid
flowchart TD
    subgraph "Dependencies Management"
        tcnn["tiny-cuda-nn"] --> cutlass["CUTLASS\n(CUDA Templates for Linear Algebra)"]
        tcnn --> fmt["fmt\n(Formatting Library)"]
        tcnn --> cuda["CUDA Runtime"]
        
        cutlass --> cuda
        
        tcnn -->|"if TCNN_ALLOW_CUBLAS_CUSOLVER=ON"| cublas["cuBLAS"]
        tcnn -->|"if TCNN_ALLOW_CUBLAS_CUSOLVER=ON"| cusolver["cuSolver"]
    end
```

The fmt library is built from source (included as a submodule), while CUTLASS is included as a header-only library. CUDA libraries (runtime, and optionally cuBLAS and cuSolver) are linked as system libraries.

Sources: [CMakeLists.txt:237-238](), [CMakeLists.txt:275-279]()

## Summary

The Tiny-CUDA-NN build system provides a flexible, CMake-based approach to building the library with optimal settings for the target hardware. Key features include:

1. Automatic CUDA architecture detection
2. Conditional compilation based on hardware capabilities
3. Simple configuration options for controlling what gets built
4. Integration with external dependencies like CUTLASS and fmt
5. Support for building examples and benchmarks

Understanding this build system is essential for effectively compiling and integrating Tiny-CUDA-NN into your projects.

Sources: [CMakeLists.txt:23-287]()

---

# Page: CUDA Compatibility

# CUDA Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [dependencies/cuda-cmake-github-actions/LICENSE](dependencies/cuda-cmake-github-actions/LICENSE)
- [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh](dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh)
- [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1](dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/optimizer.cu](src/optimizer.cu)

</details>



This page documents the CUDA compatibility requirements for the Tiny-CUDA-NN library, covering supported CUDA versions, GPU architectures, and architecture-specific feature availability. For information about building the library in general, see [Build System](#7.1).

## CUDA Version Requirements

Tiny-CUDA-NN requires a minimum CUDA version of **10.2** to build and run. The library automatically adapts to the available CUDA version, enabling or limiting certain features based on compatibility.

```mermaid
graph TD
    subgraph "CUDA Version Requirements"
        CUDA["CUDA Version Requirements"]
        CUDA10.2["CUDA 10.2+: Minimum Required"]
        CUDA11.0["CUDA 11.0+: Enhanced Architecture Support"]
        CUDA11.0_Features["Enables cuBLAS/cuSolver features when enabled"]
        CUDA11.8["CUDA 11.8+: Support for Hopper architecture"]
        CUDA12.0["CUDA 12.0+: Drops support for architectures < 50"]
    end

    CUDA --> CUDA10.2
    CUDA --> CUDA11.0
    CUDA11.0 --> CUDA11.0_Features
    CUDA --> CUDA11.8
    CUDA --> CUDA12.0
```

Sources: [CMakeLists.txt:202-204](), [CMakeLists.txt:154-157](), [CMakeLists.txt:143-151]()

### Version-specific Features

* **CUDA 11.0+**: Required for optional ShampooOptimizer when built with cuBLAS and cuSolver support
* **CUDA 12.0+**: Drops support for compute capabilities less than 50 (Kepler architectures)

Each CUDA version has a maximum supported architecture:

| CUDA Version | Latest Supported Architecture | Architecture Name |
|--------------|-------------------------------|------------------|
| CUDA < 11.0  | 75                            | Turing           |
| CUDA 11.0    | 80                            | Ampere (A100)    |
| CUDA 11.1-11.7 | 86                          | Ampere (RTX 30xx) |
| CUDA 11.8+   | 90                            | Hopper           |

Sources: [CMakeLists.txt:143-151]()

## GPU Architecture Support

Tiny-CUDA-NN supports a wide range of NVIDIA GPU architectures, automatically detecting and optimizing for the available hardware. The library categorizes architectures by their compute capability (CC) version.

```mermaid
flowchart LR
    subgraph "GPU Architecture Compatibility Flow"
        start["Build Process"]
        env["Check Environment Variable\nTCNN_CUDA_ARCHITECTURES"]
        cmake["Check CMake Variable\nTCNN_CUDA_ARCHITECTURES"]
        detect["Auto-detect GPU\nArchitectures"]
        fallback["Fallback to\nTuring (75) and Ampere (86)"]
        validate["Validate Against\nCUDA Version Limits"]
        build["Build for Target\nArchitectures"]
    end

    start --> env
    env -- "Found" --> validate
    env -- "Not Found" --> cmake
    cmake -- "Found" --> validate
    cmake -- "Not Found" --> detect
    detect -- "Success" --> validate
    detect -- "Failure" --> fallback
    fallback --> validate
    validate --> build
```

Sources: [CMakeLists.txt:80-122](), [CMakeLists.txt:129-140](), [CMakeLists.txt:159-179]()

### Supported Architectures

Tiny-CUDA-NN supports the following GPU architectures, with actual support dependent on the CUDA version:

| Compute Capability | Architecture Name | First Support | Notes |
|--------------------|-------------------|---------------|-------|
| 3x (30, 35, 37)    | Kepler            | Legacy        | Limited support, requires CUDA < 12.0 |
| 5x (50, 52, 53)    | Maxwell           | All versions  | Minimum architecture for CUDA 12.0+ |
| 6x (60, 61, 62)    | Pascal            | All versions  | |
| 7x (70, 72, 75)    | Volta, Turing     | All versions  | 70 doesn't support Fully Fused MLP |
| 8x (80, 86, 87)    | Ampere            | CUDA 11.0+    | |
| 89, 90             | Ada Lovelace, Hopper | CUDA 11.8+ | |
| 100               | Blackwell         | CUDA 12.5+    | |
| 120               | Rubin             | CUDA 12.8+    | |

Sources: [.github/workflows/main.yml:16-53](), [CMakeLists.txt:143-151]()

## Feature Availability By Architecture

Some advanced features in Tiny-CUDA-NN require specific GPU architectures to function correctly.

### Fully Fused MLP

The Fully Fused MLP implementation, which offers significant performance benefits, requires a minimum compute capability of **71** (newer than Volta). For architectures 70 and below, the library automatically falls back to the CUTLASS MLP implementation.

```mermaid
flowchart TD
    subgraph "Architecture-Specific Features"
        arch["GPU Architecture\nCompute Capability"]
        arch -- ">= 71" --> ff["Fully Fused MLP Available\n(Highest Performance)"]
        arch -- "<= 70" --> cutlass["CUTLASS MLP Only\n(Fallback Implementation)"]
        
        subgraph "Build Process"
            check["Check MIN_GPU_ARCH"]
            check -- ">= 70" --> include["Include fully_fused_mlp.cu"]
            check -- "< 70" --> exclude["Exclude fully_fused_mlp.cu"]
        end
    end
```

Sources: [CMakeLists.txt:193-199](), [CMakeLists.txt:260-262](), [src/CMakeLists.txt:40-42]()

### Shampoo Optimizer

The Shampoo optimizer requires additional CUDA libraries (cuBLAS and cuSolver) and is only compiled when explicitly enabled with the `TCNN_ALLOW_CUBLAS_CUSOLVER` option and when using CUDA 11.0 or newer.

Sources: [CMakeLists.txt:205-212](), [src/optimizer.cu:42-44](), [src/optimizer.cu:72-76]()

## Build Configuration

### Auto-detection of GPU Architectures

By default, Tiny-CUDA-NN will automatically detect the compute capabilities of the GPUs installed on the system and build for those architectures. This ensures optimal performance for your specific hardware.

The detection process:
1. Creates and compiles a small CUDA program to query installed GPUs
2. Extracts the compute capabilities from each GPU
3. Removes duplicates if multiple GPUs have the same capability
4. Validates capabilities against CUDA version limitations
5. Falls back to Turing (75) and Ampere (86) if detection fails

Sources: [CMakeLists.txt:80-122]()

### Manual Architecture Selection

You can specify target architectures in three ways, in order of precedence:

1. **Environment variable**: Set `TCNN_CUDA_ARCHITECTURES` with a semicolon-separated list of compute capabilities
   ```
   export TCNN_CUDA_ARCHITECTURES=75;86
   ```

2. **CMake variable**: Pass the `TCNN_CUDA_ARCHITECTURES` parameter to CMake
   ```
   cmake -DTCNN_CUDA_ARCHITECTURES="75;86" ...
   ```

3. **Auto-detection**: If neither of the above is specified, the system will auto-detect architectures

Sources: [CMakeLists.txt:129-140]()

### Compatibility Validation

The build system validates the specified architectures against the available CUDA version:

```mermaid
flowchart TD
    subgraph "Architecture Validation Process" 
        arch["Target Architecture"]
        check1["Check if too new\nfor CUDA version"]
        check2["Check if too old\nfor CUDA version"]
        keep["Keep Architecture"]
        replace_new["Replace with latest\nsupported architecture"]
        replace_old["Replace with earliest\nsupported architecture"]
    end
    
    arch --> check1
    check1 -- "Compatible" --> check2
    check1 -- "Too new" --> replace_new
    check2 -- "Compatible" --> keep
    check2 -- "Too old" --> replace_old
    replace_new --> keep
    replace_old --> keep
```

Sources: [CMakeLists.txt:159-179]()

## Extended CUDA Features

### Optional CUDA Libraries

Tiny-CUDA-NN can optionally use additional CUDA libraries to enable specific features:

- **cuBLAS and cuSolver**: Required for the Shampoo optimizer
- Enable with: `TCNN_ALLOW_CUBLAS_CUSOLVER=ON` CMake option

When these libraries are enabled and the CUDA version is 11.0 or newer, the `TCNN_SHAMPOO` preprocessor definition is set, enabling the Shampoo optimizer in the codebase.

Sources: [CMakeLists.txt:32-34](), [CMakeLists.txt:205-212](), [src/optimizer.cu:42-44]()

## CI Testing Matrix

The project's continuous integration tests a comprehensive matrix of CUDA versions and architectures to ensure compatibility across a wide range of hardware and software configurations.

| CUDA Version | Architectures Tested | Operating Systems |
|--------------|----------------------|-------------------|
| 12.8         | 100, 120            | Ubuntu 24.04, Windows 2025 |
| 12.6         | 89                  | Ubuntu 24.04, Windows 2025 |
| 12.5         | 86                  | Ubuntu 24.04, Windows 2025 |
| 11.8         | 89                  | Ubuntu 22.04 |
| 11.7         | 89                  | Ubuntu 22.04 |
| 11.5         | 37, 53, 61, 70, 75, 86 | Windows 2019 |
| 11.3         | 37, 53, 61, 70, 75, 86 | Ubuntu 20.04 |

Sources: [.github/workflows/main.yml:16-116]()

## Troubleshooting

### Common Issues

1. **"CUDA version too low" error**:
   - Ensure you have CUDA 10.2 or newer installed
   - Check your CUDA installation with `nvcc --version`

2. **Architecture compatibility warnings**:
   - If you see warnings about architectures being too new for your CUDA version, consider updating CUDA or specifying a compatible architecture

3. **Missing Fully Fused MLP functionality**:
   - Check if your GPU has compute capability 71 or higher
   - For older GPUs, the system will automatically use CUTLASS MLP instead

4. **Shampoo optimizer not available**:
   - Ensure you've built with `TCNN_ALLOW_CUBLAS_CUSOLVER=ON`
   - Verify you're using CUDA 11.0 or newer

Sources: [CMakeLists.txt:202-204](), [CMakeLists.txt:193-199](), [src/optimizer.cu:72-76]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [dependencies/cuda-cmake-github-actions/LICENSE](dependencies/cuda-cmake-github-actions/LICENSE)
- [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh](dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh)
- [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1](dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)

</details>



This document details how to set up a development environment for Tiny-CUDA-NN. It covers requirements, setup instructions for different platforms, and common configuration issues. For information about the build system itself, see [Build System](#7.1). For CUDA compatibility details, see [CUDA Compatibility](#7.2).

## Environment Overview

Tiny-CUDA-NN supports development on both Linux and Windows platforms. Setting up a development environment requires installing the CUDA toolkit, a compatible C++ compiler, and CMake.

```mermaid
flowchart TD
    subgraph "Development Environment Components"
        CUDA["CUDA Toolkit"]
        Compiler["C++ Compiler<br>(GCC/MSVC)"]
        CMake["CMake Build System"]
        Git["Git + Submodules"]
    end
    
    subgraph "Setup Methods"
        Manual["Manual Setup"]
        Nix["Nix Development<br>Environment"]
        CI["GitHub CI<br>Scripts"]
    end
    
    CUDA --> Compiler
    Compiler --> CMake
    Git --> CMake
    
    Manual --> CUDA
    Manual --> Compiler
    Manual --> CMake
    Manual --> Git
    
    Nix --> CUDA
    Nix --> Compiler
    Nix --> CMake
    Nix --> Git
    
    CI --> CUDA
    CI --> Compiler
    CI --> CMake
    CI --> Git
```

Sources: [.github/workflows/main.yml:1-135](), [flake.nix:1-50]()

## System Requirements

### Supported Platforms

Tiny-CUDA-NN can be developed on multiple platforms with different CUDA versions.

| OS | Supported Versions | Compatible CUDA Versions |
|----|--------------------|--------------------|
| Ubuntu | 20.04, 22.04, 24.04 | 11.3 - 12.8 |
| Windows | Windows 10/11, Server 2019, Server 2025 | 11.5.1 - 12.8.0 |

### CUDA Architecture Support

The library supports a wide range of NVIDIA GPU architectures:

| Architecture | Example GPUs |
|--------------|--------------|
| 37 | Kepler: Tesla K80 |
| 53 | Maxwell: GeForce GTX 9xx |
| 61 | Pascal: GTX 1080, Tesla P100 |
| 70 | Volta: Tesla V100 |
| 75 | Turing: RTX 2080, Quadro RTX |
| 86 | Ampere: RTX 3080, A100 |
| 89 | Ada Lovelace: RTX 4090 |
| 100 | Hopper: H100 |
| 120 | Blackwell: B200 |

Sources: [.github/workflows/main.yml:5-53](), [.github/workflows/main.yml:75-116]()

## Development Environment Setup Methods

There are three primary ways to set up a development environment for Tiny-CUDA-NN:

```mermaid
flowchart LR
    subgraph "Setup Options"
        direction TB
        Manual["Manual Setup"]
        Nix["Nix Development Environment"]
        CI["GitHub CI Scripts"]
    end
    
    subgraph "Environment Components"
        direction TB
        Dev["Development Environment"]
        Build["Build Tools"]
        Run["Runtime Environment"]
    end
    
    Manual -->|"Step-by-step<br>manual installation"| Dev
    Nix -->|"Single command<br>reproducible environment"| Dev
    CI -->|"Using CI scripts<br>locally"| Dev
    
    Dev --> Build
    Dev --> Run
```

Sources: [.github/workflows/main.yml:59-73](), [.github/workflows/main.yml:131-135](), [flake.nix:22-47]()

## Manual Setup

### Linux (Ubuntu) Setup

1. **Install required packages**:
   ```bash
   sudo apt-get update
   sudo apt-get install git cmake gcc g++ build-essential
   ```

2. **Install CUDA Toolkit**:
   - Download the CUDA Toolkit from NVIDIA's website
   - Follow installation instructions for your Ubuntu version
   - Alternatively, use the script from the repository:
     ```bash
     # Set CUDA version
     export cuda=11.8
     # Run the installation script
     ./dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh
     ```

3. **Clone the repository with submodules**:
   ```bash
   git clone --recursive https://github.com/NVlabs/tiny-cuda-nn.git
   cd tiny-cuda-nn
   ```

4. **Build the project**:
   ```bash
   cmake . -B build -DCMAKE_BUILD_TYPE=Release
   cmake --build build --target all -j $(nproc)
   ```

Sources: [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh:1-130](), [.github/workflows/main.yml:59-73]()

### Windows Setup

1. **Install Visual Studio**:
   - For CUDA 11.x: Visual Studio 2019
   - For CUDA 12.x: Visual Studio 2022
   - Ensure C++ development components are installed

2. **Install CUDA Toolkit**:
   - Download the appropriate version from NVIDIA's website
   - Or use the provided PowerShell script:
     ```powershell
     # Set CUDA version and Visual Studio version
     $env:cuda = "12.6.3"
     $env:visual_studio = "Visual Studio 17 2022"
     # Run the installation script
     .\dependencies\cuda-cmake-github-actions\scripts\actions\install_cuda_windows.ps1
     ```

3. **Clone the repository with submodules**:
   ```cmd
   git clone --recursive https://github.com/NVlabs/tiny-cuda-nn.git
   cd tiny-cuda-nn
   ```

4. **Build the project**:
   ```cmd
   cmake . -B build -G "Visual Studio 17 2022" -A x64
   cmake --build build --config Release --target ALL_BUILD
   ```

Sources: [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1:1-176](), [.github/workflows/main.yml:131-135]()

## Nix Development Environment

Tiny-CUDA-NN provides a Nix flake for setting up reproducible development environments.

```mermaid
flowchart TD
    subgraph "Nix Environment Setup"
        Nix["Nix Package Manager"] -->|"Uses"| Flake["flake.nix"]
        Flake -->|"Defines"| DevShell["Development Shell"]
        DevShell -->|"Provides"| Dependencies["Required Dependencies"]
        Dependencies --> CUDA["CUDA Toolkit"]
        Dependencies --> GCC["GCC Compiler"]
        Dependencies --> CMake["CMake"]
        Dependencies --> Python["Python Environment"]
        Direnv["direnv"] -->|"Automatically loads"| DevShell
        EnvRC[".envrc file"] -->|"Configures"| Direnv
    end
```

### Setup with Nix

1. **Install Nix package manager**:
   ```bash
   curl -L https://nixos.org/nix/install | sh
   ```

2. **Enable flakes** (add to `~/.config/nix/nix.conf`):
   ```
   experimental-features = nix-command flakes
   ```

3. **Install direnv** (optional but recommended):
   ```bash
   nix-env -iA nixpkgs.direnv
   ```

4. **Setup direnv in your shell** (if using):
   - Add `eval "$(direnv hook bash)"` to your `.bashrc` (or equivalent)

5. **Enter the development environment**:
   ```bash
   # With direnv
   cd tiny-cuda-nn  # .envrc will automatically activate the environment
   
   # Without direnv
   cd tiny-cuda-nn
   nix develop
   ```

6. **Build the project**:
   ```bash
   cmake . -B build -DCMAKE_BUILD_TYPE=Release
   cmake --build build --target all -j $(nproc)
   ```

Sources: [flake.nix:1-50](), [.envrc:1-4]()

## Environment Variables and Configuration

Several environment variables control the build and development environment:

| Variable | Purpose | Example |
|----------|---------|---------|
| `CUDA_PATH` | Path to CUDA installation | `/usr/local/cuda-12.8` |
| `TCNN_CUDA_ARCHITECTURES` | Target CUDA architectures to build for | `86` or `70;75;86` |
| `CMAKE_BUILD_TYPE` | Build type | `Release` or `Debug` |
| `LD_LIBRARY_PATH` | Path to runtime libraries (Linux) | `/usr/local/cuda-12.8/lib64` |

### CUDA Architecture Selection

During development, you can restrict the build to specific CUDA architectures to speed up compilation:

```bash
# Linux
export TCNN_CUDA_ARCHITECTURES=86
cmake . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --target all -j $(nproc)

# Windows
set TCNN_CUDA_ARCHITECTURES=86
cmake . -B build -G "Visual Studio 17 2022" -A x64
cmake --build build --config Release --target ALL_BUILD
```

Sources: [.github/workflows/main.yml:54-58](), [.github/workflows/main.yml:117-120]()

## Build System Integration

The development environment integrates with the CMake build system used by Tiny-CUDA-NN:

```mermaid
graph TD
    subgraph "Development Environment"
        CUDA["CUDA Toolkit"]
        Compiler["C++ Compiler"]
        Git["Git Repository"]
    end
    
    subgraph "Build Process"
        CMake["CMake Configuration"]
        Build["Build Step"]
        Output["Library & Examples"]
    end
    
    CUDA -->|"Provides NVCC<br>and CUDA runtime"| CMake
    Compiler -->|"Provides GCC/MSVC"| CMake
    Git -->|"Source code and submodules"| CMake
    
    CMake -->|"Generates build files"| Build
    Build -->|"Compiles code"| Output
    
    CMake -.->|"Sets"| BuildVars["Build Variables:<br>TCNN_CUDA_ARCHITECTURES<br>CMAKE_BUILD_TYPE"]
    CUDA -.->|"Sets"| EnvVars["Environment Variables:<br>CUDA_PATH<br>LD_LIBRARY_PATH"]
```

Sources: [.github/workflows/main.yml:69-73](), [.github/workflows/main.yml:131-135](), [flake.nix:40-46]()

## Troubleshooting Common Issues

### CUDA Version Compatibility

If you encounter issues with CUDA compatibility, verify that your Visual Studio version is compatible with your CUDA version:

| Visual Studio | Compatible CUDA Versions |
|---------------|--------------------------|
| VS 2019 | 10.1 - 11.8 |
| VS 2022 | 11.5 - 12.8+ |

The installation script checks this compatibility automatically.

Source: [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1:36-42](), [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1:74-88]()

### Missing CUDA Components

If you encounter "file not found" errors during compilation, ensure that the required CUDA components are installed:

- Linux: `cuda-nvcc`, `cuda-command-line-tools`, `cuda-libraries-dev`
- Windows: `nvcc`, `visual_studio_integration`, `cublas_dev`, `curand_dev`, `nvrtc_dev`, `cudart`

Source: [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh:8-12](), [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1:44-51]()

### Path Issues

If CUDA tools aren't found after installation:

- **Linux**: Ensure CUDA is in the PATH and LD_LIBRARY_PATH:
  ```bash
  export PATH="/usr/local/cuda/bin:$PATH"
  export LD_LIBRARY_PATH="/usr/local/cuda/lib64:$LD_LIBRARY_PATH"
  ```

- **Windows**: Verify that CUDA bin directory is in PATH:
  ```cmd
  set PATH=%PATH%;C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.x\bin
  ```

Source: [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_ubuntu.sh:109-111](), [dependencies/cuda-cmake-github-actions/scripts/actions/install_cuda_windows.ps1:157-158]()

## Clean Development Environment

If you need to clean your build:

```bash
# Remove build artifacts
rm -rf build/

# Or with CMake
cmake --build build --target clean
```

Sources: [.gitignore:5]()

---

# Page: Examples & Benchmarks

# Examples & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/image/bench_ours.cu](benchmarks/image/bench_ours.cu)
- [dependencies/pcg32/LICENSE.txt](dependencies/pcg32/LICENSE.txt)
- [dependencies/pybind11_json/LICENSE](dependencies/pybind11_json/LICENSE)
- [dependencies/pybind11_json/pybind11_json.hpp](dependencies/pybind11_json/pybind11_json.hpp)
- [dependencies/stbi/LICENSE](dependencies/stbi/LICENSE)
- [samples/mlp_learning_an_image.cu](samples/mlp_learning_an_image.cu)
- [samples/mlp_learning_an_image_pytorch.py](samples/mlp_learning_an_image_pytorch.py)

</details>



This page documents the example applications and benchmarking tools available in Tiny-CUDA-NN. It covers how to use the provided examples, understand their implementations, and interpret benchmark results. For information about the library's API and integration methods, see [API & Integration](#6).

## Overview

Tiny-CUDA-NN includes several sample applications that demonstrate how to use the library for practical tasks. The primary example is an image learning application that trains a neural network to learn a 2D function representing an image. This example is implemented both in native CUDA and using the PyTorch bindings. Additionally, the library provides benchmarking tools to evaluate performance across different network architectures and configurations.

## Image Learning Example

The image learning example demonstrates how to use Tiny-CUDA-NN to train a neural network that reproduces an image from (x,y) coordinates. This serves as both a practical demonstration of the library's capabilities and a benchmark for performance evaluation.

```mermaid
graph TD
    subgraph "Image Learning Pipeline"
        LoadImage["1. Load Image (stbi)"] --> CreateTexture["2. Create CUDA Texture"]
        CreateTexture --> SetupNetwork["3. Configure Network & Encoding"]
        SetupNetwork --> TrainingLoop["4. Training Loop"]
        TrainingLoop --> EvaluateNetwork["5. Evaluate Network"]
        EvaluateNetwork --> SaveOutput["6. Save Output Image"]
    end
    
    subgraph "Training Loop"
        GenCoords["Generate Random Coordinates"] --> SampleImage["Sample Image at Coordinates"]
        SampleImage --> Forward["Forward Pass"]
        Forward --> ComputeLoss["Compute Loss"]
        ComputeLoss --> Backward["Backward Pass"]
        Backward --> UpdateParams["Update Parameters"]
        UpdateParams --> GenCoords
    end
```

Sources: [samples/mlp_learning_an_image.cu:101-317](), [samples/mlp_learning_an_image_pytorch.py:97-196]()

### CUDA Implementation

The native CUDA implementation is available in `mlp_learning_an_image.cu`. It demonstrates:

1. Loading an image using the stbi library
2. Creating a CUDA texture for efficient image sampling
3. Setting up a neural network with input encoding
4. Training the network with random (x,y) coordinates
5. Periodically evaluating and visualizing the network's output

Key components of the implementation:

```mermaid
graph TD
    subgraph "CUDA Implementation Components"
        ImageLoader["Image Loader (stbi)"] --> CUDATexture["CUDA Texture"]
        JSONConfig["JSON Configuration"] --> NetworkConfig["Network Configuration"]
        JSONConfig --> EncodingConfig["Encoding Configuration"]
        JSONConfig --> OptimizerConfig["Optimizer Configuration"]
        
        CUDATexture --> TrainingData["Training Data Generator"]
        
        EncodingConfig --> NetworkWithEncoding["NetworkWithInputEncoding"]
        NetworkConfig --> NetworkWithEncoding
        OptimizerConfig --> Trainer["Trainer"]
        
        NetworkWithEncoding --> Trainer
        TrainingData --> Trainer
    end
```

The CUDA example uses the following configuration structure:

```json
{
  "loss": {
    "otype": "RelativeL2"
  },
  "optimizer": {
    "otype": "Adam",
    "learning_rate": 1e-2
  },
  "encoding": {
    "otype": "OneBlob",
    "n_bins": 32
  },
  "network": {
    "otype": "FullyFusedMLP",
    "n_neurons": 64,
    "n_hidden_layers": 4,
    "activation": "ReLU"
  }
}
```

Sources: [samples/mlp_learning_an_image.cu:116-146](), [samples/mlp_learning_an_image.cu:237-242]()

### PyTorch Implementation

The PyTorch implementation in `mlp_learning_an_image_pytorch.py` replicates the same functionality using the PyTorch bindings. It demonstrates:

1. Using the `tinycudann` PyTorch extension
2. Creating and configuring a neural network with input encoding through PyTorch
3. Using PyTorch's optimizer with Tiny-CUDA-NN networks
4. Visualizing results throughout training

```mermaid
graph LR
    subgraph "CUDA vs PyTorch Implementation"
        subgraph "CUDA Native"
            CudaImage["stbi_image"]
            CudaTexture["cudaTextureObject_t"]
            CudaNetwork["NetworkWithInputEncoding<precision_t>"]
            CudaTrainer["Trainer<float, precision_t, precision_t>"]
            CudaOptimizer["Optimizer<precision_t>"]
            
            CudaImage --> CudaTexture
            CudaTexture --> CudaTrainer
            CudaNetwork --> CudaTrainer
            CudaOptimizer --> CudaTrainer
        end
        
        subgraph "PyTorch Binding"
            TorchImage["torch.Tensor (Image)"]
            TorchNetwork["tcnn.NetworkWithInputEncoding"]
            TorchOptimizer["torch.optim.Adam"]
            
            TorchImage --> TorchNetwork
            TorchNetwork --> TorchOptimizer
        end
    end
```

The PyTorch implementation is approximately 2x slower than the native CUDA implementation but offers the convenience of PyTorch integration, including automatic differentiation and PyTorch's extensive ecosystem.

Sources: [samples/mlp_learning_an_image_pytorch.py:25-29](), [samples/mlp_learning_an_image_pytorch.py:114-125]()

### Running the Image Learning Example

#### CUDA Version

To run the CUDA example:

```
./mlp_learning_an_image path/to/image.jpg [path/to/optional-config.json] [training_steps] [output_filename]
```

#### PyTorch Version

To run the PyTorch example:

```
python mlp_learning_an_image_pytorch.py path/to/image.jpg [path/to/config.json] [n_steps] [result_filename]
```

Sources: [samples/mlp_learning_an_image.cu:110-114](), [samples/mlp_learning_an_image_pytorch.py:86-95]()

## Benchmarking

Tiny-CUDA-NN includes benchmarking tools that evaluate performance across different network architectures, batch sizes, and operations (training vs. inference).

### Benchmarking Methodology

The main benchmarking tool (`bench_ours.cu`) measures:

1. Training throughput (samples/second)
2. Inference throughput (samples/second)
3. Performance scaling with batch size
4. Relative performance of different network implementations

```mermaid
graph TD
    ConfigureNetwork["Configure Network"] --> SelectImplementation["Select Implementation"]
    SelectImplementation -->|"otype: FullyFusedMLP"| FullyFused["Fully Fused MLP"]
    SelectImplementation -->|"otype: MLP"| Cutlass["CUTLASS MLP"]
    
    FullyFused --> BatchSizeLoop["Loop through Batch Sizes"]
    Cutlass --> BatchSizeLoop
    
    BatchSizeLoop --> WarmupPhase["Warmup Phase"]
    WarmupPhase --> MeasureTraining["Measure Training Throughput"]
    MeasureTraining --> CoolDown["Cool Down GPU"]
    CoolDown --> MeasureInference["Measure Inference Throughput"]
    MeasureInference --> SaveResults["Save JSON Results"]
```

The benchmark evaluates two main network implementations:
1. **Fully Fused MLP** - A highly optimized implementation with fused operations
2. **CUTLASS MLP** - An implementation based on the CUTLASS linear algebra library

It tests a range of batch sizes (2^14 to 2^21) to evaluate how each implementation scales.

Sources: [benchmarks/image/bench_ours.cu:117-344](), [benchmarks/image/bench_ours.cu:188-190]()

### Running Benchmarks

To run the benchmarking tool:

```
./bench_ours path/to/image.jpg path/to/config.json
```

The benchmark produces a JSON file (`bench_result_ours.json`) containing the results.

Sources: [benchmarks/image/bench_ours.cu:126-129](), [benchmarks/image/bench_ours.cu:334-336]()

### Interpreting Benchmark Results

The benchmark results include the following metrics for each implementation and batch size:

| Field | Description |
|-------|-------------|
| `batch_size` | The number of samples processed in a single batch |
| `training_throughput` | Training samples processed per second |
| `inference_throughput` | Inference samples processed per second |

Example benchmark result structure:

```json
{
  "fully_fused": [
    {
      "batch_size": 2097152,
      "training_throughput": 1234567.8,
      "inference_throughput": 7654321.0
    },
    ...
  ],
  "cutlass": [
    {
      "batch_size": 2097152,
      "training_throughput": 876543.2,
      "inference_throughput": 5432109.8
    },
    ...
  ]
}
```

When interpreting these results, consider:

1. **Training vs. Inference Performance** - Inference is typically faster than training due to the absence of gradient computation and parameter updates.
2. **Batch Size Scaling** - Performance often improves with larger batch sizes up to a certain point, after which returns diminish due to GPU memory and compute limitations.
3. **Implementation Differences** - The fully fused implementation typically outperforms the CUTLASS implementation for smaller network sizes but may be less flexible for certain configurations.
4. **Hardware Considerations** - Performance varies across different GPU architectures. The library is optimized for modern NVIDIA GPUs (compute capability >= 7.0).

Sources: [benchmarks/image/bench_ours.cu:264-286](), [benchmarks/image/bench_ours.cu:309-324]()

## Performance Optimization

To achieve optimal performance with Tiny-CUDA-NN:

1. **Select the Appropriate Network Implementation** - For standard MLP architectures, `FullyFusedMLP` typically provides the best performance. For specialized needs, other implementations like `CutlassMLP` may be more appropriate.

2. **Choose Optimal Batch Sizes** - Larger batch sizes generally improve throughput but consume more memory. Find the sweet spot for your specific hardware.

3. **Input Encoding Selection** - Different input encodings have varying performance characteristics. Hash grid encodings (`GridEncoding`) tend to be memory-bound, while frequency encodings are more compute-bound.

4. **Mixed Precision** - The library uses mixed precision by default (FP16 for most operations with FP32 for accumulation) to maximize performance while maintaining numerical stability.

5. **Memory Management** - The library's memory management system reduces allocation overhead during training. For prolonged training sessions, consider calling `tcnn.free_temporary_memory()` or `free_all_gpu_memory_arenas()` periodically to release unused memory.

Sources: [samples/mlp_learning_an_image.cu:308-311](), [samples/mlp_learning_an_image_pytorch.py:196]()

---

# Page: Image Learning Example

# Image Learning Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/mlp_learning_an_image.cu](samples/mlp_learning_an_image.cu)
- [samples/mlp_learning_an_image_pytorch.py](samples/mlp_learning_an_image_pytorch.py)

</details>



## Purpose and Scope

This document explains the image learning example provided in Tiny-CUDA-NN, which demonstrates how to use the library to train a neural network that learns a continuous 2D function representing an image. The example showcases both a native CUDA implementation and a PyTorch binding implementation, highlighting how Tiny-CUDA-NN can be integrated into different workflows. The example serves as an excellent tutorial for understanding how to set up, train, and visualize results using this high-performance neural network library.

For information about benchmarking Tiny-CUDA-NN, see [Benchmarking](#8.2).

Sources: [samples/mlp_learning_an_image.cu:25-29](), [samples/mlp_learning_an_image_pytorch.py:25-28]()

## Overview of the Image Learning Task

The image learning example demonstrates a fundamental neural network task: training a coordinate-based MLP to reproduce an image. The input to the network is a 2D coordinate (x, y), and the output is the corresponding RGB color value. This approach creates a continuous function that can represent the image at any resolution.

```mermaid
graph TD
    A["2D Coordinate (x,y)"] --> B["Input Encoding"]
    B --> C["Neural Network (MLP)"]
    C --> D["RGB Color Output"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources: [samples/mlp_learning_an_image.cu:101-240](), [samples/mlp_learning_an_image_pytorch.py:57-114]()

## Implementations

The example is provided in two different implementations that demonstrate the same functionality:

| Implementation | File | Description |
|----------------|------|-------------|
| Native CUDA C++ | `mlp_learning_an_image.cu` | Direct implementation using the C++ API |
| PyTorch Python | `mlp_learning_an_image_pytorch.py` | Implementation using the PyTorch bindings |

Sources: [samples/mlp_learning_an_image.cu](), [samples/mlp_learning_an_image_pytorch.py]()

## System Architecture

### Data Flow Diagram

The following diagram illustrates the data flow in both implementations:

```mermaid
graph TD
    subgraph "Data Preparation"
        A["Load Image"] --> B["Create Image Representation"]
        B --> C["Create Coordinate Grid for Visualization"]
    end
    
    subgraph "Training Loop"
        D["Generate Random Coordinates"] --> E["Sample Target RGB Values"]
        E --> F["Forward Pass"]
        F --> G["Calculate Loss"]
        G --> H["Backward Pass"]
        H --> I["Update Network Weights"]
        I --> J["Visualize Current Result"]
        J --> D
    end
    
    C --> J
    B --> E
```

Sources: [samples/mlp_learning_an_image.cu:242-300](), [samples/mlp_learning_an_image_pytorch.py:160-189]()

### Core Components

The example leverages several key components from Tiny-CUDA-NN:

```mermaid
classDiagram
    class NetworkWithInputEncoding {
        +forward()
        +backward()
        +inference()
    }
    
    class Loss {
        +evaluate()
        +gradient()
    }
    
    class Optimizer {
        +step()
        +learning_rate()
    }
    
    class Trainer {
        +training_step()
        +loss()
    }
    
    NetworkWithInputEncoding <-- Trainer: trains
    Loss <-- Trainer: calculates
    Optimizer <-- Trainer: updates
```

Sources: [samples/mlp_learning_an_image.cu:237-241](), [samples/mlp_learning_an_image_pytorch.py:114-125]()

## CUDA Implementation Details

The native CUDA implementation follows these steps:

1. **Load Image**: Loads an input image into GPU memory
2. **Create CUDA Texture**: Creates a CUDA texture object for efficient sampling
3. **Setup Training Grid**: Prepares coordinates for visualization
4. **Configure Network**: Creates a `NetworkWithInputEncoding` from JSON configuration
5. **Train Network**: Iteratively samples random points and updates the network
6. **Visualize Results**: Periodically renders the current state of the learned function

```mermaid
graph TD
    subgraph "Image Handling"
        A["load_image()"] --> B["CUDA Texture Object"]
        B --> C["eval_image() kernel"]
    end
    
    subgraph "Network Setup"
        D["JSON Configuration"] --> E["create_loss()"]
        D --> F["create_optimizer()"]
        D --> G["NetworkWithInputEncoding"]
        E --> H["Trainer"]
        F --> H
        G --> H
    end
    
    subgraph "Training Process"
        I["generate_random_uniform()"] --> J["eval_image()"]
        J --> K["training_step()"]
        K --> L["loss()"]
        L --> M["Save Visualization"]
    end
    
    C --> J
```

Sources: [samples/mlp_learning_an_image.cu:150-242](), [samples/mlp_learning_an_image.cu:252-289]()

## PyTorch Implementation Details

The PyTorch implementation follows a similar pattern, but uses PyTorch's tensor operations and automatic differentiation:

1. **Load Image**: Loads an input image into a PyTorch tensor
2. **Create Image Class**: Defines a PyTorch module for bilinear sampling
3. **Setup Training Grid**: Prepares coordinates for visualization
4. **Configure Network**: Creates a `tcnn.NetworkWithInputEncoding` from JSON configuration
5. **Train Network**: Iteratively samples random points and updates the network using PyTorch's optimizer
6. **Visualize Results**: Periodically renders the current state of the learned function

```mermaid
graph TD
    subgraph "Image Handling"
        A["Image class"] --> B["__init__()"]
        A --> C["forward()"]
    end
    
    subgraph "Network Setup"
        D["JSON Configuration"] --> E["tcnn.NetworkWithInputEncoding"]
        E --> F["torch.optim.Adam"]
    end
    
    subgraph "Training Process"
        G["torch.rand()"] --> H["traced_image()"]
        H --> I["model()"]
        I --> J["loss.backward()"]
        J --> K["optimizer.step()"]
        K --> L["Save Visualization"]
    end
```

Sources: [samples/mlp_learning_an_image_pytorch.py:57-124](), [samples/mlp_learning_an_image_pytorch.py:160-193]()

## Configuration

Both implementations use JSON configuration to define the network architecture, encoding method, optimizer, and loss function. The default configuration looks like this:

```json
{
    "loss": {
        "otype": "RelativeL2"
    },
    "optimizer": {
        "otype": "Adam",
        "learning_rate": 1e-2,
        "beta1": 0.9,
        "beta2": 0.99
    },
    "encoding": {
        "otype": "OneBlob",
        "n_bins": 32
    },
    "network": {
        "otype": "FullyFusedMLP",
        "n_neurons": 64,
        "n_hidden_layers": 4,
        "activation": "ReLU"
    }
}
```

This configuration can be customized by providing a custom JSON file as a command-line argument.

Sources: [samples/mlp_learning_an_image.cu:116-146](), [samples/mlp_learning_an_image_pytorch.py:108-109]()

## Usage Examples

### Running the CUDA Example

```bash
./mlp_learning_an_image path-to-image.jpg [path-to-optional-config.json] [n_training_steps] [output-filename]
```

Example:
```bash
./mlp_learning_an_image data/images/albert.jpg data/config_hash.json 100000 result.jpg
```

Sources: [samples/mlp_learning_an_image.cu:110-114](), [samples/mlp_learning_an_image.cu:214-302]()

### Running the PyTorch Example

```bash
python mlp_learning_an_image_pytorch.py [image] [config] [n_steps] [result_filename]
```

Example:
```bash
python mlp_learning_an_image_pytorch.py data/images/albert.jpg data/config_hash.json 100000 result.jpg
```

Sources: [samples/mlp_learning_an_image_pytorch.py:86-94](), [samples/mlp_learning_an_image_pytorch.py:150-194]()

## Technical Implementation Comparison

The table below compares key aspects of the CUDA and PyTorch implementations:

| Feature | CUDA Implementation | PyTorch Implementation |
|---------|---------------------|------------------------|
| Image Sampling | CUDA texture object | PyTorch bilinear sampling |
| Random Coord Generation | `generate_random_uniform` | `torch.rand` |
| Network Creation | `NetworkWithInputEncoding<precision_t>` | `tcnn.NetworkWithInputEncoding` |
| Training | `Trainer::training_step` | PyTorch autograd + optimizer |
| Performance | Baseline | ~2x slower (as noted in comments) |
| Memory Management | Explicit via `GPUMemory` | Managed by PyTorch |

Sources: [samples/mlp_learning_an_image.cu:159-178](), [samples/mlp_learning_an_image_pytorch.py:57-84](), [samples/mlp_learning_an_image_pytorch.py:25-28]()

## Key Performance Insights

1. The CUDA implementation creates a CUDA texture object for efficient image sampling, which provides hardware-accelerated bilinear interpolation.

2. The PyTorch implementation manually implements bilinear interpolation in the `Image.forward` method. As noted in the comments, this is "not super fast, but less than ~20% of the overall runtime of this example."

3. The PyTorch implementation uses JIT tracing to improve performance when possible:
   ```python
   try:
       batch = torch.rand([batch_size, 2], device=device, dtype=torch.float32)
       traced_image = torch.jit.trace(image, batch)
   except:
       # If tracing causes an error, fall back to regular execution
       print(f"WARNING: PyTorch JIT trace failed. Performance will be slightly worse than regular.")
       traced_image = image
   ```

4. The CUDA implementation uses explicit batching and stream management, while the PyTorch implementation relies on PyTorch's automatic batching.

Sources: [samples/mlp_learning_an_image.cu:158-177](), [samples/mlp_learning_an_image_pytorch.py:64-84](), [samples/mlp_learning_an_image_pytorch.py:152-158]()

## Conclusion

The image learning example demonstrates how to use Tiny-CUDA-NN for a simple yet instructive task: learning a continuous representation of an image. It showcases both the native CUDA API and the PyTorch bindings, allowing users to choose the approach that best fits their workflow.

The example also illustrates how to configure networks, encodings, optimizers, and loss functions using JSON, providing a flexible way to experiment with different architectures and hyperparameters.

Sources: [samples/mlp_learning_an_image.cu](), [samples/mlp_learning_an_image_pytorch.py]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [benchmarks/image/bench_ours.cu](benchmarks/image/bench_ours.cu)
- [benchmarks/image/bench_tensorflow.py](benchmarks/image/bench_tensorflow.py)
- [dependencies/pcg32/LICENSE.txt](dependencies/pcg32/LICENSE.txt)
- [dependencies/pybind11_json/LICENSE](dependencies/pybind11_json/LICENSE)
- [dependencies/pybind11_json/pybind11_json.hpp](dependencies/pybind11_json/pybind11_json.hpp)
- [dependencies/stbi/LICENSE](dependencies/stbi/LICENSE)
- [scripts/common.py](scripts/common.py)
- [scripts/gen_sh.py](scripts/gen_sh.py)

</details>



This page documents the benchmarking system in Tiny-CUDA-NN, which enables performance testing and comparison of different neural network implementations. The benchmarking system focuses primarily on measuring training and inference throughput across various batch sizes and network configurations.

## Purpose and Overview

The Tiny-CUDA-NN benchmarking framework serves several key purposes:

1. Measure and compare performance between different neural network implementations (`fully_fused` vs. `cutlass`)
2. Evaluate how performance scales with different batch sizes
3. Provide a basis for comparison with other frameworks like TensorFlow
4. Generate performance data to guide optimization efforts

The primary metrics used for benchmarking are:
- **Training throughput**: Samples processed per second during training
- **Inference throughput**: Samples processed per second during inference-only passes

For examples of using the benchmarking system in practice, see [Image Learning Example](#8.1).

## Benchmarking Architecture

The benchmarking system is built around an image learning task where a neural network is trained to reproduce an input image when given x,y coordinates.

```mermaid
flowchart TD
    subgraph "Benchmark Process"
        A["load_image()"] --> B["Create CUDA Texture"]
        B --> C["Configure Network & Optimizer"]
        C --> D["Training Benchmark Loop"]
        D --> E["Inference Benchmark Loop"]
        E --> F["Save JSON Results"]
    end
    
    subgraph "Training Loop"
        T1["generate_random_uniform()"] --> T2["eval_image() kernel"]
        T2 --> T3["training_step()"]
        T3 --> T4["Calculate Loss"]
        T4 --> T5["Measure Throughput"]
    end
    
    subgraph "Inference Loop"
        I1["generate_random_uniform()"] --> I2["network->inference()"]
        I2 --> I3["Measure Throughput"]
    end
    
    D --- T1
    E --- I1
```

Sources: [benchmarks/image/bench_ours.cu:117-332]()

## Benchmark Implementation

The benchmark process is implemented in two main files:
- `bench_ours.cu`: Benchmarks Tiny-CUDA-NN implementations
- `bench_tensorflow.py`: Benchmarks equivalent TensorFlow implementations

### Image Learning Test Case

The benchmark uses an image learning problem as a standardized test case:

1. An image is loaded and converted to a CUDA texture
2. Random x,y coordinates are sampled from the image 
3. The network is trained to predict RGB values at those coordinates
4. Both training and inference performance are measured

```mermaid
classDiagram
    class BenchmarkOurs {
        +load_image()
        +create_cuda_texture()
        +generate_random_uniform()
        +eval_image() kernel
        +training_step()
        +network->inference()
        +measure_throughput()
        +save_image()
    }
    
    class NetworkConfig {
        +fully_fused or cutlass
        +batch_size range
        +loss configuration
        +optimizer configuration
    }
    
    class Trainer {
        +training_step()
        +loss()
    }
    
    class NetworkWithInputEncoding {
        +forward()
        +backward()
        +inference()
    }
    
    BenchmarkOurs --> NetworkConfig: loads
    BenchmarkOurs --> Trainer: creates
    Trainer --> NetworkWithInputEncoding: trains
```

Sources: [benchmarks/image/bench_ours.cu:60-115](), [benchmarks/image/bench_ours.cu:229-232]()

## Benchmark Parameters and Methodology

The benchmark uses the following methodology to ensure reliable measurements:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Batch sizes | 2^14 to 2^21 | Tests scaling across various batch sizes |
| Iterations | max(1000 * 2^18 / batch_size, 250) | Ensures sufficient samples for measurement |
| Warmup iterations | n_iterations / 2 | Excludes JIT compilation time from measurements |
| Network implementations | fully_fused, cutlass | Compares different implementation strategies |
| Cooldown period | 10 seconds | Ensures thermal stability between tests |

Throughput is calculated as:
```
throughput = (print_interval * batch_size) / elapsed_time_in_seconds
```

Mean throughput is averaged across multiple measurement periods, excluding the warmup period.

Sources: [benchmarks/image/bench_ours.cu:188-195](), [benchmarks/image/bench_ours.cu:257-286]()

## Running Benchmarks

To run the Tiny-CUDA-NN benchmark:

```
./build/benchmarks/image/bench_ours path-to-image.jpg path-to-config.json
```

For example:
```
./build/benchmarks/image/bench_ours data/images/albert.jpg data/config.json
```

To run the equivalent TensorFlow benchmark:

```
python benchmarks/image/bench_tensorflow.py --image albert --config config_oneblob.json
```

The benchmarks will generate JSON files with performance results:
- `bench_result_ours.json` for Tiny-CUDA-NN
- `bench_result_tensorflow.json` for TensorFlow

Sources: [benchmarks/image/bench_ours.cu:126-129](), [benchmarks/image/bench_tensorflow.py:144-151]()

## Benchmark Results Format

The benchmark results are saved in JSON format with the following structure:

```json
{
  "fully_fused": [
    {
      "batch_size": 2097152,
      "training_throughput": 1234567.89,
      "inference_throughput": 2345678.90
    },
    // More batch sizes...
  ],
  "cutlass": [
    {
      "batch_size": 2097152,
      "training_throughput": 987654.32,
      "inference_throughput": 1876543.21
    },
    // More batch sizes...
  ]
}
```

This format makes it easy to:
1. Compare performance across different batch sizes
2. Compare different network implementations
3. Compare training vs. inference performance
4. Compare with other frameworks like TensorFlow

Sources: [benchmarks/image/bench_ours.cu:326-336]()

## Interpreting Benchmark Results

When analyzing benchmark results, consider the following patterns:

1. **Batch size scaling**: Throughput typically increases with larger batch sizes up to a certain point, after which returns diminish due to memory constraints.

2. **Implementation differences**: 
   - `fully_fused` generally performs better for standard architectures
   - `cutlass` may be more competitive for non-standard layer sizes or custom architectures

3. **Training vs. inference**: Inference throughput is typically higher than training throughput since it doesn't require backward passes or parameter updates.

4. **TensorFlow comparison**: Tiny-CUDA-NN is specifically optimized for small MLPs and typically outperforms TensorFlow in these specific use cases.

5. **Visual quality**: Along with performance metrics, the benchmark also saves the learned image, allowing visual verification of the network's accuracy.

Sources: [benchmarks/image/bench_ours.cu:280-286](), [benchmarks/image/bench_ours.cu:319-324]()

## Customizing Benchmarks

The benchmarking system is designed to be flexible through JSON configuration files. To create custom benchmarks:

1. Create a JSON configuration file specifying:
   - Network architecture (hidden layers, neurons per layer)
   - Input encoding configuration
   - Optimizer settings
   - Loss function parameters

2. Modify the network implementation (`fully_fused` or `cutlass`):
   ```json
   {
     "network": {
       "otype": "FullyFusedMLP",  // or "MLP" for cutlass
       "n_neurons": 64,
       "n_hidden_layers": 2
     }
   }
   ```

3. Run the benchmark with your custom configuration:
   ```
   ./build/benchmarks/image/bench_ours data/images/my_image.jpg my_custom_config.json
   ```

Sources: [benchmarks/image/bench_ours.cu:209-225](), [benchmarks/image/bench_tensorflow.py:144-151]()

## Comparing with TensorFlow

Tiny-CUDA-NN includes a TensorFlow benchmark (`bench_tensorflow.py`) for performance comparison. This benchmark implements the same image learning task with equivalent network architectures.

Key differences between implementations:

| Component | Tiny-CUDA-NN | TensorFlow |
|-----------|--------------|------------|
| Network types | FullyFusedMLP, CutlassMLP | Standard TensorFlow MLP |
| Input encoding | Various encodings supported | OneBlob encoder implementation |
| Mixed precision | Native half-precision support | TF mixed precision API |
| Memory management | Custom GPU memory arenas | TensorFlow memory manager |
| Optimization | CUDA kernel fusion | XLA compilation |

When comparing results, note that Tiny-CUDA-NN is specifically optimized for small MLPs with input encodings, while TensorFlow is a general-purpose framework.

Sources: [benchmarks/image/bench_tensorflow.py:147-354]()