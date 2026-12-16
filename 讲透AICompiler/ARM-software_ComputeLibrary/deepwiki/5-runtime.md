<!-- source: DeepWiki mcp.deepwiki.com · repo ARM-software/ComputeLibrary · page 5 Runtime · fetched 2026-11-17 -->

# Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arm_compute/runtime/Scheduler.h](arm_compute/runtime/Scheduler.h)
- [src/core/NEON/NEAsymm.h](src/core/NEON/NEAsymm.h)
- [src/runtime/OMP/OMPScheduler.cpp](src/runtime/OMP/OMPScheduler.cpp)

</details>



The Runtime system in the Arm Compute Library provides essential infrastructure for executing computational workloads efficiently across different hardware configurations. It serves as the execution layer between the Core Library's computational kernels and the high-level Graph API, handling crucial aspects such as scheduling, thread management, memory allocation, and tensor lifecycle management.

This document describes the architecture and components of the Runtime system. For information about the Graph API, see [Graph API](#6). For details about specific operators, see [Operators](#4).

## 1. Runtime Architecture Overview

The Runtime system consists of several interrelated components that work together to ensure efficient execution of computational tasks:

```mermaid
flowchart TD
    subgraph "Runtime System"
        Scheduler["Scheduler System"]
        MemMgmt["Memory Management"]
        TensorMgmt["Tensor Management"]
    end
    
    Scheduler --> ST["Single Thread Scheduler"]
    Scheduler --> CPP["C++11 Threads Scheduler"]
    Scheduler --> OMP["OpenMP Scheduler"]
    Scheduler --> Custom["Custom Scheduler"]
    
    MemMgmt --> BlobLifetime["Blob Lifetime Manager"]
    MemMgmt --> OffsetLifetime["Offset Lifetime Manager"]
    MemMgmt --> MemPool["Memory Pool"]
    
    TensorMgmt --> ITensor["ITensor Interface"]
    TensorMgmt --> TensorAllocator["Tensor Allocator"]
    TensorMgmt --> TensorInfo["Tensor Info"]
    
    Core["Core Library Kernels"] --> Scheduler
    Scheduler --> Core
    
    Function["Functions/Operators"] --> Scheduler
    Function --> TensorMgmt
    Function --> MemMgmt
    
    TensorMgmt <--> MemMgmt
```

Sources: [arm_compute/runtime/Scheduler.h:37-89]()

The Runtime system is built around three main subsystems:

1. **Scheduler System**: Orchestrates the execution of workloads across available processing units
2. **Memory Management**: Handles efficient allocation and deallocation of memory resources
3. **Tensor Management**: Manages tensor data structures and their lifecycle

These components work together to provide a foundation for efficient execution of computational workloads on Arm architectures.

## 2. Scheduler System

The Scheduler is a central component of the Runtime system, responsible for distributing computational workloads efficiently across available hardware resources.

### 2.1 Scheduler Types

The Arm Compute Library supports multiple scheduler implementations to accommodate different threading models and platform requirements:

```mermaid
classDiagram
    class IScheduler {
        <<interface>>
        +schedule(ICPPKernel*, Hints&)
        +schedule_op(ICPPKernel*, Hints&, Window&, ITensorPack&)
        +num_threads() int
        +set_num_threads(int)
        +run_workloads(std::vector<Workload>&)
    }
    
    class Scheduler {
        +Type: enum {ST, CPP, OMP, CUSTOM}
        +set(std::shared_ptr<IScheduler>)
        +get() IScheduler&
        +set(Type)
        +get_type() Type
        +is_available(Type) bool
    }
    
    IScheduler <|-- SingleThreadScheduler
    IScheduler <|-- CPPScheduler
    IScheduler <|-- OMPScheduler
    IScheduler <|-- CustomScheduler
    
    Scheduler --> IScheduler : manages
```

Sources: [arm_compute/runtime/Scheduler.h:39-90]()

The library provides four scheduler types:

1. **Single Thread (ST)**: Executes workloads sequentially on a single thread
2. **C++11 Threads (CPP)**: Uses the C++11 threading library for parallel execution
3. **OpenMP (OMP)**: Leverages the OpenMP standard for parallel processing
4. **Custom**: Allows integration of user-defined schedulers for specialized requirements

The scheduler implementation can be selected at runtime based on platform capabilities and application requirements.

### 2.2 OpenMP Scheduler Implementation

The OpenMP scheduler provides an efficient implementation for platforms that support the OpenMP standard:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Scheduler as "OMPScheduler"
    participant OMP as "OpenMP Runtime"
    participant Kernel as "ICPPKernel"
    
    Client->>Scheduler: schedule(kernel, hints)
    Scheduler->>Scheduler: determine workload partitioning
    Scheduler->>Scheduler: calculate thread count
    
    alt Kernel not parallelizable or single thread
        Scheduler->>Kernel: run_op(tensors, window, info)
    else Multi-threaded execution
        Scheduler->>Scheduler: split window into sections
        Scheduler->>OMP: #pragma omp parallel for
        loop For each section
            OMP->>Kernel: run_op(tensors, section_window, thread_info)
        end
    end
    
    Scheduler->>Client: execution complete
```

Sources: [src/runtime/OMP/OMPScheduler.cpp:51-158]()

The OpenMP scheduler implementation:

1. Determines the optimal number of threads based on hardware capabilities and workload characteristics
2. Partitions the computation window into sections based on the kernel's requirements
3. Uses OpenMP directives to distribute sections across available threads
4. Provides thread information to kernels for thread-specific optimizations

The scheduler adapts to different platform configurations, with special handling for Android and other operating systems to optimize thread utilization.

### 2.3 Scheduler Configuration and Usage

The Scheduler class provides a simple interface for configuring and utilizing the scheduler system:

| Method | Description |
|--------|-------------|
| `set(Type t)` | Sets the active scheduler type (ST, CPP, OMP, CUSTOM) |
| `set(std::shared_ptr<IScheduler>)` | Sets a custom scheduler implementation |
| `get()` | Retrieves the active scheduler instance |
| `get_type()` | Returns the type of the active scheduler |
| `is_available(Type t)` | Checks if a specific scheduler type is available |

Sources: [arm_compute/runtime/Scheduler.h:39-90]()

Typical usage involves setting the desired scheduler type at application initialization, then accessing the scheduler through the singleton interface when executing computational tasks.

## 3. Execution Model

The Runtime system follows a specific execution model to process computational workloads efficiently:

```mermaid
flowchart TD
    subgraph "Execution Flow"
        Client["Client Code"] --> |"1. Create"| Function["Function/Operator"]
        Function --> |"2. Configure"| Tensors["Input/Output Tensors"]
        Function --> |"3. Prepare"| Kernels["Computational Kernels"]
        Function --> |"4. Execute via"| Scheduler["Scheduler"]
        Scheduler --> |"5. Dispatch to"| Threads["Thread Pool"]
        Threads --> |"6. Run"| Kernels
        Kernels --> |"7. Process"| Tensors
    end
    
    subgraph "Thread Execution"
        Threads --> Thread1["Thread 1: Window Section"]
        Threads --> Thread2["Thread 2: Window Section"]
        Threads --> ThreadN["Thread N: Window Section"]
        
        Thread1 --> Execute1["Execute Kernel with ThreadInfo"]
        Thread2 --> Execute2["Execute Kernel with ThreadInfo"]
        ThreadN --> ExecuteN["Execute Kernel with ThreadInfo"]
    end
```

Sources: [src/runtime/OMP/OMPScheduler.cpp:70-120](), [arm_compute/runtime/Scheduler.h:39-90]()

Key aspects of the execution model:

1. **Function/Operator Creation**: Clients create function/operator objects that encapsulate specific computational tasks
2. **Kernel Configuration**: Each function configures one or more kernels to perform the required computation
3. **Scheduler Invocation**: The function calls the scheduler to execute its kernels
4. **Window Splitting**: The computation window is divided into sections based on parallelization strategy
5. **Thread Dispatch**: Sections are dispatched to threads in the thread pool
6. **Kernel Execution**: Each thread executes the kernel on its assigned window section
7. **Result Collection**: Results are stored in output tensors

The `Hints` parameter provided to the scheduler allows functions to specify their parallelization preferences, including which dimension to split and the scheduling strategy.

## 4. Memory Management

While details about the memory management system are limited in the provided files, we can outline its key components and responsibilities:

```mermaid
classDiagram
    class IAllocator {
        <<interface>>
        +allocate(size_t, size_t) void*
        +free(void*)
        +pool() MemoryPool*
    }
    
    class MemoryPool {
        +acquire(size_t) void*
        +release(void*)
        +reserve(size_t)
    }
    
    class BlobLifetimeManager {
        +register_blob(Blob&)
        +release(Blob&)
        +map_lifetime(Blob&, Blob&)
    }
    
    class OffsetLifetimeManager {
        +register_group(MemoryGroup&)
        +release_group(MemoryGroup&)
        +map_backing_store(MemoryGroup&)
    }
    
    IAllocator <|-- CPUAllocator
    IAllocator <|-- GPUAllocator
    
    BlobLifetimeManager --> MemoryPool : manages
    OffsetLifetimeManager --> MemoryPool : manages
    
    MemoryPool --> IAllocator : uses
```

The memory management system is responsible for:

1. **Memory Allocation**: Efficiently allocating memory for tensors and internal operations
2. **Memory Reuse**: Identifying opportunities to reuse memory across operations
3. **Lifetime Management**: Managing the lifetime of memory blocks based on tensor usage patterns
4. **Memory Pooling**: Maintaining pools of memory to reduce allocation overhead

This subsystem works closely with the Tensor Management subsystem to ensure efficient memory utilization during computation.

## 5. Tensor Management

The tensor management system handles the creation, configuration, and lifecycle of tensor objects:

```mermaid
classDiagram
    class ITensor {
        <<interface>>
        +info() TensorInfo&
        +buffer() Buffer&
        +allocator() ITensorAllocator*
        +target() Target
    }
    
    class Tensor {
        -TensorInfo _info
        -ITensorAllocator* _allocator
        +allocate()
        +import_memory(void*)
    }
    
    class SubTensor {
        -ITensor* _parent
        -TensorShape _tensor_shape
        -Coordinates _coords
    }
    
    class TensorInfo {
        -TensorShape _tensor_shape
        -Format _format
        -DataType _data_type
        -QuantizationInfo _quantization_info
    }
    
    class ITensorAllocator {
        <<interface>>
        +allocate()
        +free()
        +init(TensorInfo&)
    }
    
    ITensor <|-- Tensor
    ITensor <|-- SubTensor
    Tensor --> TensorInfo
    Tensor --> ITensorAllocator
    SubTensor --> ITensor
    ITensorAllocator --> IAllocator : uses
```

Key components of the tensor management system include:

1. **ITensor Interface**: Provides a unified interface for different tensor implementations
2. **Tensor Class**: Implements the main tensor functionality with memory allocation
3. **SubTensor Class**: Represents a view into a parent tensor without separate memory allocation
4. **TensorInfo**: Holds tensor metadata such as shape, data type, and quantization parameters
5. **TensorAllocator**: Manages memory allocation for tensors using the memory management subsystem

The tensor management system is responsible for:
- Creating and configuring tensors with appropriate metadata
- Allocating memory for tensor data
- Managing tensor views and partial tensors
- Supporting different data layouts and quantization schemes

## 6. Integration with Core Library Components

The Runtime system integrates closely with the Core Library's computational kernels, providing the execution infrastructure required for their operation:

```mermaid
flowchart TD
    subgraph "Core Library"
        NEKernels["NEON Kernels"]
        SVEKernels["SVE Kernels"]
        GPUKernels["OpenCL Kernels"]
        GenericKernels["Generic Kernels"]
    end
    
    subgraph "Runtime System"
        Scheduler
        MemoryManagement
        TensorManagement
    end
    
    subgraph "Functions/Operators"
        ConvolutionFn["Convolution Function"]
        PoolingFn["Pooling Function"]
        ActivationFn["Activation Function"]
    end
    
    Function["Function Base Class"] --> Scheduler : "uses"
    Function --> TensorManagement : "uses"
    
    ConvolutionFn --> Function : "inherits"
    PoolingFn --> Function : "inherits"
    ActivationFn --> Function : "inherits"
    
    ConvolutionFn --> NEKernels : "configures & executes"
    ConvolutionFn --> SVEKernels : "configures & executes"
    ConvolutionFn --> GPUKernels : "configures & executes"
    
    Scheduler --> NEKernels : "schedules execution"
    Scheduler --> SVEKernels : "schedules execution"
    Scheduler --> GPUKernels : "schedules execution"
    
    TensorManagement --> MemoryManagement : "allocates through"
```

Sources: [src/runtime/OMP/OMPScheduler.cpp:70-120](), [arm_compute/runtime/Scheduler.h:39-90]()

The integration between the Runtime system and Core Library components:

1. **Function/Operator Layer**: Provides high-level operations that configure and execute kernels
2. **Kernel Selection**: Functions select appropriate kernels based on hardware capabilities and tensor properties
3. **Scheduler Connection**: Kernels are executed through the scheduler to leverage available parallelism
4. **Memory Coordination**: Tensors are allocated and managed to minimize memory operations

This layered approach allows the library to provide optimized implementations for different hardware configurations while maintaining a consistent API.

## 7. NEON Optimizations in Runtime

The Runtime system leverages NEON vector instructions for efficient data processing, particularly for quantized operations common in neural networks:

```mermaid
flowchart TD
    subgraph "NEON Optimizations"
        Quantization["Quantization Operations"]
        Dequantization["Dequantization Operations"]
        VectorOps["Vector Math Operations"]
    end
    
    Quantization --> QTypes["Quantized Types<br/>qasymm8x8_t<br/>qasymm8x16_t<br/>qasymm8x8_signed_t"]
    
    Quantization --> QFunctions["Quantization Functions<br/>vquantize()<br/>vquantize_signed()<br/>finalize_quantization()"]
    
    Dequantization --> DQFunctions["Dequantization Functions<br/>vdequantize()"]
    
    VectorOps --> NEMath["NEON Math Functions"]
    
    QFunctions --> NEIntrinsics["NEON Intrinsics"]
    DQFunctions --> NEIntrinsics
    NEMath --> NEIntrinsics
    
    NEIntrinsics --> Hardware["ARM NEON Hardware"]
```

Sources: [src/core/NEON/NEAsymm.h:37-764]()

The Runtime system includes specialized NEON-optimized functions for:

1. **Quantization**: Converting floating-point values to fixed-point representations
2. **Dequantization**: Converting fixed-point values back to floating-point
3. **Vector Math**: Optimized mathematical operations on vector data

These optimizations are particularly important for neural network inference, which often operates on quantized data to improve performance. The library provides specialized implementations for different quantization schemes (asymmetric, signed asymmetric, etc.) and data types.

## 8. Practical Usage

Here's how to use the Runtime system in an application:

1. **Initialize the Scheduler**:
   ```cpp
   // Select the OpenMP scheduler
   arm_compute::Scheduler::set(arm_compute::Scheduler::Type::OMP);
   // Set the number of threads
   arm_compute::Scheduler::get().set_num_threads(4);
   ```

2. **Create and Configure Tensors**:
   ```cpp
   // Create input and output tensors
   arm_compute::Tensor input, output;
   
   // Configure tensor properties
   arm_compute::TensorInfo info(shape, arm_compute::Format::F32);
   input.allocator()->init(info);
   output.allocator()->init(info);
   
   // Allocate memory
   input.allocator()->allocate();
   output.allocator()->allocate();
   ```

3. **Create and Configure Functions**:
   ```cpp
   // Create a function (e.g., convolution)
   arm_compute::NEConvolutionLayer conv;
   
   // Configure the function
   conv.configure(&input, &weights, &biases, &output, padding, stride);
   ```

4. **Execute the Function**:
   ```cpp
   // Run the function (internally uses the scheduler)
   conv.run();
   ```

The Runtime system handles all the complexity of scheduling, memory management, and kernel execution behind this simple interface.

## Summary

The Runtime system is a fundamental component of the Arm Compute Library, providing the infrastructure needed to execute computational workloads efficiently on Arm architectures. It consists of three main subsystems:

1. **Scheduler System**: Manages parallel execution across available processing resources
2. **Memory Management**: Handles efficient allocation and reuse of memory
3. **Tensor Management**: Provides abstractions for tensor data structures and their lifecycles

Together, these components enable the library to deliver high-performance implementations of common neural network operations while abstracting away the complexity of hardware-specific optimizations.

---

