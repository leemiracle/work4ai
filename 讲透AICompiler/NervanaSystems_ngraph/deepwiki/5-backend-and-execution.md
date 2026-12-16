<!-- source: DeepWiki mcp.deepwiki.com · repo NervanaSystems/ngraph · page 5 Backend and Execution · fetched 2026-11-17 -->

# Backend and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ngraph/runtime/aligned_buffer.cpp](src/ngraph/runtime/aligned_buffer.cpp)
- [src/ngraph/runtime/aligned_buffer.hpp](src/ngraph/runtime/aligned_buffer.hpp)
- [src/ngraph/runtime/allocator.cpp](src/ngraph/runtime/allocator.cpp)
- [src/ngraph/runtime/allocator.hpp](src/ngraph/runtime/allocator.hpp)
- [src/ngraph/runtime/backend.cpp](src/ngraph/runtime/backend.cpp)
- [src/ngraph/runtime/backend.hpp](src/ngraph/runtime/backend.hpp)
- [src/ngraph/runtime/backend_manager.cpp](src/ngraph/runtime/backend_manager.cpp)
- [src/ngraph/runtime/backend_manager.hpp](src/ngraph/runtime/backend_manager.hpp)
- [src/ngraph/runtime/cpu/builder/mlir_cpu_compiled_kernel.cpp](src/ngraph/runtime/cpu/builder/mlir_cpu_compiled_kernel.cpp)
- [src/ngraph/runtime/cpu/cpu_backend.cpp](src/ngraph/runtime/cpu/cpu_backend.cpp)
- [src/ngraph/runtime/cpu/cpu_backend.hpp](src/ngraph/runtime/cpu/cpu_backend.hpp)
- [src/ngraph/runtime/cpu/cpu_call_frame.cpp](src/ngraph/runtime/cpu/cpu_call_frame.cpp)
- [src/ngraph/runtime/cpu/cpu_call_frame.hpp](src/ngraph/runtime/cpu/cpu_call_frame.hpp)
- [src/ngraph/runtime/cpu/cpu_runtime_context.hpp](src/ngraph/runtime/cpu/cpu_runtime_context.hpp)
- [src/ngraph/runtime/interpreter/CMakeLists.txt](src/ngraph/runtime/interpreter/CMakeLists.txt)
- [src/ngraph/runtime/interpreter/int_backend.cpp](src/ngraph/runtime/interpreter/int_backend.cpp)
- [src/ngraph/runtime/interpreter/int_backend.hpp](src/ngraph/runtime/interpreter/int_backend.hpp)
- [test/aligned_buffer.cpp](test/aligned_buffer.cpp)
- [test/backend_api.cpp](test/backend_api.cpp)

</details>



This document covers the backend execution system in nGraph, which is responsible for compiling computational graphs into executable code and managing their execution on different hardware targets. The backend abstraction allows nGraph to support multiple execution engines while providing a uniform interface for graph compilation and execution.

For details on specific backend implementations, see [CPU Backend](#5.2), [Code Generation System](#5.3), [Interpreter Backend](#5.4), and [MLIR Backend (Experimental)](#5.5). For information on the optimization passes that transform graphs before backend compilation, see [Optimization System](#4).

## Backend Architecture Overview

The nGraph backend system is built around an abstract `Backend` interface that defines the contract for compiling `Function` objects into `Executable` objects and managing tensor lifecycle. The `BackendManager` handles backend registration and discovery, while individual backends implement hardware-specific compilation and execution strategies.

```mermaid
graph TB
    subgraph "Backend Management Layer"
        BackendManager["BackendManager<br/>Registry & Factory"]
        BackendCreate["Backend::create()"]
    end
    
    subgraph "Abstract Backend Interface"
        Backend["ngraph::runtime::Backend<br/>Abstract Base Class"]
        CompileMethod["compile(Function) -> Executable"]
        CreateTensor["create_tensor()"]
        IsSupported["is_supported(Node)"]
    end
    
    subgraph "Concrete Backend Implementations"
        CPUBackend["runtime::cpu::CPU_Backend"]
        INTBackend["runtime::interpreter::INTBackend"]
        MLIRBackend["MLIR Backend<br/>(Experimental)"]
    end
    
    subgraph "Execution Layer"
        Executable["runtime::Executable"]
        CallMethod["call(inputs, outputs)"]
        Tensor["runtime::Tensor"]
    end
    
    subgraph "Memory Management"  
        Allocator["runtime::Allocator"]
        AlignedBuffer["runtime::AlignedBuffer"]
        DefaultAllocator["DefaultAllocator"]
    end
    
    BackendManager --> BackendCreate
    BackendCreate --> Backend
    Backend --> CompileMethod
    Backend --> CreateTensor
    Backend --> IsSupported
    
    CPUBackend --> Backend
    INTBackend --> Backend 
    MLIRBackend --> Backend
    
    CompileMethod --> Executable
    Executable --> CallMethod
    CreateTensor --> Tensor
    
    Backend --> Allocator
    Allocator --> AlignedBuffer
    DefaultAllocator --> Allocator
    
    style Backend fill:#e1f5fe
    style BackendManager fill:#f3e5f5
    style Executable fill:#e8f5e8
```

**Sources:** [src/ngraph/runtime/backend.hpp:43-184](), [src/ngraph/runtime/backend_manager.hpp:46-73](), [src/ngraph/runtime/cpu/cpu_backend.hpp:40-87](), [src/ngraph/runtime/interpreter/int_backend.hpp:43-73]()

## Backend Registration and Discovery

Backends register themselves with the `BackendManager` using a factory pattern. Each backend provides a constructor function that creates backend instances with optional configuration parameters. The registration can happen statically for built-in backends or dynamically for shared library backends.

```mermaid
graph LR
    subgraph "Registration Process"
        Register["BackendManager::register_backend()"]
        Factory["BackendConstructor<br/>std::function"]
        Registry["Registry Map<br/>unordered_map<string, BackendConstructor>"]
    end
    
    subgraph "Backend Discovery"
        GetDevices["get_registered_devices()"]
        CreateBackend["create_backend(type)"]
        LoadSharedLib["open_shared_library()"]
    end
    
    subgraph "Built-in Backends"
        CPURegister["ngraph_register_cpu_backend()"]
        INTRegister["ngraph_register_interpreter_backend()"]
    end
    
    subgraph "Client Code"
        BackendCreate["Backend::create('CPU')"]
        BackendPtr["shared_ptr<Backend>"]
    end
    
    CPURegister --> Register
    INTRegister --> Register
    Register --> Factory
    Factory --> Registry
    
    BackendCreate --> CreateBackend
    CreateBackend --> Registry
    CreateBackend --> LoadSharedLib
    CreateBackend --> BackendPtr
    
    GetDevices --> Registry
    
    style Registry fill:#e1f5fe
    style BackendCreate fill:#e8f5e8
```

**Sources:** [src/ngraph/runtime/backend_manager.cpp:51-143](), [src/ngraph/runtime/cpu/cpu_backend.cpp:43-58](), [src/ngraph/runtime/interpreter/int_backend.cpp:31-36]()

## Compilation and Execution Flow

The backend execution flow follows a clear pipeline from graph representation to execution results. The `Backend::compile()` method transforms a `Function` into an `Executable`, which can then be invoked multiple times with different input tensors.

```mermaid
graph TB
    subgraph "Input Stage"
        Function["ngraph::Function<br/>Computational Graph"]
        PassConfig["ngraph::pass::PassConfig<br/>Compilation Options"]
    end
    
    subgraph "Compilation Stage"
        BackendCompile["Backend::compile()"]
        Optimization["Backend-Specific<br/>Optimizations"]
        CodeGen["Code Generation<br/>(CPU/MLIR)"]
        Executable["runtime::Executable<br/>Compiled Function"]
    end
    
    subgraph "Execution Stage"
        InputTensors["vector<shared_ptr<Tensor>><br/>Input Data"]
        OutputTensors["vector<shared_ptr<Tensor>><br/>Output Buffers"]
        ExecutableCall["Executable::call()"]
        Results["Execution Results"]
    end
    
    subgraph "Memory Management"
        TensorCreate["Backend::create_tensor()"]
        MemoryAllocation["Memory Allocation<br/>via Allocator"]
    end
    
    Function --> BackendCompile
    PassConfig --> BackendCompile
    BackendCompile --> Optimization
    Optimization --> CodeGen
    CodeGen --> Executable
    
    TensorCreate --> InputTensors
    TensorCreate --> OutputTensors
    TensorCreate --> MemoryAllocation
    
    InputTensors --> ExecutableCall
    OutputTensors --> ExecutableCall
    Executable --> ExecutableCall
    ExecutableCall --> Results
    
    style Function fill:#e1f5fe
    style Executable fill:#e8f5e8
    style ExecutableCall fill:#fff3e0
```

**Sources:** [src/ngraph/runtime/backend.hpp:108-120](), [src/ngraph/runtime/cpu/cpu_backend.cpp:107-152](), [src/ngraph/runtime/interpreter/int_backend.cpp:69-74]()

## Memory Management and Tensor Lifecycle

The backend system provides a flexible memory management abstraction through the `Allocator` interface and `AlignedBuffer` class. Backends can use custom allocators for device-specific memory management while maintaining a consistent tensor interface.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Allocator` | Memory allocation abstraction | `malloc(size, alignment)`, `free(ptr)` |
| `AlignedBuffer` | Aligned memory buffer | `get_ptr()`, `size()` |
| `Tensor` | Abstract tensor interface | `get_data_ptr()`, `get_shape()` |
| `Backend::create_tensor()` | Tensor factory methods | Various overloads for different use cases |

```mermaid
graph TB
    subgraph "Memory Allocation Layer"
        Allocator["runtime::Allocator<br/>Abstract Interface"]
        DefaultAllocator["DefaultAllocator<br/>system malloc/free"]
        CustomAllocator["Backend-Specific<br/>Allocators"]
    end
    
    subgraph "Buffer Management"
        AlignedBuffer["runtime::AlignedBuffer<br/>Aligned Memory Block"]
        BufferPtr["void* get_ptr()"]
        BufferSize["size_t size()"]
    end
    
    subgraph "Tensor Interface"
        Tensor["runtime::Tensor<br/>Abstract Tensor"]
        CPUTensor["cpu::CPUTensor"]
        HostTensor["HostTensor"]
    end
    
    subgraph "Backend Integration"
        BackendGetAllocator["Backend::get_host_memory_allocator()"]
        BackendSetAllocator["Backend::set_host_memory_allocator()"]
        BackendCreateTensor["Backend::create_tensor()"]
    end
    
    DefaultAllocator --> Allocator
    CustomAllocator --> Allocator
    Allocator --> AlignedBuffer
    AlignedBuffer --> BufferPtr
    AlignedBuffer --> BufferSize
    
    BackendGetAllocator --> Allocator
    BackendSetAllocator --> Allocator
    BackendCreateTensor --> Tensor
    
    CPUTensor --> Tensor
    HostTensor --> Tensor
    
    Tensor --> AlignedBuffer
    
    style Allocator fill:#e1f5fe
    style AlignedBuffer fill:#f3e5f5
    style Tensor fill:#e8f5e8
```

**Sources:** [src/ngraph/runtime/allocator.hpp:39-52](), [src/ngraph/runtime/aligned_buffer.hpp:34-77](), [src/ngraph/runtime/backend.hpp:157-172](), [src/ngraph/runtime/aligned_buffer.cpp:27-99]()

## Backend Types and Capabilities

nGraph supports multiple backend types, each optimized for different use cases and hardware targets. The backend system uses capability querying to determine which operations each backend supports.

| Backend Type | Purpose | Key Features |
|--------------|---------|--------------|
| **CPU Backend** | High-performance CPU execution | DNNL integration, code generation, multi-threading |
| **Interpreter Backend** | Reference implementation | Direct execution, validation, debugging |
| **MLIR Backend** | Experimental MLIR compilation | LLVM integration, dialect lowering |

```mermaid
graph TB
    subgraph "Backend Capabilities"
        IsSupported["Backend::is_supported(Node)"]
        IsSupportedProperty["Backend::is_supported_property()"]
        SupportsDynamic["Backend::supports_dynamic_tensors()"]
    end
    
    subgraph "CPU Backend Features"
        CPUSupported["Always returns true"]
        CPUMemoryAttach["Supports memory_attach property"]
        CPUExecModes["DIRECT_EXECUTION<br/>CODEGEN<br/>MLIR modes"]
    end
    
    subgraph "Interpreter Features"
        INTSupported["Configurable unsupported ops"]
        INTDynamic["Supports dynamic tensors"]
        INTReference["Reference implementation"]
    end
    
    subgraph "MLIR Features"
        MLIRExperimental["Experimental status"]
        MLIRDialects["Dialect compilation"]
        MLIRLowering["LLVM lowering"]
    end
    
    IsSupported --> CPUSupported
    IsSupported --> INTSupported
    IsSupportedProperty --> CPUMemoryAttach
    SupportsDynamic --> INTDynamic
    
    CPUSupported --> CPUExecModes
    INTSupported --> INTReference
    
    style IsSupported fill:#e1f5fe
    style CPUExecModes fill:#e8f5e8
    style INTReference fill:#f3e5f5
```

**Sources:** [src/ngraph/runtime/backend.hpp:128-141](), [src/ngraph/runtime/cpu/cpu_backend.cpp:154-167](), [src/ngraph/runtime/interpreter/int_backend.cpp:76-79](), [src/ngraph/runtime/interpreter/int_backend.hpp:69]()

The backend execution system provides the foundation for nGraph's hardware abstraction, enabling the same computational graphs to run efficiently across different execution targets while maintaining consistent interfaces for memory management and operation dispatch.

---

