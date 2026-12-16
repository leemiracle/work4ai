<!-- source: DeepWiki mcp.deepwiki.com · repo XiaoMi/mace · page 3 Core Runtime System · fetched 2026-11-17 -->

# Core Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/core/tensor.h](mace/core/tensor.h)
- [mace/core/workspace.cc](mace/core/workspace.cc)
- [mace/core/workspace.h](mace/core/workspace.h)
- [mace/utils/rwlock.h](mace/utils/rwlock.h)

</details>



The Core Runtime System is the central execution framework of MACE (Mobile AI Compute Engine). It provides the fundamental components for efficient model execution on various hardware platforms, including tensor management, memory allocation, and operation delegation.

This page focuses on the internal architecture of the runtime system. For information about hardware-specific backends, see [Hardware Backends](#5), and for operation implementations, see [Operations Library](#4).

## Core Components Architecture

The MACE Core Runtime System consists of several key components that work together to execute neural network models efficiently:

```mermaid
classDiagram
    class MaceEngine {
        +Run(inputs, outputs)
        +Init(net_def, inputs, outputs, config)
    }
    
    class Tensor {
        -shape_
        -buffer_
        -data_format_
        +Resize(shape)
        +data<T>()
        +mutable_data<T>()
        +Map()/UnMap()
    }
    
    class Workspace {
        -tensor_map_
        -tensor_buffer_
        +CreateTensor()
        +GetTensor()
        +LoadModelTensor()
    }
    
    class Runtime {
        +Init()
        +AllocateBufferForTensor()
    }
    
    class Operation {
        +Run(context)
    }
    
    MaceEngine --> Workspace : manages
    MaceEngine --> Runtime : utilizes
    MaceEngine --> Operation : executes
    Workspace o-- Tensor : contains
    Runtime --> Tensor : allocates memory for
    Operation --> Tensor : operates on
```

Sources: [mace/core/tensor.h:103-264](), [mace/core/workspace.h:32-88]()

The core components form a layered architecture:

1. **MaceEngine**: The central component that orchestrates the entire execution flow
2. **Workspace**: Manages tensors and their memory
3. **Tensor**: Represents data with shape, type, and memory buffer
4. **Runtime**: Abstracts hardware-specific memory allocation and execution
5. **Operation**: Implements specific neural network operations

## Tensor System

Tensor is the fundamental data structure in MACE, representing multi-dimensional arrays with specific data types.

```mermaid
classDiagram
    class Tensor {
        -shape_ : vector<index_t>
        -runtime_ : Runtime*
        -buffer_ : shared_ptr<Buffer>
        -unused_ : bool
        -name_ : string
        -is_weight_ : bool
        -scale_ : float
        -zero_point_ : int32_t
        -data_format_ : DataFormat
        +Resize(shape) : MaceStatus
        +data<T>() : const T*
        +mutable_data<T>() : T*
        +Map()/UnMap()
    }
    
    class Buffer {
        -mem_type_ : MemoryType
        -dtype_ : DataType
    }
    
    class MappingGuard {
        -tensor_ : const Tensor*
        +MappingGuard(tensor, wait_for_finish)
        +~MappingGuard()
    }
    
    Tensor *-- Buffer : contains
    MappingGuard --> Tensor : maps/unmaps
```

Sources: [mace/core/tensor.h:103-264]()

Key features of the Tensor system:

- **Multiple Data Types**: Supports various types including float, uint8_t, int32_t, and half precision
- **Memory Mapping**: Provides Map/UnMap mechanisms for hardware-specific memory access
- **Shape Management**: Efficient resizing and reshaping operations
- **Quantization Support**: Stores scale and zero_point for quantized operations
- **MappingGuard**: RAII pattern to ensure proper mapping/unmapping of tensors

The Tensor class implements methods for:

1. **Data Access**: Typed access through `data<T>()` and `mutable_data<T>()`
2. **Memory Management**: Allocation and reuse through `Resize()` and `ReuseTensorBuffer()`
3. **Hardware Interface**: Mapping between host and device memory

## Workspace Management

The Workspace manages all tensors used during model execution, providing a unified interface for tensor creation, access, and memory management.

```mermaid
flowchart TD
    subgraph "Workspace"
        TensorMap["tensor_map_<br>std::map<string, unique_ptr<Tensor>>"]
        TensorBuffer["tensor_buffer_<br>unique_ptr<Buffer>"]
        
        CreateTensor["CreateTensor()"] --> TensorMap
        GetTensor["GetTensor()"] --> TensorMap
        LoadModelTensor["LoadModelTensor()"] --> TensorMap
        LoadModelTensor --> TensorBuffer
    end
    
    NetDef["NetDef"] --> LoadModelTensor
    ModelData["model_data (weights)"] --> LoadModelTensor
    
    TensorMap --> InferenceProcess["Inference Process"]
```

Sources: [mace/core/workspace.h:32-88](), [mace/core/workspace.cc:47-307]()

The Workspace provides several key functions:

1. **Tensor Management**:
   - `CreateTensor()`: Creates a new tensor with specified properties
   - `GetTensor()`: Retrieves tensors by name
   - `HasTensor()`: Checks if a tensor exists

2. **Model Loading**:
   - `LoadModelTensor()`: Loads model weights into tensors
   - Handles different memory layouts and data types

3. **Memory Optimization**:
   - `RemoveUnusedBuffer()`: Releases memory for unused tensors
   - `RemoveAndReloadBuffer()`: Reloads tensors with optimized memory layout

## Memory Management

MACE implements an efficient memory management system to optimize performance across different hardware platforms.

```mermaid
flowchart TD
    subgraph "Memory Management Flow"
        CreateTensor["CreateTensor()"] --> AllocateBuffer["Runtime::AllocateBufferForTensor()"]
        AllocateBuffer --> MemoryTypes["Memory Types:<br>CPU/GPU/DSP/APU"]
        
        LoadModel["LoadModelTensor()"] --> SliceBuffer["MakeSliceBuffer()"]
        SliceBuffer --> |"diffused_buffer=false"| SharedMemory["Shared Memory<br>(Zero-copy for weights)"]
        SliceBuffer --> |"diffused_buffer=true"| CopyWeights["Copy Weights<br>to Individual Tensors"]
        
        ResizeTensor["Tensor::Resize()"] --> ReallocateIfNeeded["Reallocate Buffer<br>if Needed"]
    end
```

Sources: [mace/core/workspace.cc:102-202](), [mace/core/tensor.h:199-206]()

Key aspects of memory management:

1. **Buffer Types**:
   - **Private Buffer**: Independent memory for dynamic tensors
   - **Slice Buffer**: Shared memory for model weights (zero-copy when possible)

2. **Memory Optimization Strategies**:
   - **Buffer Reuse**: Tensors can share underlying buffers
   - **Diffused vs. Consolidated**: Model weights can be stored in one contiguous buffer or separate buffers
   - **Memory Mapping**: Efficient transfers between host and device memory

3. **Quantization Support**:
   - Support for both storage and computational quantization
   - Dequantization during model loading for CPU runtime

## Runtime System Architecture

The Runtime system provides a hardware abstraction layer that enables MACE to run efficiently on various platforms.

```mermaid
classDiagram
    class Runtime {
        +GetDeviceType() : DeviceType
        +AllocateBufferForTensor(tensor)
        +Init()
    }
    
    class CPURuntime {
        -thread_pool_
        +AllocateBufferForTensor(tensor)
    }
    
    class OpenCLRuntime {
        -cl_context_
        -cl_command_queue_
        +AllocateBufferForTensor(tensor)
    }
    
    class HexagonRuntime {
        -hexagon_controller_
        +AllocateBufferForTensor(tensor)
    }
    
    class APURuntime {
        -apu_controller_
        +AllocateBufferForTensor(tensor)
    }
    
    Runtime <|-- CPURuntime : implements
    Runtime <|-- OpenCLRuntime : implements
    Runtime <|-- HexagonRuntime : implements
    Runtime <|-- APURuntime : implements
```

Sources: [mace/core/tensor.h:26-28]()

The Runtime system is responsible for:

1. **Memory Allocation**: Device-specific memory allocation for tensors
2. **Data Transfer**: Moving data between host and device memory
3. **Device Initialization**: Setting up hardware-specific resources
4. **Memory Layout Management**: Handling different memory layouts required by hardware

## Execution Flow

The following diagram illustrates how data flows through the Core Runtime System during model execution:

```mermaid
sequenceDiagram
    participant App as Application
    participant Engine as MaceEngine
    participant Ws as Workspace
    participant Op as Operations
    participant RT as Runtime
    
    App->>Engine: Run(inputs, outputs)
    Engine->>Ws: GetTensor(input_name)
    App->>Ws: Copy input data to input tensors
    Engine->>Op: ExecuteOperation()
    Op->>Ws: GetInputTensors()
    Op->>Ws: GetOutputTensors()
    Op->>RT: Delegate execution
    RT-->>Op: Return results
    Engine->>Ws: GetTensor(output_name)
    Engine-->>App: Return output tensors
```

Sources: [mace/core/workspace.cc:47-85](), [mace/core/tensor.h:170-180]()

Key aspects of the execution flow:

1. **Input Preparation**: Input data is copied to input tensors
2. **Operation Execution**: Operations are executed in the order defined by the model
3. **Memory Mapping**: Tensors are mapped/unmapped as needed for specific hardware
4. **Output Retrieval**: Output data is retrieved from output tensors

## Thread Safety and Synchronization

MACE provides thread safety mechanisms to ensure correct operation in multi-threaded environments:

```mermaid
classDiagram
    class RWMutex {
        -counter_ : int
        -waiting_readers_ : int
        -waiting_writers_ : int
        -mutex_ : std::mutex
        -reader_cv_ : std::condition_variable
        -writer_cv_ : std::condition_variable
    }
    
    class ReadLock {
        -rw_mutex_ : RWMutex*
        +ReadLock(rw_mutex)
        +~ReadLock()
    }
    
    class WriteLock {
        -rw_mutex_ : RWMutex*
        +WriteLock(rw_mutex)
        +~WriteLock()
    }
    
    ReadLock --> RWMutex : uses
    WriteLock --> RWMutex : uses
```

Sources: [mace/utils/rwlock.h:27-97]()

The synchronization mechanisms include:

1. **Read-Write Mutex**: Allows multiple readers or a single writer
2. **RAII Locks**: ReadLock and WriteLock provide automatic lock acquisition and release
3. **Writer Priority**: Writers get priority over readers to prevent starvation
4. **MappingGuard**: Ensures proper synchronization for tensor memory mapping

## Summary

The Core Runtime System of MACE provides a flexible and efficient foundation for neural network execution across various hardware platforms. By abstracting hardware-specific details and providing optimized memory management, it enables efficient model execution on mobile and embedded devices.

| Component | Primary Responsibility |
|-----------|------------------------|
| MaceEngine | Orchestrates model execution |
| Tensor | Represents and manages data |
| Workspace | Provides tensor management |
| Runtime | Abstracts hardware-specific operations |
| Buffer | Manages memory for tensors |

For more information about tensor and memory management, see [Tensor and Workspace](#3.1). For details about parameter tuning in the runtime, see [Parameter Tuning and Optimization](#3.2).

---

