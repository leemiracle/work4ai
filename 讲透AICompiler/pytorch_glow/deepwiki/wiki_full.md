# Page: Overview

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

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Base/Tensor.h](include/glow/Base/Tensor.h)
- [include/glow/Base/Type.h](include/glow/Base/Type.h)
- [include/glow/Graph/Graph.h](include/glow/Graph/Graph.h)
- [include/glow/Graph/Node.h](include/glow/Graph/Node.h)
- [include/glow/Graph/Nodes.h](include/glow/Graph/Nodes.h)
- [lib/Backends/CPU/tests/CPUOperatorTest.cpp](lib/Backends/CPU/tests/CPUOperatorTest.cpp)
- [lib/Backends/Habana/tests/HabanaOperatorTest.cpp](lib/Backends/Habana/tests/HabanaOperatorTest.cpp)
- [lib/Backends/Interpreter/Interpreter.cpp](lib/Backends/Interpreter/Interpreter.cpp)
- [lib/Backends/Interpreter/InterpreterNodes.cpp](lib/Backends/Interpreter/InterpreterNodes.cpp)
- [lib/Backends/NNPI/tests/NNPIOperatorTest.cpp](lib/Backends/NNPI/tests/NNPIOperatorTest.cpp)
- [lib/Backends/OpenCL/tests/OpenCLOperatorTest.cpp](lib/Backends/OpenCL/tests/OpenCLOperatorTest.cpp)
- [lib/Base/Tensor.cpp](lib/Base/Tensor.cpp)
- [lib/Exporter/ONNXModelWriter.cpp](lib/Exporter/ONNXModelWriter.cpp)
- [lib/Graph/Graph.cpp](lib/Graph/Graph.cpp)
- [lib/Graph/Node.cpp](lib/Graph/Node.cpp)
- [lib/Graph/Nodes.cpp](lib/Graph/Nodes.cpp)
- [tests/unittests/BasicIRTest.cpp](tests/unittests/BasicIRTest.cpp)
- [tests/unittests/OperatorTest.cpp](tests/unittests/OperatorTest.cpp)
- [tests/unittests/TensorsTest.cpp](tests/unittests/TensorsTest.cpp)
- [tools/ClassGen/InstrBuilder.cpp](tools/ClassGen/InstrBuilder.cpp)
- [tools/ClassGen/InstrBuilder.h](tools/ClassGen/InstrBuilder.h)
- [tools/ClassGen/InstrGen.cpp](tools/ClassGen/InstrGen.cpp)
- [tools/ClassGen/MemberType.cpp](tools/ClassGen/MemberType.cpp)
- [tools/ClassGen/MemberType.h](tools/ClassGen/MemberType.h)
- [tools/ClassGen/NodeBuilder.cpp](tools/ClassGen/NodeBuilder.cpp)
- [tools/ClassGen/NodeBuilder.h](tools/ClassGen/NodeBuilder.h)
- [tools/ClassGen/NodeGen.cpp](tools/ClassGen/NodeGen.cpp)

</details>



This document provides an overview of the fundamental concepts and terminology used throughout the Glow neural network compiler framework. Understanding these core concepts is essential for working with Glow's APIs, extending its functionality, or optimizing models for deployment.

For detailed information about the compilation process, see [Core Representation](#2), and for information about specific backends, see [Backend System](#5).

## Graph Representation

Glow represents neural networks as computational graphs with a hierarchical structure. This section covers the main components of Glow's graph representation.

```mermaid
classDiagram
    class Module {
        +createFunction()
        +createPlaceholder()
        +createConstant()
        +uniqueType()
    }
    
    class Function {
        +createNode()
        +verify()
        +addNode()
    }
    
    class Node {
        +getKind()
        +getNthInput()
        +getNthResult()
        +verify()
        +hasSideEffects()
    }
    
    class NodeValue {
        +getNode()
        +getResNo()
        +getType()
    }
    
    class Storage {
        +getOutput()
    }
    
    class Constant {
        +getPayload()
    }
    
    class Placeholder {
        +isTraining()
    }
    
    Module "1" *-- "many" Function
    Module "1" *-- "many" Storage
    Function "1" *-- "many" Node
    Node "1" -- "many" NodeValue : produces
    Node "1" -- "many" NodeValue : consumes
    Storage --|> Node
    Constant --|> Storage
    Placeholder --|> Storage
```

### Module

A `Module` is the top-level container in Glow that owns:

- **Functions**: Computational graphs representing neural networks
- **Constants**: Statically allocated tensors with values (e.g., weights)
- **Placeholders**: Inputs and outputs of the network
- **Types**: A unique list of tensor types used in the network

The Module provides methods to create and manage these objects, ensuring type uniqueness through its `uniqueType()` method.

Sources: [include/glow/Graph/Graph.h:62-322](include/glow/Graph/Graph.h:62-322), [lib/Graph/Graph.cpp:152-179](lib/Graph/Graph.cpp:152-179)

### Function

A `Function` represents a computational graph that can be executed. It contains:

- **Nodes**: Operations in the computation graph
- **A reference to the parent Module**: For accessing shared resources
- **Unique node names**: To ensure naming uniqueness within the graph

Functions provide methods to create and add nodes to the graph, and to verify the graph's correctness.

Sources: [include/glow/Graph/Graph.h:329-448](include/glow/Graph/Graph.h:329-448), [lib/Graph/Graph.cpp:160-163](lib/Graph/Graph.cpp:160-163)

### Node

A `Node` represents an operation in the computational graph. Common characteristics of nodes include:

- **Kind**: The type of operation (e.g., Conv, MatMul, ReLU)
- **Inputs**: NodeValues consumed by the node
- **Results**: NodeValues produced by the node
- **Types**: Types of the result values
- **Predicate**: Optional value that conditions the execution of the node

Sources: [include/glow/Graph/Node.h:45-193](include/glow/Graph/Node.h:45-193), [lib/Graph/Node.cpp](lib/Graph/Node.cpp)

### NodeValue

A `NodeValue` represents the output of a Node, consisting of:
- A reference to the producing node
- The result number (as a node can have multiple outputs)
- The type of the output

NodeValues are used to connect nodes together, creating the edges in the computational graph.

Sources: [include/glow/Graph/NodeValue.h](include/glow/Graph/NodeValue.h)

### Storage

`Storage` is the base class for `Constant` and `Placeholder` nodes. It represents a named tensor in the graph that:
- Has a single output value
- Has a type that defines its shape and element type
- Has a layout (e.g., NHWC or NCHW for 4D tensors)

Sources: [include/glow/Graph/Nodes.h:33-81](include/glow/Graph/Nodes.h:33-81), [lib/Graph/Nodes.cpp:25-107](lib/Graph/Nodes.cpp:25-107)

### Constant

A `Constant` is a type of Storage that holds a fixed tensor value (like weights and biases). It:
- Contains a tensor payload
- Cannot be modified during runtime
- Is typically serialized with the model

Sources: [include/glow/Graph/Nodes.h:83-138](include/glow/Graph/Nodes.h:83-138), [lib/Graph/Nodes.cpp:30-32](lib/Graph/Nodes.cpp:30-32)

### Placeholder

A `Placeholder` is a type of Storage that represents inputs and outputs of the network. It:
- Does not have a built-in value
- Must be bound to a tensor at runtime via PlaceholderBindings
- Can be marked as trainable for use in training

Sources: [include/glow/Graph/Nodes.h:140-182](include/glow/Graph/Nodes.h:140-182), [lib/Graph/Nodes.cpp:34-36](lib/Graph/Nodes.cpp:34-36)

## Types and Tensors

Glow uses a strong type system to represent tensors and their elements.

```mermaid
classDiagram
    class Type {
        +ElemKind elemKind
        +dim_t[] dims
        +float scale
        +int32_t offset
        +getElementType()
        +size()
        +getSizeInBytes()
    }
    
    class Tensor {
        +char* data
        +Type type
        +dims()
        +size()
        +getHandle()
        +zero()
        +isUnowned()
    }
    
    class Handle {
        +at()
        +raw()
        +slice()
        +copy()
    }
    
    Tensor -- Type : has >
    Tensor <-- Handle : accesses
```

### Type

A `Type` defines the shape and element type of a tensor:

- **Element Kind (ElemKind)**: Defines the data type of tensor elements (e.g., FloatTy, Int8QTy, Float16Ty)
- **Dimensions (dims)**: Array of dimension sizes
- **Scale and Offset**: Used for quantized types to convert between real and quantized values
- **Methods**: For comparing types, calculating sizes, and more

Types in a Module are uniqued, meaning identical types share the same memory address for efficient comparison.

Sources: [include/glow/Base/Type.h](include/glow/Base/Type.h)

### Tensor

A `Tensor` represents an n-dimensional array of values:

- **Data Pointer**: Points to the raw memory containing tensor elements
- **Type**: Defines the shape and element type of the tensor
- **Device Residency**: Information about whether the tensor resides on a device
- **Methods**: For tensor initialization, manipulation, and access

Tensors provide type-safe access to their data through handles.

Sources: [include/glow/Base/Tensor.h:132-1000](include/glow/Base/Tensor.h:132-1000), [lib/Base/Tensor.cpp](lib/Base/Tensor.cpp)

### Handle

A `Handle<T>` provides type-safe access to tensor data:

- **Template Parameter**: The C++ type corresponding to the tensor's element kind
- **Methods**: For accessing elements, slicing, copying, and arithmetic operations

Handles make it safer and more convenient to work with tensor data than raw pointers.

Sources: [include/glow/Base/Tensor.h:1000-2000](include/glow/Base/Tensor.h:1000-2000)

## Compilation Process

Glow transforms neural networks through several representations for optimization and code generation.

```mermaid
flowchart TD
    InputModel["Input Model\n(ONNX/PyTorch/Caffe2)"] --> Graph["High-Level Graph\n(Function)"]
    Graph --> Optimizer["Graph Optimizer"]
    Optimizer --> LoweredGraph["Lowered Graph\n(Function)"]
    LoweredGraph --> IRGen["IR Generator"]
    IRGen --> IRFunction["IR Function"]
    IRFunction --> IROptimizer["IR Optimizer"]
    IROptimizer --> BackendCompile["Backend-Specific Compilation"]
    BackendCompile --> CompiledFunction["Compiled Function"]
    CompiledFunction --> DeviceManager["Device Manager"]
    DeviceManager --> HostManager["Host Manager"]
    HostManager --> Execution["Execution"]
```

### Graph Representation

The high-level graph representation uses `Function`s, `Node`s, and `NodeValue`s to represent computation. This representation:

- Is close to the input model's representation
- Allows for high-level optimizations (e.g., operator fusion, dead code elimination)
- Is backend-independent

Sources: [include/glow/Graph/Graph.h](include/glow/Graph/Graph.h), [lib/Graph/Graph.cpp](lib/Graph/Graph.cpp)

### IR Representation

The IR (Intermediate Representation) is a lower-level representation optimized for code generation:

- Uses a linear sequence of instructions
- Has explicit memory allocations and deallocations
- Supports backend-specific optimizations

Sources: [tools/ClassGen/InstrGen.cpp](tools/ClassGen/InstrGen.cpp), [tools/ClassGen/InstrBuilder.cpp](tools/ClassGen/InstrBuilder.cpp)

### Compiled Function

A `CompiledFunction` is the final product of compilation, ready for execution:

- Contains backend-specific code or data
- Implements a common interface for execution
- Can be created by different backends with different implementations

Sources: [lib/Backends/Interpreter/Interpreter.cpp:52-77](lib/Backends/Interpreter/Interpreter.cpp:52-77)

## Backend System

Glow can target different hardware through its backend system.

```mermaid
classDiagram
    class Backend {
        <<interface>>
        +isOpSupported()
        +compile()
        +shouldLower()
        +createDeviceManager()
    }
    
    class DeviceManager {
        <<interface>>
        +addNetwork()
        +runFunction()
        +evictNetwork()
    }
    
    class CompiledFunction {
        <<interface>>
        +execute()
    }
    
    class HostManager {
        +addNetwork()
        +runNetwork()
        +removeNetwork()
    }
    
    class CPUBackend {
        +compile()
        +isOpSupported()
    }
    
    class InterpreterBackend {
        +compile()
        +isOpSupported()
    }
    
    class OpenCLBackend {
        +compile()
        +isOpSupported()
    }
    
    Backend <|-- CPUBackend
    Backend <|-- InterpreterBackend
    Backend <|-- OpenCLBackend
    Backend -- DeviceManager : creates >
    DeviceManager -- CompiledFunction : executes >
    HostManager -- DeviceManager : manages >
```

### Backend

A `Backend` is an interface for different hardware targets:

- **Methods**: For checking operator support, compilation, and device management
- **Implementations**: CPU, Interpreter, OpenCL, NNPI, etc.

Each backend implements methods for compiling and optimizing networks for its target hardware.

Sources: [lib/Backends/Interpreter/Interpreter.cpp:30-100](lib/Backends/Interpreter/Interpreter.cpp:30-100), [lib/Backends/CPU/tests/CPUOperatorTest.cpp](lib/Backends/CPU/tests/CPUOperatorTest.cpp), [lib/Backends/OpenCL/tests/OpenCLOperatorTest.cpp](lib/Backends/OpenCL/tests/OpenCLOperatorTest.cpp)

### Device Manager

A `DeviceManager` manages execution on a specific device:

- **Methods**: For adding, running, and evicting networks
- **Implementation**: Backend-specific for each hardware target

Device managers abstract away device-specific details like memory management and execution.

Sources: [include/glow/Base/Tensor.h:70-130](include/glow/Base/Tensor.h:70-130)

### Host Manager

A `HostManager` coordinates execution across multiple devices:

- **Methods**: For adding, running, and removing networks
- **Features**: Partitioning, load balancing, and device coordination

The Host Manager enables heterogeneous execution across different hardware targets.

Sources: [lib/Graph/Graph.cpp:370-415](lib/Graph/Graph.cpp:370-415)

## Common Operators

Glow supports a wide range of neural network operators.

| Category | Examples | Description |
|----------|----------|-------------|
| **Convolution** | Convolution, ConvTranspose | 2D and 3D convolutions with various configurations |
| **Pooling** | MaxPool, AvgPool, AdaptiveAvgPool | Various pooling operations |
| **Activations** | ReLU, Sigmoid, Tanh | Element-wise non-linear functions |
| **Basic Math** | Add, Sub, Mul, Div | Element-wise arithmetic operations |
| **Matrix Operations** | MatMul, BatchMatMul | Matrix multiplication operations |
| **Normalization** | BatchNorm, LayerNorm, LocalResponseNorm | Various normalization techniques |
| **Reduction** | ReduceAdd, ReduceMin, ReduceMax | Operations to reduce tensor dimensions |
| **Data Movement** | Transpose, Reshape, Concat | Operations that rearrange data |
| **Comparison** | CmpLT, CmpLTE, CmpEQ | Comparison operations |
| **Loss Functions** | SoftMax, CrossEntropyLoss | Commonly used for training |

Operators can be broadly categorized into:

- **Data Parallel**: Operations that can be applied independently to each element
- **Stateful**: Operations that maintain state between invocations
- **Side-Effect Operations**: Operations that affect the system beyond their outputs

Each operator is implemented in the high-level graph as a Node subclass and in the IR as one or more Instructions.

Sources: [tools/ClassGen/NodeGen.cpp:40-200](tools/ClassGen/NodeGen.cpp:40-200), [tools/ClassGen/InstrGen.cpp:47-150](tools/ClassGen/InstrGen.cpp:47-150), [lib/Backends/Interpreter/InterpreterNodes.cpp:280-350](lib/Backends/Interpreter/InterpreterNodes.cpp:280-350)

## Data Types

Glow supports various data types for tensors, enabling different precision and quantization options.

| Category | Types | Description |
|----------|-------|-------------|
| **Floating point** | FloatTy, Float16Ty, BFloat16Ty | Full and reduced precision floating point types |
| **Integer** | Int8QTy, Int16QTy, Int32QTy | Quantized integer types with scale/offset |
| **Standard integer** | Int32ITy, Int64ITy | Non-quantized integer types |
| **Boolean** | BoolTy | Boolean type for comparison results |
| **Fused types** | FusedQTy | Types with fused scale/offset metadata |

### Quantization

Quantization in Glow converts floating-point values to integer representations:

- **Scale and Offset**: Define the mapping between quantized and real values:
  ```
  real_value = scale * (quantized_value - offset)
  ```
- **Quantization Precision**: Int8, Int16, and Int32 for different accuracy-size tradeoffs
- **Quantization Granularity**: Per-tensor, per-channel, or rowwise quantization

Sources: [include/glow/Base/Type.h:40-100](include/glow/Base/Type.h:40-100), [tests/unittests/OperatorTest.cpp:182-200](tests/unittests/OperatorTest.cpp:182-200)

## Node-Builder System

Glow uses a node builder system to define operators consistently:

- **NodeBuilder**: Defines the signature and properties of nodes
- **InstrBuilder**: Defines the signature and properties of instructions
- **Class Generation**: Generates C++ classes from these definitions
- **Member Types**: Defines the supported parameter types for nodes and instructions

This system ensures consistency between node and instruction definitions and enables automatic code generation.

Sources: [tools/ClassGen/MemberType.h](tools/ClassGen/MemberType.h), [tools/ClassGen/NodeBuilder.h](tools/ClassGen/NodeBuilder.h), [tools/ClassGen/NodeBuilder.cpp](tools/ClassGen/NodeBuilder.cpp), [tools/ClassGen/InstrBuilder.h](tools/ClassGen/InstrBuilder.h), [tools/ClassGen/InstrBuilder.cpp](tools/ClassGen/InstrBuilder.cpp)

---

# Page: Core Representation

# Core Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Graph/Graph.h](include/glow/Graph/Graph.h)
- [include/glow/Graph/Node.h](include/glow/Graph/Node.h)
- [include/glow/Graph/Nodes.h](include/glow/Graph/Nodes.h)
- [lib/Backends/CPU/tests/CPUOperatorTest.cpp](lib/Backends/CPU/tests/CPUOperatorTest.cpp)
- [lib/Backends/Habana/tests/HabanaOperatorTest.cpp](lib/Backends/Habana/tests/HabanaOperatorTest.cpp)
- [lib/Backends/Interpreter/Interpreter.cpp](lib/Backends/Interpreter/Interpreter.cpp)
- [lib/Backends/Interpreter/InterpreterNodes.cpp](lib/Backends/Interpreter/InterpreterNodes.cpp)
- [lib/Backends/NNPI/tests/NNPIOperatorTest.cpp](lib/Backends/NNPI/tests/NNPIOperatorTest.cpp)
- [lib/Backends/OpenCL/tests/OpenCLOperatorTest.cpp](lib/Backends/OpenCL/tests/OpenCLOperatorTest.cpp)
- [lib/Exporter/ONNXModelWriter.cpp](lib/Exporter/ONNXModelWriter.cpp)
- [lib/Graph/Graph.cpp](lib/Graph/Graph.cpp)
- [lib/Graph/Node.cpp](lib/Graph/Node.cpp)
- [lib/Graph/Nodes.cpp](lib/Graph/Nodes.cpp)
- [tests/unittests/BasicIRTest.cpp](tests/unittests/BasicIRTest.cpp)
- [tests/unittests/OperatorTest.cpp](tests/unittests/OperatorTest.cpp)
- [tools/ClassGen/InstrBuilder.cpp](tools/ClassGen/InstrBuilder.cpp)
- [tools/ClassGen/InstrBuilder.h](tools/ClassGen/InstrBuilder.h)
- [tools/ClassGen/InstrGen.cpp](tools/ClassGen/InstrGen.cpp)
- [tools/ClassGen/MemberType.cpp](tools/ClassGen/MemberType.cpp)
- [tools/ClassGen/MemberType.h](tools/ClassGen/MemberType.h)
- [tools/ClassGen/NodeBuilder.cpp](tools/ClassGen/NodeBuilder.cpp)
- [tools/ClassGen/NodeBuilder.h](tools/ClassGen/NodeBuilder.h)
- [tools/ClassGen/NodeGen.cpp](tools/ClassGen/NodeGen.cpp)

</details>



This document describes the core data structures and classes used to represent neural networks in the Glow compiler. It explains how Glow organizes computational graphs, manages data, and represents operations.

The Core Representation serves as the foundation for Glow's execution model and optimization passes. It defines the structured in-memory representation of neural networks before they're lowered to Glow's Intermediate Representation (IR). For details about the lower-level IR, see [Intermediate Representation (IR)](#2.3).

## High-Level Architecture

Glow's Core Representation follows a hierarchical structure that enables flexible model management and optimization.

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
        +uniqueType()
    }
    class Function {
        +NodesList nodes_
        +createNode()
        +verify()
    }
    class Node {
        +SmallVector~TypeRef~ types_
        +Function* parent_
        +getType()
        +getParent()
    }
    class Storage {
        +getOutput()
    }
    class Constant {
        +Tensor payload_
        +getPayload()
    }
    class Placeholder {
        +isTraining
        +static_
    }
    
    Module "1" *-- "many" Function
    Module "1" *-- "many" Storage
    Function "1" *-- "many" Node
    Node <|-- Storage
    Storage <|-- Constant
    Storage <|-- Placeholder
```

**Figure 1: Core Representation Class Hierarchy**

Sources: [include/glow/Graph/Graph.h:62-322](), [include/glow/Graph/Nodes.h:33-81](), [include/glow/Graph/Nodes.h:83-156](), [include/glow/Graph/Node.h:44-76]()

## Module

The Module is the top-level container for a neural network model in Glow. It owns and manages all components of the model.

### Key Responsibilities

1. **Function Management**: Contains and owns all computational graphs (Functions)
2. **Storage Management**: Owns Constants and Placeholders
3. **Type Management**: Maintains unique set of Types
4. **Name Management**: Ensures unique naming of nodes and storage nodes

### Key Components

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
        +uniqueType()
        +verify()
        +dumpDAG()
    }

    class Type {
        +ElemKind elemTy
        +llvm::ArrayRef~dim_t~ dims
        +float scale
        +int32_t offset
    }

    Module "1" *-- "many" Type : manages uniqued types
```

**Figure 2: Module Structure and Type System**

Sources: [include/glow/Graph/Graph.h:62-322](), [lib/Graph/Graph.cpp:560-603]()

### Type System

The Module maintains a unique set of Types through the `uniqueType()` method. This ensures that identical types share the same memory, reducing memory usage.

```cpp
TypeRef Module::uniqueType(const Type &T) {
  for (auto &tp : types_) {
    if (T.isEqual(tp)) {
      return &tp;
    }
  }
  return &*types_.insert(types_.begin(), T);
}
```

Types in Glow represent tensor shapes and element types:

| Property | Description |
|----------|-------------|
| Element Kind | Data type (FloatTy, Int8QTy, Int32ITy, etc.) |
| Dimensions | Shape as array of dimension sizes |
| Scale & Offset | For quantized types only |
| Strides | Optional custom memory layout |

Sources: [lib/Graph/Graph.cpp:560-603]()

## Function

A Function represents a computational graph in Glow. It contains a collection of nodes that perform operations on tensors.

### Key Responsibilities

1. **Node Management**: Contains and owns all computational nodes
2. **Graph Building**: Provides methods to create and add different types of nodes
3. **Graph Validation**: Verifies that the graph is well-formed

```mermaid
flowchart TD
    A["Module"] --> |contains| B["Function"]
    B --> |owns| C["Nodes"]
    C --> |have| D["Inputs/Outputs"]
    D --> |are| E["NodeValues"]
    E --> |point to| C
    F["Placeholders"] --> |provide data to| C
    C --> |produce data for| G["Result Nodes"]
```

**Figure 3: Function and Node Relationships**

Sources: [include/glow/Graph/Graph.h:329-464](), [lib/Graph/Graph.cpp:160-163]()

### Node Management

Functions store nodes in an intrusive linked list (`NodesList`), allowing efficient insertion and traversal. New nodes are added via the `addNode()` method:

```cpp
template <class NodeTy> NodeTy *addNode(NodeTy *N) {
  N->setName(Module::uniqueName(N->getName(), parent_->usedStorageNames_,
                                uniqueNodeNames_, parent_->originalNames_));
  parent_->registerNodeName(N->getName());
  nodes_.push_back(N);
  logCtx_->logNodeCreation(*N);
  return N;
}
```

Sources: [include/glow/Graph/Graph.h:417-428]()

## Node System

Nodes are the building blocks of computation in Glow. Each node represents an operation that takes input tensors and produces output tensors.

### Node Base Class

The `Node` class is the base class for all operations in Glow, with these key properties:

1. **Kind**: Specifies the operation type (Conv, MatMul, etc.)
2. **Results**: Output tensors produced by the node
3. **Parent Function**: The function containing this node
4. **Predicate**: Optional condition that guards execution

```mermaid
classDiagram
    class Node {
        +getKind() Kind
        +getNumResults() unsigned
        +getNthResult(idx) NodeValue
        +getParent() Function*
        +getUsers() list~NodeUse~
        +hasSideEffects() bool
    }
    
    class NodeValue {
        +Node* node_
        +unsigned resNo_
        +getNode() Node*
        +getResNo() unsigned
        +getType() TypeRef
    }
    
    class Storage {
        +getOutput() NodeValue
    }
    
    Node <-- NodeValue : references
    Node <|-- Storage
    Storage <|-- Constant
    Storage <|-- Placeholder
```

**Figure 4: Node Class Hierarchy and NodeValue**

Sources: [include/glow/Graph/Node.h:44-88](), [include/glow/Graph/Nodes.h:33-81]()

### NodeValue

`NodeValue` is a reference to a specific result of a node. It contains:
- A pointer to the producing node
- The result number (for nodes with multiple outputs)

NodeValues are used to connect nodes together, forming the computational graph.

Sources: [include/glow/Graph/NodeValue.h]()

## Storage Nodes

Storage nodes represent data in the graph but don't perform computation. They are the sources and sinks of data in the graph.

### Types of Storage Nodes

1. **Constant**: Contains immutable tensor data
   - Stores actual tensor values in the `payload_` field
   - Used for weights, biases, and other fixed parameters

2. **Placeholder**: Represents external input/output
   - Acts as a named slot for tensors to be provided at runtime
   - Can be marked as trainable for learnable parameters
   - Can be static (for graph-invariant values)

```mermaid
classDiagram
    class Storage {
        +getOutput() NodeValue
        +getType() TypeRef
        +dims() llvm::ArrayRef~dim_t~
        +getElementType() ElemKind
        +getLayout() std::string
    }
    
    class Constant {
        -Tensor payload_
        +getPayload() const Tensor&
        +getPayloadMutable() Tensor&
        +assign(Tensor*)
    }
    
    class Placeholder {
        -bool isTraining_
        -bool static_
        +isTraining() bool
        +setTraining(bool)
        +isStatic() bool
    }
    
    Storage <|-- Constant
    Storage <|-- Placeholder
```

**Figure 5: Storage Node Class Hierarchy**

Sources: [include/glow/Graph/Nodes.h:33-156](), [lib/Graph/Nodes.cpp:25-107]()

## Data Flow Model

Data flows through the graph from inputs (Placeholders) through computational nodes to outputs (saved Placeholders).

```mermaid
flowchart LR
    subgraph Inputs
        p1["Placeholder (Input)"]
        p2["Placeholder (Input)"]
    end
    
    subgraph Computation
        n1["Conv Node"]
        n2["ReLU Node"]
        n3["MaxPool Node"]
        n4["FullyConnected Node"]
    end
    
    subgraph Parameters
        c1["Constant (Weights)"]
        c2["Constant (Bias)"]
        c3["Constant (Weights)"]
        c4["Constant (Bias)"]
    end
    
    subgraph Outputs
        o1["Save Node"]
        o2["Placeholder (Output)"]
    end
    
    p1 --> n1
    c1 --> n1
    c2 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
    c3 --> n4
    c4 --> n4
    n4 --> o1
    o1 --> o2
```

**Figure 6: Data Flow in Glow's Computational Graph**

Sources: [include/glow/Graph/Graph.h:462-5730](), [lib/Graph/Graph.cpp:613-740]()

## Creating Network Components

### Creating a Module and Function

To create a neural network in Glow, you start by creating a Module and adding a Function:

```cpp
Module mod;
Function *F = mod.createFunction("main");
```

### Adding Placeholders

Input and output tensors are represented by Placeholders:

```cpp
auto *input = mod.createPlaceholder(ElemKind::FloatTy, {1, 28, 28, 1}, "input", false);
auto *output = mod.createPlaceholder(ElemKind::FloatTy, {1, 10}, "output", false);
```

### Creating Computational Nodes

Nodes are created through Function methods:

```cpp
auto *conv = F->createConv("conv", input, 16, 5, 1, 2);
auto *relu = F->createRELU("relu", conv);
auto *pool = F->createMaxPool("pool", relu, 2, 2, 0);
// ... more layers
```

### Creating Constants

Weights and biases are created as Constants:

```cpp
auto *weights = mod.createConstant(ElemKind::FloatTy, {784, 10}, "weights");
// Initialize weights with values...
```

Sources: [lib/Graph/Graph.cpp:174-179](), [lib/Graph/Graph.cpp:629-654]()

## Type Management

Glow's Type system is a crucial part of the Core Representation, providing information about tensor shapes and element types.

### Type Creation and Uniquing

The Module ensures that identical types share the same memory through type uniquing:

```cpp
TypeRef floatType = mod.uniqueType(ElemKind::FloatTy, {1, 28, 28, 1});
TypeRef quantizedType = mod.uniqueType(ElemKind::Int8QTy, {1, 28, 28, 1}, 0.125, 5);
```

### Element Types

Glow supports various element types:

| Element Kind | Description |
|--------------|-------------|
| FloatTy      | 32-bit floating point |
| Float16Ty    | 16-bit floating point |
| BFloat16Ty   | Brain floating point format |
| Int8QTy      | 8-bit quantized integer |
| Int16QTy     | 16-bit quantized integer |
| Int32ITy     | 32-bit integer |
| Int64ITy     | 64-bit integer |
| BoolTy       | Boolean |

Sources: [lib/Graph/Graph.cpp:560-603]()

## Verification

The Core Representation includes verification methods to ensure graphs are well-formed:

- `Module::verify()`: Checks module-level invariants
- `Function::verify()`: Ensures the function's graph is valid
- Node-specific verification methods: Check constraints for each operation type

For example, convolution nodes verify that filter dimensions match input channels, padding is valid, etc.

Sources: [lib/Graph/Graph.cpp:210-235](), [lib/Graph/Nodes.cpp:172-318]()

---

The Core Representation in Glow provides a flexible and powerful system for representing neural networks. It serves as the foundation for the rest of the compiler pipeline, enabling graph-level optimizations before lowering to the Intermediate Representation (IR) for backend-specific code generation.

---

# Page: Graph Representation

# Graph Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Graph/Graph.h](include/glow/Graph/Graph.h)
- [include/glow/Graph/Node.h](include/glow/Graph/Node.h)
- [include/glow/Graph/Nodes.h](include/glow/Graph/Nodes.h)
- [lib/Backends/CPU/tests/CPUOperatorTest.cpp](lib/Backends/CPU/tests/CPUOperatorTest.cpp)
- [lib/Backends/Habana/tests/HabanaOperatorTest.cpp](lib/Backends/Habana/tests/HabanaOperatorTest.cpp)
- [lib/Backends/Interpreter/Interpreter.cpp](lib/Backends/Interpreter/Interpreter.cpp)
- [lib/Backends/Interpreter/InterpreterNodes.cpp](lib/Backends/Interpreter/InterpreterNodes.cpp)
- [lib/Backends/NNPI/tests/NNPIOperatorTest.cpp](lib/Backends/NNPI/tests/NNPIOperatorTest.cpp)
- [lib/Backends/OpenCL/tests/OpenCLOperatorTest.cpp](lib/Backends/OpenCL/tests/OpenCLOperatorTest.cpp)
- [lib/Exporter/ONNXModelWriter.cpp](lib/Exporter/ONNXModelWriter.cpp)
- [lib/Graph/Graph.cpp](lib/Graph/Graph.cpp)
- [lib/Graph/Node.cpp](lib/Graph/Node.cpp)
- [lib/Graph/Nodes.cpp](lib/Graph/Nodes.cpp)
- [tests/unittests/BasicIRTest.cpp](tests/unittests/BasicIRTest.cpp)
- [tests/unittests/OperatorTest.cpp](tests/unittests/OperatorTest.cpp)
- [tools/ClassGen/InstrBuilder.cpp](tools/ClassGen/InstrBuilder.cpp)
- [tools/ClassGen/InstrBuilder.h](tools/ClassGen/InstrBuilder.h)
- [tools/ClassGen/InstrGen.cpp](tools/ClassGen/InstrGen.cpp)
- [tools/ClassGen/MemberType.cpp](tools/ClassGen/MemberType.cpp)
- [tools/ClassGen/MemberType.h](tools/ClassGen/MemberType.h)
- [tools/ClassGen/NodeBuilder.cpp](tools/ClassGen/NodeBuilder.cpp)
- [tools/ClassGen/NodeBuilder.h](tools/ClassGen/NodeBuilder.h)
- [tools/ClassGen/NodeGen.cpp](tools/ClassGen/NodeGen.cpp)

</details>



This page explains how neural networks are represented in Glow's high-level graph structure. The graph representation forms the foundation of the compiler pipeline, serving as the initial representation before lowering to Intermediate Representation (IR) for optimization and code generation. For information about the IR level representation, see [Intermediate Representation (IR)](#2.3).

## Core Components of the Graph Representation

Glow's graph representation consists of three primary components: Module, Function, and Node. These components work together to define the structure and behavior of neural networks.

```mermaid
classDiagram
    class Module {
        +functions_: FunctionList
        +constants_: ConstList
        +placeholders_: PlaceholderList
        +createFunction()
        +createPlaceholder()
        +createConstant()
        +uniqueType()
    }
    
    class Function {
        +nodes_: NodesList
        +parent_: Module*
        +addNode()
        +createNode()
        +verify()
    }
    
    class Node {
        +types_: TypeRef[]
        +parent_: Function*
        +getNumResults()
        +getNthResult()
    }
    
    class NodeValue {
        +node_: Node*
        +resNo_: unsigned
        +getNode()
        +getResNo()
        +getType()
    }
    
    Module "1" *-- "many" Function
    Function "1" *-- "many" Node
    Node "1" -- "many" NodeValue : produces
    Node "1" -- "many" NodeValue : consumes
```

Sources: [include/glow/Graph/Graph.h:62-322](include/glow/Graph/Graph.h:62-322), [include/glow/Graph/Node.h:45-97](include/glow/Graph/Node.h:45-97)

### Module

A `Module` is the top-level container for a neural network model in Glow. It holds:

1. **Functions** - The computational graphs that define the model's behavior
2. **Constants** - The model weights and other fixed values
3. **Placeholders** - The inputs and outputs of the network

The Module is responsible for creating and managing these components, as well as managing a uniqued set of types used throughout the model.

```cpp
class Module final {
  FunctionList functions_;
  TypesList types_{};
  ConstList constants_;
  PlaceholderList placeholders_;
  // ...
};
```

Sources: [lib/Graph/Graph.cpp:62-510](lib/Graph/Graph.cpp:62-510), [include/glow/Graph/Graph.h:62-152](include/glow/Graph/Graph.h:62-152)

### Function

A `Function` represents a computational graph composed of nodes. It's analogous to a function in traditional programming languages - it takes inputs, performs computations, and produces outputs.

Functions are containers for nodes and provide methods to create various node types like convolutions, pooling operations, and activation functions.

```cpp
class Function : public IRContainer {
  NodesList nodes_;
  Module *parent_;
  // ...
};
```

Sources: [include/glow/Graph/Graph.h:329-442](include/glow/Graph/Graph.h:329-442), [lib/Graph/Graph.cpp:152-166](lib/Graph/Graph.cpp:152-166)

### Node and NodeValue

At the core of the graph representation is the `Node` class. Nodes represent operations in the neural network, such as convolutions, pooling, or activation functions.

Key characteristics of nodes:
- Each node may have multiple inputs and outputs
- Nodes are owned by a Function
- Nodes have types for each of their results

`NodeValue` is a reference to one specific result of a Node. It's the primary mechanism for connecting nodes in the computational graph, acting as the "wire" that carries data between operations.

```cpp
class Node {
  llvm::SmallVector<TypeRef, 6> types_;
  Function *parent_{nullptr};
  // ...
};

class NodeValue {
  Node *node_; // The node that this value is referencing
  unsigned resNo_; // The result number in the node
};
```

Sources: [include/glow/Graph/Node.h:45-97](include/glow/Graph/Node.h:45-97), [lib/Graph/Node.cpp:16-22](lib/Graph/Node.cpp:16-22)

## Node Hierarchy

Glow's graph representation uses a well-defined node hierarchy to represent different parts of a neural network. This hierarchy builds on the base `Node` class to provide specialized functionality.

```mermaid
classDiagram
    class Node {
        +types_: TypeRef[]
        +parent_: Function*
        +getNumResults()
        +getNthResult()
    }
    
    class Storage {
        +layout_: string
        +getOutput()
    }
    
    class Constant {
        +payload_: Tensor
        +getPayload()
    }
    
    class Placeholder {
        +isTraining_: bool
        +getType()
    }
    
    class ComputeNode {
        +verify()
        +getInputs()
        +getOutputs()
    }
    
    class ConvolutionNode {
        +Input: NodeValue
        +Filter: NodeValue
        +Bias: NodeValue
        +Kernels: VectorUnsigned
        +Strides: VectorUnsigned
        +Pads: VectorUnsigned
    }
    
    class MaxPoolNode {
        +Input: NodeValue
        +Kernels: VectorUnsigned
        +Strides: VectorUnsigned
        +Pads: VectorUnsigned
    }
    
    class SaveNode {
        +Input: NodeValue
        +Output: NodeValue
        +getPlaceholder()
    }
    
    Node <|-- Storage
    Storage <|-- Constant
    Storage <|-- Placeholder
    Node <|-- ComputeNode
    ComputeNode <|-- ConvolutionNode
    ComputeNode <|-- MaxPoolNode
    Node <|-- SaveNode
```

Sources: [include/glow/Graph/Nodes.h:33-135](include/glow/Graph/Nodes.h:33-135), [lib/Graph/Nodes.cpp:25-166](lib/Graph/Nodes.cpp:25-166)

### Storage Nodes

`Storage` is an abstract class that serves as a base for nodes that hold data. There are two main types of storage nodes:

1. **Constant**: Holds immutable data like weights and biases that don't change during execution
2. **Placeholder**: Represents inputs to the network that are provided at runtime, or outputs that will be produced

```cpp
class Storage : public Node {
  const std::string layout_;
  // ...
};

class Constant : public Storage {
  Tensor payload_;
  // ...
};

class Placeholder : public Storage {
  bool isTraining_;
  bool isStatic_{false};
  // ...
};
```

Sources: [include/glow/Graph/Nodes.h:33-135](include/glow/Graph/Nodes.h:33-135), [lib/Graph/Nodes.cpp:25-135](lib/Graph/Nodes.cpp:25-135)

### Computation Nodes

Most nodes in a graph are computation nodes that perform operations on their inputs to produce outputs. Glow includes a wide variety of computation node types:

- Basic mathematical operations: Add, Subtract, Multiply, Divide
- Neural network layers: Convolution, FullyConnected, MaxPool, AvgPool
- Activation functions: ReLU, Sigmoid, Tanh
- Data manipulation: Reshape, Transpose, Concat, Slice
- And many others

Each node type implements the `verify()` method to ensure its correctness and the `getInputs()` and `getOutputs()` methods to access its connections.

Sources: [tools/ClassGen/NodeGen.cpp:40-730](tools/ClassGen/NodeGen.cpp:40-730), [lib/Graph/Nodes.cpp:154-373](lib/Graph/Nodes.cpp:154-373)

## Graph Construction

Neural networks in Glow are built by creating a Module and Functions, then adding nodes to the functions.

### Creating a Module and Function

```cpp
Module module;
Function *F = module.createFunction("myNetwork");
```

### Adding Nodes

```cpp
// Create input placeholder
auto *input = module.createPlaceholder(ElemKind::FloatTy, {1, 28, 28, 1}, "input", false);

// Create convolution with weights and bias
auto *filter = module.createConstant(ElemKind::FloatTy, {16, 5, 5, 1}, "filter");
auto *bias = module.createConstant(ElemKind::FloatTy, {16}, "bias");
auto *conv = F->createConv("conv", input, filter, bias, {5, 5}, {1, 1}, {2, 2}, 1);

// Add ReLU activation
auto *relu = F->createRELU("relu", conv);

// Add output placeholder
auto *save = F->createSave("save", relu);
auto *output = save->getPlaceholder();
```

The code above creates a simple network with an input, a convolution, a ReLU activation, and an output. Each node is added to the function and connected to other nodes through NodeValues.

Sources: [lib/Graph/Graph.cpp:624-687](lib/Graph/Graph.cpp:624-687)

## Example Neural Network Graph

Here's how a simple neural network might be represented as a graph in Glow:

```mermaid
graph TD
    input["Input\nPlaceholder"] --> conv["Convolution\nNode"]
    
    filter["Filter\nConstant"] --> conv
    bias["Bias\nConstant"] --> conv
    
    conv --> relu["ReLU\nNode"]
    relu --> fc["FullyConnected\nNode"]
    
    weights["Weights\nConstant"] --> fc
    fcBias["FC Bias\nConstant"] --> fc
    
    fc --> softmax["SoftMax\nNode"]
    softmax --> save["Save\nNode"]
    save --> output["Output\nPlaceholder"]
```

This diagram shows the typical structure of a classification network with convolution, ReLU activation, fully connected layer, and softmax.

Sources: [tests/unittests/BasicIRTest.cpp:16-24](tests/unittests/BasicIRTest.cpp:16-24)

## Graph Verification and Visualization

### Verification

Glow provides methods to verify the correctness of a graph:

- `Function::verify()`: Checks that the function is well-formed and valid
- `Module::verify()`: Verifies all functions, constants, and placeholders in the module

Verification ensures that node connections are valid, types are compatible, and operations have the correct shapes.

Sources: [lib/Graph/Graph.cpp:209-235](lib/Graph/Graph.cpp:209-235)

### Visualization

Glow can generate DOT files to visualize graphs:

```cpp
module.dumpDAG("network.dot");
```

This creates a GraphViz DOT file that can be rendered to visualize the network structure.

```mermaid
classDiagram
    class AbstractDottyPrinter {
        +vertices_: vector~string~
        +edges_: set~string~
        +dumpLabel()
        +dumpNode()
        +dumpAll()
    }
    
    class ModuleDottyPrinter {
        +visitModule()
        +visitFunction()
    }
    
    AbstractDottyPrinter <|-- ModuleDottyPrinter
```

The visualization system uses a visitor pattern to traverse the graph and generate the DOT file representation.

Sources: [lib/Graph/Graph.cpp:279-490](lib/Graph/Graph.cpp:279-490)

## Broadcasting and Shape Calculation

When performing operations between tensors of different shapes, Glow uses broadcasting to match the dimensions:

```cpp
std::vector<NodeValue>
Function::broadcastInputs(int axis, const llvm::ArrayRef<NodeValue> inputs) {
  // Implementation that creates broadcast nodes as needed
}
```

Glow also provides utilities to calculate the output shapes of operations like convolution and pooling:

```cpp
static void checkKernelSize(ShapeNHWC idim, llvm::ArrayRef<unsigned_t> kernels,
                            llvm::ArrayRef<unsigned_t> pads) {
  // Verifies kernel sizes
}
```

These utilities ensure that operations have valid shapes and properly implement broadcasting semantics.

Sources: [lib/Graph/Graph.cpp:97-150](lib/Graph/Graph.cpp:97-150), [lib/Graph/Graph.cpp:756-830](lib/Graph/Graph.cpp:756-830)

## Conclusion

Glow's graph representation provides a flexible and powerful way to represent neural networks. The Module, Function, Node, and NodeValue abstractions form the foundation of Glow's compilation pipeline, enabling efficient optimization and code generation for various hardware targets.

The graph representation is semantically rich, supporting a wide variety of operations and network architectures. It's designed to be easy to work with programmatically while maintaining the information needed for optimization and verification.

---

# Page: Tensor System

# Tensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Base/Tensor.h](include/glow/Base/Tensor.h)
- [include/glow/Base/Type.h](include/glow/Base/Type.h)
- [lib/Base/Tensor.cpp](lib/Base/Tensor.cpp)
- [tests/unittests/TensorsTest.cpp](tests/unittests/TensorsTest.cpp)

</details>



The Tensor System is a fundamental component of the Glow neural network compiler, providing data structures and operations for representing and manipulating multi-dimensional arrays of values. This system serves as the building block for neural network computations, enabling efficient storage, access, and transfer of neural network data. For information about how tensors are represented in Glow's graph structure, see [Graph Representation](#2.1).

## Core Components

The Tensor System consists of several key components that work together to represent and manipulate tensor data.

```mermaid
classDiagram
    class Tensor {
        -char* data_
        -Type type_
        -bool isUnowned_
        -DeviceResidencyInfo* deviceResidency_
        +getHandle()
        +reset()
        +clone()
        +isDeviceResident()
        +zero()
        +dump()
    }
    
    class Type {
        -dim_t sizes_[max_tensor_dimensions]
        -dim_t strides_[max_tensor_dimensions]
        -ElemKind elementType_
        -float scale_
        -int32_t offset_
        +getElementType()
        +dims()
        +size()
        +getSizeInBytes()
        +isQuantizedType()
    }
    
    class Handle~ElemTy~ {
        -Tensor* tensor_
        +at(indices)
        +raw(idx)
        +extractSlice()
        +insertTensors()
        +size()
        +dims()
    }
    
    class DeviceResidencyInfo {
        -DeviceTensorTransferManager* deviceManager_
        -TensorResidency tensorResidency_
        -void* locationContext_
        +isDeviceResident()
        +getDeviceManager()
        +getLocationContext()
    }
    
    enum ElemKind {
        FloatTy
        Float16Ty
        BFloat16Ty
        Int8QTy
        UInt8QTy
        Int16QTy
        Int32QTy
        Int64ITy
        UInt8FusedQTy
        BoolTy
        ...
    }
    
    Tensor *-- Type : contains
    Tensor *-- DeviceResidencyInfo : tracks residency
    Handle --> Tensor : references
    Type --> ElemKind : uses
```

Sources: [include/glow/Base/Tensor.h:130-960](include/glow/Base/Tensor.h:130-960), [include/glow/Base/Type.h:481-694](include/glow/Base/Type.h:481-694)

### Tensor Class

The `Tensor` class is the central structure of the system, representing a contiguous n-dimensional array.

Key features:
- Memory management for tensor data
- Type information tracking
- Support for both host and device memory
- Methods for tensor manipulation

A tensor stores its data in a contiguous memory buffer (`data_`) and maintains type information (`type_`) that describes its element type, dimensions, and other properties.

Sources: [include/glow/Base/Tensor.h:131-150](include/glow/Base/Tensor.h:131-150)

### Type Class

The `Type` class encapsulates information about a tensor's shape and element representation.

Key components:
- Element type (via `ElemKind`)
- Dimensions (sizes and number of dimensions)
- Strides for memory layout
- Quantization parameters (scale and offset for quantized types)

```mermaid
classDiagram
    class Type {
        +dim_t sizes_[max_tensor_dimensions]
        +dim_t strides_[max_tensor_dimensions]
        +unsigned char numSizes_
        +float scale_
        +int32_t offset_
        +ElemKind elementType_
        +getElementType()
        +dims()
        +strides()
        +size()
        +getScale()
        +getOffset()
        +isQuantizedType()
    }
    
    class ElemKind {
        <<enumeration>>
        FloatTy
        Float16Ty
        BFloat16Ty
        Float64Ty
        Int8QTy
        UInt8QTy
        Int16QTy
        Int32QTy
        Int64QTy
        UInt8ITy
        Int32ITy
        Int64ITy
        UInt8FusedQTy
        UInt8FusedFP16QTy
        UInt4FusedFP16QTy
        UInt4FusedQTy
        BoolTy
    }
    
    Type --> ElemKind
```

Sources: [include/glow/Base/Type.h:481-570](include/glow/Base/Type.h:481-570), [include/glow/Base/Type.h:401-438](include/glow/Base/Type.h:401-438)

### Handle Class

The `Handle<ElemTy>` template class provides type-safe access to tensor elements and offers various manipulation operations.

Key features:
- Type-safe element access via `at()` and `raw()`
- Iteration support
- Tensor manipulation operations (extraction, insertion)
- Accessors for tensor properties

```mermaid
flowchart TD
    subgraph "Handle Class Usage"
        A["Create Tensor"] --> B["Get Handle"]
        B --> C["Access Elements"]
        C --> D["Manipulate Data"]
        D --> E["Use in Computation"]
    end
    
    subgraph "Tensor element access"
        H["tensor.getHandle&lt;float&gt;()"] --> I["handle.at({i, j, k})"]
        H --> J["handle.raw(idx)"]
        H --> K["for (auto e : handle) {...}"]
    end
```

Sources: [include/glow/Base/Tensor.h:952-958](include/glow/Base/Tensor.h:952-958), [include/glow/Base/Tensor.h:1066-1170](include/glow/Base/Tensor.h:1066-1170)

## Element Types

Glow supports various element types through the `ElemKind` enumeration:

| Element Kind | Description | Size | C++ Type |
|--------------|-------------|------|----------|
| FloatTy | 32-bit float | 4 bytes | float |
| Float16Ty | 16-bit float | 2 bytes | float16_t |
| BFloat16Ty | 16-bit brain float | 2 bytes | bfloat16_t |
| Float64Ty | 64-bit float | 8 bytes | double |
| Int8QTy | 8-bit quantized integer | 1 byte | int8_t |
| UInt8QTy | 8-bit unsigned quantized integer | 1 byte | uint8_t |
| Int16QTy | 16-bit quantized integer | 2 bytes | int16_t |
| Int32QTy | 32-bit quantized integer | 4 bytes | int32_t |
| Int64QTy | 64-bit quantized integer | 8 bytes | int64_t |
| UInt8ITy | 8-bit index | 1 byte | uint8_t |
| Int32ITy | 32-bit index | 4 bytes | int32_t |
| Int64ITy | 64-bit index | 8 bytes | int64_t |
| UInt8FusedQTy | 8-bit fused quantized | 1 byte | uint8_t |
| UInt8FusedFP16QTy | 8-bit fused quantized with FP16 scale/offset | 1 byte | uint8_t |
| UInt4FusedFP16QTy | 4-bit fused quantized with FP16 scale/offset | 0.5 bytes | uint8_t |
| UInt4FusedQTy | 4-bit fused quantized | 0.5 bytes | uint8_t |
| BoolTy | Boolean | 1 byte | bool |

The element types fall into several categories:
- Floating-point types (Float*)
- Quantized types (Int*QTy, UInt*QTy)
- Index types (Int*ITy, UInt*ITy)
- Fused quantized types (UInt*FusedQTy, UInt*FusedFP16QTy)
- Boolean type (BoolTy)

Sources: [include/glow/Base/Type.h:401-438](include/glow/Base/Type.h:401-438), [include/glow/Base/Type.h:824-862](include/glow/Base/Type.h:824-862)

## Memory Management

### Tensor Ownership

The Tensor system supports different memory ownership models:

```mermaid
flowchart TD
    subgraph "Tensor Memory Management"
        A["Owned Tensor"] -->|"Data allocated by tensor"| B["Internal memory buffer"]
        C["Unowned Tensor"] -->|"References external data"| D["External memory"]
        E["View Tensor"] -->|"getUnowned()"| F["References another tensor's data"]
        G["Reset Tensor"] -->|"reallocate/repurpose"| H["New memory or dimension"]
    end
```

- **Owned tensors**: Memory is allocated and managed by the tensor itself
- **Unowned tensors**: Reference external memory (useful for interfacing with external libraries)
- **Views**: Create references to portions of other tensors without copying data
- **Reset**: Change a tensor's type/size, possibly reallocating memory

Sources: [include/glow/Base/Tensor.h:385-395](include/glow/Base/Tensor.h:385-395), [include/glow/Base/Tensor.h:485-540](include/glow/Base/Tensor.h:485-540), [include/glow/Base/Tensor.h:396-451](include/glow/Base/Tensor.h:396-451)

### Device Residency

The Tensor system supports tracking where tensor data resides (host or device memory) and provides mechanisms for data transfer.

```mermaid
flowchart TD
    subgraph "Device Residency Management"
        A["Host-resident Tensor"] -->|"moveToDevice()"| B["Device-resident Tensor"]
        B -->|"ensureOnHost()"| A
        B -->|"copyRawToDevice()"| C["Update device tensor"]
    end
```

The `DeviceResidencyInfo` class manages this residency information:
- Tracks whether a tensor is on the host or a device
- Stores a pointer to the device manager for device-resident tensors
- Provides a location context for device-specific memory access
- Handles device memory release

Sources: [include/glow/Base/Tensor.h:72-129](include/glow/Base/Tensor.h:72-129), [include/glow/Base/Tensor.h:898-928](include/glow/Base/Tensor.h:898-928)

## Tensor Operations

The Tensor system provides a rich set of operations for creating, manipulating, and converting tensors.

### Creation and Initialization

```mermaid
flowchart LR
    subgraph "Tensor Creation & Initialization"
        A["Constructor"] --> B["Empty Tensor"]
        B -->|"reset()"| C["Configure dimensions/type"]
        C -->|"zero()"| D["Zero-initialized"]
        C -->|"init()"| E["Initialized (random/value)"]
        F["Data"] -->|"fromData()"| G["Initialized from data"]
    end
```

Tensors can be created and initialized in several ways:
- Constructors with type specification
- Reset method to change dimensions/type
- Initialization methods (zero, random, broadcast value)
- Creation from existing data

Sources: [include/glow/Base/Tensor.h:326-386](include/glow/Base/Tensor.h:326-386), [include/glow/Base/Tensor.h:714-824](lib/Base/Tensor.cpp:714-824)

### Element Access and Manipulation

The `Handle<ElemTy>` template provides type-safe access to tensor elements:

- `at({i, j, k})`: Access element at given indices
- `raw(idx)`: Access element at flat index
- Iteration support: `for (auto e : handle) {...}`
- Methods for extracting and inserting slices
- Utility functions like `minMaxArg()`, `isZero()`, etc.

Sources: [include/glow/Base/Tensor.h:1066-1170](include/glow/Base/Tensor.h:1066-1170), [tests/unittests/TensorsTest.cpp:29-41](tests/unittests/TensorsTest.cpp:29-41)

### Tensor Transformation

```mermaid
flowchart TD
    subgraph "Tensor Transformations"
        A["Original Tensor"] -->|"transpose()"| B["Transposed Tensor"]
        A -->|"clone()"| C["Copied Tensor"]
        A -->|"getUnowned(dims, offsets)"| D["View (Slice/Reshape)"]
        A -->|"convertToType()"| E["Type-converted Tensor"]
    end
```

Tensors support various transformations:
- Transposition
- Cloning (deep copy)
- Creating views/slices
- Type conversion (e.g., float to float16)
- Extracting and inserting slices

Sources: [include/glow/Base/Tensor.h:880-894](include/glow/Base/Tensor.h:880-894), [lib/Base/Tensor.cpp:546-669](lib/Base/Tensor.cpp:546-669)

## Tensor Type System

The Type class manages information about tensor dimensions and element representation.

```mermaid
classDiagram
    class Type {
        +dims() : ArrayRef<dim_t>
        +size() : dim_t
        +getElementType() : ElemKind
        +getElementSize() : unsigned
        +getSizeInBytes() : size_t
        +isQuantizedType() : bool
        +getScale() : float
        +getOffset() : int32_t
    }
    
    Type <|-- QuantizedType
    Type <|-- FloatType
    Type <|-- IndexType
    
    class QuantizedType {
        +scale : float
        +offset : int32_t
        +getQuantizedValueRange() : pair<float,float>
    }
    
    class FloatType {
        +FloatTy
        +Float16Ty
        +BFloat16Ty
        +Float64Ty
    }
    
    class IndexType {
        +UInt8ITy
        +Int32ITy
        +Int64ITy
    }
```

Key features of the Type system:
- Describes tensor dimensions and element type
- Supports quantized types with scale and offset
- Provides methods for querying tensor properties
- Handles memory layout (strides)

Sources: [include/glow/Base/Type.h:481-570](include/glow/Base/Type.h:481-570), [include/glow/Base/Type.h:705-821](include/glow/Base/Type.h:705-821)

## Integration with Glow

The Tensor system serves as a fundamental building block for other components of the Glow compiler:

```mermaid
flowchart TD
    subgraph "Tensor System in Glow"
        Tensor -->|"Used by"| A["Graph IR"]
        Tensor -->|"Used by"| B["Function Nodes"]
        Tensor -->|"Used by"| C["Placeholders/Constants"]
        Tensor -->|"Processed by"| D["Backend Compiler"]
        Tensor -->|"Transferred to"| E["Device Managers"]
    end
```

- **Graph Representation**: Tensors represent the values in the computation graph
- **IR System**: Glow's IR uses tensors to represent values and operations
- **Backend System**: Backends compile operations on tensors to device-specific code
- **Runtime System**: Tensors are transferred between devices during execution
- **Quantization**: Quantized tensors enable efficient low-precision computation

Sources: [include/glow/Base/Tensor.h:37-40](include/glow/Base/Tensor.h:37-40)

## Advanced Features

### Quantization Support

Tensors support various quantized formats:
- Standard quantized types (Int8QTy, UInt8QTy, etc.) with global scale/offset
- Fused quantized types (UInt8FusedQTy, etc.) with per-row scale/offset
- Methods for calculating quantization parameters
- Conversion between quantized types

Sources: [include/glow/Base/Type.h:401-438](include/glow/Base/Type.h:401-438), [include/glow/Base/Type.h:632-650](include/glow/Base/Type.h:632-650)

### Device Tensor Transfer

The system supports moving tensors between host and device memory:
- `moveToDevice()`: Transfer tensor data to device memory
- `ensureOnHost()`: Ensure tensor data is available on host
- `copyRawToDevice()`: Update device-resident tensor with new data
- Device-specific memory context tracking

Sources: [include/glow/Base/Tensor.h:905-928](include/glow/Base/Tensor.h:905-928), [lib/Base/Tensor.cpp:959-988](lib/Base/Tensor.cpp:959-988)

### Tensor Serialization and Visualization

The Tensor system provides methods for:
- Dumping tensor contents to text or visualizations
- Serializing tensors to files
- Loading tensors from files
- Comparison between tensors

Sources: [include/glow/Base/Tensor.h:610-633](include/glow/Base/Tensor.h:610-633), [lib/Base/Tensor.cpp:27-82](lib/Base/Tensor.cpp:27-82), [lib/Base/Tensor.cpp:422-507](lib/Base/Tensor.cpp:422-507)

## Performance Considerations

The Tensor system is designed for performance with features like:
- Custom alignment support for better memory access patterns
- Efficient iteration mechanisms
- Support for zero-copy operations through unowned tensors
- Optimized transpose operations for common tensor shapes
- Device-resident tensors to minimize host-device transfers

Sources: [include/glow/Base/Tensor.h:940-968](include/glow/Base/Tensor.h:940-968), [lib/Base/Tensor.cpp:254-299](lib/Base/Tensor.cpp:254-299)

---

# Page: Intermediate Representation (IR)

# Intermediate Representation (IR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/IR/IR.h](include/glow/IR/IR.h)
- [include/glow/IR/IRBuilder.h](include/glow/IR/IRBuilder.h)
- [include/glow/IR/Instrs.h](include/glow/IR/Instrs.h)
- [lib/IR/IR.cpp](lib/IR/IR.cpp)
- [lib/IR/IRBuilder.cpp](lib/IR/IRBuilder.cpp)
- [lib/IR/IRGen.cpp](lib/IR/IRGen.cpp)
- [lib/IR/Instrs.cpp](lib/IR/Instrs.cpp)
- [tests/unittests/IROptTest.cpp](tests/unittests/IROptTest.cpp)

</details>



This document describes Glow's Intermediate Representation (IR), which acts as a bridge between the high-level graph representation of neural networks and the lower-level backend-specific code. The IR serves as a common language for all backends to work with, enabling optimizations and transformations before code generation for specific hardware targets. For information about the higher-level graph representation, see [Graph Representation](#2.1).

## Overview of the IR System

The Glow IR is an instruction-based representation of the computation. Unlike the high-level graph representation, which focuses on operators and their connections, the IR is closer to assembly language, with explicit instruction sequences, memory allocations, and deallocations.

```mermaid
flowchart TD
    subgraph "High-Level Graph"
        Node1["Node"] --> Node2["Node"]
        Node2 --> Node3["Node"]
    end
    
    subgraph "Intermediate Representation"
        Inst1["Instruction"] --> Inst2["Instruction"]
        Inst2 --> Inst3["Instruction"]
        Inst3 --> Inst4["Instruction"]
    end
    
    subgraph "Backend Specific Code"
        BackendCode["Machine Code/Kernels"]
    end
    
    HighLevel["High-Level Network\nDefinition"] --> Graph["Graph Representation"]
    Graph --> IRGen["IR Generation"]
    IRGen --> IR["IR Function"]
    IR --> IROptimizer["IR Optimizer"]
    IROptimizer --> OptimizedIR["Optimized IR"]
    OptimizedIR --> Backend["Backend Compiler"]
    Backend --> BackendCode
```

Sources: [include/glow/IR/IR.h:342-352](include/glow/IR/IR.h:342-352), [lib/IR/IRGen.cpp:654-676](lib/IR/IRGen.cpp:654-676)

## Core Components of the IR

The IR consists of several key classes that work together to represent neural network computations:

```mermaid
classDiagram
    class Value {
        +String name
        +Type* type
        +addUse()
        +removeUse()
    }
    
    class Instruction {
        +Value* operands[]
        +pushOperand()
        +setOperand()
        +verify()
        +clone()
    }
    
    class IRFunction {
        +TaggedList~Instruction~ instrs
        +List~WeightVar~ weights
        +VariableMap variableMap
        +generateIR()
        +clone()
        +verify()
    }
    
    class WeightVar {
        +MutabilityKind mut
        +isConstant()
        +getMutability()
    }
    
    class IRBuilder {
        +IRFunction* F
        +createWeightVar()
        +createAllocActivationInst()
        +createCopyInst()
        +createTensorViewInst()
    }
    
    Value <|-- Instruction
    Value <|-- WeightVar
    Instruction --o IRFunction : contains
    WeightVar --o IRFunction : contains
    IRBuilder --> IRFunction : builds
```

Sources: [include/glow/IR/IR.h:89-107](include/glow/IR/IR.h:89-107), [include/glow/IR/IR.h:118-136](include/glow/IR/IR.h:118-136), [include/glow/IR/IR.h:349-352](include/glow/IR/IR.h:349-352), [include/glow/IR/Instrs.h:30-66](include/glow/IR/Instrs.h:30-66), [include/glow/IR/IRBuilder.h:29-123](include/glow/IR/IRBuilder.h:29-123)

### Value

The `Value` class is the base class for all values in the IR system. It represents a typed entity with a name and provides use-def information tracking.

Key properties:
- Has a name, type, and kind
- Keeps track of its users (uses)
- Provides verification capabilities

Sources: [include/glow/IR/IR.h:89-116](include/glow/IR/IR.h:89-116)

### Instruction

The `Instruction` class inherits from `Value` and represents operations in the IR. Each instruction takes a list of operands (which are other values) and performs some computation on them.

Key properties:
- Contains a list of operands (other `Value` instances)
- May have predicate for conditional execution
- Supports different operand kinds: In, Out, InOut
- Can be cloned and verified
- Has parent function and parent fusion group (if applicable)

Sources: [include/glow/IR/IR.h:118-272](include/glow/IR/IR.h:118-272)

### WeightVar

The `WeightVar` class is a special type of value that represents weights and variables in the neural network. It can be either mutable or constant.

Key properties:
- Has a mutability kind (Constant or Mutable)
- Represents external tensors like model weights

Sources: [include/glow/IR/Instrs.h:30-66](include/glow/IR/Instrs.h:30-66)

### IRFunction

The `IRFunction` class is a container for IR instructions and weights. It represents the compiled unit in Glow.

Key properties:
- Contains a list of instructions (`instrs_`)
- Contains a list of weights (`weights_`)
- Maps variables from the original graph to weights in the IR (`variableMap_`)
- Provides methods for instruction management
- Supports cloning, verification, and dumping

Sources: [include/glow/IR/IR.h:349-534](include/glow/IR/IR.h:349-534), [lib/IR/IR.cpp:626-767](lib/IR/IR.cpp:626-767)

## IR Generation Process

The process of converting from a high-level Graph representation to IR is handled by the `IRGenVisitor` class.

```mermaid
flowchart TD
    subgraph "Graph Representation"
        Node1["Convolution Node"]
        Node2["ReLU Node"]
        Node3["Save Node"]
        Node1 --> Node2
        Node2 --> Node3
    end
    
    subgraph "IR Generation"
        IRGen["IRGenVisitor"]
        Schedule["Node Scheduler"]
    end
    
    subgraph "IR Representation"
        Alloc1["AllocActivationInst"]
        Conv["ConvolutionInst"]
        Alloc2["AllocActivationInst"]
        Relu["ReluInst"]
        Copy["CopyInst"]
        Dealloc1["DeallocActivationInst"]
        Dealloc2["DeallocActivationInst"]
        
        Alloc1 --> Conv
        Conv --> Alloc2
        Alloc2 --> Relu
        Relu --> Copy
        Copy --> Dealloc1
        Dealloc1 --> Dealloc2
    end
    
    Graph["Function (Graph)"] --> Schedule
    Schedule --> IRGen
    IRGen --> IR["IRFunction"]
```

The key steps in IR generation are:

1. **Scheduling**: Nodes in the graph are scheduled in a valid execution order
2. **Instruction Generation**: Each node is visited and converted to one or more IR instructions
3. **Memory Management**: Explicit memory allocation/deallocation instructions are inserted
4. **Buffer Allocation**: Temporary buffers are allocated for intermediate results

Sources: [lib/IR/IRGen.cpp:30-652](lib/IR/IRGen.cpp:30-652), [lib/IR/IRGen.cpp:654-676](lib/IR/IRGen.cpp:654-676)

### IRGenVisitor

The `IRGenVisitor` class is responsible for converting graph nodes to IR instructions. It implements the visitor pattern to traverse the graph and generates appropriate IR for each node type.

Key functions:
- `valueForNode()`: Gets the IR value corresponding to a graph node
- `registerIR()`: Associates a node with its generated IR value
- `setNodeToIR()`: Maps nodes to instructions
- Post-visit handlers for different node types

Sources: [lib/IR/IRGen.cpp:51-101](lib/IR/IRGen.cpp:51-101), [lib/IR/IRGen.cpp:103-651](lib/IR/IRGen.cpp:103-651)

## IR Instruction Types

The IR includes various instruction types to represent different operations:

1. **Memory Management**:
   - `AllocActivationInst`: Allocates memory for activations
   - `DeallocActivationInst`: Deallocates memory for activations
   - `TensorViewInst`: Creates a view into an existing tensor

2. **Data Movement**:
   - `CopyInst`: Copies data between tensors
   - `InsertTensorInst`: Inserts a tensor into another tensor
   - `ExtractTensorInst`: Extracts a slice from a tensor

3. **Computation**:
   - `ConvolutionInst`: Performs convolution
   - `MatMulInst`: Performs matrix multiplication
   - `ReluInst`: Applies ReLU activation
   - Many others for different neural network operations

4. **Control Flow**:
   - Instructions can have predicates for conditional execution

5. **Fusion**:
   - `FusionGroupInst`: Represents a group of fused instructions

Sources: [include/glow/IR/Instrs.h:70-144](include/glow/IR/Instrs.h:70-144), [include/glow/IR/IR.h:118-272](include/glow/IR/IR.h:118-272)

## IR Optimization

After IR generation, various optimization passes can be applied to improve performance and memory usage.

```mermaid
flowchart LR
    IR["IR Function"] --> DSE["Dead Store\nElimination"]
    DSE --> CSE["Common Subexpression\nElimination"]
    CSE --> BufferShare["Buffer Sharing"]
    BufferShare --> CopyProp["Copy Propagation"]
    CopyProp --> TensorViewOpt["TensorView\nOptimization"]
    TensorViewOpt --> OptimizedIR["Optimized IR"]
```

Common IR optimization techniques include:

1. **Dead Store Elimination (DSE)**: Removes stores to memory locations that are never read
2. **Buffer Sharing**: Reuses memory buffers for values with non-overlapping lifetimes
3. **Copy Propagation**: Eliminates unnecessary copy operations
4. **TensorView Optimization**: Replaces extract/insert operations with TensorViews when possible

Sources: [tests/unittests/IROptTest.cpp:42-1085](tests/unittests/IROptTest.cpp:42-1085)

## IR to Backend Compilation

The IR serves as input to backend-specific compilation processes. Each backend implements methods to handle IR instructions and generate code for the target hardware.

```mermaid
flowchart TD
    IR["IR Function"]
    
    subgraph "Backend Processing"
        Instr1["Instruction Selection"]
        Sched["Instruction Scheduling"]
        Alloc["Register/Memory Allocation"]
        CodeGen["Code Generation"]
    end
    
    IR --> Instr1
    Instr1 --> Sched
    Sched --> Alloc
    Alloc --> CodeGen
    
    CodeGen --> CPU["CPU Backend\n(LLVM IR)"]
    CodeGen --> OpenCL["OpenCL Backend\n(OpenCL Kernels)"]
    CodeGen --> NNPI["NNPI Backend\n(Specialized Code)"]
    CodeGen --> Interp["Interpreter Backend\n(Direct Execution)"]
```

Key aspects of backend compilation:
- Backends can specify custom IR instruction handling
- The IR provides a uniform interface for all backends
- Backend-specific optimizations can be applied to the IR
- Each backend translates IR instructions to hardware-specific operations

Sources: [include/glow/IR/IR.h:305-326](include/glow/IR/IR.h:305-326), [lib/IR/IRGen.cpp:106-109](lib/IR/IRGen.cpp:106-109)

## Use of IR in the Compilation Pipeline

The following diagram illustrates where the IR fits in Glow's overall compilation pipeline:

```mermaid
flowchart TD
    Models["External Models\n(ONNX/PyTorch/Caffe2)"] --> Importers["Model Importers"]
    Importers --> Graph["High-Level Graph"]
    Graph --> GraphOpt["Graph Optimizer"]
    GraphOpt --> LoweredGraph["Lowered Graph"]
    
    LoweredGraph --> IRGen["IR Generator"]
    IRGen --> IRFunction["IR Function"]
    IRFunction --> IROptimizer["IR Optimizer"]
    IROptimizer --> OptIRFunction["Optimized IR Function"]
    
    OptIRFunction --> Backends["Backend-Specific Compilation"]
    Backends --> CPU["CPU Backend"]
    Backends --> OpenCL["OpenCL Backend"]
    Backends --> NNPI["NNPI Backend"]
    Backends --> Interpreter["Interpreter Backend"]
    
    CPU --> DeviceManager["Device Managers"]
    OpenCL --> DeviceManager
    NNPI --> DeviceManager
    Interpreter --> DeviceManager
    
    DeviceManager --> HostManager["Host Manager"]
    HostManager --> Execution["Network Execution"]
```

Sources: [include/glow/IR/IR.h:348-534](include/glow/IR/IR.h:348-534), [lib/IR/IRGen.cpp:654-676](lib/IR/IRGen.cpp:654-676)

## Building and Working with IR

The `IRBuilder` class provides a convenient interface for programmatically constructing IR.

Key functions provided by `IRBuilder`:
- `createWeightVar()`: Creates a weight variable
- `createAllocActivationInst()`: Creates an activation allocation
- `createTensorViewInst()`: Creates a tensor view
- Various methods for creating computation instructions
- `deallocateActiveInstrs()`: Adds deallocation instructions for allocations

Sources: [include/glow/IR/IRBuilder.h:29-123](include/glow/IR/IRBuilder.h:29-123), [lib/IR/IRBuilder.cpp:26-246](lib/IR/IRBuilder.cpp:26-246)

## IR Verification

The IR provides extensive verification capabilities to ensure correctness:

1. **Value Verification**: Checks that values have valid types
2. **Instruction Verification**: Validates instruction operands and semantics
3. **Function Verification**: Ensures proper instruction sequencing and memory management
4. **Use-Def Verification**: Confirms that uses come after definitions
5. **Liveness Verification**: Ensures allocations are properly managed

This verification helps catch bugs early in the compilation pipeline.

Sources: [lib/IR/IR.cpp:166-204](lib/IR/IR.cpp:166-204), [lib/IR/IR.cpp:369-399](lib/IR/IR.cpp:369-399), [lib/IR/Instrs.cpp:51-132](lib/IR/Instrs.cpp:51-132)

## Summary

Glow's Intermediate Representation (IR) serves as the crucial bridge between high-level neural network descriptions and low-level hardware-specific implementations. By providing a common language for all backends, it enables optimization, transformation, and efficient code generation for diverse hardware targets. The instruction-based design with explicit memory management gives backends fine-grained control while maintaining portability across different platforms.

---

# Page: Model Importers

# Model Importers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Flags/Flags.h](include/glow/Flags/Flags.h)
- [include/glow/Importer/CommonOperatorLoader.h](include/glow/Importer/CommonOperatorLoader.h)
- [include/glow/Importer/ONNXModelLoader.h](include/glow/Importer/ONNXModelLoader.h)
- [include/glow/Optimizer/GraphOptimizer/CompilationContext.h](include/glow/Optimizer/GraphOptimizer/CompilationContext.h)
- [lib/Flags/Flags.cpp](lib/Flags/Flags.cpp)
- [lib/Importer/Caffe2ModelLoader.cpp](lib/Importer/Caffe2ModelLoader.cpp)
- [lib/Importer/ONNXModelLoader.cpp](lib/Importer/ONNXModelLoader.cpp)
- [lib/Onnxifi/HostManagerOnnxifi.cpp](lib/Onnxifi/HostManagerOnnxifi.cpp)
- [tests/unittests/Caffe2ImporterTest.cpp](tests/unittests/Caffe2ImporterTest.cpp)
- [tests/unittests/OnnxExporterTest.cpp](tests/unittests/OnnxExporterTest.cpp)
- [tests/unittests/OnnxImporterTest.cpp](tests/unittests/OnnxImporterTest.cpp)
- [tests/unittests/Repro.cpp](tests/unittests/Repro.cpp)
- [torch_glow/src/CMakeLists.txt](torch_glow/src/CMakeLists.txt)
- [torch_glow/src/CachingGraphRunner.cpp](torch_glow/src/CachingGraphRunner.cpp)
- [torch_glow/src/CachingGraphRunner.h](torch_glow/src/CachingGraphRunner.h)
- [torch_glow/src/FuseKnownPatterns.cpp](torch_glow/src/FuseKnownPatterns.cpp)
- [torch_glow/src/FuseKnownPatterns.h](torch_glow/src/FuseKnownPatterns.h)
- [torch_glow/src/GlowFuser.cpp](torch_glow/src/GlowFuser.cpp)
- [torch_glow/src/GlowFuser.h](torch_glow/src/GlowFuser.h)
- [torch_glow/src/PyTorchCommon.cpp](torch_glow/src/PyTorchCommon.cpp)
- [torch_glow/src/PyTorchCommon.h](torch_glow/src/PyTorchCommon.h)
- [torch_glow/src/PyTorchModelLoader.cpp](torch_glow/src/PyTorchModelLoader.cpp)
- [torch_glow/src/PyTorchModelLoader.h](torch_glow/src/PyTorchModelLoader.h)
- [torch_glow/src/ShapeInferenceEngine.cpp](torch_glow/src/ShapeInferenceEngine.cpp)
- [torch_glow/src/ShapeInferenceEngine.h](torch_glow/src/ShapeInferenceEngine.h)
- [torch_glow/src/TorchGlowBackend.cpp](torch_glow/src/TorchGlowBackend.cpp)
- [torch_glow/src/TorchGlowBackend.h](torch_glow/src/TorchGlowBackend.h)
- [torch_glow/src/binding.cpp](torch_glow/src/binding.cpp)

</details>



Model importers are a critical component of the Glow compiler framework, responsible for loading models from various machine learning frameworks and converting them into Glow's internal representation. This page describes the model import infrastructure in Glow, including the supported formats, architecture, and implementation details.

## Overview

Glow supports importing models from the following formats:

- **ONNX**: The Open Neural Network Exchange format, an open ecosystem for interchangeable AI models
- **Caffe2**: Facebook's deep learning framework
- **PyTorch**: PyTorch models via JIT graphs through the torch_glow integration

Each importer translates the source framework's operations, tensor layouts, and other constructs into Glow's internal representation, allowing Glow to compile and optimize the models for various hardware targets.

```mermaid
flowchart TD
    subgraph "External Models"
        ONNX["ONNX Model"]
        Caffe2["Caffe2 Model"]
        PyTorch["PyTorch JIT Graph"]
    end
    
    subgraph "Glow Model Importers"
        ONNXLoader["ONNXModelLoader"]
        Caffe2Loader["Caffe2ModelLoader"]
        PyTorchLoader["PyTorchModelLoader"]
    end
    
    subgraph "Glow Compilation Pipeline"
        GlowIR["Glow IR (Function)"]
        Optimization["Graph Optimization"]
        Backend["Backend-specific Compilation"]
        Execution["Model Execution"]
    end
    
    ONNX --> ONNXLoader
    Caffe2 --> Caffe2Loader
    PyTorch --> PyTorchLoader
    
    ONNXLoader --> GlowIR
    Caffe2Loader --> GlowIR
    PyTorchLoader --> GlowIR
    
    GlowIR --> Optimization
    Optimization --> Backend
    Backend --> Execution
```

Sources: 
- [lib/Importer/ONNXModelLoader.cpp](lib/Importer/ONNXModelLoader.cpp)
- [lib/Importer/Caffe2ModelLoader.cpp](lib/Importer/Caffe2ModelLoader.cpp)
- [torch_glow/src/PyTorchModelLoader.cpp](torch_glow/src/PyTorchModelLoader.cpp)

## Common Infrastructure

All model importers in Glow share some common functionality through base classes that handle the translation of common operations and tensor representations.

### ProtobufLoader

The `ProtobufLoader` class serves as the base for both ONNX and Caffe2 loaders, providing functionality for:

- Maintaining a mapping between external node names and Glow NodeValues
- Creating and connecting Glow nodes
- Loading tensor data
- Managing placeholder creation

### CommonOperatorLoader

The `CommonOperatorLoader` template class extends `ProtobufLoader` and provides implementations for loading operators that are common between ONNX and Caffe2, such as:

- Basic arithmetic (Add, Mul, etc.)
- Convolution and pooling
- Activations (ReLU, Sigmoid, etc.)
- Tensor operations (Concat, Reshape, etc.)

```mermaid
classDiagram
    ProtobufLoader <|-- CommonOperatorLoader
    CommonOperatorLoader <|-- ONNXModelLoader
    CommonOperatorLoader <|-- Caffe2ModelLoader
    
    class ProtobufLoader {
        -nodeValueByName: Map~string, NodeValue~
        +createAndRegisterPlaceholder()
        +getNodeValueByName()
        +getOutputs()
    }
    
    class CommonOperatorLoader~OpType, AttrType~ {
        +loadWeight()
        +mergeMultidirectionalBroadcast()
    }
    
    class ONNXModelLoader {
        +loadModel()
        +loadProto()
        +setOnnxDefineSymbol()
    }
    
    class Caffe2ModelLoader {
        +loadProto()
        +loadProtoFile()
        +getBroadcast()
    }
```

Sources:
- [include/glow/Importer/CommonOperatorLoader.h](include/glow/Importer/CommonOperatorLoader.h)
- [include/glow/Importer/ProtobufLoader.h](include/glow/Importer/ProtobufLoader.h)

## ONNX Model Loader

The `ONNXModelLoader` loads models in ONNX format (both binary and text) into Glow.

### Key Features

- Supports both binary (.onnx) and text (.onnxtxt) formats
- Maps ONNX operations to Glow operations
- Handles quantized models
- Supports dynamic shapes through symbols
- Allows customization of tensor loading through extensions

### Loading Process

```mermaid
sequenceDiagram
    participant User as Code using ONNXModelLoader
    participant Loader as ONNXModelLoader
    participant Parser as ONNX Parser
    participant Glow as Glow Function
    
    User->>Loader: loadModel(filename, funcs...)
    Loader->>Parser: parseOnnxFile(filename)
    Parser-->>Loader: Return ModelProto
    
    loop For each initializer
        Loader->>Glow: Create Constant
    end
    
    loop For each input
        Loader->>Glow: Create Placeholder
    end
    
    loop For each node
        Loader->>Loader: Map ONNX op to Glow op
        Loader->>Glow: Create Node in Function
    end
    
    loop For each output
        Loader->>Glow: Register Save node
    end
    
    Loader-->>User: Return Success
```

### Usage Example

```cpp
// Create a Glow Function.
auto *F = mod.createFunction("main");

// Load ONNX model.
Placeholder *output;
ONNXModelLoader onnxLoader("model.onnx", {}, {}, *F);

// Get output placeholder.
output = EXIT_ON_ERR(onnxLoader.getSingleOutput());

// Run network.
updateInputPlaceholdersByName(...);
EE.compile(CompilationMode::Infer);
EE.run(bindings);
```

Sources:
- [lib/Importer/ONNXModelLoader.cpp](lib/Importer/ONNXModelLoader.cpp)
- [include/glow/Importer/ONNXModelLoader.h](include/glow/Importer/ONNXModelLoader.h)
- [tests/unittests/OnnxImporterTest.cpp](tests/unittests/OnnxImporterTest.cpp)

## Caffe2 Model Loader

The `Caffe2ModelLoader` loads models in Caffe2 format into Glow.

### Key Features

- Loads network description and weights from separate files
- Maps Caffe2 operations to Glow operations
- Supports quantized models
- Handles Caffe2-specific node attributes and parameters

### Loading Process

```mermaid
sequenceDiagram
    participant User as Code using Caffe2ModelLoader
    participant Loader as Caffe2ModelLoader
    participant Parser as Caffe2 Parser
    participant Glow as Glow Function
    
    User->>Loader: Caffe2ModelLoader(netFilename, weightFilename, inputs, types, F)
    Loader->>Parser: loadProtoFile(netFilename)
    Parser-->>Loader: Return NetDef (network description)
    Loader->>Parser: loadProtoFile(weightFilename)
    Parser-->>Loader: Return NetDef (weights)
    
    loop For each tensor in weights
        Loader->>Glow: Create Constant
    end
    
    loop For each input
        Loader->>Glow: Create Placeholder
    end
    
    loop For each node in network
        Loader->>Loader: Map Caffe2 op to Glow op
        Loader->>Glow: Create Node in Function
    end
    
    Loader-->>User: Return Success
```

### Usage Example

```cpp
// Create a Glow Function.
auto *F = mod.createFunction("main");

// Create a placeholder for input data.
auto *input = mod.createPlaceholder(ElemKind::FloatTy, {1, 3, 224, 224}, "input", false);

// Load Caffe2 model.
Placeholder *output;
Caffe2ModelLoader caffe2Loader(
    "predict_net.pb", "init_net.pb",
    {"input"}, {input->getType()}, *F);

// Get output placeholder.
output = EXIT_ON_ERR(caffe2Loader.getSingleOutput());

// Run network.
updateInputPlaceholdersByName(...);
EE.compile(CompilationMode::Infer);
EE.run(bindings);
```

Sources:
- [lib/Importer/Caffe2ModelLoader.cpp](lib/Importer/Caffe2ModelLoader.cpp)
- [include/glow/Importer/Caffe2ModelLoader.h](include/glow/Importer/Caffe2ModelLoader.h)
- [tests/unittests/Caffe2ImporterTest.cpp](tests/unittests/Caffe2ImporterTest.cpp)

## PyTorch Model Loader

The `PyTorchModelLoader` is part of the torch_glow integration and loads PyTorch JIT graphs into Glow.

### Key Features

- Loads PyTorch JIT IR directly
- Maps PyTorch operations to Glow operations
- Handles PyTorch tensor types and layouts
- Supports quantized operations
- Provides extensive customization through settings

### Architecture

The PyTorch model loader is more complex than the other importers because it integrates with PyTorch's JIT system and needs to handle PyTorch's dynamic features.

```mermaid
classDiagram
    class PyTorchModelLoader {
        +Function F_
        -valueMap_: Map~Value*, ValueMapping~
        -valueMapReverse_: Map~NodeValue, Value*~
        +loadJITGraph()
        -loadNode()
        -loadConstant()
        -loadAttributes()
    }
    
    class ValueMapping {
        -mappingType_: ValueMappingType
        -correctTypes_: vector~ScalarType~
        -nodeValue_: NodeValue
        -glowIValue_: unique_ptr~GlowIValue~
        +getMappedNodeValue()
        +getMappedGlowIValue()
    }
    
    class GlowIValue {
        -tag_: GlowIValueTag
        -payload_: variant~...~
        +isInt()
        +isTensor()
        +toInt()
        +toTensor()
    }
    
    PyTorchModelLoader --> ValueMapping : uses
    ValueMapping --> GlowIValue : contains
```

### Loading Process

The PyTorch model loader follows these steps:

1. Creates a mapping from PyTorch JIT Values to Glow NodeValues and IValues
2. Loads constants and attributes from the PyTorch module
3. Processes each node in the JIT graph, translating it to Glow operations
4. Sets up input and output placeholders
5. Returns the populated Glow Function

```mermaid
sequenceDiagram
    participant User as Code using PyTorchModelLoader
    participant Loader as PyTorchModelLoader
    participant JIT as PyTorch JIT IR
    participant Glow as Glow Function
    
    User->>Loader: loadJITGraph(F, graph, inputs, settings)
    
    loop For each input
        Loader->>Glow: Create Input Placeholder
    end
    
    Loader->>Loader: loadAttributes(graph, inputs)
    
    loop For each node in graph
        Loader->>Loader: Map PyTorch op to Glow op
        Loader->>Glow: Create Node in Function
    end
    
    loop For each graph output
        Loader->>Glow: Create Output Save Node
    end
    
    Loader-->>User: Return Success
```

### Integration with CachingGraphRunner

The PyTorch model loader is typically used via the `CachingGraphRunner`, which handles model compilation, caching, and execution:

```mermaid
flowchart TD
    PyTorch["PyTorch Model"] --> |JIT Graph| CachingGraphRunner
    
    subgraph "CachingGraphRunner"
        direction TB
        graphCache["Graph Cache"] --> |Hit| getEngine
        PyTorchModelLoader --> |Miss| compileGraph
        compileGraph --> |Generate| Function["Glow Function"]
        Function --> HostManager
        getEngine --> runGraph
    end
    
    HostManager --> |Compile| CompiledFunction
    runGraph --> |Execute| Output["Execution Results"]
```

Sources:
- [torch_glow/src/PyTorchModelLoader.cpp](torch_glow/src/PyTorchModelLoader.cpp)
- [torch_glow/src/PyTorchModelLoader.h](torch_glow/src/PyTorchModelLoader.h)
- [torch_glow/src/CachingGraphRunner.cpp](torch_glow/src/CachingGraphRunner.cpp)
- [torch_glow/src/PyTorchCommon.cpp](torch_glow/src/PyTorchCommon.cpp)

## Handling Quantized Models

All three model importers support loading quantized models, preserving quantization information throughout the compilation process.

### Key Components for Quantization

1. **Scale and Offset Loading**: Importers extract scale and offset values from the source model
2. **Type Conversion**: Maps source quantization types to Glow's quantized types
3. **Range Adjustment**: Handles different quantization ranges between frameworks
4. **Special Nodes**: Support for framework-specific quantized operations

### Quantized Tensor Loading

```mermaid
flowchart TD
    QuantizedTensor["Quantized Tensor from Model"] 
    --> CheckQuantParams["Check quantization parameters"]
    
    CheckQuantParams -->|"Single scale/offset"| SingleParams["Create quantized tensor with params"]
    CheckQuantParams -->|"Multiple scales/offsets"| MultiParams["Create tensor + separate scale/offset tensors"]
    
    SingleParams --> AdjustRange["Adjust quantization range if needed"]
    MultiParams --> AdjustRange
    
    AdjustRange --> FinalTensor["Final Glow Quantized Tensor"]
```

Sources:
- [include/glow/Importer/CommonOperatorLoader.h:96-279](include/glow/Importer/CommonOperatorLoader.h:96-279)
- [lib/Importer/ONNXModelLoader.cpp:137-171](lib/Importer/ONNXModelLoader.cpp:137-171)
- [lib/Importer/Caffe2ModelLoader.cpp:122-221](lib/Importer/Caffe2ModelLoader.cpp:122-221)
- [torch_glow/src/PyTorchModelLoader.cpp:42-46](torch_glow/src/PyTorchModelLoader.cpp:42-46)

## Extensions and Customizations

Each model importer provides mechanisms for customization:

### ONNX
- Symbol definition for dynamic shapes
- Custom operation loading
- RNN state configuration

### Caffe2
- Custom operator loading
- Layout customization (NCHW/NHWC)

### PyTorch
- Extensive settings via `PyTorchLoaderSettings`
- Custom operator registration
- Fusion control and debugging options

## Integration with Compilation Pipeline

After a model is imported, it goes through Glow's standard compilation pipeline:

1. **Graph Optimization**: Common optimizations like constant folding, CSE, etc.
2. **Backend-Specific Transformations**: Target-specific optimizations
3. **Code Generation**: Generation of executable code for the target platform
4. **Execution**: Running the model on the target hardware

The importers ensure that imported models have the correct structure and information needed for these subsequent phases.

## Conclusion

Model importers are a critical component of the Glow compiler framework, enabling it to support multiple ML frameworks while providing a unified compilation and optimization infrastructure. By translating model formats into Glow's internal representation, they allow Glow to optimize and deploy models from different frameworks to various hardware targets.

Sources:
- [include/glow/Importer/ONNXModelLoader.h](include/glow/Importer/ONNXModelLoader.h)
- [lib/Importer/ONNXModelLoader.cpp](lib/Importer/ONNXModelLoader.cpp)
- [include/glow/Importer/CommonOperatorLoader.h](include/glow/Importer/CommonOperatorLoader.h)
- [lib/Importer/Caffe2ModelLoader.cpp](lib/Importer/Caffe2ModelLoader.cpp)
- [torch_glow/src/PyTorchModelLoader.cpp](torch_glow/src/PyTorchModelLoader.cpp)
- [torch_glow/src/PyTorchModelLoader.h](torch_glow/src/PyTorchModelLoader.h)

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [torch_glow/src/CMakeLists.txt](torch_glow/src/CMakeLists.txt)
- [torch_glow/src/CachingGraphRunner.cpp](torch_glow/src/CachingGraphRunner.cpp)
- [torch_glow/src/CachingGraphRunner.h](torch_glow/src/CachingGraphRunner.h)
- [torch_glow/src/FuseKnownPatterns.cpp](torch_glow/src/FuseKnownPatterns.cpp)
- [torch_glow/src/FuseKnownPatterns.h](torch_glow/src/FuseKnownPatterns.h)
- [torch_glow/src/GlowFuser.cpp](torch_glow/src/GlowFuser.cpp)
- [torch_glow/src/GlowFuser.h](torch_glow/src/GlowFuser.h)
- [torch_glow/src/PyTorchCommon.cpp](torch_glow/src/PyTorchCommon.cpp)
- [torch_glow/src/PyTorchCommon.h](torch_glow/src/PyTorchCommon.h)
- [torch_glow/src/PyTorchModelLoader.cpp](torch_glow/src/PyTorchModelLoader.cpp)
- [torch_glow/src/PyTorchModelLoader.h](torch_glow/src/PyTorchModelLoader.h)
- [torch_glow/src/ShapeInferenceEngine.cpp](torch_glow/src/ShapeInferenceEngine.cpp)
- [torch_glow/src/ShapeInferenceEngine.h](torch_glow/src/ShapeInferenceEngine.h)
- [torch_glow/src/TorchGlowBackend.cpp](torch_glow/src/TorchGlowBackend.cpp)
- [torch_glow/src/TorchGlowBackend.h](torch_glow/src/TorchGlowBackend.h)
- [torch_glow/src/binding.cpp](torch_glow/src/binding.cpp)

</details>



This page describes how Glow integrates with PyTorch, allowing PyTorch models to be executed on various hardware targets supported by Glow. It covers the components that enable conversion from PyTorch's JIT representation to Glow's IR, the execution flow, and optimization mechanisms.

## Overview

The PyTorch integration allows Glow to act as a backend for PyTorch models. This integration provides several benefits:

1. **Hardware Acceleration** - Run PyTorch models on specialized hardware supported by Glow
2. **Model Optimization** - Apply Glow's graph optimizations to PyTorch models
3. **Quantization Support** - Execute quantized PyTorch models efficiently

PyTorch integration consists of several key components that work together to load, compile, and execute PyTorch models on Glow.

```mermaid
flowchart TD
    PyTorch["PyTorch Model"] --> TorchGlow["torch_glow"]
    
    subgraph TorchGlow
        ModelLoader["PyTorchModelLoader"] --> GraphRunner["CachingGraphRunner"]
        ShapeInf["ShapeInferenceEngine"] --> ModelLoader
        FusionPatterns["FuseKnownPatterns"] --> ModelLoader
        PyTorchBackend["TorchGlowBackend"] --> GraphRunner
    end
    
    TorchGlow --> GlowRuntime["Glow Runtime"]
    GlowRuntime --> Hardware["Hardware Backends\n(CPU/OpenCL/NNPI)"]
```

Sources: [torch_glow/src/PyTorchModelLoader.h](https://github.com/pytorch/glow/blob/master/torch_glow/src/PyTorchModelLoader.h), [torch_glow/src/TorchGlowBackend.h](https://github.com/pytorch/glow/blob/master/torch_glow/src/TorchGlowBackend.h), [torch_glow/src/CachingGraphRunner.h](https://github.com/pytorch/glow/blob/master/torch_glow/src/CachingGraphRunner.h)

## Integration Architecture

The PyTorch integration is structured around several key components:

1. **TorchGlowBackend** - Implements PyTorch's backend interface
2. **PyTorchModelLoader** - Converts PyTorch JIT Graph to Glow IR
3. **CachingGraphRunner** - Manages compilation and execution of Glow functions
4. **ShapeInferenceEngine** - Determines tensor shapes during compilation
5. **FuseKnownPatterns** - Optimizes PyTorch graphs before conversion

```mermaid
classDiagram
    class TorchGlowBackend {
        +is_available()
        +compile()
        +execute()
    }
    
    class PyTorchModelLoader {
        +loadJITGraph()
        +isNodeSupported()
    }
    
    class CachingGraphRunner {
        +runOnly()
        +run()
        +warmCache()
    }
    
    class ShapeInferenceEngine {
        +run()
        +getGraphOutputShape()
    }
    
    TorchGlowBackend --> CachingGraphRunner : uses
    CachingGraphRunner --> PyTorchModelLoader : uses
    PyTorchModelLoader --> ShapeInferenceEngine : uses
```

Sources: [torch_glow/src/TorchGlowBackend.cpp](https://github.com/pytorch/glow/blob/master/torch_glow/src/TorchGlowBackend.cpp), [torch_glow/src/PyTorchModelLoader.cpp](https://github.com/pytorch/glow/blob/master/torch_glow/src/PyTorchModelLoader.cpp), [torch_glow/src/CachingGraphRunner.cpp](https://github.com/pytorch/glow/blob/master/torch_glow/src/CachingGraphRunner.cpp)

## Execution Flow

When a PyTorch model is executed through the Glow backend, it follows this flow:

```mermaid
sequenceDiagram
    participant User
    participant Backend as TorchGlowBackend
    participant Runner as CachingGraphRunner
    participant Loader as PyTorchModelLoader
    participant Glow as Glow Runtime
    
    User->>Backend: compile(model)
    Backend->>Runner: createNew()
    Backend->>User: Return handle
    
    User->>Backend: execute(handle, inputs)
    Backend->>Runner: run(inputs)
    Runner->>Runner: Check cache for input shape
    
    alt Shape not in cache
        Runner->>Loader: loadJITGraph()
        Loader->>Glow: Convert graph to Glow IR
        Glow->>Runner: Return compiled function
        Runner->>Runner: Cache function
    end
    
    Runner->>Glow: Execute function
    Glow->>Runner: Return outputs
    Runner->>Backend: Return outputs
    Backend->>User: Return outputs
```

Sources: [torch_glow/src/TorchGlowBackend.cpp](https://github.com/pytorch/glow/blob/master/torch_glow/src/TorchGlowBackend.cpp), [torch_glow/src/CachingGraphRunner.cpp](https://github.com/pytorch/glow/blob/master/torch_glow/src/CachingGraphRunner.cpp)

## PyTorchModelLoader

The PyTorchModelLoader is responsible for converting PyTorch JIT graphs to Glow functions. It maps PyTorch operations to equivalent Glow nodes and handles the conversion of tensor shapes and types.

```mermaid
flowchart TD
    Graph["PyTorch JIT Graph"] --> ModelLoader["PyTorchModelLoader"]
    
    subgraph ModelLoader["PyTorchModelLoader"]
        direction LR
        LoadGraph["loadJITGraph"] --> MapOps["Map PyTorch Ops to Glow"]
        MapOps --> CreateNodes["Create Glow Nodes"]
        CreateNodes --> LinkNodes["Link Nodes & Create Function"]
    end
    
    ModelLoader --> GlowFunction["Glow Function"]
```

The PyTorchModelLoader maps PyTorch values to Glow NodeValues using the `ValueMapping` class:

```mermaid
classDiagram
    class PyTorchModelLoader {
        -valueMap_: Map~Value*, ValueMapping~
        +addValueMapping()
        +hasGlowNodeValueForValue()
        +getGlowNodeValueForValue()
        +loadJITGraph()
    }
    
    class ValueMapping {
        -mappingType_: ValueMappingType
        -nodeValue_: NodeValue
        -glowIValue_: GlowIValue*
        +getMappedNodeValue()
        +getMappedGlowIValue()
    }
    
    PyTorchModelLoader --> ValueMapping : contains
```

The loader handles a wide variety of PyTorch operations, mapping them to equivalent Glow operations. The mapping is defined in a symbol mapping table:

```cpp
// Snippet showing symbol mapping pattern
// From torch_glow/src/PyTorchModelLoader.cpp
const PyTorchModelLoader::MappingOfMemberFunctions
PyTorchModelLoader::buildSymbolsMapping() {
  auto symbolLoaderMapping = MappingOfMemberFunctions({
      {{"aten::type_as"},
       &PyTorchModelLoader::loadTypeAs,
       &PyTorchModelLoader::getCorrectTypeFromInput<1>},
      {{"aten::contiguous"},
       &PyTorchModelLoader::loadCopy<2, false>,
       &PyTorchModelLoader::getCorrectTypeFromInput<0>},
      // ... many more mappings
  });
  // ...
}
```

Sources: [torch_glow/src/PyTorchModelLoader.cpp](https://github.com/pytorch/glow/blob/master/torch_glow/src/PyTorchModelLoader.cpp), [torch_glow/src/PyTorchModelLoader.h:99-150](https://github.com/pytorch/glow/blob/master/torch_glow/src/PyTorchModelLoader.h#L99-L150)

## TorchGlowBackend

The TorchGlowBackend implements PyTorch's backend interface, allowing Glow to be registered as a PyTorch backend. It handles compilation and execution of PyTorch models on Glow.

```mermaid
classDiagram
    class PyTorchBackendInterface {
        <<interface>>
        +is_available()
        +compile()
        +execute()
    }
    
    class TorchGlowBackend {
        -handleToRunnerMap_: Map
        +is_available()
        +compile()
        +execute()
    }
    
    PyTorchBackendInterface <|-- TorchGlowBackend : implements
```

The registration of the backend happens during initialization:

```cpp
// Registering the backend
// From torch_glow/src/TorchGlowBackend.cpp
torch::jit::backend<TorchGlowBackend> &torchGlowBackend() {
  static auto cls = torch::jit::backend<TorchGlowBackend>("glow");
  static auto pre_reg =
      torch::jit::backend_preprocess_register("glow", preprocess);
  return cls;
}

void registerTorchGlowBackendAndDeps() {
  (void)torchGlowBackend();
  registerPyTorchGlowCustomClasses();
  registerGlowHelperOps();
}
```

The backend compilation process includes:
1. Preprocessing the PyTorch module
2. Creating a CachingGraphRunner for the module
3. (Optional) Creating a JITGraphRunner for debugging
4. Returning a handle that can be used for execution

Sources: [torch_glow/src/TorchGlowBackend.cpp](https://github.com/pytorch/glow/blob/master/torch_glow/src/TorchGlowBackend.cpp), [torch_glow/src/TorchGlowBackend.h:49-73](https://github.com/pytorch/glow/blob/master/torch_glow/src/TorchGlowBackend.h#L49-L73)

## CachingGraphRunner

The CachingGraphRunner is responsible for managing the compilation and execution of Glow functions. It maintains a cache of compiled functions for different input shapes, avoiding the need to recompile for previously seen shapes.

```mermaid
flowchart TD
    Inputs["PyTorch Inputs"] --> InputHash["Hash Input Shapes"]
    InputHash --> CacheCheck{"Function\nCached?"}
    
    subgraph CachingGraphRunner
        CacheCheck -->|Yes| GetCache["Get Cached Function"]
        CacheCheck -->|No| Compile["Compile New Function"]
        Compile --> StoreCache["Store Function in Cache"]
        StoreCache --> GetCache
    end
    
    GetCache --> Execute["Execute Function"]
    Execute --> Outputs["Return Outputs"]
```

The CachingGraphRunner maintains a map from input shapes to compiled Glow functions:

```mermaid
classDiagram
    class CachingGraphRunner {
        -perGlowGraphInfoMap_: Map~size_t, PerGlowGraphInfo~
        -hostManager_: HostManager*
        +run()
        +runOnly()
        +warmCache()
    }
    
    class PerGlowGraphInfo {
        +inputPlaceholders: vector~Placeholder*~
        +outputPlaceholders: vector~Placeholder*~
        +functionName: string
        +settings: PyTorchLoaderSettings
    }
    
    CachingGraphRunner --> PerGlowGraphInfo : contains
```

The key methods of the CachingGraphRunner include:
- `run()` - Executes a PyTorch model with given inputs
- `runOnly()` - Executes a specific cached function (skips hashing)
- `warmCache()` - Pre-compiles functions for various input shapes

Sources: [torch_glow/src/CachingGraphRunner.cpp](https://github.com/pytorch/glow/blob/master/torch_glow/src/CachingGraphRunner.cpp), [torch_glow/src/CachingGraphRunner.h:36-146](https://github.com/pytorch/glow/blob/master/torch_glow/src/CachingGraphRunner.h#L36-L146)

## Shape Inference Engine

The ShapeInferenceEngine is used to determine tensor shapes during compilation. This is important for creating properly sized placeholders in the Glow function.

```mermaid
flowchart LR
    JITGraph["PyTorch JIT Graph"] --> ShapeInference["ShapeInferenceEngine"]
    Inputs["Input Tensors"] --> ShapeInference
    
    subgraph ShapeInferenceEngine
        direction TB
        MapInputs["Map Input Shapes"] --> InferShapes["Infer Node Output Shapes"]
        InferShapes --> PropagateShapes["Propagate Shapes"]
    end
    
    ShapeInference --> OutputShapes["Output Shapes"]
```

The ShapeInferenceEngine maintains a map of PyTorch Values to their shapes:

```mermaid
classDiagram
    class ShapeInferenceEngine {
        -shapeMap_: Map~Value*, VariableMeta~
        -blockList_: Set~string~
        +run()
        +getGraphOutputShape()
        +getVariableMap()
    }
    
    class VariableMeta {
        +listOfShape: vector~ElemShape~
        +intValue: vector~int64_t~
        +dtype: ScalarType
    }
    
    ShapeInferenceEngine --> VariableMeta : uses
```

The inference process works by:
1. Setting shapes for graph inputs
2. Traversing the graph in topological order
3. Applying shape inference rules for each node
4. Collecting the final output shapes

Sources: [torch_glow/src/ShapeInferenceEngine.cpp](https://github.com/pytorch/glow/blob/master/torch_glow/src/ShapeInferenceEngine.cpp), [torch_glow/src/ShapeInferenceEngine.h:69-107](https://github.com/pytorch/glow/blob/master/torch_glow/src/ShapeInferenceEngine.h#L69-L107)

## PyTorch Operator Support

The PyTorch integration supports a wide range of PyTorch operators. The following table shows some of the key operators that can be mapped to Glow:

| PyTorch Operator | Glow Equivalent | Notes |
|------------------|-----------------|-------|
| aten::add        | AddNode         | Handles broadcasting |
| aten::matmul     | MatMulNode      | |
| aten::conv2d     | ConvolutionNode | Various parameters supported |
| aten::relu       | ReluNode        | |
| aten::tanh       | TanhNode        | |
| aten::linear     | FullyConnectedNode | |
| aten::max_pool2d | MaxPoolNode     | |
| aten::avg_pool2d | AvgPoolNode     | |
| aten::dropout    | No-op during inference | |
| aten::batch_norm | BatchNormalizationNode | Uses running stats for inference |

The supported operators are defined in the `buildSymbolsMapping()` function in `PyTorchModelLoader.cpp`.

Sources: [torch_glow/src/PyTorchModelLoader.cpp:1352-1459](https://github.com/pytorch/glow/blob/master/torch_glow/src/PyTorchModelLoader.cpp#L1352-L1459)

## Operator Fusion

The PyTorch integration includes mechanisms to fuse multiple PyTorch operators into a single Glow operator for better performance:

```mermaid
flowchart LR
    PyTorchGraph["PyTorch Graph"] --> Patterns["Pattern Matching"]
    Patterns --> Fusion["Operator Fusion"]
    Fusion --> OptimizedGraph["Optimized Graph"]
```

Examples of fusion patterns include:
- Fusing `quantized::conv2d_prepack` + `quantized::conv2d` into `glow::unpacked_quantized_conv2d`
- Fusing `prim::ListConstruct` + `aten::cat` into `prim::FusedConcat`
- Fusing branched linear patterns into `glow::fused_linear`

The fusion is implemented in `FuseKnownPatterns.cpp`:

```cpp
// Example of fusion pattern
// From torch_glow/src/FuseKnownPatterns.cpp
void fuseConvPrepack(std::shared_ptr<torch::jit::Graph> &graph) {
  // ...
  std::string convPrepackPattern = R"IR(
  graph(%input, %w, %b, %stride, %padding, %dilation, %groups, %scale, %zero_point):
    %prepacked_weight = quantized::conv2d_prepack(%w, %b, %stride, %padding, %dilation, %groups)
    %res = quantized::conv2d(%input, %prepacked_weight, %scale, %zero_point)
    return (%res))IR";

  std::string convFused = R"IR(
  graph(%input, %w, %b, %stride, %padding, %dilation, %groups, %scale, %zero_point):
    %res = glow::unpacked_quantized_conv2d(%input, %w, %b, %stride, %padding, %dilation, %groups, %scale, %zero_point)
    return (%res))IR";

  // Replace the pattern in the graph
  torch::jit::SubgraphRewriter convToUnpackedConv;
  convToUnpackedConv.RegisterRewritePattern(convPrepackPattern, convFused);
  convToUnpackedConv.runOnGraph(graph);
  // ...
}
```

Sources: [torch_glow/src/FuseKnownPatterns.cpp:66-104](https://github.com/pytorch/glow/blob/master/torch_glow/src/FuseKnownPatterns.cpp#L66-L104), [torch_glow/src/FuseKnownPatterns.h](https://github.com/pytorch/glow/blob/master/torch_glow/src/FuseKnownPatterns.h)

## Settings and Configuration

The PyTorch integration provides a number of settings that can be configured to control the behavior of the compilation and execution:

```mermaid
classDiagram
    class PyTorchLoaderSettings {
        +fusionPassEnabled: bool
        +dumpGlowDag: bool
        +convertToFP16: bool
        +clipFP16: bool
        +opBlocklist: Set~Symbol~
        +backendName: string
        +numDevices: int32_t
        +toString()
    }
```

These settings can be accessed and modified through the Python API:

```python
# Example of setting configuration
import torch_glow

# Enable fusion pass
torch_glow.enableFusionPass()

# Enable FP16 conversion
torch_glow.enable_convert_to_fp16()

# Set the backend
torch_glow.setGlowBackend("CPU")
```

The settings are defined in `PyTorchCommon.h` and implemented in `PyTorchCommon.cpp`. They control various aspects of the compilation and execution, such as:
- Whether to fuse operations
- Whether to convert to FP16
- Which backend to use
- How many devices to use
- Whether to dump debug information

Sources: [torch_glow/src/PyTorchCommon.h:43-291](https://github.com/pytorch/glow/blob/master/torch_glow/src/PyTorchCommon.h#L43-L291), [torch_glow/src/PyTorchCommon.cpp:346-426](https://github.com/pytorch/glow/blob/master/torch_glow/src/PyTorchCommon.cpp#L346-L426)

## Python Bindings

The PyTorch integration provides Python bindings through `binding.cpp`, which exposes the functionality to Python:

```mermaid
flowchart LR
    PyTorch["PyTorch Python"] --> Bindings["Python Bindings"]
    Bindings --> TorchGlow["torch_glow C++"]
    TorchGlow --> Glow["Glow Framework"]
```

The bindings are created using pybind11 and expose functions for:
- Enabling/disabling the fusion pass
- Setting compilation options
- Configuring the backend
- Setting debugging options

Sources: [torch_glow/src/binding.cpp](https://github.com/pytorch/glow/blob/master/torch_glow/src/binding.cpp), [torch_glow/src/CMakeLists.txt:58-68](https://github.com/pytorch/glow/blob/master/torch_glow/src/CMakeLists.txt#L58-L68)

## Usage Example

A typical usage of the PyTorch integration might look like this:

```python
import torch
import torch_glow

# Define a PyTorch model
class SimpleModel(torch.nn.Module):
    def __init__(self):
        super(SimpleModel, self).__init__()
        self.linear = torch.nn.Linear(10, 5)
        self.relu = torch.nn.ReLU()
        
    def forward(self, x):
        return self.relu(self.linear(x))

# Create and trace the model
model = SimpleModel()
example_input = torch.rand(1, 10)
traced_model = torch.jit.trace(model, example_input)

# Configure torch_glow
torch_glow.setGlowBackend("CPU")
torch_glow.enableFusionPass()

# Compile the model for Glow
compiled_model = torch_glow.to_glow(traced_model)

# Run the model
output = compiled_model(example_input)
```

## Conclusion

The PyTorch integration in Glow provides a seamless way to execute PyTorch models on various hardware targets. The integration handles the conversion from PyTorch's representation to Glow's IR, optimizes the model using fusion and other techniques, and executes it efficiently using the Glow runtime.

Key components include:
- TorchGlowBackend for implementing the PyTorch backend interface
- PyTorchModelLoader for converting PyTorch operators to Glow nodes
- CachingGraphRunner for managing compilation and execution
- ShapeInferenceEngine for determining tensor shapes
- Operator fusion mechanisms for better performance

These components work together to provide an efficient and flexible way to run PyTorch models on Glow-supported hardware.

---

# Page: ONNX Model Loading

# ONNX Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Flags/Flags.h](include/glow/Flags/Flags.h)
- [include/glow/Importer/CommonOperatorLoader.h](include/glow/Importer/CommonOperatorLoader.h)
- [include/glow/Importer/ONNXModelLoader.h](include/glow/Importer/ONNXModelLoader.h)
- [include/glow/Optimizer/GraphOptimizer/CompilationContext.h](include/glow/Optimizer/GraphOptimizer/CompilationContext.h)
- [lib/Flags/Flags.cpp](lib/Flags/Flags.cpp)
- [lib/Importer/Caffe2ModelLoader.cpp](lib/Importer/Caffe2ModelLoader.cpp)
- [lib/Importer/ONNXModelLoader.cpp](lib/Importer/ONNXModelLoader.cpp)
- [lib/Onnxifi/HostManagerOnnxifi.cpp](lib/Onnxifi/HostManagerOnnxifi.cpp)
- [tests/unittests/Caffe2ImporterTest.cpp](tests/unittests/Caffe2ImporterTest.cpp)
- [tests/unittests/OnnxExporterTest.cpp](tests/unittests/OnnxExporterTest.cpp)
- [tests/unittests/OnnxImporterTest.cpp](tests/unittests/OnnxImporterTest.cpp)
- [tests/unittests/Repro.cpp](tests/unittests/Repro.cpp)

</details>



The ONNX Model Loading system in Glow enables importing neural network models from the Open Neural Network Exchange (ONNX) format into Glow's internal representation. This document covers the architecture, workflow, and features of the ONNX loading process, including how models are parsed from files, how tensors are loaded, and how operators are converted to Glow's IR. For information about PyTorch integration with Glow, see [PyTorch Integration](#3.1).

## Architecture Overview

The ONNX model loading system consists of several key components that work together to transform an ONNX model into Glow's internal representation.

```mermaid
flowchart TD
    subgraph "Input"
        ONNXFile["ONNX Model File (.onnx/.onnxtxt)"]
        ModelProto["ONNX ModelProto"]
    end
    
    subgraph "ONNX Model Loading System"
        ONNXModelLoader["ONNXModelLoader class"]
        CommonLoader["CommonOperatorLoader base class"]
        TensorLoader["Tensor Loading Utilities"]
        TypeConversion["Type Conversion System"]
        OperatorLoading["Operator Loading Methods"]
    end
    
    subgraph "Output"
        GlowFunction["Glow Function"]
        GlowNodes["Glow Nodes"]
        GlowTensors["Glow Tensors"]
    end
    
    ONNXFile -->|"parseOnnxFile()"| ModelProto
    ModelProto -->|"constructor"| ONNXModelLoader
    ONNXModelLoader -->|"inherits from"| CommonLoader
    ONNXModelLoader -->|"uses"| TensorLoader
    ONNXModelLoader -->|"uses"| TypeConversion
    ONNXModelLoader -->|"implements"| OperatorLoading
    ONNXModelLoader -->|"creates"| GlowFunction
    ONNXModelLoader -->|"populates"| GlowNodes
    TensorLoader -->|"creates"| GlowTensors
```

Sources: [include/glow/Importer/ONNXModelLoader.h:76-107](), [lib/Importer/ONNXModelLoader.cpp:598-612]()

## Key Components

### ONNXModelLoader

The `ONNXModelLoader` class is the primary interface for importing ONNX models. It inherits from `CommonOperatorLoader` which provides common functionality for importing operators across different model formats.

```mermaid
classDiagram
    class CommonOperatorLoader {
        +loadAttribute()
        +getBroadcast()
        +hasMultidirectionalBroadcast()
        +loadTypeFromAttribute()
        +createAndRegisterConstant()
    }
    
    class ONNXModelLoader {
        -irVersion_: size_t
        -opsetVersion_: size_t
        -useGlowCustomOps_: bool
        -staticInputs_: unordered_set~string~
        -constFoldFuns_: unordered_set~Function*~
        +loadOperator()
        +getSingleOutput()
        +getNodeValueByName()
        +getTensorType()
        +loadProto()
        +loadConstant()
        +loadConv()
        +loadSlice()
        +loadSoftmax()
        +...()
    }
    
    CommonOperatorLoader <|-- ONNXModelLoader
```

Sources: [include/glow/Importer/ONNXModelLoader.h:76-831](). [lib/Importer/ONNXModelLoader.cpp:17-148]()

### Tensor Loading and Type Conversion

The system provides utilities for loading tensors from ONNX format and converting between ONNX and Glow data types.

```mermaid
flowchart TD
    ONNXTensor["ONNX TensorProto"] --> |"loadTensor()"| GlowTensor["Glow Tensor"]
    ONNXTypeInfo["ONNX Type Info"] --> |"getTensorType()"| GlowType["Glow TypeRef"]
    
    subgraph "Type Conversion"
        DataTypeConversion["onnxTensorDataTypeToElemKind()"]
        ShapeConversion["getProtoShape()"]
        QuantParamConversion["parseTypeFromDocString()"]
    end
    
    ONNXTensor --> DataTypeConversion
    ONNXTensor --> ShapeConversion
    ONNXTensor --> QuantParamConversion
```

Sources: [lib/Importer/ONNXModelLoader.cpp:672-857](). [lib/Importer/ONNXModelLoader.cpp:138-171]()

## Loading Process

The ONNX model loading process follows these main steps:

```mermaid
flowchart TD
    Load["Load ONNX file"] --> Parse["Parse GraphProto"]
    Parse --> ProcessIO["Process inputs and outputs"]
    ProcessIO --> Iterate["Iterate through nodes"]
    Iterate --> LoadOperator["Load each operator"]
    LoadOperator --> CreateGlowNodes["Create corresponding Glow nodes"]
    CreateGlowNodes --> LoadConstants["Load constants/weights"]
    LoadConstants --> FinalizeFun["Finalize Glow function"]
    FinalizeFun --> ReturnFun["Return loaded function"]
    
    subgraph "LoadOperator Details"
        GetOpName["Get operator name"]
        LoadArgs["Load arguments"]
        SpecializedLoader["Call specialized loader\n(e.g. loadConv, loadRelu)"]
        FallbackLoader["Use fallback loader"]
        ConstantFolding["Apply constant folding if needed"]
    end
    
    LoadOperator --> GetOpName
    GetOpName --> LoadArgs
    LoadArgs --> SpecializedLoader
    SpecializedLoader -->|"if not available"| FallbackLoader
    SpecializedLoader -->|"if eligible"| ConstantFolding
    FallbackLoader -->|"if eligible"| ConstantFolding
```

Sources: [lib/Importer/ONNXModelLoader.cpp:890-1032](). [lib/Importer/ONNXModelLoader.cpp:4100-4174]()

## Configuration and Command-Line Options

The ONNX Model Loader supports various configuration options and command-line flags to control the loading process:

| Option | Description | Default |
|--------|-------------|---------|
| `onnx-define-symbol` | Define placeholder symbols in ONNX models | None |
| `onnx-export-rnn-states` | Export RNN states as placeholders | false |
| `loop-unroll-limit` | Maximum iterations for Loop op unrolling | 20 |
| Custom Ops Mode | Use Glow custom ops format | false |
| ZIP Mode | Support loading from ZIP archives | false |

Sources: [lib/Importer/ONNXModelLoader.cpp:47-78](). [tests/unittests/Repro.cpp:184-194]()

## Handling Tensors and Types

### Tensor Loading

The `loadTensor` function handles converting ONNX tensor data to Glow tensors, supporting various data types:

```mermaid
flowchart TD
    ONNXTensor["ONNX TensorProto"] --> CheckDataType["Check data type"]
    CheckDataType --> ExtractDims["Extract dimensions"]
    ExtractDims --> AllocateTensor["Allocate Glow tensor"]
    AllocateTensor --> CheckDataSource["Check data source\n(raw_data or type-specific field)"]
    
    subgraph "Data Loading by Type"
        LoadFloat["Load FLOAT"]
        LoadFloat16["Load FLOAT16"]
        LoadBFloat16["Load BFLOAT16"]
        LoadInt64["Load INT64"]
        LoadInt32["Load INT32"]
        LoadInt8["Load INT8"]
        LoadUInt8["Load UINT8"]
        LoadBool["Load BOOL"]
    end
    
    CheckDataSource --> LoadFloat
    CheckDataSource --> LoadFloat16
    CheckDataSource --> LoadBFloat16
    CheckDataSource --> LoadInt64
    CheckDataSource --> LoadInt32
    CheckDataSource --> LoadInt8
    CheckDataSource --> LoadUInt8
    CheckDataSource --> LoadBool
```

Sources: [lib/Importer/ONNXModelLoader.cpp:672-857]()

### Type Conversion

ONNX data types are mapped to Glow's `ElemKind` through conversion functions:

| ONNX Type | Glow ElemKind |
|-----------|---------------|
| FLOAT | FloatTy |
| FLOAT16 | Float16Ty |
| BFLOAT16 | BFloat16Ty |
| INT64 | Int64ITy |
| INT32 | Int32ITy |
| INT8 | Int8QTy |
| UINT8 | UInt8FusedQTy |
| BOOL | BoolTy |

Sources: [lib/Importer/ONNXModelLoader.cpp:138-171](). [lib/Importer/ONNXModelLoader.cpp:866-898]()

## Operator Conversion

The loader maps ONNX operators to Glow nodes, with specialized loading functions for many operators:

```mermaid
flowchart LR
    subgraph "ONNX Operators"
        ONNXConv["Conv"]
        ONNXRelu["Relu"]
        ONNXSoftmax["Softmax"]
        ONNXMatMul["MatMul"]
        ONNXAdd["Add"]
        ONNXOthers["...other operators"]
    end
    
    subgraph "Loading Methods"
        LoadConv["loadConv()"]
        LoadRelu["loadRelu()"]
        LoadSoftmax["loadSoftmax()"]
        LoadMatMul["loadMatMul()"]
        LoadAdd["loadAdd()"]
        LoadOthers["...other loaders"]
    end
    
    subgraph "Glow Nodes"
        GlowConv["ConvolutionNode"]
        GlowRelu["ReluNode"]
        GlowSoftmax["SoftMaxNode"]
        GlowMatMul["MatMulNode"]
        GlowAdd["AddNode"]
        GlowOthers["...other nodes"]
    end
    
    ONNXConv --> LoadConv --> GlowConv
    ONNXRelu --> LoadRelu --> GlowRelu
    ONNXSoftmax --> LoadSoftmax --> GlowSoftmax
    ONNXMatMul --> LoadMatMul --> GlowMatMul
    ONNXAdd --> LoadAdd --> GlowAdd
    ONNXOthers --> LoadOthers --> GlowOthers
```

Sources: [include/glow/Importer/ONNXModelLoader.h:137-831](). [lib/Importer/ONNXModelLoader.cpp:4183-4327]()

## Advanced Features

### Custom Operators

The system supports loading Glow custom operators through a special extension to the ONNX format:

```mermaid
flowchart TD
    CheckOpType["Check operator type"] --> IsGlowOp{"Is Glow custom op?"}
    IsGlowOp -->|"Yes"| LoadGlowOp["tryLoadGlowCustomOp()"]
    IsGlowOp -->|"No"| StandardOps["Standard operator loading"]
    LoadGlowOp --> ReadAttrs["Read operator attributes"]
    ReadAttrs --> CreateGlowNode["Create appropriate Glow node"]
```

Sources: [lib/Importer/ONNXModelLoader.cpp:108-111](). [lib/Importer/ONNXModelLoader.cpp:4122-4170]()

### Constant Folding

The loader supports constant folding during import for operations with constant inputs:

```mermaid
flowchart TD
    CheckConstant["Check if inputs are constant"] --> CanFold{"Can be folded?"}
    CanFold -->|"Yes"| CreateTempFun["Create temporary function"]
    CanFold -->|"No"| NormalLoad["Normal node loading"]
    CreateTempFun --> LoadOpInTemp["Load op in temp function"]
    LoadOpInTemp --> RunInterpreter["Run with Interpreter backend"]
    RunInterpreter --> ExtractResults["Extract result constants"]
    ExtractResults --> RemoveTemp["Remove temporary function"]
```

Sources: [lib/Importer/ONNXModelLoader.cpp:113-127](). [lib/Importer/Caffe2ModelLoader.cpp:702-726]()

### Quantized Models

The loader has special handling for quantized models with scale and offset information:

```mermaid
flowchart TD
    CheckQuantized{"Is quantized type?"} -->|"Yes"| ExtractParams["Extract quantization parameters"]
    CheckQuantized -->|"No"| RegularType["Create regular type"]
    ExtractParams --> CheckSource{"From docstring/metadata?"}
    CheckSource -->|"Yes"| ParseDocString["parseTypeFromDocString()"]
    CheckSource -->|"No"| UseDefaults["Use default scale/offset"]
    ParseDocString --> CreateQuantType["Create quantized type"]
    UseDefaults --> CreateQuantType
```

Sources: [lib/Importer/ONNXModelLoader.cpp:515-582](). [lib/Importer/ONNXModelLoader.cpp:745-766]()

## Usage Example

To load an ONNX model in Glow, you would typically use code similar to:

```
// Create a Glow Function in a Module
Module module;
Function *F = module.createFunction("main");

// Load the ONNX model
ONNXModelLoader onnxLoader("model.onnx", {}, {}, *F);

// Get the output node
Placeholder *output = EXIT_ON_ERR(onnxLoader.getSingleOutput());

// Create bindings and run the model
PlaceholderBindings bindings;
bindings.allocate(module.getPlaceholders());
```

Sources: [tests/unittests/OnnxImporterTest.cpp:235-267](). [tests/unittests/Repro.cpp:460-477]()

## Conclusion

The ONNX Model Loading system in Glow provides a comprehensive solution for importing neural network models from the ONNX format. It handles the conversion of operators, tensors, and types while supporting advanced features like quantization, constant folding, and custom operators. This system is a critical component of Glow's ability to interoperate with various machine learning frameworks through the ONNX standard.

---

# Page: Optimization System

# Optimization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def](include/glow/Optimizer/GraphOptimizer/FunctionPasses.def)
- [lib/Backends/CPU/Transforms.cpp](lib/Backends/CPU/Transforms.cpp)
- [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp](lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp)
- [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp](lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp)
- [tests/unittests/GraphOptzTest.cpp](tests/unittests/GraphOptzTest.cpp)

</details>



The Optimization System in Glow is responsible for transforming neural network computation graphs to improve performance, reduce memory usage, and enable efficient execution on target hardware. This page describes the architecture and components of the optimization framework, the standard optimization pipeline, and the various types of optimization passes available in Glow.

For information about specific graph optimizations, see [Graph Optimization](#4.1). For backend-specific optimizations, see [Backend-Specific Optimizations](#4.2).

## Architecture Overview

The Glow Optimization System uses a pass-based architecture where individual optimization passes are organized into pipelines and applied to functions in a specific order. Each pass transforms the graph in some way, and the collection of these transformations produces an optimized computational graph.

```mermaid
flowchart TD
    subgraph "Input"
        IR["Function/Graph"]
    end
    
    subgraph "Optimization System"
        direction TB
        PM["FunctionPassPipeline"] --> PassManager["FunctionPassManager"]
        PassManager --> Pass1["Optimization Pass 1"]
        PassManager --> Pass2["Optimization Pass 2"]
        PassManager --> PassN["Optimization Pass N"]
        Pass1 --> Graph1["Transformed Graph"]
        Pass2 --> Graph2["Transformed Graph"]
        PassN --> GraphN["Final Optimized Graph"]
    end
    
    IR --> PM
    GraphN --> Output["Optimized Function/Graph"]
```

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:56-283]()

## Core Components

### FunctionPassPipeline

The `FunctionPassPipeline` is a collection of optimization passes that are applied in sequence to a function. Glow provides several predefined pipelines for different scenarios:

1. `createDefaultGraphOptimizationPassPipeline()` - The standard optimization pipeline
2. `createFP16GraphOptimizationPassPipeline()` - A specialized pipeline for FP16 optimizations
3. `createDefaultFoldPassPipeline()` - A pipeline focused on folding operations

```mermaid
classDiagram
    class FunctionPassPipeline {
        +vector~FunctionPassConfig~ configs
        +pushBack(FunctionPassConfig)
        +clear()
        +size()
        +at(idx)
        +initFromFile(filename)
        +dumpToFile(filename)
    }
    
    class FunctionPassConfig {
        +FunctionPassID passID
        +ConvergenceMode convergenceMode
        +CompilationModes enabledModes
        +DCERequiredMode dceMode
        +getNameOfPass()
        +getPassID()
        +getConvergenceMode()
        +getEnabledCompilationModes()
        +getDCERequiredMode()
    }
    
    FunctionPassPipeline "1" *-- "many" FunctionPassConfig
```

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:56-288]()

### FunctionPassConfig

Each optimization pass is configured with a `FunctionPassConfig` that specifies:

- **Pass ID**: Identifies the specific optimization pass
- **Convergence Mode**: Controls how many times a pass is run
  - `OnePass`: Run the pass once
  - `UntilFixedPoint`: Run until no more changes are made
- **Compilation Modes**: Specifies whether the pass applies to inference, training, or both
- **DCE Required Mode**: Specifies whether DCE should be run before the pass

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:283-359]()

## Standard Optimization Pipeline

The default optimization pipeline applies a series of passes in a specific order to maximize the effectiveness of optimizations. The pipeline is defined in `createDefaultGraphOptimizationPassPipeline()`.

```mermaid
flowchart TB
    Start["Input Graph"] --> EliminateNoop["EliminateNoop"]
    EliminateNoop --> SinkCode["SinkCode (Until Fixed Point)"]
    SinkCode --> ConvTranspose["ConvTransposeBiasAddFold"]
    ConvTranspose --> TransposeReshape["OptimizeTransposeIntoReshape"]
    TransposeReshape --> ArithNodes["OptimizeArithmeticNodes"]
    ArithNodes --> FoldLayerNorm["FoldLayerNormArithmetic"]
    FoldLayerNorm --> OptReshape["OptimizeReshape"]
    OptReshape --> TransposeConst["TransposeConstants"]
    TransposeConst --> CSE["CSE"]
    CSE --> MergePad["MergePadIntoConvolution"]
    MergePad --> SmallConv["OptimizeSmallConv"]
    
    subgraph "Middle Passes"
        MatMulMerge["MergeMatMulOnLHS/RHS"]
        BatchedAdd["MergeBatchedAdd"]
        ReduceMean["OptimizeReduceMean"]
        BatchNorm["OptimizeBatchNorm"]
        Quantization["OptimizeQuantization"]
    end
    
    SmallConv --> MatMulMerge
    MatMulMerge --> BatchedAdd
    BatchedAdd --> ReduceMean
    ReduceMean --> BatchNorm
    BatchNorm --> Quantization
    
    Quantization --> SinkReshapes["SinkReshapes (Until Fixed Point)"]
    SinkReshapes --> FinalDCE["DCE"]
    FinalDCE --> End["Optimized Graph"]
```

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:58-221]()

## Optimization Pass Types

Glow includes a comprehensive set of optimization passes defined in `FunctionPasses.def`. Here are some key categories:

### 1. Dead Code Elimination (DCE)

Removes nodes that have no users and don't produce outputs or have side effects. This keeps the graph clean and reduces memory usage.

```cpp
bool DCE::run(Function *F, const CompilationContext &cctx) {
  // Remove unused nodes and constants
}
```

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:197-246]()

### 2. Code Motion Passes

These passes move operations around the graph to enable further optimizations:

- **SinkCode**: Moves operations down the graph (e.g., pushes Transpose below other operations)
- **HoistCode**: Moves operations up the graph 
- **SinkReshapes**: Specifically targets Reshape operations for sinking

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:652-983](), [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:22-24]()

### 3. Common Subexpression Elimination (CSE)

Identifies and eliminates redundant computations by reusing results.

Sources: [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:41]()

### 4. Node-Specific Optimizations

Optimizations targeting specific types of operations:

- **OptimizeBatchNorm**: Merges batch normalization into convolution when possible
- **OptimizeConvolutions**: Optimizes convolution operations
- **OptimizeArithmeticNodes**: Simplifies arithmetic operations using algebraic identities
- **OptimizeReshape**: Eliminates unnecessary reshape operations
- **OptimizeSplat**: Optimizes splat (broadcasting) operations

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:389-399](), [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:25-54]()

### 5. Operation Folding Passes

These passes combine multiple operations into simpler equivalents:

- **FoldLayerNormArithmetic**: Folds arithmetic ops with layer normalization
- **FoldArithmeticChainUnderConvIntoBN**: Folds arithmetic chains into batch normalization
- **FoldMinMaxToClip**: Converts min+max operations to a single clip
- **FoldExpSumDivIntoSoftmax**: Folds operations into softmax

Sources: [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:34-35](), [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:74-77]()

### 6. Quantization Optimizations

Specialized optimizations for quantized networks:

- **OptimizeQuantization**: General quantization optimizations
- **OptimizeConcatQuantization**: Optimizes concatenation with quantization
- **OptimizeQuantizeClip**: Combines quantization and clip operations
- **SinkConcatBelowQuantize**: Restructures concat and quantize operations

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:588-628](), [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:50-70]()

## Backend-Specific Optimizations

In addition to the general optimizations, backends can register their own specialized optimizations through the `transformPostLowering` method:

```mermaid
flowchart LR
    Graph["Original Graph"] --> Pipeline["General Optimization Pipeline"]
    Pipeline --> Lowering["Graph Lowering"]
    Lowering --> BackendOpt["Backend-Specific Optimizations"]
    BackendOpt --> Final["Final Graph"]
    
    subgraph "Backend-Specific"
        CPU["CPU Backend Optimizations"]
        OpenCL["OpenCL Backend Optimizations"]
        NNPI["NNPI Backend Optimizations"]
    end
    
    BackendOpt --> CPU
    BackendOpt --> OpenCL
    BackendOpt --> NNPI
```

For example, the CPU backend implements specialized convolution optimizations:

- **CPUConvDKKC8Node**: Optimized convolution with specialized filter memory layout
- **CPUMaxSplatNode**: Specialized implementation for Max operations with splat inputs

Sources: [lib/Backends/CPU/Transforms.cpp:26-154]()

## Invoking the Optimization System

The optimization system can be invoked using the `optimize` function or by directly creating and running a `FunctionPassPipeline`:

```cpp
// Using the default pipeline
glow::optimize(function, compilationContext);

// Using a custom pipeline
FunctionPassManager FPM("CustomFPM", customPipelineConfigs);
FPM.run(function, compilationContext);
```

Sources: [tests/unittests/GraphOptzTest.cpp:57-70]()

## Example Optimization: BatchNorm Folding

One of the key optimizations in Glow is folding batch normalization into preceding convolution operations to improve performance. This optimization demonstrates how graph transformations can significantly reduce computational overhead.

```mermaid
flowchart LR
    subgraph "Before Optimization"
        direction TB
        Input1["Input"] --> Conv1["Convolution"]
        Conv1 --> BN1["BatchNormalization"]
        BN1 --> Output1["Output"]
    end
    
    subgraph "After Optimization"
        direction TB
        Input2["Input"] --> OptConv["Optimized Convolution\n(with adjusted weights)"]
        OptConv --> Output2["Output"]
    end
```

The optimization works by:
1. Identifying a Conv -> BatchNorm pattern
2. Computing new weights and biases for the convolution that incorporate the batch normalization
3. Replacing both nodes with a single optimized convolution

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:389-414](), [tests/unittests/GraphOptzTest.cpp:389-414]()

## Convergence Modes and Iteration

Some optimizations are more effective when applied multiple times. Glow supports two convergence modes:

1. **OnePass**: The pass is applied once
2. **UntilFixedPoint**: The pass is repeatedly applied until no more changes are made

Passes like `SinkCode` and `OptimizeQuantization` use the `UntilFixedPoint` mode to ensure maximum optimization.

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:66-69](), [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:159]()

## Testing and Verification

Glow includes a comprehensive test suite for the optimization system in `GraphOptzTest.cpp`. Each test verifies that an optimization correctly transforms the graph without changing its semantics. This is done by:

1. Creating an unoptimized function
2. Running optimizations
3. Comparing the numerical output with the original function

Sources: [tests/unittests/GraphOptzTest.cpp:81-115](), [tests/unittests/GraphOptzTest.cpp:389-414]()

---

# Page: Graph Optimization

# Graph Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def](include/glow/Optimizer/GraphOptimizer/FunctionPasses.def)
- [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp](lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp)
- [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp](lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp)
- [tests/unittests/GraphOptzTest.cpp](tests/unittests/GraphOptzTest.cpp)

</details>



This document describes Glow's graph optimization system, which transforms the high-level neural network graph representation to improve performance and memory usage before code generation. Graph optimization operates on Glow's high-level graph representation (not the IR level) and consists of a series of transformation passes that modify the computational graph while preserving its semantics. For information about backend-specific optimizations, see [Backend-Specific Optimizations](#4.2).

## Optimization Framework

Glow's graph optimization system is built around a pass-based architecture where each optimization pass analyzes and potentially transforms the Function object representing the neural network.

```mermaid
flowchart TD
    subgraph "Function Representation"
        G["Graph/Function"]
    end

    subgraph "Optimization System"
        Pipeline["FunctionPassPipeline"]
        Passes["Optimization Passes"]
        Config["CompilationContext"]
        
        Pipeline --> Passes
        Config --> Pipeline
    end
    
    G --> Pipeline
    Passes --> G

    subgraph "Pass Types"
        DCE["Dead Code Elimination"]
        Sink["Code Sinking"]
        Fold["Constant Folding"]
        CSE["Common Subexpression Elimination"]
        FusionPasses["Operator Fusion"]
        TypeOpts["Type Optimizations"]
    end

    Passes --> DCE
    Passes --> Sink
    Passes --> Fold
    Passes --> CSE
    Passes --> FusionPasses
    Passes --> TypeOpts
```

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:58-222](), [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:21-83]()

### Pass Configuration

Each optimization pass can be configured with several parameters:

- **Convergence Mode**: Determines how many times a pass is run
  - **OnePass**: Run the pass exactly once
  - **UntilFixedPoint**: Run the pass repeatedly until no more changes are made

- **Compilation Mode Support**: Specifies which compilation modes the pass supports
  - **Infer**: Inference mode (most aggressive optimizations)
  - **Train**: Training mode (preserves training-specific operations)

- **DCE Required Mode**: Specifies whether Dead Code Elimination should be run before the pass

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:283-288]()

## Core Optimization Passes

### Dead Code Elimination (DCE)

Dead Code Elimination removes nodes that have no users and no side effects, reducing graph size and computation cost.

```mermaid
flowchart LR
    subgraph "Before DCE"
        A1["Input"] --> B1["Conv"]
        B1 --> C1["ReLU"]
        B1 --> D1["Unused Node"]
        C1 --> E1["Output"]
    end
    
    subgraph "After DCE"
        A2["Input"] --> B2["Conv"]
        B2 --> C2["ReLU"]
        C2 --> E2["Output"]
    end
```

DCE runs by:
1. Iterating through all nodes in the Function
2. Removing nodes with no users and no side effects
3. Repeating until no more nodes can be removed
4. Optionally removing unused Constants

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:197-246]()

### Constant Folding

Constant Folding evaluates subgraphs consisting of only constants at compile time, replacing them with a single constant containing the pre-computed result.

```mermaid
flowchart LR
    subgraph "Before Constant Folding"
        A1["Constant A"] --> C1["Add"]
        B1["Constant B"] --> C1
        C1 --> D1["Next Operation"]
    end
    
    subgraph "After Constant Folding"
        A2["Pre-computed\nConstant"] --> D2["Next Operation"]
    end
```

Sources: [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:53]()

### Common Subexpression Elimination (CSE)

CSE identifies and merges operations that perform the same computation on the same inputs, reducing redundant work.

```mermaid
flowchart LR
    subgraph "Before CSE"
        I1["Input"] --> A1["Add"]
        I1 --> B1["Add"]
        A1 --> C1["Next Op 1"]
        B1 --> D1["Next Op 2"]
    end
    
    subgraph "After CSE"
        I2["Input"] --> A2["Add"]
        A2 --> C2["Next Op 1"]
        A2 --> D2["Next Op 2"]
    end
```

CSE ensures predicates are respected and won't merge nodes with different predicates.

Sources: [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:41](), [tests/unittests/GraphOptzTest.cpp:836-869]()

### Code Sinking and Hoisting

Code Sinking/Hoisting alters the position of operations in the graph for better optimization opportunities.

- **Sink Code**: Moves operations down the graph close to their uses
- **Hoist Code**: Moves operations up in the graph close to their inputs

Examples of sinking operations:
- Sinking Transpose below BatchNormalization
- Sinking Reshape below Quantization
- Sinking Conversion operations below Concat

```mermaid
flowchart TD
    subgraph "Before Sinking"
        A1["Input"] --> T1["Transpose"]
        T1 --> B1["BatchNorm"]
        B1 --> O1["Output"]
    end
    
    subgraph "After Sinking"
        A2["Input"] --> B2["BatchNorm"]
        B2 --> T2["Transpose"]
        T2 --> O2["Output"]
    end
```

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:653-1251](), [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:501-587]()

## Operator-Specific Optimizations

### Operator Fusion

Glow implements several operator fusion optimizations to reduce computation overhead:

#### BatchNormalization Fusion

Fuses BatchNormalization with preceding Convolution nodes into a single Convolution with adjusted weights and bias.

```mermaid
flowchart LR
    subgraph "Before Fusion"
        I1["Input"] --> C1["Conv"]
        C1 --> B1["BatchNorm"]
        B1 --> O1["Output"]
    end
    
    subgraph "After Fusion"
        I2["Input"] --> C2["Conv (adjusted weights)"]
        C2 --> O2["Output"]
    end
```

Sources: [tests/unittests/GraphOptzTest.cpp:389-414](), [tests/unittests/GraphOptzTest.cpp:486-531]()

#### Arithmetic Chain Optimization

Merges chains of arithmetic operations into a single operation or into preceding operations like BatchNorm.

```mermaid
flowchart LR
    subgraph "Before Optimization"
        I1["Input"] --> B1["BatchNorm"]
        B1 --> S1["Sub"]
        S1 --> M1["Mul"]
        M1 --> A1["Add"]
        A1 --> O1["Output"]
    end
    
    subgraph "After Optimization"
        I2["Input"] --> B2["BatchNorm (adjusted params)"]
        B2 --> O2["Output"]
    end
```

Sources: [tests/unittests/GraphOptzTest.cpp:672-751](), [tests/unittests/GraphOptzTest.cpp:755-832]()

### Transpose and Reshape Optimizations

Glow includes specialized optimizations for Transpose and Reshape operations:

- **Eliminate Identity Transposes**: Removes Transpose operations that don't change the data layout
- **Merge Consecutive Transposes**: Combines multiple sequential Transpose operations into one
- **Optimize Transpose into Reshape**: Converts Transpose to Reshape when appropriate
- **Sink/Hoist Transposes**: Moves Transpose operations through the graph to enable further optimizations
- **Constant Transpose Folding**: Pre-computes Transpose of constant tensors

```mermaid
flowchart LR
    subgraph "Transpose Optimization Examples"
        direction TB
        
        subgraph "Identity Removal"
            T1["Transpose [0,1,2,3]"] --> X1["(Removed)"]
        end
        
        subgraph "Consecutive Merging"
            T2A["Transpose [0,3,1,2]"] --> T2B["Transpose [0,2,1,3]"]
            T2B --> X2["Transpose [0,3,2,1]"]
        end
        
        subgraph "Constant Folding"
            C3["Constant"] --> T3["Transpose"]
            T3 --> X3["Pre-transposed\nConstant"]
        end
    end
```

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:938-972](), [tests/unittests/GraphOptzTest.cpp:950-1027]()

### Quantization Optimizations

Optimizations specific to quantized networks:

- **Sink Quantize/Dequantize**: Moves quantization operations down the graph to enable fusion
- **Sink Concat Below Quantize**: Reorganizes Concat and Quantize operations for better efficiency
- **Optimize Conversions**: Removes redundant type conversion operations

```mermaid
flowchart LR
    subgraph "Before Optimization"
        I1["Input"] --> Q1["Quantize"]
        Q1 --> C1["Concat"]
        C1 --> O1["Output"]
    end
    
    subgraph "After Optimization"
        I2["Input"] --> C2["Concat"]
        C2 --> Q2["Quantize"]
        Q2 --> O2["Output"]
    end
```

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:593-626](), [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:501-587]()

## Default Optimization Pipeline

Glow's default optimization pipeline is defined in `createDefaultGraphOptimizationPassPipeline()` and applies passes in a carefully ordered sequence to maximize effectiveness.

```mermaid
flowchart TD
    Start["Input Graph"] --> EliminateNoop["Eliminate No-ops"]
    EliminateNoop --> SinkCode["Sink Code (Repeat)"]
    SinkCode --> OptTranspose["Optimize Transposes"]
    OptTranspose --> OptArith["Optimize Arithmetic"]
    OptArith --> FoldLayerNorm["Fold LayerNorm"]
    FoldLayerNorm --> OptReshape["Optimize Reshapes"]
    OptReshape --> TransposeConstants["Transpose Constants"]
    TransposeConstants --> CSE["Common Subexpression Elimination"]
    CSE --> MergePad["Merge Pad into Convolution"]
    MergePad --> OptSmallConv["Optimize Small Convolutions"]
    OptSmallConv --> MergeMatMul["Merge MatMul Operations"]
    MergeMatMul --> MergeBatchedAdd["Merge Batched Adds"]
    MergeBatchedAdd --> OptReduceMean["Optimize ReduceMean"]
    OptReduceMean --> OptResize["Optimize Resize"]
    OptResize --> OptInsert["Optimize Insert"]
    OptInsert --> ConvertBatchMatMul["Convert Broadcasted BatchMatMul"]
    ConvertBatchMatMul --> EliminateNoop2["Eliminate No-ops"]
    EliminateNoop2 --> CSE2["Common Subexpression Elimination"]
    CSE2 --> OptArith2["Optimize Arithmetic"]
    OptArith2 --> OptSplat["Optimize Splat"]
    OptSplat --> OptConcat["Optimize Concat"]
    OptConcat --> EliminateConcatSlice["Eliminate Concat-Slice"]
    EliminateConcatSlice --> MergeTranspose["Merge Transpose into MatMul/FC"]
    MergeTranspose --> OptConversions["Optimize Conversions"]
    OptConversions --> OptClips["Optimize Clips"]
    OptClips --> OptQuantization["Optimize Quantization (Repeat)"]
    OptQuantization --> OptConcatQuant["Optimize Concat Quantization"]
    OptConcatQuant --> OptReshape2["Optimize Reshapes"]
    OptReshape2 --> ConstantFold["Constant Folding"]
    ConstantFold --> GatherToSlice["Optimize Gather to Slice"]
    GatherToSlice --> OptQuantizeClip["Optimize Quantize+Clip"]
    OptQuantizeClip --> RemoveIdentity["Remove Identity Ops"]
    RemoveIdentity --> FoldDilatedConv["Fold Dilated Convolution"]
    FoldDilatedConv --> OptReshape3["Optimize Reshapes"]
    OptReshape3 --> SinkCode2["Sink Code (Repeat)"]
    SinkCode2 --> FoldBNArith["Fold BN with Arithmetic"]
    FoldBNArith --> OptBatchNorm["Optimize BatchNorm"]
    OptBatchNorm --> EliminateSliceConcat["Eliminate Slice-Concat"]
    EliminateSliceConcat --> CSE3["Common Subexpression Elimination"]
    CSE3 --> HoistCode["Hoist Code (Repeat)"]
    HoistCode --> SinkReshapes["Sink Reshapes (Repeat)"]
    SinkReshapes --> OptReshape4["Optimize Reshapes"]
    OptReshape4 --> DCE["Dead Code Elimination"]
    DCE --> End["Optimized Graph"]
```

The pipeline applies over 50 distinct optimizations in a carefully designed sequence to maximize effectiveness.

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:58-222]()

### Special-Purpose Pipelines

In addition to the default pipeline, Glow offers specialized pipelines:

- **FP16 Pipeline**: Optimizations specific for FP16 precision
- **Folding Pipeline**: Focused on operator fusion and folding operations

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:224-245](), [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:247-281]()

## Optimization Process

The graph optimization workflow follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant CompilationContext as "CompilationContext"
    participant Optimizer as "Optimizer"
    participant FunctionPassPipeline as "FunctionPassPipeline"
    participant Pass as "Optimization Pass"
    participant Function as "Function"
    
    User->>Optimizer: optimize(Function, CompilationContext)
    Optimizer->>FunctionPassPipeline: Create pipeline
    
    loop For each pass in pipeline
        FunctionPassPipeline->>Pass: run(Function, CompilationContext)
        
        Pass->>Function: Analyze graph
        Pass->>Function: Transform if applicable
        
        opt If ConvergenceMode is UntilFixedPoint
            loop Until no more changes
                Pass->>Function: Rerun pass
            end
        end
        
        Pass-->>FunctionPassPipeline: Return if changed
    end
    
    Optimizer-->>User: Return optimized Function
```

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:17-40]()

## Writing Custom Optimization Passes

Custom optimization passes can be created by:

1. Adding a new entry to the `FunctionPasses.def` file
2. Implementing the pass logic in a class that inherits from the pass base class
3. Registering the pass with the PassManager system

A typical optimization pass implementation looks like:

1. Iterate over nodes in the function
2. Identify patterns that can be optimized
3. Replace or transform the nodes
4. Return true if the function was modified, false otherwise

Sources: [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:21-83](), [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:893-947]()

## Performance Considerations

- Optimization passes may conflict with each other, so the order in the pipeline matters
- Some passes are run repeatedly until convergence (fixed point) for maximum effect
- Certain optimizations are only enabled in inference mode, not training mode
- The pipeline is designed to minimize memory consumption and runtime

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:58-222]()

---

# Page: Backend-Specific Optimizations

# Backend-Specific Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Backends/CPU/Transforms.cpp](lib/Backends/CPU/Transforms.cpp)

</details>



## Purpose and Scope

This document describes the backend-specific optimization mechanisms in Glow, which are hardware-targeted transformations that improve neural network execution performance. These optimizations are applied after general graph optimizations (covered in [Graph Optimization](#4.1)) but before final code generation for a particular hardware target. Unlike general optimizations that work across all hardware, backend-specific optimizations leverage detailed knowledge of target hardware to implement specialized transformations.

## Optimization Pipeline

Backend-specific optimizations are a critical phase in Glow's compilation flow:

```mermaid
flowchart TD
    Models["External Models\nONNX/PyTorch/Caffe2"] --> Importers
    
    subgraph "General Optimization Phase"
        Importers["Model Importers"] --> HLGraph["High-Level Graph"]
        HLGraph --> GenericOpt["Generic Graph Optimizations"]
        GenericOpt --> LoweredIR["Lowered IR"]
    end
    
    subgraph "Backend-Specific Phase"
        LoweredIR --> BackendOpt["Backend-Specific Optimizations\n(transformPostLowering)"]
        BackendOpt --> BackendIR["Backend-Optimized IR"]
        BackendIR --> CodeGen["Backend Code Generation"]
        CodeGen --> CompiledFunc["Compiled Function"]
    end
    
    CompiledFunc --> Execution["Model Execution"]
```

**Diagram: Backend-Specific Optimizations in the Compilation Pipeline**

Sources: [lib/Backends/CPU/Transforms.cpp:128-154]()

## Implementation Architecture

Each backend in Glow implements its own set of optimizations through the `transformPostLowering` method, which is part of the backend interface:

```mermaid
classDiagram
    class Backend {
        <<interface>>
        +transformPostLowering(Function*, CompilationContext&) Expected<bool>
        +isOpSupported(Node&, Type*) bool
        +compile(Function*, BackendOptions&) Expected~CompiledFunction~
    }
    
    class CPUBackend {
        +transformPostLowering(Function*, CompilationContext&) Expected<bool>
        -optimizeCPUConv(ConvolutionNode*, Function*) Node*
        -optimizeCPUMaxSplat(MaxNode*, Function*) Node*
    }
    
    class OpenCLBackend {
        +transformPostLowering(Function*, CompilationContext&) Expected<bool>
    }
    
    class NNPIBackend {
        +transformPostLowering(Function*, CompilationContext&) Expected<bool>
    }
    
    Backend <|-- CPUBackend
    Backend <|-- OpenCLBackend
    Backend <|-- NNPIBackend
```

**Diagram: Backend Class Hierarchy with Optimization Methods**

Sources: [lib/Backends/CPU/Transforms.cpp:128-154]()

The `transformPostLowering` method:
1. Takes a `Function` pointer and `CompilationContext` as input
2. Iterates through nodes in the Function
3. Applies backend-specific transformations to applicable nodes
4. Returns a boolean indicating whether any changes were made

## CPU Backend Optimizations

The CPU backend provides clear examples of backend-specific optimizations. Here we examine two key optimizations:

### Convolution Layout Transformation

The CPU backend optimizes convolutions by transforming the memory layout of filter weights:

```mermaid
flowchart TD
    subgraph "Standard Convolution"
        StdFilter["Filter Weights\n[D, K, K, C]"]
        StdConv["ConvolutionNode"]
        StdFilter --> StdConv
    end
    
    subgraph "CPU-Optimized Convolution"
        OptFilter["Transformed Filter\n[D/8, K, K, C, 8]"]
        CPUConv["CPUConvDKKC8Node"]
        OptFilter --> CPUConv
    end
    
    StdConv --> transformFilter["Transform Filter Layout"] --> CPUConv
    
    subgraph "Memory Layout Transformation"
        direction LR
        Original["[D, K, K, C]\nDepth not consecutive"] --> Transformed["[D/8, K, K, C, 8]\nDepth consecutive in memory"]
    end
```

**Diagram: Convolution Layout Optimization**

Sources: [lib/Backends/CPU/Transforms.cpp:34-91]()

The standard convolution uses filter weights in [D, K, K, C] format where:
- D: output depth (number of output channels)
- K: kernel size (height and width dimensions)
- C: input channels

The CPU-optimized version transforms this to [D/8, K, K, C, 8], where:
- The depth dimension is divided into groups of 8
- This layout makes memory access patterns more cache-friendly
- It enables better SIMD (Single Instruction, Multiple Data) utilization

Implementation constraints:
- The depth divided by group size must be divisible by 64
- Currently only supports Float data type
- Doesn't support dilated convolutions
- Doesn't support fused activations

### Max-Splat Fusion

Another CPU-specific optimization merges Max and Splat nodes into a single CPUMaxSplat node:

```mermaid
flowchart TD
    subgraph "Before Optimization"
        Input["Input Tensor"] --> MaxNode
        SplatNode["SplatNode\n(Constant Value)"] --> MaxNode
        MaxNode --> Result["Max(Input, Splat)"]
    end
    
    subgraph "After Optimization"
        InputOpt["Input Tensor"] --> CPUMaxSplat["CPUMaxSplatNode\n(Input, Splat Value)"]
        CPUMaxSplat --> ResultOpt["Optimized Result"]
    end
    
    subgraph "With Quantization"
        InputQuant["Quantized Input"] --> RescaleNode["RescaleNode"]
        RescaleNode --> MaxNodeQuant["MaxNode"]
        SplatQuant["SplatNode\n(Quantized)"] --> MaxNodeQuant
        
        InputQuantOpt["Quantized Input"] --> RescaleNodeOpt["RescaleNode"]
        RescaleNodeOpt --> CPUMaxSplatQuant["CPUMaxSplatNode\n(Rescaled Input, Splat Value)"]
    end
    
    Result --> ResultOpt
    MaxNodeQuant --> CPUMaxSplatQuant
```

**Diagram: Max-Splat Node Fusion**

Sources: [lib/Backends/CPU/Transforms.cpp:97-126]()

This optimization:
- Reduces memory access by eliminating intermediate results
- Improves performance by fusing two operations
- For quantized networks, handles rescale operations that have been merged with the Max node

The implementation in `optimizeCPUMaxSplat` function:
1. Identifies Max nodes with a Splat node as one of the inputs
2. For quantized networks, extracts any rescale operations needed
3. Creates a new CPUMaxSplatNode that takes the non-Splat input and the Splat value

## Implementation Process

The general process for backend-specific optimizations follows these steps:

```mermaid
flowchart TD
    Start["Start transformPostLowering"] --> Iterate["Iterate through nodes in Function"]
    Iterate --> CheckNode["Check if node can be optimized"]
    CheckNode --> Optimizable{"Is node\noptimizable?"}
    Optimizable -->|"Yes"| Transform["Create optimized node"]
    Transform --> Replace["Replace uses of original node"]
    Replace --> Continue["Continue iteration"]
    Optimizable -->|"No"| Continue
    Continue --> More{"More nodes?"}
    More -->|"Yes"| Iterate
    More -->|"No"| End["Return whether changes were made"]
```

**Diagram: Backend-Specific Optimization Process**

Sources: [lib/Backends/CPU/Transforms.cpp:128-154]()

For example, in the CPU backend:
- `transformPostLowering` iterates through all nodes in the function
- For `ConvolutionNode`s, it calls `optimizeCPUConv`
- For `MaxNode`s, it calls `optimizeCPUMaxSplat`
- If either returns a new node, it replaces the original node's uses with the new node

## Other Backend Optimizations

While the CPU backend examples are well-documented, other backends implement their own optimizations:

| Backend | Typical Optimizations |
|---------|------------------------|
| OpenCL  | GPU-specific kernel implementations, memory layout optimizations for efficient GPU execution |
| NNPI    | Optimizations specific to Intel's Neural Network Processor for Inference hardware |
| Interpreter | Simpler optimizations focused on interpretive execution efficiency |

These backend-specific optimizations complement the general graph optimizations by:
1. Exploiting hardware-specific features unavailable to general optimizations
2. Transforming operations into forms that better utilize the target hardware
3. Optimizing memory layouts for specific hardware memory hierarchies

## Best Practices for Backend-Specific Optimizations

When implementing backend-specific optimizations:

1. Each optimization should preserve the functional equivalence of the network
2. Include proper fallback mechanisms for cases where optimizations cannot be applied
3. Verify performance improvements empirically on target hardware
4. Document constraints and limitations of each optimization
5. Consider the tradeoff between optimization complexity and performance gain

Sources: [lib/Backends/CPU/Transforms.cpp]()

---

# Page: Backend System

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

# Page: CPU Backend

# CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/LLVMIRCodeGen/BundleSaver.h](include/glow/LLVMIRCodeGen/BundleSaver.h)
- [include/glow/LLVMIRCodeGen/CommandLine.h](include/glow/LLVMIRCodeGen/CommandLine.h)
- [include/glow/LLVMIRCodeGen/LLVMBackend.h](include/glow/LLVMIRCodeGen/LLVMBackend.h)
- [include/glow/LLVMIRCodeGen/LLVMIRGen.h](include/glow/LLVMIRCodeGen/LLVMIRGen.h)
- [lib/Backends/CPU/Transforms.cpp](lib/Backends/CPU/Transforms.cpp)
- [lib/LLVMIRCodeGen/BundleSaver.cpp](lib/LLVMIRCodeGen/BundleSaver.cpp)
- [lib/LLVMIRCodeGen/CommandLine.cpp](lib/LLVMIRCodeGen/CommandLine.cpp)
- [lib/LLVMIRCodeGen/LLVMBackend.cpp](lib/LLVMIRCodeGen/LLVMBackend.cpp)
- [lib/LLVMIRCodeGen/LLVMIRGen.cpp](lib/LLVMIRCodeGen/LLVMIRGen.cpp)
- [lib/LLVMIRCodeGen/libjit/libjit.cpp](lib/LLVMIRCodeGen/libjit/libjit.cpp)
- [tests/unittests/BundleSaverTest.cpp](tests/unittests/BundleSaverTest.cpp)

</details>



The CPU Backend in Glow provides a target-specific implementation for executing neural networks on CPU hardware. This backend translates the Glow IR into optimized native code using LLVM as the code generation infrastructure. It allows for efficient execution of neural networks on a wide variety of CPU architectures with different instruction sets and capabilities.

For information about other backends such as the OpenCL Backend or NNPI Backend, see the corresponding pages ([OpenCL Backend](#5.2) and [NNPI Backend](#5.3)).

## Overview and Architecture

The CPU Backend is built on the LLVM compiler infrastructure and generates machine code specifically optimized for the target CPU architecture. It inherits from the `LLVMBackend` class which provides common functionality for all LLVM-based backends in Glow.

```mermaid
flowchart TD
    subgraph "Glow IR Layer"
        IR["IR Function"]
    end

    subgraph "CPU Backend"
        LLVMIRG["LLVMIRGen"]
        LLVMOpt["LLVM Optimizations"]
        CPUOpt["CPU-Specific Optimizations"]
        CodeGen["Machine Code Generation"]
    end

    subgraph "Execution Layer"
        JIT["JIT Execution"]
        Bundle["Bundle Generation"]
    end

    IR --> LLVMIRG
    LLVMIRG --> LLVMOpt
    LLVMOpt --> CPUOpt
    CPUOpt --> CodeGen
    CodeGen --> JIT
    CodeGen --> Bundle
```

Sources: [lib/LLVMIRCodeGen/LLVMBackend.cpp:151-167](), [lib/LLVMIRCodeGen/LLVMIRGen.cpp:321-405]()

## Code Generation Pipeline

The CPU Backend follows a multi-stage compilation pipeline to transform Glow IR into executable machine code:

```mermaid
sequenceDiagram
    participant IR as "IR Function"
    participant LLVMIR as "LLVM IR Generator"
    participant OPT as "LLVM Optimizer"
    participant CPUOPT as "CPU Optimizer"
    participant MC as "Machine Code Generator"
    participant EXE as "Executable (JIT/Bundle)"
    
    IR->>LLVMIR: Convert to LLVM IR
    LLVMIR->>OPT: Optimize LLVM IR
    OPT->>CPUOPT: Apply CPU-specific optimizations
    CPUOPT->>MC: Generate machine code
    MC->>EXE: Create executable
```

Sources: [lib/LLVMIRCodeGen/LLVMIRGen.cpp:321-405](), [lib/LLVMIRCodeGen/LLVMBackend.cpp:151-167]()

### IR to LLVM IR Translation

The `LLVMIRGen` class is responsible for translating Glow IR into LLVM IR. Key steps in this process include:

1. Setting up the LLVM module structure
2. Loading the standard libjit library (containing optimized implementations of tensor operations)
3. Creating LLVM IR for each instruction in the Glow IR
4. Applying optimizations to the generated LLVM IR

The `LLVMIRGen` class handles memory allocation information, value addressing, and emitting LLVM IR for various node types.

Sources: [lib/LLVMIRCodeGen/LLVMIRGen.cpp:71-95](), [lib/LLVMIRCodeGen/LLVMIRGen.cpp:321-343]()

### Memory Management in the Generated Code

The CPU Backend organizes memory into three main areas:

```mermaid
classDiagram
    class MemoryLayout {
        +constantWeightVarsMemSize
        +mutableWeightVarsMemSize
        +activationsMemSize
    }
    
    class MemoryAreas {
        +baseConstantWeightVarsAddr
        +baseMutableWeightVarsAddr
        +baseActivationsAddr
    }
    
    MemoryLayout --> MemoryAreas
```

- **Constant Weight Variables**: Read-only weights that don't change during execution
- **Mutable Weight Variables**: Input/output tensors and weights that may change
- **Activations**: Temporary memory used during computation

These memory areas are passed as parameters to the generated function, and all tensor addressing in the generated code is done relative to these base addresses.

Sources: [lib/LLVMIRCodeGen/LLVMIRGen.cpp:195-207](), [include/glow/LLVMIRCodeGen/LLVMIRGen.h:52-60]()

## Bundle Generation

The CPU Backend can generate standalone bundles for deploying models on various platforms. The `BundleSaver` class handles the process of creating these bundles.

```mermaid
flowchart TD
    IRF["IR Functions"]
    LLVMIR["LLVM IR"]
    OBJ["Object Code"]
    WEIGHTS["Weights File"]
    HEADER["Header File"]
    BUNDLE["Deployable Bundle"]

    IRF --> LLVMIR
    LLVMIR --> OBJ
    OBJ --> BUNDLE
    WEIGHTS --> BUNDLE
    HEADER --> BUNDLE
```

A bundle typically consists of:

1. An object file containing compiled code
2. A weights file containing model weights
3. A header file with APIs for invoking the model
4. (Optional) Additional object files for specialized functionality

The bundle can be generated with either a static or dynamic API, configurable through command-line options.

Sources: [lib/LLVMIRCodeGen/BundleSaver.cpp:172-233](), [lib/LLVMIRCodeGen/BundleSaver.cpp:524-634]()

### Bundle API Types

The CPU Backend supports two types of bundle APIs:

| API Type | Description | Use Case |
|----------|-------------|----------|
| Static   | Default API with weights available at compile-time, suitable for bare-metal deployment | Embedded systems, microcontrollers, low-end devices |
| Dynamic  | Weights loaded at runtime, supports dynamic memory allocation | Systems with operating systems, flexible deployment |

The API type can be configured using the `--bundle-api` command-line option.

Sources: [lib/LLVMIRCodeGen/CommandLine.cpp:107-115](), [include/glow/LLVMIRCodeGen/LLVMBackend.h:91-100]()

## CPU-Specific Optimizations

The CPU Backend implements several optimizations targeted specifically at improving performance on CPU hardware:

```mermaid
flowchart LR
    IR["IR Graph"] --> TRANS["CPU Transformations"]
    TRANS --> OPT["Optimized IR Graph"]
    
    subgraph "CPU Optimizations"
        Opt1["Optimized Convolution"]
        Opt2["CPUMaxSplat Fusion"]
    end
    
    TRANS --> Opt1
    TRANS --> Opt2
```

### Optimized Convolution

The CPU Backend can transform standard convolution operations into specialized CPU-optimized implementations that use memory layouts optimized for CPU execution. For example, it can rearrange filter weights from the standard `[D, K, K, C]` format to `[D/8, K, K, C, 8]` to improve cache locality and enable efficient SIMD operations.

Sources: [lib/Backends/CPU/Transforms.cpp:34-91]()

### Operator Fusion

The backend can fuse certain operations, such as Max and Splat nodes into a single `CPUMaxSplat` operation, reducing memory accesses and improving performance.

Sources: [lib/Backends/CPU/Transforms.cpp:97-126](), [lib/Backends/CPU/Transforms.cpp:128-154]()

## Configuration and Customization

The CPU Backend provides extensive configuration options through command-line flags:

| Option | Description |
|--------|-------------|
| `--target` | LLVM target triple (e.g., `x86_64-apple-darwin`) |
| `--march` | Target architecture (e.g., `x86-64`) |
| `--mcpu` | Target CPU (e.g., `skylake`) |
| `--mabi` | Machine ABI to use |
| `--code-model` | Code model (small, medium, large) |
| `--relocation-model` | Relocation model (static, PIC) |
| `--target-feature` | CPU-specific features |
| `--float-abi` | Float ABI type (default, soft, hard) |

Additionally, the backend supports using an external LLVM compiler and optimizer for more control over the compilation process.

Sources: [lib/LLVMIRCodeGen/CommandLine.cpp:24-114](), [include/glow/LLVMIRCodeGen/LLVMBackend.h:37-120]()

## Operation Support

The CPU Backend supports a wide range of operations, including basic arithmetic, convolutions, pooling, and various activation functions. The implementation of these operations is provided by the libjit library, which contains optimized C++ implementations.

Support for specific node types can be determined by examining the `isOpSupported` method in the LLVM Backend.

```mermaid
classDiagram
    class LLVMBackend {
        +isOpSupported(NodeInfo NI): bool
        +compileIR(IRFunction IR): CompiledFunction
        +save(Function F, outputDir, bundleName, mainEntryName): void
    }
    
    class CPUBackend {
        +transformPostLowering(Function F): bool
        +createIRGen(IRFunction IR, AllocationsInfo): LLVMIRGen
    }
    
    LLVMBackend <|-- CPUBackend
```

Sources: [lib/LLVMIRCodeGen/LLVMBackend.cpp:52-416](), [lib/Backends/CPU/Transforms.cpp:128-154]()

## Implementation Details

### LibJIT

The `libjit` library provides C++ implementations of tensor operations that are used by the CPU Backend. These implementations are compiled into LLVM bitcode and linked with the generated code. The library includes functions for element-wise operations, reductions, convolutions, and other common neural network operations.

Sources: [lib/LLVMIRCodeGen/libjit/libjit.cpp:33-119]()

### Code Generation

The CPU Backend generates an entry point function with the following signature:

```c
int main(uint8_t *constantWeightVars,
         uint8_t *mutableWeightVars,
         uint8_t *activations,
         dim_t *offsets);
```

This function takes pointers to the three memory areas and an array of offsets for locating tensors within these areas. The generated code uses these pointers and offsets to access tensors during execution.

Sources: [lib/LLVMIRCodeGen/LLVMIRGen.cpp:326-333]()

## Performance Considerations

The CPU Backend includes several features to maximize performance:

1. **Target-specific optimization**: Code generation is tailored to the specific CPU architecture and features
2. **Memory layout optimization**: Memory is organized to maximize cache efficiency
3. **Operation fusion**: Common patterns are fused into specialized operations
4. **LLVM optimization passes**: The backend leverages LLVM's robust optimization infrastructure

For optimal performance, users should specify the target CPU and features accurately using the appropriate command-line options.

Sources: [lib/LLVMIRCodeGen/LLVMBackend.cpp:52-416](), [lib/Backends/CPU/Transforms.cpp:34-91]()

## Debugging Support

The CPU Backend supports generating debug information for use with standard debugging tools. This can be enabled with the `--g` command-line option. When enabled, the backend will include information about the original Glow IR in the generated LLVM IR, making it possible to debug the generated code more effectively.

Sources: [lib/LLVMIRCodeGen/LLVMIRGen.cpp:59-61]()

## Limitations

While the CPU Backend is highly versatile, it has some limitations:

1. Not all operations are supported in all precision/data types
2. Some specialized operations may only be optimized for specific CPU architectures
3. The performance of some operations (like convolutions) may depend on the availability of specific CPU features (like AVX instructions)

Users should refer to the `isOpSupported` method to determine which operations are supported for specific data types.

Sources: [lib/LLVMIRCodeGen/LLVMBackend.cpp:52-416]()

---

# Page: OpenCL Backend

# OpenCL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/ExecutionEngine/ExecutionEngine.h](include/glow/ExecutionEngine/ExecutionEngine.h)
- [lib/Backends/CPU/CPUBackend.cpp](lib/Backends/CPU/CPUBackend.cpp)
- [lib/Backends/CPU/CPUBackend.h](lib/Backends/CPU/CPUBackend.h)
- [lib/Backends/OpenCL/OpenCL.cpp](lib/Backends/OpenCL/OpenCL.cpp)
- [lib/Backends/OpenCL/OpenCL.h](lib/Backends/OpenCL/OpenCL.h)
- [lib/Backends/OpenCL/kernels.cl](lib/Backends/OpenCL/kernels.cl)
- [lib/ExecutionEngine/ExecutionEngine.cpp](lib/ExecutionEngine/ExecutionEngine.cpp)
- [tests/unittests/BackendCorrectnessTest.cpp](tests/unittests/BackendCorrectnessTest.cpp)
- [tests/unittests/BackendTest.cpp](tests/unittests/BackendTest.cpp)
- [tests/unittests/BackendTestUtils.cpp](tests/unittests/BackendTestUtils.cpp)
- [tests/unittests/BackendTestUtils.h](tests/unittests/BackendTestUtils.h)
- [tests/unittests/GraphTest.cpp](tests/unittests/GraphTest.cpp)

</details>



This document describes the OpenCL backend in the Glow compiler framework, which enables execution of neural networks on GPUs and other compute devices that support the OpenCL standard. For other backends like the CPU backend, see [CPU Backend](#5.1).

## Overview

The OpenCL backend translates Glow's IR (Intermediate Representation) into OpenCL kernels that run on compatible GPU devices. It manages device selection, memory allocation, kernel compilation, and execution coordination. The backend provides optimization techniques specific to GPU execution patterns, including specialized convolution implementations and vectorized operations.

```mermaid
flowchart TB
    subgraph "Glow Framework"
        IR["IR Function"]
        OCLBackend["OCLBackend"]
        OCLFunction["OpenCLFunction"]
        DevManager["OpenCLDeviceManager"]
    end
    
    subgraph "OpenCL Runtime"
        CLKernels["OpenCL Kernels"]
        CLProg["OpenCL Programs"]
        CLMem["Device Memory"]
        CLQueue["Command Queue"]
    end
    
    IR --> OCLBackend
    OCLBackend -- "compileIR()" --> OCLFunction
    OCLBackend -- "creates" --> DevManager
    DevManager -- "manages" --> CLMem
    DevManager -- "manages" --> CLQueue
    OCLFunction -- "creates" --> CLKernels
    OCLFunction -- "runs via" --> CLQueue
    CLKernels -- "from" --> CLProg
```

Sources: [lib/Backends/OpenCL/OpenCL.h:214-296](), [lib/Backends/OpenCL/OpenCL.h:80-211]()

## Architecture Components

The OpenCL backend consists of three main components that work together to execute neural networks:

1. **OCLBackend**: Entry point for the compiler to interface with OpenCL devices
2. **OpenCLFunction**: Represents a compiled function that can be executed on OpenCL devices
3. **OpenCLDeviceBindings**: Contains device-specific information needed for execution

### Class Relationships

```mermaid
classDiagram
    class Backend {
        <<interface>>
        +compile()
        +isOpSupported()
        +createDeviceManager()
    }
    
    class BackendUsingGlowIR {
        <<abstract>>
        +compileIR()
    }
    
    class OCLBackend {
        +getBackendName(): string
        +compile(): CompiledFunction
        +compileIR(): CompiledFunction
        +isOpSupported(): bool
        +createDeviceManager(): DeviceManager
    }
    
    class CompiledFunction {
        <<interface>>
        +execute()
    }
    
    class OpenCLFunction {
        -programsCache: map
        -F_: IRFunction
        +execute(): Error
        +createKernel()
        +createProgram()
        +enqueueKernel()
        +executeNCHWConvolution()
    }
    
    class OpenCLDeviceBindings {
        +deviceBuffer: cl_mem
        +commandQueue: cl_command_queue
        +deviceId: cl_device_id
        +context: cl_context
        +program: cl_program
        +kernelLaunches: vector
    }
    
    Backend <|-- BackendUsingGlowIR
    BackendUsingGlowIR <|-- OCLBackend
    CompiledFunction <|-- OpenCLFunction
    OCLBackend ..> OpenCLFunction: creates
    OpenCLFunction --> OpenCLDeviceBindings: uses
```

Sources: [lib/Backends/OpenCL/OpenCL.h:80-211](), [lib/Backends/OpenCL/OpenCL.h:214-296](), [lib/Backends/OpenCL/OpenCL.h:297-330]()

## Compilation Process

The OpenCL backend compiles a Glow IR function into an OpenCL implementation through several steps:

1. The `compile()` method in OCLBackend creates an OpenCLFunction
2. OpenCLFunction builds a collection of OpenCL kernel programs
3. Programs are cached (both in memory and optionally on disk)
4. During execution, kernels are extracted from programs and scheduled on the device

### Program Caching

The OpenCL backend implements a sophisticated program caching system to improve performance by avoiding recompilation of kernels:

1. **In-memory cache**: Programs are stored in a hash map keyed by source code, compiler options, device, and context
2. **Disk cache**: Programs can be saved to disk as binary files and loaded later

```mermaid
flowchart TB
    Start["createProgram()"] --> CacheCheck{In Memory?}
    CacheCheck -- Yes --> ReturnFromCache["Return cached program"]
    CacheCheck -- No --> DiskCheck{Disk Cache?}
    DiskCheck -- Yes --> LoadFromDisk["loadProgramFromDiskCache()"]
    DiskCheck -- No --> Compile["Compile from source"]
    LoadFromDisk -- Success --> ReturnLoaded["Return loaded program"]
    LoadFromDisk -- Failure --> Compile
    Compile --> SaveCheck{Disk Cache Enabled?}
    SaveCheck -- Yes --> SaveToDisk["saveProgramToDiskCache()"]
    SaveCheck -- No --> ReturnCompiled["Return compiled program"]
    SaveToDisk --> ReturnCompiled
    ReturnLoaded --> End
    ReturnFromCache --> End
    ReturnCompiled --> End
```

Sources: [lib/Backends/OpenCL/OpenCL.cpp:290-359](), [lib/Backends/OpenCL/OpenCL.cpp:211-288](), [lib/Backends/OpenCL/OpenCL.cpp:95-114]()

## Execution Model

The execution of a neural network model on the OpenCL backend involves these key components:

1. **Device Selection**: The backend selects an OpenCL device based on user configuration
2. **Memory Allocation**: A single large buffer is allocated on the device for all tensors
3. **Kernel Execution**: Instructions are mapped to OpenCL kernels and executed on the device
4. **Synchronization**: Results are copied back to host memory when needed

### Memory Management

All tensors are allocated within a single contiguous device buffer to minimize memory management overhead. The runtime bundle from Glow allocates offsets for different tensors within this buffer.

```mermaid
flowchart LR
    subgraph "Device Memory"
        Buffer["Single Device Buffer"]
        W1["Weights Offset 1"] --> Buffer
        W2["Weights Offset 2"] --> Buffer
        A1["Activation Offset 1"] --> Buffer
        A2["Activation Offset 2"] --> Buffer
    end
    
    subgraph "Runtime Bundle"
        Offsets["Value-to-Offset Map"]
    end
    
    IRValues["IR Values (Tensors)"] --> Offsets
    Offsets --> W1
    Offsets --> W2
    Offsets --> A1
    Offsets --> A2
```

Sources: [lib/Backends/OpenCL/OpenCL.cpp:748-949](), [lib/Backends/OpenCL/OpenCL.h:362-396]()

## Kernel Management

The OpenCL backend supports a variety of kernel types for different operations:

### Kernel Types

| Kernel Type | Description | Element Kind Support |
|-------------|-------------|----------------------|
| Element-wise | Simple operations applied to each tensor element | Float, Int8, Int32, Int64, Bool |
| Convolution | Specialized implementations for different layouts | Float, Int8 (quantized) |
| Vectorized | SIMD-style operations for improved performance | Float |
| Data-parallel | Operations that can run independently on multiple elements | Various |

### Vectorization

The backend can vectorize operations to improve performance by processing multiple elements at once. For example, element-wise operations can use vector widths of 1, 8, or 16 elements depending on the hardware capabilities.

Sources: [lib/Backends/OpenCL/OpenCL.cpp:396-476](), [lib/Backends/OpenCL/kernels.cl:190-312]()

## Optimized Convolution Implementation

The OpenCL backend includes specialized implementations for convolution operations:

1. **NCHW Convolution**: Optimized implementation for the NCHW tensor layout
2. **Quantized Convolution**: Support for quantized (int8) convolutions
3. **Fused Activations**: Can fuse ReLU activation with convolution for better performance

```mermaid
flowchart TB
    Conv["executeNCHWConvolution()"]
    Config["Setup Configuration"]
    Program["Create Program"]
    Kernel["Create Kernel"]
    Execute["Enqueue Kernel"]
    
    Conv --> Config
    Config --> Program
    Program --> Kernel
    Kernel --> Execute
    
    subgraph "Configuration"
        Params["Set kernel parameters"]
        TileSize["Configure tile size"]
        WorkGroup["Calculate workgroup dimensions"]
    end
    
    Config --> Params
    Config --> TileSize
    Config --> WorkGroup
```

Sources: [lib/Backends/OpenCL/OpenCL.cpp:526-706]()

## Configuration Options

The OpenCL backend provides several command-line options to customize its behavior:

| Option | Description | Default |
|--------|-------------|---------|
| `platform` | OpenCL platform ID to use | 0 |
| `device` | OpenCL device ID to use | -1 (auto-select) |
| `opencl-profile` | Enable profiling of OpenCL kernels | false |
| `opencl-specialize-convolution` | Aggressively specialize convolution kernels | false |
| `opencl-program-cache-dir` | Directory for caching compiled programs | "" (disabled) |

Sources: [lib/Backends/OpenCL/OpenCL.cpp:85-113]()

## Device Management

The OpenCLDeviceManager class manages OpenCL devices and coordinates execution across them:

1. Creates and initializes OpenCL contexts and command queues
2. Allocates device memory and manages data transfers
3. Creates OpenCLDeviceBindings for execution

Sources: [lib/Backends/OpenCL/OpenCL.h:297-330]()

## Supported Operations

The OpenCL backend supports a subset of Glow's operations with special handling for:

1. Most element-wise operations
2. Convolution (includes optimized implementations)
3. ReLU (not lowered, can be fused with convolution)
4. Quantized operations (with appropriate scale/offset handling)

Notably, the backend does not lower ReLU nodes, allowing them to be fused with convolution for better performance.

Sources: [lib/Backends/OpenCL/OpenCL.h:252-265](), [lib/Backends/OpenCL/OpenCL.h:272-284]()

## Performance Considerations

When using the OpenCL backend, consider these performance factors:

1. **Memory Transfers**: Minimize host-device transfers
2. **Program Caching**: Enable disk caching for faster startup after initial compilation
3. **Kernel Fusion**: Operations like convolution+ReLU can be fused
4. **Device Selection**: Choose the appropriate platform and device for your workload
5. **Workgroup Sizes**: The backend attempts to optimize workgroup sizes automatically

Sources: [lib/Backends/OpenCL/OpenCL.cpp:439-476](), [lib/Backends/OpenCL/OpenCL.cpp:526-706]()

## Comparison with CPU Backend

While the OpenCL backend uses the same high-level architecture as other Glow backends, it differs in several key aspects from the CPU backend:

| Feature | OpenCL Backend | CPU Backend |
|---------|---------------|-------------|
| Target Hardware | GPUs and other OpenCL devices | CPUs via LLVM |
| Compilation | OpenCL C kernels | LLVM IR to native code |
| Memory Model | Single device buffer | Host memory |
| Op Support | Subset focused on parallelizable ops | Broader support |
| Optimization | Vectorization, specialized convolutions | LLVM optimizations |

Sources: [lib/Backends/CPU/CPUBackend.cpp:35-95](), [lib/Backends/OpenCL/OpenCL.h:214-296]()

## Testing the OpenCL Backend

The Glow framework includes comprehensive tests to ensure the correctness of the OpenCL backend. The BackendTest infrastructure allows comparing the results of executing a function on the OpenCL backend against a reference implementation (typically the Interpreter backend).

```mermaid
flowchart TB
    CreateFunc["Create and initialize function"]
    RunInterp["Run on Interpreter backend"]
    RunOCL["Run on OpenCL backend"]
    Compare["Compare results"]
    
    CreateFunc --> RunInterp
    CreateFunc --> RunOCL
    RunInterp --> Compare
    RunOCL --> Compare
    Compare --> Result{Equal?}
    Result -- Yes --> Pass["Test passes"]
    Result -- No --> Fail["Test fails"]
```

Sources: [tests/unittests/BackendTestUtils.cpp:258-367](), [tests/unittests/BackendTest.cpp:381-426]()

---

# Page: NNPI Backend

# NNPI Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Runtime/RequestData.h](include/glow/Runtime/RequestData.h)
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
- [tests/unittests/NNPIOptPipelineTest.cpp](tests/unittests/NNPIOptPipelineTest.cpp)

</details>



The NNPI (Neural Network Processor for Inference) Backend is a specialized backend for the Glow compiler framework that enables neural network inference on Intel's NNPI hardware accelerators. This backend provides optimized compilation and runtime execution of neural networks, supporting both hardware acceleration (ICE-T) and software reference (ICE-Ref) execution paths.

## Overview

The NNPI backend translates Glow's intermediate representation (IR) to a format executable on Intel NNPI hardware, and provides runtime management for efficient inference. It supports various model import formats, quantized operations, and hardware-specific optimizations.

### Architecture Overview

The following diagram shows the high-level architecture of the NNPI backend:

```mermaid
flowchart TD
    Model["External Model\n(ONNX/PyTorch/Caffe2)"] --> Backend["NNPIBackend"]
    Backend --> Compiler["Compilation Pipeline"]
    Backend --> DM["NNPIDeviceManager"]
    
    subgraph "Compilation"
        Compiler --> Importer["NNPIImporter"]
        Importer --> Network["NNPI Network"]
        Network --> Optimizer["Network Optimizer"]
        Optimizer --> CompiledFunc["NNPICompiledFunction"]
    end
    
    subgraph "Runtime Execution"
        DM --> InfPool["InferencePool"]
        InfPool --> InfContext["InferenceContext"]
        InfContext --> Device["NNPI Hardware Device"]
    end
    
    CompiledFunc --> DM
```

Sources: [lib/Backends/NNPI/NNPI.h:16-164](), [lib/Backends/NNPI/NNPI.cpp:16-143]()

## Key Components

### Class Relationships

The following diagram illustrates the relationships between the main classes in the NNPI backend:

```mermaid
classDiagram
    class NNPIBackend {
        +compile(Function*, BackendOptions)
        +isOpSupported(NodeInfo)
        +createDeviceManager()
    }
    
    class NNPIDeviceManager {
        -functions_
        -inferencePools_
        -staticPlaceholders_
        +init()
        +addNetwork()
        +runFunction()
        +evictNetwork()
    }
    
    class NNPICompiledFunction {
        -compiledStream_
        -network_
        -inputNames_
        -outputNames_
        +compile()
    }
    
    class NNPIImporter {
        -network_
        -constants_
        +importFunction()
        +addValue()
        +addTensor()
    }
    
    class InferencePool {
        -deviceNetwork_
        -inferenceContexts_
        -workersPool_
        +init()
        +execute()
    }
    
    class InferenceContext {
        -device_
        -inferCmd_
        -commandList_
        -inputResources_
        -outputResources_
        +execute()
    }
    
    class NNPIResource {
        -deviceResource_
        -hostResource_
        -hostPtr_
        +preInference()
        +postInference()
    }
    
    NNPIBackend --> NNPIDeviceManager : creates
    NNPIBackend --> NNPICompiledFunction : compiles to
    NNPIDeviceManager --> InferencePool : manages
    InferencePool --> InferenceContext : contains
    InferenceContext --> NNPIResource : manages
    NNPIBackend --> NNPIImporter : uses
```

Sources: [lib/Backends/NNPI/NNPI.h:28-162](), [lib/Backends/NNPI/NNPIDeviceManager.h:37-119](), [lib/Backends/NNPI/InferenceContext.h:38-106](), [lib/Backends/NNPI/InferencePool.h:36-65]()

## Compilation Process

The NNPI backend compiles Glow Functions into executable formats for the NNPI hardware:

```mermaid
flowchart TD
    Function["Glow Function"] --> compile["NNPIBackend::compile()"]
    compile --> importFunc["NNPIImporter::importFunction()"]
    
    subgraph "Import Process"
        importFunc --> AddConstants["Add constants/tensors"]
        AddConstants --> ImportNodes["Import nodes via NodeImporters"]
        ImportNodes --> BuildNetwork["nnpiNetworkBuild()"]
    end
    
    BuildNetwork --> Optimize["nnpiNetworkOptimize()"]
    Optimize --> FinalizeCompile["NNPICompiledFunction"]
    
    subgraph "Compile Options"
        CompOpts["NNPICompilationOptions"]
        DevNetConfig["NNPIDeviceNetworkConfig"]
    end
    
    CompOpts --> importFunc
    CompOpts --> FinalizeCompile
    DevNetConfig --> FinalizeCompile
```

Sources: [lib/Backends/NNPI/NNPICompiledFunction.cpp:49-141](), [lib/Backends/NNPI/Importer.cpp:593-777]()

The compilation process involves the following key steps:

1. The `NNPIBackend::compile()` method receives a Glow Function and compilation options
2. It creates an `NNPIImporter` to convert the Function into an NNPI network format:
   - Constants and tensors are added to the network
   - Each node in the Function is imported using specialized `NodeImporter` classes
   - The network is built via `nnpiNetworkBuild()`
3. The network is optimized using `nnpiNetworkOptimize()`
4. The result is wrapped in an `NNPICompiledFunction` that can be executed by the device manager

## Execution Flow

The following diagram shows the execution flow for running a model on the NNPI device:

```mermaid
flowchart TD
    App["Application"] --> HostManager["Glow HostManager"]
    HostManager --> runFunc["NNPIDeviceManager::runFunction()"]
    
    runFunc --> InfPool["InferencePool::execute()"]
    InfPool --> Context["InferenceContext::execute()"]
    
    subgraph "Inference Execution"
        Context --> PreProcess["Pre-inference processing:\n- Prepare input resources"]
        PreProcess --> ExecuteCmd["Execute command list:\n- Copy inputs to device\n- Run inference\n- Copy outputs to host"]
        ExecuteCmd --> PostProcess["Post-inference processing:\n- Process outputs"]
    end
    
    PostProcess --> ResultCB["Result callback"]
```

Sources: [lib/Backends/NNPI/NNPIDeviceManager.cpp:242-256](), [lib/Backends/NNPI/InferenceContext.cpp:308-379]()

The execution process involves:

1. The application submits a request to the Glow HostManager
2. The HostManager dispatches it to the appropriate `NNPIDeviceManager`
3. The `NNPIDeviceManager` forwards the request to an `InferencePool`
4. An `InferenceContext` from the pool handles the actual execution:
   - Pre-processes inputs (including handling partial inputs)
   - Executes a command list that includes data transfers and the inference itself
   - Post-processes outputs
5. Results are returned via a callback

## Device Management

The `NNPIDeviceManager` is responsible for:

1. **Initialization**: Setting up communication with the NNPI device
2. **Network Management**: Adding, running, and evicting networks
3. **Resource Management**: Managing memory and other device resources
4. **Execution Coordination**: Running inferences with appropriate contexts

Key operations include:

```cpp
// Initialize the device
Error NNPIDeviceManager::init();

// Add a compiled network to the device
void NNPIDeviceManager::addNetwork(const Module *module, FunctionMapTy functions, ReadyCBTy readyCB);

// Run a function on the device
RunIdentifierTy NNPIDeviceManager::runFunction(std::string functionName, 
                                              std::unique_ptr<ExecutionContext> ctx,
                                              runtime::ResultCBTy resultCB);

// Remove a network from the device
void NNPIDeviceManager::evictNetwork(std::string functionName, EvictFunctionCBTy evictCB);
```

Sources: [lib/Backends/NNPI/NNPIDeviceManager.cpp:85-143](), [lib/Backends/NNPI/NNPIDeviceManager.cpp:147-240]()

## Resource Management

The NNPI backend manages several types of resources:

### Memory Resources

```mermaid
classDiagram
    class NNPIResource {
        -deviceResource_
        -hostResource_
        -hostPtr_
        -copyCommand_
        -usage_
        +init()
        +preInference()
        +postInference()
    }

    class ResourceUsage {
        <<enumeration>>
        InputResource
        OutputResource
        StaticInputResource
        P2PInput
        P2POutput
        DRTInput
        DRTOutput
    }

    NNPIResource --> ResourceUsage : uses
```

Sources: [lib/Backends/NNPI/NNPIResource.cpp:105-139]()

Resources are managed through the `NNPIResource` class, which supports:

1. **Host Resources**: Memory on the host system used for inputs/outputs
2. **Device Resources**: Memory on the NNPI device
3. **Static Resources**: Persistent resources for static inputs
4. **P2P (Peer-to-Peer)**: Direct transfers between devices
5. **DRT**: Device Resource Transfer optimizations

## Configuration and Optimization

The NNPI backend supports various configuration options through:

1. **`NNPIBackendOptions`**: General backend settings
2. **`NNPICompilationOptions`**: Compilation-specific settings
3. **`NNPIDeviceOptions`**: Device and runtime settings

These options control behavior like:

```
- Device selection (deviceId)
- Inference timeout (inferTimeoutUs)
- Memory limits and allocation strategies
- P2P/DRT optimization settings
- Compilation optimizations
- Core assignments for operations
```

Sources: [lib/Backends/NNPI/NNPIOptions.h:143-182](), [lib/Backends/NNPI/NNPICompiledFunction.cpp:127-141]()

### Compilation Hints

The NNPI backend supports specialized compilation hints to optimize performance:

1. **Core Assignment**: Placing operations on specific NNPI cores
2. **Tensor Placement**: Controlling memory allocation for tensors (SRAM, LLC, DRAM)
3. **Extra Edges**: Adding dependencies between operations

```cpp
// Example compilation hint structure
struct NNPICompilationHint {
    NNPI_HINT_TYPE type;  // Core placement, tensor placement, etc.
    union {
        struct {
            NNPIObjectName opName;
            uint32_t iceCore;
        } iceCorePlacement;
        
        struct {
            NNPIObjectName tensorName;
            NNPI_ALLOCATION_TYPE allocationType;
            float priority;
        } tensorPlacement;
        
        // Other hint types...
    };
};
```

Sources: [lib/Backends/NNPI/NNPICompiledFunction.cpp:157-323]()

## Specialized Optimizations

The NNPI backend implements several specialized optimizations:

1. **Customized Kernels**:
   - DSP (Digital Signal Processor) kernels for specific operations
   - IA (Intel Architecture) kernels for CPU-optimized implementations

2. **Operation Splitting and Parallelization**:
   - Data parallelism for large operations
   - Model parallelism for complex networks

3. **Specialized Lookup Tables**:
   - Optimized implementations of functions like GELU using lookup tables

Sources: [lib/Backends/NNPI/NNPI.cpp:886-901](), [tests/unittests/NNPIOptPipelineTest.cpp:216-250](), [lib/Backends/NNPI/SpecializedLookupTables.cpp:49-109]()

## Execution Modes

The NNPI backend supports two primary execution modes:

1. **ICE-T (Hardware)**: Execution on the actual NNPI hardware device
   - Enabled with `inferOnDevice = true`
   - Provides hardware acceleration
   - Supports advanced features like P2P and DRT

2. **ICE-Ref (Software Reference)**: Software-based execution
   - Used when `inferOnDevice = false`
   - Useful for testing and validation
   - Simpler memory management (everything on host)

Sources: [lib/Backends/NNPI/InferenceContext.cpp:95-143](), [lib/Backends/NNPI/InferencePool.cpp:104-166]()

## Operator Support

The NNPI backend supports a wide range of operations, including:

| Category | Supported Operations |
|----------|---------------------|
| Math Operations | Add, Sub, Mul, Div, Max, Min, Pow, Tanh, Log, Sigmoid, Abs, Exp |
| Neural Network | Convolution, FullyConnected, AvgPool, MaxPool, BatchNorm, LayerNorm |
| Tensor Processing | Concat, Tile, Transpose, Reshape, Slice |
| Quantization | Quantize, Dequantize, RescaleQuantized |
| Embedding | SparseLengthsSum, EmbeddingBag, Embedding |
| Activations | Relu, Gelu, Swish, Clip |

Support for operations is determined by the `isOpSupported` method, which checks precision, dimensions, and other constraints.

Sources: [lib/Backends/NNPI/NNPI.cpp:125-835]()

## Conclusion

The NNPI backend provides a comprehensive solution for running neural networks on Intel's NNPI hardware accelerators. It handles the complete workflow from model import to optimized execution, with advanced features for performance optimization and hardware utilization.

The backend architecture separates compilation and runtime concerns, allowing for efficient resource management and execution while providing optimized code paths for specific hardware features.

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Partitioner/Partitioner.h](include/glow/Partitioner/Partitioner.h)
- [include/glow/Partitioner/PartitionerBase.h](include/glow/Partitioner/PartitionerBase.h)
- [include/glow/Partitioner/PartitionerOptimizer.h](include/glow/Partitioner/PartitionerOptimizer.h)
- [include/glow/Partitioner/PartitionerTypes.h](include/glow/Partitioner/PartitionerTypes.h)
- [include/glow/Partitioner/PartitionerUtils.h](include/glow/Partitioner/PartitionerUtils.h)
- [include/glow/Partitioner/PartitionerValidation.h](include/glow/Partitioner/PartitionerValidation.h)
- [include/glow/Runtime/HostManager/HostManager.h](include/glow/Runtime/HostManager/HostManager.h)
- [include/glow/Runtime/Provisioner/Provisioner.h](include/glow/Runtime/Provisioner/Provisioner.h)
- [include/glow/Runtime/RuntimeTypes.h](include/glow/Runtime/RuntimeTypes.h)
- [lib/Backends/NNPI/tests/NNPIHostManagerTest.cpp](lib/Backends/NNPI/tests/NNPIHostManagerTest.cpp)
- [lib/Partitioner/Partitioner.cpp](lib/Partitioner/Partitioner.cpp)
- [lib/Partitioner/PartitionerBase.cpp](lib/Partitioner/PartitionerBase.cpp)
- [lib/Partitioner/PartitionerOptimizer.cpp](lib/Partitioner/PartitionerOptimizer.cpp)
- [lib/Partitioner/PartitionerUtils.cpp](lib/Partitioner/PartitionerUtils.cpp)
- [lib/Partitioner/PartitionerValidation.cpp](lib/Partitioner/PartitionerValidation.cpp)
- [lib/Runtime/HostManager/HostManager.cpp](lib/Runtime/HostManager/HostManager.cpp)
- [lib/Runtime/Provisioner/Provisioner.cpp](lib/Runtime/Provisioner/Provisioner.cpp)
- [tests/models/onnxModels/glow_custom_op_node_opts.onnxtxt](tests/models/onnxModels/glow_custom_op_node_opts.onnxtxt)
- [tests/unittests/HostManagerTest.cpp](tests/unittests/HostManagerTest.cpp)
- [tests/unittests/PartitionerTest.cpp](tests/unittests/PartitionerTest.cpp)
- [tests/unittests/ProvisionerTest.cpp](tests/unittests/ProvisionerTest.cpp)

</details>



The Runtime System in Glow is responsible for efficiently deploying and executing neural network models across one or more hardware devices. It handles network partitioning, device assignment, memory management, compilation, and coordinated execution. This page describes the core components of the Runtime System and how they work together to run inference.

For details on specific components, see [Host Manager](#6.1) and [Partitioning System](#6.2).

## Runtime System Architecture

```mermaid
flowchart TD
    subgraph "User Interface"
        Client["Client Application"]
    end

    subgraph "Host Management"
        HostManager["HostManager\nCoordinates the entire execution flow"]
    end

    subgraph "Compilation & Partitioning"
        Partitioner["Partitioner\nDivides networks across devices"]
        Provisioner["Provisioner\nCompiles and loads networks"]
    end

    subgraph "Execution"
        Executor["Executor\nManages network execution"]
        DeviceManagers["DeviceManager[]\nInterface to hardware"]
    end

    Client -- "addNetwork(module)" --> HostManager
    Client -- "runNetwork(name, context)" --> HostManager
    Client -- "removeNetwork(name)" --> HostManager
    
    HostManager -- "partition()" --> Partitioner
    HostManager -- "provision()" --> Provisioner
    HostManager -- "run()" --> Executor
    
    Partitioner -- "DAG" --> Provisioner
    Provisioner -- "addNetwork()" --> DeviceManagers
    Executor -- "runFunction()" --> DeviceManagers
```

Sources: [lib/Runtime/HostManager/HostManager.cpp:87-109](), [lib/Runtime/HostManager/HostManager.cpp:250-456](), [include/glow/Runtime/HostManager/HostManager.h:47-87]()

## Core Components

The Runtime System consists of several key components that work together:

1. **HostManager**: The main entry point and coordinator that manages the lifecycle of models
2. **Partitioner**: Splits neural networks into smaller parts for distributed execution
3. **Provisioner**: Compiles network partitions and loads them onto appropriate devices
4. **Executor**: Orchestrates the execution of partitioned networks
5. **DeviceManager**: Provides an interface to hardware devices

### Runtime Data Structures

```mermaid
classDiagram
    class HostManager {
        -networks_ : Map<string, NetworkData>
        -devices_ : Map<DeviceIDTy, DeviceManager*>
        -executor_ : Executor*
        -provisioner_ : Provisioner*
        +addNetwork(module, cctx)
        +runNetwork(name, context, callback)
        +removeNetwork(name)
    }
    
    class DAG {
        +root : DAGNode*
        +nodes : vector<DAGNode*>
    }
    
    class DAGNode {
        +name : string
        +logicalDevices : vector<DeviceIDTy>
        +backendName : string
        +parents : vector<DAGNode*>
        +children : vector<DAGNode*>
        +size : uint64_t
        +module : Module*
        +deviceRuntimeInfos : Map<DeviceIDTy, DeviceRuntimeInfo>
    }
    
    class Partitioner {
        +partition(cctx) : DAGListTy
        -heterogeneousPartition(cctx)
        -loadBalancedPartition(cctx, numDevices)
    }
    
    class Provisioner {
        -backends_ : Map<string, Backend*>
        -functions_ : Map<string, CompiledFunction*>
        +provision(networks, module, cctx)
        +evictFunction(name, device, replicaCount)
    }
    
    class DeviceManager {
        <<interface>>
        +addNetwork(module, functionMap, callback)
        +removeNetwork(name)
        +runFunction(name, context, callback)
    }
    
    HostManager "1" *-- "1" Provisioner
    HostManager "1" *-- "1" Executor
    HostManager "1" *-- "many" DeviceManager
    Provisioner "1" o-- "many" DAG
    DAG "1" *-- "many" DAGNode
```

Sources: [include/glow/Runtime/HostManager/HostManager.h:47-317](), [include/glow/Runtime/RuntimeTypes.h:95-206](), [include/glow/Partitioner/Partitioner.h:28-201](), [include/glow/Runtime/Provisioner/Provisioner.h:91-180]()

## Network Lifecycle

### 1. Adding a Network

When you add a network to the runtime system:

```mermaid
sequenceDiagram
    participant Client
    participant HM as HostManager
    participant PT as Partitioner
    participant PV as Provisioner
    participant DM as DeviceManager

    Client->>HM: addNetwork(module, cctx)
    HM->>PT: partition(cctx)
    PT-->>HM: DAGListTy (partitioned networks)
    HM->>PV: provision(networks, module, cctx)
    PV->>PV: Compile each partition
    PV->>DM: addNetwork(module, functionMap)
    DM-->>PV: success/error
    PV-->>HM: success/error
    HM-->>Client: success/error
```

The key steps in this process are:

1. The client calls `addNetwork` with a Module and CompilationContext
2. HostManager calls the Partitioner to divide the network into manageable parts
3. Partitioner creates a DAG representing the partitioned network
4. HostManager calls Provisioner to compile and load the partitions
5. Provisioner compiles each partition for its target backend
6. Provisioner loads the compiled functions onto the appropriate devices

Sources: [lib/Runtime/HostManager/HostManager.cpp:250-617](), [lib/Runtime/Provisioner/Provisioner.cpp:131-540]()

### 2. Running a Network

When executing a network:

```mermaid
sequenceDiagram
    participant Client
    participant HM as HostManager
    participant EX as Executor
    participant DM as DeviceManager

    Client->>HM: runNetwork(name, context, callback)
    HM->>HM: Queue request in inferQueue_
    HM->>HM: dispatchNextRun()
    HM->>EX: run(dagNode, context, runId, callback)
    EX->>DM: runFunction(name, context)
    DM-->>EX: Results
    EX-->>HM: Complete with result
    HM-->>Client: Invoke callback with result
```

The key steps in this process are:

1. The client calls `runNetwork` with a network name, execution context, and callback
2. HostManager queues the request
3. When resources are available, `dispatchNextRun` is called
4. Executor is called to run the network's DAG
5. Executor coordinates execution across devices
6. When execution completes, the callback is invoked

Sources: [lib/Runtime/HostManager/HostManager.cpp:856-953](), [lib/Runtime/HostManager/HostManager.cpp:903-954]()

## Partitioning Strategies

The Partitioner offers different strategies to split networks:

1. **Heterogeneous Partitioning**: Divides the network based on backend compatibility, ensuring each operation runs on a compatible device.

2. **Load-Balanced Partitioning**: Distributes the computational load evenly across available devices while respecting memory constraints.

3. **No Partitioning**: For small networks that can fit on a single device, no partitioning is performed.

```mermaid
flowchart TD
    subgraph "Network"
        Module["Neural Network Model"]
    end

    subgraph "Partitioning Strategies"
        heterogeneous["heterogeneousPartition()\nPartition by backend compatibility"]
        loadBalanced["loadBalancedPartition()\nBalance workload across devices"]
        noPartition["createDAGWithoutPartition()\nNo partitioning needed"]
    end

    subgraph "Result"
        DAG["Directed Acyclic Graph (DAG)\nRepresenting partitioned network"]
    end

    Module --> Partitioner
    
    Partitioner --> heterogeneous
    Partitioner --> loadBalanced
    Partitioner --> noPartition
    
    heterogeneous --> DAG
    loadBalanced --> DAG
    noPartition --> DAG
```

Sources: [lib/Partitioner/Partitioner.cpp:119-128](), [lib/Partitioner/Partitioner.cpp:662-700](), [lib/Partitioner/Partitioner.cpp:474-660](), [lib/Partitioner/Partitioner.cpp:429-472]()

## Device Assignment

After partitioning, each partition must be assigned to a specific physical device:

1. **Logical Devices**: Each partition is initially assigned to logical device(s)
2. **Physical Devices**: Logical devices are mapped to physical devices based on:
   - Backend compatibility
   - Available memory
   - Current device load

```mermaid
flowchart TD
    Partitions["Partitioned Network (DAG)"] --> logicalDevices["Assign Logical Device IDs"]
    logicalDevices --> calculateSize["Calculate Memory Requirements"]
    calculateSize --> generateAssignments["Generate Device Assignments"]
    generateAssignments --> mapping["Map Logical to Physical Devices"]
    
    subgraph "Physical Devices"
        Device1["DeviceManager[0]\nAvailable Memory: X"]
        Device2["DeviceManager[1]\nAvailable Memory: Y"]
        Device3["DeviceManager[2]\nAvailable Memory: Z"]
    end
    
    mapping --> Device1
    mapping --> Device2
    mapping --> Device3
```

Sources: [lib/Runtime/Provisioner/Provisioner.cpp:110-240](), [lib/Partitioner/Partitioner.cpp:228-264]()

## Compilation and Provisioning

The Provisioner handles the compilation and loading of partitions:

```mermaid
flowchart TD
    DAG["Partitioned Network (DAG)"] --> logicalDevices["Generate Logical Devices"]
    logicalDevices --> deviceMemory["Get Available Device Memory"]
    deviceMemory --> deviceAssignments["Generate Device Assignments"]
    
    deviceAssignments --> compileLoop["For each device assignment"]
    
    compileLoop --> compileFunctions["Compile Functions for Backend"]
    compileFunctions --> loadFunctions["Load Functions onto Device"]
    loadFunctions --> cleanup["Free Compilation Resources"]
    
    cleanup --> nextDevice["Move to Next Device"]
    nextDevice --> compileLoop
```

For each partition, the Provisioner:

1. Compiles the function for its target backend
2. Creates replication if needed
3. Loads the compiled function onto its assigned device
4. Frees compilation resources once loading is complete

Sources: [lib/Runtime/Provisioner/Provisioner.cpp:243-617]()

## Request Execution

When executing a network, the HostManager and Executor coordinate to:

1. Queue the request with appropriate priority
2. Wait for resources to become available
3. Execute the network across devices
4. Collect and return results

The system supports:

- **Asynchronous execution** with callbacks
- **Blocking execution** for synchronous workflows
- **Priority-based queuing** to handle different request priorities

Sources: [lib/Runtime/HostManager/HostManager.cpp:856-953](), [lib/Runtime/HostManager/HostManager.cpp:903-954]()

## Summary

The Glow Runtime System provides a flexible framework for deploying neural networks across various hardware devices. It handles the complexity of partitioning, device assignment, compilation, and coordinated execution, presenting a simple interface to clients while maximizing hardware utilization.

Key strengths include:
- Support for heterogeneous hardware environments
- Memory-aware partitioning strategies
- Optimized communication between partitions
- Flexible execution schemes with priorities

---

# Page: Host Manager

# Host Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Runtime/HostManager/HostManager.h](include/glow/Runtime/HostManager/HostManager.h)
- [include/glow/Runtime/Provisioner/Provisioner.h](include/glow/Runtime/Provisioner/Provisioner.h)
- [include/glow/Runtime/RuntimeTypes.h](include/glow/Runtime/RuntimeTypes.h)
- [lib/Backends/NNPI/tests/NNPIHostManagerTest.cpp](lib/Backends/NNPI/tests/NNPIHostManagerTest.cpp)
- [lib/Runtime/HostManager/HostManager.cpp](lib/Runtime/HostManager/HostManager.cpp)
- [lib/Runtime/Provisioner/Provisioner.cpp](lib/Runtime/Provisioner/Provisioner.cpp)
- [tests/unittests/HostManagerTest.cpp](tests/unittests/HostManagerTest.cpp)
- [tests/unittests/ProvisionerTest.cpp](tests/unittests/ProvisionerTest.cpp)

</details>



The Host Manager is the central coordination component in Glow's runtime system, serving as the main entry point for network execution. It manages the lifecycle of compiled neural networks across multiple devices, coordinates request scheduling, and handles resource allocation.

For information about partitioning networks across devices, see [Partitioning System](#6.2).

## Overview

The Host Manager provides a high-level interface for adding, running, and removing networks in Glow. It handles the entire execution pipeline from compilation to device assignment to inference execution.

```mermaid
flowchart TD
    subgraph "Host Manager"
        addNetwork["Add Network\n(addNetwork)"]
        runNetwork["Run Network\n(runNetwork)"]
        removeNetwork["Remove Network\n(removeNetwork)"]
        dispatchNextRun["Dispatch Run\n(dispatchNextRun)"]
        networks["Networks Map"]
        inferQueue["Request Queue"]
    end

    subgraph "Device Layer"
        dm1["DeviceManager 1"]
        dm2["DeviceManager 2"]
        dmN["DeviceManager N"]
    end

    subgraph "Runtime Components"
        provisioner["Provisioner"]
        executor["Executor"]
        partitioner["Partitioner"]
    end

    Client -->|"1. Add Network"| addNetwork
    Client -->|"2. Run Network"| runNetwork
    Client -->|"3. Remove Network"| removeNetwork

    addNetwork -->|"Partition"| partitioner
    addNetwork -->|"Compile & Load"| provisioner
    addNetwork -->|"Store"| networks

    runNetwork -->|"Enqueue"| inferQueue
    inferQueue -->|"Dequeue"| dispatchNextRun
    dispatchNextRun -->|"Execute"| executor

    executor -->|"Run on Device"| dm1
    executor -->|"Run on Device"| dm2
    executor -->|"Run on Device"| dmN

    removeNetwork -->|"Evict"| networks
    removeNetwork -->|"Unload"| dm1
    removeNetwork -->|"Unload"| dm2
    removeNetwork -->|"Unload"| dmN

    provisioner -->|"Load Network"| dm1
    provisioner -->|"Load Network"| dm2
    provisioner -->|"Load Network"| dmN
```

Sources: [include/glow/Runtime/HostManager/HostManager.h:42-91](), [lib/Runtime/HostManager/HostManager.cpp:87-109]()

## Key Components

### Network Data Storage

The Host Manager maintains a map of networks that have been loaded and compiled. Each network is stored with its DAG representation, associated module, and a reference count for active executions.

```mermaid
classDiagram
    class HostManager {
        -networks_ : unordered_map<string, NetworkData>
        -processingNetworks_ : set<string>
        -inferQueue_ : priority_queue<InferRequest>
        -devices_ : DeviceManagerMapTy
        -availableDevices_ : vector<DeviceIDTy>
        -executor_ : unique_ptr<Executor>
        -provisioner_ : unique_ptr<Provisioner>
        +addNetwork(module, cctx) Error
        +runNetwork(name, context, callback, priority) RunIdentifierTy
        +removeNetwork(name) Error
    }

    class NetworkData {
        +dag : DAG
        +module : shared_ptr<Module>
        +refcount : atomic<size_t>
    }

    class InferRequest {
        +networkName : string
        +context : unique_ptr<ExecutionContext>
        +callback : ResultCBTy
        +priority : uint64_t
        +requestID : uint64_t
        +startTime : uint64_t
    }

    HostManager "1" *-- "*" NetworkData : stores
    HostManager "1" *-- "*" InferRequest : queues
```

Sources: [include/glow/Runtime/HostManager/HostManager.h:48-94]()

### Device Management

The Host Manager manages a set of device managers, each of which controls a physical device (such as a CPU, GPU, or specialized accelerator). Devices are assigned to networks during provisioning.

```mermaid
flowchart TD
    subgraph "HostManager"
        devices["devices_ : DeviceManagerMapTy"]
        availableDevices["availableDevices_ : vector<DeviceIDTy>"]
    end

    subgraph "DeviceManagers"
        CPUDevice["CPU DeviceManager"]
        OpenCLDevice["OpenCL DeviceManager"]
        NNPIDevice["NNPI DeviceManager"]
    end

    devices -->|"manages"| CPUDevice
    devices -->|"manages"| OpenCLDevice
    devices -->|"manages"| NNPIDevice

    availableDevices -->|"tracks available"| devices
```

Sources: [lib/Runtime/HostManager/HostManager.cpp:144-203]()

## Key Operations

### Network Addition

The `addNetwork` method adds a new network to the Host Manager. This involves partitioning the network into a DAG, provisioning it to devices, and storing it for later execution.

```mermaid
sequenceDiagram
    participant Client
    participant HM as HostManager
    participant Part as Partitioner
    participant Prov as Provisioner
    participant DM as DeviceManager

    Client->>HM: addNetwork(module, cctx)
    HM->>HM: Check for name conflicts
    HM->>Part: partition(module, cctx)
    Part-->>HM: Return DAG
    HM->>Prov: provision(DAG, module, cctx)
    Prov->>Prov: Compile functions
    Prov->>DM: addNetwork(compiledFunctions)
    DM-->>Prov: Success/Error
    Prov-->>HM: Success/Error
    HM->>HM: Store network in networks_ map
    HM-->>Client: Success/Error
```

Sources: [lib/Runtime/HostManager/HostManager.cpp:250-617]()

### Network Execution

The `runNetwork` method is used to execute a network. It accepts a context with input tensors, a callback for the result, and an optional priority. The execution is queued and then dispatched by the executor.

```mermaid
sequenceDiagram
    participant Client
    participant HM as HostManager
    participant Queue as InferQueue
    participant Exec as Executor
    participant DM as DeviceManager

    Client->>HM: runNetwork(name, context, callback, priority)
    HM->>HM: Validate network exists
    HM->>HM: Check active requests < maxActiveRequests
    HM->>Queue: Push request with priority
    HM->>HM: Increment activeRequestCount
    HM->>HM: dispatchNextRun()
    HM->>Queue: Pop highest priority request
    HM->>Exec: run(root, context, callback)
    Exec->>DM: runFunction(name, context)
    DM-->>Exec: Execute function
    Exec-->>HM: Invoke callback with result
    HM->>HM: dispatchNextRun()
    HM-->>Client: RunIdentifierTy
```

Sources: [lib/Runtime/HostManager/HostManager.cpp:903-982](), [lib/Runtime/HostManager/HostManager.cpp:956-1081]()

### Network Removal

The `removeNetwork` method is used to remove a network from the Host Manager. It evicts the network from all devices and removes it from the internal storage.

```mermaid
sequenceDiagram
    participant Client
    participant HM as HostManager
    participant Prov as Provisioner
    participant DM as DeviceManager

    Client->>HM: removeNetwork(name)
    HM->>HM: Check network exists
    HM->>HM: Check no in-flight requests
    HM->>Prov: evictFunction(node, device)
    Prov->>DM: evictNetwork(name)
    DM-->>Prov: Success/Error
    Prov-->>HM: Success/Error
    HM->>HM: Remove from networks_ map
    HM-->>Client: Success/Error
```

Sources: [lib/Runtime/HostManager/HostManager.cpp:776-819]()

## Threading and Concurrency

The Host Manager is designed to handle concurrent requests and maintain thread safety through several mechanisms:

| Synchronization Mechanism | Purpose |
|---------------------------|---------|
| `networkLock_` | Protects access to the networks map |
| `inferQueueLock_` | Protects access to the inference queue |
| `activeRequestCount_` | Atomic counter for tracking in-flight requests |
| `totalRequestCount_` | Atomic counter for generating unique request IDs |

The Host Manager configuration includes parameters to control concurrency:

| Configuration Parameter | Description |
|-------------------------|-------------|
| `maxActiveRequests` | Maximum number of concurrent network executions |
| `maxQueueSize` | Maximum size of the inference request queue |
| `executorThreads` | Number of threads in the executor thread pool |

Sources: [include/glow/Runtime/HostManager/HostManager.h:97-133](), [include/glow/Runtime/RuntimeTypes.h:263-272]()

## Initialization and Configuration

The Host Manager is initialized with device configurations and host settings. Devices can be specified explicitly, or the Host Manager can auto-detect available devices.

```mermaid
flowchart TD
    subgraph "HostManager::init"
        createDeviceManagers["Create device managers"]
        initDevices["Initialize each device"]
        createProvisioner["Create provisioner"]
        createExecutor["Create executor"]
    end

    subgraph "DeviceManager::init"
        allocateResources["Allocate device resources"]
        initBackend["Initialize backend"]
    end

    createDeviceManagers -->|"For each device config"| initDevices
    initDevices -->|"Call init()"| allocateResources
    allocateResources --> initBackend
    initDevices --> createProvisioner
    createProvisioner --> createExecutor
```

Sources: [lib/Runtime/HostManager/HostManager.cpp:145-204]()

## Interaction with Provisioner

The Provisioner is responsible for compiling functions and loading them onto devices. The Host Manager works closely with the Provisioner during network addition.

```mermaid
flowchart TD
    subgraph "HostManager"
        addNetwork["addNetwork()"]
        removeNetwork["removeNetwork()"]
    end

    subgraph "Provisioner"
        provision["provision()"]
        evictFunction["evictFunction()"]
        removeFunction["removeFunction()"]
    end

    subgraph "Network Compilation"
        compile["Compile functions"]
        allocate["Allocate device memory"]
        load["Load to device"]
    end

    addNetwork -->|"Call"| provision
    provision -->|"Perform"| compile
    compile -->|"Then"| allocate
    allocate -->|"Then"| load

    removeNetwork -->|"Call"| evictFunction
    removeNetwork -->|"Call"| removeFunction
```

Sources: [lib/Runtime/HostManager/HostManager.cpp:250-617](), [lib/Runtime/Provisioner/Provisioner.cpp:243-647]()

## Performance Considerations

The Host Manager includes several features to optimize performance:

1. **Request Prioritization**: The inference queue is a priority queue, allowing high-priority requests to be processed first.

2. **Load Balancing**: The Host Manager can distribute network partitions across multiple devices to balance load.

3. **Memory Management**: The Host Manager tracks device memory usage and ensures that networks fit on their assigned devices.

4. **Network Replication**: Multiple copies of the same network can be loaded on a device to improve throughput.

```mermaid
flowchart TD
    subgraph "Performance Features"
        direction LR
        priority["Priority Queue"]
        loadBalance["Load Balancing"]
        memoryTracking["Memory Tracking"]
        replication["Network Replication"]
    end

    subgraph "Host Manager Components"
        inferQueue["inferQueue_"]
        deviceAssignment["Device Assignment"]
        memoryCounters["Memory Counters"]
        replicationCount["replicationCount"]
    end

    priority -->|"Implemented by"| inferQueue
    loadBalance -->|"Implemented by"| deviceAssignment
    memoryTracking -->|"Implemented by"| memoryCounters
    replication -->|"Implemented by"| replicationCount
```

Sources: [lib/Runtime/HostManager/HostManager.cpp:582-592](), [include/glow/Runtime/RuntimeTypes.h:111-115]()

## Error Handling

The Host Manager returns detailed error information through Glow's `Error` class. Common error scenarios include:

| Error Scenario | Description |
|----------------|-------------|
| Network name conflict | A network with the same name already exists |
| Network busy | The network is currently being used by other requests |
| Device memory exhausted | Insufficient device memory to load the network |
| Backend not found | The requested backend is not available |
| Compilation error | The network failed to compile |

Sources: [lib/Runtime/HostManager/HostManager.cpp:775-819](), [lib/Runtime/HostManager/HostManager.cpp:955-995]()

## Statistics and Monitoring

The Host Manager exposes various statistics to help monitor its operation:

| Statistic | Description |
|-----------|-------------|
| `kMaxQueueSize` | Maximum size of the request queue |
| `kDeviceMemoryUsed` | Total device memory in use |
| `kDeviceMemoryAvailable` | Total available device memory |
| `kDeviceMemoryMax` | Total maximum device memory |
| `kDeviceFatalError` | Count of fatal device errors |
| `kCurrentQueueSize10k` | Current queue occupancy (scaled by 10,000) |

Sources: [include/glow/Runtime/HostManager/HostManager.h:146-162](), [include/glow/Runtime/HostManager/HostManager.h:314-316]()

## Conclusion

The Host Manager is the central orchestration component of the Glow runtime system. It manages the lifecycle of networks, schedules their execution, and coordinates device resources. Understanding the Host Manager is essential for effectively using Glow in production environments.

---

# Page: Partitioning System

# Partitioning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Partitioner/Partitioner.h](include/glow/Partitioner/Partitioner.h)
- [include/glow/Partitioner/PartitionerBase.h](include/glow/Partitioner/PartitionerBase.h)
- [include/glow/Partitioner/PartitionerOptimizer.h](include/glow/Partitioner/PartitionerOptimizer.h)
- [include/glow/Partitioner/PartitionerTypes.h](include/glow/Partitioner/PartitionerTypes.h)
- [include/glow/Partitioner/PartitionerUtils.h](include/glow/Partitioner/PartitionerUtils.h)
- [include/glow/Partitioner/PartitionerValidation.h](include/glow/Partitioner/PartitionerValidation.h)
- [lib/Partitioner/Partitioner.cpp](lib/Partitioner/Partitioner.cpp)
- [lib/Partitioner/PartitionerBase.cpp](lib/Partitioner/PartitionerBase.cpp)
- [lib/Partitioner/PartitionerOptimizer.cpp](lib/Partitioner/PartitionerOptimizer.cpp)
- [lib/Partitioner/PartitionerUtils.cpp](lib/Partitioner/PartitionerUtils.cpp)
- [lib/Partitioner/PartitionerValidation.cpp](lib/Partitioner/PartitionerValidation.cpp)
- [tests/models/onnxModels/glow_custom_op_node_opts.onnxtxt](tests/models/onnxModels/glow_custom_op_node_opts.onnxtxt)
- [tests/unittests/PartitionerTest.cpp](tests/unittests/PartitionerTest.cpp)

</details>



The Partitioning System in Glow is responsible for dividing a neural network model into multiple parts (partitions) that can be executed across multiple heterogeneous devices. This system enables efficient model execution by distributing computational workloads while respecting device memory constraints, minimizing communication costs, and balancing computation load.

For information about the overall Runtime System that executes these partitions, see [Host Manager](#6.1).

## Partitioning System Architecture

The Partitioning System is built around several key components that work together to analyze, partition, optimize, and validate the division of neural network models into executable sub-graphs.

```mermaid
flowchart TD
    subgraph "Core Components"
        Partitioner["Partitioner Class"]
        PartitionerBase["PartitionerBase Class"]
        NodeToFunctionMap["NodeToFunctionMap"]
        Validation["Validation Functions"]
        Optimizer["Optimization Functions"]
        Utils["Utility Functions"]
    end

    subgraph "Partitioning Strategies"
        Heterogeneous["heterogeneousPartition()"]
        LoadBalanced["loadBalancedPartition()"]
        QuantProf["quantizationProfilingPartition()"]
        UserDefined["partitionFromConfig()"]
    end

    subgraph "Input"
        Module["Module"]
        DeviceInfo["Device Information"]
        CompilationContext["Compilation Context"]
    end

    subgraph "Output"
        DAG["Directed Acyclic Graph (DAG)"]
    end

    Module --> Partitioner
    DeviceInfo --> Partitioner
    CompilationContext --> Partitioner

    Partitioner --> |"inherits from"| PartitionerBase
    Partitioner --> |"selects"| Partitioning Strategies
    
    Partitioning Strategies --> |"uses"| NodeToFunctionMap
    Partitioning Strategies --> |"uses"| Utils
    Partitioning Strategies --> |"uses"| Optimizer
    
    NodeToFunctionMap --> |"validated by"| Validation
    
    Partitioning Strategies --> |"produces"| DAG
```

Sources: [include/glow/Partitioner/Partitioner.h:28-202](). [lib/Partitioner/Partitioner.cpp:17-27]()

## Key Components

### Partitioner Class

The `Partitioner` class is the main interface for the partitioning system. It inherits from `PartitionerBase` and implements the core partitioning logic.

```mermaid
classDiagram
    class PartitionerBase {
        <<abstract>>
        +dumpDAG(StringRef dotFilename, DAGListTy partitions)
        +doPartitioning(StringRef funcName, vector~Function*~ funcs, Module* module, NodeToFunctionMap& mapping, bool saveDAG, BackendSpecificNodeInfo& nodeInfo, bool skipCloning)
        +virtual partition(CompilationContext& cctx)* Expected~DAGListTy~
    }
    
    class Partitioner {
        -Module* module_
        -Function* F_
        -bool multiBackendNames_
        -vector~DeviceInfo~ deviceInfo_
        -vector~Backend*~ backends_
        -map~string, BackendInfo~ backendMap_
        -DeviceIDTy logicalDeviceID_
        -uint64_t memSize_
        -bool optimized_
        +Partitioner(Module* parent, vector~DeviceInfo~ devices, bool optimized)
        +Partitioner(Module* parent, vector~DeviceInfo~ devices, vector~Backend*~ backends, bool optimized)
        +setContextCount(unsigned count)
        +heterogeneousPartition(CompilationContext& cctx) Expected~DAGListTy~
        +loadBalancedPartition(CompilationContext& cctx, size_t numDevices) Expected~DAGListTy~
        +quantizationProfilingPartition(CompilationContext& cctx) Expected~DAGListTy~
        +partitionFromConfig(PartitionConfig& partitionConfig, CompilationContext& cctx) Expected~DAGListTy~
        +partition(CompilationContext& cctx) Expected~DAGListTy~
    }
    
    PartitionerBase <|-- Partitioner
```

Sources: [include/glow/Partitioner/Partitioner.h:28-202](). [include/glow/Partitioner/PartitionerBase.h:16-58]()

### NodeToFunctionMap

The `NodeToFunctionMap` class manages the mapping between nodes in the original function and their target partitions. It maintains information about:

- The mapping of nodes to partitioned functions
- Memory usage information for each partition
- Backend names for each partition
- Logical device IDs for each partition

```mermaid
classDiagram
    class NodeToFunctionMap {
        -FunctionList functions_
        -Map nodeToFunction_
        -FunctionToBackendNameMap functionToBackendName_
        -PartitionCostMap partitionCost_
        -BackendHintsMap backendHints_
        -BackendSpecificOptsMap backendSpecificOpts_
        -map~Function*, vector~DeviceIDTy~~ logicalDeviceIDMap_
        -map~Function*, unsigned~ replicationCountMap_
        +createPartition(Function* F, StringRef backendName)
        +add(Node* N, Function* F)
        +getPartitions() FunctionList
        +getLogicalDeviceIDList(Function* F) vector~DeviceIDTy~
        +appendLogicalDeviceID(Function* F, DeviceIDTy id)
        +setGraphMemInfo(Function* func, GraphMemInfo cost)
        +getGraphMemInfo(Function* func) GraphMemInfo
    }
```

Sources: [include/glow/Partitioner/PartitionerTypes.h:132-293]()

### GraphMemInfo

The `GraphMemInfo` structure tracks memory usage for partitions:

```mermaid
classDiagram
    class GraphMemInfo {
        +uint64_t inMemSize
        +uint64_t outMemSize
        +uint64_t constMemSize
        +unsigned contextCount
        +unsigned inputCount
        +unsigned inputFromPeerCount
        +uint64_t deferredConstMemSize
        +getTotalMemSize() uint64_t
    }
```

Sources: [include/glow/Partitioner/PartitionerTypes.h:29-65]()

## Partitioning Workflow

The partitioning process follows these key steps:

1. **Initialization**: Set up the partitioner with module, device information, and backends
2. **Strategy Selection**: Choose a partitioning strategy based on requirements
3. **Node Assignment**: Assign nodes to partitions based on the selected strategy
4. **Optimization**: Optimize partitions to minimize communication costs
5. **Device Assignment**: Assign logical device IDs to partitions
6. **Validation**: Validate the partitioning result
7. **DAG Creation**: Create a directed acyclic graph (DAG) of the partitions

```mermaid
flowchart TD
    subgraph "1. Initialization"
        init["Initialize Partitioner with module and device info"]
        genBackend["Generate backend information"]
    end
    
    subgraph "2. Strategy Selection"
        selectStrategy{"Select partitioning strategy"}
        hetero["Heterogeneous Partitioning"]
        loadBalance["Load-Balanced Partitioning"]
        quantProf["Quantization Profiling"]
        userConfig["User-Defined Configuration"]
    end
    
    subgraph "3. Node Assignment"
        selectFunc["Select representative function"]
        bfs["Perform BFS traversal of graph"]
        assign["Assign nodes to partitions"]
    end
    
    subgraph "4. Optimization"
        optComm["Optimize communication costs"]
        combine["Combine partitions when possible"]
    end
    
    subgraph "5. Device Assignment"
        assignDevices["Assign logical device IDs"]
        saturate["Saturate host if needed"]
    end
    
    subgraph "6. Validation"
        validateMem["Validate memory usage"]
        validateDevices["Validate logical device count"]
        validateResources["Validate resource usage"]
    end
    
    subgraph "7. DAG Creation"
        createDAG["Create DAG representation"]
        finalize["Finalize partitioning"]
    end

    init --> genBackend --> selectStrategy
    
    selectStrategy --> hetero
    selectStrategy --> loadBalance
    selectStrategy --> quantProf
    selectStrategy --> userConfig
    
    hetero --> selectFunc
    loadBalance --> selectFunc
    quantProf --> selectFunc
    userConfig --> assign
    
    selectFunc --> bfs --> assign
    
    assign --> optComm --> combine
    
    combine --> assignDevices --> saturate
    
    saturate --> validateMem --> validateDevices --> validateResources
    
    validateResources --> createDAG --> finalize
```

Sources: [lib/Partitioner/Partitioner.cpp:662-816](). [lib/Partitioner/Partitioner.cpp:474-660]()

## Partitioning Strategies

### Heterogeneous Partitioning

The `heterogeneousPartition` strategy partitions the model for execution across multiple device types. It first partitions based on backend types and then based on memory constraints.

Key steps:
1. Find a representative function from the module
2. Partition based on backend compatibility
3. Optimize each function based on its backend type
4. Apply memory-based partitioning to each backend's subgraph
5. Assign logical device IDs to partitions
6. Create the final DAG

Sources: [lib/Partitioner/Partitioner.cpp:662-816]()

### Load-Balanced Partitioning

The `loadBalancedPartition` strategy aims to balance computational workloads while respecting memory constraints. It uses roofline modeling to estimate node execution times.

Key steps:
1. Compute total roofline time for the model
2. Determine time budget per partition
3. Assign nodes to partitions in BFS order, considering:
   - Memory constraints
   - Load balance constraints
   - Parent partition dependencies

Sources: [lib/Partitioner/Partitioner.cpp:474-660]()

### Quantization Profiling Partitioning

The `quantizationProfilingPartition` strategy is used during quantization profiling. It partitions the model but ensures all parts run on the CPU backend for profiling.

Key steps:
1. Verify only one function exists in the module
2. Use backend-based partitioning to create partitions
3. Set all partitions to use the profiling backend (CPU)

Sources: [lib/Partitioner/Partitioner.cpp:662-700]()

### User-Defined Partitioning

The `partitionFromConfig` strategy uses a user-provided configuration to partition the model.

Key steps:
1. Create partitions based on the given configuration
2. Map nodes to partitions as specified in the configuration
3. Validate memory usage and device assignments
4. Create the final DAG

Sources: [lib/Partitioner/Partitioner.cpp:819-950]()

## DAG Representation

After partitioning, the system creates a directed acyclic graph (DAG) to represent the execution flow between partitions. Each node in the DAG corresponds to a partitioned function, and edges represent data dependencies.

```mermaid
classDiagram
    class DAGNode {
        +string name
        +Module* module
        +vector~DAGNode*~ children
        +vector~DAGNode*~ parents
        +BackendHints backendHints
        +BackendSpecificOptions backendSpecificOpts
        +vector~DeviceIDTy~ logicalDevices
        +string backendName
        +uint64_t size
        +unsigned replicationCount
        +unsigned instanceCount
    }
    
    class DAG {
        +unique_ptr~DAGNode~ root
        +vector~unique_ptr~DAGNode~~ nodes
    }
    
    DAG *-- DAGNode : contains
```

The DAG creation is performed in the `doPartitioning` method:

1. Create a dummy root node
2. Create DAG nodes for each partition
3. Add edges based on dependencies between partitions
4. Connect orphan nodes to the root node

Sources: [lib/Partitioner/PartitionerBase.cpp:41-188]()

## Memory Management

The Partitioning System carefully tracks memory usage to ensure that partitions fit within device memory constraints. Memory information is tracked using the `GraphMemInfo` structure.

Key memory metrics tracked per partition:
- **inMemSize**: Memory for inputs from outside the partition
- **outMemSize**: Memory for outputs to other partitions
- **constMemSize**: Memory for constants
- **contextCount**: Number of contexts reserved on the device
- **inputCount**: Number of inputs to the partition
- **deferredConstMemSize**: Memory for deferred constants

Memory validation is performed in the `memoryUsageValidation` function:

```cpp
Error memoryUsageValidation(
    const NodeToFunctionMap &partitions,
    const std::map<std::string, BackendInfo> &backendMap) {
  for (auto &func : partitions.getPartitions()) {
    auto backendName = partitions.getPartitionBackendName(func);
    auto usedMemSize = partitions.getGraphMemInfo(func).getTotalMemSize();
    auto availableMemSize = backendMap.at(backendName).memSize;
    if (usedMemSize > availableMemSize) {
      return MAKE_ERR(...);
    }
  }
  return Error::success();
}
```

Sources: [lib/Partitioner/PartitionerValidation.cpp:97-118](). [include/glow/Partitioner/PartitionerTypes.h:29-65]()

## Device Assignment

After partitioning, logical device IDs are assigned to each partition. Partitions with the same logical device ID will be executed on the same physical device.

Device assignment is handled by the `assignLogicalDeviceID` function, which follows these rules:

1. If there are enough physical devices, each partition gets a unique logical device ID
2. If there are more partitions than devices, try to assign multiple partitions to the same device while respecting memory constraints
3. If no feasible assignment is found, assign unique logical device IDs and rely on the runtime to manage resource constraints

The system also supports "saturating" the host by replicating partitions across available devices:

```mermaid
flowchart TD
    subgraph "Device Assignment"
        start["Start Device Assignment"]
        groupBackends["Group partitions by backend type"]
        enoughDevices{"Enough devices\nfor partitions?"}
        uniqueIDs["Assign unique logical IDs"]
        memoryCheck["Check if partitions can be\ncombined within memory limits"]
        combinePossible{"Combination\npossible?"}
        assignCombined["Assign same logical IDs\nto combined partitions"]
        noFeasible["Assign unique logical IDs\n(runtime will handle constraints)"]
        saturateHost["Optionally saturate host\nby replicating partitions"]
        end["End Device Assignment"]
    end

    start --> groupBackends --> enoughDevices
    
    enoughDevices -- Yes --> uniqueIDs --> saturateHost
    enoughDevices -- No --> memoryCheck --> combinePossible
    
    combinePossible -- Yes --> assignCombined --> saturateHost
    combinePossible -- No --> noFeasible --> saturateHost
    
    saturateHost --> end
```

Sources: [lib/Partitioner/PartitionerOptimizer.cpp:163-252](). [lib/Partitioner/Partitioner.cpp:228-264]()

## Optimization Techniques

The Partitioning System employs several optimization techniques to improve partition quality:

### Communication Cost Optimization

The `optimizeCommunicationCost` function attempts to minimize data transfer between partitions by moving nodes between partitions according to these rules:

1. Only move a node if it doesn't violate memory constraints
2. Only move a node if it doesn't cause constant duplication
3. Only move a node if it reduces or maintains the same communication cost

Sources: [lib/Partitioner/PartitionerOptimizer.cpp:31-107]()

### Partition Combination

The `partitionsCombine` function combines partitions when possible to reduce the total number of partitions:

1. If a partition has only one successor partition
2. If combining them doesn't violate memory constraints
3. Combine them into a single partition

Sources: [lib/Partitioner/PartitionerOptimizer.cpp:109-161]()

## Validation

After partitioning, several validation checks are performed:

1. **Memory Validation**: Ensure each partition fits within device memory limits
2. **Logical Device Validation**: Ensure the number of logical devices doesn't exceed physical devices
3. **Resource Validation**: Ensure resource usage (like input counts) is within device limits
4. **DAG Validation**: Ensure the partition DAG has no cycles and no isolated nodes

Sources: [lib/Partitioner/PartitionerValidation.cpp:22-161]()

## Example Usage

To use the Partitioning System, you typically:

1. Create a `Partitioner` with your module and device information
2. Select a partitioning strategy via the `partition` method
3. Process the resulting DAG structure for execution

```cpp
// Create a partitioner with your module and device information
Partitioner partitioner(module, deviceInfo);

// Create a compilation context
CompilationContext cctx;

// Partition the module
Expected<DAGListTy> partitions = partitioner.partition(cctx);

// Check for errors
if (ERR_TO_BOOL(partitions.takeError())) {
    // Handle error
    return;
}

// Process the partitions for execution
for (const auto &dag : partitions.get()) {
    // Work with the DAG
}
```

Sources: [tests/unittests/PartitionerTest.cpp:339-342](). [tests/unittests/PartitionerTest.cpp:430-433]()

---

# Page: Quantization

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/fr2en.cpp](examples/fr2en.cpp)
- [include/glow/Quantization/Base/Base.h](include/glow/Quantization/Base/Base.h)
- [include/glow/Quantization/Quantization.h](include/glow/Quantization/Quantization.h)
- [lib/Quantization/Base/Base.cpp](lib/Quantization/Base/Base.cpp)
- [lib/Quantization/Quantization.cpp](lib/Quantization/Quantization.cpp)
- [tests/unittests/MLTest.cpp](tests/unittests/MLTest.cpp)
- [tests/unittests/QuantizationTest.cpp](tests/unittests/QuantizationTest.cpp)
- [tools/loader/ImageClassifier.cpp](tools/loader/ImageClassifier.cpp)
- [tools/loader/Loader.cpp](tools/loader/Loader.cpp)
- [tools/loader/Loader.h](tools/loader/Loader.h)
- [tools/loader/ModelRunner.cpp](tools/loader/ModelRunner.cpp)
- [tools/loader/TextTranslator.cpp](tools/loader/TextTranslator.cpp)

</details>



This document describes Glow's neural network quantization system, which allows converting models from floating-point to fixed-point (integer) representation for improved performance and reduced memory usage. For general information about the Glow compiler, see [Overview](#1). For tensor representation, see [Tensor System](#2.2).

## Introduction

Quantization in Glow converts neural network models from floating-point (typically 32-bit) to fixed-point (typically 8-bit) representation. This conversion significantly reduces memory requirements and computational complexity while maintaining reasonable accuracy. The quantization process involves:

1. Profiling the model with representative data to gather statistics
2. Computing quantization parameters based on those statistics
3. Converting the model to use quantized operators instead of floating-point ones
4. Applying optimizations specific to quantized computation

```mermaid
flowchart TD
    subgraph "Quantization Process"
        direction LR
        FPModel["Floating-point Model"] --> Profiling["Profile Execution"]
        Profiling --> ParamGen["Quantization Parameter Generation"]
        ParamGen --> Conversion["Convert to Quantized Model"]
        Conversion --> Optimizations["Quantized-specific Optimizations"]
        Optimizations --> IntModel["Fixed-point Model"]
    end
    
    subgraph "Performance Benefits"
        direction LR
        IntModel --> ReducedMemory["4x Memory Reduction"]
        IntModel --> SpeedUp["2-4x Inference Speedup"]
        IntModel --> EnergyEfficiency["Improved Energy Efficiency"]
    end
```

Sources:
- [lib/Quantization/Quantization.cpp:53-110](lib/Quantization/Quantization.cpp:53-110)
- [include/glow/Quantization/Base/Base.h:207-307](include/glow/Quantization/Base/Base.h:207-307)

## Quantization Fundamentals

### Quantization Parameters

At the core of Glow's quantization system are two fundamental parameters:
- **Scale (S)**: Defines the step size between adjacent quantized values
- **Offset (O)**: Defines the zero point in the quantized space

The conversion between floating-point and quantized values follows these equations:
- Quantization: `quantized = round(float / scale) + offset`
- Dequantization: `float = (quantized - offset) * scale`

These parameters are stored in `TensorQuantizationParams` structures and computed during the quantization process.

### Quantization Schemas

Glow supports multiple quantization schemas that control how scale and offset parameters are determined:

| Schema | Description |
|--------|-------------|
| **Asymmetric** | General case where offset can be any value, resulting in potentially asymmetric quantization ranges |
| **Symmetric** | Range is centered around 0, forcing the offset to be 0 |
| **SymmetricWithUnsigned** | Range is centered around 0 with offset at minimum value of quantized type, enabling unsigned types |
| **SymmetricWithPower2Scale** | Range is centered at 0 with scale value being a power of 2 for more efficient computation |

```mermaid
flowchart TD
    subgraph "Quantization Schema Selection"
        direction TB
        Input["Tensor Data Range"] --> Decision{"Schema?"}
        Decision -->|"Asymmetric"| Asymmetric["Full Range Utilization\n(Default)"]
        Decision -->|"Symmetric"| Symmetric["Zero-centered Range\nOffset = 0"]
        Decision -->|"SymmetricWithUnsigned"| SymUnsigned["Zero-centered Range\nOffset = qmin"]
        Decision -->|"SymmetricWithPower2Scale"| SymPow2["Zero-centered Range\nScale = 2^n"]
    end
```

Sources:
- [include/glow/Quantization/Base/Base.h:60-63](include/glow/Quantization/Base/Base.h:60-63)
- [include/glow/Quantization/Base/Base.h:217-236](include/glow/Quantization/Base/Base.h:217-236)
- [lib/Quantization/Base/Base.cpp:234-347](lib/Quantization/Base/Base.cpp:234-347)

### Calibration Methods

Calibration adjusts quantization parameters to better represent the typical distribution of values:

| Calibration Method | Description |
|--------------------|-------------|
| **None** | Uses raw min/max values from profiling without adjustment |
| **KLMinimization** | Uses Kullback-Leibler divergence to minimize information loss when narrowing the dynamic range |

KL minimization often provides better accuracy by focusing the quantization range on the most frequently occurring values, even if it means clipping outliers.

Sources:
- [include/glow/Quantization/Base/Base.h:240-248](include/glow/Quantization/Base/Base.h:240-248)
- [tests/unittests/QuantizationTest.cpp:106-133](tests/unittests/QuantizationTest.cpp:106-133)

## Quantization Process

```mermaid
flowchart TD
    subgraph "Detailed Quantization Flow"
        direction TB
        Model["Original FP32 Model"] --> Profiling["Profile Model\n(collect min/max/histograms)"]
        Profiling --> NodeProfInfo["NodeProfilingInfo\nFor each tensor"]
        NodeProfInfo --> ComputeParams["Compute Quantization Parameters\n(scale, offset)"]
        ComputeParams --> NodeQuantInfo["NodeQuantizationInfo\nFor each tensor"]
        NodeQuantInfo --> FunctionQuantizer["Function Quantizer\nTransform graph"]
        FunctionQuantizer --> SpecializedOps["Specialized Quantized Ops\n(e.g., RowwiseQuantizedFC)"]
        FunctionQuantizer --> LookupTables["Int Lookup Tables\n(for non-linear functions)"]
        SpecializedOps --> QuantizedModel["Quantized Model"]
        LookupTables --> QuantizedModel
    end
```

Sources:
- [lib/Quantization/Quantization.cpp:42-54](lib/Quantization/Quantization.cpp:42-54)
- [lib/Quantization/Quantization.cpp:586-618](lib/Quantization/Quantization.cpp:586-618)

### 1. Profiling

The first step is to profile the model with representative data to collect statistics about the distribution of activation values:

1. The model is run in a special profiling mode to collect min/max values and histograms
2. Statistics are collected for each tensor in the network
3. These statistics are stored in `NodeProfilingInfo` objects
4. Profiling information can be saved to a file (YAML format) for later use

```cpp
std::vector<NodeProfilingInfo> generateNodeProfilingInfos(
    PlaceholderBindings &bindings, 
    const Function *F,
    const LoweredInfoMap &loweredMap = {});
```

Sources:
- [lib/Quantization/Quantization.cpp:42-54](lib/Quantization/Quantization.cpp:42-54)
- [examples/fr2en.cpp:407-412](examples/fr2en.cpp:407-412)

### 2. Computing Quantization Parameters

Once profiling data is collected, quantization parameters are computed for each tensor:

1. For each node in the graph, scale and offset are calculated based on:
   - Min/max values and histograms from profiling
   - Selected quantization schema (Asymmetric, Symmetric, etc.)
   - Calibration method (None or KLMinimization)
2. Special handling is applied for certain node types:
   - Bias inputs to Convolution and FullyConnected nodes get precision specialization
   - Parameters can be determined for the entire tensor or per row/channel

```cpp
std::vector<NodeQuantizationInfo> generateNodeQuantizationInfos(
    Function *F,
    const QuantizationConfiguration &quantConfig,
    const LoweredInfoMap &loweredMap = {});
```

Sources:
- [lib/Quantization/Quantization.cpp:50-54](lib/Quantization/Quantization.cpp:50-54)
- [lib/Quantization/Base/Base.cpp:79-95](lib/Quantization/Base/Base.cpp:79-95)

### 3. Quantizing the Function

The `quantizeFunction` method transforms the original floating-point function to use quantized computation:

1. Creates a `FunctionQuantizer` with the quantization parameters
2. Converts operations to their quantized equivalents where possible
3. Inserts quantize/dequantize nodes where necessary
4. Handles special cases for various node types
5. Applies various optimizations specific to quantized computation

```cpp
void quantizeFunction(
    Function *F, 
    const QuantizationConfiguration &quantConfig,
    const Backend &B, 
    const LoweredInfoMap &loweredMap = {},
    const KindSet &doNotQuantizeKinds = {});
```

Sources:
- [lib/Quantization/Quantization.cpp:586-618](lib/Quantization/Quantization.cpp:586-618)
- [lib/Quantization/Quantization.cpp:178-179](lib/Quantization/Quantization.cpp:178-179)

### 4. Special Optimizations

After the basic quantization process, several specialized optimizations can be applied:

#### Rowwise Quantization

For specific operators like FullyConnected, rowwise quantization stores a separate scale/offset for each row of weights:

```mermaid
flowchart TD
    subgraph "Rowwise Quantization"
        direction TB
        FC["FullyConnected Node"] -->|"Quantize"| RWQFC["RowwiseQuantizedFullyConnected"]
        Weights["Float Weights\n(M×N)"] -->|"Quantize per row"| QWeights["Int8 Weights\n(M×N)"]
        Weights -->|"Compute per row"| Scales["M scales"]
        Weights -->|"Compute per row"| Offsets["M offsets"]
        QWeights --> RWQFC
        Scales --> RWQFC
        Offsets --> RWQFC
        Input["Quantized Input"] --> RWQFC
        Bias["Quantized Bias"] --> RWQFC
        RWQFC --> Output["Quantized Output"]
    end
```

Sources:
- [lib/Quantization/Quantization.cpp:622-758](lib/Quantization/Quantization.cpp:622-758)

#### Channelwise Quantization

Similar to rowwise quantization, but for Conv operators, with per-output-channel quantization:

```mermaid
flowchart TD
    subgraph "Channelwise Quantization"
        direction TB
        Conv["Convolution Node"] -->|"Quantize"| CWQConv["ChannelwiseQuantizedConvolution"]
        Filters["Float Filters"] -->|"Quantize per channel"| QFilters["Int8 Filters"]
        Filters -->|"Compute per channel"| Scales["Channel scales"]
        Filters -->|"Compute per channel"| Offsets["Channel offsets"]
        QFilters --> CWQConv
        Scales --> CWQConv
        Offsets --> CWQConv
        Input["Quantized Input"] --> CWQConv
        Bias["Quantized Bias"] --> CWQConv
        CWQConv --> Output["Quantized Output"]
    end
```

Sources:
- [lib/Quantization/Quantization.cpp:762-876](lib/Quantization/Quantization.cpp:762-876)

#### Lookup Tables for Non-Linear Functions

For operations like Sigmoid, Tanh, Log, and Exp, which are non-linear and complex to compute in integer arithmetic, Glow uses integer lookup tables:

```cpp
Node *replaceQuantizedLogWithLookupTable(Function &F, const LogNode &LN);
Node *replaceQuantizedExpWithLookupTable(Function &F, const ExpNode &EN);
Node *replaceQuantizedTanhWithLookupTable(Function &F, const TanhNode &TN);
Node *replaceQuantizedSigmoidWithLookupTable(Function &F, const SigmoidNode &SN);
```

Sources:
- [include/glow/Quantization/Quantization.h:68-87](include/glow/Quantization/Quantization.h:68-87)
- [lib/Quantization/Quantization.cpp:480-510](lib/Quantization/Quantization.cpp:480-510)

## Quantization Configuration

Glow's quantization system is configured through the `QuantizationConfiguration` struct, which includes:

```cpp
struct QuantizationConfiguration {
  // Profiling information for nodes
  std::vector<NodeProfilingInfo> infos{};
  
  // Hash of the original graph for verification
  llvm::hash_code graphPreLowerHash{0};
  
  // Whether to check the graph hash during quantization
  bool checkGraphPreLowerHash{false};
  
  // Quantization precision (Int8QTy, Int16QTy, etc.)
  ElemKind precision{ElemKind::Int8QTy};
  
  // Quantization schema
  Schema schema{Schema::Asymmetric};
  
  // Calibration method
  Calibration calibration{Calibration::None};
  
  // Whether to enable the calibration for constant weights
  bool calibrateConstants{false};
  
  // Whether to use rowwise quantization
  bool enableRowwise{false};
  
  // Whether to use channelwise quantization
  bool enableChannelwise{false};
  
  // New name for the quantized function
  std::string newFuncName{""};
  
  // If true, abort if any node can't be quantized
  bool assertAllNodesQuantized{false};
  
  // Precision used for bias quantization (usually Int32QTy)
  ElemKind precisionBias{ElemKind::Int32QTy};
  
  // If true, don't quantize FC bias inputs
  bool skipQuantizeFCBias{false};
};
```

Sources:
- [include/glow/Quantization/Base/Base.h:256-307](include/glow/Quantization/Base/Base.h:256-307)
- [tools/loader/Loader.cpp:616-634](tools/loader/Loader.cpp:616-634)

## Command-Line Interface

The Glow loader framework provides several command-line options for controlling quantization:

| Option | Description |
|--------|-------------|
| `--dump-profile=<file>` | Perform profiling and dump results to file |
| `--load-profile=<file>` | Load profiling information and quantize model |
| `--quantization-schema=<schema>` | Set the quantization schema (asymmetric, symmetric, etc.) |
| `--quantization-precision=<precision>` | Set the quantization precision (Int8, Int16) |
| `--quantization-precision-bias=<precision>` | Set the quantization precision for bias (Int8, Int16, Int32) |
| `--enable-rowwise` | Enable rowwise quantization for FullyConnected nodes |
| `--enable-channelwise` | Enable channelwise quantization for Convolution nodes |
| `--assert-all-nodes-quantized` | Abort if any node can't be quantized |
| `--num-histogram-bins=<N>` | Number of bins for histogram during profiling |
| `--quantization-calibration=<method>` | Set the calibration method (none, KL) |
| `--calibrate-constants` | Enable calibration for constant weights |

Sources:
- [tools/loader/Loader.cpp:69-146](tools/loader/Loader.cpp:69-146)
- [tools/loader/Loader.cpp:616-634](tools/loader/Loader.cpp:616-634)

## Usage Example

The following shows a typical quantization workflow in Glow:

```mermaid
flowchart TD
    subgraph "Quantization Workflow"
        direction TB
        LoadModel["Load Model"] --> Profile["Profile Model\n--dump-profile=profile.yaml"]
        Profile --> Quantize["Quantize Model\n--load-profile=profile.yaml"]
        Quantize --> RowChannel{"Need per-row/channel?"}
        RowChannel -->|"Yes"| EnableSpecial["Enable specialized quantization\n--enable-rowwise\n--enable-channelwise"]
        RowChannel -->|"No"| RunInference["Run Inference"]
        EnableSpecial --> RunInference
    end
```

A simple example for quantizing a model:

1. **Profiling Phase:**
   ```bash
   ./image-classifier model.onnx -image-mode=0to1 -dump-profile=profile.yaml 
   ```

2. **Quantization Phase:**
   ```bash
   ./image-classifier model.onnx -image-mode=0to1 -load-profile=profile.yaml \
       -quantization-schema=symmetric_with_uint8 -enable-rowwise
   ```

Sources:
- [tools/loader/Loader.cpp:637-683](tools/loader/Loader.cpp:637-683)
- [examples/fr2en.cpp:407-412](examples/fr2en.cpp:407-412)

## Quantization System Architecture

The following diagram shows the key components of Glow's quantization system and their relationships:

```mermaid
classDiagram
    class NodeProfilingInfo {
        +string nodeOutputName_
        +TensorProfilingParams tensorProfilingParams_
        +float min()
        +float max()
        +vector~float~ histogram()
    }
    
    class NodeQuantizationInfo {
        +string nodeOutputName_
        +TensorQuantizationParams tensorQuantizationParams_
        +float scale()
        +int32_t offset()
    }
    
    class TensorProfilingParams {
        +float min
        +float max
        +vector~float~ histogram
    }
    
    class TensorQuantizationParams {
        +float scale
        +int32_t offset
    }
    
    class QuantizationConfiguration {
        +vector~NodeProfilingInfo~ infos
        +ElemKind precision
        +Schema schema
        +Calibration calibration
        +bool enableRowwise
        +bool enableChannelwise
    }
    
    class FunctionQuantizer {
        -Module& mod_
        -Backend& B_
        -Schema schema_
        -ElemKind quantizationPrecision_
        -map nodeToTQP_
        +quantize()
        +enableRowwise()
        +enableChannelwise()
    }
    
    NodeProfilingInfo --> TensorProfilingParams
    NodeQuantizationInfo --> TensorQuantizationParams
    FunctionQuantizer --> QuantizationConfiguration
    QuantizationConfiguration --> NodeProfilingInfo
```

Sources:
- [include/glow/Quantization/Base/Base.h:38-119](include/glow/Quantization/Base/Base.h:38-119)
- [lib/Quantization/Quantization.cpp:55-585](lib/Quantization/Quantization.cpp:55-585)

## Conclusion

Glow's quantization system provides a comprehensive framework for converting neural networks from floating-point to fixed-point representation, offering significant benefits in terms of memory usage and computational efficiency. The system supports various quantization schemas, calibration methods, and specialized optimizations like rowwise and channelwise quantization.

The quantization process involves profiling the model to collect statistics, computing optimal quantization parameters, and transforming the function to use quantized operations. The system is highly configurable through both programmatic APIs and command-line options, making it flexible for different use cases.

Sources:
- [lib/Quantization/Quantization.cpp:56-66](lib/Quantization/Quantization.cpp:56-66)
- [tools/loader/Loader.cpp:616-634](tools/loader/Loader.cpp:616-634)

---

# Page: Quantization Configuration

# Quantization Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/fr2en.cpp](examples/fr2en.cpp)
- [include/glow/Quantization/Base/Base.h](include/glow/Quantization/Base/Base.h)
- [include/glow/Quantization/Quantization.h](include/glow/Quantization/Quantization.h)
- [lib/Quantization/Base/Base.cpp](lib/Quantization/Base/Base.cpp)
- [lib/Quantization/Quantization.cpp](lib/Quantization/Quantization.cpp)
- [tests/unittests/MLTest.cpp](tests/unittests/MLTest.cpp)
- [tests/unittests/QuantizationTest.cpp](tests/unittests/QuantizationTest.cpp)
- [tools/loader/ImageClassifier.cpp](tools/loader/ImageClassifier.cpp)
- [tools/loader/Loader.cpp](tools/loader/Loader.cpp)
- [tools/loader/Loader.h](tools/loader/Loader.h)
- [tools/loader/ModelRunner.cpp](tools/loader/ModelRunner.cpp)
- [tools/loader/TextTranslator.cpp](tools/loader/TextTranslator.cpp)

</details>



This page describes how to configure the quantization process in Glow. Quantization is a technique that reduces the precision of model weights and activations from floating-point to integer representations, resulting in smaller model size and faster inference, particularly on hardware with dedicated support for integer operations. For information about the general quantization process, see [Quantization](#7). For details on calibration and profiling techniques used during quantization, see [Calibration and Profiling](#7.2).

## Quantization Configuration Structure

The core of Glow's quantization system is the `QuantizationConfiguration` structure, which contains all parameters that control how the quantization is performed.

```mermaid
classDiagram
    class QuantizationConfiguration {
        vector~NodeProfilingInfo~ infos
        llvm::hash_code graphPreLowerHash
        bool checkGraphPreLowerHash
        ElemKind precision
        Schema schema
        Calibration calibration
        bool calibrateConstants
        bool enableRowwise
        bool enableChannelwise
        string newFuncName
        bool assertAllNodesQuantized
        ElemKind precisionBias
        bool skipQuantizeFCBias
    }
    
    class Schema {
        <<enumeration>>
        Asymmetric
        Symmetric
        SymmetricWithUnsigned
        SymmetricWithPower2Scale
    }
    
    class Calibration {
        <<enumeration>>
        None
        KLMinimization
    }
    
    class ElemKind {
        <<enumeration>>
        Int8QTy
        Int16QTy
        Int32QTy
        ...
    }
    
    QuantizationConfiguration --> Schema
    QuantizationConfiguration --> Calibration
    QuantizationConfiguration --> ElemKind
```

Sources: [include/glow/Quantization/Base/Base.h:256-307](), [lib/Quantization/Quantization.cpp:586-617]()

## Core Parameters

### Precision

The `precision` parameter determines the bit-width of the quantized values:

| Precision | Description | Typical Use Case |
|-----------|-------------|------------------|
| `Int8QTy`   | 8-bit signed integers | General model quantization |
| `Int16QTy`  | 16-bit signed integers | When higher precision is required |
| `Int32QTy`  | 32-bit signed integers | Usually only for bias terms |

The `precisionBias` parameter allows specialized quantization for bias tensors in Convolution and FullyConnected operations. By default, bias values use 32-bit precision (`Int32QTy`) to preserve accuracy.

Sources: [include/glow/Quantization/Base/Base.h:271-273](), [include/glow/Quantization/Base/Base.h:298-300](), [tools/loader/Loader.cpp:110-128]()

### Quantization Schema

The `schema` parameter defines how floating-point values are mapped to integer values:

| Schema | Description |
|--------|-------------|
| `Asymmetric` | Uses full range of quantized type with arbitrary zero point |
| `Symmetric` | Range is symmetric around zero, may waste representational capacity |
| `SymmetricWithUnsigned` | Uses unsigned range for data that is known to be non-negative |
| `SymmetricWithPower2Scale` | Uses power-of-2 scale factors for more efficient computation |

```mermaid
graph LR
    FloatValue["Float Value"]
    IntValue["Integer Value"]
    
    subgraph "Quantization Formula"
        direction TB
        Formula["int_val = round(float_val / scale) + offset"]
    end
    
    FloatValue --> Formula
    Formula --> IntValue
    
    subgraph "Schema Effects"
        direction TB
        Asymmetric["Asymmetric: Any scale, any offset"]
        Symmetric["Symmetric: Any scale, offset = 0"]
        SymUnsigned["SymmetricWithUnsigned: Any scale, offset adjusted for unsigned range"]
        SymPower2["SymmetricWithPower2Scale: scale = 2^n, offset = 0"]
    end
```

Sources: [include/glow/Quantization/Base/Base.h:217-236](), [tools/loader/Loader.cpp:76-91]()

### Calibration

The `calibration` parameter controls how the dynamic range of values is determined:

| Calibration Mode | Description |
|-----------------|-------------|
| `None` | Uses raw min/max from profiling data, may be sensitive to outliers |
| `KLMinimization` | Uses Kullback-Leibler divergence to find optimal range, better handling of outliers |

Setting `calibrateConstants` to `true` enables calibration for constant weights, which may improve accuracy but adds overhead to the quantization process.

Sources: [include/glow/Quantization/Base/Base.h:240-248](), [tools/loader/Loader.cpp:93-108](), [lib/Quantization/Base/Base.cpp:632-644]()

## Advanced Quantization Techniques

### Rowwise Quantization

When `enableRowwise` is set to `true`, applicable FullyConnected nodes are converted to a specialized `RowwiseQuantizedFullyConnectedNode`. This allows each row of weights to have its own scale and offset, resulting in higher accuracy.

```mermaid
graph TD
    FC["FullyConnectedNode"]
    RQ["RowwiseQuantizedFullyConnectedNode"]
    
    Input["Float Input"] --> QInput["Quantized Input"]
    Weights["Float Weights"] --> |"Row-by-row quantization"| QWeights["Quantized Weights + scales + offsets"]
    Bias["Float Bias"] --> QBias["Quantized Bias"]
    
    QInput --> RQ
    QWeights --> RQ
    QBias --> RQ
    
    RQ --> Output["Output"]
    
    FC -.-> |"Conversion"| RQ
```

Sources: [lib/Quantization/Quantization.cpp:622-757]()

### Channelwise Quantization

When `enableChannelwise` is set to `true`, applicable Convolution nodes are converted to a specialized `ChannelwiseQuantizedConvolutionNode`. This allows each output channel to have its own scale and offset for weights, improving accuracy for convolutional networks.

```mermaid
graph TD
    Conv["ConvolutionNode"]
    CQ["ChannelwiseQuantizedConvolutionNode"]
    
    Input["Float Input"] --> QInput["Quantized Input"]
    Filter["Float Filter"] --> |"Channel-wise quantization"| QFilter["Quantized Filter + scales + offsets"]
    Bias["Float Bias"] --> |"Channel-wise quantization"| QBias["Quantized Bias + scales + offsets"]
    
    QInput --> CQ
    QFilter --> CQ
    QBias --> CQ
    
    CQ --> Output["Output"]
    
    Conv -.-> |"Conversion"| CQ
```

Sources: [lib/Quantization/Quantization.cpp:762-839]()

## Quantization Workflow

The following diagram shows how the quantization configuration fits into the overall quantization workflow in Glow:

```mermaid
flowchart TD
    FC["Float Computation Model"]
    Prof["Profile Network"]
    QC["Configure Quantization"]
    QT["Quantize Tensors"]
    QN["Quantize Nodes"]
    QM["Quantized Model"]
    
    FC --> Prof
    Prof --> |"NodeProfilingInfo"| QC
    QC --> |"QuantizationConfiguration"| QT
    QT --> QN
    QN --> QM
    
    subgraph "Quantization Configuration"
        Schema["Set Schema"]
        Precision["Set Precision"]
        Calibration["Set Calibration"]
        Advanced["Set Advanced Options"]
        
        Schema --> QC
        Precision --> QC
        Calibration --> QC
        Advanced --> QC
    end
```

Sources: [lib/Quantization/Quantization.cpp:42-63](), [lib/Quantization/Quantization.cpp:544-616]()

## Command-Line Configuration

Glow's command-line tools support configuring quantization through command-line options:

| Option | Description | Default |
|--------|-------------|---------|
| `--quantization-schema` | Quantization schema (asymmetric, symmetric, symmetric_with_uint8, symmetric_with_power2_scale) | asymmetric |
| `--quantization-precision` | Precision to use (Int8, Int16) | Int8 |
| `--quantization-precision-bias` | Precision for biases (Int8, Int16, Int32) | Int32 |
| `--quantization-calibration` | Calibration method (none, KL) | none |
| `--calibrate-constants` | Enable calibration for constants | false |
| `--enable-rowwise` | Enable rowwise quantization for FC nodes | false |
| `--enable-channelwise` | Enable channelwise quantization for Conv nodes | false |
| `--assert-all-nodes-quantized` | Abort if any node can't be quantized | false |

Example usage:
```bash
./image-classifier image.png -model=resnet50.onnx -load-profile=profile.yaml \
                   -quantization-schema=symmetric -quantization-precision=Int8 \
                   -enable-rowwise -enable-channelwise
```

Sources: [tools/loader/Loader.cpp:76-142](), [tools/loader/Loader.cpp:617-634]()

## How Quantization Configuration Affects the Process

The following diagram shows the relationship between quantization configuration parameters and the quantization process:

```mermaid
flowchart TD
    subgraph "Profiling Phase"
        RunModel["Run model with sample data"]
        CollectStats["Collect min/max/histogram stats"]
        SaveProfile["Save profile.yaml"]
    end
    
    subgraph "Quantization Phase"
        LoadProfile["Load profile.yaml"]
        ApplySchema["Apply quantization schema"]
        ApplyCalibration["Apply calibration (if enabled)"]
        QuantTensors["Quantize tensors with computed parameters"]
        ConvertNodes["Convert nodes to quantized versions"]
        SpecialConversions["Apply special conversions (rowwise/channelwise)"]
    end
    
    RunModel --> CollectStats
    CollectStats --> SaveProfile
    
    SaveProfile --> LoadProfile
    LoadProfile --> ApplySchema
    ApplySchema --> ApplyCalibration
    ApplyCalibration --> QuantTensors
    QuantTensors --> ConvertNodes
    ConvertNodes --> SpecialConversions
    
    subgraph "Configuration Impact"
        Schema["schema affects how scale/offset are calculated"]
        Precision["precision determines integer type used"]
        Calibration["calibration determines range calculation"]
        AdvancedOpts["enableRowwise/enableChannelwise enable specialized nodes"]
    end
    
    Schema --> ApplySchema
    Precision --> QuantTensors
    Calibration --> ApplyCalibration
    AdvancedOpts --> SpecialConversions
```

Sources: [lib/Quantization/Quantization.cpp:55-63](), [lib/Quantization/Base/Base.cpp:294-315]()

## Creating a Quantization Configuration

There are two main ways to create a quantization configuration:

1. **Programmatic Creation**: Create a `QuantizationConfiguration` object directly in code
   ```cpp
   quantization::QuantizationConfiguration quantConfig;
   quantConfig.precision = ElemKind::Int8QTy;
   quantConfig.schema = quantization::Schema::Symmetric;
   quantConfig.enableRowwise = true;
   ```

2. **From Command-Line Arguments**: Use the Loader's helper method
   ```cpp
   auto quantConfig = loader.getQuantizationConfiguration();
   ```

Sources: [tools/loader/Loader.cpp:616-634](), [examples/fr2en.cpp:161-167]()

## Practical Considerations

When setting up quantization configuration, consider the following:

1. **Precision trade-offs**: `Int8QTy` provides 4x memory reduction compared to `Float32` but may lose accuracy; use `Int16QTy` for better accuracy at the cost of less memory reduction.

2. **Schema selection**: 
   - `Asymmetric`: Best for general use cases with arbitrary data distributions
   - `Symmetric`: Better when zero-point calculations are expensive
   - `SymmetricWithUnsigned`: Optimized for non-negative data (e.g., ReLU activations)
   - `SymmetricWithPower2Scale`: Best for hardware with efficient power-of-2 scaling

3. **Calibration mode**: 
   - `None`: Faster quantization, but may perform poorly with outliers
   - `KLMinimization`: Better handling of outliers, but requires more computation

4. **Specialized quantization**:
   - `enableRowwise`: Improves accuracy for FullyConnected layers with varying distributions across rows
   - `enableChannelwise`: Improves accuracy for Convolution layers with varying distributions across channels

5. **assertAllNodesQuantized**: Enable during development to identify nodes that can't be quantized, disable in production to fallback to float operations where needed.

Sources: [tests/unittests/QuantizationTest.cpp:336-442](), [lib/Quantization/Quantization.cpp:197-267]()

---

# Page: Calibration and Profiling

# Calibration and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/fr2en.cpp](examples/fr2en.cpp)
- [include/glow/Quantization/Base/Base.h](include/glow/Quantization/Base/Base.h)
- [include/glow/Quantization/Quantization.h](include/glow/Quantization/Quantization.h)
- [lib/Quantization/Base/Base.cpp](lib/Quantization/Base/Base.cpp)
- [lib/Quantization/Quantization.cpp](lib/Quantization/Quantization.cpp)
- [tests/unittests/MLTest.cpp](tests/unittests/MLTest.cpp)
- [tests/unittests/QuantizationTest.cpp](tests/unittests/QuantizationTest.cpp)
- [tools/loader/ImageClassifier.cpp](tools/loader/ImageClassifier.cpp)
- [tools/loader/Loader.cpp](tools/loader/Loader.cpp)
- [tools/loader/Loader.h](tools/loader/Loader.h)
- [tools/loader/ModelRunner.cpp](tools/loader/ModelRunner.cpp)
- [tools/loader/TextTranslator.cpp](tools/loader/TextTranslator.cpp)

</details>



This document explains the calibration and profiling system in Glow, which are essential components of the quantization workflow. Profiling collects runtime statistics about tensor values to inform quantization parameters, while calibration adjusts these statistics to improve quantization accuracy. For information about the overall quantization system, see [Quantization](#7).

## Overview of Profiling and Calibration

In the context of neural network quantization, profiling and calibration are critical steps to achieve high-accuracy quantized models. Glow implements a comprehensive workflow for both operations.

```mermaid
flowchart TD
    subgraph "Quantization Workflow"
        direction TB
        A["Float Model"] --> B["Profiling"]
        B --> C["Profile Data\n(min/max/histogram)"]
        C --> D["Calibration\n(Optional)"]
        D --> E["Quantization Parameters\n(scale/offset)"]
        E --> F["Quantized Model"]
    end
```

Sources: [include/glow/Quantization/Base/Base.h:205-307](], [lib/Quantization/Base/Base.cpp:17-42](]

## Profiling

Profiling records statistics about tensor values during model execution, which are essential for determining appropriate quantization parameters.

### Profiling Data Structures

Glow uses several data structures to store profiling information:

```mermaid
classDiagram
    class TensorProfilingParams {
        +float min
        +float max
        +vector<float> histogram
    }
    
    class NodeProfilingInfo {
        +string nodeOutputName_
        +TensorProfilingParams tensorProfilingParams_
        +float min()
        +float max()
        +vector<float> histogram()
    }
    
    class ProfilingConfiguration {
        +unsigned numHistogramBins
    }
    
    NodeProfilingInfo --> TensorProfilingParams
```

Sources: [include/glow/Quantization/Base/Base.h:38-104](], [include/glow/Quantization/Base/Base.h:248-254](]

### Profiling Workflow

The profiling process works as follows:

1. Initialize the network for profiling mode
2. Execute the network with representative inputs
3. Collect min/max values and histogram data for each tensor
4. Serialize the profiling information to disk (optional)

```mermaid
flowchart TD
    A["Initialize Network\nfor Profiling"] --> B["Run Network with\nRepresentative Data"]
    B --> C["Collect Min/Max Values\nand Histograms"]
    C --> D["Generate NodeProfilingInfo"]
    D --> E["Serialize Profiling Data\n(Optional)"]
    
    G["Command Line Options"] --> A
    G -- "-dump-profile=filename.yaml" --> E
    G -- "-num-histogram-bins=N" --> A
```

Sources: [lib/Quantization/Quantization.cpp:43-62](], [examples/fr2en.cpp:407-412](], [tools/loader/Loader.cpp:669-679](]

## Calibration

Calibration takes profiling data and refines it to improve quantization accuracy. This is particularly important for networks with outliers or non-uniform distributions.

### Calibration Methods

Glow supports the following calibration methods:

| Method | Description | Use Case |
|--------|-------------|----------|
| None | Uses raw min/max from profiling | General use when distribution is well-behaved |
| KL Minimization | Minimizes KL divergence between float and quantized distributions | When outliers would skew the quantization range |

Sources: [include/glow/Quantization/Base/Base.h:240-248](], [tools/loader/Loader.cpp:93-102](]

### Kullback-Leibler Divergence Minimization

KL divergence minimization is a statistical approach that finds the optimal quantization range by minimizing the information loss between the original floating-point distribution and the quantized distribution.

```mermaid
flowchart TD
    A["Profiling Data\n(min/max/histogram)"] --> B["Rescale Histogram\nto Candidate Ranges"]
    B --> C["Calculate KL Divergence\nfor Each Range"]
    C --> D["Select Range with\nMinimum KL Divergence"]
    D --> E["Updated Quantization Range"]
```

Sources: [tests/unittests/QuantizationTest.cpp:118-133](], [lib/Quantization/Base/Calibration.cpp](]

## Integration with Command Line Tools

Glow's command-line tools provide convenient options for profiling and calibration:

```mermaid
flowchart LR
    A["Input Model"] --> B["Loader"]
    
    subgraph "Command Line Options"
        C1["-dump-profile=file.yaml"] --> B
        C2["-load-profile=file.yaml"] --> B
        C3["-quantization-calibration=KL"] --> B
        C4["-num-histogram-bins=N"] --> B
    end
    
    B --> D["Profiling Mode"] 
    B --> E["Quantization Mode"]
    D --> F["Profile YAML File"]
    F --> E
    E --> G["Quantized Model"]
```

Sources: [tools/loader/Loader.cpp:69-102](], [tools/loader/Loader.cpp:233-239](]

### Command Line Options

The following are key command-line options for profiling and calibration:

| Option | Description |
|--------|-------------|
| `-dump-profile=file.yaml` | Run in profiling mode and save data to file |
| `-load-profile=file.yaml` | Load profiling data for quantization |
| `-quantization-calibration=KL` | Use KL minimization for calibration |
| `-num-histogram-bins=N` | Number of bins for histogram collection |
| `-calibrate-constants` | Apply calibration to constant weights |

Sources: [tools/loader/Loader.cpp:69-108](]

## Implementation Details

### Profile Generation

The function `generateNodeProfilingInfos` examines the bindings after network execution to collect profiling information for each node in the network:

```mermaid
flowchart TD
    A["Function Execution\nwith Representative Data"] --> B["PlaceholderBindings\nwith Runtime Values"]
    B --> C["generateNodeProfilingInfos()"]
    C --> D["Vector of NodeProfilingInfo"]
    D --> E["Serialize to YAML"]
```

Sources: [include/glow/Quantization/Quantization.h:42-44](], [examples/fr2en.cpp:407-412](]

### Histogram Collection and Analysis

Histograms provide more detailed information about value distributions than simple min/max ranges:

```mermaid
flowchart TD
    A["Tensor Values"] --> B["Create Histogram\nwith N Bins"]
    B --> C["Calculate Bin Frequencies"]
    C --> D["Store in TensorProfilingParams"]
    D --> E["Use for KL Minimization\nor Other Analysis"]
```

Sources: [lib/Quantization/Base/Base.cpp:27-42](], [tests/unittests/QuantizationTest.cpp:118-133](]

### Quantization Parameter Calculation

After profiling and optional calibration, quantization parameters (scale and offset) are calculated for each tensor:

```mermaid
flowchart LR
    A["NodeProfilingInfo\n(min/max/histogram)"] --> B["chooseQuantizationParams()"]
    C["Quantization Schema\n(Asymmetric/Symmetric)"] --> B
    D["Calibration Method"] --> B
    E["Element Type\n(Int8/Int16/Int32)"] --> B
    B --> F["TensorQuantizationParams\n(scale/offset)"]
```

Sources: [lib/Quantization/Base/Base.cpp:402-649](], [tests/unittests/QuantizationTest.cpp:276-444](]

## Usage Examples

### Example: Profiling and Quantizing a Translation Model

```mermaid
flowchart TD
    A["fr2en Translation Model"] --> B["Profile Model with\nSample Sentences"]
    B --> C["Generate Profile YAML"]
    C --> D["Load Profile and\nQuantize Model"]
    D --> E["Run Quantized Model"]
```

Sources: [examples/fr2en.cpp:407-412](], [examples/fr2en.cpp:162-166](]

### Example: Loader Command Line Usage

1. **Profile a model**:
   ```
   ./image-classifier -model=resnet50.onnx -dump-profile=profile.yaml
   ```

2. **Quantize using profile**:
   ```
   ./image-classifier -model=resnet50.onnx -load-profile=profile.yaml -quantization-calibration=KL
   ```

Sources: [tools/loader/Loader.cpp:616-625](], [tools/loader/Loader.cpp:641-668](]

## Best Practices

1. **Representative Data**: Use a dataset that's representative of production inputs for profiling.
2. **Histogram Bins**: For KL minimization calibration, use at least 1000 histogram bins for accurate results.
3. **Asymmetric vs. Symmetric**: For most neural networks, asymmetric quantization provides better accuracy.
4. **Quantizing Constants**: Enable calibration for constants (`-calibrate-constants`) for more precise weight quantization.

Sources: [tools/loader/Loader.cpp:93-102](], [tools/loader/Loader.cpp:233-239](], [tools/loader/Loader.cpp:104-108](]

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/run_coverage.sh](.circleci/run_coverage.sh)
- [.clang-format](.clang-format)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/modules/CoverageSupport.cmake](cmake/modules/CoverageSupport.cmake)
- [cmake/modules/GlowDefaults.cmake](cmake/modules/GlowDefaults.cmake)
- [cmake/modules/GlowTestSupport.cmake](cmake/modules/GlowTestSupport.cmake)
- [cmake/modules/SanitizerSupport.cmake](cmake/modules/SanitizerSupport.cmake)
- [docs/pytorch.md](docs/pytorch.md)
- [lib/Backends/Backends.cpp](lib/Backends/Backends.cpp)
- [lib/Backends/CMakeLists.txt](lib/Backends/CMakeLists.txt)
- [lib/Backends/CPU/CMakeLists.txt](lib/Backends/CPU/CMakeLists.txt)
- [lib/Backends/Interpreter/CMakeLists.txt](lib/Backends/Interpreter/CMakeLists.txt)
- [lib/Backends/Interpreter/tests/InterpreterParameterSweepTest.cpp](lib/Backends/Interpreter/tests/InterpreterParameterSweepTest.cpp)
- [lib/Backends/OpenCL/CMakeLists.txt](lib/Backends/OpenCL/CMakeLists.txt)
- [lib/Backends/OpenCL/OpenCLTensorLayout.cpp](lib/Backends/OpenCL/OpenCLTensorLayout.cpp)
- [tests/unittests/CMakeLists.txt](tests/unittests/CMakeLists.txt)
- [tests/unittests/GemmTest.cpp](tests/unittests/GemmTest.cpp)
- [tests/unittests/RecommendationSystemTest.cpp](tests/unittests/RecommendationSystemTest.cpp)
- [utils/download_datasets_and_models.py](utils/download_datasets_and_models.py)
- [utils/install_protobuf.sh](utils/install_protobuf.sh)
- [utils/scripts/gen_caffe2_model.py](utils/scripts/gen_caffe2_model.py)

</details>



This document provides a comprehensive guide for building the Glow compiler framework from source and running its test suite. It covers build configuration options, backend selection, testing frameworks, and troubleshooting common issues. For information on example networks, see [Example Networks](#8.1), and for detailed information on the testing infrastructure, see [Testing Infrastructure](#8.2).

## Prerequisites

Before building Glow, ensure you have the following software installed:

- **LLVM**: Version 7.0 or later
- **C++ Compiler**: With C++14 support
- **CMake**: Version 3.5 or later
- **Git**: For repository and submodule management
- **Required Submodules**: Initialize with `git submodule update --init --recursive`
- **Backend-Specific Dependencies**:
  - OpenCL libraries (if using OpenCL backend)
  - Protobuf (for model importing)
  - PNG library (optional, for image loading)

The build system will check for required submodules:

```bash
# Clone repository
git clone https://github.com/pytorch/glow.git
cd glow
git submodule update --init --recursive
```

Sources: [CMakeLists.txt:183-216]()

## Build System Overview

### Build Process Flow

```mermaid
flowchart TD
    Init["Initialize Repository"] --> Configure["Configure with CMake"]
    Configure --> Build["Build Glow"]
    Build --> Test["Run Tests"]
    
    subgraph "Configuration Options"
        CPU["CPU Backend\n(GLOW_WITH_CPU)"]
        LLVM["LLVM IR Codegen\n(GLOW_WITH_LLVMIRCODEGEN)"]
        OpenCL["OpenCL Backend\n(GLOW_WITH_OPENCL)"]
        NNPI["NNPI Backend\n(GLOW_WITH_NNPI)"]
        Habana["Habana Backend\n(GLOW_WITH_HABANA)"]
        BuildTests["Build Tests\n(GLOW_BUILD_TESTS)"]
        BuildExamples["Build Examples\n(GLOW_BUILD_EXAMPLES)"]
    end
    
    Configure --> CPU & LLVM & OpenCL & NNPI & Habana & BuildTests & BuildExamples
    
    subgraph "Test Types"
        Regular["Regular Tests\n(ninja check)"]
        Expensive["Expensive Tests\n(ninja check_expensive)"]
        Stress["Stress Tests\n(ninja check_expensive_stress)"]
    end
    
    Test --> Regular & Expensive & Stress
```

Sources: [CMakeLists.txt:1-39](), [CMakeLists.txt:286-296]()

## Building Glow

### Basic Build Procedure

```bash
# Create build directory
mkdir build && cd build

# Configure with default options
cmake -G Ninja ..

# Build
ninja all
```

### Build Configuration Options

Glow provides several configuration options that can be passed to CMake:

| Option | Default | Description |
|--------|---------|-------------|
| `GLOW_WITH_CPU` | ON | Build the LLVM-based JIT CPU backend |
| `GLOW_WITH_LLVMIRCODEGEN` | ON | Build the LLVM-based code generation library |
| `GLOW_WITH_OPENCL` | OFF | Build the OpenCL backend |
| `GLOW_WITH_NNPI` | OFF | Build the NNPI backend |
| `GLOW_WITH_HABANA` | OFF | Build the Habana backend |
| `GLOW_USE_PNG_IF_REQUIRED` | ON | Link with libpng if required |
| `GLOW_BUILD_EXAMPLES` | ON | Build the examples |
| `GLOW_BUILD_PYTORCH_INTEGRATION` | OFF | Build integration for PyTorch |
| `GLOW_BUILD_TESTS` | ON | Build the tests |
| `GLOW_BUILD_ONNXIFI_DYNLIB` | OFF | Build dynamic library for Onnxifi |
| `TENSOR_DIMS_32_BITS` | OFF | Use 32-bit tensor dimensions (default is 64-bit) |
| `GLOW_LIBJIT_FAST_MATH` | ON | Enable fast math for LIBJIT |
| `CMAKE_BUILD_TYPE` | Debug | Build type (Debug, Release, RelWithDebInfo) |

Sources: [CMakeLists.txt:8-21]()

### Backend System Architecture

```mermaid
classDiagram
    class Backend {
        <<interface>>
        +isOpSupported(Node*)
        +compile(Function*, BackendOptions&)
        +save(Function*, CompilationContext&)
        +createDeviceManager(DeviceConfig&)
    }
    
    class CPUBackend {
        +CPULLVMIRGen irGen
    }
    
    class OpenCLBackend {
        +OpenCLFunction createFunction(Function*)
    }
    
    class InterpreterBackend {
        +InterpreterFunction createFunction(Function*)
    }
    
    class NNPIBackend {
        +NNPIDeviceManager createDeviceManager()
    }
    
    class HabanaBackend {
        +HabanaFunction createFunction(Function*)
    }
    
    Backend <|-- CPUBackend
    Backend <|-- OpenCLBackend
    Backend <|-- InterpreterBackend
    Backend <|-- NNPIBackend
    Backend <|-- HabanaBackend
```

Sources: [lib/Backends/Backends.cpp:20-46](), [lib/Backends/CMakeLists.txt:1-39]()

### Backend-Specific Build Details

#### CPU Backend
The CPU backend uses LLVM for code generation and requires `GLOW_WITH_LLVMIRCODEGEN=ON`.

```bash
# Build with CPU backend (default)
cmake -G Ninja -DGLOW_WITH_CPU=ON ..
```

Sources: [lib/Backends/CPU/CMakeLists.txt:1-102]()

#### OpenCL Backend
The OpenCL backend requires OpenCL libraries to be installed.

```bash
# Build with OpenCL backend
cmake -G Ninja -DGLOW_WITH_OPENCL=ON ..
```

Sources: [lib/Backends/OpenCL/CMakeLists.txt:1-73]()

#### Interpreter Backend
The Interpreter backend is always built and serves as a reference implementation.

Sources: [lib/Backends/Interpreter/CMakeLists.txt:1-22]()

## Testing Glow

### Running Tests

Glow uses Google Test for its test framework. After building, you can run tests with the following commands:

```bash
# Run all regular tests
ninja check

# Run all tests including expensive tests
ninja check_expensive

# Run all tests including expensive and stress tests
ninja check_expensive_stress

# Run specific test executable
./tests/GraphTest
```

Sources: [CMakeLists.txt:277-296](), [cmake/modules/GlowTestSupport.cmake:1-109]()

### Test Organization

```mermaid
flowchart TD
    Tests["Glow Tests"]
    
    subgraph "By Type"
        Unit["Unit Tests\n(basic components)"]
        Backend["Backend Tests\n(backend specific)"]
        Integration["Integration Tests\n(end-to-end)"]
    end
    
    subgraph "By Category"
        Regular["Regular Tests\n(fast, run by default)"]
        Expensive["Expensive Tests\n(longer running)"]
        Stress["Stress Tests\n(system stress testing)"]
    end
    
    Tests --> Unit & Backend & Integration
    Tests --> Regular & Expensive & Stress
```

Sources: [tests/unittests/CMakeLists.txt:43-232](), [tests/unittests/CMakeLists.txt:492-542]()

### Backend-Specific Tests

For each backend, the following test executables are automatically generated:

- `<Backend>BackendCorrectnessTest`: Verifies correctness of backend operations
- `<Backend>BackendTest`: Tests backend-specific functionality
- `<Backend>DeviceManagerTest`: Tests device management
- `<Backend>GradCheckTest`: Tests gradient computations
- `<Backend>HostManagerTest`: Tests host manager with the backend
- `<Backend>MLTest`: Tests machine learning algorithms
- `<Backend>OperatorGradTest`: Tests gradient computations for operators
- `<Backend>OperatorTest`: Tests individual operators
- `<Backend>NumericsTest`: Tests numerical stability
- `<Backend>TensorLayoutTest`: Tests tensor layout handling
- `<Backend>RecommendationSystemTest`: Tests recommendation system models
- `<Backend>TraceEventsTest`: Tests tracing functionality
- `<Backend>DeferredWeightLoaderTest`: Tests deferred weight loading

Sources: [tests/unittests/CMakeLists.txt:492-542]()

### Test Coverage

To measure code coverage during testing:

```bash
# Configure with coverage enabled
cmake -G Ninja -DGLOW_USE_COVERAGE=ON ..

# Build and run coverage
ninja glow_coverage
```

This generates a coverage report in the `glow_coverage` directory.

Sources: [cmake/modules/CoverageSupport.cmake:1-69](), [.circleci/run_coverage.sh:1-19]()

## Advanced Build Configurations

### Sanitizers

Glow supports various sanitizers for debugging and error detection:

```bash
# Build with Address Sanitizer
cmake -G Ninja -DGLOW_USE_SANITIZER=Address ..

# Other options: Memory, MemoryWithOrigins, Undefined, Thread, Leaks
```

Sources: [cmake/modules/SanitizerSupport.cmake:1-56]()

### Building PyTorch Integration

To build Glow with PyTorch integration:

```bash
cmake -G Ninja -DGLOW_BUILD_PYTORCH_INTEGRATION=ON ..
```

The PyTorch integration allows running PyTorch models with Glow as the backend.

Sources: [CMakeLists.txt:258-270](), [docs/pytorch.md:1-181]()

## Troubleshooting Common Issues

### Missing Submodules
If you see errors about missing submodules, run:
```bash
git submodule update --init --recursive
```

### LLVM Version
Ensure LLVM 7.0 or later is installed and findable by CMake:
```bash
# On Ubuntu
apt-get install llvm-7 llvm-7-dev
```

### Backend-Specific Issues
- For OpenCL: Ensure OpenCL libraries and headers are installed
- For NNPI/Habana: Check vendor-specific documentation

### Build Errors
If you encounter build errors, try cleaning the build directory:
```bash
rm -rf build
mkdir build && cd build
cmake -G Ninja ..
```

### Formatting Issues
Glow uses clang-format for code formatting. If you're contributing code:
```bash
clang-format -i your_modified_files.cpp
```

Sources: [.clang-format:1-110]()

## Datasets and Models

You can download test datasets and models for experimenting with Glow:

```bash
# Download MNIST dataset
python utils/download_datasets_and_models.py -d mnist

# Download ONNX models
python utils/download_datasets_and_models.py -o resnet50 squeezenet
```

Sources: [utils/download_datasets_and_models.py:1-298]()

## Building for Different Environments

### Cross-Compilation
The CPU backend's LIBJIT component can be configured for cross-compilation:

```bash
# Example of cross-compilation flags
cmake -G Ninja -DCMAKE_TOOLCHAIN_FILE=your_toolchain.cmake ..
```

Sources: [lib/Backends/CPU/CMakeLists.txt:21-41]()

### Using External Backends
External backends can be registered in the build system through CMake files:

```bash
# Register external backends
add_subdirectory(path/to/your/external/backend)
```

Sources: [lib/Backends/CMakeLists.txt:19-21]()

---

# Page: Example Networks

# Example Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/char-rnn.cpp](examples/char-rnn.cpp)
- [examples/cifar10.cpp](examples/cifar10.cpp)
- [examples/mnist.cpp](examples/mnist.cpp)
- [examples/ptb.cpp](examples/ptb.cpp)
- [tests/unittests/HyphenTest.cpp](tests/unittests/HyphenTest.cpp)

</details>



## Purpose and Scope

This document provides an overview of the example neural networks included in the Glow repository. These examples demonstrate how to create, train, and evaluate different types of neural network models using the Glow compiler framework. The examples showcase various network architectures and applications, serving as practical references for developers working with Glow.

For information about the general compilation process, see [Core Representation](#2) and [Backend System](#5).

## Common Structure

All example networks in Glow follow a similar structure:

```mermaid
flowchart TD
    A["Data Loading"] --> B["Model Definition"]
    B --> C["Training Configuration"]
    C --> D["Training Loop"]
    D --> E["Model Evaluation"]
    
    subgraph "Example Component Structure"
        A
        B
        C
        D
        E
    end
```

Sources: [examples/mnist.cpp:85-108](), [examples/cifar10.cpp:61-82](), [examples/ptb.cpp:164-204]()

Each example typically includes:

1. **Data loading** - Loading and preprocessing of the dataset
2. **Model definition** - Construction of the neural network using Glow's API
3. **Training configuration** - Setting up learning rates, batch size, etc.
4. **Training loop** - Iterative training of the model
5. **Model evaluation** - Testing the trained model on validation data

## MNIST Example

The MNIST example demonstrates digit recognition using a convolutional neural network.

### Architecture

```mermaid
flowchart TD
    Input["Input (28x28x1)"] --> Conv1["Conv (5x5, 16 filters)"]
    Conv1 --> ReLU1["ReLU"]
    ReLU1 --> Pool1["MaxPool (3x3)"]
    Pool1 --> Conv2["Conv (5x5, 16 filters)"]
    Conv2 --> ReLU2["ReLU"]
    ReLU2 --> Pool2["MaxPool (3x3)"]
    Pool2 --> FC["Fully Connected (10)"]
    FC --> SM["SoftMax"]
    SM --> Output["Output (10 classes)"]
```

Sources: [examples/mnist.cpp:85-108]()

### Implementation

The MNIST example provides two approaches:

1. **Creating a model from scratch**:
   - Defines a 2-layer CNN with max pooling and ReLU activations
   - Final fully connected layer with 10 outputs (for 10 digits)
   - Uses cross-entropy loss for training

2. **Loading and training a pre-trained Caffe2 model**:
   - Loads LeNet architecture from a Caffe2 model
   - Prepares the model for training
   - Trains on the MNIST dataset

The example demonstrates how to:
- Load MNIST data into tensors [examples/mnist.cpp:44-83]()
- Define a CNN model [examples/mnist.cpp:85-108]()
- Train the model [examples/mnist.cpp:110-149]()
- Validate model performance [examples/mnist.cpp:151-194]()

### Running the Example

The MNIST example can be run by executing the compiled binary with an optional backend parameter:

```
./mnist -backend=CPU
```

Sources: [examples/mnist.cpp:308-313]()

## CIFAR-10 Example

The CIFAR-10 example demonstrates image classification on a dataset of 10 different categories including animals and vehicles.

### Architecture

Two model architectures are provided:

1. **Default Model**:

```mermaid
flowchart TD
    Input["Input (32x32x3)"] --> Conv1["Conv (5x5, 16 filters)"]
    Conv1 --> ReLU1["ReLU"]
    ReLU1 --> Pool1["MaxPool (2x2)"]
    Pool1 --> Conv2["Conv (5x5, 20 filters)"]
    Conv2 --> ReLU2["ReLU"]
    ReLU2 --> Pool2["MaxPool (2x2)"]
    Pool2 --> Conv3["Conv (5x5, 20 filters)"]
    Conv3 --> ReLU3["ReLU"]
    ReLU3 --> Pool3["MaxPool (2x2)"]
    Pool3 --> FC["Fully Connected (10)"]
    FC --> SM["SoftMax"]
    SM --> Output["Output (10 classes)"]
```

2. **VGG Model**:
   - A deeper network inspired by VGG11 architecture
   - Multiple convolutional layers with increasing filter counts
   - MaxPool layers for downsampling
   - Two fully connected layers of 4096 units each
   - Final classification layer with 10 outputs

Sources: [examples/cifar10.cpp:61-113]()

### Implementation

The CIFAR-10 example shows:
- How to load and preprocess the CIFAR-10 binary dataset [examples/cifar10.cpp:116-155]()
- How to define both simple and more complex CNN models [examples/cifar10.cpp:61-113]()
- Training and evaluation in a single loop [examples/cifar10.cpp:200-237]()
- Model selection at runtime via command line parameters [examples/cifar10.cpp:37-48]()

### Data Format

The CIFAR-10 dataset consists of 32x32 RGB images with 10 classes:
- airplane, automobile, bird, cat, deer, dog, frog, horse, ship, truck

Sources: [examples/cifar10.cpp:51-59](), [examples/cifar10.cpp:120-122]()

## PTB Language Model

The Penn TreeBank (PTB) example implements a word-level language model using a Recurrent Neural Network.

### Architecture

```mermaid
flowchart LR
    Input["Input Words (One-hot)"] --> InputSlices["Sliced Inputs"]
    InputSlices --> RNN["Simple RNN"]
    RNN --> Concat["Concat Outputs"]
    Concat --> SoftMax["SoftMax"]
    SoftMax --> Output["Next Word Prediction"]
```

Sources: [examples/ptb.cpp:164-216]()

### Implementation

The PTB example demonstrates:
- Loading and preprocessing text data [examples/ptb.cpp:58-139]()
- Creating an RNN-based language model [examples/ptb.cpp:164-216]()
- Slicing input sequences for proper RNN processing [examples/ptb.cpp:205-212]()
- Calculating perplexity, a standard metric for language models [examples/ptb.cpp:256-293]()

### Performance Metrics

The example includes expected perplexity results for reference:
- Starting around 105
- Improving to around 38 after 20 iterations

Sources: [examples/ptb.cpp:150-165]()

## Hyphenation Network

Found in the test suite, this example demonstrates a small neural network that learns to hyphenate English words.

### Architecture

```mermaid
flowchart LR
    Input["Input (6 letter window)"] --> FC1["Fully Connected (10)"]
    FC1 --> ReLU["ReLU"]
    ReLU --> FC2["Fully Connected (2)"]
    FC2 --> SoftMax["SoftMax"]
    SoftMax --> Output["Hyphenation Decision"]
```

Sources: [tests/unittests/HyphenTest.cpp:275-280]()

### Implementation

This example shows:
- Encoding text using one-hot encoding [tests/unittests/HyphenTest.cpp:125-149]()
- Creating a simple network for binary classification [tests/unittests/HyphenTest.cpp:275-280]()
- Training with batched samples [tests/unittests/HyphenTest.cpp:370-373]()
- Evaluating inference accuracy [tests/unittests/HyphenTest.cpp:284-320]()

The network uses a sliding window of 6 characters to predict whether a hyphen belongs between the 3rd and 4th characters.

Sources: [tests/unittests/HyphenTest.cpp:42-52]()

## Char-RNN

The Char-RNN example implements a character-level language model inspired by Andrej Karpathy's work on RNNs.

### Architecture

```mermaid
flowchart TD
    Input["Input Characters (One-hot)"] --> InputSlices["Sliced Inputs"]
    InputSlices --> LSTM["LSTM Layers"]
    LSTM --> Reshape["Reshape"]
    Reshape --> SoftMax["SoftMax"]
    SoftMax --> Output["Next Character Probability"]
```

Sources: [examples/char-rnn.cpp:161-205]()

### Implementation

The Char-RNN example shows:
- Loading text data and converting to one-hot encoding [examples/char-rnn.cpp:79-115]()
- Creating an LSTM-based RNN model [examples/char-rnn.cpp:187-191]()
- Training the network on character sequences [examples/char-rnn.cpp:240-255]()
- Generating new text by sampling from the trained model [examples/char-rnn.cpp:267-300]()

### Text Generation

After training, the model can generate text character by character:
1. Start with a seed text
2. Predict the next character
3. Add the character to the input and slide the window
4. Repeat to generate a sequence

Sources: [examples/char-rnn.cpp:284-298]()

## Example Execution Flow

The following diagram shows the general execution flow common to all examples:

```mermaid
flowchart TD
    LoadData["Load Dataset"] --> PrepModel["Prepare Model"]
    PrepModel --> Differentiate["Create Gradient Function"]
    Differentiate --> CompileTraining["Compile for Training"]
    CompileTraining --> TrainLoop["Run Training Loop"]
    TrainLoop --> Inference["Compile for Inference"]
    Inference --> Evaluate["Evaluate Model"]
    
    subgraph "Glow Components"
        direction LR
        Backend["Backend"]
        GraphOpt["Graph Optimizer"]
        IRGen["IR Generator"]
        DeviceManager["Device Manager"]
    end
    
    CompileTraining --> GraphOpt
    GraphOpt --> IRGen
    IRGen --> Backend
    Backend --> DeviceManager
    DeviceManager --> TrainLoop
```

Sources: [examples/mnist.cpp:124-127](), [examples/cifar10.cpp:186-188](), [examples/ptb.cpp:233-237](), [examples/char-rnn.cpp:233-235]()

## Running the Example Networks

To run any of the examples, first build the Glow project, then execute the corresponding binary:

| Example    | Command to Run         | Dataset Required                        |
|------------|------------------------|----------------------------------------|
| MNIST      | `./mnist`              | MNIST binary files                     |
| CIFAR-10   | `./cifar10`            | CIFAR-10 binary files                  |
| PTB        | `./ptb`                | Penn TreeBank corpus                   |
| Char-RNN   | `./char-rnn <file>`    | Text file for training                 |

All examples accept a `-backend` parameter to specify which backend to use (e.g., Interpreter, CPU, OpenCL).

Sources: [examples/mnist.cpp:37-42](), [examples/cifar10.cpp:37-42](), [examples/ptb.cpp:38-42](), [examples/char-rnn.cpp:47-51]()

## Input and Output Format

|  Example  | Input Format | Output Format |
|-----------|--------------|---------------|
| MNIST     | 28×28×1 float tensor (grayscale images) | 10 probabilities (digits 0-9) |
| CIFAR-10  | 32×32×3 float tensor (RGB images) | 10 probabilities (object classes) |
| PTB       | Word one-hot encodings | Next word probability distribution |
| Hyphen    | 6×27 float tensor (one-hot character window) | Hyphenation probability |
| Char-RNN  | Character one-hot encodings | Next character probability distribution |

Sources: [examples/mnist.cpp:48-49](), [examples/cifar10.cpp:134-135](), [examples/ptb.cpp:122-123](), [tests/unittests/HyphenTest.cpp:266-269](), [examples/char-rnn.cpp:166-172]()

## Summary

The example networks in Glow demonstrate a wide range of neural network applications:

1. **MNIST**: Basic CNN for image classification
2. **CIFAR-10**: More complex CNNs for RGB image classification
3. **PTB**: Word-level language modeling with RNNs
4. **Hyphenation**: Simple text processing with MLPs
5. **Char-RNN**: Character-level text generation with LSTMs

These examples showcase different aspects of neural network implementation and training using the Glow compiler framework. They serve as starting points for developing more complex models and can be used to understand how Glow works with different network architectures.

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/run_coverage.sh](.circleci/run_coverage.sh)
- [.clang-format](.clang-format)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/modules/CoverageSupport.cmake](cmake/modules/CoverageSupport.cmake)
- [cmake/modules/GlowDefaults.cmake](cmake/modules/GlowDefaults.cmake)
- [cmake/modules/GlowTestSupport.cmake](cmake/modules/GlowTestSupport.cmake)
- [cmake/modules/SanitizerSupport.cmake](cmake/modules/SanitizerSupport.cmake)
- [docs/pytorch.md](docs/pytorch.md)
- [lib/Backends/Backends.cpp](lib/Backends/Backends.cpp)
- [lib/Backends/CMakeLists.txt](lib/Backends/CMakeLists.txt)
- [lib/Backends/CPU/CMakeLists.txt](lib/Backends/CPU/CMakeLists.txt)
- [lib/Backends/Interpreter/CMakeLists.txt](lib/Backends/Interpreter/CMakeLists.txt)
- [lib/Backends/Interpreter/tests/InterpreterParameterSweepTest.cpp](lib/Backends/Interpreter/tests/InterpreterParameterSweepTest.cpp)
- [lib/Backends/OpenCL/CMakeLists.txt](lib/Backends/OpenCL/CMakeLists.txt)
- [lib/Backends/OpenCL/OpenCLTensorLayout.cpp](lib/Backends/OpenCL/OpenCLTensorLayout.cpp)
- [tests/unittests/CMakeLists.txt](tests/unittests/CMakeLists.txt)
- [tests/unittests/GemmTest.cpp](tests/unittests/GemmTest.cpp)
- [tests/unittests/RecommendationSystemTest.cpp](tests/unittests/RecommendationSystemTest.cpp)
- [utils/download_datasets_and_models.py](utils/download_datasets_and_models.py)
- [utils/install_protobuf.sh](utils/install_protobuf.sh)
- [utils/scripts/gen_caffe2_model.py](utils/scripts/gen_caffe2_model.py)

</details>



This document describes Glow's testing infrastructure, including how tests are built, executed, and analyzed. The testing system supports various testing approaches across Glow's components and backends, helping ensure correctness, performance, and reliability of the compiler framework.

For information about example networks included with Glow, see [Example Networks](#8.1).

## Testing Framework Overview

Glow's testing infrastructure is built on Google Test (gtest) and integrated with the CMake build system. The framework supports several types of tests across different backends, with options for categorizing tests based on their resource requirements.

```mermaid
flowchart TD
    A["Glow Testing Infrastructure"] --> B["Test Types"]
    A --> C["Build System Integration"]
    A --> D["Test Execution"]
    A --> E["Advanced Features"]
    
    B --> B1["Unit Tests"]
    B --> B2["Backend Tests"]
    B --> B3["Performance Tests"]
    
    C --> C1["CMake Functions"]
    C1 --> C1a["add_glow_test()"]
    C1 --> C1b["add_backend_test()"]
    
    C --> C2["Test Categories"]
    C2 --> C2a["Regular Tests"]
    C2 --> C2b["EXPENSIVE Tests"]
    C2 --> C2c["STRESS Tests"]
    
    D --> D1["Local Execution"]
    D1 --> D1a["ninja check"]
    D1 --> D1b["ninja check_expensive"]
    D1 --> D1c["ninja check_expensive_stress"]
    
    D --> D2["CI/CD Integration"]
    
    E --> E1["Code Coverage"]
    E --> E2["Sanitizers"]
```

Sources: [CMakeLists.txt:277-296](), [cmake/modules/GlowTestSupport.cmake:18-62](), [cmake/modules/CoverageSupport.cmake]()

## Test Types

### Unit Tests

Unit tests verify the correctness of individual components in the codebase. Glow has a comprehensive suite of unit tests for various components:

- Graph representation tests
- IR (Intermediate Representation) tests
- Tensor operations tests
- Memory allocation tests
- Optimization pass tests
- Backend utility tests

Unit tests are located in the `tests/unittests` directory and are registered in the build system using the `add_glow_test` function.

Sources: [tests/unittests/CMakeLists.txt:44-54](), [tests/unittests/CMakeLists.txt:216-231]()

### Backend Tests

Backend tests verify functionality across different backends (CPU, Interpreter, OpenCL, etc.). These tests are parameterized to run on all available backends, allowing verification of consistent behavior across different hardware targets.

```mermaid
flowchart TD
    A["Backend Tests"] --> B["Template Test Source"]
    B --> C["Backend-specific Test Instantiation"]
    
    C --> D1["CPU Backend Tests"]
    C --> D2["Interpreter Backend Tests"]
    C --> D3["OpenCL Backend Tests"]
    C --> D4["Other Backend Tests"]
    
    D1 --> E1["BackendCorrectnessTest_CPU"]
    D1 --> E2["OperatorTest_CPU"]
    
    D2 --> F1["BackendCorrectnessTest_Interpreter"]
    D2 --> F2["OperatorTest_Interpreter"]
    
    D3 --> G1["BackendCorrectnessTest_OpenCL"]
    D3 --> G2["OperatorTest_OpenCL"]
```

Examples of backend tests include:
- `BackendCorrectnessTest`: Tests correctness of operations on different backends
- `BackendTest`: Tests specific backend functionality
- `OperatorTest`: Tests operator implementations
- `DeviceManagerTest`: Tests device manager functionality
- `NumericsTest`: Tests numerical accuracy

Sources: [tests/unittests/CMakeLists.txt:492-542](), [cmake/modules/GlowTestSupport.cmake:67-108]()

### Performance Tests

Performance tests measure execution time and memory usage to detect performance regressions. Glow utilizes Google Benchmark for performance testing, allowing consistent performance measurement across different builds and environments.

Sources: [CMakeLists.txt:278](), [tests/unittests/CMakeLists.txt]()

## Build System Integration

### CMake Test Registration Functions

Glow's testing framework provides custom CMake functions for registering tests:

1. **add_glow_test**: Registers a test with the build system
   ```cmake
   add_glow_test(NAME TestName 
                COMMAND TestExecutable [args]
                [EXPENSIVE] [STRESS])
   ```

2. **add_backend_test**: Creates backend-parameterized tests
   ```cmake
   add_backend_test(TEST TestName
                   BACKEND BackendName
                   [UNOPT] [EXPENSIVE] [STRESS]
                   [PRIVATE lib1 lib2 ...])
   ```

Sources: [cmake/modules/GlowTestSupport.cmake:18-62](), [cmake/modules/GlowTestSupport.cmake:67-108]()

### Automatic Backend Test Generation

The system automatically generates tests for each available backend using a loop through all detected backends:

```cmake
foreach(backend ${GLOW_BACKENDS})
  add_backend_test(TEST BackendCorrectnessTest BACKEND "${backend}" UNOPT PRIVATE IR Backend Backends)
  add_backend_test(TEST BackendTest BACKEND "${backend}" UNOPT PRIVATE Backend HostManager)
  add_backend_test(TEST DeviceManagerTest BACKEND "${backend}")
  # More tests...
endforeach()
```

This creates a separate test executable for each backend (e.g., `BackendCorrectnessTest_CPU`, `BackendCorrectnessTest_Interpreter`).

Sources: [tests/unittests/CMakeLists.txt:492-542](), [lib/Backends/CMakeLists.txt:1-17]()

### Test Categories

Tests are categorized based on their resource requirements:

1. **Regular Tests**: Fast-running tests suitable for frequent execution
2. **EXPENSIVE Tests**: Longer-running tests that require significant resources
3. **STRESS Tests**: Very intensive tests designed to stress the system

Sources: [cmake/modules/GlowTestSupport.cmake:53-61](), [CMakeLists.txt:286-295]()

## Test Execution

```mermaid
flowchart TD
    A["Test Execution"] --> B["CMake Targets"]
    
    B --> C1["ninja check"]
    B --> C2["ninja check_expensive"]
    B --> C3["ninja check_expensive_stress"]
    B --> C4["ninja test_unopt"]
    
    C1 -->|runs| D1["Regular Tests"]
    C2 -->|runs| D1
    C2 -->|runs| D2["Expensive Tests"]
    C3 -->|runs| D1
    C3 -->|runs| D2
    C3 -->|runs| D3["Stress Tests"]
    C4 -->|runs| D4["Unoptimized Tests"]
```

Tests can be run using the following CMake targets:

1. **check**: Runs regular tests only (excluding expensive and stress tests)
   ```
   ninja check
   ```

2. **check_expensive**: Runs regular and expensive tests (excluding stress tests)
   ```
   ninja check_expensive
   ```

3. **check_expensive_stress**: Runs all tests including regular, expensive, and stress tests
   ```
   ninja check_expensive_stress
   ```

4. **test_unopt**: Runs tests with IR optimization disabled
   ```
   ninja test_unopt
   ```

Tests generate output in XML format for test reporting and analysis:
```
--gtest_output=xml:TestName.xml
```

Sources: [CMakeLists.txt:286-295](), [tests/unittests/CMakeLists.txt:55-57](), [tests/unittests/CMakeLists.txt:691-693]()

## Advanced Testing Features

### Code Coverage

Glow supports code coverage analysis through the `GLOW_USE_COVERAGE` option:

```mermaid
flowchart TD
    A["Code Coverage"] --> B["glow_coverage target"]
    B --> C["Run Tests"]
    C --> D["Collect LCOV Data"]
    D --> E["Generate HTML Report"]
    E --> F["Coverage Analysis"]
```

Coverage reports can be generated with:
```
ninja glow_coverage
```

The coverage tools run tests, collect coverage data, and generate an HTML report showing which parts of the codebase are covered by tests.

Sources: [cmake/modules/CoverageSupport.cmake:15-68](), [.circleci/run_coverage.sh:1-19]()

### Sanitizers

Glow supports various sanitizers through the `GLOW_USE_SANITIZER` option:

- **Address Sanitizer**: Detects memory errors like buffer overflows and use-after-free
- **Memory Sanitizer**: Detects uninitialized memory reads
- **Thread Sanitizer**: Detects data races
- **Undefined Behavior Sanitizer**: Detects undefined behavior

Sanitizers can be enabled during configuration:
```
cmake -DGLOW_USE_SANITIZER=<sanitizer_name> ...
```

Sources: [cmake/modules/SanitizerSupport.cmake:15-54]()

## Backend-Specific Testing

Glow includes backend-specific test infrastructure for each supported backend:

### CPU Backend Tests

Tests specific to the CPU backend include verification of LLVM IR generation, JIT compiler functionality, and CPU-specific optimizations.

Sources: [lib/Backends/CPU/CMakeLists.txt:42-101](), [tests/unittests/CPUJITTest.cpp](), [tests/unittests/GemmTest.cpp:1-93]()

### Interpreter Backend Tests

The Interpreter backend has a simple test infrastructure to verify the correctness of the reference implementation.

Sources: [lib/Backends/Interpreter/CMakeLists.txt:1-21]()

### OpenCL Backend Tests

OpenCL backend tests verify GPU-specific functionality including kernel generation, memory management, and data transfer.

Sources: [lib/Backends/OpenCL/CMakeLists.txt:1-72](), [tests/unittests/CMakeLists.txt:404-425]()

## Adding New Tests

### Creating Unit Tests

To add a new unit test:

1. Create a `.cpp` file in the appropriate directory under `tests/unittests`
2. Include the necessary headers and use the Google Test framework
3. Register the test in `tests/unittests/CMakeLists.txt` using `add_executable` and `add_glow_test`:

```cmake
add_executable(MyTest MyTest.cpp)
target_link_libraries(MyTest PRIVATE gtest TestMain ...)
add_glow_test(MyTest ${GLOW_BINARY_DIR}/tests/MyTest --gtest_output=xml:MyTest.xml)
```

### Creating Backend Tests

To add a backend-parameterized test:

1. Create a `.cpp` file in `tests/unittests`
2. Use the `GLOW_TEST_BACKEND` macro to get the current backend name
3. Register the test using `add_backend_test` in `tests/unittests/CMakeLists.txt`:

```cmake
add_backend_test(TEST MyBackendTest BACKEND "${backend}" ...)
```

This will create backend-specific variants of your test that will run on each available backend.

Sources: [tests/unittests/CMakeLists.txt:492-542](), [cmake/modules/GlowTestSupport.cmake:67-108]()

## Integration with Continuous Integration

Glow's testing infrastructure is integrated with CI/CD systems for automated testing:

```mermaid
flowchart TD
    A["Continuous Integration"] --> B["Pull Request Tests"]
    A --> C["Nightly Tests"]
    
    B --> B1["Regular Tests"]
    B --> B2["Coverage Tests"]
    
    C --> C1["All Tests incl. Expensive"]
    C --> C2["Sanitizer Tests"]
    
    B1 --> D["Test Reporting"]
    B2 --> D
    C1 --> D
    C2 --> D
    
    D --> E["XML Reports"]
    D --> F["Coverage Reports"]
```

Coverage reports from CI builds can be uploaded to storage for analysis and monitoring of test coverage over time.

Sources: [.circleci/run_coverage.sh:1-19]()

## Conclusion

Glow's testing infrastructure provides a comprehensive framework for verifying the correctness, performance, and reliability of the compiler across different backends and components. The system's integration with CMake makes it easy to run tests locally and as part of automated CI/CD pipelines, while the categorization of tests allows for efficient test execution based on available resources.