<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/glow · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/modules/GlowDefaults.cmake](cmake/modules/GlowDefaults.cmake)
- [include/glow/Graph/Graph.h](include/glow/Graph/Graph.h)
- [include/glow/Runtime/HostManager/HostManager.h](include/glow/Runtime/HostManager/HostManager.h)
- [include/glow/Runtime/Provisioner/Provisioner.h](include/glow/Runtime/Provisioner/Provisioner.h)
- [include/glow/Runtime/RuntimeTypes.h](include/glow/Runtime/RuntimeTypes.h)
- [lib/Backends/Backends.cpp](lib/Backends/Backends.cpp)
- [lib/Backends/CMakeLists.txt](lib/Backends/CMakeLists.txt)
- [lib/Backends/CPU/CMakeLists.txt](lib/Backends/CPU/CMakeLists.txt)
- [lib/Backends/CPU/tests/CPUOperatorTest.cpp](lib/Backends/CPU/tests/CPUOperatorTest.cpp)
- [lib/Backends/Habana/tests/HabanaOperatorTest.cpp](lib/Backends/Habana/tests/HabanaOperatorTest.cpp)
- [lib/Backends/Interpreter/CMakeLists.txt](lib/Backends/Interpreter/CMakeLists.txt)
- [lib/Backends/Interpreter/Interpreter.cpp](lib/Backends/Interpreter/Interpreter.cpp)
- [lib/Backends/Interpreter/InterpreterNodes.cpp](lib/Backends/Interpreter/InterpreterNodes.cpp)
- [lib/Backends/NNPI/tests/NNPIHostManagerTest.cpp](lib/Backends/NNPI/tests/NNPIHostManagerTest.cpp)
- [lib/Backends/NNPI/tests/NNPIOperatorTest.cpp](lib/Backends/NNPI/tests/NNPIOperatorTest.cpp)
- [lib/Backends/OpenCL/CMakeLists.txt](lib/Backends/OpenCL/CMakeLists.txt)
- [lib/Backends/OpenCL/tests/OpenCLOperatorTest.cpp](lib/Backends/OpenCL/tests/OpenCLOperatorTest.cpp)
- [lib/Exporter/ONNXModelWriter.cpp](lib/Exporter/ONNXModelWriter.cpp)
- [lib/Graph/Graph.cpp](lib/Graph/Graph.cpp)
- [lib/Graph/Nodes.cpp](lib/Graph/Nodes.cpp)
- [lib/Runtime/HostManager/HostManager.cpp](lib/Runtime/HostManager/HostManager.cpp)
- [lib/Runtime/Provisioner/Provisioner.cpp](lib/Runtime/Provisioner/Provisioner.cpp)
- [tests/unittests/CMakeLists.txt](tests/unittests/CMakeLists.txt)
- [tests/unittests/GemmTest.cpp](tests/unittests/GemmTest.cpp)
- [tests/unittests/HostManagerTest.cpp](tests/unittests/HostManagerTest.cpp)
- [tests/unittests/OperatorTest.cpp](tests/unittests/OperatorTest.cpp)
- [tests/unittests/ProvisionerTest.cpp](tests/unittests/ProvisionerTest.cpp)
- [tests/unittests/RecommendationSystemTest.cpp](tests/unittests/RecommendationSystemTest.cpp)
- [tools/ClassGen/InstrGen.cpp](tools/ClassGen/InstrGen.cpp)
- [tools/ClassGen/NodeGen.cpp](tools/ClassGen/NodeGen.cpp)

</details>



Glow is a neural network compiler framework designed to optimize and execute machine learning models on a variety of hardware targets. It serves as an intermediary layer between high-level machine learning frameworks (like PyTorch, TensorFlow, or ONNX) and hardware accelerators, transforming neural network models into optimized executable code.

This document provides a comprehensive overview of the Glow architecture, its core components, and how they work together to enable efficient neural network inference.

## Purpose and Scope

The primary purpose of Glow is to take models from various frameworks, optimize them for performance, and then compile them to run efficiently on different hardware backends. Glow focuses on inference optimization rather than training, with key capabilities including:

- Importing models from various ML frameworks
- Optimizing neural network graphs
- Quantizing models for reduced memory usage and improved performance
- Partitioning models across multiple devices
- Generating optimized code for different hardware targets

For information about specific backend implementations, see [Backend System](#5). For details on the runtime execution system, see [Runtime System](#6).

Sources: [include/glow/Graph/Graph.h:322-328](). [lib/Graph/Graph.cpp:1-50](), [CMakeLists.txt:1-20]()

## High-Level Architecture

```mermaid
flowchart TD
    subgraph "External Models"
        PyTorch["PyTorch Models"]
        ONNX["ONNX Models"]
        Caffe2["Caffe2 Models"]
    end

    subgraph "Model Representation Layer"
        Importers["Model Importers"]
        Graph["High-Level Graph"]
        Module["Module"]
        Function["Function"]
    end

    subgraph "Intermediate Representation Layer"
        IRGen["IR Generator"]
        IROptimizer["IR Optimizer"]
    end

    subgraph "Backend Layer"
        Backends["Backend Interface"]
        CPU["CPU Backend\n(LLVM)"]
        OpenCL["OpenCL Backend"]
        NNPI["NNPI Backend"]
        Interpreter["Interpreter Backend"]
        Habana["Habana Backend"]
    end

    subgraph "Runtime Layer"
        Provisioner["Provisioner"]
        DeviceManager["Device Managers"]
        HostManager["Host Manager"]
        Executor["Executor"]
    end

    PyTorch --> Importers
    ONNX --> Importers
    Caffe2 --> Importers
    
    Importers --> Graph
    Graph --> IRGen
    Module --> Function
    Function --> Graph
    
    IRGen --> IROptimizer
    IROptimizer --> Backends
    
    Backends --> CPU
    Backends --> OpenCL
    Backends --> NNPI
    Backends --> Interpreter
    Backends --> Habana
    
    Backends --> Provisioner
    Provisioner --> DeviceManager
    DeviceManager --> HostManager
    HostManager --> Executor

    style "External Models" fill:#f5f5f5,stroke:#333
    style "Model Representation Layer" fill:#f5f5f5,stroke:#333
    style "Intermediate Representation Layer" fill:#f5f5f5,stroke:#333 
    style "Backend Layer" fill:#f5f5f5,stroke:#333
    style "Runtime Layer" fill:#f5f5f5,stroke:#333
```

Glow's architecture follows a layered design that separates the different stages of the compilation process:

1. **Model Representation Layer**: Responsible for ingesting models from various frameworks and representing them as Glow's high-level graph.
2. **Intermediate Representation Layer**: Transforms the high-level graph into a lower-level IR for optimization.
3. **Backend Layer**: Compiles the optimized IR for specific hardware targets.
4. **Runtime Layer**: Manages the execution of compiled models across available devices.

Sources: [lib/Graph/Graph.cpp:15-50](), [include/glow/Graph/Graph.h:62-322](), [lib/Backends/Backends.cpp:1-20](), [lib/Runtime/HostManager/HostManager.cpp:87-204]()

## Core Data Structures

At the heart of Glow's design are several key data structures that represent neural networks:

```mermaid
classDiagram
    class Module {
        +FunctionList functions_
        +TypesList types_
        +ConstList constants_
        +PlaceholderList placeholders_
        +createFunction()
        +createPlaceholder()
        +createConstant()
    }
    
    class Function {
        +NodesList nodes_
        +createNode()
        +verify()
    }
    
    class Node {
        +getKind()
        +getNthInput()
        +getNthResult()
        +verify()
    }
    
    class Storage {
        +isEqual()
        +getHash()
        +getDebugDesc()
    }
    
    class Constant {
        +Tensor payload_
        +assign()
    }
    
    class Placeholder {
        +isTraining()
    }
    
    class Tensor {
        +dims()
        +size()
        +getHandle()
    }
    
    class Type {
        +getElementType()
        +dims()
        +size()
    }
    
    Module "1" *-- "many" Function
    Module "1" *-- "many" Storage
    Function "1" *-- "many" Node
    Storage --|> Node
    Constant --|> Storage
    Placeholder --|> Storage
    Storage -- Tensor
    Tensor -- Type
```

1. **Module**: The top-level container for a neural network model
2. **Function**: Represents a computation graph of operations
3. **Node**: Base class for all operations in the graph
4. **Storage**: Special type of node that stores data (Constant or Placeholder)
5. **Tensor**: The underlying data container
6. **Type**: Describes the shape and element type of a tensor

Sources: [include/glow/Graph/Graph.h:62-105](), [lib/Graph/Graph.cpp:152-178](), [lib/Graph/Nodes.cpp:25-44]()

## Compilation Flow

```mermaid
flowchart LR
    Model[External Model] --> Importer[Model Importer]
    Importer --> Graph[High-Level Graph]
    Graph --> GraphOpt[Graph Optimizer]
    GraphOpt --> LoweredGraph[Lowered Graph]
    
    LoweredGraph --> IRGen[IR Generation]
    IRGen --> IRFunction[IR Function]
    IRFunction --> IROptimizer[IR Optimizer]
    
    IROptimizer --> BackendSpecific[Backend-Specific Compilation]
    BackendSpecific --> CompiledFunction[Compiled Function]
    
    CompiledFunction --> Provisioner[Provisioner]
    Provisioner --> DeviceManager[Device Manager]
    DeviceManager --> Runtime[Runtime Execution]
    
    subgraph "Graph Optimization"
        GraphOpt
        
        DCE[Dead Code Elimination] --> CSE[Common Subexpression Elimination]
        CSE --> FoldConstants[Constant Folding]
        FoldConstants --> OptBatchNorm[Optimize BatchNorm]
        OptBatchNorm --> TransposeOpts[Transpose Optimizations]
    end
```

The compilation process in Glow follows these steps:

1. **Model Import**: External models (ONNX, PyTorch, Caffe2) are imported into Glow's graph representation
2. **Graph Optimization**: The graph undergoes various optimizations like constant folding, CSE, DCE
3. **IR Generation**: The graph is lowered to Glow's IR
4. **IR Optimization**: Backend-independent IR optimizations are applied
5. **Backend Compilation**: Backend-specific compilation transforms the IR into executable code
6. **Provisioning**: The compiled function is provisioned to the appropriate device

Sources: [lib/Backends/Interpreter/Interpreter.cpp:31-77](), [lib/Runtime/Provisioner/Provisioner.cpp:45-204]()

## Backend System

Glow supports multiple backends for different hardware targets through a plugin architecture:

```mermaid
flowchart TD
    Backend["Backend Interface"] --> DeviceManager["Device Manager Interface"]
    
    Backend --> CPU["CPU Backend\n(LLVM)"]
    Backend --> OpenCL["OpenCL Backend"]
    Backend --> NNPI["NNPI Backend"]
    Backend --> Interpreter["Interpreter Backend"]
    Backend --> Habana["Habana Backend"]
    
    CPU --> CPUFunction["CPU Compiled Function"]
    OpenCL --> OpenCLFunction["OpenCL Compiled Function"]
    NNPI --> NNPIFunction["NNPI Compiled Function"]
    Interpreter --> InterpreterFunction["Interpreter Function"]
    Habana --> HabanaFunction["Habana Function"]
    
    DeviceManager --> CPUDeviceManager["CPU Device Manager"]
    DeviceManager --> OpenCLDeviceManager["OpenCL Device Manager"]
    DeviceManager --> NNPIDeviceManager["NNPI Device Manager"]
    DeviceManager --> InterpreterDeviceManager["Interpreter Device Manager"]
    DeviceManager --> HabanaDeviceManager["Habana Device Manager"]
```

Each backend implements two key interfaces:

1. **Backend**: Responsible for compiling the IR into backend-specific code
2. **Device Manager**: Manages the execution of compiled code on the target device

Glow currently includes several backends:

- **Interpreter**: A reference implementation that interprets the IR
- **CPU**: Generates optimized native code using LLVM
- **OpenCL**: Executes models on GPUs through OpenCL
- **NNPI**: Targets Intel's Neural Network Processor for Inference
- **Habana**: Targets Habana's Goya accelerators

Sources: [lib/Backends/Interpreter/Interpreter.cpp:78-568](), [lib/Backends/CPU/CMakeLists.txt:1-30](), [lib/Backends/OpenCL/CMakeLists.txt:1-15](), [CMakeLists.txt:8-13]()

## Runtime System

```mermaid
flowchart TD
    HostManager["HostManager"] --> Provisioner["Provisioner"]
    HostManager --> Executor["Executor"]
    
    Provisioner --> CompiledFunction["Compiled Functions"]
    Provisioner --> DeviceManager["Device Managers"]
    
    Executor --> DeviceManager
    DeviceManager --> Device["Hardware Devices"]
    
    HostManager -- "addNetwork()" --> User["User Application"]
    HostManager -- "runNetwork()" --> User
    
    CompiledFunction -.-> DeviceManager
```

The runtime system consists of several key components:

1. **Host Manager**: The central component that coordinates compilation and execution
2. **Provisioner**: Handles the provisioning of compiled functions to devices
3. **Executor**: Manages the execution of functions across devices
4. **Device Manager**: Interface between the runtime and backend devices

When a model is loaded, the Host Manager:
1. Optimizes the model for the target hardware
2. Potentially partitions the model across multiple devices
3. Provisions the compiled functions to the appropriate devices
4. Executes the model when requested

Sources: [lib/Runtime/HostManager/HostManager.cpp:87-204](), [lib/Runtime/Provisioner/Provisioner.cpp:45-90](), [include/glow/Runtime/HostManager/HostManager.h:1-30]()

## Key Features

### Model Partitioning

For large models or heterogeneous execution, Glow can partition a model across multiple devices:

```mermaid
flowchart TD
    Model["Neural Network Model"] --> Partitioner["Partitioner"]
    
    Partitioner --> Partition1["Partition 1\n(Device A)"]
    Partitioner --> Partition2["Partition 2\n(Device B)"]
    Partitioner --> Partition3["Partition 3\n(Device A)"]
    
    Partition1 --> Device1["Device A"]
    Partition2 --> Device2["Device B"]
    Partition3 --> Device1
    
    Device1 <--> Device2
```

### Quantization

Glow supports various quantization schemes to reduce model size and improve performance:

- Post-training quantization
- Calibration-based quantization
- Profile-guided quantization

### Operator Support

Glow supports a comprehensive set of neural network operators, including:

| Category | Operators |
|----------|-----------|
| Convolution | Conv2D, Conv3D, ConvTranspose, ChannelwiseQuantizedConvolution |
| Pooling | MaxPool, AvgPool, AdaptiveAvgPool |
| Normalization | BatchNorm, LayerNorm, LocalResponseNormalization |
| Activations | ReLU, Sigmoid, Tanh, PReLU |
| Math | Add, Mul, Sub, Div, Max, Min, MatMul |
| Tensor | Concat, Slice, Reshape, Transpose, Tile |
| Control Flow | TopK, ArgMax, ArgMin |

Sources: [tools/ClassGen/NodeGen.cpp:68-205](), [tools/ClassGen/InstrGen.cpp:80-130]()

## Conclusion

Glow provides a flexible and powerful framework for compiling neural networks across a variety of hardware targets. Its modular design allows for easy extension to new hardware backends and optimization techniques. By separating the concerns of model representation, optimization, and hardware-specific code generation, Glow enables efficient deployment of machine learning models in production environments.

For more detailed information about specific components, refer to the other sections in this wiki.

Sources: [include/glow/Graph/Graph.h:30-60](), [lib/Graph/Graph.cpp:1-50]()

---

