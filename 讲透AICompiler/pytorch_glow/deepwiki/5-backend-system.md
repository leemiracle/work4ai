<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/glow · page 5 Backend System · fetched 2026-11-17 -->

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/modules/GlowDefaults.cmake](cmake/modules/GlowDefaults.cmake)
- [include/glow/ExecutionEngine/ExecutionEngine.h](include/glow/ExecutionEngine/ExecutionEngine.h)
- [include/glow/Runtime/RequestData.h](include/glow/Runtime/RequestData.h)
- [lib/Backends/Backends.cpp](lib/Backends/Backends.cpp)
- [lib/Backends/CMakeLists.txt](lib/Backends/CMakeLists.txt)
- [lib/Backends/CPU/CMakeLists.txt](lib/Backends/CPU/CMakeLists.txt)
- [lib/Backends/CPU/CPUBackend.cpp](lib/Backends/CPU/CPUBackend.cpp)
- [lib/Backends/CPU/CPUBackend.h](lib/Backends/CPU/CPUBackend.h)
- [lib/Backends/Interpreter/CMakeLists.txt](lib/Backends/Interpreter/CMakeLists.txt)
- [lib/Backends/NNPI/CMakeLists.txt](lib/Backends/NNPI/CMakeLists.txt)
- [lib/Backends/NNPI/DebugMacros.h](lib/Backends/NNPI/DebugMacros.h)
- [lib/Backends/NNPI/Importer.cpp](lib/Backends/NNPI/Importer.cpp)
- [lib/Backends/NNPI/Importer.h](lib/Backends/NNPI/Importer.h)
- [lib/Backends/NNPI/InferenceContext.cpp](lib/Backends/NNPI/InferenceContext.cpp)
- [lib/Backends/NNPI/InferenceContext.h](lib/Backends/NNPI/InferenceContext.h)
- [lib/Backends/NNPI/InferencePool.cpp](lib/Backends/NNPI/InferencePool.cpp)
- [lib/Backends/NNPI/InferencePool.h](lib/Backends/NNPI/InferencePool.h)
- [lib/Backends/NNPI/NNPI.cpp](lib/Backends/NNPI/NNPI.cpp)
- [lib/Backends/NNPI/NNPI.h](lib/Backends/NNPI/NNPI.h)
- [lib/Backends/NNPI/NNPICompiledFunction.cpp](lib/Backends/NNPI/NNPICompiledFunction.cpp)
- [lib/Backends/NNPI/NNPIDeviceManager.cpp](lib/Backends/NNPI/NNPIDeviceManager.cpp)
- [lib/Backends/NNPI/NNPIDeviceManager.h](lib/Backends/NNPI/NNPIDeviceManager.h)
- [lib/Backends/NNPI/NNPIOptions.h](lib/Backends/NNPI/NNPIOptions.h)
- [lib/Backends/NNPI/NNPIResource.cpp](lib/Backends/NNPI/NNPIResource.cpp)
- [lib/Backends/NNPI/SpecializedLookupTables.cpp](lib/Backends/NNPI/SpecializedLookupTables.cpp)
- [lib/Backends/OpenCL/CMakeLists.txt](lib/Backends/OpenCL/CMakeLists.txt)
- [lib/Backends/OpenCL/OpenCL.cpp](lib/Backends/OpenCL/OpenCL.cpp)
- [lib/Backends/OpenCL/OpenCL.h](lib/Backends/OpenCL/OpenCL.h)
- [lib/Backends/OpenCL/kernels.cl](lib/Backends/OpenCL/kernels.cl)
- [lib/ExecutionEngine/ExecutionEngine.cpp](lib/ExecutionEngine/ExecutionEngine.cpp)
- [tests/unittests/BackendCorrectnessTest.cpp](tests/unittests/BackendCorrectnessTest.cpp)
- [tests/unittests/BackendTest.cpp](tests/unittests/BackendTest.cpp)
- [tests/unittests/BackendTestUtils.cpp](tests/unittests/BackendTestUtils.cpp)
- [tests/unittests/BackendTestUtils.h](tests/unittests/BackendTestUtils.h)
- [tests/unittests/CMakeLists.txt](tests/unittests/CMakeLists.txt)
- [tests/unittests/GemmTest.cpp](tests/unittests/GemmTest.cpp)
- [tests/unittests/GraphTest.cpp](tests/unittests/GraphTest.cpp)
- [tests/unittests/NNPIOptPipelineTest.cpp](tests/unittests/NNPIOptPipelineTest.cpp)
- [tests/unittests/RecommendationSystemTest.cpp](tests/unittests/RecommendationSystemTest.cpp)

</details>



The Glow Backend System is a fundamental abstraction layer that enables the compilation and execution of neural networks on various hardware targets. It provides a unified interface for different hardware accelerators while handling device-specific optimizations, code generation, and runtime execution.

## Architecture Overview

The Backend System bridges the Intermediate Representation (IR) layer with the Runtime layer, allowing Glow to target multiple hardware architectures without changing the high-level representation of neural networks.

```mermaid
flowchart TD
    subgraph "Backend System Architecture"
        Backend["Backend Interface"]
        CompiledFunction["CompiledFunction"]
        DeviceManager["DeviceManager"]
        
        Backend -- "creates" --> CompiledFunction
        Backend -- "creates" --> DeviceManager
        DeviceManager -- "executes" --> CompiledFunction
    end
    
    IR["IR Function"] --> Backend
    DeviceManager --> Runtime["Runtime System"]
```

Sources: [lib/Backends/OpenCL/OpenCL.h:53-212](), [lib/Backends/CPU/CPUBackend.h:34-79](), [lib/Backends/NNPI/NNPI.cpp:43-107]()

## Backend Interface

The Backend abstract interface defines the contract that all backend implementations must fulfill. This interface enables Glow to remain hardware-agnostic while allowing specialized implementations for different target devices.

```mermaid
classDiagram
    class Backend {
        <<interface>>
        +compile(Function*, BackendOptions) Expected~CompiledFunction~
        +isOpSupported(NodeInfo) bool
        +transformPostLowering(Function*, CompilationContext&) Expected~bool~
        +shouldLower(Node*) bool
        +generateInst(Node*, IRGenVisitor&) bool
        +createDeviceManager(DeviceConfig) DeviceManager*
        +getBackendName() string
    }
    
    class CPUBackend {
        +isOpSupported(NodeInfo) bool
        +shouldLower(Node*) bool
        +supportsFusedActivation(Node*, Node*) bool
        +numDevices() unsigned
        +scanDeviceIDs() vector~unsigned~
    }
    
    class OCLBackend {
        +isOpSupported(NodeInfo) bool
        +shouldLower(Node*) bool
        +transformPostLowering(Function*, CompilationContext&) Expected~bool~
        +verify(Function&) bool
    }
    
    class NNPIBackend {
        +isOpSupported(NodeInfo) bool
        +acceptForExecution(NodeInfo) bool
        +numDevices() unsigned
        +scanDeviceIDs() vector~unsigned~
    }
    
    Backend <|-- CPUBackend
    Backend <|-- OCLBackend
    Backend <|-- NNPIBackend
```

Sources: [lib/Backends/CPU/CPUBackend.cpp:55-69](), [lib/Backends/CPU/CPUBackend.cpp:71-84](), [lib/Backends/OpenCL/OpenCL.h:245-265](), [lib/Backends/NNPI/NNPI.cpp:89-107]()

### Key Backend Methods

- **compile**: Transforms a Glow Function into a backend-specific CompiledFunction
- **isOpSupported**: Determines if an operation is supported by the backend
- **shouldLower**: Decides if a high-level node should be lowered to simpler operations
- **createDeviceManager**: Creates a backend-specific DeviceManager for runtime execution
- **generateInst**: Provides custom lowering from Node to Instruction IR for backends using IR

Sources: [tests/unittests/BackendTestUtils.h:218-247](), [lib/Backends/CPU/CPUBackend.cpp:55-84]()

## CompiledFunction

The CompiledFunction represents a Glow Function that has been compiled for a specific backend. It encapsulates the executable code and metadata required for execution on the target hardware.

```mermaid
classDiagram
    class CompiledFunction {
        <<abstract>>
        -RuntimeBundle runtimeBundle
        +execute(ExecutionContext*) Error
        +getRuntimeBundle() RuntimeBundle&
        +getCompileBackendName() string
        +freeCompilationResources() void
    }
    
    class OpenCLFunction {
        -IRFunction* F_
        -unordered_map programsCache_
        -bool kernelProfiling_
        +execute(ExecutionContext*) Error
        +createProgram(string, vector~string~, cl_command_queue) cl_program
        +createKernel(string, cl_program) cl_kernel
    }
    
    class CPUFunction {
        -unique_ptr~GlowJIT~ JIT_
        +execute(ExecutionContext*) Error
    }
    
    class NNPICompiledFunction {
        -NNPINetwork network_
        -NNPICompilationConfig compilationConfig_
        -NNPIDeviceOptions deviceOptions_
        +execute(ExecutionContext*) Error
    }
    
    CompiledFunction <|-- OpenCLFunction
    CompiledFunction <|-- CPUFunction
    CompiledFunction <|-- NNPICompiledFunction
```

Sources: [lib/Backends/OpenCL/OpenCL.h:80-210](), [lib/Backends/OpenCL/OpenCL.cpp:139-165](), [lib/Backends/CPU/CPUBackend.cpp:124-129](), [lib/Backends/NNPI/NNPICompiledFunction.cpp:34-47]()

## DeviceManager

The DeviceManager handles the execution of CompiledFunctions on specific hardware devices. Each backend creates its own DeviceManager implementation tailored to its hardware requirements.

```mermaid
flowchart TD
    HostManager["HostManager"] --> |"manages multiple"| DeviceManager
    DeviceManager --> |"executes"| CompiledFunction
    DeviceManager --> |"manages"| Device["Hardware Device"]
    ExecutionContext["ExecutionContext"] --> DeviceManager
    
    subgraph "DeviceManager Interface"
        direction TB
        Interface["DeviceManager Interface"]
        addNetwork["addNetwork()"]
        runFunction["runFunction()"]
        evictNetwork["evictNetwork()"]
    end
```

Sources: [lib/Backends/OpenCL/OpenCL.h:58-63](), [lib/ExecutionEngine/ExecutionEngine.cpp:133-140]()

## Backend Selection and Registration

Backends are registered with the system and can be selected at runtime. The `ExecutionEngine` class provides a high-level interface for selecting and using a specific backend.

```mermaid
sequenceDiagram
    participant App as Application
    participant EE as ExecutionEngine
    participant Backend as Backend
    participant DM as DeviceManager
    
    App->>EE: ExecutionEngine("BackendName")
    EE->>Backend: Select backend
    EE->>DM: Create DeviceManager
    App->>EE: compile(Function)
    EE->>Backend: compile(Function)
    Backend-->>EE: CompiledFunction
    App->>EE: run(bindings)
    EE->>DM: runFunction()
```

Sources: [lib/ExecutionEngine/ExecutionEngine.cpp:30-72](), [lib/ExecutionEngine/ExecutionEngine.cpp:267-317]()

## Backend Implementations

Glow provides several backend implementations targeting different hardware:

### CPU Backend

The CPU Backend uses LLVM to compile networks to native code for execution on CPUs. It supports various CPU-specific optimizations and operations.

Key features:
- Uses LLVM for code generation
- Supports SIMD vectorization 
- Provides fused operations for improved performance

Sources: [lib/Backends/CPU/CPUBackend.cpp:16-43](), [lib/Backends/CPU/CPUBackend.cpp:55-84](), [lib/Backends/CPU/CMakeLists.txt:1-101]()

### OpenCL Backend

The OpenCL Backend targets OpenCL-compatible devices like GPUs. It generates OpenCL kernels for efficient parallel execution.

Key features:
- Provides optimized convolution kernels
- Supports vectorized computation
- Includes work-group optimization for different device types

Sources: [lib/Backends/OpenCL/OpenCL.cpp:17-55](), [lib/Backends/OpenCL/OpenCL.h:16-74](), [lib/Backends/OpenCL/kernels.cl:16-189]()

### NNPI Backend

The Neural Network Processor for Inference (NNPI) Backend targets specialized neural network accelerators. It supports various quantized operations and optimizations.

Key features:
- Specialized for AI inference hardware
- Supports int8 quantization
- Provides custom DSP kernels

Sources: [lib/Backends/NNPI/NNPI.cpp:16-107](), [lib/Backends/NNPI/Importer.cpp:16-82](), [lib/Backends/NNPI/NNPICompiledFunction.cpp:16-66]()

## Runtime Memory Management

Each backend manages device memory differently according to the hardware characteristics:

```mermaid
flowchart TD
    subgraph "Backend Memory Management"
        direction LR
        
        HostMemory["Host Memory"] <--> |"Transfer"| DeviceMemory["Device Memory"]
        
        DeviceMemory --> Weights["Weights/Constants"]
        DeviceMemory --> Activations["Activations"]
        DeviceMemory --> IO["Input/Output Tensors"]
    end
    
    RuntimeBundle["RuntimeBundle"] --> |"contains memory metadata"| DeviceMemory
    CompiledFunction --> |"uses"| RuntimeBundle
```

Each backend is responsible for:
- Allocating device memory for constants, weights, and activations
- Transferring data between host and device memory
- Managing memory layout according to device requirements

Sources: [lib/Backends/OpenCL/OpenCL.cpp:362-394](), [lib/ExecutionEngine/ExecutionEngine.cpp:126-149]()

## Backend Selection Logic

When choosing a backend for a specific model, several factors are considered:

| Consideration | Description |
|---------------|-------------|
| Operation Support | Does the backend support all operations in the model? |
| Precision Requirements | What precision does the model require (FP32, FP16, Int8)? |
| Memory Constraints | Does the device have enough memory for the model? |
| Performance Goals | Which backend provides the best performance for this model? |
| Hardware Availability | Is the target hardware available in the deployment environment? |

Sources: [lib/Backends/NNPI/NNPI.cpp:89-159](), [lib/Backends/OpenCL/OpenCL.cpp:245-285](), [lib/Backends/CPU/CPUBackend.cpp:55-69]()

## Backend Testing Infrastructure

Glow provides extensive testing infrastructure for backends to ensure correctness and performance:

```mermaid
flowchart TD
    BackendTest["BackendTest Base Class"] --> CPUBackendTest["CPU Backend Test"]
    BackendTest --> OpenCLBackendTest["OpenCL Backend Test"]
    BackendTest --> NNPIBackendTest["NNPI Backend Test"]
    
    BackendTest --> |"compares against"| InterpreterBackend["Interpreter (Reference)"]
    
    BackendCorrectnessTest["BackendCorrectnessTest"] --> |"verifies correctness"| AllBackends["All Backends"]
```

Key testing approaches:
- Compare backend results against the Interpreter backend (reference implementation)
- Test various precision configurations (FP32, FP16, quantized)
- Verify correctness of backend-specific optimizations
- Benchmark performance across backends

Sources: [tests/unittests/BackendTestUtils.h:44-151](), [tests/unittests/BackendCorrectnessTest.cpp:34-56](), [tests/unittests/BackendTest.cpp:46-109]()

## Adding a New Backend

To implement a new backend for Glow, you need to:

1. Create a new class that inherits from the `Backend` interface
2. Implement all required methods (compile, isOpSupported, etc.)
3. Create a backend-specific `CompiledFunction` implementation
4. Implement a `DeviceManager` for the target hardware
5. Register the backend with the system

Sources: [lib/Backends/CMakeLists.txt:1-14](), [lib/Backends/Backends.cpp:1-15](), [lib/Backends/CPU/CMakeLists.txt:56-100]()

## Cross-Backend Compatibility

The Backend System supports heterogeneous execution through model partitioning:

```mermaid
flowchart TD
    Model["Neural Network Model"] --> Partitioner["Partitioner"]
    Partitioner --> |"Partition 1"| BackendA["Backend A"]
    Partitioner --> |"Partition 2"| BackendB["Backend B"]
    Partitioner --> |"Partition 3"| BackendC["Backend C"]
    
    BackendA --> HostManager["Host Manager"]
    BackendB --> HostManager
    BackendC --> HostManager
    
    HostManager --> |"Coordinated Execution"| Result["Execution Result"]
```

The partitioning system allows parts of a model to execute on the most suitable backend, balancing performance, memory usage, and operation support.

Sources: [lib/ExecutionEngine/ExecutionEngine.cpp:267-317](), [tests/unittests/RecommendationSystemTest.cpp:44-178]()

By providing a consistent interface across diverse hardware targets, the Backend System enables Glow to efficiently compile and execute neural networks on a wide range of devices while abstracting hardware-specific details from the upper layers of the framework.

---

