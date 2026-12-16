<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/CNTK · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples/LanguageUnderstanding/ATIS/Python/LanguageUnderstanding.py](Examples/LanguageUnderstanding/ATIS/Python/LanguageUnderstanding.py)
- [Examples/SequenceToSequence/CMUDict/Python/Sequence2Sequence.py](Examples/SequenceToSequence/CMUDict/Python/Sequence2Sequence.py)
- [Source/CNTKv2LibraryDll/API/CNTKLibrary.h](Source/CNTKv2LibraryDll/API/CNTKLibrary.h)
- [Source/CNTKv2LibraryDll/API/CNTKLibraryInternals.h](Source/CNTKv2LibraryDll/API/CNTKLibraryInternals.h)
- [Source/CNTKv2LibraryDll/BackCompat.cpp](Source/CNTKv2LibraryDll/BackCompat.cpp)
- [Source/CNTKv2LibraryDll/Common.cpp](Source/CNTKv2LibraryDll/Common.cpp)
- [Source/CNTKv2LibraryDll/CompositeFunction.cpp](Source/CNTKv2LibraryDll/CompositeFunction.cpp)
- [Source/CNTKv2LibraryDll/CompositeFunction.h](Source/CNTKv2LibraryDll/CompositeFunction.h)
- [Source/CNTKv2LibraryDll/Function.cpp](Source/CNTKv2LibraryDll/Function.cpp)
- [Source/CNTKv2LibraryDll/NDArrayView.cpp](Source/CNTKv2LibraryDll/NDArrayView.cpp)
- [Source/CNTKv2LibraryDll/PrimitiveFunction.cpp](Source/CNTKv2LibraryDll/PrimitiveFunction.cpp)
- [Source/CNTKv2LibraryDll/Utils.cpp](Source/CNTKv2LibraryDll/Utils.cpp)
- [Source/CNTKv2LibraryDll/Utils.h](Source/CNTKv2LibraryDll/Utils.h)
- [Source/CNTKv2LibraryDll/Value.cpp](Source/CNTKv2LibraryDll/Value.cpp)
- [Source/CNTKv2LibraryDll/Value.h](Source/CNTKv2LibraryDll/Value.h)
- [Source/CNTKv2LibraryDll/Variable.cpp](Source/CNTKv2LibraryDll/Variable.cpp)
- [Tests/EndToEndTests/UnitTests/CNTKv2Library/baseline.txt](Tests/EndToEndTests/UnitTests/CNTKv2Library/baseline.txt)
- [Tests/UnitTests/V2LibraryTests/Common.h](Tests/UnitTests/V2LibraryTests/Common.h)
- [Tests/UnitTests/V2LibraryTests/FeedForwardTests.cpp](Tests/UnitTests/V2LibraryTests/FeedForwardTests.cpp)
- [Tests/UnitTests/V2LibraryTests/FunctionTests.cpp](Tests/UnitTests/V2LibraryTests/FunctionTests.cpp)
- [Tests/UnitTests/V2LibraryTests/NDArrayViewTests.cpp](Tests/UnitTests/V2LibraryTests/NDArrayViewTests.cpp)
- [Tests/UnitTests/V2LibraryTests/RecurrentFunctionTests.cpp](Tests/UnitTests/V2LibraryTests/RecurrentFunctionTests.cpp)
- [Tests/UnitTests/V2LibraryTests/SerializationTests.cpp](Tests/UnitTests/V2LibraryTests/SerializationTests.cpp)
- [Tests/UnitTests/V2LibraryTests/TensorTests.cpp](Tests/UnitTests/V2LibraryTests/TensorTests.cpp)
- [Tests/UnitTests/V2LibraryTests/ValueTests.cpp](Tests/UnitTests/V2LibraryTests/ValueTests.cpp)
- [bindings/python/cntk/__init__.py](bindings/python/cntk/__init__.py)
- [bindings/python/cntk/cntk_py_init.py](bindings/python/cntk/cntk_py_init.py)
- [bindings/python/cntk/core.py](bindings/python/cntk/core.py)
- [bindings/python/cntk/internal/sanitize.py](bindings/python/cntk/internal/sanitize.py)
- [bindings/python/cntk/ops/__init__.py](bindings/python/cntk/ops/__init__.py)
- [bindings/python/cntk/ops/functions.py](bindings/python/cntk/ops/functions.py)
- [bindings/python/cntk/ops/tests/sparse_test.py](bindings/python/cntk/ops/tests/sparse_test.py)
- [bindings/python/cntk/tensor.py](bindings/python/cntk/tensor.py)
- [bindings/python/cntk/tests/value_test.py](bindings/python/cntk/tests/value_test.py)
- [bindings/python/examples/CNTKv2.pyproj](bindings/python/examples/CNTKv2.pyproj)

</details>



This document describes the fundamental computational model and core components of the Microsoft Cognitive Toolkit (CNTK). It covers the essential abstractions that form the foundation of the framework, including the representation of neural networks as computational graphs, data handling, and execution model. For specific details on programming interfaces or model types, refer to [Programming Interfaces](#3) or [Model Types and Layers](#7).

## Core Components Overview

CNTK's architecture is built around a few key abstractions that work together to represent and execute neural network computations.

```mermaid
graph TD
    subgraph "Core Computational Model"
        Function["Function Class<br>(Computational Graph)"] --> PrimitiveF["PrimitiveFunction<br>(Basic Operations)"]
        Function --> CompositeF["CompositeFunction<br>(Complex Networks)"]
        Function --> BlockF["BlockFunction<br>(Encapsulated Composite)"]
        
        Function --> Variable["Variable<br>(Inputs, Parameters, Constants)"]
        Variable --> Value["Value<br>(Tensor Data)"]
        Value --> NDArrayView["NDArrayView<br>(Data Storage)"]
        NDArrayView --> DeviceDesc["DeviceDescriptor<br>(CPU/GPU)"]
    end
```

**Diagram: CNTK Core Components and Relationships**

The diagram illustrates the key components of CNTK's computation model:

- **Function**: The central abstraction representing operations in the computational graph
- **Variable**: Represents tensors flowing between functions (inputs, outputs, parameters)
- **Value**: Holds actual tensor data during computation
- **NDArrayView**: Manages storage of tensor data on specific devices
- **DeviceDescriptor**: Represents physical computation devices (CPU/GPU)

Sources: [Source/CNTKv2LibraryDll/API/CNTKLibrary.h:72-106](), [Source/CNTKv2LibraryDll/Function.cpp:145-168](), [bindings/python/cntk/ops/functions.py:72-117]()

## Computational Graph Representation

CNTK represents neural networks as computational graphs, where nodes are operations (Functions) and edges are tensors (Variables) flowing between operations.

```mermaid
graph TD
    subgraph "Function Class Hierarchy"
        Function["Function<br>(Abstract Base Class)"] --> PrimitiveFunction["PrimitiveFunction<br>(Basic Operations)"]
        Function --> CompositeFunction["CompositeFunction<br>(Network Assembly)"]
        Function --> BlockFunction["BlockFunction<br>(Encapsulated Component)"]
    end
    
    subgraph "Variable Types"
        Variable["Variable<br>(Tensor Representation)"] --> Input["Input Variable<br>(External Data)"]
        Variable --> Parameter["Parameter Variable<br>(Learnable Weights)"]
        Variable --> Constant["Constant Variable<br>(Fixed Values)"]
        Variable --> Output["Output Variable<br>(Operation Results)"]
        Variable --> Placeholder["Placeholder Variable<br>(To Be Replaced Later)"]
    end
```

**Diagram: Function and Variable Types**

### Function Types

- **Function**: The abstract base class that defines the computational graph interface
- **PrimitiveFunction**: Represents elementary operations like addition, convolution, etc.
- **CompositeFunction**: Represents a composition of multiple functions to form a complex neural network
- **BlockFunction**: Encapsulates a composite function to make it appear as a primitive in the parent graph

### Variable Types

- **Input Variable**: External inputs to the network
- **Parameter Variable**: Learnable parameters (weights and biases)
- **Constant Variable**: Fixed values that don't change during training
- **Output Variable**: Results of operations
- **Placeholder Variable**: Temporary variables that will be replaced later

Sources: [Source/CNTKv2LibraryDll/Function.cpp:258-272](), [bindings/python/cntk/ops/functions.py:112-143](), [Source/CNTKv2LibraryDll/PrimitiveFunction.cpp:31-95](), [Source/CNTKv2LibraryDll/CompositeFunction.cpp:33-55]()

## Core Data Structures

### NDShape

Represents the shape (dimensions) of tensors in CNTK. Supports special dimension values like `InferredDimension` and `FreeDimension`.

```
NDShape
├── Rank() - Number of dimensions
├── TotalSize() - Product of all dimensions
├── Dimensions - Vector of dimension sizes
├── InferredDimension - Special value for dimensions to be inferred
└── FreeDimension - Special value for dimensions determined at runtime
```

Sources: [Source/CNTKv2LibraryDll/API/CNTKLibrary.h:213-418]()

### NDArrayView

Manages the actual storage of tensor data on specific devices (CPU or GPU).

```
NDArrayView
├── Shape - Shape of the tensor
├── DataType - Float, Double, etc.
├── Device - DeviceDescriptor where data is stored
├── StorageFormat - Dense or Sparse
├── CopyFrom() - Copy data from another NDArrayView
└── CopyTo() - Copy data to another NDArrayView
```

Sources: [Source/CNTKv2LibraryDll/API/CNTKLibrary.h:653-766](), [Source/CNTKv2LibraryDll/NDArrayView.cpp:1-38]()

### Value

Combines an NDArrayView with an optional mask, which is useful for handling sequences of varying lengths.

```
Value
├── Data - NDArrayView containing the tensor data
├── Mask - Optional NDMask for sequence data
├── Shape - Shape of the tensor
└── Device - DeviceDescriptor where data is stored
```

Sources: [Source/CNTKv2LibraryDll/Value.cpp:23-45](), [bindings/python/cntk/core.py:33-116]()

## Function Implementation Model

The Function class is the central abstraction in CNTK, representing operations in the computational graph. It provides methods for forward and backward computation, gradient calculation, and model evaluation.

```mermaid
sequenceDiagram
    participant App as Application
    participant Func as Function
    participant Var as Variables
    participant Val as Values
    participant Dev as Device
    
    App->>Func: Forward(arguments, outputs, device)
    Func->>Var: Get Input Variables
    Func->>Val: Get Input Values
    Func->>Dev: Execute Computation
    Dev->>Val: Store Output Values
    Func->>App: Return Output Values
    
    App->>Func: Backward(state, rootGradients, gradients)
    Func->>Var: Get Output Variables
    Func->>Val: Get Gradient Values
    Func->>Dev: Compute Gradients
    Dev->>Val: Store Gradient Values
    Func->>App: Return Gradient Values
```

**Diagram: Function Execution Flow**

The key methods of the Function class include:

- **Forward()**: Computes the outputs of the function given input values
- **Backward()**: Computes the gradients of the function with respect to its inputs
- **Gradients()**: Computes gradients with respect to specified variables
- **Evaluate()**: Evaluates the function on input data without computing gradients

Sources: [Source/CNTKv2LibraryDll/Function.cpp:176-206](), [Source/CNTKv2LibraryDll/Function.cpp:209-249]()

## Primitive and Composite Functions

CNTK operations are implemented as either Primitive or Composite functions:

### PrimitiveFunction

Represents elementary operations that can't be decomposed further. Examples include addition, multiplication, convolution, etc. Each PrimitiveFunction has:

- **OpType**: The type of operation (Plus, Times, Convolution, etc.)
- **Attributes**: Additional parameters for the operation
- **Inputs**: Input variables to the operation
- **Outputs**: Output variables produced by the operation

```mermaid
graph LR
    subgraph "PrimitiveFunction Example: Convolution"
        Input["Input Variable<br>(3×224×224)"] --> Conv["Convolution PrimitiveFunction<br>OpType: Convolution<br>Attributes: strides, padding"]
        Weights["Parameter Variable<br>(64×3×7×7)"] --> Conv
        Bias["Parameter Variable<br>(64)"] --> Conv
        Conv --> Output["Output Variable<br>(64×112×112)"]
    end
```

**Diagram: PrimitiveFunction Example**

Sources: [Source/CNTKv2LibraryDll/PrimitiveFunction.cpp:251-464](), [bindings/python/cntk/ops/__init__.py:356-421]()

### CompositeFunction

Represents a composition of multiple functions to form a complex network. It contains:

- **RootFunction**: The top-most function in the composite
- **Inputs**: Input variables to the composite
- **Outputs**: Output variables produced by the composite

```mermaid
graph TD
    subgraph "CompositeFunction Example: MLP Layer"
        Input["Input Variable<br>(784)"] --> Times["Times Function<br>OpType: Times"]
        Weights["Parameter Variable<br>(784×100)"] --> Times
        Times --> TimesOut["Intermediate Variable<br>(100)"]
        TimesOut --> Plus["Plus Function<br>OpType: Plus"]
        Bias["Parameter Variable<br>(100)"] --> Plus
        Plus --> PlusOut["Intermediate Variable<br>(100)"]
        PlusOut --> ReLU["ReLU Function<br>OpType: ReLU"]
        ReLU --> Output["Output Variable<br>(100)"]
    end
```

**Diagram: CompositeFunction Example**

Sources: [Source/CNTKv2LibraryDll/CompositeFunction.cpp:99-188](), [Examples/LanguageUnderstanding/ATIS/Python/LanguageUnderstanding.py:45-67]()

### BlockFunction

Encapsulates a composite function to make it appear as a primitive in the parent graph. This allows for hierarchical networks where complex components can be treated as single units.

```mermaid
graph TD
    subgraph "BlockFunction Example"
        Input["Input Variable<br>(100)"] --> Block["LSTM Block Function<br>OpType: Block"]
        Block --> Output["Output Variable<br>(100)"]
        
        subgraph "Internal Composite Function"
            InputInt["Input Placeholder<br>(100)"] --> Gates["Gates Function<br>OpType: Times"]
            Gates --> Split["Split Function<br>OpType: Slice"]
            Split --> iGate["i Gate<br>(25)"]
            Split --> fGate["f Gate<br>(25)"]
            Split --> uGate["u Gate<br>(25)"]
            Split --> oGate["o Gate<br>(25)"]
            iGate --> Sigmoid1["Sigmoid Function"]
            fGate --> Sigmoid2["Sigmoid Function"]
            uGate --> Tanh1["Tanh Function"]
            oGate --> Sigmoid3["Sigmoid Function"]
            Sigmoid1 --> i["i<br>(25)"]
            Sigmoid2 --> f["f<br>(25)"]
            Tanh1 --> u["u<br>(25)"]
            Sigmoid3 --> o["o<br>(25)"]
            i --> ElementTimes1["ElementTimes Function"]
            u --> ElementTimes1
            ElementTimes1 --> iu["iu<br>(25)"]
            f --> ElementTimes2["ElementTimes Function"]
            State["State Variable<br>(25)"] --> ElementTimes2
            ElementTimes2 --> fs["fs<br>(25)"]
            iu --> Plus1["Plus Function"]
            fs --> Plus1
            Plus1 --> NewState["New State<br>(25)"]
            NewState --> Tanh2["Tanh Function"]
            Tanh2 --> h["h<br>(25)"]
            o --> ElementTimes3["ElementTimes Function"]
            h --> ElementTimes3
            ElementTimes3 --> OutputInt["Output<br>(25)"]
        end
    end
```

**Diagram: BlockFunction LSTM Example**

Sources: [Source/CNTKv2LibraryDll/Function.cpp:258-272](), [Examples/SequenceToSequence/CMUDict/Python/Sequence2Sequence.py:82-142]()

## Data Flow and Training

CNTK's execution model involves:

1. **Forward Pass**: Computing outputs from inputs
2. **Backward Pass**: Computing gradients of outputs with respect to inputs
3. **Parameter Updates**: Updating learnable parameters based on gradients

```mermaid
graph TD
    subgraph "Training Flow"
        Input["Input Data<br>(Value Object)"] --> Model["Function Graph<br>(Neural Network)"]
        Model --> Forward["Forward Pass<br>(Compute Outputs)"]
        Forward --> Loss["Loss Calculation<br>(Error Measure)"]
        Loss --> Backward["Backward Pass<br>(Compute Gradients)"]
        Backward --> Update["Parameter Update<br>(SGD, Adam, etc.)"]
        Update --> Model
    end
    
    subgraph "Evaluation Flow"
        InputEval["Input Data<br>(Value Object)"] --> ModelEval["Function Graph<br>(Neural Network)"]
        ModelEval --> ForwardEval["Forward Pass<br>(Compute Outputs)"]
        ForwardEval --> Output["Output Data<br>(Value Object)"]
    end
```

**Diagram: Training and Evaluation Flow**

Sources: [Source/CNTKv2LibraryDll/Function.cpp:176-206](), [Source/CNTKv2LibraryDll/Function.cpp:209-249](), [Examples/LanguageUnderstanding/ATIS/Python/LanguageUnderstanding.py:118-164]()

## Device Management

CNTK supports computation on both CPU and GPU devices. The `DeviceDescriptor` class represents these devices and provides methods for selecting the best available device.

```mermaid
graph LR
    subgraph "Device Management"
        App["Application"] --> DeviceDesc["DeviceDescriptor"]
        DeviceDesc --> CPU["CPUDevice()"]
        DeviceDesc --> GPU["GPUDevice(id)"]
        DeviceDesc --> Default["UseDefaultDevice()"]
        Default --> AutoSelect["Auto-select best available"]
        AutoSelect --> CPUFallback["CPU (if no GPU available)"]
        AutoSelect --> GPUSelect["GPU (if available)"]
    end
```

**Diagram: Device Management**

Sources: [Source/CNTKv2LibraryDll/API/CNTKLibrary.h:502-618](), [Source/CNTKv2LibraryDll/Common.cpp:141-205]()

## Serialization and Model Persistence

CNTK provides functionality to save and load models to/from files. This is done through the `Serialize` and `Deserialize` methods of the Function class.

```mermaid
graph TD
    subgraph "Model Serialization"
        Model["Function Graph"] --> Serialize["Serialize to Dictionary"]
        Serialize --> SaveToFile["Save to File"]
        
        LoadFromFile["Load from File"] --> Deserialize["Deserialize from Dictionary"]
        Deserialize --> LoadedModel["Loaded Function Graph"]
    end
```

**Diagram: Model Serialization**

The serialization format supports:
- Primitive operations with their attributes
- Parameter values (weights and biases)
- Composite function structure
- Block functions with their internal structure

Sources: [Source/CNTKv2LibraryDll/Function.cpp:473-486](), [Source/CNTKv2LibraryDll/CompositeFunction.cpp:100-188]()

## Summary

CNTK's core architecture is built around the concept of a computational graph, where:
- **Functions** represent operations and define the network structure
- **Variables** represent tensors flowing between operations
- **Values** contain the actual data during computation
- **NDArrayViews** manage tensor storage on devices

This design enables efficient representation and computation of complex neural networks, with support for both CPU and GPU execution, automatic differentiation for gradient computation, and model serialization for persistence.

---

