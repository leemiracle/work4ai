# Page: Overview of CNTK

# Overview of CNTK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [Documentation/current_iteration.md](Documentation/current_iteration.md)
- [README.md](README.md)
- [Scripts/install/linux/conda-linux-cntk-py27-environment.yml](Scripts/install/linux/conda-linux-cntk-py27-environment.yml)
- [Scripts/install/linux/conda-linux-cntk-py34-environment.yml](Scripts/install/linux/conda-linux-cntk-py34-environment.yml)
- [Scripts/install/linux/conda-linux-cntk-py35-environment.yml](Scripts/install/linux/conda-linux-cntk-py35-environment.yml)
- [Scripts/install/linux/conda-linux-cntk-py36-environment.yml](Scripts/install/linux/conda-linux-cntk-py36-environment.yml)
- [Scripts/install/windows/conda-windows-cntk-py27-environment.yml](Scripts/install/windows/conda-windows-cntk-py27-environment.yml)
- [Scripts/install/windows/conda-windows-cntk-py34-environment.yml](Scripts/install/windows/conda-windows-cntk-py34-environment.yml)
- [Scripts/install/windows/conda-windows-cntk-py35-environment.yml](Scripts/install/windows/conda-windows-cntk-py35-environment.yml)
- [Scripts/install/windows/conda-windows-cntk-py36-environment.yml](Scripts/install/windows/conda-windows-cntk-py36-environment.yml)
- [Source/1BitSGD/AllReduceDistGradAggregator.h](Source/1BitSGD/AllReduceDistGradAggregator.h)
- [Source/1BitSGD/MatrixQuantizer.h](Source/1BitSGD/MatrixQuantizer.h)
- [Source/1BitSGD/QuantizedDataParallelDistributedLearner.h](Source/1BitSGD/QuantizedDataParallelDistributedLearner.h)
- [Source/1BitSGD/QuantizedDistributedCommunicator.h](Source/1BitSGD/QuantizedDistributedCommunicator.h)
- [Tests/EndToEndTests/CNTKv2Python/Tutorials/CNTK_FastRCNNEval_test.py](Tests/EndToEndTests/CNTKv2Python/Tutorials/CNTK_FastRCNNEval_test.py)

</details>



## Purpose and Scope

This document provides an overview of the Microsoft Cognitive Toolkit (CNTK), explaining its fundamental architecture, key components, and primary features. It serves as an entry point to understand the high-level design of CNTK before diving into specific subsystems covered in other pages.

For detailed information about the core computational model, see [Core Architecture](#2). For details on how to interact with CNTK through various programming languages, see [Programming Interfaces](#3).

## What is CNTK?

The Microsoft Cognitive Toolkit (CNTK) is a unified deep learning framework that describes neural networks as a series of computational steps via a directed graph. In this directed graph, leaf nodes represent input values or network parameters, while other nodes represent matrix operations upon their inputs. 

CNTK allows users to easily realize and combine popular model types such as feed-forward DNNs, convolutional networks (CNNs), and recurrent networks (RNNs/LSTMs). It implements stochastic gradient descent (SGD, error backpropagation) learning with automatic differentiation and parallelization across multiple GPUs and servers.

Sources: [README.md:7-7]()

## High-Level Architecture

CNTK is organized into several major subsystems that work together to define, train, and evaluate neural networks.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Core Computational Model"
        Function["Function<br>(Computational Graph)"] --> PrimitiveF["PrimitiveFunction<br>(Basic Operations)"]
        Function --> CompositeF["CompositeFunction<br>(Complex Networks)"]
        Function --> Variable["Variable<br>(Inputs, Parameters, Constants)"]
        Function --> Value["Value<br>(Tensor Data)"]
        Value --> NDArrayView["NDArrayView<br>(Data Storage)"]
    end
    
    subgraph "Math Engine"
        Matrix["Matrix<br>(Linear Algebra)"] --> CPUMatrix["CPUMatrix"]
        Matrix --> GPUMatrix["GPUMatrix (CUDA)"]
        Matrix --> CPUSparseMatrix["CPUSparseMatrix"]
        Matrix --> GPUSparseMatrix["GPUSparseMatrix"]
    end
    
    subgraph "Training System"
        SGD["SGD<br>(Training Loop)"] --> Learners["Learners<br>(Optimization Algorithms)"]
        SGD --> Evaluator["SimpleEvaluator<br>(Model Testing)"]
        SGD --> ParallelTraining["Distributed Training<br>(1-bit SGD)"]
    end
    
    subgraph "Data Pipeline"
        Deserializer["DataDeserializer"] --> Randomizer["BlockRandomizer"]
        Deserializer --> Bundler["Bundler<br>(Multiple Sources)"]
        MinibatchSource["MinibatchSource"] --> Deserializer
    end
    
    Function --> Matrix
    SGD --> Function
    MinibatchSource --> SGD
```

Sources: [README.md:7-7]()

### Programming Interfaces

CNTK provides multiple interfaces for creating and training neural networks:

```mermaid
graph TD
    subgraph "C++ Core Implementation"
        CNTKCore["CNTK Core Library"] --> CNTKLib["CNTKLibrary.h<br>(C++ API)"]
    end
    
    subgraph "Interface Definitions"
        SWIG["SWIG Interface Files"] --> cntk_py["cntk_py.i<br>(Python Binding)"]
        SWIG --> cntk_cs["cntk_cs.i<br>(C# Binding)"]
    end
    
    subgraph "High-Level APIs"
        PythonAPI["Python API"] --> ops["cntk.ops<br>(Operators)"]
        PythonAPI --> layers["cntk.layers<br>(Neural Network Layers)"]
        PythonAPI --> learners["cntk.learners<br>(Optimizers)"]
        PythonAPI --> train["cntk.train<br>(Training)"]
        
        CSharpAPI["C# API"] --> CSEval["Evaluation API"]
        CSharpAPI --> CSTraining["Training API"]
        
        BrainScript["BrainScript"] --> LayerConstructors["Layer Constructors"]
    end
    
    CNTKLib --> SWIG
    cntk_py --> PythonAPI
    cntk_cs --> CSharpAPI
    CNTKCore --> BrainScript
```

Sources: [README.md:30-38]()

## Key Features

CNTK provides several key features that make it a powerful tool for deep learning:

1. **Computational Graph Model**: Neural networks are represented as directed graphs, with a unified programming model that allows easy creation of complex architectures.

2. **Multiple Programming Interfaces**: CNTK can be used through Python, C#/.NET, and BrainScript, making it accessible to a wide range of developers.

3. **Efficient Distributed Training**: CNTK supports 1-bit SGD, a technique to reduce communication costs during distributed training.

4. **GPU Acceleration**: CNTK leverages GPU capabilities for fast training and inference, with support for CUDA 10.

5. **ONNX Support**: CNTK models can be exported and imported in the ONNX format, allowing interoperability with other frameworks.

6. **Extensive Model Support**: CNTK supports a wide range of model architectures, including feed-forward networks, CNNs, RNNs, and LSTMs.

Sources: [README.md:7-7](), [Documentation/current_iteration.md:3-6]()

## Computational Model

The foundation of CNTK is its computational model, which represents neural networks as computational graphs.

### Functions and Variables

At the core of CNTK's computational model are Functions and Variables:

```mermaid
graph TD
    subgraph "Function Hierarchy"
        Function["Function<br>(Base class)"]
        Function --> PrimitiveFunction["PrimitiveFunction<br>(e.g., Plus, Times, Convolution)"]
        Function --> CompositeFunction["CompositeFunction<br>(Networks of functions)"]
    end

    subgraph "Variable Types"
        Variable["Variable<br>(Base class)"]
        Variable --> Input["Input<br>(Network inputs)"]
        Variable --> Parameter["Parameter<br>(Learnable weights)"]
        Variable --> Constant["Constant<br>(Fixed values)"]
        Variable --> Placeholder["Placeholder<br>(Symbolic variables)"]
    end

    subgraph "Data Representation"
        Value["Value<br>(Actual tensor data)"]
        NDArrayView["NDArrayView<br>(Storage container)"]
        Value --> NDArrayView
    end

    Variable --> Function
    Function --> Value
```

In this model:
- **Functions** represent operations in the computational graph
- **Variables** represent inputs, outputs, and parameters
- **Values** represent the actual tensor data flowing through the network

Sources: [README.md:7-7]()

## Training System

CNTK's training system revolves around stochastic gradient descent (SGD) and its variants.

### Data Flow During Training

```mermaid
flowchart LR
    subgraph "Data Input"
        RawData["Raw Data"] --> Deserializers["Deserializers<br>(CTF, HTK, Image, etc.)"]
        Deserializers --> MinibatchSource["MinibatchSource"]
    end
    
    subgraph "Model Definition"
        Variables["Input Variables"] --> Layers["Layers<br>(Dense, Conv, LSTM, etc.)"]
        Layers --> Loss["Loss Function"]
        Loss --> Eval["Evaluation Metrics"]
    end
    
    subgraph "Training"
        Trainer["Trainer"] --> LearningAlgo["Learning Algorithm<br>(SGD, Adam, etc.)"]
        LearningAlgo --> ParamUpdate["Parameter Updates"]
        Trainer --> Progress["ProgressPrinter"]
    end
    
    MinibatchSource --> |"Minibatches"| Trainer
    Model["Function (Model)"] --> Trainer
    Variables --> Model
    Layers --> Model
    ParamUpdate --> Model
```

Sources: [README.md:7-7]()

### 1-Bit SGD for Distributed Training

CNTK includes an implementation of 1-bit SGD, a technique that significantly reduces communication costs during distributed training by quantizing gradients. This feature is particularly important for training across multiple machines.

The system quantizes gradients before communication, reducing bandwidth requirements while maintaining convergence properties. Residual errors from quantization are accumulated and applied in subsequent iterations.

```mermaid
graph TD
    subgraph "1-Bit SGD Components"
        QPDL["QuantizedDataParallelDistributedLearner"] --> QDC["QuantizedDistributedCommunicator"]
        QDC --> QMCI["QuantizedMPICommunicatorImpl"]
        QMCI --> MQ["MatrixQuantizer"]
        MQ --> QM["QuantizedMatrix"]
        ARGDA["AllReduceDistGradAggregator"] --> MQ
    end
    
    subgraph "Quantization Process"
        Gradient["Full Precision Gradient"] --> |"Quantize"| QGradient["Quantized Gradient"]
        QGradient --> |"Communicate"| AggQGradient["Aggregated Quantized Gradient"]
        AggQGradient --> |"Unquantize"| RecGradient["Reconstructed Gradient"]
        Error["Quantization Error"] --> |"Accumulate"| Residual["Residual for Next Iteration"]
    end
```

Sources: [Source/1BitSGD/QuantizedDataParallelDistributedLearner.h:18-98](), [Source/1BitSGD/MatrixQuantizer.h:23-85](), [Source/1BitSGD/QuantizedDistributedCommunicator.h:28-566](), [Source/1BitSGD/AllReduceDistGradAggregator.h:26-630]()

## Deployment and Dependencies

CNTK has specific requirements and dependencies for both development and deployment.

### Environment and Dependencies

CNTK supports various Python versions (2.7, 3.5, 3.6) and requires several key dependencies:

| Category | Dependencies |
|----------|-------------|
| Python Libraries | NumPy, SciPy, Pillow, h5py, matplotlib, pandas |
| ML/DL Packages | scikit-learn, scikit-image, keras, onnx |
| GPU Support | CUDA 10, cuDNN 7 |
| Build Tools | Visual Studio 2017 (Windows), GCC (Linux) |
| Optional Extensions | MPI for distributed training, Halide for optimized binary convolution |

Recent updates include:
- Moving to CUDA 10 for both Windows and Linux
- Support for advanced RNN loops in ONNX export
- Support for exporting models larger than 2GB in ONNX format
- FP16 support in BrainScript train action

Sources: [Documentation/current_iteration.md:3-18](), [Scripts/install/linux/conda-linux-cntk-py35-environment.yml:1-41](), [Scripts/install/windows/conda-windows-cntk-py35-environment.yml:1-46]()

## Current Status

As of March 2019 (CNTK 2.7.0), Microsoft announced that there would be no further feature development for CNTK, marking it as the last major release. Microsoft now encourages users to leverage ONNX and ONNX Runtime for operationalizing their CNTK models, as these technologies are being actively developed and supported.

The project continues to receive bug fixes on a case-by-case basis, but there are no plans for new feature development post the 2.7 release.

Sources: [README.md:49-65]()

## Next Steps

This overview provides a high-level understanding of CNTK and its major components. For more detailed information about specific subsystems, refer to the following pages:

- [Core Architecture](#2) - Detailed explanation of the computational model
- [Programming Interfaces](#3) - How to interact with CNTK through different languages
- [Training System](#4) - Details on training models in CNTK
- [Math and Computation](#5) - Information about the mathematical operations
- [Data Processing](#6) - How CNTK processes and feeds data to models

---

# Page: Core Architecture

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

# Page: Computational Graph

# Computational Graph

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



This document explains the computational graph architecture in CNTK, which is the core representation of neural networks and mathematical operations in the library. The computational graph enables automatic differentiation, model evaluation, and efficient network execution on different devices.

For information about specific function types and implementations, see [Function Types](#2.2).

## Core Concepts

A computational graph in CNTK is a directed graph where nodes represent operations (functions) and variables, while edges represent the flow of data. This graph-based representation enables CNTK to:

1. Define complex neural network architectures
2. Automatically compute gradients for training
3. Optimize execution for different hardware
4. Serialize and deserialize models

The computational graph is built around the `Function` class hierarchy and the `Variable` class, which together provide the building blocks for creating all neural network operations.

Sources: [Source/CNTKv2LibraryDll/Function.cpp], [bindings/python/cntk/ops/functions.py]

## Key Components

### Function Class

The `Function` class is the fundamental building block of CNTK's computational graph. It represents an operation that takes input variables and produces output variables. Functions can be primitive operations (like addition or matrix multiplication) or composite operations composed of multiple primitive functions.

```mermaid
classDiagram
    class Function {
        +vector~Variable~ m_inputs
        +vector~Variable~ m_outputs
        +Inputs() vector~Variable~
        +Outputs() vector~Variable~
        +Forward()
        +Backward()
        +Clone()
    }
    class PrimitiveFunction {
        +PrimitiveOpType m_op
        +Dictionary m_attributes
        +InferOutputs()
    }
    class CompositeFunction {
        +FunctionPtr m_rootFunction
        +vector~FunctionPtr~ m_allPrimitiveFunctions
    }
    class BlockFunction {
        +FunctionPtr m_composite
        +vector~pair~Variable,Variable~~ m_argumentsMap
    }
    Function <|-- PrimitiveFunction
    Function <|-- CompositeFunction
    Function <|-- BlockFunction
```

Sources: [Source/CNTKv2LibraryDll/Function.cpp], [Source/CNTKv2LibraryDll/PrimitiveFunction.cpp], [Source/CNTKv2LibraryDll/CompositeFunction.cpp]

### Variable Class

Variables represent values in the computational graph. They can be inputs, learnable parameters, constants, or outputs of functions. Each variable has properties like shape, data type, and dynamic axes for handling sequences.

```mermaid
classDiagram
    class Variable {
        +VariableKind m_varKind
        +NDShape m_shape
        +DataType m_dataType
        +vector~Axis~ m_dynamicAxes
        +Shape() NDShape
        +Kind() VariableKind
        +DynamicAxes() vector~Axis~
    }
    class VariableKind {
        <<enumeration>>
        Input
        Output
        Parameter
        Constant
        Placeholder
    }
    Variable --> VariableKind
```

Sources: [Source/CNTKv2LibraryDll/Variable.cpp], [Source/CNTKv2LibraryDll/API/CNTKLibrary.h]

## Graph Construction

### Structure of a Computational Graph

CNTK's computational graph forms a directed acyclic graph (DAG) where:
- Leaf nodes are input variables, parameters, or constants
- Inner nodes are functions that transform their inputs
- Output nodes represent the results of computation

```mermaid
graph TD
    subgraph "Computational Graph"
        I1["input1: Variable"]
        I2["input2: Variable"]
        P1["param: Parameter"]
        F1["times: Function"]
        F2["plus: Function"]
        O["output: Variable"]
        
        I1 --> F1
        P1 --> F1
        F1 --> F2
        I2 --> F2
        F2 --> O
    end
```

Sources: [bindings/python/cntk/ops/__init__.py], [bindings/python/cntk/ops/functions.py]

### Creating a Graph in Python

A computational graph is built by combining operations (functions) and variables. CNTK provides Python APIs for easily creating complex networks:

1. **Explicit function creation**:
   ```python
   x = input_variable(1)
   y = input_variable(1)
   z = x + y  # Creates a plus function
   ```

2. **Using the `@Function` decorator**:
   ```python
   @Function
   def model(x, y):
       return x * x + y
   ```

The Python API internally uses operator overloading to create the appropriate CNTK function objects that form the computational graph.

Sources: [bindings/python/cntk/ops/functions.py], [bindings/python/cntk/tensor.py]

## Function Composition

The computational graph can be built through composition of functions. CNTK supports several ways to compose functions:

1. **Direct function calls**:
   ```python
   result = dense_layer(conv_layer(input_var))
   ```

2. **Using the forward composition operator `>>`**:
   ```python
   model = input_var >> conv_layer >> dense_layer
   ```

3. **Parallel composition with tuples**:
   ```python
   parallel_outputs = input_var >> (path1, path2) >> combine
   ```

```mermaid
graph TD
    I["input_var"] --> C["conv_layer"]
    C --> D["dense_layer"]
    D --> R["result"]
    
    subgraph "Equivalent to"
        I2["input_var"] --> |">>"| C2["conv_layer"]
        C2 --> |">>"| D2["dense_layer"]
        D2 --> R2["result"]
    end
```

Sources: [bindings/python/cntk/ops/functions.py], [Examples/SequenceToSequence/CMUDict/Python/Sequence2Sequence.py]

## Function Evaluation

When a computational graph is executed, the `Forward` method traverses the graph from inputs to outputs, computing the value of each node:

1. Values are provided for input variables
2. The `Forward` method computes outputs for each function
3. Results are collected in output variables

For training, the `Backward` method computes gradients by traversing the graph in reverse order using automatic differentiation.

```mermaid
sequenceDiagram
    participant Client
    participant Function as Function
    participant Inputs as Input Variables
    participant ComputeDevices as Compute Devices

    Client->>Inputs: Provide values
    Client->>Function: Call Forward/Evaluate
    Function->>ComputeDevices: Allocate resources
    loop For each node in topological order
        Function->>Function: Compute node outputs
    end
    Function->>Client: Return results
    
    opt Gradient computation
        Client->>Function: Call Backward
        loop For each node in reverse order
            Function->>Function: Compute gradients
        end
        Function->>Client: Return gradients
    end
```

Sources: [Source/CNTKv2LibraryDll/Function.cpp], [Source/CNTKv2LibraryDll/Value.cpp]

## Special Graph Features

### Placeholders and Variable Replacement

Placeholders allow defining part of a graph with unspecified inputs. These can later be replaced with actual variables using `ReplacePlaceholders`.

```python
# Create placeholder
p = placeholder()
# Define function with placeholder
f = p * 2
# Replace placeholder with actual variable
x = input_variable(1)
f_with_x = f.replace_placeholders({p: x})
```

Sources: [Source/CNTKv2LibraryDll/Function.cpp]

### Recurrent Connections

CNTK supports recurrent neural networks through special functions that create recurrent connections in the graph:

```mermaid
graph TD
    X["input"] --> PL["past_layer"]
    PL --> H["hidden_state"]
    H --> O["output"]
    H --> |"Delay()"| D["delayed_state"]
    D --> PL
```

Sources: [Examples/SequenceToSequence/CMUDict/Python/Sequence2Sequence.py], [Tests/UnitTests/V2LibraryTests/RecurrentFunctionTests.cpp]

### Cloning and Parameter Sharing

Functions can be cloned with different parameter sharing options:

- `CloneMethod.share`: Share parameters with the original function
- `CloneMethod.clone`: Create new parameters with copied values
- `CloneMethod.freeze`: Convert parameters to constants

This allows for weight sharing, transfer learning, and model reuse.

Sources: [bindings/python/cntk/ops/functions.py]

## Implementation Details

### Internal Graph Representation

Internally, the computational graph is represented by:

1. A network of `Function` objects linked through `Variable` objects
2. Each `PrimitiveFunction` corresponds to a specific operation type
3. `CompositeFunction` represents the whole model by storing all primitive functions

When a model is executed, CNTK typically converts the graph into an optimized execution plan that can run on CPU or GPU.

```mermaid
graph TD
    subgraph "Internal Graph Structure"
        User["User API (Python/C#)"] --> FFunctions["Function Factory Methods<br>(plus, times, etc.)"]
        FFunctions --> PrimitiveF["PrimitiveFunction<br>(implements operations)"]
        FFunctions --> CompositeF["CompositeFunction<br>(contains multiple functions)"]
        CompositeF --> PrimitiveF
        PrimitiveF --> Variables["Variables<br>(inputs, outputs, parameters)"]
        Variables --> Values["Value Objects<br>(holds actual data)"]
        Values --> NDArrayView["NDArrayView<br>(tensor storage)"]
        NDArrayView --> MatrixBase["Matrix Implementation<br>(CPU/GPU)"]
    end
```

Sources: [Source/CNTKv2LibraryDll/CompositeFunction.cpp], [Source/CNTKv2LibraryDll/PrimitiveFunction.cpp]

### Graph Serialization

CNTK can serialize its computational graph to disk, preserving the complete model structure:

1. Function nodes are converted to a dictionary representation
2. Variable information is preserved, including shape and type
3. Parameter values are saved
4. The complete graph topology is maintained

When deserializing, CNTK reconstructs the full computational graph with all connections.

Sources: [Source/CNTKv2LibraryDll/Function.cpp], [Source/CNTKv2LibraryDll/CompositeFunction.cpp]

## Usage Example

This example shows how a simple computational graph is created in CNTK:

```python
import cntk as C

# Define inputs
features = C.input_variable((784,), name='features')
label = C.input_variable((10,), name='labels')

# Define computational graph
h1 = C.layers.Dense(256, activation=C.relu)(features)
h2 = C.layers.Dense(128, activation=C.relu)(h1)
output = C.layers.Dense(10)(h2)

# Define loss and evaluation functions
loss = C.cross_entropy_with_softmax(output, label)
error = C.classification_error(output, label)

# Create a trainer
learner = C.sgd(output.parameters, lr=0.1)
trainer = C.Trainer(output, (loss, error), [learner])
```

The resulting computational graph connects the following nodes:
- Input variable (features)
- Dense layer functions with weights and biases
- Loss function
- Error function

Sources: [Examples/LanguageUnderstanding/ATIS/Python/LanguageUnderstanding.py]

## Conclusion

The computational graph in CNTK is a powerful abstraction that enables complex neural network modeling. It provides:

1. A flexible way to define models using Python or C++
2. Automatic differentiation for training
3. Optimized execution on different hardware
4. Support for both feed-forward and recurrent networks
5. Serialization for model persistence

Understanding the computational graph is key to effectively using and extending CNTK for deep learning applications.

---

# Page: Function Types

# Function Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/ActionsLib/NDLNetworkBuilder.cpp](Source/ActionsLib/NDLNetworkBuilder.cpp)
- [Source/ActionsLib/NetworkDescriptionLanguage.cpp](Source/ActionsLib/NetworkDescriptionLanguage.cpp)
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs](Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs)
- [Source/CNTK/ModelEditLanguage.cpp](Source/CNTK/ModelEditLanguage.cpp)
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
- [Source/Common/Include/Sequences.h](Source/Common/Include/Sequences.h)
- [Source/ComputationNetworkLib/ComputationNetwork.cpp](Source/ComputationNetworkLib/ComputationNetwork.cpp)
- [Source/ComputationNetworkLib/ComputationNetwork.h](Source/ComputationNetworkLib/ComputationNetwork.h)
- [Source/ComputationNetworkLib/ComputationNetworkAnalysis.cpp](Source/ComputationNetworkLib/ComputationNetworkAnalysis.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkBuilder.cpp](Source/ComputationNetworkLib/ComputationNetworkBuilder.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkBuilder.h](Source/ComputationNetworkLib/ComputationNetworkBuilder.h)
- [Source/ComputationNetworkLib/ComputationNetworkEditing.cpp](Source/ComputationNetworkLib/ComputationNetworkEditing.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkEvaluation.cpp](Source/ComputationNetworkLib/ComputationNetworkEvaluation.cpp)
- [Source/ComputationNetworkLib/ComputationNode.cpp](Source/ComputationNetworkLib/ComputationNode.cpp)
- [Source/ComputationNetworkLib/ComputationNode.h](Source/ComputationNetworkLib/ComputationNode.h)
- [Source/ComputationNetworkLib/InputAndParamNodes.cpp](Source/ComputationNetworkLib/InputAndParamNodes.cpp)
- [Source/ComputationNetworkLib/InputAndParamNodes.h](Source/ComputationNetworkLib/InputAndParamNodes.h)
- [Source/ComputationNetworkLib/LinearAlgebraNodes.h](Source/ComputationNetworkLib/LinearAlgebraNodes.h)
- [Source/ComputationNetworkLib/NonlinearityNodes.h](Source/ComputationNetworkLib/NonlinearityNodes.h)
- [Source/ComputationNetworkLib/RecurrentNodes.cpp](Source/ComputationNetworkLib/RecurrentNodes.cpp)
- [Source/ComputationNetworkLib/RecurrentNodes.h](Source/ComputationNetworkLib/RecurrentNodes.h)
- [Source/ComputationNetworkLib/ReshapingNodes.cpp](Source/ComputationNetworkLib/ReshapingNodes.cpp)
- [Source/ComputationNetworkLib/ReshapingNodes.h](Source/ComputationNetworkLib/ReshapingNodes.h)
- [Source/ComputationNetworkLib/TrainingNodes.h](Source/ComputationNetworkLib/TrainingNodes.h)
- [Source/Math/CommonMatrix.h](Source/Math/CommonMatrix.h)
- [Source/Math/TensorOps.h](Source/Math/TensorOps.h)
- [Tests/EndToEndTests/UnitTests/CNTKv2Library/baseline.txt](Tests/EndToEndTests/UnitTests/CNTKv2Library/baseline.txt)
- [Tests/UnitTests/V2LibraryTests/Common.h](Tests/UnitTests/V2LibraryTests/Common.h)
- [Tests/UnitTests/V2LibraryTests/FeedForwardTests.cpp](Tests/UnitTests/V2LibraryTests/FeedForwardTests.cpp)
- [Tests/UnitTests/V2LibraryTests/FunctionTests.cpp](Tests/UnitTests/V2LibraryTests/FunctionTests.cpp)
- [Tests/UnitTests/V2LibraryTests/NDArrayViewTests.cpp](Tests/UnitTests/V2LibraryTests/NDArrayViewTests.cpp)
- [Tests/UnitTests/V2LibraryTests/RecurrentFunctionTests.cpp](Tests/UnitTests/V2LibraryTests/RecurrentFunctionTests.cpp)
- [Tests/UnitTests/V2LibraryTests/SerializationTests.cpp](Tests/UnitTests/V2LibraryTests/SerializationTests.cpp)
- [Tests/UnitTests/V2LibraryTests/TensorTests.cpp](Tests/UnitTests/V2LibraryTests/TensorTests.cpp)
- [Tests/UnitTests/V2LibraryTests/ValueTests.cpp](Tests/UnitTests/V2LibraryTests/ValueTests.cpp)
- [bindings/python/cntk/initializer.py](bindings/python/cntk/initializer.py)
- [bindings/python/cntk/ops/__init__.py](bindings/python/cntk/ops/__init__.py)
- [bindings/python/cntk/ops/tests/reshaping_test.py](bindings/python/cntk/ops/tests/reshaping_test.py)
- [bindings/python/cntk/tests/initializer_test.py](bindings/python/cntk/tests/initializer_test.py)

</details>



The Microsoft Cognitive Toolkit (CNTK) is built around the concept of computational graphs where operations are represented as functions. This document explains the different types of functions in CNTK, their characteristics, and how they work together to form a complete computational network. For information about computational nodes, see [Computational Graph](#2.1).

## Function Class Hierarchy

At its core, CNTK uses a hierarchy of function types to create and manage computational graphs. The `Function` class serves as the base class from which all specific function types derive.

```mermaid
classDiagram
    Function <|-- PrimitiveFunction
    Function <|-- CompositeFunction
    Function <|-- BlockFunction
    CompositeFunction -- PrimitiveFunction : contains
    BlockFunction -- CompositeFunction : encapsulates
    
    class Function {
        +Inputs() : Variables[]
        +Outputs() : Variables[]
        +Output() : Variable
        +Forward() : void
        +Backward() : void
        +Gradients() : void
        #m_name : string
        #m_uid : string
    }
    
    class PrimitiveFunction {
        -m_op : PrimitiveOpType
        +OpType() : PrimitiveOpType
    }
    
    class CompositeFunction {
        -m_allPrimitiveFunctions : Function[]
        -m_rootFunction : Function
        +RootFunction() : Function
    }
    
    class BlockFunction {
        -m_composite : CompositeFunction
        -m_blockArgumentsMap : map
        +BlockRoot() : Function
    }
```

Sources: [Source/CNTKv2LibraryDll/Function.cpp:145-168](Source/CNTKv2LibraryDll/Function.cpp:145-168), [Source/CNTKv2LibraryDll/API/CNTKLibrary.h:141-266](Source/CNTKv2LibraryDll/API/CNTKLibrary.h:141-266)

## 1. Function Base Class

The `Function` class is the abstract base class for all function types in CNTK. It defines common properties and operations shared by all derived function types.

Key characteristics:
- Maintains inputs and outputs as `Variable` objects
- Provides methods for forward and backward propagation
- Supports gradient computation
- Has a name and unique identifier
- Tracks whether gradients are needed for training

```mermaid
graph TD
    subgraph "Function Methods"
        FunctionClass["Function Class"] --> Forward["Forward()"]
        FunctionClass --> Backward["Backward()"]
        FunctionClass --> Gradients["Gradients()"]
        FunctionClass --> Output["Output()"]
        FunctionClass --> Outputs["Outputs()"]
        FunctionClass --> Inputs["Inputs()"]
    end
```

Sources: [Source/CNTKv2LibraryDll/Function.cpp:176-249](Source/CNTKv2LibraryDll/Function.cpp:176-249)

## 2. Primitive Functions

Primitive functions are the atomic building blocks of CNTK computational graphs. Each primitive function represents a single operation like addition, convolution, or activation.

Key characteristics:
- Inherited from `Function` class
- Implements a specific operation type defined by `PrimitiveOpType`
- Examples include: Plus, Minus, Times, Convolution, ReLU, Sigmoid
- Each has specific forward and backward computation logic
- Typically operates on tensors

```mermaid
graph TD
    subgraph "Common Primitive Functions"
        Plus["Plus"] --- ElementwiseOps
        Minus["Minus"] --- ElementwiseOps
        ElementTimes["ElementTimes"] --- ElementwiseOps
        Times["Times"] --- LinearAlgebraOps
        Convolution["Convolution"] --- NeuralNetworkOps
        ReLU["ReLU"] --- ActivationOps
        Sigmoid["Sigmoid"] --- ActivationOps
        Tanh["Tanh"] --- ActivationOps
    end
    
    subgraph "Categories"
        ElementwiseOps["Elementwise Operations"]
        LinearAlgebraOps["Linear Algebra Operations"]
        NeuralNetworkOps["Neural Network Operations"]
        ActivationOps["Activation Functions"]
    end
```

The implementation of primitive functions is spread across multiple files, organized by operation type:

- Linear algebra operations (Plus, Minus, Times) in [Source/ComputationNetworkLib/LinearAlgebraNodes.h:28-290](Source/ComputationNetworkLib/LinearAlgebraNodes.h:28-290)
- Activation functions (ReLU, Sigmoid, Tanh) in [Source/ComputationNetworkLib/NonlinearityNodes.h:134-179](Source/ComputationNetworkLib/NonlinearityNodes.h:134-179)
- Neural network operations (Convolution, Pooling) in separate files

Sources: [Source/CNTKv2LibraryDll/PrimitiveFunction.cpp:31-94](Source/CNTKv2LibraryDll/PrimitiveFunction.cpp:31-94)

## 3. Composite Functions

Composite functions combine multiple primitive functions to form more complex operations. They represent a sub-graph within the larger computational graph.

Key characteristics:
- Contains multiple primitive functions
- Has a root function that defines the output
- Maintains relationships between variables and nodes
- Created by connecting outputs of functions to inputs of other functions

```mermaid
graph TD
    Input["Input Variable"] --> Times1
    W1["Parameter W1"] --> Times1
    Times1["Times (Primitive)"] --> Plus1
    b1["Parameter b1"] --> Plus1
    Plus1["Plus (Primitive)"] --> ReLU1
    ReLU1["ReLU (Primitive)"] --> Output

    subgraph "Composite Function"
        Times1
        Plus1
        ReLU1
    end
```

The diagram above shows a simple composite function that implements a linear layer with ReLU activation. The entire structure together forms a composite function, with ReLU1 as the root function.

Sources: [Source/CNTKv2LibraryDll/CompositeFunction.cpp:87-188](Source/CNTKv2LibraryDll/CompositeFunction.cpp:87-188)

## 4. Block Functions

Block functions encapsulate a composite function to make it appear as a single unit. They're useful for creating reusable network components and implementing hierarchical networks.

Key characteristics:
- Encapsulates a composite function
- Appears externally as a primitive function
- Maps block arguments to composite arguments
- Enables creation of hierarchical networks
- Allows reusing components across the network

```mermaid
graph TD
    Input["Input Variable"] --> BlockFunction
    BlockFunction["Block Function"] --> Output
    
    subgraph "Inside Block Function"
        Internal_Input["Input Variable"] --> Times1
        W1["Parameter W1"] --> Times1
        Times1["Times"] --> Plus1
        b1["Parameter b1"] --> Plus1
        Plus1["Plus"] --> ReLU1
        ReLU1["ReLU"] --> Internal_Output
    end
    
    BlockFunction --- Internal_Input
    BlockFunction --- Internal_Output
```

The diagram shows how a block function encapsulates internal complexity while presenting a simple interface externally. The internals can contain any arbitrary complex network of primitive functions.

Sources: [Source/CNTKv2LibraryDll/Function.cpp:259-281](Source/CNTKv2LibraryDll/Function.cpp:259-281)

## Using Function Types in Practice

Functions are the primary building blocks for creating neural networks in CNTK. Here's how they're used in different contexts:

### Python API

In Python, functions are created using factory methods from the `cntk.ops` module:

```python
import cntk as C

def create_model(features, num_classes):
    # Create parameters (primitive functions)
    W = C.parameter(shape=(features.shape[0], 100))
    b = C.parameter(shape=(100,))
    
    # Create a composite function
    h = C.relu(C.times(features, W) + b)
    
    # Can convert to a block function if needed
    layer = C.as_block(h, [(features, features)], "hidden_layer")
    
    return layer
```

### BrainScript

In BrainScript, functions are defined declaratively:

```
# Layer constructors in BrainScript
LinearLayer {outDim, bias = true, init='glorotUniform'} =
{
    W = ParameterTensor {outDim : Inferred, init=init}
    b = ParameterTensor {outDim, initValue=0}
    
    apply (x) =
        if bias
        then Times (W, x) + b
        else Times (W, x)
}.apply
```

This defines a reusable linear layer that can be composed with other functions to build networks.

Sources: [bindings/python/cntk/ops/__init__.py:30-152](bindings/python/cntk/ops/__init__.py:30-152), [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:31-53](Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:31-53)

## Relationship with ComputationNode Architecture

CNTK has two architectural layers:

1. **Function Layer** (newer, exposed through APIs)
   - `Function`, `PrimitiveFunction`, `CompositeFunction`, and `BlockFunction` classes
   - Better API design with cleaner separation of concerns
   - Primary interface for Python and C# APIs

2. **ComputationNode Layer** (older, internal implementation)
   - `ComputationNode`, `ComputationNodeBase` classes
   - Originally designed for the BrainScript interface
   - Functions are implemented in terms of ComputationNodes

```mermaid
graph TD
    Function["Function API"] --> ComputationNode["ComputationNode Layer"]
    PrimitiveFunction --> PlusNode["PlusNode"]
    PrimitiveFunction --> MinusNode["MinusNode"]
    PrimitiveFunction --> TimesNode["TimesNode"]
    PrimitiveFunction --> ReLUNode["ReLUNode"]
    
    subgraph "User-Facing API"
        Function
        PrimitiveFunction
        CompositeFunction
        BlockFunction
    end
    
    subgraph "Internal Implementation"
        ComputationNode
        PlusNode
        MinusNode
        TimesNode
        ReLUNode
    end
```

The higher-level Function API that users interact with eventually maps to the internal ComputationNode implementation. This design allows backward compatibility while providing a cleaner interface.

Sources: [Source/ComputationNetworkLib/ComputationNode.h:82-455](Source/ComputationNetworkLib/ComputationNode.h:82-455), [Source/CNTKv2LibraryDll/BackCompat.cpp:1-15](Source/CNTKv2LibraryDll/BackCompat.cpp:1-15)

## Summary

- **Primitive Functions**: Basic operations (Plus, Minus, ReLU) that form the building blocks of a network
- **Composite Functions**: Combinations of primitive functions that implement more complex operations
- **Block Functions**: Encapsulation of composite functions to create reusable network components

These function types work together to create the computational graph that defines a neural network model in CNTK.

Sources: [Source/CNTKv2LibraryDll/Function.cpp](Source/CNTKv2LibraryDll/Function.cpp), [Source/CNTKv2LibraryDll/CompositeFunction.cpp](Source/CNTKv2LibraryDll/CompositeFunction.cpp), [Source/CNTKv2LibraryDll/PrimitiveFunction.cpp](Source/CNTKv2LibraryDll/PrimitiveFunction.cpp)

---

# Page: Programming Interfaces

# Programming Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CNTK.Common.props](CNTK.Common.props)
- [Examples/1stSteps/LogisticRegression_FunctionalAPI.py](Examples/1stSteps/LogisticRegression_FunctionalAPI.py)
- [Examples/1stSteps/LogisticRegression_GraphAPI.py](Examples/1stSteps/LogisticRegression_GraphAPI.py)
- [Examples/1stSteps/MNIST_Complex_Training.py](Examples/1stSteps/MNIST_Complex_Training.py)
- [Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/CSTrainingCPUOnlyExamples.csproj](Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/CSTrainingCPUOnlyExamples.csproj)
- [Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/packages.config](Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/packages.config)
- [Examples/TrainingCSharp/CSTrainingGPUExamples/CSTrainingGPUExamples.csproj](Examples/TrainingCSharp/CSTrainingGPUExamples/CSTrainingGPUExamples.csproj)
- [Examples/TrainingCSharp/CSTrainingGPUExamples/packages.config](Examples/TrainingCSharp/CSTrainingGPUExamples/packages.config)
- [Source/ActionsLib/NDLNetworkBuilder.cpp](Source/ActionsLib/NDLNetworkBuilder.cpp)
- [Source/ActionsLib/NetworkDescriptionLanguage.cpp](Source/ActionsLib/NetworkDescriptionLanguage.cpp)
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs](Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs)
- [Source/CNTK/ModelEditLanguage.cpp](Source/CNTK/ModelEditLanguage.cpp)
- [Source/CNTKv2LibraryDll/MinibatchSource.cpp](Source/CNTKv2LibraryDll/MinibatchSource.cpp)
- [Source/CNTKv2LibraryDll/MinibatchSource.h](Source/CNTKv2LibraryDll/MinibatchSource.h)
- [Source/CNTKv2LibraryDll/Trainer.cpp](Source/CNTKv2LibraryDll/Trainer.cpp)
- [Source/CNTKv2LibraryDll/TrainingSession.cpp](Source/CNTKv2LibraryDll/TrainingSession.cpp)
- [Source/Common/Include/Sequences.h](Source/Common/Include/Sequences.h)
- [Source/ComputationNetworkLib/ComputationNetwork.cpp](Source/ComputationNetworkLib/ComputationNetwork.cpp)
- [Source/ComputationNetworkLib/ComputationNetwork.h](Source/ComputationNetworkLib/ComputationNetwork.h)
- [Source/ComputationNetworkLib/ComputationNetworkAnalysis.cpp](Source/ComputationNetworkLib/ComputationNetworkAnalysis.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkBuilder.cpp](Source/ComputationNetworkLib/ComputationNetworkBuilder.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkBuilder.h](Source/ComputationNetworkLib/ComputationNetworkBuilder.h)
- [Source/ComputationNetworkLib/ComputationNetworkEditing.cpp](Source/ComputationNetworkLib/ComputationNetworkEditing.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkEvaluation.cpp](Source/ComputationNetworkLib/ComputationNetworkEvaluation.cpp)
- [Source/ComputationNetworkLib/ComputationNode.cpp](Source/ComputationNetworkLib/ComputationNode.cpp)
- [Source/ComputationNetworkLib/ComputationNode.h](Source/ComputationNetworkLib/ComputationNode.h)
- [Source/ComputationNetworkLib/InputAndParamNodes.cpp](Source/ComputationNetworkLib/InputAndParamNodes.cpp)
- [Source/ComputationNetworkLib/InputAndParamNodes.h](Source/ComputationNetworkLib/InputAndParamNodes.h)
- [Source/ComputationNetworkLib/LinearAlgebraNodes.h](Source/ComputationNetworkLib/LinearAlgebraNodes.h)
- [Source/ComputationNetworkLib/NonlinearityNodes.h](Source/ComputationNetworkLib/NonlinearityNodes.h)
- [Source/ComputationNetworkLib/RecurrentNodes.cpp](Source/ComputationNetworkLib/RecurrentNodes.cpp)
- [Source/ComputationNetworkLib/RecurrentNodes.h](Source/ComputationNetworkLib/RecurrentNodes.h)
- [Source/ComputationNetworkLib/ReshapingNodes.cpp](Source/ComputationNetworkLib/ReshapingNodes.cpp)
- [Source/ComputationNetworkLib/ReshapingNodes.h](Source/ComputationNetworkLib/ReshapingNodes.h)
- [Source/ComputationNetworkLib/TrainingNodes.h](Source/ComputationNetworkLib/TrainingNodes.h)
- [Source/Math/CommonMatrix.h](Source/Math/CommonMatrix.h)
- [Source/Math/TensorOps.h](Source/Math/TensorOps.h)
- [Tests/EndToEndTests/CNTKv2Python/Examples/1st_tests.py](Tests/EndToEndTests/CNTKv2Python/Examples/1st_tests.py)
- [Tests/EndToEndTests/EvalClientTests/CNTKLibraryCSEvalExamplesTest/CNTKLibraryCSEvalExamplesTest.csproj](Tests/EndToEndTests/EvalClientTests/CNTKLibraryCSEvalExamplesTest/CNTKLibraryCSEvalExamplesTest.csproj)
- [Tests/EndToEndTests/EvalClientTests/CSEvalClientTest/CSEvalClientTest.csproj](Tests/EndToEndTests/EvalClientTests/CSEvalClientTest/CSEvalClientTest.csproj)
- [Tests/EndToEndTests/EvalClientTests/JavaEvalTest/baseline.txt](Tests/EndToEndTests/EvalClientTests/JavaEvalTest/baseline.txt)
- [Tests/EndToEndTests/EvalClientTests/JavaEvalTest/run-test](Tests/EndToEndTests/EvalClientTests/JavaEvalTest/run-test)
- [Tests/EndToEndTests/EvalClientTests/JavaEvalTest/src/Main.java](Tests/EndToEndTests/EvalClientTests/JavaEvalTest/src/Main.java)
- [Tests/UnitTests/ManagedEvalTests/ManagedEvalTests.csproj](Tests/UnitTests/ManagedEvalTests/ManagedEvalTests.csproj)
- [bindings/common/CNTKExceptionHandling.i](bindings/common/CNTKExceptionHandling.i)
- [bindings/common/CNTKManagedCommon.i](bindings/common/CNTKManagedCommon.i)
- [bindings/common/CNTKValueExtend.i](bindings/common/CNTKValueExtend.i)
- [bindings/common/CNTKWarnFilters.i](bindings/common/CNTKWarnFilters.i)
- [bindings/csharp/CNTKLibraryManagedDll/CNTKLibraryManagedDll.csproj](bindings/csharp/CNTKLibraryManagedDll/CNTKLibraryManagedDll.csproj)
- [bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj](bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj)
- [bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj.filters](bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj.filters)
- [bindings/csharp/Swig/cntk_cs.i](bindings/csharp/Swig/cntk_cs.i)
- [bindings/java/Swig/CNTKLibraryJavaBinding.vcxproj](bindings/java/Swig/CNTKLibraryJavaBinding.vcxproj)
- [bindings/java/Swig/CNTKLibraryJavaBinding.vcxproj.filters](bindings/java/Swig/CNTKLibraryJavaBinding.vcxproj.filters)
- [bindings/java/Swig/CNTKNativeUtils.java](bindings/java/Swig/CNTKNativeUtils.java)
- [bindings/java/Swig/cntk_java.i](bindings/java/Swig/cntk_java.i)
- [bindings/java/Swig/generate-java-bindings.cmd](bindings/java/Swig/generate-java-bindings.cmd)
- [bindings/java/Swig/post-build.cmd](bindings/java/Swig/post-build.cmd)
- [bindings/java/Swig/std_unordered_map.i](bindings/java/Swig/std_unordered_map.i)
- [bindings/python/build.bat](bindings/python/build.bat)
- [bindings/python/cntk/SwigDeserializer.h](bindings/python/cntk/SwigDeserializer.h)
- [bindings/python/cntk/cntk_py.i](bindings/python/cntk/cntk_py.i)
- [bindings/python/cntk/initializer.py](bindings/python/cntk/initializer.py)
- [bindings/python/cntk/io/__init__.py](bindings/python/cntk/io/__init__.py)
- [bindings/python/cntk/io/tests/io_tests.py](bindings/python/cntk/io/tests/io_tests.py)
- [bindings/python/cntk/ops/tests/reshaping_test.py](bindings/python/cntk/ops/tests/reshaping_test.py)
- [bindings/python/cntk/tests/initializer_test.py](bindings/python/cntk/tests/initializer_test.py)
- [bindings/python/cntk/train/tests/training_session_test.py](bindings/python/cntk/train/tests/training_session_test.py)
- [bindings/python/cntk/train/trainer.py](bindings/python/cntk/train/trainer.py)
- [bindings/python/cntk/train/training_session.py](bindings/python/cntk/train/training_session.py)

</details>



This page provides an overview of the different ways to interact with the Microsoft Cognitive Toolkit (CNTK). CNTK offers multiple programming interfaces to accommodate various development preferences and scenarios: Python API, C# API, and BrainScript. For information about the core computational model that underlies these interfaces, see [Core Architecture](#2).

## Interface Architecture Overview

CNTK's architecture is built around a core C++ implementation, with language bindings for Python and C# generated using SWIG (Simplified Wrapper and Interface Generator). BrainScript provides a specialized language for network definition that interacts directly with the core library.

```mermaid
graph TD
    subgraph "C++ Core Implementation"
        CNTKCore["CNTK Core Library"] --> CNTKLib["CNTKLibrary.h<br>(C++ API)"]
    end
    
    subgraph "Interface Definitions"
        SWIG["SWIG Interface Files"] --> cntk_py["cntk_py.i<br>(Python Binding)"]
        SWIG --> cntk_cs["cntk_cs.i<br>(C# Binding)"]
    end
    
    subgraph "High-Level APIs"
        PythonAPI["Python API"] --> ops["cntk.ops<br>(Operators)"]
        PythonAPI --> layers["cntk.layers<br>(Neural Network Layers)"]
        PythonAPI --> learners["cntk.learners<br>(Optimizers)"]
        PythonAPI --> train["cntk.train<br>(Training)"]
        PythonAPI --> io["cntk.io<br>(Data Pipeline)"]
        
        CSharpAPI["C# API"] --> CSEval["Evaluation API"]
        CSharpAPI --> CSTraining["Training API"]
        
        BrainScript["BrainScript"] --> LayerConstructors["Layer Constructors"]
    end
    
    CNTKLib --> SWIG
    cntk_py --> PythonAPI
    cntk_cs --> CSharpAPI
    CNTKCore --> BrainScript
```

Sources:
- [bindings/python/cntk/cntk_py.i:1-137]
- [bindings/csharp/Swig/cntk_cs.i:1-50]
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:8-100]

## Python API

The Python API is the most comprehensive and widely used interface for CNTK, offering a flexible and intuitive way to define, train, and evaluate neural networks.

### Structure and Components

```mermaid
graph TD
    Python["Python API"] --> Ops["cntk.ops<br>(Basic Operations)"]
    Python --> Layers["cntk.layers<br>(High-level Layers)"]
    Python --> IO["cntk.io<br>(Data Loading)"]
    Python --> Learners["cntk.learners<br>(Optimization)"]
    Python --> Train["cntk.train<br>(Training Loop)"]
    
    Ops --> Variables["Variable<br>(Inputs/Parameters)"]
    Ops --> Functions["Function<br>(Network Definition)"]
    
    IO --> MinibatchSource["MinibatchSource<br>(Data Provider)"]
    IO --> Deserializers["Deserializers<br>(CTF, Image, etc.)"]
    
    Learners --> SGD["SGDLearner"]
    Learners --> Momentum["MomentumSGDLearner"]
    
    Train --> Trainer["Trainer<br>(Training Controller)"]
    Train --> Evaluator["Evaluator<br>(Model Evaluation)"]
```

Sources:
- [bindings/python/cntk/cntk_py.i:37-75]
- [bindings/python/cntk/io/__init__.py:111-157]

### Key Components

#### Data Pipeline (cntk.io)

The `MinibatchSource` class is the primary entry point for feeding data into CNTK models:

```python
from cntk.io import MinibatchSource, CTFDeserializer, StreamDef

# Create a minibatch source for training data
minibatch_source = MinibatchSource(
    CTFDeserializer('data.txt', 
        StreamDef(field='features', shape=input_dim),
        StreamDef(field='labels', shape=num_output_classes))
)
```

The `MinibatchSource` class orchestrates the reading and processing of training data through various deserializers:

| Deserializer | Purpose |
|--------------|---------|
| `CTFDeserializer` | Reads data in CNTK Text Format |
| `ImageDeserializer` | Processes image data |
| `HTKFeatureDeserializer` | Handles HTK feature files |
| `Base64ImageDeserializer` | Processes base64-encoded images |

Sources:
- [bindings/python/cntk/io/__init__.py:111-256]
- [bindings/python/cntk/io/tests/io_tests.py:12-50]

#### Operations and Layers (cntk.ops, cntk.layers)

CNTK provides both low-level operations and high-level layer abstractions:

```python
import cntk as C

# Low-level operations
x = C.input_variable(784)
W = C.parameter(shape=(784, 10))
b = C.parameter(shape=(10))
y = C.times(x, W) + b

# High-level layers
from cntk.layers import Dense
h = Dense(512, activation=C.relu)(x)
```

Sources:
- [bindings/python/cntk/cntk_py.i:37-55]

#### Training and Evaluation (cntk.train)

The training system consists of a `Trainer` that manages the optimization process:

```python
from cntk.learners import sgd
from cntk.train import Trainer

# Create a trainer
trainer = Trainer(model, (loss, eval_metric), [sgd(model.parameters, lr=0.01)])

# Train for one minibatch
trainer.train_minibatch(minibatch_data)
```

Sources:
- [Source/CNTKv2LibraryDll/Trainer.cpp:1-33]

## C# API

The C# API allows developers to integrate CNTK models into .NET applications, with a primary focus on model evaluation and deployment.

### Structure and Components

```mermaid
graph TD
    CSharp["C# API"] --> CSEval["Evaluation API"]
    CSharp --> CSTraining["Training API"]
    
    CSEval --> CSFunction["Function<br>(Model Definition)"]
    CSEval --> CSValue["Value<br>(Data Container)"]
    
    CSTraining --> CSTrainer["Trainer<br>(Training Loop)"]
    CSTraining --> CSLearner["Learner<br>(Optimization)"]
```

The C# API is implemented using SWIG-generated wrappers around the C++ core:

```csharp
using CNTK;

// Load a pre-trained model
Function model = Function.Load(modelPath, DeviceDescriptor.CPUDevice);

// Create input data
Value inputData = Value.CreateBatch(
    NDShape.CreateNDShape(new int[] { inputDim }), 
    inputValues, 
    DeviceDescriptor.CPUDevice);

// Evaluate the model
var inputDataMap = new Dictionary<Variable, Value>() 
    { { model.Arguments[0], inputData } };
var outputDataMap = new Dictionary<Variable, Value>() 
    { { model.Output, null } };
    
model.Evaluate(inputDataMap, outputDataMap, DeviceDescriptor.CPUDevice);
```

Sources:
- [bindings/csharp/Swig/cntk_cs.i:1-186]
- [bindings/csharp/CNTKLibraryManagedDll/CNTKLibraryManagedDll.csproj:1-5]
- [bindings/common/CNTKManagedCommon.i:1-25]

### Key Differences from Python API

The C# API offers similar functionality to the Python API but with some differences:

| Feature | Python API | C# API |
|---------|------------|--------|
| Primary focus | Model definition, training & evaluation | Model evaluation & deployment |
| Data handling | Rich I/O ecosystem | Simpler data loading options |
| Extension | Easy to extend with Python code | Requires C# implementation |
| Integration | Python applications | .NET applications |

Sources:
- [Tests/EndToEndTests/EvalClientTests/CNTKLibraryCSEvalExamplesTest/CNTKLibraryCSEvalExamplesTest.csproj:1-4]

## BrainScript

BrainScript is a domain-specific language designed specifically for defining neural network architectures in CNTK. It provides a concise, declarative syntax for creating complex models.

### Structure and Components

```mermaid
graph TD
    BS["BrainScript"] --> LayerConstructors["Layer Constructors<br>(LinearLayer, DenseLayer, etc.)"]
    BS --> Operations["Basic Operations<br>(Plus, Times, Sigmoid, etc.)"]
    BS --> Composition["Composable Patterns"]
    
    LayerConstructors --> Parameters["Parameter Initialization"]
    LayerConstructors --> LinearLayer["LinearLayer"]
    LayerConstructors --> ConvLayer["ConvolutionalLayer"]
    LayerConstructors --> PoolingLayer["PoolingLayer"]
    LayerConstructors --> RecurrentLayer["RecurrentLSTMLayer"]
    
    Operations --> ElementWise["ElementWise Operations"]
    Operations --> Reduction["Reduction Operations"]
    Operations --> NonLinear["Activation Functions"]
    
    Composition --> Sequential["Sequential<br>(Layer Pipeline)"]
    Composition --> Parallel["Parallel<br>(Multiple Paths)"]
    Composition --> LayerStack["LayerStack<br>(Multi-Layer Networks)"]
```

Sources:
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:8-326]

### Layer Constructors

BrainScript provides a rich library of layer constructors for building neural networks:

```
# Linear layer definition in BrainScript
LinearLayer {outDim, bias = true, init='glorotUniform', initValueScale=1, 
            inputRank=None, mapRank=None, initBias=0} =
{
    W = ParameterTensor {_ConcatArrays (outDim, inputShape), 
                         init=init, initValueScale=initValueScale}
    b = ParameterTensor {outDim, initValue=initBias}
    apply (x) =
        if bias
        then Times (W, x, outputRank=outputRank, 
                   inferInputRankToMap=inferInputRankToMap) + b
        else Times (W, x, outputRank=outputRank, 
                   inferInputRankToMap=inferInputRankToMap)
}.apply

# Using layers to create a model
model = Sequential (
    DenseLayer{1024, activation=ReLU} :
    DenseLayer{512, activation=ReLU} :
    LinearLayer{10}
)
```

Sources:
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:31-53]
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:56-57]

### Composition Patterns

BrainScript supports compositional patterns for creating complex architectures:

```
# Sequential composition (pipeline of layers)
Sequential (arrayOfFunctions) =
{
    fs = _AsArray (arrayOfFunctions)
    Apply (x, N) = if N == 0 then x else fs[N-1](Apply (x, N-1))
    apply (x) = Apply (x, Length (fs))
}.apply

# Layer stack (generate multiple layers with a generator function)
LayerStack {n, c} = Sequential (array[0..n-1] (c))
```

Sources:
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:316-326]
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:341-342]

## Common Concepts Across Interfaces

Regardless of which programming interface you use, these key concepts remain consistent across CNTK:

### Computational Graph

At the core of CNTK is a computational graph where each node represents an operation:

```mermaid
graph TD
    subgraph "Computational Model"
        Function["Function<br>(Computational Graph)"] --> PrimitiveF["PrimitiveFunction<br>(Basic Operations)"]
        Function --> CompositeF["CompositeFunction<br>(Complex Networks)"]
        Function --> Variable["Variable<br>(Inputs, Parameters, Constants)"]
        Function --> Value["Value<br>(Tensor Data)"]
        Value --> NDArrayView["NDArrayView<br>(Data Storage)"]
    end
```

Sources:
- [Source/ComputationNetworkLib/ComputationNode.h:87-151]
- [Source/ComputationNetworkLib/ComputationNetwork.h:42-67]

### Variable Types and Data Flow

CNTK operates on different types of variables:

| Variable Type | Description | Example |
|--------------|-------------|---------|
| Input | External data fed into the network | Feature vectors, images |
| Parameter | Learnable weights and biases | Network weights |
| Constant | Fixed values used in computation | Normalization constants |
| Output | Results produced by network operations | Predictions, loss values |

Sources:
- [Source/ComputationNetworkLib/InputAndParamNodes.h:30-70]

### Training Process

The training system consists of these key components:

```mermaid
graph TD
    subgraph "Training Process"
        Data["Data Pipeline"] --> Forward["Forward Propagation"]
        Forward --> Loss["Loss Computation"]
        Loss --> Backward["Backward Propagation"]
        Backward --> Update["Parameter Update"]
        Update --> Forward
    end
    
    Data --> MinibatchSource["MinibatchSource"]
    Forward --> ComputationNode["ComputationNode::ForwardProp"]
    Loss --> TrainingCriterion["Training Criterion Node"]
    Backward --> ComputationNode2["ComputationNode::BackpropTo"]
    Update --> Learner["SGD/Momentum Learner"]
```

Sources:
- [Source/ComputationNetworkLib/ComputationNetworkEvaluation.cpp:32-55]
- [Source/ComputationNetworkLib/TrainingNodes.h:114-242]
- [Source/ComputationNetworkLib/ComputationNode.cpp:70-131]

## Comparison of Programming Interfaces

Here's a summary comparing the three main programming interfaces:

| Feature | Python API | C# API | BrainScript |
|---------|------------|--------|-------------|
| Primary use case | Research & development | Production deployment | Configuration-based network definition |
| Ease of use | High | Medium | Medium |
| Flexibility | High | Medium | Medium |
| Integration | Python ecosystem | .NET applications | CNTK command-line tools |
| Debugging | Interactive debugging | Visual Studio debugging | Limited debugging capabilities |
| Extensibility | Easy to extend | Requires C# knowledge | Limited to defined constructs |
| Documentation | Extensive | Moderate | Moderate |

Sources:
- [bindings/python/cntk/cntk_py.i:37-75]
- [bindings/csharp/Swig/cntk_cs.i:1-50]
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:8-30]

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples/1stSteps/LogisticRegression_FunctionalAPI.py](Examples/1stSteps/LogisticRegression_FunctionalAPI.py)
- [Examples/1stSteps/LogisticRegression_GraphAPI.py](Examples/1stSteps/LogisticRegression_GraphAPI.py)
- [Examples/1stSteps/MNIST_Complex_Training.py](Examples/1stSteps/MNIST_Complex_Training.py)
- [Examples/Image/Classification/MLP/Python/SimpleMNIST.py](Examples/Image/Classification/MLP/Python/SimpleMNIST.py)
- [Examples/SequenceClassification/SimpleExample/Python/SequenceClassification.py](Examples/SequenceClassification/SimpleExample/Python/SequenceClassification.py)
- [Scripts/install/linux/install-cntk.sh](Scripts/install/linux/install-cntk.sh)
- [Source/CNTKv2LibraryDll/Learner.cpp](Source/CNTKv2LibraryDll/Learner.cpp)
- [Source/CNTKv2LibraryDll/Learner.h](Source/CNTKv2LibraryDll/Learner.h)
- [Source/CNTKv2LibraryDll/MinibatchSource.cpp](Source/CNTKv2LibraryDll/MinibatchSource.cpp)
- [Source/CNTKv2LibraryDll/MinibatchSource.h](Source/CNTKv2LibraryDll/MinibatchSource.h)
- [Source/CNTKv2LibraryDll/Trainer.cpp](Source/CNTKv2LibraryDll/Trainer.cpp)
- [Source/CNTKv2LibraryDll/TrainingSession.cpp](Source/CNTKv2LibraryDll/TrainingSession.cpp)
- [Tests/EndToEndTests/CNTKv2Python/Examples/1st_tests.py](Tests/EndToEndTests/CNTKv2Python/Examples/1st_tests.py)
- [Tests/EndToEndTests/CNTKv2Python/Tutorials/CNTK_301_Image_Recognition_with_Deep_Transfer_Learning_test.py](Tests/EndToEndTests/CNTKv2Python/Tutorials/CNTK_301_Image_Recognition_with_Deep_Transfer_Learning_test.py)
- [Tests/UnitTests/V2LibraryTests/LearnerTests.cpp](Tests/UnitTests/V2LibraryTests/LearnerTests.cpp)
- [Tools/samples.json](Tools/samples.json)
- [Tools/test-samples-json.ps1](Tools/test-samples-json.ps1)
- [Tutorials/CNTK_101_LogisticRegression.ipynb](Tutorials/CNTK_101_LogisticRegression.ipynb)
- [Tutorials/CNTK_102_FeedForward.ipynb](Tutorials/CNTK_102_FeedForward.ipynb)
- [Tutorials/CNTK_103A_MNIST_DataLoader.ipynb](Tutorials/CNTK_103A_MNIST_DataLoader.ipynb)
- [Tutorials/CNTK_202_Language_Understanding.ipynb](Tutorials/CNTK_202_Language_Understanding.ipynb)
- [Tutorials/CNTK_204_Sequence_To_Sequence.ipynb](Tutorials/CNTK_204_Sequence_To_Sequence.ipynb)
- [Tutorials/CNTK_301_Image_Recognition_with_Deep_Transfer_Learning.ipynb](Tutorials/CNTK_301_Image_Recognition_with_Deep_Transfer_Learning.ipynb)
- [Tutorials/NumpyInterop/FeedForwardNet.py](Tutorials/NumpyInterop/FeedForwardNet.py)
- [bindings/python/cntk/SwigDeserializer.h](bindings/python/cntk/SwigDeserializer.h)
- [bindings/python/cntk/cntk_py.i](bindings/python/cntk/cntk_py.i)
- [bindings/python/cntk/io/__init__.py](bindings/python/cntk/io/__init__.py)
- [bindings/python/cntk/io/tests/io_tests.py](bindings/python/cntk/io/tests/io_tests.py)
- [bindings/python/cntk/layers/__init__.py](bindings/python/cntk/layers/__init__.py)
- [bindings/python/cntk/layers/blocks.py](bindings/python/cntk/layers/blocks.py)
- [bindings/python/cntk/layers/higher_order_layers.py](bindings/python/cntk/layers/higher_order_layers.py)
- [bindings/python/cntk/layers/layers.py](bindings/python/cntk/layers/layers.py)
- [bindings/python/cntk/layers/models/__init__.py](bindings/python/cntk/layers/models/__init__.py)
- [bindings/python/cntk/layers/models/attention.py](bindings/python/cntk/layers/models/attention.py)
- [bindings/python/cntk/layers/sequence.py](bindings/python/cntk/layers/sequence.py)
- [bindings/python/cntk/layers/tests/higher_order_layers_test.py](bindings/python/cntk/layers/tests/higher_order_layers_test.py)
- [bindings/python/cntk/layers/tests/layers_test.py](bindings/python/cntk/layers/tests/layers_test.py)
- [bindings/python/cntk/learners/__init__.py](bindings/python/cntk/learners/__init__.py)
- [bindings/python/cntk/learners/tests/learner_test.py](bindings/python/cntk/learners/tests/learner_test.py)
- [bindings/python/cntk/logging/progress_print.py](bindings/python/cntk/logging/progress_print.py)
- [bindings/python/cntk/ops/sequence/__init__.py](bindings/python/cntk/ops/sequence/__init__.py)
- [bindings/python/cntk/ops/tests/function_tests.py](bindings/python/cntk/ops/tests/function_tests.py)
- [bindings/python/cntk/ops/tests/sequence_test.py](bindings/python/cntk/ops/tests/sequence_test.py)
- [bindings/python/cntk/train/tests/training_session_test.py](bindings/python/cntk/train/tests/training_session_test.py)
- [bindings/python/cntk/train/trainer.py](bindings/python/cntk/train/trainer.py)
- [bindings/python/cntk/train/training_session.py](bindings/python/cntk/train/training_session.py)
- [bindings/python/doc/concepts.rst](bindings/python/doc/concepts.rst)
- [bindings/python/doc/conf.py](bindings/python/doc/conf.py)
- [bindings/python/doc/examples.rst](bindings/python/doc/examples.rst)
- [bindings/python/doc/gettingstarted.rst](bindings/python/doc/gettingstarted.rst)
- [bindings/python/doc/index.rst](bindings/python/doc/index.rst)
- [bindings/python/doc/layerref.rst](bindings/python/doc/layerref.rst)
- [bindings/python/doc/sequence.rst](bindings/python/doc/sequence.rst)
- [bindings/python/doc/setup.rst](bindings/python/doc/setup.rst)
- [bindings/python/doc/simplenet.py](bindings/python/doc/simplenet.py)
- [bindings/python/doc/simplernn.py](bindings/python/doc/simplernn.py)
- [bindings/python/doc/test/simplenet_test.py](bindings/python/doc/test/simplenet_test.py)
- [bindings/python/doc/test/simplernn_test.py](bindings/python/doc/test/simplernn_test.py)
- [bindings/python/doc/tutorials.rst](bindings/python/doc/tutorials.rst)
- [bindings/python/setup.py](bindings/python/setup.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the Python API of Microsoft Cognitive Toolkit (CNTK). The Python API offers a powerful interface to build, train, evaluate, and deploy deep learning models using Python. It leverages the computational efficiency of the CNTK C++ core while providing a user-friendly Pythonic experience.

This page focuses on the general architecture, components, and usage patterns of the Python API. For information about specific operations and functions, see [Core Architecture](#2). For specialized topics on data processing and readers, see [Data Processing](#6).

## Architecture Overview

The CNTK Python API is built on top of the C++ core implementation, with SWIG (Simplified Wrapper and Interface Generator) serving as the bridge between the two languages.

```mermaid
flowchart TD
    subgraph "Python API Structure"
        PyUser["Python User Code"]
        PyAPI["CNTK Python API"]
        SWIGLayer["SWIG Interface Layer"]
        CPPCore["CNTK C++ Core Library"]
        
        PyUser --> PyAPI
        PyAPI --> SWIGLayer
        SWIGLayer --> CPPCore
    end
    
    subgraph "High-Level Components"
        IO["IO (MinibatchSource)"]
        Layers["Layers Library"]
        Ops["Operations"]
        Training["Training (Trainer)"]
        Learners["Learners"]
    end
    
    PyAPI --> IO
    PyAPI --> Layers
    PyAPI --> Ops
    PyAPI --> Training
    PyAPI --> Learners
```

Sources: [bindings/python/cntk/cntk_py.i:1-766](), [bindings/python/setup.py:1-297]()

## Key Components

### SWIG Interface

The SWIG interface defines how C++ functionality is exposed to Python. It handles type conversions, memory management, and Python-specific extensions.

```mermaid
flowchart LR
    subgraph "SWIG Interface Components"
        TypeMaps["Type Mappings"]
        RenameRules["Rename Rules"]
        Fragments["Code Fragments"]
        Extensions["Python Extensions"]
    end
    
    TypeMaps --> SWIG[("SWIG Processing")]
    RenameRules --> SWIG
    Fragments --> SWIG
    Extensions --> SWIG
    
    SWIG --> PyModule["_cntk_py Module"]
    PyModule --> PythonWrapper["Python Wrapper Layer"]
```

The SWIG interface provides bidirectional conversions between Python and C++ data types, including:

- Numpy arrays <-> NDArrayView
- Python dictionaries <-> C++ maps
- Python sequences <-> C++ vectors

Sources: [bindings/python/cntk/cntk_py.i:1-766](), [bindings/python/setup.py:226-249]()

### Data Handling

The MinibatchSource is the primary interface for feeding data into CNTK models.

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        DataSource["Data Source\n(Files, Arrays)"]
        Deserializer["Deserializer\n(CTF, Image, etc.)"]
        MBSource["MinibatchSource"]
        StreamInfo["StreamInformation"]
        Minibatch["Minibatch Data"]
        
        DataSource --> Deserializer
        Deserializer --> MBSource
        MBSource --> |"Contains"| StreamInfo
        MBSource --> |"Produces"| Minibatch
    end
    
    subgraph "Common Deserializers"
        CTF["CTFDeserializer"]
        Image["ImageDeserializer"]
        Custom["UserDeserializer"]
    end
    
    Deserializer --> CTF
    Deserializer --> Image
    Deserializer --> Custom
```

MinibatchSource features:
- Efficient data reading and batching
- Support for various data formats
- Randomization and epoch management
- Distributed training support

Sources: [bindings/python/cntk/io/__init__.py:1-543](), [Source/CNTKv2LibraryDll/MinibatchSource.cpp:1-200]()

### Model Building

CNTK offers multiple ways to build models:

1. **Low-level operations** - Direct manipulation of tensors
2. **Layers library** - High-level building blocks for neural networks
3. **Sequential composition** - Easy chaining of operations and layers

```mermaid
flowchart TD
    subgraph "Model Building Approaches"
        LowLevel["Low-level Operations"]
        Layers["Layers Library"]
        Sequential["Sequential Composition"]
    end
    
    subgraph "Common Layer Types"
        Dense["Dense (Fully Connected)"]
        Conv["Convolution"]
        Recurrent["Recurrent (LSTM, GRU)"]
        Embedding["Embedding"]
    end
    
    LowLevel --> |"Builds on"| Function["CNTK Function"]
    Layers --> |"Builds on"| Function
    Sequential --> |"Builds on"| Layers
    
    Layers --> Dense
    Layers --> Conv
    Layers --> Recurrent
    Layers --> Embedding
```

The layers library provides pre-built components like:
- Dense (fully connected) layers
- Convolutional layers
- Recurrent layers (LSTM, GRU)
- Embedding layers
- Normalization layers

Sources: [bindings/python/cntk/layers/layers.py:1-400](), [bindings/python/cntk/layers/blocks.py:1-200](), [bindings/python/cntk/layers/sequence.py:1-200]()

### Training and Evaluation

Training in CNTK involves:
- Defining a model and loss function
- Choosing a learner (optimization algorithm)
- Creating a trainer
- Running the training loop

```mermaid
flowchart TD
    subgraph "Training Components"
        Model["Model Function"]
        Loss["Loss Function"]
        Eval["Evaluation Function"]
        Learners["Learners"]
        
        Model --> Trainer
        Loss --> Trainer
        Eval --> Trainer
        Learners --> Trainer
        
        Trainer --> |"train_minibatch()"| Update["Parameter Updates"]
        Trainer --> |"test_minibatch()"| Metrics["Evaluation Metrics"]
    end
    
    subgraph "Common Learners"
        SGD["SGD"]
        Momentum["MomentumSGD"]
        Adam["Adam"]
        Adagrad["AdaGrad"]
    end
    
    Learners --> SGD
    Learners --> Momentum
    Learners --> Adam
    Learners --> Adagrad
```

CNTK supports various learners (optimization algorithms):
- SGD (Stochastic Gradient Descent)
- Momentum SGD
- Adam
- AdaGrad
- RMSProp
- And more

Sources: [bindings/python/cntk/learners/__init__.py:1-200](), [Source/CNTKv2LibraryDll/Trainer.cpp:1-200](), [Source/CNTKv2LibraryDll/Learner.cpp:1-200]()

## Usage Patterns

### Basic Model Creation and Training

A typical workflow involves:

1. Create input variables
2. Define the model architecture
3. Specify the loss function and evaluation metrics
4. Create a trainer with appropriate learners
5. Process data in minibatches for training and evaluation

Here's the logical flow in a typical CNTK application:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "CNTK Python API"
    participant IO as "IO System"
    participant Trainer as "Trainer"
    
    User->>API: Create input_variable(s)
    User->>API: Build model function
    User->>API: Define loss function
    User->>API: Create learner(s)
    User->>API: Create trainer
    
    User->>IO: Create MinibatchSource
    
    loop Training Loop
        User->>IO: Get next minibatch
        IO->>User: Return minibatch data
        User->>Trainer: Train on minibatch
        Trainer->>User: Return loss/metrics
    end
    
    User->>API: Save trained model
```

Sources: [bindings/python/doc/gettingstarted.rst:1-114](), [Tutorials/CNTK_101_LogisticRegression.ipynb]()

### Working with Sequences

CNTK has special support for sequential data:

1. Sequence input variables
2. Recurrent network layers (LSTM, GRU)
3. Sequence manipulation operations

```mermaid
flowchart LR
    subgraph "Sequence Processing"
        SeqInput["Sequence Input"]
        RNN["Recurrent Layers"]
        SeqOps["Sequence Operations"]
        
        SeqInput --> RNN
        RNN --> |"Output Sequence"| Output
        SeqInput --> SeqOps
        SeqOps --> Output
    end
    
    subgraph "Sequence Operations"
        Slice["sequence.slice"]
        Future["future_value"]
        Past["past_value"]
        Broadcast["sequence.broadcast_as"]
    end
    
    SeqOps --> Slice
    SeqOps --> Future
    SeqOps --> Past
    SeqOps --> Broadcast
```

Sources: [bindings/python/cntk/ops/sequence/__init__.py:1-500](), [bindings/python/cntk/layers/sequence.py:1-200](), [Tutorials/CNTK_204_Sequence_To_Sequence.ipynb]()

## Data Processing

CNTK provides a flexible system for data loading and processing through the MinibatchSource API:

```mermaid
flowchart TD
    subgraph "MinibatchSource Architecture"
        Config["MinibatchSourceConfig"]
        Deserializers["Deserializers"]
        MBSource["MinibatchSource"]
        StreamInfo["StreamInformation"]
        
        Config --> |"Creates"| MBSource
        Deserializers --> Config
        MBSource --> |"Contains"| StreamInfo
        MBSource --> |"next_minibatch()"| MB["Minibatch Data"]
    end
    
    subgraph "Minibatch Data"
        Value["Value Object"]
        NDArrayView["NDArrayView"]
        DeviceData["Device Memory"]
        
        Value --> NDArrayView
        NDArrayView --> DeviceData
    end
```

The MinibatchSource supports:
- Text formats (CTF)
- Image data
- Custom deserializers
- Transformations and preprocessing
- Distributed training

Sources: [bindings/python/cntk/io/__init__.py:1-543](), [bindings/python/cntk/io/tests/io_tests.py:1-200]()

## Transfer Learning and Advanced Models

CNTK supports transfer learning and pre-trained models:

```mermaid
flowchart TD
    subgraph "Transfer Learning"
        PretrainedModel["Pre-trained Model"]
        FreezeWeights["Freeze Weights"]
        ReplaceLastLayer["Replace Last Layer"]
        Finetune["Fine-tune"]
        
        PretrainedModel --> FreezeWeights
        FreezeWeights --> ReplaceLastLayer
        ReplaceLastLayer --> Finetune
    end
    
    subgraph "Pre-trained Models"
        ResNet["ResNet"]
        VGG["VGG"]
        AlexNet["AlexNet"]
    end
    
    PretrainedModel --> ResNet
    PretrainedModel --> VGG
    PretrainedModel --> AlexNet
```

Sources: [Tutorials/CNTK_301_Image_Recognition_with_Deep_Transfer_Learning.ipynb](), [Tools/samples.json:1-100]()

## Performance Considerations

The CNTK Python API is designed for performance while maintaining ease of use:

1. Efficient C++ core implementation
2. GPU acceleration with automatic device selection
3. Distributed training support
4. Memory-efficient data handling

To activate GPU support:
```python
from cntk.device import try_set_default_device, gpu
try_set_default_device(gpu(0))
```

Sources: [bindings/python/doc/gettingstarted.rst:65-70](), [bindings/python/setup.py:200-220]()

## Getting Started

For those new to CNTK, the recommended path is:

1. Start with the getting started guide and simple examples
2. Explore the tutorials from basic to advanced topics
3. Use the layers library for common network architectures
4. Dive into specialized tutorials for specific problem domains

The Python API provides a wide range of tutorials and examples covering:
- Basic classification and regression
- Computer vision and image recognition
- Natural language processing
- Sequence-to-sequence models
- Reinforcement learning

Sources: [bindings/python/doc/tutorials.rst:1-83](), [bindings/python/doc/examples.rst:1-20]()

## Conclusion

The CNTK Python API offers a flexible and efficient framework for deep learning. It combines the performance of a C++ core with the usability of Python, making it suitable for both research and production applications. The layered architecture allows users to work at different levels of abstraction, from low-level operations to high-level layer compositions.

---

# Page: C# and .NET Support

# C# and .NET Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CNTK.Common.props](CNTK.Common.props)
- [CNTK.sln](CNTK.sln)
- [Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/CSTrainingCPUOnlyExamples.csproj](Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/CSTrainingCPUOnlyExamples.csproj)
- [Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/packages.config](Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/packages.config)
- [Examples/TrainingCSharp/CSTrainingGPUExamples/CSTrainingGPUExamples.csproj](Examples/TrainingCSharp/CSTrainingGPUExamples/CSTrainingGPUExamples.csproj)
- [Examples/TrainingCSharp/CSTrainingGPUExamples/packages.config](Examples/TrainingCSharp/CSTrainingGPUExamples/packages.config)
- [Tests/EndToEndTests/EvalClientTests/CNTKLibraryCSEvalExamplesTest/CNTKLibraryCSEvalExamplesTest.csproj](Tests/EndToEndTests/EvalClientTests/CNTKLibraryCSEvalExamplesTest/CNTKLibraryCSEvalExamplesTest.csproj)
- [Tests/EndToEndTests/EvalClientTests/CSEvalClientTest/CSEvalClientTest.csproj](Tests/EndToEndTests/EvalClientTests/CSEvalClientTest/CSEvalClientTest.csproj)
- [Tests/EndToEndTests/EvalClientTests/JavaEvalTest/baseline.txt](Tests/EndToEndTests/EvalClientTests/JavaEvalTest/baseline.txt)
- [Tests/EndToEndTests/EvalClientTests/JavaEvalTest/run-test](Tests/EndToEndTests/EvalClientTests/JavaEvalTest/run-test)
- [Tests/EndToEndTests/EvalClientTests/JavaEvalTest/src/Main.java](Tests/EndToEndTests/EvalClientTests/JavaEvalTest/src/Main.java)
- [Tests/UnitTests/ManagedEvalTests/ManagedEvalTests.csproj](Tests/UnitTests/ManagedEvalTests/ManagedEvalTests.csproj)
- [bindings/common/CNTKExceptionHandling.i](bindings/common/CNTKExceptionHandling.i)
- [bindings/common/CNTKManagedCommon.i](bindings/common/CNTKManagedCommon.i)
- [bindings/common/CNTKValueExtend.i](bindings/common/CNTKValueExtend.i)
- [bindings/common/CNTKWarnFilters.i](bindings/common/CNTKWarnFilters.i)
- [bindings/csharp/CNTKLibraryManagedDll/CNTKLibraryManagedDll.csproj](bindings/csharp/CNTKLibraryManagedDll/CNTKLibraryManagedDll.csproj)
- [bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj](bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj)
- [bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj.filters](bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj.filters)
- [bindings/csharp/Swig/cntk_cs.i](bindings/csharp/Swig/cntk_cs.i)
- [bindings/csharp/Swig/std_unordered_map.i](bindings/csharp/Swig/std_unordered_map.i)
- [bindings/java/Swig/CNTKLibraryJavaBinding.vcxproj](bindings/java/Swig/CNTKLibraryJavaBinding.vcxproj)
- [bindings/java/Swig/CNTKLibraryJavaBinding.vcxproj.filters](bindings/java/Swig/CNTKLibraryJavaBinding.vcxproj.filters)
- [bindings/java/Swig/CNTKNativeUtils.java](bindings/java/Swig/CNTKNativeUtils.java)
- [bindings/java/Swig/cntk_java.i](bindings/java/Swig/cntk_java.i)
- [bindings/java/Swig/generate-java-bindings.cmd](bindings/java/Swig/generate-java-bindings.cmd)
- [bindings/java/Swig/post-build.cmd](bindings/java/Swig/post-build.cmd)
- [bindings/java/Swig/std_unordered_map.i](bindings/java/Swig/std_unordered_map.i)
- [bindings/python/build.bat](bindings/python/build.bat)

</details>



This page documents the C# and .NET integration with the Microsoft Cognitive Toolkit (CNTK). It covers how to use CNTK's deep learning capabilities in C# and .NET applications, explains the architecture of the C# bindings, and provides information on usage patterns for both evaluation and training scenarios.

## Architecture Overview

CNTK's C# bindings are created using SWIG (Simplified Wrapper and Interface Generator), which generates C# wrapper code around the native C++ CNTK library. This approach provides a high-performance integration while maintaining a natural C# programming experience.

```mermaid
flowchart TD
    subgraph "Native Components"
        CNTKCore["CNTK Core Library (C++)"]
        CSBinding["Cntk.Core.CSBinding (C++ DLL)"]
    end
    
    subgraph ".NET Components"
        ManagedDLL["Cntk.Core.Managed (.NET DLL)"]
        ShimClasses["Shim Classes"]
        UserApp["C# User Application"]
    end
    
    CNTKCore --> CSBinding
    CSBinding -- "P/Invoke" --> ManagedDLL
    ManagedDLL --> ShimClasses
    ShimClasses --> UserApp

    classDef native fill:#f9f9f9,stroke:#333
    classDef managed fill:#f9f9f9,stroke:#333
    class CNTKCore,CSBinding native
    class ManagedDLL,ShimClasses,UserApp managed
```

Sources: 
- [bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj:1-144]()
- [bindings/csharp/CNTKLibraryManagedDll/CNTKLibraryManagedDll.csproj:1-175]()
- [bindings/csharp/Swig/cntk_cs.i:1-186]()

The C# binding architecture consists of several layers:

1. **CNTK Core Library**: The native C++ implementation of all CNTK functionality
2. **CNTK CS Binding**: A C++ wrapper DLL (`Cntk.Core.CSBinding-<version>.dll`) generated by SWIG
3. **CNTK Managed Library**: A C# wrapper assembly (`Cntk.Core.Managed-<version>.dll`) that imports the native functions
4. **Shim Classes**: Additional C# classes that provide a more idiomatic .NET experience

## Installation and Setup

### Using NuGet Packages

The easiest way to use CNTK in a C# application is via NuGet packages. Two main packages are available:

- **CNTK.GPU**: For systems with NVIDIA GPU support
- **CNTK.CPUOnly**: For systems without GPU support

To add CNTK to your C# project, install one of these packages using the NuGet Package Manager or the Package Manager Console:

```
Install-Package CNTK.GPU
```

or

```
Install-Package CNTK.CPUOnly
```

The packages include all necessary native libraries and managed wrappers.

Sources:
- [Examples/TrainingCSharp/CSTrainingGPUExamples/packages.config:1-7]()
- [Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/packages.config:1-6]()

### Building from Source

To build the C# bindings from source, you need:

1. Visual Studio 2017 or later
2. SWIG 3.0.12 or later
3. .NET Core SDK 2.0 or later

The build process:
1. SWIG generates C++ wrappers from interface definition files
2. The C++ wrappers are compiled into a native DLL
3. C# proxy classes are compiled into a managed assembly

Sources:
- [bindings/csharp/Swig/CNTKLibraryCSBinding.vcxproj:107-114]()
- [CNTK.Common.props:30-31]()

## Key Classes and Concepts

```mermaid
classDiagram
    class DeviceDescriptor {
        +CPUDevice() DeviceDescriptor
        +GPUDevice(int id) DeviceDescriptor
        +UseDefaultDevice() DeviceDescriptor
        +Id int
        +Type DeviceKind
    }
    
    class Function {
        +Evaluate()
        +Save()
        +Load()
        +Inputs() VariableVector
        +Outputs() VariableVector
        +Arguments() VariableVector
        +Name string
    }
    
    class Variable {
        +Shape NDShape
        +Name string
        +Kind VariableKind
        +DynamicAxes AxisVector
        +IsParameter() bool
        +IsInput() bool
        +IsOutput() bool
    }
    
    class Value {
        +Shape NDShape
        +Data NDArrayView
        +Mask NDMask
        +CreateBatch()
        +CreateSequence()
    }
    
    class Trainer {
        +TrainMinibatch()
        +TestMinibatch()
        +PreviousMinibatchEvaluationAverage()
    }
    
    class MinibatchSource {
        +GetNextMinibatch()
        +TextFormatMinibatchSource()
    }
    
    Function --> "1..*" Variable: uses
    Value --> Variable: for
    Trainer --> Function: trains
    Trainer ..> MinibatchSource: uses
    Function ..> DeviceDescriptor: runs on
```

Sources:
- [bindings/common/CNTKManagedCommon.i:65-79]()
- [bindings/common/CNTKManagedCommon.i:342-352]()
- [bindings/common/CNTKManagedCommon.i:354-361]()
- [bindings/common/CNTKManagedCommon.i:390-395]()

### Core Classes

- **DeviceDescriptor**: Represents computing devices (CPU or GPU) where CNTK operations execute
- **Function**: Represents a computational network or a part of it (neural network model)
- **Variable**: Represents inputs, outputs, parameters or constants in a computational network
- **Value**: Contains actual data (e.g., mini-batches) for variables
- **NDShape**: Describes the shape of tensors used in CNTK
- **NDArrayView**: Provides a view of the underlying data in a specific tensor format
- **Trainer**: Manages the training process for a Function
- **Learner**: Implements specific optimization algorithms (SGD, Adam, etc.)
- **MinibatchSource**: Provides data for training and evaluation

### Memory Management

CNTK C# bindings use a combination of managed and unmanaged resources:

- Native resources are automatically released when the corresponding managed objects are garbage collected
- The `Value` class implements `IDisposable` to allow explicit control over resource cleanup
- Most CNTK objects use reference counting for memory management

Sources:
- [bindings/csharp/Swig/cntk_cs.i:10-28]()

## Evaluation and Training

### Model Evaluation

To evaluate a pre-trained model in C#:

1. Load a model using `Function.Load()`
2. Create input values with appropriate shapes
3. Call `Function.Evaluate()` with the inputs
4. Process the outputs

Example workflow:

```mermaid
flowchart LR
    A["Load Model\nFunction.Load()"] --> B["Create Inputs\nValue.CreateBatch()"]
    B --> C["Evaluate Model\nFunction.Evaluate()"]
    C --> D["Process Outputs\nOutput.CopyVariableValueTo()"]
```

Sources:
- [Tests/EndToEndTests/EvalClientTests/CNTKLibraryCSEvalExamplesTest/CNTKLibraryCSEvalExamplesTest.csproj:1-73]()

### Model Training

To train a model in C#:

1. Define the network topology using `Function` and related API
2. Create a data source with `MinibatchSource`
3. Configure a `Trainer` with appropriate learners
4. Implement the training loop
   - Get mini-batches of data
   - Call `TrainMinibatch()` to update model parameters
   - Periodically test the model using `TestMinibatch()`

Example workflow:

```mermaid
flowchart TD
    A["Define Network\nFunction API"] --> B["Create MinibatchSource"]
    B --> C["Configure Trainer"]
    C --> D["Training Loop"]
    D --> E["Get Minibatch"]
    E --> F["TrainMinibatch()"]
    F --> G["TestMinibatch()"]
    G --> H["Save Model"]
    G --> E
```

Sources:
- [Examples/TrainingCSharp/CSTrainingGPUExamples/CSTrainingGPUExamples.csproj:1-103]()
- [Examples/TrainingCSharp/CSTrainingCPUOnlyExamples/CSTrainingCPUOnlyExamples.csproj:1-100]()

## API Reference

### Key Namespaces

- **CNTK**: Root namespace containing all CNTK functionality
  - **CNTK.Function**: Classes for creating and manipulating networks
  - **CNTK.Learners**: Optimization algorithms
  - **CNTK.Layers**: High-level neural network building blocks
  - **CNTK.Evaluation**: Classes for model evaluation

### Common Operations

The following table summarizes common operations with the CNTK C# API:

| Operation | API Methods | 
|-----------|-------------|
| Device Selection | `DeviceDescriptor.CPUDevice()`, `DeviceDescriptor.GPUDevice(id)`, `DeviceDescriptor.UseDefaultDevice()` |
| Model Loading | `Function.Load(modelPath, device)` |
| Model Saving | `model.Save(modelPath)` |
| Creating Inputs | `Variable.InputVariable(shape, dataType, name)` |
| Evaluation | `Function.Evaluate(inputs, outputs, device)` |
| Batch Creation | `Value.CreateBatch(shape, data, device)`, `Value.CreateSequence(...)` |
| Data Reading | `TextFormatMinibatchSource()`, `CTFDeserializer()` |
| Training Setup | `Trainer.CreateTrainer(model, lossFunction, evaluationFunction, learners)` |
| Optimization | `SGDLearner()`, `MomentumSGDLearner()`, `AdamLearner()` |

Sources:
- [bindings/common/CNTKValueExtend.i:12-156]()
- [bindings/common/CNTKManagedCommon.i:326-332]()

## Example Usage

Here's a high-level overview of how to use CNTK in a C# application for image classification:

1. **Load a pre-trained model**:
   ```csharp
   // Load a pre-trained model
   Function model = Function.Load(modelPath, DeviceDescriptor.CPUDevice());
   Variable inputVar = model.Arguments[0];
   Variable outputVar = model.Output;
   ```

2. **Prepare input data**:
   ```csharp
   // Create input data
   float[] inputData = ProcessImage(imagePath, inputVar.Shape);
   Value inputValue = Value.CreateBatch(inputVar.Shape, inputData, DeviceDescriptor.CPUDevice());
   ```

3. **Evaluate the model**:
   ```csharp
   // Create input/output data maps
   var inputDataMap = new Dictionary<Variable, Value> { { inputVar, inputValue } };
   var outputDataMap = new Dictionary<Variable, Value> { { outputVar, null } };
   
   // Evaluate the model
   model.Evaluate(inputDataMap, outputDataMap, DeviceDescriptor.CPUDevice());
   ```

4. **Process the results**:
   ```csharp
   // Get and process results
   var outputVal = outputDataMap[outputVar];
   float[] predictions = new float[outputVar.Shape.TotalSize];
   outputVal.CopyVariableValueTo(outputVar, predictions);
   
   // Find the class with highest probability
   int predictedClass = predictions.IndexOf(predictions.Max());
   ```

## Limitations and Considerations

When using CNTK with C# and .NET, be aware of these considerations:

1. **Performance**: While the C# API is efficient, the most performance-critical code paths should consider using the native C++ API directly

2. **Memory Management**: Be careful with large data structures, as memory is shared between managed and unmanaged code

3. **API Coverage**: The C# API wraps most of the C++ API, but some advanced features may only be available in C++

4. **Platform Support**: The CNTK C# bindings support Windows and Linux, but not all platforms that .NET Core supports

5. **Threading Model**: CNTK uses its own threading model; be cautious when using CNTK objects across threads

Sources:
- [bindings/csharp/CNTKLibraryManagedDll/CNTKLibraryManagedDll.csproj:7-29]()

## Related Resources

- For information about the Python API, see [Python API](#3.1)
- For information about the core architecture, see [Core Architecture](#2)
- For information about the computational graph, see [Computational Graph](#2.1)

---

# Page: BrainScript

# BrainScript

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/ActionsLib/NDLNetworkBuilder.cpp](Source/ActionsLib/NDLNetworkBuilder.cpp)
- [Source/ActionsLib/NetworkDescriptionLanguage.cpp](Source/ActionsLib/NetworkDescriptionLanguage.cpp)
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs](Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs)
- [Source/CNTK/ModelEditLanguage.cpp](Source/CNTK/ModelEditLanguage.cpp)
- [Source/Common/Include/Sequences.h](Source/Common/Include/Sequences.h)
- [Source/ComputationNetworkLib/ComputationNetwork.cpp](Source/ComputationNetworkLib/ComputationNetwork.cpp)
- [Source/ComputationNetworkLib/ComputationNetwork.h](Source/ComputationNetworkLib/ComputationNetwork.h)
- [Source/ComputationNetworkLib/ComputationNetworkAnalysis.cpp](Source/ComputationNetworkLib/ComputationNetworkAnalysis.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkBuilder.cpp](Source/ComputationNetworkLib/ComputationNetworkBuilder.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkBuilder.h](Source/ComputationNetworkLib/ComputationNetworkBuilder.h)
- [Source/ComputationNetworkLib/ComputationNetworkEditing.cpp](Source/ComputationNetworkLib/ComputationNetworkEditing.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkEvaluation.cpp](Source/ComputationNetworkLib/ComputationNetworkEvaluation.cpp)
- [Source/ComputationNetworkLib/ComputationNode.cpp](Source/ComputationNetworkLib/ComputationNode.cpp)
- [Source/ComputationNetworkLib/ComputationNode.h](Source/ComputationNetworkLib/ComputationNode.h)
- [Source/ComputationNetworkLib/InputAndParamNodes.cpp](Source/ComputationNetworkLib/InputAndParamNodes.cpp)
- [Source/ComputationNetworkLib/InputAndParamNodes.h](Source/ComputationNetworkLib/InputAndParamNodes.h)
- [Source/ComputationNetworkLib/LinearAlgebraNodes.h](Source/ComputationNetworkLib/LinearAlgebraNodes.h)
- [Source/ComputationNetworkLib/NonlinearityNodes.h](Source/ComputationNetworkLib/NonlinearityNodes.h)
- [Source/ComputationNetworkLib/RecurrentNodes.cpp](Source/ComputationNetworkLib/RecurrentNodes.cpp)
- [Source/ComputationNetworkLib/RecurrentNodes.h](Source/ComputationNetworkLib/RecurrentNodes.h)
- [Source/ComputationNetworkLib/ReshapingNodes.cpp](Source/ComputationNetworkLib/ReshapingNodes.cpp)
- [Source/ComputationNetworkLib/ReshapingNodes.h](Source/ComputationNetworkLib/ReshapingNodes.h)
- [Source/ComputationNetworkLib/TrainingNodes.h](Source/ComputationNetworkLib/TrainingNodes.h)
- [Source/Math/CommonMatrix.h](Source/Math/CommonMatrix.h)
- [Source/Math/TensorOps.h](Source/Math/TensorOps.h)
- [bindings/python/cntk/initializer.py](bindings/python/cntk/initializer.py)
- [bindings/python/cntk/ops/tests/reshaping_test.py](bindings/python/cntk/ops/tests/reshaping_test.py)
- [bindings/python/cntk/tests/initializer_test.py](bindings/python/cntk/tests/initializer_test.py)

</details>



BrainScript is a domain-specific functional programming language used for defining neural network architectures in the Microsoft Cognitive Toolkit (CNTK). It provides a concise and expressive way to construct computational graphs with learnable parameters. This document covers BrainScript's syntax, fundamental concepts, and usage patterns for defining neural networks.

For information about the Python API, see [Python API](#3.1). For information about C# and .NET support, see [C# and .NET Support](#3.2).

## Purpose and Role in CNTK

BrainScript serves as one of the programming interfaces to CNTK, allowing users to define computational networks through a functional language specifically designed for neural network construction. While other interfaces like Python and C# exist in CNTK, BrainScript provides a unique text-based representation that emphasizes the functional composition of network components.

```mermaid
graph TD
    subgraph "CNTK Programming Interfaces"
        Python["Python API"]
        CSharp["C# API"]
        BScript["BrainScript"]
    end
    
    subgraph "Core Computation"
        CompGraph["Computation Graph"]
        Function["Function Class"]
        SGD["Training System"]
    end
    
    BScript --> CompGraph
    Python --> CompGraph
    CSharp --> CompGraph
    
    CompGraph --> Function
    Function --> SGD
```

Sources: [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:7-30]()

## Language Concepts

BrainScript is a functional language where:
- Everything is an expression that evaluates to a value
- Functions are first-class citizens that can be passed around as values
- Variables are immutable - once defined, they cannot be changed
- Network components are composed through function composition
- Curly braces `{}` define lexical scopes with the last expression being the return value

### Layer Constructors

The central concept in BrainScript is the **layer constructor** - a function that creates and returns an instance of a learnable function with parameters that will be trained during the learning process.

```mermaid
graph LR
    subgraph "Layer Constructor Call"
        LC["LinearLayer{1024}"] --> |"returns"| FN["Function Object"]
    end
    
    subgraph "Function Application"
        FN --> |"applied to"| Input["Input Data"]
        Input --> |"produces"| Output["Transformed Data"]
    end
    
    subgraph "Parameter Management"
        FN --> |"contains"| W["Weights"]
        FN --> |"contains"| B["Bias"]
        SGD[["SGD Optimizer"]] --> |"updates"| W
        SGD --> |"updates"| B
    end
```

Layer constructors follow a pattern where:
1. They are defined as functions returning an `apply` function
2. They contain learnable parameters (weights, biases)
3. Calling a layer constructor twice creates two independent instances with separate parameters
4. Layer instances can be directly applied to data or composed into more complex networks

Sources: [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:8-29]()

## BrainScript Syntax

### Basic Syntax

```
// Assignment
variable = expression

// Function definition
functionName {param1, param2 = defaultValue} = expression

// Function application
result = functionName(arg1, arg2)

// Object with named fields
obj = { field1 = value1; field2 = value2; ... }

// Accessing last value in scope block
result = { expr1; expr2; expr3 }.expr3
```

### Common Layer Constructors

BrainScript provides several built-in layer constructors for neural network building blocks:

| Layer Constructor | Description | Key Parameters |
|-------------------|-------------|----------------|
| `LinearLayer` | Fully-connected linear projection | `outDim`, `bias`, `init` |
| `DenseLayer` | Linear layer with activation | `outDim`, `activation`, `init` |
| `ConvolutionalLayer` | Convolution operation | `filterShape`, `numOutputChannels`, `stride`, `pad` |
| `RecurrentLSTMLayer` | LSTM recurrent layer | `outputDim`, `enableSelfStabilization` |
| `MaxPoolingLayer` | Max pooling operation | `filterShape`, `stride`, `pad` |
| `AveragePoolingLayer` | Average pooling operation | `filterShape`, `stride`, `pad` |
| `BatchNormalizationLayer` | Batch normalization | `spatialRank`, `normalizationTimeConstant` |

Sources: [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:31-305]()

### Network Composition

BrainScript provides several ways to compose layers into networks:

#### Sequential Composition

`Sequential` applies a sequence of functions in order, passing the output of one function as input to the next:

```
model = Sequential (
    DenseLayer {1024, activation=ReLU} :
    DenseLayer {512, activation=ReLU} :
    LinearLayer {10}
)
```

The above creates a 3-layer network that passes data through each layer in sequence.

#### Parallel Composition

`Parallel` applies multiple functions to the same input and combines the results:

```
model = Parallel (
    ConvolutionalLayer {16, (3:3), pad=true} :
    ConvolutionalLayer {16, (5:5), pad=true},
    combineFunction
)
```

This applies two different convolution operations to the same input and then combines their results using the specified `combineFunction`.

#### Layer Stacking

`LayerStack` generates multiple layers from a lambda expression:

```
model = LayerStack {3, i => MyConvLayer {(32:32:64)[i], (0.0043:1.414:1.414)[i]}}
```

This creates 3 convolution layers with parameters specified by the index `i`.

Sources: [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:313-346]()

## Layer Constructors in Detail

Let's examine the implementation of key layer constructors to understand how they work:

### LinearLayer

```mermaid
flowchart TD
    subgraph "LinearLayer Constructor"
        LC["LinearLayer{outDim, bias=true, init='glorotUniform'}"] --> Params["Parameter Creation"]
        Params --> W["W = ParameterTensor{shape, init}"]
        Params --> B["b = ParameterTensor{outDim}"]
        W --> Apply["apply(x) function"]
        B --> Apply
        Apply --> Times["Times(W, x) + b"]
    end
    
    subgraph "Usage"
        Input["Input x"] --> LC
        LC --> Output["Transformed Output"]
    end
```

`LinearLayer` creates a fully-connected layer that performs the operation `y = Wx + b`, where:
- `W` is a weight matrix
- `b` is an optional bias vector (when `bias=true`)
- `x` is the input
- `y` is the output

Key parameters:
- `outDim`: Output dimension
- `bias`: Whether to include a bias term (default: true)
- `init`: Weight initialization method (default: 'glorotUniform')
- `inputRank`: Number of input dimensions to map (optional)

Sources: [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:32-53]()

### DenseLayer

`DenseLayer` combines a `LinearLayer` with an activation function:

```
DenseLayer{outDim, bias=true, activation=(x=>x), init='glorotUniform'} = 
    Sequential (
        LinearLayer{outDim, bias=bias, init=init} : 
        activation
    )
```

It's a convenient shorthand for the common pattern of a linear transformation followed by a non-linearity.

Sources: [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:56-56]()

### ConvolutionalLayer

The `ConvolutionalLayer` performs a convolution operation on the input:

```
ConvolutionalLayer {
    numOutputChannels,
    filterShape,
    stride = 1,
    pad = false,
    activation = (x=>x),
    init = 'glorotUniform'
}
```

It creates a kernel tensor `W` and optional bias `b`, applying them as a convolution operation.

Sources: [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:77-101]()

### RecurrentLSTMLayer

```
RecurrentLSTMLayer {
    outputDim,
    cellShape = None,
    enableSelfStabilization = false,
    goBackwards = false,
    usePeepholes = false
}
```

Creates an LSTM (Long Short-Term Memory) recurrent layer with the specified output dimension and options.

Sources: [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:164-193]()

## Network Definition Example

Here's an example of a complete network definition in BrainScript:

```
# Input features
features = Input {2000}

# First hidden layer with ReLU activation
h1 = DenseLayer {1024, activation=ReLU} (features)

# Second hidden layer with ReLU activation
h2 = DenseLayer {512, activation=ReLU} (h1)

# Output layer (10 classes)
z = LinearLayer {10} (h2)

# Loss function and output
ce = CrossEntropyWithSoftmax (labels, z)
err = ClassificationError (labels, z)

# Output and criteria nodes
outputNodes = (z)
criterionNodes = (ce)
evaluationNodes = (err)
```

This defines a simple feed-forward neural network with two hidden layers for classification.

## BrainScript Integration with CNTK

BrainScript code is processed through several steps before execution:

```mermaid
flowchart LR
    subgraph "BrainScript Processing"
        BS["BrainScript Code"] --> Parse["Parsing"]
        Parse --> AST["Abstract Syntax Tree"]
        AST --> CN["Computation Nodes"]
        CN --> CNet["Computation Network"]
    end
    
    subgraph "Execution"
        CNet --> Forward["Forward Propagation"]
        Forward --> Loss["Loss Computation"]
        Loss --> Backward["Backward Propagation"]
        Backward --> Update["Parameter Update"]
        Update --> Forward
    end
```

1. The BrainScript code is parsed into an abstract syntax tree
2. The tree is converted into a graph of computation nodes
3. The computation network is validated and compiled
4. The network can then be used for training or evaluation

When BrainScript is used, it interacts with several key components of CNTK:

1. **Computation Nodes**: BrainScript expressions are translated into computation nodes that represent operations like matrix multiplication, activation functions, etc.
2. **Parameter Tensors**: Layer constructors create parameter tensors for weights and biases
3. **Computation Network**: The full network structure is compiled into a computation network that represents the data flow

Sources: [Source/ComputationNetworkLib/ComputationNetwork.h:73-108](), [Source/ComputationNetworkLib/ComputationNetworkBuilder.cpp:30-90]()

## Memory Management and Execution

BrainScript constructs are translated into CNTK's internal representation, where:

- Parameters are stored as matrices or tensors, represented by the `ParameterTensor` in BrainScript
- Computation happens through forward and backward propagation through the network
- The optimizer (like SGD) updates the parameters based on gradients

For operation aliases, BrainScript provides convenient shortcuts to CNTK operations:

```
Times                   = CNTK2.Times
ElementTimes            = CNTK2.ElementTimes
Plus                    = CNTK2.Plus
Minus                   = CNTK2.Minus
Log                     = CNTK2.Log
Exp                     = CNTK2.Exp
Sigmoid                 = CNTK2.Sigmoid
Tanh                    = CNTK2.Tanh
ReLU                    = CNTK2.ReLU
```

Sources: [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:348-377]()

## Comparison with Other CNTK Interfaces

| Feature | BrainScript | Python API | C# API |
|---------|-------------|------------|--------|
| **Syntax Style** | Functional | Object-oriented | Object-oriented |
| **Learning Curve** | Steeper | Gentler | Moderate |
| **Flexibility** | High for network definition | High overall | Moderate |
| **Integration** | Native CNTK | Python ecosystem | .NET ecosystem |
| **Documentation** | Limited | Extensive | Moderate |
| **Best For** | Low-level network definition | General use, research | .NET applications |

BrainScript is particularly useful when:
- You need fine-grained control over the computational graph
- You prefer a functional programming style
- You want to define complex network architectures concisely
- You're working directly with CNTK's core components

## Conclusion

BrainScript provides a powerful domain-specific language for defining neural networks in CNTK. Its functional nature makes it well-suited for expressing the computational graphs that underlie neural networks. While it has a steeper learning curve than some other interfaces, it offers a concise and expressive way to define complex network architectures.

For modern development, the Python API is generally recommended for most users due to its more extensive documentation and ecosystem integration. However, understanding BrainScript can be valuable for comprehending CNTK's internal operations and for working with legacy CNTK models.

Sources: [Source/ComputationNetworkLib/ComputationNetwork.h:33-66](), [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:1-555]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [Source/ActionsLib/Actions.h](Source/ActionsLib/Actions.h)
- [Source/ActionsLib/EvalActions.cpp](Source/ActionsLib/EvalActions.cpp)
- [Source/ActionsLib/NetworkFactory.cpp](Source/ActionsLib/NetworkFactory.cpp)
- [Source/CNTKv2LibraryDll/Learner.cpp](Source/CNTKv2LibraryDll/Learner.cpp)
- [Source/CNTKv2LibraryDll/Learner.h](Source/CNTKv2LibraryDll/Learner.h)
- [Source/ComputationNetworkLib/ComputationNetworkScripting.cpp](Source/ComputationNetworkLib/ComputationNetworkScripting.cpp)
- [Source/SGDLib/DataReaderHelpers.h](Source/SGDLib/DataReaderHelpers.h)
- [Source/SGDLib/SGD.cpp](Source/SGDLib/SGD.cpp)
- [Source/SGDLib/SGD.h](Source/SGDLib/SGD.h)
- [Source/SGDLib/SimpleEvaluator.h](Source/SGDLib/SimpleEvaluator.h)
- [Source/SGDLib/SimpleOutputWriter.h](Source/SGDLib/SimpleOutputWriter.h)
- [Tests/UnitTests/V2LibraryTests/LearnerTests.cpp](Tests/UnitTests/V2LibraryTests/LearnerTests.cpp)
- [bindings/python/cntk/layers/__init__.py](bindings/python/cntk/layers/__init__.py)
- [bindings/python/cntk/layers/blocks.py](bindings/python/cntk/layers/blocks.py)
- [bindings/python/cntk/layers/higher_order_layers.py](bindings/python/cntk/layers/higher_order_layers.py)
- [bindings/python/cntk/layers/layers.py](bindings/python/cntk/layers/layers.py)
- [bindings/python/cntk/layers/models/__init__.py](bindings/python/cntk/layers/models/__init__.py)
- [bindings/python/cntk/layers/models/attention.py](bindings/python/cntk/layers/models/attention.py)
- [bindings/python/cntk/layers/sequence.py](bindings/python/cntk/layers/sequence.py)
- [bindings/python/cntk/layers/tests/higher_order_layers_test.py](bindings/python/cntk/layers/tests/higher_order_layers_test.py)
- [bindings/python/cntk/layers/tests/layers_test.py](bindings/python/cntk/layers/tests/layers_test.py)
- [bindings/python/cntk/learners/__init__.py](bindings/python/cntk/learners/__init__.py)
- [bindings/python/cntk/learners/tests/learner_test.py](bindings/python/cntk/learners/tests/learner_test.py)
- [bindings/python/cntk/logging/progress_print.py](bindings/python/cntk/logging/progress_print.py)
- [bindings/python/cntk/ops/sequence/__init__.py](bindings/python/cntk/ops/sequence/__init__.py)
- [bindings/python/cntk/ops/tests/function_tests.py](bindings/python/cntk/ops/tests/function_tests.py)
- [bindings/python/cntk/ops/tests/sequence_test.py](bindings/python/cntk/ops/tests/sequence_test.py)
- [bindings/python/doc/layerref.rst](bindings/python/doc/layerref.rst)

</details>



This wiki page documents the training system in CNTK, explaining the architecture, components, and processes involved in training neural networks. It covers how model training works, the optimization algorithms available, distributed training capabilities, and evaluation mechanisms.

For information about the computational graph that represents neural networks, see [Core Architecture](#2). For information about data reading and processing, see [Data Processing](#6).

## Training System Architecture

The CNTK training system revolves around the `SGD` class (despite its name, it supports many optimization algorithms beyond just SGD). This class orchestrates the training process, working with other components to implement a complete training pipeline.

```mermaid
graph TD
    subgraph "Training Components"
        SGD["SGD Class<br>(Training Loop)"] --> Learners["Learners<br>(Optimization Algorithms)"]
        SGD --> Evaluator["SimpleEvaluator<br>(Model Testing)"]
        SGD --> DistTraining["Distributed Training<br>(Parallelization)"]
    end
    
    subgraph "Data Pipeline"
        DataReader["IDataReader"] --> SGD
    end
    
    subgraph "Model"
        Network["ComputationNetwork<br>(Neural Network)"] --> SGD
    end
    
    Learners --> SGDOpt["SGD"]
    Learners --> Momentum["MomentumSGD"]
    Learners --> Adam["Adam"]
    Learners --> AdaGrad["AdaGrad"]
    Learners --> RMSProp["RMSProp"]
    
    DistTraining --> DataParallel["Data Parallel SGD"]
    DistTraining --> ModelAvg["Model Averaging"]
    DistTraining --> BlockMomentum["Block Momentum SGD"]
    DistTraining --> ASGD["Async SGD"]
```

Sources: [Source/SGDLib/SGD.h:356-364](), [Source/SGDLib/SGD.cpp:45-57]()

## Training Process

The training process in CNTK follows a typical epoch-based approach with minibatch processing. The main training logic is implemented in the `TrainOrAdaptModel` method of the `SGD` class.

```mermaid
flowchart TD
    Start["Start Training"] --> Init["Initialize Network & Parameters"]
    Init --> EpochLoop["For Each Epoch"]
    EpochLoop --> SetParams["Set Dropout & BatchNorm Parameters"]
    SetParams --> SetLR["Set Learning Rate"]
    SetLR --> MBLoop["For Each Minibatch"]
    MBLoop --> ReadData["Get Minibatch Data"]
    ReadData --> Forward["Forward Pass"]
    Forward --> Backward["Backward Pass"]
    Backward --> UpdateParams["Update Parameters"]
    UpdateParams --> MBEnd{{"More Minibatches?"}}
    MBEnd -- Yes --> MBLoop
    MBEnd -- No --> Evaluate["Evaluate on Validation Set"]
    Evaluate --> SaveCP["Save Checkpoint"]
    SaveCP --> EpochEnd{{"More Epochs?"}}
    EpochEnd -- Yes --> EpochLoop
    EpochEnd -- No --> End["End Training"]
```

Sources: [Source/SGDLib/SGD.cpp:200-896]()

The training loop:

1. **Initialization**: Sets up network, allocates matrices for parameters and gradients
2. **For Each Epoch**: 
   - Sets dropout rate and batch normalization parameters for this epoch
   - Adjusts learning rate according to schedule or search algorithm
   - Processes all minibatches
3. **Minibatch Processing**:
   - Reads data from the data reader
   - Performs forward and backward passes to compute gradients
   - Updates parameters using the selected optimization algorithm
4. **Evaluation**: Evaluates performance on validation data
5. **Checkpointing**: Saves model state for later resumption

Sources: [Source/SGDLib/SGD.cpp:540-540](), [Source/SGDLib/SGD.cpp:562-562]()

## Parameter Updates and Learners

CNTK supports various optimization algorithms through its learner system. The C++ implementation in `SGD` class provides several update methods, while the Python API offers a more extensive set of learners.

```mermaid
graph TD
    subgraph "C++ Implementation"
        SGDClass["SGD Class"] --> GradTypes["Gradient Update Types"]
        GradTypes --> None["None"]
        GradTypes --> AdaGrad["AdaGrad"]
        GradTypes --> RmsProp["RMSProp"]
        GradTypes --> FSAdaGrad["FSAdaGrad"]
        GradTypes --> Adam["Adam"]
    end
    
    subgraph "Python API"
        LearnerBase["Learner Base Class"] --> PyLearners["Python Learners"]
        PyLearners --> PySGD["sgd()"]
        PyLearners --> PyMomentum["momentum_sgd()"]
        PyLearners --> PyNesterov["nesterov()"]
        PyLearners --> PyAdaGrad["adagrad()"]
        PyLearners --> PyRMSProp["rmsprop()"]
        PyLearners --> PyAdam["adam()"]
        PyLearners --> PyAdaDelta["adadelta()"]
        PyLearners --> PyFSAdaGrad["fsadagrad()"]
    end
```

Sources: [Source/SGDLib/SGD.h:56-61](), [bindings/python/cntk/learners/__init__.py:10-20]()

The parameter update process involves:

1. **Gradient Computation**: Computing gradients via backpropagation
2. **Gradient Processing**: Optional clipping, normalization, etc.
3. **Parameter Update**: Applying the specific update rule of the chosen optimizer
4. **Momentum**: Applying momentum if configured

The update rule is implemented in `UpdateWeights()` method in the `SGD` class, which selects the appropriate update rule based on the configured gradient update type.

Sources: [Source/SGDLib/SGD.cpp:539-547](), [Source/CNTKv2LibraryDll/Learner.cpp:108-129]()

## Distributed Training

CNTK supports multiple methods for distributed training, enabling parallel execution across multiple GPUs or compute nodes:

```mermaid
graph TD
    subgraph "Parallelization Methods"
        ParallelMethods["SGD Parallelization Methods"] --> DataParallelSGD["dataParallelSGD<br>(1-bit SGD)"]
        ParallelMethods --> ModelAveragingSGD["modelAveragingSGD"]
        ParallelMethods --> BlockMomentumSGD["blockMomentumSGD"]
        ParallelMethods --> DataParallelASGD["dataParallelASGD<br>(Async SGD)"]
        ParallelMethods --> ModelParallelSGD["modelParallelSGD<br>(Currently Unsupported)"]
    end
    
    DataParallelSGD --> BitQuant["Bit Quantization<br>for Communication"]
    ModelAveragingSGD --> SyncAvg["Synchronized<br>Parameter Averaging"]
    BlockMomentumSGD --> BM["Block-wise Updates<br>with Momentum"]
    DataParallelASGD --> Async["Asynchronous<br>Parameter Updates"]
```

Sources: [Source/SGDLib/SGD.h:64-75]()

The key distributed training methods are:

1. **Data Parallel SGD**: Each worker processes different data and aggregates gradients. Uses 1-bit quantization to reduce communication bandwidth.
2. **Model Averaging SGD**: Each worker trains independently, then parameters are averaged periodically.
3. **Block Momentum SGD**: Combines local updates with momentum applied at the global level.
4. **Data Parallel ASGD**: Asynchronous SGD where workers don't wait for each other.

The distributed training infrastructure is initialized in the methods `InitDistGradAgg()` and `InitModelAggregationHandler()`.

Sources: [Source/SGDLib/SGD.cpp:432-438](), [Source/SGDLib/SGD.cpp:536-536]()

## Evaluation During Training

The `SimpleEvaluator` class handles model evaluation during training:

```mermaid
flowchart TD
    StartEval["Start Evaluation"] --> AllocMatrices["Allocate Matrices"]
    AllocMatrices --> PrepareNodes["Prepare Evaluation Nodes"]
    PrepareNodes --> StartMBLoop["Start Minibatch Loop"]
    StartMBLoop --> MBLoop["For Each Minibatch"]
    MBLoop --> ReadData["Read Evaluation Data"]
    ReadData --> ForwardProp["Forward Propagation"]
    ForwardProp --> ComputeErrors["Compute Evaluation Metrics"]
    ComputeErrors --> MBEnd{{"More Minibatches?"}}
    MBEnd -- Yes --> MBLoop
    MBEnd -- No --> AggregateResults["Aggregate Results"]
    AggregateResults --> ReturnResults["Return Evaluation Metrics"]
```

Sources: [Source/SGDLib/SimpleEvaluator.h:35-102]()

Evaluation metrics:
- **Training Loss**: Loss on training data
- **Validation Metrics**: Loss and additional metrics on validation data
- **Custom Evaluation Nodes**: User-defined evaluation criteria

The evaluation results are used for:
- Monitoring training progress
- Learning rate adjustment
- Early stopping decisions
- Selecting the best model checkpoint

Sources: [Source/SGDLib/SGD.cpp:732-769]()

## Advanced Training Features

CNTK provides several advanced features to improve training:

### Learning Rate Control

- **Learning Rate Schedules**: Predefined or custom schedules for learning rate decay
- **Automatic Learning Rate Search**: Finds optimal learning rate automatically
- **Adaptive Learning Rate**: Adjusts based on validation performance

Sources: [Source/SGDLib/SGD.h:243-255](), [Source/SGDLib/SGD.cpp:575-600]()

### Minibatch Size Adaptation

The system can automatically determine the optimal minibatch size:

```mermaid
flowchart TD
    StartAdapt["AdaptiveMinibatchSizing"] --> SearchMB["SearchForBestMinibatchSize"]
    SearchMB --> ProcessSmall["Process Small Subset of Data"]
    ProcessSmall --> TryDiffSizes["Try Different Minibatch Sizes"]
    TryDiffSizes --> FindOptimal["Find Optimal Size Based on Loss"]
    FindOptimal --> ReturnSize["Return Optimal Minibatch Size"]
```

Sources: [Source/SGDLib/SGD.cpp:625-650]()

### Gradient Handling

- **Gradient Clipping**: Prevents exploding gradients
- **L1/L2 Regularization**: Reduces overfitting
- **Gradient Normalization**: Improves training stability

Sources: [Source/SGDLib/SGD.h:228-229](), [Source/CNTKv2LibraryDll/Learner.cpp:132-153]()

### Checkpointing

CNTK provides robust checkpointing to save and restore training state:

- **Model Parameters**: Network weights and biases
- **Training Progress**: Epoch, samples seen, etc.
- **Optimizer State**: Smoothed gradients, momentum, etc.
- **Best Model Selection**: Keeping best model based on validation metrics

Sources: [Source/SGDLib/SGD.cpp:456-456](), [Source/SGDLib/SGD.cpp:566-585]()

## Python Training API

The Python API provides a more user-friendly interface to the training system through the `Trainer` class:

```python
# Create a learner
learner = C.sgd(model.parameters, lr=0.1)

# Create a trainer
trainer = C.Trainer(model, (loss, eval_error), [learner])

# Training loop
for epoch in range(num_epochs):
    for x, y in data:
        # Train on a minibatch
        trainer.train_minibatch({input_var: x, label_var: y})
        
    # Print progress
    print(f"Epoch {epoch}: Loss = {trainer.previous_minibatch_loss_average}")
```

The Python API maps to the underlying C++ implementation:
- `Trainer` wraps the C++ training infrastructure
- `Learner` classes implement optimization algorithms
- `MinibatchSource` provides data to the training process
- `ProgressPrinter` displays training progress

Sources: [bindings/python/cntk/layers/layers.py:1-152](), [bindings/python/cntk/learners/__init__.py:86-121]()

## Integration with Other Systems

The training system integrates with other parts of CNTK:

```mermaid
graph TD
    DataReader["Data Reader System"] --> |"Provides Data"| Training["Training System"]
    ComputationGraph["Computation Graph"] --> |"Executes Model"| Training
    Training --> |"Updates"| Parameters["Model Parameters"]
    Training --> |"Outputs"| ModelFile["Trained Model"]
    Training --> |"Reports"| Metrics["Training Metrics"]
    
    TensorBoard["TensorBoard Integration"] --> |"Visualizes"| Metrics
    Checkpointing["Checkpointing System"] --> |"Saves/Loads"| Training
```

Sources: [Source/SGDLib/SGD.cpp:533-538](), [Source/SGDLib/DataReaderHelpers.h:34-42]()

The training system communicates with:
- **Data Readers**: To get training and validation data
- **Computation Network**: To perform forward and backward passes
- **Evaluation System**: To compute metrics on validation data
- **Serialization System**: To save and load checkpoints
- **Logging System**: To report training progress

Sources: [Source/SGDLib/SGD.cpp:65-108](), [Source/SGDLib/SGD.cpp:415-433]()

---

# Page: SGD Implementation

# SGD Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [Source/ActionsLib/Actions.h](Source/ActionsLib/Actions.h)
- [Source/ActionsLib/EvalActions.cpp](Source/ActionsLib/EvalActions.cpp)
- [Source/ActionsLib/NetworkFactory.cpp](Source/ActionsLib/NetworkFactory.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkScripting.cpp](Source/ComputationNetworkLib/ComputationNetworkScripting.cpp)
- [Source/SGDLib/DataReaderHelpers.h](Source/SGDLib/DataReaderHelpers.h)
- [Source/SGDLib/SGD.cpp](Source/SGDLib/SGD.cpp)
- [Source/SGDLib/SGD.h](Source/SGDLib/SGD.h)
- [Source/SGDLib/SimpleEvaluator.h](Source/SGDLib/SimpleEvaluator.h)
- [Source/SGDLib/SimpleOutputWriter.h](Source/SGDLib/SimpleOutputWriter.h)

</details>



This page documents the Stochastic Gradient Descent (SGD) implementation in CNTK, which serves as the core training algorithm for neural networks. It covers the SGD class design, training workflow, parallelization methods, and advanced features like adaptive learning rates and minibatch sizing. For details about the available optimization algorithms, see [Learners and Optimizers](#4.2).

## Overview of SGD Implementation

The SGD implementation in CNTK is built around the `SGD` class template, which can be instantiated with different numeric types (half, float, double) for varying precision requirements. This class orchestrates the training process by managing epochs, minibatches, and weight updates while supporting various optimization techniques and distributed training scenarios.

The SGD class is designed to:
- Perform end-to-end training with checkpointing
- Support model adaptation (transfer learning)
- Enable different parallelization strategies
- Provide adaptive learning rate and minibatch sizing
- Support various gradient update methods (SGD with momentum, RMSProp, Adam, etc.)

Sources: [Source/SGDLib/SGD.h:353-669](), [Source/SGDLib/SGD.cpp:51-57]()

## Architecture and Class Structure

The SGD implementation follows a hierarchical design with configuration parameters separated from the training logic.

```mermaid
classDiagram
    class SGDParams {
        +m_learningRatesParam
        +m_momentumParam
        +m_mbSize
        +m_maxEpochs
        +m_dropoutRates
        +m_gradType
        +m_parallelizationMethod
        +GetLearningRatePerSample()
        +GetMomentumPerSample()
    }
    
    class SGD~ElemType~ {
        -m_modelPath
        -m_criteriaBestEpoch
        -m_distGradAgg
        -TrainOrAdaptModel()
        -TrainOneEpoch()
        -UpdateWeights()
        -AdaptiveMinibatchSizing()
        -SearchForBestLearnRate()
        +Train()
        +Adapt()
    }
    
    SGDParams <|-- SGD~ElemType~
    
    class ParallelizationMethod {
        <<enumeration>>
        none
        dataParallelSGD
        modelAveragingSGD
        blockMomentumSGD
        dataParallelASGD
    }
    
    class GradientsUpdateType {
        <<enumeration>>
        None
        AdaGrad
        RmsProp
        FSAdaGrad
        Adam
    }
    
    class LearningRateSearchAlgorithm {
        <<enumeration>>
        None
        AdjustAfterEpoch
        SearchBeforeEpoch
    }
    
    SGDParams --> ParallelizationMethod
    SGDParams --> GradientsUpdateType
    SGDParams --> LearningRateSearchAlgorithm
```

Sources: [Source/SGDLib/SGD.h:135-350](). [Source/SGDLib/SGD.h:41-75]()

## Training Workflow

The training workflow in CNTK's SGD implementation follows a hierarchical structure of epochs, minibatches, and sub-minibatches, with various points for evaluation, checkpointing, and parameter adjustments.

```mermaid
flowchart TD
    Init["Initialize Network\nand Parameters"] --> LoadCheckpoint["Load Checkpoint\n(if continuing)"]
    LoadCheckpoint --> StartEpoch["Start Epoch Loop"]
    
    StartEpoch --> |"For each epoch"| SetDropout["Set Dropout Rate\nand Learning Rate"]
    SetDropout --> MB["Start Minibatch Loop"]
    
    MB --> |"For each minibatch"| Forward["Forward Pass"]
    Forward --> Backward["Backward Pass\n(Compute Gradients)"]
    Backward --> ParallelSync["Parallel Synchronization\n(if distributed)"]
    ParallelSync --> UpdateWeights["Update Weights\n(SGD/Adam/RMSProp)"]
    UpdateWeights --> NextMB["Next Minibatch"]
    
    NextMB --> |"More minibatches"| Forward
    NextMB --> |"Epoch complete"| EvalTrain["Evaluate Training Set"]
    
    EvalTrain --> EvalValid["Evaluate Validation Set\n(if available)"]
    EvalValid --> CheckLR["Check/Adjust Learning Rate"]
    CheckLR --> SaveModel["Save Model Checkpoint"]
    SaveModel --> |"More epochs"| StartEpoch
    SaveModel --> |"Training complete"| End["End Training"]
```

Sources: [Source/SGDLib/SGD.cpp:63-105](), [Source/SGDLib/SGD.cpp:200-535]()

### Training Process Details

1. **Initialization**: The SGD implementation starts by initializing the network, loading parameters, and setting up data readers.

2. **Epoch Loop**: For each epoch, the system:
   - Sets the dropout rate and learning rate for the current epoch
   - Determines the minibatch size (fixed or adaptively)
   - Performs training on all minibatches
   - Evaluates performance on training and validation sets
   - Adjusts learning rates if needed
   - Creates checkpoints for model recovery

3. **Minibatch Loop**: For each minibatch, the system:
   - Fetches data from the reader
   - Performs forward and backward passes
   - Computes gradients
   - Synchronizes gradients in distributed scenarios
   - Updates weights using the chosen optimization algorithm
   
4. **Weight Updates**: The system supports multiple gradient update methods:
   - SGD with momentum (including Nesterov momentum)
   - AdaGrad for adaptive learning rates
   - RMSProp for adaptive learning rates with decay
   - FSAdaGrad (Full-Sample AdaGrad) for speech scenarios
   - Adam optimizer

Sources: [Source/SGDLib/SGD.cpp:541-731](), [Source/SGDLib/SGD.h:540-555]()

## Parallelization Strategies

CNTK supports several parallelization methods for distributed training, each with different trade-offs:

```mermaid
graph TD
    subgraph "Parallelization Methods"
        SGD["SGD"] --> DP["Data Parallel SGD\n(1-bit SGD)"]
        SGD --> MA["Model Averaging SGD"]
        SGD --> BM["Block Momentum SGD"]
        SGD --> ASGD["Async SGD"]
    end
    
    subgraph "Data Parallel Strategies"
        DP --> GradAgg["Gradient Aggregation"]
        GradAgg --> QuantizedGrad["Quantized Gradients\n(1-bit SGD)"]
        
        MA --> ModelExchange["Model Weight Exchange"]
        ModelExchange --> WeightAverage["Weight Averaging"]
        
        BM --> BlockAgg["Block Gradient Aggregation"]
        BlockAgg --> Momentum["Block Momentum"]
        
        ASGD --> AsyncUpdate["Asynchronous Updates"]
        AsyncUpdate --> ParameterServer["Parameter Server"]
    end
```

### Parallelization Implementation Details

1. **Data Parallel SGD (1-bit SGD)**:
   - Workers compute gradients on different data partitions
   - Gradients are quantized (1-bit or few-bit) to reduce communication
   - Aggregated gradients are applied to update the model
   - Implemented via `IDistGradAggregator` interface

2. **Model Averaging SGD**:
   - Workers train independently for multiple iterations
   - Model weights are periodically averaged
   - Reduces communication frequency
   - Lower accuracy per communication step but better scaling

3. **Block Momentum SGD**:
   - Extension of model averaging that maintains momentum
   - Helps with convergence in distributed settings

4. **Asynchronous SGD**:
   - Workers update a central parameter server asynchronously
   - No synchronization barrier, reducing waiting time
   - May affect convergence due to staleness

Sources: [Source/SGDLib/SGD.h:63-75](), [Source/SGDLib/SGD.cpp:429-439](), [Source/SGDLib/SGD.cpp:519-531]()

## Adaptive Learning Rate and Minibatch Sizing

CNTK's SGD implementation includes sophisticated mechanisms for automatically determining optimal learning rates and minibatch sizes.

### Learning Rate Adaptation

The system supports several learning rate adjustment strategies:
- Fixed schedule defined in configuration
- Automatic adjustment based on validation performance
- Learning rate search at the beginning of training

The learning rate adjustment can be triggered by:
- Validation performance improvements falling below a threshold
- Validation performance exceeding an improvement threshold
- Fixed intervals (number of epochs)

```mermaid
flowchart TD
    Start["Start Epoch"] --> CheckLR["Check Learning Rate Strategy"]
    
    CheckLR -->|"Fixed Schedule"| UsePredefined["Use Predefined\nLearning Rate"]
    CheckLR -->|"Auto Adjust"| CheckInterval["Check Adjustment\nInterval"]
    
    CheckInterval -->|"Time to adjust"| EvalPerf["Evaluate Performance"]
    EvalPerf --> ComparePerf["Compare to Previous\nPerformance"]
    
    ComparePerf -->|"Improved < threshold"| ReduceLR["Reduce Learning Rate"]
    ComparePerf -->|"Improved > threshold"| IncreaseLR["Increase Learning Rate"]
    ComparePerf -->|"Within thresholds"| KeepLR["Keep Current\nLearning Rate"]
    
    ReduceLR --> Continue["Continue Training"]
    IncreaseLR --> Continue
    KeepLR --> Continue
    UsePredefined --> Continue
```

### Adaptive Minibatch Sizing

The system can automatically adjust minibatch sizes to optimize training efficiency:
- Tests different minibatch sizes on a subset of training data
- Measures the convergence rate for each size
- Selects the minibatch size with the best convergence

This process is particularly useful for:
- Hardware with limited memory
- Finding optimal trade-offs between update frequency and batch size
- Handling sequences of variable length

Sources: [Source/SGDLib/SGD.cpp:576-600](), [Source/SGDLib/SGD.cpp:625-650](), [Source/SGDLib/SGD.h:238-259]()

## Evaluation and Checkpointing

### Evaluation Process

CNTK evaluates model performance using:
- Training criterion nodes (for training loss)
- Evaluation nodes (for metrics like accuracy)
- Optional validation set evaluation

The `SimpleEvaluator` class handles evaluation by:
1. Running forward passes on the evaluation data
2. Computing metrics using criterion and evaluation nodes
3. Reporting results at specified intervals

```mermaid
sequenceDiagram
    participant SGD
    participant SimpleEvaluator
    participant ComputationNetwork
    participant DataReader
    
    SGD->>SimpleEvaluator: Evaluate(nodes, mbSize)
    SimpleEvaluator->>DataReader: StartMinibatchLoop()
    
    loop For each minibatch
        SimpleEvaluator->>DataReader: GetMinibatch()
        DataReader-->>SimpleEvaluator: Data
        SimpleEvaluator->>ComputationNetwork: ForwardProp()
        ComputationNetwork-->>SimpleEvaluator: Node Values
        SimpleEvaluator->>SimpleEvaluator: Accumulate Metrics
    end
    
    SimpleEvaluator-->>SGD: EpochCriterion Results
    SGD->>SGD: Update Best Model if Improved
```

### Checkpointing System

CNTK's SGD implementation includes a robust checkpointing system that:
- Saves models at regular intervals (typically each epoch)
- Records training state (learning rates, epoch number, etc.)
- Enables training to be resumed from any checkpoint
- Optionally keeps the best model based on validation metrics

Checkpoint files include:
- Network weights and structure
- Training progress information
- Smoothed gradients for momentum
- Current learning rates

Sources: [Source/SGDLib/SGD.cpp:566-587](), [Source/SGDLib/SimpleEvaluator.h:55-287](), [Source/SGDLib/SGD.h:566-586]()

## Configuration and Usage

The SGD implementation can be configured through the CNTK configuration system with many options:

| Parameter Category | Examples | Description |
|-------------------|----------|-------------|
| Basic Training | `maxEpochs`, `minibatchSize` | Control basic training process |
| Learning Rate | `learningRatesPerMB`, `learningRatesPerSample` | Define learning rate schedule |
| Momentum | `momentumPerMB`, `useNesterovMomentum` | Configure momentum settings |
| Regularization | `L1RegWeight`, `L2RegWeight` | Set regularization parameters |
| Optimizer | `gradUpdateType`, `RMSProp_*` | Select and configure optimizers |
| Parallelization | `parallelizationMethod`, `distributedMBReading` | Configure distributed training |
| Adaptive Features | `autoAdjustMinibatch`, `reduceLearnRateIfImproveLessThan` | Enable adaptive features |

Example configuration (simplified):
```
SGD = {
    maxEpochs = 100
    minibatchSize = 256
    learningRatesPerMB = 0.1:0.01:0.001
    momentumPerMB = 0.9
    gradUpdateType = "Adam"
    useNesterovMomentum = true
    L2RegWeight = 0.0001
    dropoutRate = 0.5
}
```

Sources: [Source/SGDLib/SGD.h:134-350]()

## Integration with Other Components

The SGD implementation integrates with several other CNTK components to form a complete training system:

```mermaid
graph TB
    subgraph "Training System"
        SGD["SGD Class"] --> Network["ComputationNetwork"]
        SGD --> Reader["DataReader"]
        SGD --> Evaluator["SimpleEvaluator"]
        
        Network --> CriterionNodes["Criterion Nodes"]
        Network --> EvalNodes["Evaluation Nodes"]
        Network --> LearnableNodes["Learnable Parameter Nodes"]
        
        Reader --> InputMatrices["StreamMinibatchInputs"]
        
        SGD --> ParallelTraining["Parallel Training Components"]
        ParallelTraining --> DistGradAgg["IDistGradAggregator"]
        ParallelTraining --> ModelAgg["MASGD"]
        ParallelTraining --> ASGDHelper["ASGDHelper"]
    end
```

Key interactions:
1. `SGD` uses `ComputationNetwork` to define and manipulate the neural network being trained
2. `DataReader` provides training and validation data
3. `SimpleEvaluator` handles evaluation on validation sets
4. For distributed training, various aggregators handle synchronization
5. TensorBoard integration enables visualization of training progress

Sources: [Source/SGDLib/SGD.cpp:200-288](), [Source/SGDLib/SGD.cpp:534-538](), [Source/SGDLib/SGD.h:625-665]()

## Advanced Features

### Sub-Minibatch Processing

For very large models or memory-constrained environments, CNTK supports training with sub-minibatches:
- A minibatch is divided into smaller chunks
- Each sub-minibatch is processed separately
- Gradients are accumulated across sub-minibatches
- Weights are updated once per full minibatch

### Gradient Clipping

To prevent exploding gradients, CNTK supports gradient clipping:
- Truncation clipping (hard limit on gradient values)
- Norm-based clipping (rescaling based on gradient norm)

### Dropout and Batch Normalization

The SGD implementation manages dynamic aspects of training:
- Dropout rate scheduling across epochs
- Batch normalization time constants adjustment
- Random seed management for reproducibility

### TensorBoard Integration

CNTK's SGD can log metrics to TensorBoard for visualization:
- Training and validation loss
- Evaluation metrics
- Learning rates
- Custom metrics defined in the network

Sources: [Source/SGDLib/SGD.cpp:573-574](), [Source/SGDLib/SGD.cpp:721-730](), [Source/SGDLib/DataReaderHelpers.h:232-259]()

## Performance Considerations

Several optimizations in the SGD implementation enhance training performance:

1. **Matrix-Operation Batching**: Operations are batched to maximize GPU utilization

2. **Memory Management**:
   - Sub-minibatch processing reduces peak memory usage
   - Forward-value matrix sharing reduces memory footprint
   - Gradient matrices can be reused across iterations

3. **Distributed Training Optimizations**:
   - Gradient quantization (1-bit SGD) reduces communication overhead
   - Asynchronous methods reduce synchronization barriers
   - Block momentum improves convergence in distributed settings

4. **I/O Pipeline**:
   - Distributed minibatch reading improves data loading efficiency
   - Reader prefetching hides I/O latency

Sources: [Source/SGDLib/SGD.cpp:505-517](), [Source/SGDLib/SGD.cpp:238-245]()

---

# Page: Learners and Optimizers

# Learners and Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [Source/ActionsLib/Actions.h](Source/ActionsLib/Actions.h)
- [Source/ActionsLib/EvalActions.cpp](Source/ActionsLib/EvalActions.cpp)
- [Source/ActionsLib/NetworkFactory.cpp](Source/ActionsLib/NetworkFactory.cpp)
- [Source/CNTKv2LibraryDll/Learner.cpp](Source/CNTKv2LibraryDll/Learner.cpp)
- [Source/CNTKv2LibraryDll/Learner.h](Source/CNTKv2LibraryDll/Learner.h)
- [Source/ComputationNetworkLib/ComputationNetworkScripting.cpp](Source/ComputationNetworkLib/ComputationNetworkScripting.cpp)
- [Source/SGDLib/DataReaderHelpers.h](Source/SGDLib/DataReaderHelpers.h)
- [Source/SGDLib/SGD.cpp](Source/SGDLib/SGD.cpp)
- [Source/SGDLib/SGD.h](Source/SGDLib/SGD.h)
- [Source/SGDLib/SimpleEvaluator.h](Source/SGDLib/SimpleEvaluator.h)
- [Source/SGDLib/SimpleOutputWriter.h](Source/SGDLib/SimpleOutputWriter.h)
- [Tests/UnitTests/V2LibraryTests/LearnerTests.cpp](Tests/UnitTests/V2LibraryTests/LearnerTests.cpp)
- [bindings/python/cntk/layers/__init__.py](bindings/python/cntk/layers/__init__.py)
- [bindings/python/cntk/layers/blocks.py](bindings/python/cntk/layers/blocks.py)
- [bindings/python/cntk/layers/higher_order_layers.py](bindings/python/cntk/layers/higher_order_layers.py)
- [bindings/python/cntk/layers/layers.py](bindings/python/cntk/layers/layers.py)
- [bindings/python/cntk/layers/models/__init__.py](bindings/python/cntk/layers/models/__init__.py)
- [bindings/python/cntk/layers/models/attention.py](bindings/python/cntk/layers/models/attention.py)
- [bindings/python/cntk/layers/sequence.py](bindings/python/cntk/layers/sequence.py)
- [bindings/python/cntk/layers/tests/higher_order_layers_test.py](bindings/python/cntk/layers/tests/higher_order_layers_test.py)
- [bindings/python/cntk/layers/tests/layers_test.py](bindings/python/cntk/layers/tests/layers_test.py)
- [bindings/python/cntk/learners/__init__.py](bindings/python/cntk/learners/__init__.py)
- [bindings/python/cntk/learners/tests/learner_test.py](bindings/python/cntk/learners/tests/learner_test.py)
- [bindings/python/cntk/logging/progress_print.py](bindings/python/cntk/logging/progress_print.py)
- [bindings/python/cntk/ops/sequence/__init__.py](bindings/python/cntk/ops/sequence/__init__.py)
- [bindings/python/cntk/ops/tests/function_tests.py](bindings/python/cntk/ops/tests/function_tests.py)
- [bindings/python/cntk/ops/tests/sequence_test.py](bindings/python/cntk/ops/tests/sequence_test.py)
- [bindings/python/doc/layerref.rst](bindings/python/doc/layerref.rst)

</details>



This page describes the optimization algorithms available in the Microsoft Cognitive Toolkit (CNTK) for training neural networks. It covers the architecture of the learner system, the different optimization algorithms, their parameters, and how to use them effectively. For details on the SGD implementation specifically, see [SGD Implementation](#4.1). For information about distributed training approaches, see [Distributed Training](#4.4).

## Learner Architecture

In CNTK, learners are responsible for updating model parameters based on gradients computed during backpropagation. The learner system is designed to be modular, with a base class that provides common functionality and derived classes that implement specific optimization algorithms.

```mermaid
classDiagram
    class Learner {
        +Update(gradientValues, trainingSampleCount, sweepEnd)
        +ResetSmoothedGradients()
        +LearningRate()
        +ResetLearningRate(schedule)
        +parameters
    }
    class LearnerBase {
        #PreProcess()
        #PostProcess()
        #ClipGradient()
        -Update()
    }
    class SGDLearner {
        -Update()
    }
    class MomentumSGDLearner {
        -momentumSchedule
        -Update()
    }
    class AdamLearner {
        -meanMomentum
        -varMomentum
        -epsilon
        -Update()
    }
    class AdaGradLearner {
        -epsilon
        -Update()
    }
    class RMSPropLearner {
        -gamma
        -epsilon
        -Update()
    }
    class UniversalLearner {
        -customUpdateFunction
        -Update()
    }
    
    Learner <|-- LearnerBase
    LearnerBase <|-- SGDLearner
    LearnerBase <|-- MomentumSGDLearner
    LearnerBase <|-- AdamLearner
    LearnerBase <|-- AdaGradLearner
    LearnerBase <|-- RMSPropLearner
    LearnerBase <|-- UniversalLearner
```

Sources: [Source/CNTKv2LibraryDll/Learner.h:18-63](), [Source/CNTKv2LibraryDll/Learner.cpp:36-108](), [bindings/python/cntk/learners/__init__.py:20-143]()

## Core Components

### Learner Base Class

The `LearnerBase` class provides common functionality for all learners, including:

1. **Parameter management** - Tracking and maintaining the parameters being optimized
2. **Gradient preprocessing** - Scaling and clipping gradients
3. **Regularization** - L1 and L2 regularization
4. **State persistence** - Checkpointing and restoring learner state

The base class handles operations that are common across all optimization algorithms, while the specific update rule is implemented in derived classes.

```mermaid
flowchart LR
    subgraph "Parameter Update Process"
        gradients["Gradients"] --> preProcess["PreProcess\n- Mean gradient\n- Gradient clipping\n- L2 regularization"]
        preProcess --> update["Update\n(Algorithm-specific)"]
        update --> postProcess["PostProcess\n- Noise injection\n- L1 regularization"]
        postProcess --> parameters["Updated\nParameters"]
    end
```

Sources: [Source/CNTKv2LibraryDll/Learner.cpp:152-180](), [Source/CNTKv2LibraryDll/Learner.cpp:183-217](), [Source/CNTKv2LibraryDll/Learner.h:41-42]()

### Learning Rate and Momentum Schedules

CNTK provides flexible scheduling of learning rates and momentum values over the course of training:

- **Fixed values** - Constant learning rate or momentum
- **Time-based schedules** - Values that change based on samples processed or epochs completed
- **Minibatch-based schedules** - Values that change based on minibatches processed

These schedules are created using dedicated functions and passed to the learner constructors.

Sources: [bindings/python/cntk/learners/__init__.py:1070-1264]()

## Optimization Algorithms

CNTK provides a variety of optimization algorithms, each with its own strengths and suitable use cases.

### Stochastic Gradient Descent (SGD)

The most basic optimization algorithm that updates parameters in the direction of the negative gradient.

```
θ_new = θ - learning_rate * gradient
```

**Usage:**
```python
learner = C.sgd(parameters, lr=learning_rate_schedule)
```

**Parameters:**
- `lr`: Learning rate schedule
- `gradient_clipping_threshold_per_sample`: Clip gradients that exceed this threshold
- `gradient_clipping_with_truncation`: If True, use truncation for clipping; otherwise use scaling

Sources: [bindings/python/cntk/learners/__init__.py:1335-1374]()

### Momentum SGD

Extends basic SGD by adding a momentum term, which helps accelerate training in the relevant direction and dampen oscillations.

```
v = momentum * v - learning_rate * gradient
θ_new = θ + v
```

**Usage:**
```python
learner = C.momentum_sgd(parameters, lr=learning_rate_schedule, momentum=momentum_schedule)
```

**Additional Parameters:**
- `momentum`: Momentum schedule

Sources: [bindings/python/cntk/learners/__init__.py:1376-1418]()

### Nesterov Accelerated Gradient (NAG)

A variation of momentum that computes the gradient at the "lookahead" position, providing better convergence in some cases.

```
v_prev = v
v = momentum * v - learning_rate * gradient
θ_new = θ + momentum * v_prev - (1 + momentum) * learning_rate * gradient
```

**Usage:**
```python
learner = C.nesterov(parameters, lr=learning_rate_schedule, momentum=momentum_schedule)
```

Sources: [bindings/python/cntk/learners/__init__.py:1420-1462]()

### AdaGrad

Adapts the learning rate for each parameter based on historical gradient information. Parameters with more gradients have smaller learning rates, and vice versa.

```
accumulated_grad += gradient^2
θ_new = θ - learning_rate * gradient / (sqrt(accumulated_grad) + epsilon)
```

**Usage:**
```python
learner = C.adagrad(parameters, lr=learning_rate_schedule, need_ave_multiplier=True)
```

**Additional Parameters:**
- `need_ave_multiplier`: Whether to average the multiplier by the minibatch size
- `epsilon`: Small value for numerical stability

Sources: [bindings/python/cntk/learners/__init__.py:1464-1507]()

### RMSProp

Similar to AdaGrad but introduces a decay factor to forget old gradients, preventing the learning rate from decreasing too quickly.

```
accumulated_grad = gamma * accumulated_grad + (1 - gamma) * gradient^2
θ_new = θ - learning_rate * gradient / (sqrt(accumulated_grad) + epsilon)
```

**Usage:**
```python
learner = C.rmsprop(parameters, lr=learning_rate_schedule, 
                    gamma=0.99, inc=2.0, dec=0.5, max=2.0, min=0.5)
```

**Additional Parameters:**
- `gamma`: Decay factor for accumulated gradients
- `inc`: Factor to increase learning rate
- `dec`: Factor to decrease learning rate
- `max`: Maximum learning rate multiplier
- `min`: Minimum learning rate multiplier

Sources: [bindings/python/cntk/learners/__init__.py:1590-1636]()

### Adam

Combines the advantages of AdaGrad and RMSProp, maintaining both a first-moment estimate (mean) and a second-moment estimate (variance) of the gradients.

```
mean = beta1 * mean + (1 - beta1) * gradient
variance = beta2 * variance + (1 - beta2) * gradient^2
mean_hat = mean / (1 - beta1^t)
variance_hat = variance / (1 - beta2^t)
θ_new = θ - learning_rate * mean_hat / (sqrt(variance_hat) + epsilon)
```

**Usage:**
```python
learner = C.adam(parameters, lr=learning_rate_schedule, 
                 momentum=0.9, variance_momentum=0.999, epsilon=1e-8)
```

**Additional Parameters:**
- `momentum`: Momentum schedule for the mean (beta1)
- `variance_momentum`: Momentum schedule for the variance (beta2)
- `epsilon`: Small value for numerical stability

Sources: [bindings/python/cntk/learners/__init__.py:1538-1588]()

### AdaDelta

An extension of AdaGrad that aims to address its aggressive, monotonically decreasing learning rate by using a relative learning rate instead of an accumulated sum of squared gradients.

```
accumulated_grad = rho * accumulated_grad + (1 - rho) * gradient^2
delta = sqrt((accumulated_delta + epsilon) / (accumulated_grad + epsilon)) * gradient
accumulated_delta = rho * accumulated_delta + (1 - rho) * delta^2
θ_new = θ - delta
```

**Usage:**
```python
learner = C.adadelta(parameters, lr=learning_rate_schedule, rho=0.95, epsilon=1e-8)
```

**Additional Parameters:**
- `rho`: Decay rate for accumulated gradients
- `epsilon`: Small value for numerical stability

Sources: [bindings/python/cntk/learners/__init__.py:1509-1536]()

### FSAdaGrad (Adam-like SGD)

A variant of AdaGrad that behaves similarly to Adam but with a different approach to computing adaptive learning rates.

**Usage:**
```python
learner = C.fsadagrad(parameters, lr=learning_rate_schedule, momentum=momentum_schedule)
```

**Additional Parameters:**
- `momentum`: Momentum schedule
- `variance_momentum`: Momentum for the variance (default 0.999)
- `epsilon`: Small value for numerical stability (default 1e-8)

Sources: [bindings/python/cntk/learners/__init__.py:1638-1678]()

### Universal (Custom) Learner

Allows you to define a custom update function for ultimate flexibility.

**Usage:**
```python
def my_update_function(parameter_values, gradient_values, learning_rate, t):
    # Custom update logic
    return updated_parameter_values

learner = C.universal(parameters, my_update_function)
```

Sources: [bindings/python/cntk/learners/__init__.py:1680-1731]()

## Advanced Configuration

### Learning Rate Schedules

CNTK supports various types of learning rate schedules:

1. **Constant** - Same value throughout training
2. **Step-based** - Decrease learning rate at specific points in training
3. **Exponential decay** - Smoothly decrease learning rate over time
4. **Custom** - Any arbitrary schedule based on training progress

```python
# Constant learning rate
lr = 0.01

# Step schedule: start at 0.1, then 0.01 after 10000 samples, then 0.001 after 20000 samples
lr = C.learning_rate_schedule([0.1, 0.01, 0.001], C.UnitType.sample, [10000, 20000])

# Exponential decay: start at 0.1 and decay with factor 0.9 every 1000 samples
lr = C.learning_rate_schedule_exp_decay(0.1, 0.9, 1000)
```

Sources: [bindings/python/cntk/learners/__init__.py:1070-1180]()

### Momentum Schedules

Similar to learning rate schedules, momentum values can also be scheduled:

```python
# Constant momentum
momentum = 0.9

# Time-constant based momentum (recommended approach)
momentum = C.momentum_as_time_constant_schedule(1100)  # 1100 samples time constant
```

Sources: [bindings/python/cntk/learners/__init__.py:1182-1264]()

### Gradient Clipping

To prevent exploding gradients, CNTK provides gradient clipping options:

1. **Threshold-based clipping** - Clip gradients element-wise when they exceed a threshold
2. **Norm-based clipping** - Scale down gradients when their norm exceeds a threshold

```python
# Threshold clipping (per element)
learner = C.sgd(parameters, lr, gradient_clipping_threshold_per_sample=1.0, 
                gradient_clipping_with_truncation=True)

# Norm-based clipping (scale entire gradient)
learner = C.sgd(parameters, lr, gradient_clipping_threshold_per_sample=1.0, 
                gradient_clipping_with_truncation=False)
```

Sources: [Source/CNTKv2LibraryDll/Learner.cpp:132-153]()

### Regularization

L1 and L2 regularization can be applied through the learner:

```python
# L2 regularization (weight decay)
learner = C.sgd(parameters, lr, l2_regularization_weight=0.001)

# L1 regularization
learner = C.sgd(parameters, lr, l1_regularization_weight=0.0001)
```

Sources: [Source/CNTKv2LibraryDll/Learner.cpp:171-178](), [Source/CNTKv2LibraryDll/Learner.cpp:183-217]()

## Practical Usage

### Creating and Using a Learner

```python
import cntk as C

# Define your network
input = C.input_variable(28*28)
label = C.input_variable(10)
hidden = C.layers.Dense(100, activation=C.relu)(input)
output = C.layers.Dense(10, activation=None)(hidden)
loss = C.cross_entropy_with_softmax(output, label)

# Create learner
learning_rate = 0.01
parameters = loss.parameters
learner = C.sgd(parameters, C.learning_rate_schedule(learning_rate, C.UnitType.minibatch))

# Create trainer
trainer = C.Trainer(output, (loss, None), [learner])

# Training loop
for epoch in range(epochs):
    for minibatch in data:
        trainer.train_minibatch({input: minibatch.features, label: minibatch.labels})
```

### Combining Multiple Learners

CNTK allows different parameters to be updated with different learners:

```python
# Different learners for different parts of the network
feature_learner = C.adam(features_layers.parameters, lr=0.01)
classifier_learner = C.sgd(classifier_layers.parameters, lr=0.05)

trainer = C.Trainer(model, (loss, error), [feature_learner, classifier_learner])
```

Sources: [bindings/python/cntk/learners/tests/learner_test.py:35-100]()

## Choosing the Right Optimizer

Each optimization algorithm has strengths and weaknesses. Here are some general guidelines:

| Optimizer | Characteristics | Good For |
|-----------|-----------------|----------|
| SGD | Simple, predictable | Small datasets, well-behaved problems |
| Momentum SGD | Faster convergence than SGD, handles oscillations | Most neural network training tasks |
| Nesterov | Better than regular momentum in some cases | When momentum is helpful but needs refinement |
| AdaGrad | Adapts learning rate per parameter | Sparse data, NLP tasks |
| RMSProp | Adapts learning rate without aggressive decay | Deep networks, RNNs |
| Adam | Combines momentum and adaptive learning rates | Default choice for many problems, works well out of the box |
| AdaDelta | Self-adjusting learning rate | When you want to avoid setting a learning rate |

The optimal choice often depends on the specific problem and requires experimentation.

Sources: [bindings/python/cntk/learners/tests/learner_test.py:174-465]()

## Implementation Details

### Gradient Update Implementation

The core of each optimizer is its `Update()` method, which takes the current parameters, gradients, and other state information and computes the parameter updates.

```mermaid
flowchart TD
    subgraph "Gradient Update Process"
        direction LR
        params["Parameter Values"] --> preprocess["Preprocess\n- Gradient Clipping\n- L2 Regularization"]
        grads["Gradient Values"] --> preprocess
        preprocess --> updateAlgo["Algorithm-Specific Update\n- SGD, Adam, etc."]
        updateAlgo --> postprocess["Postprocess\n- Noise Injection\n- L1 Regularization"]
        postprocess --> newParams["Updated Parameters"]
    end
```

Sources: [Source/CNTKv2LibraryDll/Learner.cpp:542-731]()

### Memory Optimization for Half-Precision Training

CNTK supports half-precision training (FP16) with optimizers by internally maintaining the smoothed gradients in full precision to avoid numerical issues.

```cpp
const size_t c_smoothed_gradients_factor = 3;
shared_ptr<Matrix<float>> compoundMatrixPtr = std::make_shared<Matrix<float>>(numRows,
    numCols * c_smoothed_gradients_factor,
    net->GetDeviceId());
// Initialize float parameters
auto parameterMatrix = compoundMatrixPtr->ColumnSlice(2 * numCols, numCols);
parameterMatrix.CastAssignValuesOf(node->Value());
```

Sources: [Source/SGDLib/SGD.cpp:358-370]()

## Conclusion

CNTK provides a comprehensive set of optimization algorithms, from basic SGD to advanced methods like Adam. The framework is designed to be flexible, allowing for customization of learning rates, momentum values, and regularization techniques. Understanding the characteristics of each optimizer and how to configure them properly is key to successful training of neural networks with CNTK.

---

# Page: Evaluation and Metrics

# Evaluation and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [Examples/1stSteps/LogisticRegression_FunctionalAPI.py](Examples/1stSteps/LogisticRegression_FunctionalAPI.py)
- [Examples/1stSteps/LogisticRegression_GraphAPI.py](Examples/1stSteps/LogisticRegression_GraphAPI.py)
- [Examples/1stSteps/MNIST_Complex_Training.py](Examples/1stSteps/MNIST_Complex_Training.py)
- [Source/ActionsLib/Actions.h](Source/ActionsLib/Actions.h)
- [Source/ActionsLib/EvalActions.cpp](Source/ActionsLib/EvalActions.cpp)
- [Source/ActionsLib/NetworkFactory.cpp](Source/ActionsLib/NetworkFactory.cpp)
- [Source/CNTKv2LibraryDll/MinibatchSource.cpp](Source/CNTKv2LibraryDll/MinibatchSource.cpp)
- [Source/CNTKv2LibraryDll/MinibatchSource.h](Source/CNTKv2LibraryDll/MinibatchSource.h)
- [Source/CNTKv2LibraryDll/Trainer.cpp](Source/CNTKv2LibraryDll/Trainer.cpp)
- [Source/CNTKv2LibraryDll/TrainingSession.cpp](Source/CNTKv2LibraryDll/TrainingSession.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkScripting.cpp](Source/ComputationNetworkLib/ComputationNetworkScripting.cpp)
- [Source/SGDLib/DataReaderHelpers.h](Source/SGDLib/DataReaderHelpers.h)
- [Source/SGDLib/SGD.cpp](Source/SGDLib/SGD.cpp)
- [Source/SGDLib/SGD.h](Source/SGDLib/SGD.h)
- [Source/SGDLib/SimpleEvaluator.h](Source/SGDLib/SimpleEvaluator.h)
- [Source/SGDLib/SimpleOutputWriter.h](Source/SGDLib/SimpleOutputWriter.h)
- [Tests/EndToEndTests/CNTKv2Python/Examples/1st_tests.py](Tests/EndToEndTests/CNTKv2Python/Examples/1st_tests.py)
- [bindings/python/cntk/SwigDeserializer.h](bindings/python/cntk/SwigDeserializer.h)
- [bindings/python/cntk/cntk_py.i](bindings/python/cntk/cntk_py.i)
- [bindings/python/cntk/io/__init__.py](bindings/python/cntk/io/__init__.py)
- [bindings/python/cntk/io/tests/io_tests.py](bindings/python/cntk/io/tests/io_tests.py)
- [bindings/python/cntk/train/tests/training_session_test.py](bindings/python/cntk/train/tests/training_session_test.py)
- [bindings/python/cntk/train/trainer.py](bindings/python/cntk/train/trainer.py)
- [bindings/python/cntk/train/training_session.py](bindings/python/cntk/train/training_session.py)

</details>



This page describes the evaluation and metrics subsystem in CNTK, which is responsible for assessing model performance during and after training. This includes the core evaluation mechanisms, available metrics, and how evaluation is integrated into the training process. For information about training configuration and optimization algorithms, see [Training System](#4) and [Learners and Optimizers](#4.2).

## Overview of Evaluation in CNTK

Evaluation in CNTK refers to the process of measuring model performance using specified criteria (metrics) on a dataset. Evaluation can be performed during training (for validation) or after training (for testing). The evaluation subsystem provides mechanisms to compute various metrics and report results during both scenarios.

```mermaid
flowchart TB
    subgraph "Evaluation Workflow"
        Model["Model (Function)"] --> |"Forward pass"| Eval["Evaluator"]
        Data["MinibatchSource"] --> |"Test data"| Eval
        Eval --> |"Compute"| Metrics["Evaluation Metrics"]
        Metrics --> |"Report"| Results["Evaluation Results"]
    end
```

Sources: [Source/SGDLib/SimpleEvaluator.h:35-65](), [Source/CNTKv2LibraryDll/Trainer.cpp:30-48]()

## Core Evaluation Components

### SimpleEvaluator

`SimpleEvaluator` is the fundamental evaluation class in CNTK that drives the evaluation process. It takes a computation network and evaluates it on data provided by a data reader.

```mermaid
classDiagram
    class SimpleEvaluator {
        -ComputationNetworkPtr m_net
        -MPIWrapperPtr m_mpi
        -size_t m_numMBsToShowResult
        -size_t m_firstMBsToShowResult
        -int m_traceLevel
        -size_t m_maxSamplesInRAM
        -size_t m_numSubminiBatches
        -bool m_enableDistributedMBReading
        +SimpleEvaluator(net, mpi, enableDistributedMBReading, numMBsToShowResult, firstMBsToShowResult, traceLevel, maxSamplesInRAM, numSubminiBatches)
        +Evaluate(dataReader, evalNodeNames, mbSize, testSize) vector~EpochCriterion~
    }
```

The `Evaluate` method processes data through the network and computes evaluation metrics on the specified evaluation nodes. It returns a vector of `EpochCriterion` values, one for each evaluation node.

Sources: [Source/SGDLib/SimpleEvaluator.h:35-65](), [Source/SGDLib/SimpleEvaluator.h:96-172]()

### Evaluator in V2 API

In the modern V2 API, evaluation is handled by the `Evaluator` class, which provides a more streamlined interface for testing model performance:

```mermaid
classDiagram
    class Evaluator {
        -FunctionPtr m_evalFunction
        -FunctionPtr m_combinedEvalFunction
        -std::vector<ProgressWriterPtr> m_progressWriters
        +Evaluator(evaluationFunction, progressWriters, distributed)
        +TestMinibatch(arguments, device) double
        +TestMinibatch(arguments, outputs, device) double
    }
```

The `Evaluator` provides methods to test a model on individual minibatches and return evaluation results.

Sources: [Source/CNTKv2LibraryDll/Trainer.cpp:30-48](), [bindings/python/cntk/cntk_py.i:164-169]()

### EpochCriterion

The `EpochCriterion` structure holds evaluation results for a single epoch, maintaining a sum of the criterion values and the number of samples:

```
struct EpochCriterion
{
    double sum;       // sum of criterion values
    size_t samples;   // number of samples

    double Average() const { return sum / samples; }
}
```

This structure is used to report and track evaluation metrics throughout training and evaluation.

Sources: [Source/SGDLib/SimpleEvaluator.h:62](), [Source/ActionsLib/EvalActions.cpp:183-194]()

## Evaluation Metrics

CNTK supports various built-in evaluation metrics for assessing model performance. These metrics are implemented as computation nodes that can be included in the evaluation graph.

### Common Evaluation Metrics

1. **Classification Error**: Measures the percentage of incorrect classifications
2. **Cross-Entropy**: Measures the difference between predicted and actual probability distributions
3. **NDCG (Normalized Discounted Cumulative Gain)**: Used for ranking tasks
4. **Sequence Classification Error**: For sequence classification tasks

Each metric is represented by a specific node type in the computation graph and can be included in the list of evaluation nodes.

Sources: [bindings/python/cntk/cntk_py.i:128-129]()

## Integration with Training

Evaluation is tightly integrated with the training process in CNTK. During training, periodic evaluation on a validation set helps monitor model performance and guide training decisions.

```mermaid
flowchart TD
    subgraph "Training with Evaluation"
        Train["TrainOneEpoch()"] --> |"Performs training"| Model["Model"]
        Model --> |"Forward pass"| ValData["Validation Data"]
        ValData --> |"Evaluate"| SimpleEval["SimpleEvaluator.Evaluate()"]
        SimpleEval --> Results["Evaluation Results"]
        Results --> |"Control learning rate"| LRControl["Learning Rate Controller"]
        Results --> |"Save best model"| ModelCheckpoint["Model Checkpoint"]
        LRControl --> Train
    end
```

The `SGD` class uses evaluation results for:
- Learning rate adjustment based on validation performance
- Early stopping when validation performance plateaus
- Selecting the best model based on validation metrics
- Reporting progress during training

Sources: [Source/SGDLib/SGD.cpp:732-769](), [Source/SGDLib/SGD.cpp:147-176]()

### UpdateBestEpochs Function

A key component of the evaluation integration is the `UpdateBestEpochs` function, which tracks the best epoch for each criterion and updates accordingly:

```cpp
static void UpdateBestEpochs(
    const vector<EpochCriterion>& vScore,
    const vector<wstring>& cvSetTrainAndEvalNodes,
    const int epoch,
    map<wstring, BestEpoch>& criteriaBestEpoch)
{
    for (size_t i = 0; i < vScore.size(); ++i)
    {
        BestEpoch& nodeBestEpoch = criteriaBestEpoch.at(cvSetTrainAndEvalNodes[i]);
        if (vScore[i].Average() < nodeBestEpoch.criterionMinValue)
        {
            nodeBestEpoch.criterionMinValue = vScore[i].Average();
            nodeBestEpoch.epochIndex = epoch;
        }
    }
    // Log best epoch per criterion
}
```

This function enables CNTK to track the best model based on different evaluation criteria.

Sources: [Source/SGDLib/SGD.cpp:147-176]()

## Evaluation in Python API

CNTK provides Python bindings for the evaluation functionality, making it easily accessible in Python scripts.

### MinibatchSource and Evaluator

The Python API uses `MinibatchSource` to provide data and `Evaluator` to perform evaluation:

```python
# Create a minibatch source for evaluation data
minibatch_source = MinibatchSource(deserializer)

# Create an evaluator
evaluator = Evaluator(evaluation_function, progress_writers)

# Evaluate on a minibatch
result = evaluator.test_minibatch(input_map)
```

Sources: [bindings/python/cntk/io/__init__.py:111-379](), [bindings/python/cntk/train/trainer.py:22-44]()

### Training Session with Evaluation

The `TrainingSession` class in Python provides a high-level interface for training with integrated evaluation:

```mermaid
flowchart LR
    subgraph "TrainingSession"
        Train["train()"] --> |"Train model"| Validate["cross_validation()"]
        Validate --> |"Evaluate on validation set"| Checkpoint["checkpoint()"]
        Checkpoint --> |"Save model if improved"| Train
    end
```

Cross-validation in the training session uses the evaluation metrics to monitor performance and guide the training process.

Sources: [bindings/python/cntk/train/training_session.py:53-100]()

## Distributed Evaluation

CNTK supports distributed evaluation, where multiple nodes collaborate to evaluate a model on a large dataset.

```mermaid
flowchart TB
    subgraph "Distributed Evaluation"
        Reader["DataReader"] --> |"Distribute data"| Worker1["Worker 1"]
        Reader --> |"Distribute data"| Worker2["Worker 2"]
        Reader --> |"Distribute data"| WorkerN["Worker N"]
        Worker1 --> |"Local evaluation"| Results1["Local Results"]
        Worker2 --> |"Local evaluation"| Results2["Local Results"]
        WorkerN --> |"Local evaluation"| ResultsN["Local Results"]
        Results1 --> Aggregator["Results Aggregator"]
        Results2 --> Aggregator
        ResultsN --> Aggregator
        Aggregator --> |"Aggregate metrics"| FinalResults["Final Evaluation Results"]
    end
```

The distributed evaluation process includes:
1. Distributing data across workers
2. Performing local evaluation on each worker
3. Aggregating results across workers
4. Reporting the final evaluation metrics

Sources: [Source/SGDLib/SimpleEvaluator.h:161-210]()

## Practical Usage

### Command-Line Evaluation

CNTK supports evaluation through the command-line interface using the `eval` command:

```
cntk configFile=myconfig.cntk command=eval
```

The configuration file specifies the model, data reader, and evaluation parameters.

Sources: [Source/ActionsLib/EvalActions.cpp:52-104]()

### Cross-Validation

The `cv` command performs cross-validation by evaluating the model at different checkpoints:

```
cntk configFile=myconfig.cntk command=cv
```

This command evaluates multiple model checkpoints and reports the best model according to the evaluation criteria.

Sources: [Source/ActionsLib/EvalActions.cpp:109-207]()

### Python Evaluation

In Python, evaluation can be performed using the `Trainer` or `Evaluator` classes:

```python
# Create a trainer with an evaluation function
trainer = Trainer(model, loss_function, eval_function, learner)

# Test on a minibatch
mb_data = reader.next_minibatch(minibatch_size, input_map)
trainer.test_minibatch(mb_data)

# Create a standalone evaluator
evaluator = Evaluator(eval_function)
evaluator.test_minibatch(mb_data)
```

Sources: [bindings/python/cntk/train/trainer.py:22-44]()

## Checkpointing Based on Evaluation

CNTK can save the best model based on evaluation metrics, which is especially useful for early stopping:

```python
# Configure cross-validation with a frequency
cv_config = CrossValidationConfig(reader, 
                                 minibatch_size_schedule,
                                 frequency=(1, DataUnit.sweep))

# Configure checkpointing to save the best model
chkpt_config = CheckpointConfig(filename="best_model.cmf", 
                               preserve_all=False)

# Create a training session with cross-validation and checkpointing
training_session = training_session.train(trainer, 
                                         training_config,
                                         cv_config=cv_config, 
                                         checkpoint_config=chkpt_config)
```

When the `saveBestModelPerCriterion` option is enabled, CNTK will save separate checkpoints for the best epoch according to each evaluation criterion.

Sources: [Source/SGDLib/SGD.cpp:457-469](), [Source/SGDLib/SGD.cpp:767-769]()

## Conclusion

The evaluation and metrics subsystem in CNTK provides comprehensive tools for assessing model performance during and after training. It supports various evaluation metrics, distributed evaluation, integration with the training process, and flexible configuration options. Understanding this subsystem is essential for effectively monitoring and improving the performance of CNTK models.

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [Source/1BitSGD/AllReduceDistGradAggregator.h](Source/1BitSGD/AllReduceDistGradAggregator.h)
- [Source/1BitSGD/MatrixQuantizer.h](Source/1BitSGD/MatrixQuantizer.h)
- [Source/1BitSGD/QuantizedDataParallelDistributedLearner.h](Source/1BitSGD/QuantizedDataParallelDistributedLearner.h)
- [Source/1BitSGD/QuantizedDistributedCommunicator.h](Source/1BitSGD/QuantizedDistributedCommunicator.h)
- [Source/ActionsLib/Actions.h](Source/ActionsLib/Actions.h)
- [Source/ActionsLib/EvalActions.cpp](Source/ActionsLib/EvalActions.cpp)
- [Source/ActionsLib/NetworkFactory.cpp](Source/ActionsLib/NetworkFactory.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkScripting.cpp](Source/ComputationNetworkLib/ComputationNetworkScripting.cpp)
- [Source/SGDLib/DataReaderHelpers.h](Source/SGDLib/DataReaderHelpers.h)
- [Source/SGDLib/SGD.cpp](Source/SGDLib/SGD.cpp)
- [Source/SGDLib/SGD.h](Source/SGDLib/SGD.h)
- [Source/SGDLib/SimpleEvaluator.h](Source/SGDLib/SimpleEvaluator.h)
- [Source/SGDLib/SimpleOutputWriter.h](Source/SGDLib/SimpleOutputWriter.h)

</details>



This page covers the distributed training capabilities of the Microsoft Cognitive Toolkit (CNTK). Distributed training allows you to parallelize neural network training across multiple machines or GPUs to significantly reduce training time for large models and datasets. For information about the training process itself, see [Training System](#4).

## Overview of Distributed Training in CNTK

CNTK implements several distributed training algorithms with a focus on efficient, scalable parallelization. The toolkit primarily supports data parallelism methods, where the training data is partitioned across multiple workers, each maintaining a full copy of the model.

```mermaid
graph TB
    subgraph "Distributed Training Methods"
        classDef method fill:#f9f9f9,stroke:#333,stroke-width:1px
        
        root["ParallelizationMethod"] --> dp1bit["dataParallelSGD (1-bit SGD)"]
        root --> dpma["modelAveragingSGD"]
        root --> dpbm["blockMomentumSGD"]
        root --> dpasgd["dataParallelASGD"]
        root --> mp["modelParallelSGD (Unsupported)"]
        
        class root,dp1bit,dpma,dpbm,dpasgd,mp method
    end
```

Sources: [Source/SGDLib/SGD.h:64-75](), [Source/SGDLib/SGD.cpp:425-438]()

### Key Features

* **1-bit SGD** - A bandwidth-efficient algorithm that quantizes gradients to reduce communication overhead
* **Model Averaging** - Periodically averages model parameters across workers
* **Block Momentum SGD** - Uses block-wise updates with momentum for improved convergence
* **Asynchronous SGD** - Enables workers to continue training without waiting for others

### Architectural Components

```mermaid
graph TB
    subgraph "Distributed Training Architecture"
        SGD["SGD Class"] --> IDistAgg["IDistGradAggregator"]
        SGD --> MASGD["MASGD (Model Averaging)"]
        SGD --> ASGDHelper["ASGDHelper (Async SGD)"]
        
        IDistAgg --> AllReduceAgg["AllReduceDistGradAggregator"]
        IDistAgg --> SimpleDistAgg["SimpleDistGradAggregator"]
        IDistAgg --> V2Agg["V2 Aggregators"]
        
        AllReduceAgg --> MatrixQuant["MatrixQuantizer"]
        AllReduceAgg --> QuantMatrix["QuantizedMatrix"]
        
        MASGD --> BlockMomentum["BlockMomentumSGD"]
        MASGD --> V2BlockMomentum["V2BlockMomentumSGD"]
        
        MPIWrapper["MPIWrapper"] --> SGD
        MPIWrapper --> IDistAgg
        MPIWrapper --> MASGD
        MPIWrapper --> ASGDHelper
    end
```

Sources: [Source/SGDLib/SGD.cpp:11-31](), [Source/SGDLib/SGD.h:352-368](), [Source/1BitSGD/AllReduceDistGradAggregator.h:26-36]()

## Data Parallel Training Methods

### 1-bit SGD (dataParallelSGD)

1-bit SGD is CNTK's flagship distributed training algorithm, designed to reduce communication bandwidth by quantizing gradients. It was introduced in the paper "1-bit stochastic gradient descent and its application to data-parallel distributed training of speech DNNs" (Seide et al., 2014).

```mermaid
sequenceDiagram
    participant Worker1 as "Worker 1"
    participant Worker2 as "Worker 2"
    participant WorkerN as "Worker N"
    
    Note over Worker1,WorkerN: Forward Pass (Each worker with local data)
    Worker1->>Worker1: Compute gradients
    Worker2->>Worker2: Compute gradients
    WorkerN->>WorkerN: Compute gradients
    
    Note over Worker1,WorkerN: Quantization
    Worker1->>Worker1: Quantize gradients to 1-bit<br>Store residual error
    Worker2->>Worker2: Quantize gradients to 1-bit<br>Store residual error
    WorkerN->>WorkerN: Quantize gradients to 1-bit<br>Store residual error
    
    Note over Worker1,WorkerN: AllReduce Communication
    Worker1->>Worker2: Send/receive quantized stripes
    Worker2->>WorkerN: Send/receive quantized stripes
    WorkerN->>Worker1: Send/receive quantized stripes
    
    Note over Worker1,WorkerN: Aggregation and Update
    Worker1->>Worker1: Unquantize and aggregate<br>Add residual to next iteration
    Worker2->>Worker2: Unquantize and aggregate<br>Add residual to next iteration
    WorkerN->>WorkerN: Unquantize and aggregate<br>Add residual to next iteration
    
    Note over Worker1,WorkerN: Model Update
    Worker1->>Worker1: Update model parameters
    Worker2->>Worker2: Update model parameters
    WorkerN->>WorkerN: Update model parameters
```

Sources: [Source/1BitSGD/AllReduceDistGradAggregator.h:16-35](), [Source/1BitSGD/MatrixQuantizer.h:14-21]()

#### Key Implementation Details:

1. **Gradient Quantization**: Each gradient element is quantized to a single bit (sign only) plus a scaling factor
2. **Residual Tracking**: Quantization error is stored and added to the next iteration's gradients
3. **Stripe-based Aggregation**: Each worker is responsible for aggregating a specific portion (stripe) of the gradients
4. **Interleaved Communication**: Communication and computation are overlapped using asynchronous MPI operations

Sources: [Source/1BitSGD/AllReduceDistGradAggregator.h:290-366](), [Source/1BitSGD/MatrixQuantizer.h:40-47]()

### Model Averaging SGD (modelAveragingSGD)

Model Averaging SGD is a simpler approach where workers train independently for a period and then average their model parameters.

```mermaid
sequenceDiagram
    participant Worker1 as "Worker 1"
    participant Worker2 as "Worker 2"
    participant WorkerN as "Worker N"
    
    Note over Worker1,WorkerN: Independent Training Phase
    Worker1->>Worker1: Train on local data for K minibatches
    Worker2->>Worker2: Train on local data for K minibatches
    WorkerN->>WorkerN: Train on local data for K minibatches
    
    Note over Worker1,WorkerN: Model Averaging Phase
    Worker1->>Worker2: Send/receive model parameters
    Worker2->>WorkerN: Send/receive model parameters
    WorkerN->>Worker1: Send/receive model parameters
    
    Note over Worker1,WorkerN: Update Phase
    Worker1->>Worker1: Average all model parameters
    Worker2->>Worker2: Average all model parameters
    WorkerN->>WorkerN: Average all model parameters
```

Sources: [Source/SGDLib/SGD.cpp:434-438]()

### Block Momentum SGD (blockMomentumSGD)

Block Momentum SGD combines ideas from 1-bit SGD and Model Averaging, using momentum at the block level to improve convergence properties.

```mermaid
graph TD
    subgraph "Block Momentum SGD Flow"
        LocalTrain["1. Local Training<br>Train on local data subset"] --> 
        ComputeUpdate["2. Compute Update<br>Calculate parameter delta since last sync"] -->
        ApplyMomentum["3. Apply Block Momentum<br>Apply momentum to accumulated updates"] -->
        GlobalUpdate["4. Global Update<br>Apply scaled update to global model"] -->
        Redistribute["5. Redistribute<br>Copy global model to all workers"]
    end
```

Sources: [Source/SGDLib/SGD.h:318-321](), [Source/SGDLib/SGD.cpp:434-438]()

### Asynchronous SGD (dataParallelASGD)

Asynchronous SGD allows workers to continue training without waiting for others to complete their updates, which can be beneficial in heterogeneous environments.

```mermaid
sequenceDiagram
    participant Worker1 as "Worker 1 (Fast)"
    participant PS as "Parameter Server"
    participant Worker2 as "Worker 2 (Slow)"
    
    Worker1->>Worker1: Compute gradients (Iteration 1)
    Worker1->>PS: Send gradients
    PS->>PS: Update model
    PS->>Worker1: Send updated model
    
    Worker1->>Worker1: Compute gradients (Iteration 2)
    Worker1->>PS: Send gradients
    PS->>PS: Update model
    PS->>Worker1: Send updated model
    
    Worker2->>Worker2: Compute gradients (Iteration 1)
    Worker1->>Worker1: Compute gradients (Iteration 3)
    Worker2->>PS: Send gradients (stale)
    PS->>PS: Update model
    PS->>Worker2: Send updated model
```

Sources: [Source/SGDLib/SGD.cpp:519-530](), [Source/SGDLib/SGD.h:326-332]()

## Implementation Architecture

### Core Components

```mermaid
classDiagram
    class SGD {
        -parallelizationMethod
        -distGradAgg
        -pMASGDHelper
        -pASGDHelper
        +InitDistGradAgg()
        +InitModelAggregationHandler()
    }
    
    class IDistGradAggregator {
        <<interface>>
        +AggregateGradients()
        +ResetState()
    }
    
    class AllReduceDistGradAggregator {
        -preAggGradQuantizers
        -gradQuantized
        -recvGradStripesQuantized
        +QuantizeAsync()
        +AggregateGradientsImpl()
    }
    
    class MASGD {
        -blockSize
        -useBlockMomentum
        -blockLearningRate
        -blockMomentum
        +ModelAggregate()
    }
    
    class ASGDHelper {
        -isAsyncBufferEnabled
        -isSimulateMA
        -adjustLearningRate
        +InitModel()
        +AggregateGradients()
    }
    
    class MPIWrapper {
        +NumNodesInUse()
        +CurrentNodeRank()
        +IsMainNode()
        +AllReduce()
        +Isend()
        +Irecv()
    }
    
    SGD --> IDistGradAggregator
    SGD --> MASGD
    SGD --> ASGDHelper
    SGD --> MPIWrapper
    
    IDistGradAggregator <|-- AllReduceDistGradAggregator
    AllReduceDistGradAggregator --> MPIWrapper
    MASGD --> MPIWrapper
    ASGDHelper --> MPIWrapper
```

Sources: [Source/SGDLib/SGD.h:358-368](), [Source/SGDLib/SGD.cpp:138-172](), [Source/1BitSGD/AllReduceDistGradAggregator.h:26-40]()

### Gradient Aggregation Process

The gradient aggregation process varies depending on the parallelization method, but generally follows these steps:

1. **Initialization**: Create appropriate aggregator based on parallelization method
2. **Gradient Computation**: Each worker computes gradients on its local data
3. **Pre-aggregation Processing**: Quantization or other preparation of gradients
4. **Communication**: Exchange of gradients between workers
5. **Aggregation**: Combine gradients from all workers
6. **Post-aggregation Processing**: Dequantization or other finalization steps
7. **Model Update**: Apply aggregated gradients to model parameters

For 1-bit SGD, the core aggregation is implemented in `AllReduceDistGradAggregator::AggregateGradientsImpl()`.

Sources: [Source/1BitSGD/AllReduceDistGradAggregator.h:237-452](), [Source/SGDLib/SGD.cpp:425-438]()

## Configuration and Usage

### Training Configuration

To enable distributed training in CNTK, you need to configure several parameters in your configuration file or through the API:

```
parallelizationMethod = "dataParallelSGD"  # Options: dataParallelSGD, modelAveragingSGD, blockMomentumSGD, dataParallelASGD
numGradientBits = 1                        # For 1-bit SGD, number of bits for quantization
distributedMBReading = true                # Enable distributed minibatch reading
parallelizationStartEpochNum = 1           # Epoch to start parallelization
```

Sources: [Source/SGDLib/SGD.h:293-301](), [Source/SGDLib/SGD.cpp:237-245]()

### Configuration Parameters for Different Methods

#### 1-bit SGD Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `numGradientBits` | Number of bits for gradient quantization | 1 |
| `zeroThresholdFor1Bit` | Use zero as threshold for 1-bit quantization | false |
| `bufferedAsyncGradientAggregation` | Enable buffered async gradient aggregation | false |
| `packThresholdSizeInBytes` | Threshold size for packing gradients | varies |

Sources: [Source/SGDLib/SGD.h:311-313](), [Source/1BitSGD/AllReduceDistGradAggregator.h:40-43]()

#### Model Averaging and Block Momentum Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `modelAggregationBlockSize` | Block size for model aggregation | varies |
| `resetSGDMomentum` | Reset SGD momentum after model averaging | false |
| `useNesterovBlockMomentum` | Use Nesterov momentum for block updates | false |
| `blockLearningRate` | Learning rate for block updates | varies |
| `blockMomentumAsTimeConstant` | Block momentum as time constant | varies |

Sources: [Source/SGDLib/SGD.h:316-323](), [Source/SGDLib/SGD.cpp:195-199]()

#### Asynchronous SGD Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `nSyncSamplesPerWorker` | Number of samples per worker for synchronization | varies |
| `isAsyncBufferEnabled` | Enable async buffer | false |
| `isSimulateMA` | Simulate model averaging | false |
| `adjustLearningRateAtBeginning` | How to adjust learning rate at beginning | none |
| `adjustCoefficient` | Adjustment coefficient | varies |
| `adjustPerMinibatches` | How often to adjust | varies |

Sources: [Source/SGDLib/SGD.h:327-332](), [Source/SGDLib/SGD.cpp:519-530]()

### MPI Setup

CNTK's distributed training relies on MPI for inter-process communication. To run distributed training, you need to set up MPI and launch your training job with the appropriate MPI commands:

```bash
mpirun -n <num_workers> cntk configFile=your_config.cntk
```

Sources: [Source/SGDLib/SGD.h:291-292](), [Source/SGDLib/SGD.cpp:72-73]()

### Distributed Evaluation

The `SimpleEvaluator` class supports distributed evaluation by aggregating evaluation results across workers:

```mermaid
graph TD
    subgraph "Distributed Evaluation"
        Read["1. Data Reading<br>Distributed or duplicated"] --> Evaluate["2. Forward Pass<br>Compute metrics on local data"]
        Evaluate --> Aggregate["3. Aggregate Results<br>Combine metrics across workers"]
        Aggregate --> Report["4. Report Results<br>Display combined metrics"]
    end
```

Sources: [Source/SGDLib/SimpleEvaluator.h:162-183](), [Source/SGDLib/SimpleEvaluator.h:271-278]()

## Performance Considerations

### Communication Overhead

Communication between workers is often the bottleneck in distributed training. CNTK addresses this with:

1. **Gradient Quantization** (1-bit SGD): Reduces communication volume by up to 32x
2. **Asynchronous Communication**: Overlaps computation and communication
3. **Stripe-based Aggregation**: Each worker is responsible for a subset of the gradients
4. **Distributed Minibatch Reading**: Reduces duplicate data loading

Sources: [Source/1BitSGD/AllReduceDistGradAggregator.h:237-286](), [Source/SGDLib/SGD.cpp:237-245]()

### Scaling Efficiency

To achieve good scaling with multiple workers:

1. **Increase Minibatch Size**: Use larger minibatches to amortize communication costs
2. **Tune Learning Rate**: Adjust learning rate based on effective minibatch size
3. **Choose Appropriate Method**: Different methods work better for different model sizes and cluster configurations
4. **Monitor Synchronization Time**: Use `syncStatsTrace` to identify bottlenecks

Sources: [Source/SGDLib/SGD.h:304-308](), [Source/SGDLib/SGD.cpp:667-673]()

### Memory Usage

Distributed training can increase memory usage due to:

1. **Gradient Buffers**: Additional buffers for quantized gradients and communication
2. **Residual Matrices**: Storage for quantization residuals in 1-bit SGD
3. **MPI Buffers**: Memory used by MPI for message passing

Consider setting `maxSamplesInRAM` and `numSubminibatches` to control memory usage.

Sources: [Source/SGDLib/SGD.h:208-215](), [Source/1BitSGD/AllReduceDistGradAggregator.h:80-89]()

## Sample Configurations

### 1-bit SGD Configuration

```
parallelizationMethod = "dataParallelSGD"
numGradientBits = 1
distributedMBReading = true
syncStatsTrace = 100  # Show sync stats every 100 iterations
```

### Block Momentum SGD Configuration

```
parallelizationMethod = "blockMomentumSGD"
blockMomentumAsTimeConstant = 1200
blockLearningRate = 1.0
useNesterovBlockMomentum = true
```

### Asynchronous SGD Configuration

```
parallelizationMethod = "dataParallelASGD"
isAsyncBufferEnabled = true
adjustLearningRateAtBeginning = "based_on_syncperfactor" # Adapt learning rate based on synchronization performance
```

Sources: [Source/SGDLib/SGD.h:65-74](), [Source/SGDLib/SGD.cpp:519-530]()

---

# Page: Math and Computation

# Math and Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CNTK/CNTK.cpp](Source/CNTK/CNTK.cpp)
- [Source/Common/BestGpu.cpp](Source/Common/BestGpu.cpp)
- [Source/Common/Include/BestGpu.h](Source/Common/Include/BestGpu.h)
- [Source/Math/CPUMatrix.h](Source/Math/CPUMatrix.h)
- [Source/Math/CPUMatrixImpl.h](Source/Math/CPUMatrixImpl.h)
- [Source/Math/CPUSparseMatrix.cpp](Source/Math/CPUSparseMatrix.cpp)
- [Source/Math/CPUSparseMatrix.h](Source/Math/CPUSparseMatrix.h)
- [Source/Math/Convolution.cuh](Source/Math/Convolution.cuh)
- [Source/Math/GPUMatrix.cu](Source/Math/GPUMatrix.cu)
- [Source/Math/GPUMatrix.h](Source/Math/GPUMatrix.h)
- [Source/Math/GPUMatrixCUDAKernels.cuh](Source/Math/GPUMatrixCUDAKernels.cuh)
- [Source/Math/GPUSparseMatrix.cu](Source/Math/GPUSparseMatrix.cu)
- [Source/Math/GPUSparseMatrix.h](Source/Math/GPUSparseMatrix.h)
- [Source/Math/Matrix.cpp](Source/Math/Matrix.cpp)
- [Source/Math/Matrix.h](Source/Math/Matrix.h)
- [Source/Math/NoGPU.cpp](Source/Math/NoGPU.cpp)
- [Tests/EndToEndTests/Examples/Speech/AN4/FeedForward/testcases.yml](Tests/EndToEndTests/Examples/Speech/AN4/FeedForward/testcases.yml)
- [Tests/EndToEndTests/Examples/Speech/AN4/LSTM/testcases.yml](Tests/EndToEndTests/Examples/Speech/AN4/LSTM/testcases.yml)
- [Tests/EndToEndTests/Examples/Text/PennTreebank/RNN/run-test](Tests/EndToEndTests/Examples/Text/PennTreebank/RNN/run-test)
- [Tests/EndToEndTests/Examples/Text/PennTreebank/RNN/testcases.yml](Tests/EndToEndTests/Examples/Text/PennTreebank/RNN/testcases.yml)
- [Tests/EndToEndTests/MetricsDriver.py](Tests/EndToEndTests/MetricsDriver.py)
- [Tests/EndToEndTests/run-test-common](Tests/EndToEndTests/run-test-common)

</details>



The Math and Computation module in Microsoft Cognitive Toolkit (CNTK) provides the foundational numerical operations for neural network computation. This component implements efficient matrix operations, mathematical primitives, and device management capabilities that support all higher-level features of the toolkit.

For neural network model representations, see [Computational Graph](#2.1), and for training algorithms and optimizers, see [SGD Implementation](#4.1).

## Matrix Architecture

At the core of CNTK's computational infrastructure is a flexible matrix architecture designed to abstract implementation details across different hardware and storage formats. This architecture enables algorithm implementations to remain device-agnostic while providing optimized performance.

```mermaid
classDiagram
    class MatrixBase {
        <<interface>>
        +GetDeviceId() int
        +GetMatrixType() MatrixType
        +GetFormat() MatrixFormat
        +CastAssignValuesOf()
    }
    
    class BaseMatrix~ElemType~ {
        +Buffer() ElemType*
        +GetNumRows() size_t
        +GetNumCols() size_t
        +OwnBuffer() bool
        +IsEmpty() bool
    }
    
    class Matrix~ElemType~ {
        -m_baseMatrix BaseMatrix*
        -m_CPUMatrix shared_ptr
        -m_GPUMatrix shared_ptr
        -m_CPUSparseMatrix shared_ptr
        -m_GPUSparseMatrix shared_ptr
        -m_matrixType MatrixType
        -m_currentDataLocation CurrentDataLocation
        +SetDataLocation()
        +GetDevice()
        +TransferToDevice()
    }
    
    class CPUMatrix~ElemType~ {
        +Data() ElemType*
        +Resize()
        +RequireSize()
        +ColumnSlice()
    }
    
    class GPUMatrix~ElemType~ {
        +Data() ElemType*
        +Resize()
        +RequireSize()
        +ColumnSlice()
    }
    
    class CPUSparseMatrix~ElemType~ {
        -m_format
        -m_nz
        -m_compIndex
        -m_unCompIndex
        +SetMatrixFromCSRFormat()
        +SetMatrixFromCSCFormat()
    }
    
    class GPUSparseMatrix~ElemType~ {
        -m_format
        -m_nz
        -m_cusparseHandle
        +SetMatrixFromCSRFormat()
        +SetMatrixFromCSCFormat()
    }
    
    MatrixBase <|-- BaseMatrix~ElemType~
    BaseMatrix~ElemType~ <|-- CPUMatrix~ElemType~
    BaseMatrix~ElemType~ <|-- GPUMatrix~ElemType~
    BaseMatrix~ElemType~ <|-- CPUSparseMatrix~ElemType~
    BaseMatrix~ElemType~ <|-- GPUSparseMatrix~ElemType~
    Matrix~ElemType~ o-- CPUMatrix~ElemType~
    Matrix~ElemType~ o-- GPUMatrix~ElemType~
    Matrix~ElemType~ o-- CPUSparseMatrix~ElemType~
    Matrix~ElemType~ o-- GPUSparseMatrix~ElemType~
```

Sources: [Source/Math/Matrix.h:57-187](Source/Math/Matrix.h:57-187), [Source/Math/Matrix.cpp:162-167](Source/Math/Matrix.cpp:162-167), [Source/Math/CPUMatrix.h:34-65](Source/Math/CPUMatrix.h:34-65), [Source/Math/GPUMatrix.h:129-168](Source/Math/GPUMatrix.h:129-168)

### Matrix Class Hierarchy

The matrix implementation follows this hierarchy:

1. **MatrixBase**: Interface defining basic matrix operations
2. **BaseMatrix\<ElemType\>**: Templated base implementation with common functionality
3. **Specialized Matrix Implementations**:
   - **CPUMatrix**: Dense matrix operations on CPU
   - **GPUMatrix**: Dense matrix operations on GPU (via CUDA)
   - **CPUSparseMatrix**: Sparse matrix operations on CPU
   - **GPUSparseMatrix**: Sparse matrix operations on GPU (via cuSPARSE)
4. **Matrix**: A facade class that manages these implementations and handles device transitions

The `Matrix` class is the primary interface used by higher-level components. It transparently selects the appropriate implementation based on data location and format.

## Device Management

CNTK supports computation on both CPU and GPU with transparent data transfer between devices.

### Device Selection and Initialization

```mermaid
flowchart TD
    Start["Device Selection"] --> Config{"Config Specifies\nDevice?"}
    Config -->|"device=auto" | AutoSelect["Auto-select Best GPU"]
    Config -->|"device=cpu" | UseCPU["Use CPU (deviceId=-1)"]
    Config -->|"device=N" | UseGPU["Use GPU N (deviceId=N)"]
    
    AutoSelect --> BestGpu["BestGpu::GetDevice()"]
    BestGpu --> EnumGPUs["Enumerate Available GPUs"]
    EnumGPUs --> CheckCC["Check Compute Capability\n(minimum 3.0 required)"]
    CheckCC --> Filter["Filter Unsuitable GPUs"]
    Filter --> Score["Score GPUs by:\n- Memory\n- Utilization\n- Cores"]
    Score --> SelectBest["Select Best GPU"]
    
    UseCPU --> PrepareDevice["Prepare Device Context"]
    UseGPU --> ValidateGPU["Validate GPU Exists\nand Check Capability"]
    ValidateGPU --> PrepareDevice
    SelectBest --> PrepareDevice
```

Sources: [Source/Common/BestGpu.cpp:133-165](Source/Common/BestGpu.cpp:133-165), [Source/CNTK/CNTK.cpp:100-135](Source/CNTK/CNTK.cpp:100-135), [Source/Common/BestGpu.h:20-57](Source/Common/BestGpu.h:20-57)

### Data Location Management

The `Matrix` class tracks the current location of matrix data (CPU, GPU, or both) and handles transfers when needed:

```mermaid
stateDiagram-v2
    [*] --> NONE: New matrix
    NONE --> CPU: CPU operation
    NONE --> GPU: GPU operation
    CPU --> BOTH: Read on GPU (creates temp copy)
    GPU --> BOTH: Read on CPU (creates temp copy)
    BOTH --> CPU: Write to CPU only
    BOTH --> GPU: Write to GPU only
    CPU --> GPU: Transfer to GPU
    GPU --> CPU: Transfer to CPU
```

This state management minimizes unnecessary data transfers between devices, which can be a significant performance bottleneck.

Sources: [Source/Math/Matrix.cpp:217-284](Source/Math/Matrix.cpp:217-284), [Source/Math/Matrix.cpp:173-176](Source/Math/Matrix.cpp:173-176)

## Operation Dispatch System

CNTK uses a sophisticated dispatch system to route matrix operations to the appropriate implementation:

```mermaid
flowchart TD
    Start["Matrix Operation"] --> CheckLocation["Check Current\nData Location"]
    CheckLocation --> LocationDecision{"Where is data?"}
    
    LocationDecision -->|"CPU" | CPUType{"Matrix Type?"}
    LocationDecision -->|"GPU" | GPUType{"Matrix Type?"}
    LocationDecision -->|"BOTH" | PreferredDevice["Use Preferred\nDevice Implementation"]
    
    PreferredDevice --> TypeDecision{"Matrix Type?"}
    
    CPUType -->|"DENSE" | CPUDense["Execute on CPUMatrix"]
    CPUType -->|"SPARSE" | CPUSparse["Execute on CPUSparseMatrix"]
    
    GPUType -->|"DENSE" | GPUDense["Execute on GPUMatrix"]
    GPUType -->|"SPARSE" | GPUSparse["Execute on GPUSparseMatrix"]
    
    TypeDecision -->|"DENSE" | CPUDense
    TypeDecision -->|"SPARSE" | CPUSparse
```

This dispatch mechanism is implemented through macros like `DISPATCH_MATRIX_ON_FLAG` and `DISPATCH_MATRIX_ON_FLAG_USECPU_4BOTH`, which standardize the routing of operations based on data location and matrix type.

Sources: [Source/Math/Matrix.cpp:36-113](Source/Math/Matrix.cpp:36-113)

## Mathematical Operations

### Element-wise Operations

CNTK implements a wide range of element-wise operations optimized for both CPU and GPU:

| Operation | Description | Implementation |
|-----------|-------------|----------------|
| Sigmoid | σ(x) = 1/(1+e^(-x)) | Optimized with special case handling |
| Tanh | tanh(x) | Uses hardware-optimized functions |
| ReLU | max(0,x) | Optimized branch prediction |
| Sqrt | √x | With protection against negative values |
| Exp | e^x | Hardware-optimized |
| Log | log(x) | Handles underflow with minimum values |
| Abs | \|x\| | Direct implementation |

GPU implementations use CUDA kernels designed to maximize throughput:

```cpp
template <class ElemType>
__global__ void _elementWiseSigmoidOnCuda(
    const ElemType* a,
    ElemType* res,
    const CUDA_LONG N)
{
    CALCULATE_ELEMENTWISE_INDEX_OR_EXIT(id, N);
    if (a[id] >= 0)
    {
        comp_t e = exp_(-(comp_t)a[id]);
        res[id] = 1 / (1 + e);
    }
    else
    {
        comp_t e = exp_((comp_t)a[id]);
        res[id] = e / (1 + e);
    }
}
```

The CUDA kernels use templates for different numeric types (float, double, half) and include optimizations for numerical stability.

Sources: [Source/Math/GPUMatrixCUDAKernels.cuh:234-255](Source/Math/GPUMatrixCUDAKernels.cuh:234-255), [Source/Math/GPUMatrix.cu:447-493](Source/Math/GPUMatrix.cu:447-493)

### Matrix-Matrix Operations

Matrix multiplications and related operations form the core of neural network computations:

```mermaid
flowchart LR
    A["Matrix A"] --> Multiply["Matrix Multiplication\nC = A * B"]
    B["Matrix B"] --> Multiply
    Multiply --> C["Result Matrix C"]
    
    subgraph "CPU Implementation"
        BLAS["BLAS/LAPACK Library\n(cblas_sgemm/dgemm)"]
    end
    
    subgraph "GPU Implementation"
        CUBLAS["cuBLAS Library\n(cublasSgemm/cublasDgemm)"]
    end
```

These operations leverage highly optimized libraries:
- CPU: BLAS/LAPACK (with MKL support when available)
- GPU: NVIDIA cuBLAS

The implementation handles transposition, scaling factors, and different matrix storage formats.

Sources: [Source/Math/CPUMatrixImpl.h:3000-3500](Source/Math/CPUMatrixImpl.h:3000-3500), [Source/Math/GPUMatrix.cu:800-900](Source/Math/GPUMatrix.cu:800-900)

## Sparse Matrix Support

CNTK provides specialized support for sparse matrices, which are essential for efficiently handling operations like word embeddings and language models.

### Sparse Matrix Formats

The library supports multiple sparse formats:

```mermaid
flowchart TD
    Matrix["Logical Matrix"] --> Formats["Sparse Formats"]
    
    Formats --> CSR["CSR Format\n(Compressed Sparse Row)"]
    Formats --> CSC["CSC Format\n(Compressed Sparse Column)"]
    Formats --> BlockCol["Block Column Format"]
    Formats --> BlockRow["Block Row Format"]
    
    CSR --> CSRData["Values Array +\nColumn Indices +\nRow Pointers"]
    CSC --> CSCData["Values Array +\nRow Indices +\nColumn Pointers"]
    BlockCol --> BlockColData["Values Array +\nBlock IDs"]
    BlockRow --> BlockRowData["Values Array +\nBlock IDs"]
```

These formats allow efficient storage and computation for matrices with many zero elements.

Sources: [Source/Math/GPUSparseMatrix.cu:64-70](Source/Math/GPUSparseMatrix.cu:64-70), [Source/Math/CPUSparseMatrix.cpp:111-117](Source/Math/CPUSparseMatrix.cpp:111-117)

### Specialized Sparse Operations

The library provides optimized implementations for operations involving sparse matrices:

1. **Sparse-Dense Matrix Multiplication**: Uses specialized algorithms to skip multiplications with zero elements
2. **Format Conversions**: Efficient conversions between sparse formats and between sparse and dense formats
3. **Specialized Gradient Updates**: Optimized for sparse gradient representations

```cpp
// Example of sparse-dense matrix multiplication using cuSPARSE
CUSPARSE_CALL(cusparseSetStream(cusparseHandle, t_stream));
if (transposeA) {
    CUSPARSE_CALL(cusparseScsrmm2(cusparseHandle, CUSPARSE_OPERATION_TRANSPOSE,
                                 CUSPARSE_OPERATION_NON_TRANSPOSE,
                                 a.GetNumCols(), b.GetNumCols(), a.GetNumRows(),
                                 a.NzCount(), &alpha, descr, a.NzValues(),
                                 a.RowLocation(), a.ColLocation(),
                                 b.Data(), b.GetNumRows(), &beta,
                                 c.Data(), c.GetNumRows()));
}
```

Sources: [Source/Math/GPUSparseMatrix.cu:295-315](Source/Math/GPUSparseMatrix.cu:295-315)

## Performance Optimizations

### GPU Acceleration

CNTK implements several GPU optimizations:

```mermaid
flowchart TD
    Start["Matrix Operation"] --> GPUAvailable{"GPU Available?"}
    GPUAvailable -->|"Yes" | DataOnGPU{"Data on GPU?"}
    GPUAvailable -->|"No" | CPUExec["Execute on CPU"]
    
    DataOnGPU -->|"Yes" | GPUExec["Execute on GPU"]
    DataOnGPU -->|"No" | Transfer["Transfer to GPU\n(Device to Device if needed)"]
    Transfer --> GPUExec
    
    GPUExec --> SyncRequired{"Sync Required?"}
    SyncRequired -->|"Yes" | Sync["SyncGuard:\nSynchronize GPU"]
    SyncRequired -->|"No" | NoSync["Continue Asynchronously"]
    
    Sync --> Complete["Operation Complete"]
    NoSync --> Complete
    CPUExec --> Complete
```

The `SyncGuard` mechanism provides conditional synchronization for GPU operations, balancing performance with correctness.

Sources: [Source/Math/GPUMatrix.cu:124-165](Source/Math/GPUMatrix.cu:124-165), [Source/Math/GPUMatrix.cu:252-260](Source/Math/GPUMatrix.cu:252-260)

### Memory Management

The math library includes specialized memory management:

1. **TracingGPUMemoryAllocator**: Provides debugging capabilities for GPU memory usage
2. **Workspace Reuse**: Reuses temporary workspaces to reduce allocation overhead
3. **Even-Size Allocations**: Ensures allocations are properly aligned for optimized operations

```cpp
template <typename AllocatedElemType>
AllocatedElemType* TracingGPUMemoryAllocator::AllocateNoTrace(int deviceId, size_t numElements)
{
    AllocatedElemType* deviceBufferPtr;
    PrepareDevice(deviceId);
    // In case numElements is odd we allocate a buffer with one more element
    // This helps with operations like curandGenerateNormal
    CUDA_CALL(cudaMalloc((void**) &deviceBufferPtr, 
              sizeof(AllocatedElemType) * AsMultipleOf(numElements, 2)));
    return deviceBufferPtr;
}
```

Sources: [Source/Math/GPUMatrix.cu:167-248](Source/Math/GPUMatrix.cu:167-248)

## Device Selection Strategies

CNTK can automatically select the best GPU for computation:

```mermaid
flowchart TD
    Start["GPU Selection"] --> AllowList{"Allowed Device\nList?"}
    AllowList -->|"Yes" | FilterAllowed["Filter to Allowed Devices"]
    AllowList -->|"No" | CheckAll["Consider All Devices"]
    
    FilterAllowed --> DisallowUnsupported["Disallow Unsupported Devices\n(Compute Capability < 3.0)"]
    CheckAll --> DisallowUnsupported
    
    DisallowUnsupported --> NVMLData["Query NVML Data\n(Memory, Utilization)"]
    NVMLData --> CUDAData["Query CUDA Properties\n(Cores, Compute Capability)"]
    
    CUDAData --> ScoreDevices["Score Devices Based On:\n- Memory Available\n- GPU Utilization\n- CUDA Cores\n- Exclusive Access"]
    
    ScoreDevices --> SelectBest["Select Highest\nScoring GPU"]
    SelectBest --> LockRequired{"Lock Required?"}
    
    LockRequired -->|"Yes" | TryLock["Try to Lock GPU\nwith CrossProcessMutex"]
    LockRequired -->|"No" | ReturnDevice["Return Selected\nDevice ID"]
    
    TryLock --> LockSuccess{"Lock\nAcquired?"}
    LockSuccess -->|"Yes" | ReturnDevice
    LockSuccess -->|"No" | NextBest["Try Next Best GPU"]
    NextBest --> SelectBest
```

This intelligent selection process helps optimize performance in multi-user environments by considering current GPU utilization and memory availability.

Sources: [Source/Common/BestGpu.cpp:112-123](Source/Common/BestGpu.cpp:112-123), [Source/Common/BestGpu.cpp:133-165](Source/Common/BestGpu.cpp:133-165)

## Precision Types

CNTK supports multiple numeric precision types:

| Type | Description | Usage |
|------|-------------|-------|
| float | 32-bit floating point | Default precision for most operations |
| double | 64-bit floating point | Higher precision when needed |
| half | 16-bit floating point | Memory-efficient training on supported GPUs |

The math library is heavily templated to support these different types, with specialized implementations for operations where precision matters.

Sources: [Source/CNTK/CNTK.cpp:766-783](Source/CNTK/CNTK.cpp:766-783), [Source/Math/GPUMatrix.cu:87-117](Source/Math/GPUMatrix.cu:87-117)

## Summary

The Math and Computation module in CNTK provides a robust foundation for neural network operations with:

1. A flexible matrix architecture supporting different devices and formats
2. Efficient device management and memory handling
3. Optimized mathematical operations for both dense and sparse matrices
4. Multiple precision types to balance accuracy and performance

This infrastructure enables the higher-level neural network components to focus on algorithmic concerns while relying on the math library for efficient execution.

Sources: [Source/Math/Matrix.h:57-187](Source/Math/Matrix.h:57-187), [Source/Math/GPUMatrix.cu:124-165](Source/Math/GPUMatrix.cu:124-165), [Source/Math/CPUMatrix.h:34-65](Source/Math/CPUMatrix.h:34-65)

---

# Page: Matrix Operations

# Matrix Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/Math/CPUMatrix.h](Source/Math/CPUMatrix.h)
- [Source/Math/CPUMatrixImpl.h](Source/Math/CPUMatrixImpl.h)
- [Source/Math/CPUSparseMatrix.cpp](Source/Math/CPUSparseMatrix.cpp)
- [Source/Math/CPUSparseMatrix.h](Source/Math/CPUSparseMatrix.h)
- [Source/Math/Convolution.cuh](Source/Math/Convolution.cuh)
- [Source/Math/GPUMatrix.cu](Source/Math/GPUMatrix.cu)
- [Source/Math/GPUMatrix.h](Source/Math/GPUMatrix.h)
- [Source/Math/GPUMatrixCUDAKernels.cuh](Source/Math/GPUMatrixCUDAKernels.cuh)
- [Source/Math/GPUSparseMatrix.cu](Source/Math/GPUSparseMatrix.cu)
- [Source/Math/GPUSparseMatrix.h](Source/Math/GPUSparseMatrix.h)
- [Source/Math/Matrix.cpp](Source/Math/Matrix.cpp)
- [Source/Math/Matrix.h](Source/Math/Matrix.h)
- [Source/Math/NoGPU.cpp](Source/Math/NoGPU.cpp)

</details>



This page documents the matrix operations in Microsoft Cognitive Toolkit (CNTK), which form the mathematical foundation for neural network computations. We'll cover the matrix class architecture, how different matrix types are implemented, and the core operations that drive computational efficiency across CPU and GPU devices. For information on convolution-specific implementations, see [Convolution Implementation](#5.2), and for details on device execution strategies, see [CPU/GPU Execution](#5.3).

## Matrix Class Architecture

CNTK implements a flexible architecture for handling matrix operations across different devices and storage formats. This architecture ensures consistent behavior while optimizing performance for each hardware target.

```mermaid
classDiagram
    class MatrixBase {
        <<interface>>
        +GetDeviceId()
        +GetMatrixType()
        +GetFormat()
        +CastAssignValuesOf()
    }
    
    class Matrix~ElemType~ {
        -BaseMatrix* m_baseMatrix
        -GPUMatrix* m_GPUMatrix
        -CPUMatrix* m_CPUMatrix
        -GPUSparseMatrix* m_GPUSparseMatrix
        -CPUSparseMatrix* m_CPUSparseMatrix
        -MatrixType m_matrixType
        -CurrentDataLocation m_currentDataLocation
        +SetDataLocation()
        +SwitchToMatrixType()
        +TransferToDevice()
    }
    
    class BaseMatrix~ElemType~ {
        #m_numRows
        #m_numCols
        #m_sob
        +GetNumRows()
        +GetNumCols()
        +OwnBuffer()
    }
    
    class CPUMatrix~ElemType~ {
        +ElementWiseOperations()
        +MatrixOperations()
    }
    
    class GPUMatrix~ElemType~ {
        +ElementWiseOperations()
        +MatrixOperations()
        +GetCublasHandle()
    }
    
    class CPUSparseMatrix~ElemType~ {
        +SparseOperations()
    }
    
    class GPUSparseMatrix~ElemType~ {
        +SparseOperations()
    }
    
    MatrixBase <|-- Matrix~ElemType~
    BaseMatrix~ElemType~ <|-- CPUMatrix~ElemType~
    BaseMatrix~ElemType~ <|-- GPUMatrix~ElemType~
    BaseMatrix~ElemType~ <|-- CPUSparseMatrix~ElemType~
    BaseMatrix~ElemType~ <|-- GPUSparseMatrix~ElemType~
    Matrix~ElemType~ o-- CPUMatrix~ElemType~
    Matrix~ElemType~ o-- GPUMatrix~ElemType~
    Matrix~ElemType~ o-- CPUSparseMatrix~ElemType~
    Matrix~ElemType~ o-- GPUSparseMatrix~ElemType~
```

Sources: [Source/Math/Matrix.h:58-73](), [Source/Math/Matrix.h:71-202](), [Source/Math/Matrix.cpp:147-284]()

### Data Location Management

CNTK matrices can exist in three different states:

| Location | Description |
|----------|-------------|
| `CPU` | Data exists only on CPU memory |
| `GPU` | Data exists only on GPU memory |
| `BOTH` | Data exists on both CPU and GPU memory |

The `Matrix` class handles data transfers between devices through the `TransferToDevice` and `TransferFromDeviceToDevice` methods.

Sources: [Source/Math/Matrix.h:35-40](), [Source/Math/Matrix.cpp:172-284]()

### Matrix Types

CNTK supports both dense and sparse matrix representations:

```mermaid
graph TD
    subgraph "Matrix Types"
        Matrix["Matrix<ElemType>"] --> Dense["Dense Matrix"]
        Matrix --> Sparse["Sparse Matrix"]
        
        Sparse --> CSR["Compressed Sparse Row (CSR)"]
        Sparse --> CSC["Compressed Sparse Column (CSC)"]
        Sparse --> BlockCol["Sparse Block Column"]
        Sparse --> BlockRow["Sparse Block Row"]
    end
```

Sources: [Source/Math/Matrix.h:43-48](), [Source/Math/GPUSparseMatrix.h:99-117](), [Source/Math/CPUSparseMatrix.h:111-116]()

## Operation Dispatching

One of the key design elements is how matrix operations are dispatched to the appropriate implementation based on data location and matrix type.

```mermaid
flowchart TD
    Start["Operation on Matrix"] --> CheckLocation["Check Current Data Location"]
    CheckLocation --> GPU["GPU or BOTH"]
    CheckLocation --> CPU["CPU"]
    
    GPU --> CheckGPUType["Check Matrix Type"]
    CPU --> CheckCPUType["Check Matrix Type"]
    
    CheckGPUType --> GPUDense["Execute on GPUMatrix"]
    CheckGPUType --> GPUSparse["Execute on GPUSparseMatrix"]
    
    CheckCPUType --> CPUDense["Execute on CPUMatrix"]
    CheckCPUType --> CPUSparse["Execute on CPUSparseMatrix"]
```

CNTK uses macros like `DISPATCH_MATRIX_ON_FLAG` to route operations to the appropriate implementation based on the current data location and matrix type.

Sources: [Source/Math/Matrix.cpp:33-146]()

## Core Matrix Operations

### Element-wise Operations

The system supports a comprehensive set of element-wise operations:

| Operation Category | Examples |
|--------------------|----------|
| Arithmetic | Addition, Subtraction, Multiplication, Division |
| Mathematical | Sigmoid, Tanh, Exp, Log, Sqrt, Abs |
| Trigonometric | Sin, Cos, Tan, Asin, Acos, Atan |
| Hyperbolic | Sinh, Cosh, Tanh |
| Special | ReLU and derivatives |

Element-wise operations are implemented in both CPU and GPU versions:

```mermaid
graph TD
    subgraph "Element-wise Operations"
        OpRequest["Operation Request"] --> Dispatcher["Operation Dispatcher"]
        
        Dispatcher --> CPUImpl["CPU Implementation<br>(Loops with OpenMP)"]
        Dispatcher --> GPUImpl["GPU Implementation<br>(CUDA Kernels)"]
        
        GPUImpl --> GPUKernel["Launch CUDA Kernel<br>One Thread Per Element"]
    end
```

Sources: [Source/Math/GPUMatrix.cu:447-493](), [Source/Math/GPUMatrixCUDAKernels.cuh:234-256](), [Source/Math/CPUMatrixImpl.h:3507-3664]()

### Matrix Multiplication and BLAS Operations

Matrix multiplication and other BLAS (Basic Linear Algebra Subprograms) operations are fundamental to neural network computations:

```mermaid
flowchart TD
    subgraph "Matrix Multiplication"
        MatMul["MultiplyAndAdd/\nMultiplyAndWeightedAdd"] --> CheckDevices["Check Device Location"]
        
        CheckDevices --> CPUBlas["CPU BLAS Implementation<br>(cblas_sgemm/dgemm)"]
        CheckDevices --> GPUBlas["GPU BLAS Implementation<br>(cublasSgemm/cublasDgemm)"]
    end
```

The implementation uses optimized BLAS libraries on both CPU and GPU:
- CPU: Standard BLAS or MKL
- GPU: cuBLAS

Sources: [Source/Math/CPUMatrixImpl.h:6064-6204](), [Source/Math/GPUMatrix.cu:2064-2134]()

### Specialized Operations

CNTK provides specialized operations for deep learning:

| Operation | Description |
|-----------|-------------|
| Dropout | Randomly zeros elements during training |
| Batch Normalization | Normalizes activations in a mini-batch |
| Pooling | Max or average pooling operations |
| Activation Functions | Sigmoid, ReLU, Tanh, etc. |

Sources: [Source/Math/GPUMatrix.cu:2872-2958](), [Source/Math/CPUMatrixImpl.h:8504-8642]()

## Memory Management

### Buffer Allocation and Layout

Matrices in CNTK are stored in column-major order for compatibility with BLAS libraries. Memory allocation is handled differently depending on the device:

- **CPU**: Standard allocation via `new[]`
- **GPU**: CUDA memory allocation via `cudaMalloc`

Sources: [Source/Math/GPUMatrix.cu:126-137](), [Source/Math/CPUMatrixImpl.h:112-145]()

### Slicing and Views

CNTK supports efficient slicing operations that create views into existing matrices without copying data:

```mermaid
graph TD
    subgraph "Matrix Views"
        Original["Original Matrix<br>m_numRows x m_numCols"] --> View["Column Slice View<br>m_numRows x sliceNumCols"]
        
        View --> SharedData["Shared Data Buffer<br>with m_sliceViewOffset"]
        Original --> SharedData
    end
```

The key to this efficiency is the `m_sliceViewOffset` member which allows a slice to reference a portion of the original buffer.

Sources: [Source/Math/GPUMatrix.cu:622-634](), [Source/Math/CPUMatrixImpl.h:211-222]()

## GPU-Specific Optimizations

CNTK implements several GPU-specific optimizations:

1. **CUDA Kernels**: Custom CUDA kernels for element-wise operations
2. **Memory Management**: Smart handling of device memory allocation
3. **Asynchronous Execution**: Operations can execute asynchronously
4. **Stream Management**: Uses CUDA streams for overlapping operations

The `SyncGuard` class manages synchronization between CPU and GPU operations to ensure correctness.

Sources: [Source/Math/GPUMatrix.h:71-87](), [Source/Math/GPUMatrixCUDAKernels.cuh:178-224]()

## Example: Matrix Multiplication Flow

Here's how a typical matrix multiplication operation flows through the system:

```mermaid
sequenceDiagram
    participant User
    participant Matrix as Matrix<ElemType>
    participant Dispatcher as DISPATCH_MATRIX_ON_FLAG
    participant CPUMatrix as CPUMatrix<ElemType>
    participant GPUMatrix as GPUMatrix<ElemType>
    participant BLAS as BLAS/cuBLAS
    
    User->>Matrix: MultiplyAndWeightedAdd(A, B, C)
    Matrix->>Dispatcher: Check location & type
    
    alt GPU Implementation
        Dispatcher->>GPUMatrix: MultiplyAndWeightedAdd
        GPUMatrix->>GPUMatrix: GetCublasHandle()
        GPUMatrix->>BLAS: cublasSgemm/cublasDgemm
    else CPU Implementation
        Dispatcher->>CPUMatrix: MultiplyAndWeightedAdd
        CPUMatrix->>BLAS: cblas_sgemm/cblas_dgemm
    end
    
    Matrix->>User: Return result
```

Sources: [Source/Math/Matrix.cpp:6064-6144](), [Source/Math/GPUMatrix.cu:2064-2134]()

## Sparse Matrix Representation

Sparse matrices store only non-zero elements to save memory. CNTK supports several sparse formats:

| Format | Description |
|--------|-------------|
| CSR | Compressed Sparse Row - Efficient for row operations |
| CSC | Compressed Sparse Column - Efficient for column operations |
| Block | Block-based formats for specialized operations |

A sparse matrix representation includes:
- Values array (non-zero elements)
- Row/column indices
- Compressed indices (row/column pointers)

Sources: [Source/Math/GPUSparseMatrix.h:122-214](), [Source/Math/CPUSparseMatrix.h:106-124]()

## Conclusion

The matrix operations system in CNTK provides a flexible and efficient foundation for neural network computations. By abstracting the details of CPU vs. GPU implementation and dense vs. sparse representation, it allows the rest of the toolkit to focus on algorithms rather than low-level details. The system handles the complexity of memory management, device transfers, and optimized implementations, enabling high-performance deep learning on a variety of hardware.

---

# Page: Convolution Implementation

# Convolution Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [README.md](README.md)
- [Source/1BitSGD/AllReduceDistGradAggregator.h](Source/1BitSGD/AllReduceDistGradAggregator.h)
- [Source/1BitSGD/MatrixQuantizer.h](Source/1BitSGD/MatrixQuantizer.h)
- [Source/1BitSGD/QuantizedDataParallelDistributedLearner.h](Source/1BitSGD/QuantizedDataParallelDistributedLearner.h)
- [Source/1BitSGD/QuantizedDistributedCommunicator.h](Source/1BitSGD/QuantizedDistributedCommunicator.h)
- [Source/ComputationNetworkLib/ConvolutionalNodes.h](Source/ComputationNetworkLib/ConvolutionalNodes.h)
- [Source/Math/ConvolutionEngine.cpp](Source/Math/ConvolutionEngine.cpp)
- [Source/Math/ConvolutionEngine.h](Source/Math/ConvolutionEngine.h)
- [Source/Math/ConvolveGeometry.h](Source/Math/ConvolveGeometry.h)
- [Source/Math/CuDnnConvolutionEngine.cu](Source/Math/CuDnnConvolutionEngine.cu)
- [Tests/UnitTests/MathTests/ConvolutionEngineTests.cpp](Tests/UnitTests/MathTests/ConvolutionEngineTests.cpp)
- [bindings/python/cntk/ops/tests/kernel_test.py](bindings/python/cntk/ops/tests/kernel_test.py)
- [bindings/python/cntk/tests/attributes_test.py](bindings/python/cntk/tests/attributes_test.py)

</details>



This document provides a detailed explanation of the convolution operation implementation in CNTK. It covers the internal architecture, algorithms, and optimizations used to efficiently process convolution operations across different hardware targets. For information about using convolution in your neural networks, see [Model Types and Layers](#7) and [Convolutional Networks](#7.3).

## Overview

Convolution is a fundamental operation in deep learning, particularly for computer vision tasks. CNTK implements convolution using a layered architecture that separates the mathematical definition of the operation from its hardware-specific implementations. This enables efficient execution on both CPU and GPU while maintaining a consistent programming model.

```mermaid
flowchart TD
    subgraph "Node Layer"
        ConvNodeBase["ConvolutionNodeBase<br>Base class for convolution operations"]
        ConvNodeExt["ConvolutionNodeBaseExtended<br>Adds functionality specific to convolution"]
        ConvNode["ConvolutionNode<br>Actual implementation"]
    end
    
    subgraph "Engine Layer"
        ConvEng["ConvolutionEngine<br>Abstract base class"]
        RefEng["ReferenceConvolutionEngine<br>CPU implementation for any geometry"]
        CuDnnEng["CuDnnConvolutionEngine<br>GPU implementation using cuDNN"]
        LegacyEng["LegacyConvolutionEngine<br>Backward compatibility"]
    end
    
    subgraph "Geometry"
        ConvGeom["ConvolveGeometry<br>Defines convolution parameters"]
    end
    
    ConvNodeBase --> ConvNodeExt
    ConvNodeExt --> ConvNode
    ConvNode --> ConvEng
    ConvEng --> RefEng
    ConvEng --> CuDnnEng
    ConvEng --> LegacyEng
    ConvEng --> ConvGeom
```

Sources: [Source/ComputationNetworkLib/ConvolutionalNodes.h:16-451](Source/ComputationNetworkLib/ConvolutionalNodes.h:16-451), [Source/Math/ConvolutionEngine.h:39-110](Source/Math/ConvolutionEngine.h:39-110)

## Data Layouts and Formats

CNTK supports two different storage formats for tensors in convolution operations:

```mermaid
flowchart TD
    subgraph "HWC (Legacy) Format"
        HWCT["Tensor: [C x W x H x T]"]
        HWCFilter["Filter: [K x W\" x H\" x C]"]
        HWCExplain["- C channels are tuples of scalars<br>- Each sample is a column-major matrix"]
    end
    
    subgraph "CHW (cuDNN) Format"
        CHWT["Tensor: [W x H x C x T]"]
        CHWFilter["Filter: [W\" x H\" x C x K]"]
        CHWExplain["- Channels are planes<br>- Used by both GPU and CPU implementations"]
    end
    
    Input["Input Matrix"] --> |"Format transformation"| HWCT
    Input --> |"Format transformation"| CHWT
```

Where:
- T = samples (batch size)
- W, H = width, height (W', H' for output, W", H" for kernel)
- C = input channels
- K = output channels (filters or feature maps)

The CHW format is preferred and is the default for modern implementations, while HWC is maintained for backward compatibility.

Sources: [Source/ComputationNetworkLib/ConvolutionalNodes.h:20-46](Source/ComputationNetworkLib/ConvolutionalNodes.h:20-46)

## Core Components

### ConvolveGeometry

The `ConvolveGeometry` class defines all spatial attributes of a convolution operation:

```mermaid
classDiagram
    class ConvolveGeometry {
        +InputShape() TensorShape
        +OutputShape() TensorShape
        +KernelShape() TensorShape
        +MapCount() TensorShape
        +Stride() TensorShape
        +Sharing() BoolVec
        +AutoPad() BoolVec
        +LowerPad() TensorShape
        +UpperPad() TensorShape
        +KernelCount() size_t
        +ComputeOutputShape() TensorShape
    }
```

It calculates the output shape and provides lookup maps (`MpRowCol`, `MpRowIwht`, etc.) that define which input elements contribute to each output element, which is crucial for the reference implementation.

The output shape is calculated using the formula:
```
outputShape[i] = (inputShape[i] + (lowerPad[i] + upperPad[i]) - (kernelShape[i] + (kernelShape[i]-1)*(dilation[i]-1)))/stride[i] + 1
```

Sources: [Source/Math/ConvolveGeometry.h:25-102](Source/Math/ConvolveGeometry.h:25-102), [Source/ComputationNetworkLib/ConvolutionalNodes.h:247-253](Source/ComputationNetworkLib/ConvolutionalNodes.h:247-253)

### ConvolutionEngine

`ConvolutionEngine` is an abstract base class that defines the interface for all convolution implementations:

```mermaid
classDiagram
    class ConvolutionEngine {
        <<abstract>>
        +Forward(in, kernel, out, workspace)
        +BackwardData(srcGrad, kernel, grad, accumulateGradient, workspace)
        +BackwardKernel(srcGrad, in, kernelGrad, accumulateGradient, allowReuse, workspace)
        +Geometry() ConvolveGeometryPtr
        #EnsureCompatible()* 
        #EnsureConvolutionInitialized()*
        #ForwardCore()*
        #BackwardDataCore()*
        #BackwardKernelCore()*
    }
    
    ConvolutionEngine <|-- ReferenceConvolutionEngine
    ConvolutionEngine <|-- CuDnnConvolutionEngine
    ConvolutionEngine <|-- LegacyConvolutionEngine
```

The engine implementations are:

1. **ReferenceConvolutionEngine**: A CPU implementation that can handle any convolution geometry. It uses precomputed lookup maps for efficient calculation but is generally slower than optimized implementations.

2. **CuDnnConvolutionEngine**: Uses NVIDIA's cuDNN library for GPU acceleration. It supports auto-tuning to find the most efficient algorithm for the given input dimensions.

3. **LegacyConvolutionEngine**: Maintains backward compatibility with older CNTK models that use the HWC layout.

Sources: [Source/Math/ConvolutionEngine.h:39-110](Source/Math/ConvolutionEngine.h:39-110), [Source/Math/ConvolutionEngine.cpp:131-256](Source/Math/ConvolutionEngine.cpp:131-256)

## Implementation Details

### Forward Pass

The forward convolution operation follows these steps:

1. Verify compatibility of shapes and data layouts
2. Initialize the convolution engine if not already done
3. Call the engine-specific forward implementation
4. For CuDNN implementation:
   - Select the best algorithm for the given shapes and memory constraints
   - Apply the convolution using cuDNN primitives
5. For Reference implementation:
   - Use lookup maps to compute the convolution

```mermaid
sequenceDiagram
    participant Node as ConvolutionNode
    participant Engine as ConvolutionEngine
    participant Impl as EngineImplementation
    
    Note over Node: ForwardProp
    Node->>Engine: Forward(in, kernel, out, workspace)
    Engine->>Engine: EnsureCompatible()
    Engine->>Engine: EnsureConvolutionInitialized()
    Engine->>Impl: ForwardCore(in, kernel, out, workspace)
    alt CuDnn Implementation
        Impl->>Impl: Find best algorithm
        Impl->>Impl: cudnnConvolutionForward()
    else Reference Implementation
        Impl->>Impl: Matrix::ConvolutionForward()
    end
    Impl-->>Node: Completed output
```

Sources: [Source/Math/ConvolutionEngine.cpp:14-31](Source/Math/ConvolutionEngine.cpp:14-31), [Source/Math/CuDnnConvolutionEngine.cu:272-323](Source/Math/CuDnnConvolutionEngine.cu:272-323), [Source/ComputationNetworkLib/ConvolutionalNodes.h:506-520](Source/ComputationNetworkLib/ConvolutionalNodes.h:506-520)

### Backward Pass

The backward pass consists of two operations:

1. **BackwardData**: Computes the gradient with respect to the input
2. **BackwardKernel**: Computes the gradient with respect to the weights

```mermaid
sequenceDiagram
    participant Node as ConvolutionNode
    participant Engine as ConvolutionEngine
    
    Note over Node: BackpropTo(inputIndex)
    alt inputIndex == 0 (weights)
        Node->>Engine: BackwardKernel(outputGrad, input, weightGrad, accumulate, workspace)
    else inputIndex == 1 (input data)
        Node->>Engine: BackwardData(outputGrad, weights, inputGrad, accumulate, workspace)
    end
```

These operations follow the same pattern as the forward pass, with engine-specific implementations handling the actual computation.

Sources: [Source/ComputationNetworkLib/ConvolutionalNodes.h:522-552](Source/ComputationNetworkLib/ConvolutionalNodes.h:522-552), [Source/Math/ConvolutionEngine.cpp:33-69](Source/Math/ConvolutionEngine.cpp:33-69)

## cuDNN Integration and Optimization

The CNTK cuDNN implementation includes several optimizations:

### Algorithm Selection

cuDNN provides multiple algorithm implementations for convolution. CNTK automatically selects the best algorithm based on:
- Available memory
- Input shapes
- Performance characteristics

```mermaid
flowchart TD
    Start["Start Algorithm Selection"] --> Memory["Check Available Memory"]
    Memory --> FDeterministic{"Force Deterministic?"}
    
    FDeterministic -->|"Yes"| DeterministicAlgo["Use Deterministic Algorithm<br>IMPLICIT_GEMM for forward<br>ALGO_1 for backward"]
    FDeterministic -->|"No"| FreeDim{"Has Free Dimension?"}
    
    FreeDim -->|"Yes"| NoWorkspace["Use Algorithm with No Workspace"]
    FreeDim -->|"No"| FindBest["FindConvolutionForwardAlgorithm<br>Benchmark Available Algorithms"]
    
    FindBest --> SelectBest["Select Best Performing Algorithm"]
    NoWorkspace --> End
    DeterministicAlgo --> End
    SelectBest --> End
    
    End["Use Selected Algorithm"]
```

### Tensor Core Support

For NVIDIA GPUs with tensor cores, CNTK enables tensor core operations when using FP16 (half-precision) data type, providing significant performance improvements for compatible hardware.

### Memory Management

CNTK carefully manages workspace memory for convolution operations:
- Reuses workspace memory when possible
- Adapts to changing batch sizes
- Uses async computation streams to overlap computation and memory transfers

Sources: [Source/Math/CuDnnConvolutionEngine.cu:272-323](Source/Math/CuDnnConvolutionEngine.cu:272-323), [Source/Math/CuDnnConvolutionEngine.cu:496-554](Source/Math/CuDnnConvolutionEngine.cu:496-554)

## Group Convolution

CNTK supports group convolution, which splits input channels into groups where each group has its own set of filters:

```mermaid
flowchart TD
    Input["Input: C channels"] --> Split["Split into G groups<br>Each with C/G channels"]
    Split --> |"Group 1"| Conv1["Convolution with<br>K/G filters"]
    Split --> |"Group 2"| Conv2["Convolution with<br>K/G filters"]
    Split --> |"..."| Conv3["..."]
    Split --> |"Group G"| ConvG["Convolution with<br>K/G filters"]
    
    Conv1 --> Concat["Concatenate outputs<br>Total K output channels"]
    Conv2 --> Concat
    Conv3 --> Concat
    ConvG --> Concat
    
    Concat --> Output["Output: K channels"]
```

Group convolution provides computational efficiency since each group operates on a subset of the input channels. CNTK enforces that:
- Number of output channels (M) must be divisible by the number of groups (G)
- Number of input channels (C) must equal the number of kernel input channels (kC) times the number of groups (G)

Sources: [Source/ComputationNetworkLib/ConvolutionalNodes.h:432-447](Source/ComputationNetworkLib/ConvolutionalNodes.h:432-447), [Source/Math/CuDnnConvolutionEngine.cu:318-319](Source/Math/CuDnnConvolutionEngine.cu:318-319), [README.md:113-129](README.md:113-129)

## Performance Considerations

Several factors affect convolution performance in CNTK:

1. **Engine Selection**: 
   - cuDNN engine is significantly faster for GPU computation
   - Reference engine works for any configuration but is slower

2. **Data Layout**:
   - CHW layout is optimized for modern hardware
   - Converting between layouts can have overhead

3. **Batch Size**:
   - Larger batch sizes generally improve throughput
   - Auto-tuning adapts to different batch sizes

4. **Precision**:
   - FP16 (half-precision) enables tensor core acceleration on supported hardware
   - FP32 (single-precision) provides higher numerical accuracy

5. **Memory Management**:
   - `maxTempMemSizeInSamples` parameter controls temporary memory usage
   - Smaller values use less memory but may require more passes for large batches

Sources: [Source/Math/CuDnnConvolutionEngine.cu:496-554](Source/Math/CuDnnConvolutionEngine.cu:496-554), [bindings/python/cntk/tests/attributes_test.py:16-53](bindings/python/cntk/tests/attributes_test.py:16-53)

## Testing and Validation

CNTK includes extensive tests for convolution operations to ensure correctness and performance:

1. **Functional correctness**:
   - Tests across different input shapes, kernel sizes, and strides
   - Verifies equivalence between different engine implementations

2. **Gradient checking**:
   - Ensures backward pass correctly computes gradients

3. **Performance benchmarking**:
   - Compares algorithm performance for auto-tuning
   - Validates optimizations across different hardware

These tests help maintain reliability across the diverse hardware and configuration options that CNTK supports.

Sources: [Tests/UnitTests/MathTests/ConvolutionEngineTests.cpp:118-214](Tests/UnitTests/MathTests/ConvolutionEngineTests.cpp:118-214), [bindings/python/cntk/ops/tests/kernel_test.py:42-157](bindings/python/cntk/ops/tests/kernel_test.py:42-157)

## Conclusion

The convolution implementation in CNTK provides a flexible and performance-optimized foundation for convolutional neural networks. By abstracting the mathematical definition from the hardware-specific implementation, it achieves both flexibility and efficiency across diverse computing environments.

Key strengths of the implementation include:
- Support for both CPU and GPU execution
- Automatic algorithm selection for optimal performance
- Comprehensive support for convolution variants (grouped, dilated, etc.)
- Memory-efficient execution even with limited resources

For further details on using convolution in your networks, refer to [Convolutional Networks](#7.3) which covers higher-level usage patterns and best practices.

---

# Page: CPU/GPU Execution

# CPU/GPU Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CNTK/CNTK.cpp](Source/CNTK/CNTK.cpp)
- [Source/Common/BestGpu.cpp](Source/Common/BestGpu.cpp)
- [Source/Common/Include/BestGpu.h](Source/Common/Include/BestGpu.h)
- [Source/Math/CPUMatrix.h](Source/Math/CPUMatrix.h)
- [Source/Math/CPUMatrixImpl.h](Source/Math/CPUMatrixImpl.h)
- [Source/Math/CPUSparseMatrix.cpp](Source/Math/CPUSparseMatrix.cpp)
- [Source/Math/CPUSparseMatrix.h](Source/Math/CPUSparseMatrix.h)
- [Source/Math/Convolution.cuh](Source/Math/Convolution.cuh)
- [Source/Math/GPUMatrix.cu](Source/Math/GPUMatrix.cu)
- [Source/Math/GPUMatrix.h](Source/Math/GPUMatrix.h)
- [Source/Math/GPUMatrixCUDAKernels.cuh](Source/Math/GPUMatrixCUDAKernels.cuh)
- [Source/Math/GPUSparseMatrix.cu](Source/Math/GPUSparseMatrix.cu)
- [Source/Math/GPUSparseMatrix.h](Source/Math/GPUSparseMatrix.h)
- [Source/Math/Matrix.cpp](Source/Math/Matrix.cpp)
- [Source/Math/Matrix.h](Source/Math/Matrix.h)
- [Source/Math/NoGPU.cpp](Source/Math/NoGPU.cpp)
- [Tests/EndToEndTests/Examples/Speech/AN4/FeedForward/testcases.yml](Tests/EndToEndTests/Examples/Speech/AN4/FeedForward/testcases.yml)
- [Tests/EndToEndTests/Examples/Speech/AN4/LSTM/testcases.yml](Tests/EndToEndTests/Examples/Speech/AN4/LSTM/testcases.yml)
- [Tests/EndToEndTests/Examples/Text/PennTreebank/RNN/run-test](Tests/EndToEndTests/Examples/Text/PennTreebank/RNN/run-test)
- [Tests/EndToEndTests/Examples/Text/PennTreebank/RNN/testcases.yml](Tests/EndToEndTests/Examples/Text/PennTreebank/RNN/testcases.yml)
- [Tests/EndToEndTests/MetricsDriver.py](Tests/EndToEndTests/MetricsDriver.py)
- [Tests/EndToEndTests/run-test-common](Tests/EndToEndTests/run-test-common)

</details>



This document explains how CNTK manages computation across CPU and GPU devices. It describes the device selection process, how matrices operate across different devices, and the underlying mechanisms for transferring data between devices. For information about specific matrix operations, see [Matrix Operations](#5.1); for convolution implementation details, see [Convolution Implementation](#5.2).

## Device Representation

CNTK uses integer IDs to identify compute devices:
- **CPU**: Represented by `-1` (defined as `CPUDEVICE` constant)
- **GPU**: Represented by non-negative integers (0, 1, 2, etc.), corresponding to CUDA device IDs

```mermaid
graph TD
    subgraph "Device ID Representation"
        CPU["CPU<br>deviceId = -1"] 
        GPU0["GPU 0<br>deviceId = 0"]
        GPU1["GPU 1<br>deviceId = 1"]
        GPUn["GPU n<br>deviceId = n"]
    end
```

Sources: [Source/Common/BestGpu.cpp:123-136](), [Source/Common/Include/BestGpu.h:58-85]()

## Device Selection

### Configuration Options

CNTK supports several options for device selection:

| Configuration Value | Behavior |
|--------------------|----------|
| `auto` | Automatically select best GPU based on availability and capability |
| `cpu` | Force CPU execution |
| `0`, `1`, etc. | Use specific GPU with the given ID |

### Device Selection Process

The device selection process follows these steps:

```mermaid
flowchart TD
    A["Parse deviceId parameter"] --> B{"Is deviceId 'auto'?"}
    B -->|Yes| C["Initialize BestGpu"]
    C --> D["Check excluded devices"]
    D --> E["Disallow unsupported GPUs"]
    E --> F["Select best GPU with specified criteria"]
    B -->|No| G{"Is deviceId 'cpu'?"}
    G -->|Yes| H["Use CPU (deviceId = -1)"]
    G -->|No| I["Use specified GPU device"]
    F --> J["Return selected deviceId"]
    H --> J
    I --> J
```

The `BestGpu` class handles GPU selection with these key features:
- Queries available GPUs and their capabilities
- Checks for compute capability (requires 3.0+)
- Considers memory, utilization, and other factors
- Can lock GPUs for exclusive use

Sources: [Source/Common/BestGpu.cpp:126-164](), [Source/CNTK/CNTK.cpp:496-514]()

## Matrix Class Hierarchy

CNTK uses a carefully designed matrix class hierarchy to abstract computation across different devices.

```mermaid
classDiagram
    class MatrixBase {
        <<interface>>
        +GetDeviceId() int
        +GetMatrixType() MatrixType
        +GetFormat() MatrixFormat
        +CastAssignValuesOf(other)
    }
    
    class Matrix~ElemType~ {
        -m_baseMatrix: BaseMatrix*
        -m_GPUMatrix: shared_ptr
        -m_CPUMatrix: shared_ptr
        -m_GPUSparseMatrix: shared_ptr
        -m_CPUSparseMatrix: shared_ptr
        -m_matrixType: MatrixType
        -m_currentDataLocation: CurrentDataLocation
        -m_preferredDeviceId: int
        +GetDeviceId() int
        +TransferToDeviceIfNotThere(deviceId)
        +SetDataLocation(location, type)
    }
    
    class BaseMatrix~ElemType~ {
        #m_numRows: size_t
        #m_numCols: size_t
        #m_sliceViewOffset: size_t
        +GetComputeDeviceId() int
        +Buffer() ElemType*
    }
    
    class CPUMatrix~ElemType~ {
        +Add(matrix)
        +Multiply(matrix)
        +ElementWiseOperation()
    }
    
    class GPUMatrix~ElemType~ {
        +Add(matrix)
        +Multiply(matrix)
        +ElementWiseOperation()
        +PrepareDevice(deviceId)
    }
    
    MatrixBase <|.. Matrix~ElemType~
    BaseMatrix~ElemType~ <|-- CPUMatrix~ElemType~
    BaseMatrix~ElemType~ <|-- GPUMatrix~ElemType~
    Matrix~ElemType~ o-- CPUMatrix~ElemType~
    Matrix~ElemType~ o-- GPUMatrix~ElemType~
```

The main components of this hierarchy are:

1. `MatrixBase`: Interface defining common matrix operations
2. `BaseMatrix<ElemType>`: Abstract base class for matrix implementations
3. `Matrix<ElemType>`: Main class that maintains both CPU and GPU implementations and dispatches operations
4. `CPUMatrix<ElemType>` and `GPUMatrix<ElemType>`: Device-specific implementations
5. Similar hierarchy exists for sparse matrices with `CPUSparseMatrix<ElemType>` and `GPUSparseMatrix<ElemType>`

Sources: [Source/Math/Matrix.h:58-66](), [Source/Math/Matrix.h:71-86](), [Source/Math/CPUMatrix.h:34-66](), [Source/Math/GPUMatrix.h:128-187]()

## Data Location Management

The Matrix class tracks where data is currently stored using the `CurrentDataLocation` enum:

```mermaid
stateDiagram-v2
    [*] --> NONE: Initialize
    NONE --> CPU: Allocate on CPU
    NONE --> GPU: Allocate on GPU
    CPU --> GPU: TransferToDevice
    GPU --> CPU: TransferToDevice
    CPU --> BOTH: Create temp copy on GPU
    GPU --> BOTH: Create temp copy on CPU
    BOTH --> CPU: Collapse after write to CPU
    BOTH --> GPU: Collapse after write to GPU
```

| Location | Description |
|----------|-------------|
| `NONE` | Matrix is empty or uninitialized |
| `CPU` | Data is only on the CPU |
| `GPU` | Data is only on the GPU |
| `BOTH` | Data is available on both CPU and GPU |

Additionally, the Matrix class tracks the storage format using `MatrixType`:
- `UNDETERMINED`: Type not yet determined
- `DENSE`: Dense matrix format
- `SPARSE`: Sparse matrix format

Sources: [Source/Math/Matrix.h:34-48](), [Source/Math/Matrix.cpp:218-284]()

## Device Dispatch Mechanism

### Operation Dispatch

Operations are dispatched to the appropriate device implementation using macros defined in `Matrix.cpp`:

```mermaid
flowchart TD
    A["Matrix Operation Called"] --> B["Check Current Data Location"]
    B --> C{"Where is the data?"}
    C -->|"CPU"| D{"Matrix Type?"}
    C -->|"GPU"| E{"Matrix Type?"}
    C -->|"BOTH"| F["Choose based on preference<br>(CPU/GPU/Both)"]
    D -->|"DENSE"| G["Execute CPU Dense Implementation"]
    D -->|"SPARSE"| H["Execute CPU Sparse Implementation"]
    E -->|"DENSE"| I["Execute GPU Dense Implementation"]
    E -->|"SPARSE"| J["Execute GPU Sparse Implementation"]
    F --> D
    F --> E
```

The main dispatch macros are:
- `DISPATCH_MATRIX_ON_FLAG`: Standard dispatch to current data location
- `DISPATCH_MATRIX_ON_FLAG_USECPU_4BOTH`: Prefers CPU if data exists in both locations
- `DISPATCH_MATRIX_ON_FLAG_USEBOTH_4BOTH`: Executes on both CPU and GPU if data exists in both

Sources: [Source/Math/Matrix.cpp:36-146]()

### Data Transfer

When an operation requires data to be on a specific device, the Matrix class handles the transfer automatically:

```cpp
// Transfer data to a specific device if it's not already there
void TransferToDeviceIfNotThere(int deviceId, bool isBeingMoved = false, 
                              bool emptyTransfer = false, bool updatePreferredDevice = true)
```

This process involves:
1. Checking current data location
2. Allocating memory on the target device if needed
3. Copying data from the source device to the target device
4. Updating the current data location

The actual transfer is handled through CUDA functions:
- `cudaMemcpy` for direct transfers
- `cudaMemcpyPeer` for GPU-to-GPU transfer (when possible)

Sources: [Source/Math/Matrix.h:173-175](), [Source/Math/GPUMatrix.cu:380-435]()

## GPU Execution Implementation

### CUDA Integration

The GPU matrix implementation relies on CUDA for execution on NVIDIA GPUs:

```mermaid
flowchart TD
    subgraph "CUDA Integration"
        A["GPUMatrix Methods"] --> B["CUDA API Calls"]
        B --> C["cuBLAS<br>(Linear Algebra)"]
        B --> D["cudaMemcpy<br>(Memory Transfer)"]
        B --> E["Custom CUDA Kernels<br>(Element-wise Operations)"]
        
        F["CUDA Stream Management"] --> G["SetStream()"]
        F --> H["GetStream()"]
        
        I["GPU Memory Management"] --> J["cudaMalloc"]
        I --> K["cudaFree"]
        I --> L["TracingGPUMemoryAllocator"]
    end
```

Key CUDA components used in CNTK:

1. **CUDA Stream Management**:
   - `SetStream()`: Sets the CUDA stream for GPU operations
   - `GetStream()`: Gets the current CUDA stream
   - Thread-local storage for streams

2. **Memory Management**:
   - `TracingGPUMemoryAllocator`: Handles allocation with optional tracing
   - `cudaMalloc`/`cudaFree`: Underlying CUDA memory functions
   - Memory transfer using `cudaMemcpy` and variants

3. **Kernel Execution**:
   - Custom CUDA kernels for element-wise operations
   - Kernel configuration using the `GridDim` helper class
   - SyncGuard for synchronization around CUDA calls

Sources: [Source/Math/GPUMatrix.cu:56-65](), [Source/Math/GPUMatrix.cu:167-220](), [Source/Math/GPUMatrixCUDAKernels.cuh:82-177]()

### GPU Device Preparation

Before executing operations on a GPU, the device context must be set up:

```mermaid
flowchart TD
    A["PrepareDevice(deviceId)"] --> B{"Is device already current?"}
    B -->|Yes| C["Return (no action needed)"]
    B -->|No| D["cudaSetDevice(deviceId)"]
    D --> E["Update current device"]
```

The `PrepareDevice` function ensures the correct CUDA context is active:
```cpp
void PrepareDevice(DEVICEID_TYPE deviceId)
{
    THREAD_LOCAL static DEVICEID_TYPE currentDevice = DEVICEID_NOTYETDETERMINED;
    if (deviceId == currentDevice)
        return;
    CUDA_CALL(cudaSetDevice(deviceId));
    currentDevice = deviceId;
}
```

This function is called before any GPU operation to ensure the correct device is selected.

Sources: [Source/Math/GPUMatrix.cu:252-260](), [Source/Math/GPUMatrix.cu:323-331]()

## Special Cases

### CPUONLY Mode

CNTK provides a CPUONLY build option for environments without GPU support:

- Defined by the `CPUONLY` preprocessor macro
- Implements stub implementations for GPU-related functions in `NoGPU.cpp`
- Automatically selects CPU for all operations
- Eliminates CUDA dependencies

When `CPUONLY` is defined, `GetBestDevice` always returns the CPU device:

```cpp
static inline DEVICEID_TYPE GetBestDevice(const vector<int>& excluded)
{
    if (std::find(excluded.begin(), excluded.end(), CPUDEVICE) != excluded.end())
        RuntimeError("Device selection: No eligible device found.");
    return CPUDEVICE;
}
```

Sources: [Source/Math/NoGPU.cpp:9-26](), [Source/Common/Include/BestGpu.h:59-85]()

### Matrix Views and Slices

When creating views (slices) of a matrix, special care is taken to maintain data consistency:

- Views share the underlying storage with the original matrix
- When a view is modified, the data location is updated accordingly
- The `m_sliceViewOffset` member stores the offset into the underlying buffer

For example, column slices are created with:

```cpp
template <class ElemType>
GPUMatrix<ElemType> GPUMatrix<ElemType>::ColumnSlice(size_t startColumn, size_t numCols) const
{
    GPUMatrix<ElemType> slice(GetComputeDeviceId());
    slice.ShallowCopyFrom(*this);
    slice.m_numCols = numCols;
    slice.m_sliceViewOffset = m_sliceViewOffset + startColumn * GetNumRows();
    return slice;
}
```

Sources: [Source/Math/GPUMatrix.cu:622-634](), [Source/Math/Matrix.cpp:218-284]()

## Performance Considerations

### Device Detection and Selection

The device selection process includes these performance-related steps:

1. **GPU Compatibility Check**: Verifies compute capability ≥ 3.0
2. **Resource Considerations**:
   - Memory availability
   - Processor utilization
   - Compute capabilities
3. **Exclusive Locking**: Optional locking to prevent other processes from using the GPU

Sources: [Source/Common/BestGpu.cpp:126-164](), [Source/CNTK/CNTK.cpp:496-514]()

### Thread Configuration

For CPU execution, the number of threads can be controlled:

```cpp
int numCPUThreads = config(L"numCPUThreads", "0");
numCPUThreads = CPUMatrix<ElemType>::SetNumThreads(numCPUThreads);
if (numCPUThreads > 0)
{
    LOGPRINTF(stderr, "Using %d CPU threads.\n", numCPUThreads);
}
```

For GPU execution, kernel launches are optimized using the `GridDim` helper class, which configures:
- Blocks per grid
- Threads per block
- Warps per processor

Sources: [Source/CNTK/CNTK.cpp:269-276](), [Source/Math/GPUMatrixCUDAKernels.cuh:107-135]()

### Data Transfer Overhead

Data transfer between CPU and GPU can be a significant performance bottleneck. The Matrix class tries to minimize transfers by:

1. Keeping track of current data location
2. Only transferring when necessary
3. Supporting a `BOTH` state where data exists on both devices
4. Allowing operations to execute where the data already resides when possible

Sources: [Source/Math/Matrix.cpp:218-284](), [Source/Math/GPUMatrix.cu:380-435]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples/1stSteps/LogisticRegression_FunctionalAPI.py](Examples/1stSteps/LogisticRegression_FunctionalAPI.py)
- [Examples/1stSteps/LogisticRegression_GraphAPI.py](Examples/1stSteps/LogisticRegression_GraphAPI.py)
- [Examples/1stSteps/MNIST_Complex_Training.py](Examples/1stSteps/MNIST_Complex_Training.py)
- [Source/CNTKv2LibraryDll/MinibatchSource.cpp](Source/CNTKv2LibraryDll/MinibatchSource.cpp)
- [Source/CNTKv2LibraryDll/MinibatchSource.h](Source/CNTKv2LibraryDll/MinibatchSource.h)
- [Source/CNTKv2LibraryDll/Trainer.cpp](Source/CNTKv2LibraryDll/Trainer.cpp)
- [Source/CNTKv2LibraryDll/TrainingSession.cpp](Source/CNTKv2LibraryDll/TrainingSession.cpp)
- [Source/Readers/ReaderLib/BlockRandomizer.cpp](Source/Readers/ReaderLib/BlockRandomizer.cpp)
- [Source/Readers/ReaderLib/BlockRandomizer.h](Source/Readers/ReaderLib/BlockRandomizer.h)
- [Source/Readers/ReaderLib/Bundler.cpp](Source/Readers/ReaderLib/Bundler.cpp)
- [Source/Readers/ReaderLib/Bundler.h](Source/Readers/ReaderLib/Bundler.h)
- [Source/Readers/ReaderLib/ChunkRandomizer.cpp](Source/Readers/ReaderLib/ChunkRandomizer.cpp)
- [Source/Readers/ReaderLib/ChunkRandomizer.h](Source/Readers/ReaderLib/ChunkRandomizer.h)
- [Source/Readers/ReaderLib/DataDeserializer.h](Source/Readers/ReaderLib/DataDeserializer.h)
- [Source/Readers/ReaderLib/NoRandomizer.cpp](Source/Readers/ReaderLib/NoRandomizer.cpp)
- [Source/Readers/ReaderLib/NoRandomizer.h](Source/Readers/ReaderLib/NoRandomizer.h)
- [Source/Readers/ReaderLib/SequenceRandomizer.cpp](Source/Readers/ReaderLib/SequenceRandomizer.cpp)
- [Source/Readers/ReaderLib/SequenceRandomizer.h](Source/Readers/ReaderLib/SequenceRandomizer.h)
- [Tests/EndToEndTests/CNTKv2Python/Examples/1st_tests.py](Tests/EndToEndTests/CNTKv2Python/Examples/1st_tests.py)
- [Tests/UnitTests/ReaderTests/ReaderLibTests.cpp](Tests/UnitTests/ReaderTests/ReaderLibTests.cpp)
- [bindings/python/cntk/SwigDeserializer.h](bindings/python/cntk/SwigDeserializer.h)
- [bindings/python/cntk/cntk_py.i](bindings/python/cntk/cntk_py.i)
- [bindings/python/cntk/io/__init__.py](bindings/python/cntk/io/__init__.py)
- [bindings/python/cntk/io/tests/io_tests.py](bindings/python/cntk/io/tests/io_tests.py)
- [bindings/python/cntk/train/tests/training_session_test.py](bindings/python/cntk/train/tests/training_session_test.py)
- [bindings/python/cntk/train/trainer.py](bindings/python/cntk/train/trainer.py)
- [bindings/python/cntk/train/training_session.py](bindings/python/cntk/train/training_session.py)

</details>



This document explains how CNTK handles data processing and feeding, covering the journey from raw data files to minibatches that are consumed by training algorithms. This includes data reading, deserializing, chunking, randomization, and batching operations. For information on training algorithms themselves, see [Training System](#4).

## Overview

CNTK's data processing system provides efficient ways to read data from various sources, transform it, and feed it to neural network models during training and evaluation. The system is designed to handle large datasets that may not fit in memory by processing data in chunks, supporting various file formats, and providing efficient randomization strategies.

```mermaid
flowchart TD
    subgraph "Data Sources"
        Files["Raw Data Files\n(CTF, HTK, Images, etc.)"]
    end
    
    subgraph "Data Processing Pipeline"
        Deserializers["Deserializers\n(CTFDeserializer, ImageDeserializer, etc.)"]
        Bundler["Bundler\n(Combines Multiple Deserializers)"]
        Randomizers["Randomizers\n(BlockRandomizer, NoRandomizer, etc.)"]
        PackingLayer["Packing Layer\n(SequencePacker, FramePacker)"]
    end
    
    subgraph "Training Interface"
        MBS["MinibatchSource"]
        Trainer["Trainer"]
    end
    
    Files --> Deserializers
    Deserializers --> Bundler
    Bundler --> Randomizers
    Randomizers --> PackingLayer
    PackingLayer --> MBS
    MBS --> Trainer
```

Sources: [bindings/python/cntk/io/__init__.py:1-380](). [Source/CNTKv2LibraryDll/MinibatchSource.cpp:1-130]().

## Core Components

### MinibatchSource

The `MinibatchSource` is the main entry point for data ingestion in CNTK. It takes one or more deserializers and provides methods to retrieve batches of data.

```mermaid
classDiagram
    class MinibatchSource {
        -deserializers
        -randomize
        -max_samples
        -max_sweeps
        +next_minibatch(minibatch_size_in_samples)
        +stream_infos()
        +streams
        +stream_info(name)
        +get_checkpoint_state()
        +restore_from_checkpoint(checkpoint)
    }
    
    class CompositeMinibatchSource {
        -m_shim
        -m_streamInfos
        -m_epochEndReached
        +GetNextMinibatch()
        +StreamInfos()
        +StreamInfo()
        +GetCheckpointState()
        +RestoreFromCheckpoint()
    }
    
    MinibatchSource <|-- CompositeMinibatchSource
    MinibatchSource <|-- UserMinibatchSource
    MinibatchSource <|-- MinibatchSourceFromData
```

Sources: [bindings/python/cntk/io/__init__.py:111-382](). [Source/CNTKv2LibraryDll/MinibatchSource.cpp:28-95]().

Key methods of `MinibatchSource`:

- `next_minibatch(minibatch_size_in_samples)`: Returns a dictionary mapping stream information to `MinibatchData` objects.
- `stream_infos()`: Returns information about all available streams.
- `stream_info(name)`: Returns information about a specific stream.
- `get_checkpoint_state()`: Gets the current position for checkpointing.
- `restore_from_checkpoint(checkpoint)`: Restores the minibatch source to a previous position.

### Deserializers

Deserializers read data from specific formats and convert it into a common internal representation. CNTK provides several built-in deserializers:

```mermaid
classDiagram
    class DataDeserializer {
        +StreamInfos()
        +GetChunk(chunkId)
        +ChunkInfos()
        +SequenceInfosForChunk(chunkId)
    }
    
    class CTFDeserializer {
        -m_filepath
        -m_streamInfos
    }
    
    class ImageDeserializer {
        -m_mapFile
        -m_transforms
    }
    
    class HTKFeatureDeserializer {
        -m_featureFilePaths
        -m_augmentationConfig
    }
    
    class Base64ImageDeserializer {
        -m_mapFile
        -m_transforms
    }
    
    DataDeserializer <|-- CTFDeserializer
    DataDeserializer <|-- ImageDeserializer
    DataDeserializer <|-- HTKFeatureDeserializer
    DataDeserializer <|-- Base64ImageDeserializer
```

Sources: [Source/CNTKv2LibraryDll/MinibatchSource.cpp:416-430](). [Source/Readers/ReaderLib/DataDeserializer.h:1-40]().

Common deserializers:

- **CTFDeserializer**: Reads CNTK Text Format files, a space-delimited format.
- **ImageDeserializer**: Reads images from a mapping file that contains image paths and labels.
- **HTKFeatureDeserializer**: Reads HTK feature files (common in speech processing).
- **Base64ImageDeserializer**: Reads Base64-encoded images from a text file.

### Bundler

The `Bundler` combines multiple deserializers to provide a unified view of data from different sources. It handles synchronization between deserializers and ensures all streams provide data for the same sequence.

```mermaid
flowchart TD
    subgraph "Bundler"
        direction TB
        Bundler["Bundler Class"] --- PrimaryDeserializer["Primary Deserializer\n(Defines chunks)"]
        Bundler --- SecondaryDeserializers["Secondary Deserializers"]
        Bundler --- BundlerChunk["BundlingChunk\n(Combines data from multiple deserializers)"]
    end
    
    PrimaryDeserializer --> |"chunk descriptions"| Bundler
    SecondaryDeserializers --> |"aligned data"| BundlerChunk
    Bundler --> |"returns"| UnifiedChunks["Unified Chunks\n(Common sequence keys)"]
```

Sources: [Source/Readers/ReaderLib/Bundler.cpp:15-69](). [Source/Readers/ReaderLib/Bundler.h:15-67]().

The Bundler:
1. Takes a primary deserializer that defines the chunking structure
2. Synchronizes data across all deserializers using common sequence keys
3. Ensures that all deserializers return data for the same sequence
4. Optionally cleanses data by removing sequences that are invalid in any deserializer

### Randomizers

Randomizers shuffle data to improve training by preventing the model from memorizing the order of samples.

```mermaid
classDiagram
    class SequenceEnumerator {
        +StartEpoch(config)
        +GetNextSequences(globalCount, localCount)
        +GetStreamDescriptions()
        +GetState()
        +SetState(state)
    }
    
    class BlockRandomizer {
        -m_deserializer
        -m_chunkRandomizer
        -m_sequenceRandomizer
        -m_chunks
        +GetNextSequences()
        +StartEpoch()
    }
    
    class NoRandomizer {
        -m_deserializer
        -m_chunks
        -m_sequenceWindow
        +GetNextSequences()
        +StartEpoch()
    }
    
    class ChunkRandomizer {
        -m_originalChunks
        -m_randomizedChunks
        +Randomize(seed)
        +GetRandomizedChunks()
    }
    
    class SequenceRandomizer {
        -m_randomizedChunks
        -m_sequenceWindow
        -m_rng
        +GetNextSequenceDescriptions()
        +Reset(seed)
    }
    
    SequenceEnumerator <|-- BlockRandomizer
    SequenceEnumerator <|-- NoRandomizer
    BlockRandomizer --> ChunkRandomizer
    BlockRandomizer --> SequenceRandomizer
```

Sources: [Source/Readers/ReaderLib/BlockRandomizer.h:36-109](). [Source/Readers/ReaderLib/NoRandomizer.h:19-105](). [Source/Readers/ReaderLib/SequenceRandomizer.h:32-52]().

Types of randomizers:

- **BlockRandomizer**: Randomizes data in blocks, maintaining a window of randomization to balance memory usage and randomness.
- **NoRandomizer**: Provides data sequentially without randomization, useful when data is pre-randomized.
- **ChunkRandomizer**: Randomizes chunks of data, which are then handled by the SequenceRandomizer.
- **SequenceRandomizer**: Randomizes sequences within chunks, used by BlockRandomizer.

## Data Flow and Organization

### Chunk and Sequence Structure

CNTK organizes data into a hierarchical structure of chunks and sequences:

```mermaid
flowchart TD
    subgraph "Data Organization"
        direction TB
        RawData["Raw Data Files"]
        Chunks["Chunks\n(Logical groupings of sequences)"]
        Sequences["Sequences\n(Logical units of data)"]
        Samples["Samples\n(Individual data points)"]
        
        RawData --> Chunks
        Chunks --> Sequences
        Sequences --> Samples
    end
    
    subgraph "Memory Management"
        LoadedChunks["Currently Loaded Chunks"]
        WindowedChunks["Randomization Window"]
        PrefetchedChunk["Prefetched Chunk"]
    end
    
    Chunks --> LoadedChunks
    LoadedChunks --> WindowedChunks
    WindowedChunks --> PrefetchedChunk
```

Sources: [Source/Readers/ReaderLib/BlockRandomizer.cpp:145-239](). [Source/Readers/ReaderLib/Bundler.cpp:50-166]().

Data organization:
- **Chunks**: Logical groupings of sequences, used for efficient disk I/O
- **Sequences**: Logical units of data (e.g., an utterance in speech, an image)
- **Samples**: Individual data points within a sequence

### Minibatch Construction

The process of constructing a minibatch involves several steps:

```mermaid
sequenceDiagram
    participant Client as Training Algorithm
    participant MBS as MinibatchSource
    participant Rand as Randomizer
    participant Des as Deserializer
    
    Client->>MBS: next_minibatch(size)
    MBS->>Rand: GetNextSequences(size)
    Rand->>Rand: PrepareNewSweepIfNeeded()
    Rand->>Rand: GetNextSequenceDescriptions()
    Rand->>Des: GetChunk(chunkId)
    Des-->>Rand: Chunk data
    Rand->>Rand: LoadDataChunks()
    Rand-->>MBS: Sequences
    MBS-->>Client: MinibatchData
```

Sources: [Source/Readers/ReaderLib/BlockRandomizer.cpp:123-159](). [Source/CNTKv2LibraryDll/MinibatchSource.cpp:169-310]().

Key steps:
1. The training algorithm requests a minibatch of a specific size
2. The MinibatchSource forwards the request to its randomizer
3. The randomizer checks if a new sweep (iteration through all data) is needed
4. The randomizer collects sequence descriptions, loads necessary chunks
5. The deserializer provides the actual data for the sequences
6. The MinibatchSource packages the data as MinibatchData and returns it

## API Usage

### Creating a MinibatchSource in Python

```python
# Create a minibatch source for CTF data
minibatch_source = MinibatchSource(
    CTFDeserializer('data.txt', StreamDefs(
        features=StreamDef(field='features', shape=input_dim),
        labels=StreamDef(field='labels', shape=num_classes)
    )),
    randomize=True,
    max_sweeps=INFINITELY_REPEAT
)

# For image data
transforms = [
    xforms.scale(width=image_width, height=image_height, channels=3),
    xforms.mean(mean_file)
]
image_source = MinibatchSource(
    ImageDeserializer(map_file, StreamDefs(
        features=StreamDef(field='image', transforms=transforms),
        labels=StreamDef(field='label', shape=num_classes)
    ))
)
```

Sources: [bindings/python/cntk/io/__init__.py:113-185](). [bindings/python/cntk/io/tests/io_tests.py:93-120]().

### Retrieving Minibatches

```python
# Create input maps
input_map = {
    input_var: minibatch_source.streams.features,
    label_var: minibatch_source.streams.labels
}

# Training loop
for i in range(num_iterations):
    # Get minibatch
    mb = minibatch_source.next_minibatch(minibatch_size, input_map)
    
    # Skip if no data is returned (end of dataset)
    if not mb:
        break
        
    # Train on the minibatch
    trainer.train_minibatch(mb)
```

Sources: [bindings/python/cntk/io/__init__.py:284-344](). [Examples/1stSteps/MNIST_Complex_Training.py:15-50]().

### Working with Checkpoint State

```python
# Save the state of the minibatch source for later resumption
state = minibatch_source.get_checkpoint_state()

# Later, restore from the saved state
minibatch_source.restore_from_checkpoint(state)
```

Sources: [bindings/python/cntk/io/__init__.py:346-379](). [Source/CNTKv2LibraryDll/MinibatchSource.cpp:312-334]().

## Advanced Features

### Distributed Training Support

The data processing system supports distributed training by allowing each worker to process a subset of the data:

```mermaid
flowchart TD
    subgraph "Distributed Training"
        DataSet["Complete Dataset"]
        Worker1["Worker 1"]
        Worker2["Worker 2"]
        Worker3["Worker 3"]
        
        DataSet --> |"Decimation"| Worker1
        DataSet --> |"Decimation"| Worker2
        DataSet --> |"Decimation"| Worker3
    end
```

Sources: [Source/Readers/ReaderLib/BlockRandomizer.cpp:285-337](). [Source/CNTKv2LibraryDll/Trainer.cpp:211-237]().

The `BlockRandomizer` and `NoRandomizer` support data decimation, where each worker processes only a subset of the data based on its rank. This is achieved by filtering sequences based on their ID modulo the number of workers.

### Prefetching and Multithreading

For performance optimization, CNTK's data processing system includes:

1. **Prefetching**: The `BlockRandomizer` prefetches the next chunk of data while processing the current one.
2. **Multithreaded Processing**: Optionally processing sequences in parallel using multiple threads.

```python
# Enable multithreaded deserializer
minibatch_source = MinibatchSource(
    deserializers,
    multithreaded_deserializer=True
)
```

Sources: [Source/Readers/ReaderLib/BlockRandomizer.cpp:432-469](). [Source/Readers/ReaderLib/NoRandomizer.cpp:234-246]().

### Custom Deserializers

You can implement custom deserializers by subclassing `UserDeserializer` or `UserMinibatchSource`:

```python
class MyDataSource(UserMinibatchSource):
    def __init__(self):
        super(MyDataSource, self).__init__()
        
    def stream_infos(self):
        return [StreamInformation("features", 0, "dense", np.float32, [input_dim])]
        
    def next_minibatch(self, num_samples, worker_rank=0, num_workers=1, device=None):
        # Implementation to provide data
        pass
```

Sources: [bindings/python/cntk/io/__init__.py:417-524](). [bindings/python/cntk/io/tests/io_tests.py:710-730]().

## Performance Considerations

1. **Chunk Size**: Larger chunks reduce I/O overhead but increase memory usage.
2. **Randomization Window**: Larger randomization windows provide better randomization but increase memory usage.
3. **Prefetching**: Enables overlap of I/O and computation, but increases memory usage.
4. **Multithreaded Processing**: Improves performance but adds thread synchronization overhead.
5. **Data Format**: Binary formats (like CBF) can be faster to read than text formats (like CTF).

Sources: [Source/Readers/ReaderLib/BlockRandomizer.cpp:38-54](). [Source/CNTKv2LibraryDll/MinibatchSource.cpp:120-170]().

## Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Out of memory | Too large chunk size or randomization window | Reduce chunk size or randomization window |
| Poor randomization | Randomization window too small | Increase randomization window |
| Slow data loading | Inefficient format or disk I/O | Use binary formats, enable prefetching, or use SSD storage |
| Data skew in distributed training | Uneven data distribution | Ensure proper data shuffling before training |
| Missing data | Incompatible sequence keys in bundled deserializers | Check data consistency or disable data cleansing |

Sources: [Source/Readers/ReaderLib/Bundler.cpp:155-165](). [Source/Readers/ReaderLib/BlockRandomizer.cpp:81-96]().

## Conclusion

CNTK's data processing system provides a flexible and efficient way to feed data to training algorithms. By understanding the key components and their interactions, you can optimize your data processing pipeline for your specific needs.

For more information on training models with this data pipeline, see the [Training System](#4) documentation.

---

# Page: Data Readers and Deserializers

# Data Readers and Deserializers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/Readers/ReaderLib/BlockRandomizer.cpp](Source/Readers/ReaderLib/BlockRandomizer.cpp)
- [Source/Readers/ReaderLib/BlockRandomizer.h](Source/Readers/ReaderLib/BlockRandomizer.h)
- [Source/Readers/ReaderLib/Bundler.cpp](Source/Readers/ReaderLib/Bundler.cpp)
- [Source/Readers/ReaderLib/Bundler.h](Source/Readers/ReaderLib/Bundler.h)
- [Source/Readers/ReaderLib/ChunkRandomizer.cpp](Source/Readers/ReaderLib/ChunkRandomizer.cpp)
- [Source/Readers/ReaderLib/ChunkRandomizer.h](Source/Readers/ReaderLib/ChunkRandomizer.h)
- [Source/Readers/ReaderLib/DataDeserializer.h](Source/Readers/ReaderLib/DataDeserializer.h)
- [Source/Readers/ReaderLib/NoRandomizer.cpp](Source/Readers/ReaderLib/NoRandomizer.cpp)
- [Source/Readers/ReaderLib/NoRandomizer.h](Source/Readers/ReaderLib/NoRandomizer.h)
- [Source/Readers/ReaderLib/SequenceRandomizer.cpp](Source/Readers/ReaderLib/SequenceRandomizer.cpp)
- [Source/Readers/ReaderLib/SequenceRandomizer.h](Source/Readers/ReaderLib/SequenceRandomizer.h)
- [Tests/UnitTests/ReaderTests/ReaderLibTests.cpp](Tests/UnitTests/ReaderTests/ReaderLibTests.cpp)

</details>



## Purpose and Scope

This page documents the data reading pipeline in CNTK, focusing on how data is loaded, deserialized, and provided to the training system. The data readers and deserializers form the foundation of the data input system, providing efficient mechanisms for reading data from various formats and feeding it to neural network models.

For information about MinibatchSource and how data is organized into minibatches, see [Minibatch Sources](#6.2).

## Architecture Overview

The data reading pipeline in CNTK consists of several components that work together to efficiently load, deserialize, and randomize data for model training.

### Data Reading Pipeline Overview

```mermaid
graph TD
    subgraph "Data Reading Pipeline"
        RawData["Raw Data"] --> Deserializers["Deserializers<br>(CTF, HTK, Image, etc.)"]
        Deserializers --> Randomizers["Randomizers<br>(Block, No, Chunk, Sequence)"]
        Randomizers --> DataBatching["Data Batching"]
        
        Deserializers --> Bundler["Bundler<br>(Multiple Streams)"]
        Bundler --> Randomizers
        
        DataBatching --> MinibatchSource["MinibatchSource"]
        MinibatchSource --> Training["Training System"]
    end
```

Sources: [Source/Readers/ReaderLib/DataDeserializer.h:1-43]()

## Key Components

### Data Deserializers

Data deserializers are responsible for reading data from specific file formats and converting it into a form usable by CNTK. They implement the `DataDeserializer` interface, which defines methods for accessing chunks and sequences of data.

```mermaid
classDiagram
    class DataDeserializer {
        +StreamInfos() vector~StreamInformation~
        +ChunkInfos() vector~ChunkInfo~
        +GetChunk(ChunkIdType) ChunkPtr
        +GetSequenceInfo(SequenceInfo, SequenceInfo&) bool
        +SequenceInfosForChunk(ChunkIdType, vector~SequenceInfo~&)
    }
    
    class Chunk {
        +GetSequence(size_t, vector~SequenceDataPtr~&)
        +SequenceInfos(vector~SequenceInfo~&)
    }
    
    class StreamInformation {
        +m_name: wstring
        +m_id: size_t
        +m_storageFormat: StorageFormat
        +m_elementType: DataType
        +m_sampleLayout: NDShape
    }
    
    class ChunkInfo {
        +m_id: ChunkIdType
        +m_numberOfSamples: size_t
        +m_numberOfSequences: size_t
    }
    
    DataDeserializer --> Chunk: "creates"
    DataDeserializer ..> StreamInformation: "provides"
    DataDeserializer ..> ChunkInfo: "provides"
```

Sources: [Source/Readers/ReaderLib/DataDeserializer.h:15-43](), [Tests/UnitTests/ReaderTests/ReaderLibTests.cpp:88-184]()

The `DataDeserializer` interface enables:
- Retrieving information about available data streams
- Accessing data divided into chunks for efficient memory management
- Mapping between sequence identifiers and their physical location
- Loading sequence data when requested

The `MockDeserializer` in the test code provides a good example implementation that demonstrates the expected behavior of a deserializer.

### Randomizers

Randomizers determine the order in which sequences are provided to the training system. CNTK includes several randomizer implementations with different behaviors:

#### BlockRandomizer

The `BlockRandomizer` randomizes sequences across a window of chunks to improve training while managing memory efficiently.

```mermaid
graph TD
    subgraph "BlockRandomizer Components"
        Deserializer["DataDeserializer"] --> ChunkRand["ChunkRandomizer"]
        ChunkRand --> SeqRand["SequenceRandomizer"]
        
        ChunkRand["ChunkRandomizer"] --> RandomizedChunks["Randomized Chunks"]
        SeqRand["SequenceRandomizer"] --> RandomizedSequences["Randomized Sequences"]
        
        RandomizedSequences --> GetNextSequences["GetNextSequences()"]
        GetNextSequences --> LoadDataChunks["LoadDataChunks()"]
        LoadDataChunks --> LoadSequenceData["LoadSequenceData()"]
        LoadSequenceData --> Prefetch["Prefetch()"]
    end
    
    BlockRandomizer["BlockRandomizer"] --> TrainingSystem["Training System"]
```

Sources: [Source/Readers/ReaderLib/BlockRandomizer.h:19-172](), [Source/Readers/ReaderLib/BlockRandomizer.cpp:18-54]()

The `BlockRandomizer` orchestrates the randomization process:
1. Uses `ChunkRandomizer` to randomize chunks
2. Uses `SequenceRandomizer` to randomize sequences within chunks
3. Manages loading chunks as needed and supports prefetching for performance
4. Handles epoch boundaries and worker partitioning for distributed training

From the `BlockRandomizer` constructor ([Source/Readers/ReaderLib/BlockRandomizer.cpp:19-54]()), we can see its key dependencies and parameters:
- A deserializer that provides the data
- Randomization range that determines how far sequences can move
- Options for prefetching and multithreaded sequence retrieval

#### NoRandomizer

The `NoRandomizer` delivers sequences in their original order without randomization.

```mermaid
graph LR
    Deserializer["DataDeserializer"] --> NoRandomizer["NoRandomizer"]
    NoRandomizer --> SequentialSequences["Sequences in<br>Original Order"]
```

Sources: [Source/Readers/ReaderLib/NoRandomizer.h:19-105](), [Source/Readers/ReaderLib/NoRandomizer.cpp:15-46]()

The `NoRandomizer` is useful when:
- Data has already been pre-randomized
- Deterministic/reproducible sequence order is required
- Debugging the data pipeline

#### ChunkRandomizer

The `ChunkRandomizer` is responsible for randomizing chunks and calculating randomization windows.

```mermaid
graph TD
    subgraph "ChunkRandomizer"
        Original["Original Chunks"] --> Randomize["Randomize(seed)"]
        Randomize --> RandomChunks["Randomized Chunks"]
        Randomize --> CalcWindows["Calculate Randomization Windows"]
    end
```

Sources: [Source/Readers/ReaderLib/ChunkRandomizer.h:68-107](), [Source/Readers/ReaderLib/ChunkRandomizer.cpp:13-26]()

The `ChunkRandomizer` provides two approaches for determining randomization windows:
- Sample-based: Window size based on the number of samples
- Chunk-based: Window size based on the number of chunks

#### SequenceRandomizer

The `SequenceRandomizer` randomizes sequences within a window of chunks.

```mermaid
graph TD
    subgraph "SequenceRandomizer"
        ChunkWindow["Chunk Window"] --> RandomizeSeq["Randomize Sequences"]
        RandomizeSeq --> GetNext["GetNextSequenceDescriptions()"]
        GetNext --> AdvanceWindow["Advance Window"]
        AdvanceWindow -.-> ChunkWindow
    end
```

Sources: [Source/Readers/ReaderLib/SequenceRandomizer.h:32-163](), [Source/Readers/ReaderLib/SequenceRandomizer.cpp:18-42]()

The `SequenceRandomizer` operates on a rolling window of chunks, randomizing sequences within this window to provide good randomization while keeping memory usage reasonable.

### Bundler

The `Bundler` combines data from multiple deserializers into a unified view.

```mermaid
graph TD
    Deserializer1["Primary Deserializer"] --> Bundler
    Deserializer2["Secondary Deserializer 1"] --> Bundler
    DeserializerN["Secondary Deserializer N"] --> Bundler
    
    Bundler --> CombinedData["Combined Data"]
    
    subgraph "Bundler Operations"
        CreateChunks["CreateChunkDescriptions()"]
        SequenceInfos["SequenceInfosForChunk()"]
        GetChunk["GetChunk()"]
    end
    
    Bundler --> CreateChunks
    Bundler --> SequenceInfos
    Bundler --> GetChunk
```

Sources: [Source/Readers/ReaderLib/Bundler.h:18-86](), [Source/Readers/ReaderLib/Bundler.cpp:15-25]()

The `Bundler` is important when:
- Training requires multiple data streams (e.g., features and labels from different sources)
- Data needs to be combined from different file formats
- Sequences need to be aligned across multiple sources

## Data Organization and Flow

### Data Hierarchy

CNTK organizes data in a hierarchical structure:

```mermaid
graph TD
    Dataset["Dataset"] --> Chunks["Chunks"]
    Chunks --> Sequences["Sequences"]
    Sequences --> Samples["Samples"]
```

- **Samples**: Individual data points (e.g., an image, a frame of speech)
- **Sequences**: Ordered collections of samples (e.g., a sentence, a time series)
- **Chunks**: Groups of sequences that are loaded together for efficient memory management
- **Dataset**: The complete collection of data

### Data Flow Process

```mermaid
sequenceDiagram
    participant DS as DataDeserializer
    participant BR as BlockRandomizer
    participant CR as ChunkRandomizer
    participant SR as SequenceRandomizer
    participant TR as Training System
    
    TR->>BR: StartEpoch(config)
    BR->>CR: Randomize(seed)
    BR->>SR: Reset(seed)
    
    TR->>BR: GetNextSequences(count)
    BR->>SR: GetNextSequenceDescriptions()
    BR->>BR: LoadDataChunks()
    BR->>DS: GetChunk(chunkId)
    DS->>BR: Return ChunkPtr
    BR->>BR: LoadSequenceData()
    BR->>BR: Prefetch(nextChunkId)
    BR->>TR: Return Sequences
```

Sources: [Source/Readers/ReaderLib/BlockRandomizer.cpp:124-241](), [Source/Readers/ReaderLib/NoRandomizer.cpp:156-250]()

The data flow process works as follows:
1. The training system initiates an epoch with configuration parameters
2. The randomizer randomizes chunks and sequences
3. When data is requested:
   - Required sequence descriptions are determined
   - Needed chunks are loaded into memory
   - Unused chunks are released
   - Next chunk is prefetched (if enabled)
   - Sequences are returned to the training system

## Performance Optimizations

The data reading system includes several optimizations to improve performance:

### Chunk-Based Memory Management

```mermaid
graph TD
    subgraph "Memory Management"
        Required["Calculate Required Chunks"] --> Load["Load Required Chunks"]
        Load --> Release["Release Unneeded Chunks"]
        Release --> Prefetch["Prefetch Next Chunk"]
    end
```

Sources: [Source/Readers/ReaderLib/BlockRandomizer.cpp:345-430]()

The system only loads chunks that are needed for the current window, releasing others to minimize memory usage while maintaining good randomization.

### Prefetching

The `BlockRandomizer` can prefetch the next chunk asynchronously to reduce waiting time:

```mermaid
graph LR
    CurrentChunk["Process Current Chunk"] --> IdentifyNext["Identify Next Chunk"]
    IdentifyNext --> Prefetch["Start Async Prefetch"]
    Prefetch -.-> NextRequest["Next Chunk Request"]
    NextRequest --> UsePreloaded["Use Preloaded Chunk"]
```

Sources: [Source/Readers/ReaderLib/BlockRandomizer.cpp:452-469]()

### Multithreaded Processing

Both `BlockRandomizer` and `NoRandomizer` support multithreaded sequence retrieval:

```mermaid
graph TD
    Sequences["Sequence Buffer"] --> Parallel["Parallel Processing"]
    Parallel --> Thread1["Thread 1"]
    Parallel --> Thread2["Thread 2"]
    Parallel --> ThreadN["Thread N"]
    Thread1 --> Results["Processed Sequences"]
    Thread2 --> Results
    ThreadN --> Results
```

Sources: [Source/Readers/ReaderLib/BlockRandomizer.cpp:205-234](), [Source/Readers/ReaderLib/NoRandomizer.cpp:216-246]()

## Using Data Readers and Deserializers

Data readers and deserializers are typically configured through the CNTK configuration system or programmatically via the CNTK API.

Key configuration options include:
- Type of deserializer(s) to use
- Randomization parameters (window size, prefetching)
- Whether to use multithreaded processing
- Epoch configuration (size, worker partitioning)

## Conclusion

The data reading system in CNTK provides flexible and efficient mechanisms for feeding data to neural network models during training and evaluation. Through careful design around chunking, randomization, and performance optimizations, it enables efficient processing of large datasets while maintaining good training characteristics.

Sources: [Source/Readers/ReaderLib/BlockRandomizer.h:36-47](), [Source/Readers/ReaderLib/NoRandomizer.h:22-25](), [Source/Readers/ReaderLib/Bundler.h:20-21]()

---

# Page: Minibatch Sources

# Minibatch Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples/1stSteps/LogisticRegression_FunctionalAPI.py](Examples/1stSteps/LogisticRegression_FunctionalAPI.py)
- [Examples/1stSteps/LogisticRegression_GraphAPI.py](Examples/1stSteps/LogisticRegression_GraphAPI.py)
- [Examples/1stSteps/MNIST_Complex_Training.py](Examples/1stSteps/MNIST_Complex_Training.py)
- [Source/CNTKv2LibraryDll/MinibatchSource.cpp](Source/CNTKv2LibraryDll/MinibatchSource.cpp)
- [Source/CNTKv2LibraryDll/MinibatchSource.h](Source/CNTKv2LibraryDll/MinibatchSource.h)
- [Source/CNTKv2LibraryDll/Trainer.cpp](Source/CNTKv2LibraryDll/Trainer.cpp)
- [Source/CNTKv2LibraryDll/TrainingSession.cpp](Source/CNTKv2LibraryDll/TrainingSession.cpp)
- [Source/Readers/ReaderLib/BlockRandomizer.cpp](Source/Readers/ReaderLib/BlockRandomizer.cpp)
- [Source/Readers/ReaderLib/BlockRandomizer.h](Source/Readers/ReaderLib/BlockRandomizer.h)
- [Source/Readers/ReaderLib/Bundler.cpp](Source/Readers/ReaderLib/Bundler.cpp)
- [Source/Readers/ReaderLib/Bundler.h](Source/Readers/ReaderLib/Bundler.h)
- [Source/Readers/ReaderLib/ChunkRandomizer.cpp](Source/Readers/ReaderLib/ChunkRandomizer.cpp)
- [Source/Readers/ReaderLib/ChunkRandomizer.h](Source/Readers/ReaderLib/ChunkRandomizer.h)
- [Source/Readers/ReaderLib/DataDeserializer.h](Source/Readers/ReaderLib/DataDeserializer.h)
- [Source/Readers/ReaderLib/NoRandomizer.cpp](Source/Readers/ReaderLib/NoRandomizer.cpp)
- [Source/Readers/ReaderLib/NoRandomizer.h](Source/Readers/ReaderLib/NoRandomizer.h)
- [Source/Readers/ReaderLib/SequenceRandomizer.cpp](Source/Readers/ReaderLib/SequenceRandomizer.cpp)
- [Source/Readers/ReaderLib/SequenceRandomizer.h](Source/Readers/ReaderLib/SequenceRandomizer.h)
- [Tests/EndToEndTests/CNTKv2Python/Examples/1st_tests.py](Tests/EndToEndTests/CNTKv2Python/Examples/1st_tests.py)
- [Tests/UnitTests/ReaderTests/ReaderLibTests.cpp](Tests/UnitTests/ReaderTests/ReaderLibTests.cpp)
- [bindings/python/cntk/SwigDeserializer.h](bindings/python/cntk/SwigDeserializer.h)
- [bindings/python/cntk/cntk_py.i](bindings/python/cntk/cntk_py.i)
- [bindings/python/cntk/io/__init__.py](bindings/python/cntk/io/__init__.py)
- [bindings/python/cntk/io/tests/io_tests.py](bindings/python/cntk/io/tests/io_tests.py)
- [bindings/python/cntk/train/tests/training_session_test.py](bindings/python/cntk/train/tests/training_session_test.py)
- [bindings/python/cntk/train/trainer.py](bindings/python/cntk/train/trainer.py)
- [bindings/python/cntk/train/training_session.py](bindings/python/cntk/train/training_session.py)

</details>



This page describes the Minibatch Source system in CNTK, which is responsible for feeding data to the training algorithms. Minibatch Sources manage the reading, batching, and randomization of training data, serving as a bridge between raw data files and the training processes.

For information on distributed training that uses these minibatch sources, see the [Distributed Training](#4.4) page. For details about specific data formats supported by CNTK, see [Data Readers and Deserializers](#6.1).

## Overview

A Minibatch Source is an abstraction that ingests data from one or more sources and delivers it in minibatches for consumption by training algorithms. It handles various critical aspects like:

1. Reading data from various formats (text, images, etc.)
2. Organizing data into properly sized minibatches
3. Managing data randomization for better training
4. Supporting sweeps (complete passes over datasets)
5. Cross-worker partitioning for distributed training
6. Checkpointing for resuming training

```mermaid
flowchart TD
    subgraph "Data Sources"
        Files["Raw Data Files"]
        Memory["In-Memory Data"]
        CustomSource["Custom Data Sources"]
    end

    subgraph "Deserializers"
        CTF["CTFDeserializer"]
        Image["ImageDeserializer"]
        HTK["HTKDeserializer"]
        Custom["UserDeserializer"]
    end

    subgraph "Randomizers"
        BlockRand["BlockRandomizer"]
        NoRand["NoRandomizer"]
        ChunkRand["ChunkRandomizer"]
        SeqRand["SequenceRandomizer"]
    end

    subgraph "MinibatchSource"
        MBS["MinibatchSource"]
        CompositeMBS["CompositeMinibatchSource"]
        UserMBS["UserMinibatchSource"]
        MemoryMBS["MinibatchSourceFromData"]
    end

    subgraph "Consumers"
        Trainer["Trainer"]
        Evaluator["Evaluator"]
        TrainingSession["TrainingSession"]
    end

    Files --> CTF & Image & HTK
    Memory --> MemoryMBS
    CustomSource --> Custom
    CTF & Image & HTK & Custom --> CompositeMBS
    BlockRand & NoRand & ChunkRand & SeqRand --> CompositeMBS
    CompositeMBS --> MBS
    UserMBS --> MBS
    MemoryMBS --> MBS
    MBS --> Trainer & Evaluator & TrainingSession
```

Sources: [bindings/python/cntk/io/__init__.py:111-383](bindings/python/cntk/io/__init__.py:111-383), [Source/CNTKv2LibraryDll/MinibatchSource.cpp:114-118](Source/CNTKv2LibraryDll/MinibatchSource.cpp:114-118)

## Core Architecture

The Minibatch Source system consists of several key components that work together:

```mermaid
classDiagram
    class MinibatchSource {
        +GetNextMinibatch()
        +StreamInfo()
        +StreamInfos()
        +GetCheckpointState()
        +RestoreFromCheckpoint()
    }
    
    class CompositeMinibatchSource {
        -m_streamInfos
        -m_shim
        -m_deserializer
        -m_epochEndReached
        +GetNextMinibatch()
        +StreamInfos()
    }
    
    class UserMinibatchSource {
        +stream_infos()
        +next_minibatch()
        +get_checkpoint_state()
        +restore_from_checkpoint()
    }
    
    class MinibatchSourceFromData {
        -m_data
        -m_types
        -m_is_sequence
        -m_cursor
    }
    
    class DataDeserializer {
        +StreamInfos()
        +GetChunk()
        +ChunkInfos()
        +SequenceInfosForChunk()
    }
    
    class StreamInformation {
        +m_name
        +m_id
        +m_elementType
        +m_storageFormat
        +m_sampleLayout
    }
    
    class MinibatchData {
        +data
        +num_sequences
        +num_samples
        +end_of_sweep
        +is_sparse
    }
    
    MinibatchSource <|-- CompositeMinibatchSource
    MinibatchSource <|-- UserMinibatchSource
    UserMinibatchSource <|-- MinibatchSourceFromData
    MinibatchSource o-- StreamInformation : provides
    MinibatchSource o-- MinibatchData : returns
    CompositeMinibatchSource o-- DataDeserializer : uses
```

Sources: [bindings/python/cntk/io/__init__.py:111-145](bindings/python/cntk/io/__init__.py:111-145), [Source/CNTKv2LibraryDll/MinibatchSource.cpp:16-61](Source/CNTKv2LibraryDll/MinibatchSource.cpp:16-61), [Source/CNTKv2LibraryDll/MinibatchSource.h:16-37](Source/CNTKv2LibraryDll/MinibatchSource.h:16-37)

### MinibatchSource

`MinibatchSource` is the abstract base class that defines the interface for all minibatch sources. It has several key methods:

- `GetNextMinibatch()`: Provides the next batch of data to the caller
- `StreamInfos()`: Returns information about all data streams
- `StreamInfo()`: Returns information about a specific stream by name or variable
- `GetCheckpointState()`: Gets the current state for checkpointing
- `RestoreFromCheckpoint()`: Restores from a checkpoint

Sources: [Source/CNTKv2LibraryDll/MinibatchSource.cpp:28-40](Source/CNTKv2LibraryDll/MinibatchSource.cpp:28-40), [bindings/python/cntk/io/__init__.py:235-272](bindings/python/cntk/io/__init__.py:235-272)

### CompositeMinibatchSource

The `CompositeMinibatchSource` is a concrete implementation that combines multiple data deserializers. Most built-in data sources in CNTK use this class internally. It manages the coordination between different deserializers and handles the chunking, randomization, and distributed training aspects.

Sources: [Source/CNTKv2LibraryDll/MinibatchSource.cpp:131-334](Source/CNTKv2LibraryDll/MinibatchSource.cpp:131-334)

### UserMinibatchSource and MinibatchSourceFromData

These classes provide ways for users to implement custom minibatch sources:

- `UserMinibatchSource`: A base class for custom minibatch sources
- `MinibatchSourceFromData`: A convenience class for creating a minibatch source from in-memory data

Sources: [bindings/python/cntk/io/__init__.py:417-527](bindings/python/cntk/io/__init__.py:417-527), [bindings/python/cntk/io/__init__.py:527-621](bindings/python/cntk/io/__init__.py:527-621)

## Data Flow and Processing

The minibatch source system processes data through several stages:

```mermaid
flowchart LR
    subgraph "Input"
        RawData["Raw Data"]
    end
    
    subgraph "Processing"
        Deserializer["Deserializer\nParse raw data"]
        Bundler["Bundler\nCombine multiple deserializers"]
        Randomizer["Randomizer\nShuffle data"]
        Chunking["Chunk Management\nHandle data in chunks"]
    end
    
    subgraph "Output"
        MinibatchData["MinibatchData\nData ready for training"]
    end
    
    RawData --> Deserializer
    Deserializer --> Bundler
    Bundler --> Randomizer
    Randomizer --> Chunking
    Chunking --> MinibatchData
```

Sources: [Source/Readers/ReaderLib/Bundler.cpp:15-122](Source/Readers/ReaderLib/Bundler.cpp:15-122), [Source/Readers/ReaderLib/BlockRandomizer.cpp:19-63](Source/Readers/ReaderLib/BlockRandomizer.cpp:19-63)

### Data Chunking

CNTK processes data in "chunks" for efficiency. Chunks are logical groupings of data that can be loaded and processed together:

1. The deserializer divides data into chunks
2. Chunks are randomized (if randomization is enabled)
3. Sequences within chunks are randomized
4. Chunks are loaded into memory as needed

This approach allows efficient processing of large datasets that wouldn't fit entirely in memory.

Sources: [Source/Readers/ReaderLib/BlockRandomizer.cpp:160-240](Source/Readers/ReaderLib/BlockRandomizer.cpp:160-240), [Source/Readers/ReaderLib/ChunkRandomizer.cpp:13-23](Source/Readers/ReaderLib/ChunkRandomizer.cpp:13-23)

### Randomization

CNTK supports several randomization strategies:

1. **Block Randomization**: Randomizes blocks of data while maintaining some locality
2. **No Randomization**: No randomization for pre-randomized data
3. **Chunk Randomization**: Randomizes at the chunk level
4. **Sequence Randomization**: Randomizes sequences within chunks

This multi-level randomization improves training while maintaining efficiency.

Sources: [Source/Readers/ReaderLib/BlockRandomizer.cpp:186-301](Source/Readers/ReaderLib/BlockRandomizer.cpp:186-301), [Source/Readers/ReaderLib/NoRandomizer.cpp:15-46](Source/Readers/ReaderLib/NoRandomizer.cpp:15-46)

## Using Minibatch Sources

### Creating a Minibatch Source

Here's how to create a minibatch source in Python:

```python
# Create a minibatch source from a CTF file
minibatch_source = MinibatchSource(
    CTFDeserializer(data_file, StreamDefs(
        features=StreamDef(field='features', shape=input_dim, is_sparse=False),
        labels=StreamDef(field='labels', shape=num_output_classes, is_sparse=False)
    )),
    randomize=True,
    max_sweeps=INFINITELY_REPEAT
)
```

Configuration options include:

| Parameter | Description |
|-----------|-------------|
| `deserializers` | Single deserializer or list of deserializers |
| `max_samples` | Maximum number of samples to read |
| `max_sweeps` | Maximum number of sweeps through the data |
| `randomization_window_in_chunks` | Size of randomization window in chunks |
| `randomization_window_in_samples` | Size of randomization window in samples |
| `randomize` | Whether to randomize the data |
| `trace_level` | Verbosity level for logging |
| `multithreaded_deserializer` | Whether to use multithreading for deserialization |

Sources: [bindings/python/cntk/io/__init__.py:113-154](bindings/python/cntk/io/__init__.py:113-154)

### Getting Data from a Minibatch Source

Data is retrieved from a minibatch source using the `next_minibatch` method:

```python
# Get next minibatch of data
minibatch_size = 64
minibatch_data = minibatch_source.next_minibatch(
    minibatch_size, 
    input_map={
        input_var: minibatch_source.streams.features,
        label_var: minibatch_source.streams.labels
    }
)
```

The `next_minibatch` method returns a dictionary mapping input variables to `MinibatchData` objects, which contain:

- `data`: The actual data as a Value object
- `num_sequences`: Number of sequences in the minibatch
- `num_samples`: Number of samples in the minibatch
- `end_of_sweep`: Flag indicating if this is the last minibatch in a sweep
- `mask`: Mask for variable-length sequences

Sources: [bindings/python/cntk/io/__init__.py:284-344](bindings/python/cntk/io/__init__.py:284-344), [bindings/python/cntk/io/__init__.py:32-109](bindings/python/cntk/io/__init__.py:32-109)

### Checkpointing and State Management

Minibatch sources support saving and restoring state for checkpointing:

```python
# Get current state
state = minibatch_source.current_position

# Later, restore from saved state
minibatch_source.current_position = state
```

This is useful for resuming training from a specific point.

Sources: [bindings/python/cntk/io/__init__.py:346-379](bindings/python/cntk/io/__init__.py:346-379)

## Integration with the Training System

Minibatch sources integrate closely with the training system:

```mermaid
sequenceDiagram
    participant Trainer
    participant MinibatchSource
    participant DataDeserializer
    participant Randomizer
    
    Trainer->>MinibatchSource: GetNextMinibatch(size)
    MinibatchSource->>DataDeserializer: Request data
    DataDeserializer->>MinibatchSource: Return raw data
    MinibatchSource->>Randomizer: Randomize data
    Randomizer->>MinibatchSource: Return randomized sequences
    MinibatchSource->>MinibatchSource: Package as MinibatchData
    MinibatchSource->>Trainer: Return MinibatchData
    Trainer->>Trainer: Train on minibatch
```

Sources: [Source/CNTKv2LibraryDll/Trainer.cpp:153-171](Source/CNTKv2LibraryDll/Trainer.cpp:153-171), [bindings/python/cntk/train/trainer.py:20-44](bindings/python/cntk/train/trainer.py:20-44)

### Training Session

The `TrainingSession` class provides a high-level API that combines a trainer, a minibatch source, and various configurations:

```python
# Create a training session
training_session = training_session(
    trainer=trainer,
    mb_source=minibatch_source,
    mb_size=minibatch_size,
    model_inputs_to_streams=input_map,
    max_training_samples=max_samples,
    progress_frequency=progress_freq
)

# Run the training
training_session.train()
```

This simplifies the training loop by handling the iteration over minibatches, progress reporting, and checkpointing.

Sources: [bindings/python/cntk/train/training_session.py:53-127](bindings/python/cntk/train/training_session.py:53-127), [Source/CNTKv2LibraryDll/TrainingSession.cpp:83-114](Source/CNTKv2LibraryDll/TrainingSession.cpp:83-114)

## Custom Minibatch Sources

Users can create custom minibatch sources by subclassing `UserMinibatchSource`:

```python
class MyMinibatchSource(UserMinibatchSource):
    def __init__(self, data):
        self._data = data
        super(MyMinibatchSource, self).__init__()
        
    def stream_infos(self):
        return [StreamInformation("features", 0, "dense", np.float32, (input_dim,))]
        
    def next_minibatch(self, num_samples, number_of_workers, worker_rank, device=None):
        # Return data as a dictionary mapping StreamInformation to MinibatchData
        # ...
```

Another option is to use `MinibatchSourceFromData` for in-memory data:

```python
# Create a minibatch source from numpy arrays
features = np.random.random((1000, 10)).astype(np.float32)
labels = np.random.randint(0, 2, (1000, 1)).astype(np.float32)
minibatch_source = MinibatchSourceFromData(
    {
        'features': features,
        'labels': labels
    },
    max_samples=1000
)
```

Sources: [bindings/python/cntk/io/__init__.py:417-495](bindings/python/cntk/io/__init__.py:417-495), [bindings/python/cntk/io/__init__.py:527-621](bindings/python/cntk/io/__init__.py:527-621)

## Supported Data Formats

CNTK includes built-in deserializers for several data formats:

| Deserializer | Description |
|--------------|-------------|
| `CTFDeserializer` | For CNTK Text Format files |
| `ImageDeserializer` | For image files referenced in a mapping file |
| `Base64ImageDeserializer` | For base64-encoded images |
| `HTKFeatureDeserializer` | For HTK feature files |
| `HTKMLFDeserializer` | For HTK label files |

Each deserializer has specific configuration options for handling its data format.

Sources: [Source/CNTKv2LibraryDll/MinibatchSource.cpp:400-426](Source/CNTKv2LibraryDll/MinibatchSource.cpp:400-426), [bindings/python/cntk/cntk_py.i:56-66](bindings/python/cntk/cntk_py.i:56-66)

## Performance Considerations

Several factors affect the performance of minibatch sources:

1. **Chunk Size**: Larger chunks reduce disk I/O but use more memory
2. **Randomization Window**: Larger windows improve randomization but use more memory
3. **Multithreaded Deserializer**: Can improve performance for CPU-intensive deserializers
4. **Prefetching**: The system can prefetch chunks to overlap I/O with computation

The minibatch source system is designed to balance these factors for efficient data processing.

Sources: [Source/Readers/ReaderLib/BlockRandomizer.cpp:100-239](Source/Readers/ReaderLib/BlockRandomizer.cpp:100-239), [Source/Readers/ReaderLib/BlockRandomizer.cpp:433-468](Source/Readers/ReaderLib/BlockRandomizer.cpp:433-468)

## Distributed Training Support

For distributed training, minibatch sources support partitioning data across workers:

```python
# Get next minibatch with distributed training parameters
minibatch_data = minibatch_source.next_minibatch(
    minibatch_size,
    input_map=input_map,
    num_data_partitions=num_workers,
    partition_index=worker_rank
)
```

Each worker gets a different subset of the data, ensuring that the entire dataset is processed efficiently across workers.

Sources: [bindings/python/cntk/io/__init__.py:305-326](bindings/python/cntk/io/__init__.py:305-326), [Source/CNTKv2LibraryDll/MinibatchSource.cpp:169-212](Source/CNTKv2LibraryDll/MinibatchSource.cpp:169-212)

## Summary

Minibatch Sources are a critical component of the CNTK data pipeline, providing efficient, flexible ways to feed data to training algorithms. They handle the complexity of data loading, batching, and randomization, allowing users to focus on model design and training. The system supports various data formats, custom data sources, and distributed training scenarios, making it a versatile solution for deep learning applications.

---

# Page: Model Types and Layers

# Model Types and Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CNTKv2LibraryDll/Learner.cpp](Source/CNTKv2LibraryDll/Learner.cpp)
- [Source/CNTKv2LibraryDll/Learner.h](Source/CNTKv2LibraryDll/Learner.h)
- [Source/ComputationNetworkLib/ConvolutionalNodes.h](Source/ComputationNetworkLib/ConvolutionalNodes.h)
- [Source/Math/ConvolutionEngine.cpp](Source/Math/ConvolutionEngine.cpp)
- [Source/Math/ConvolutionEngine.h](Source/Math/ConvolutionEngine.h)
- [Source/Math/ConvolveGeometry.h](Source/Math/ConvolveGeometry.h)
- [Source/Math/CuDnnConvolutionEngine.cu](Source/Math/CuDnnConvolutionEngine.cu)
- [Tests/UnitTests/MathTests/ConvolutionEngineTests.cpp](Tests/UnitTests/MathTests/ConvolutionEngineTests.cpp)
- [Tests/UnitTests/V2LibraryTests/LearnerTests.cpp](Tests/UnitTests/V2LibraryTests/LearnerTests.cpp)
- [bindings/python/cntk/layers/__init__.py](bindings/python/cntk/layers/__init__.py)
- [bindings/python/cntk/layers/blocks.py](bindings/python/cntk/layers/blocks.py)
- [bindings/python/cntk/layers/higher_order_layers.py](bindings/python/cntk/layers/higher_order_layers.py)
- [bindings/python/cntk/layers/layers.py](bindings/python/cntk/layers/layers.py)
- [bindings/python/cntk/layers/models/__init__.py](bindings/python/cntk/layers/models/__init__.py)
- [bindings/python/cntk/layers/models/attention.py](bindings/python/cntk/layers/models/attention.py)
- [bindings/python/cntk/layers/sequence.py](bindings/python/cntk/layers/sequence.py)
- [bindings/python/cntk/layers/tests/higher_order_layers_test.py](bindings/python/cntk/layers/tests/higher_order_layers_test.py)
- [bindings/python/cntk/layers/tests/layers_test.py](bindings/python/cntk/layers/tests/layers_test.py)
- [bindings/python/cntk/learners/__init__.py](bindings/python/cntk/learners/__init__.py)
- [bindings/python/cntk/learners/tests/learner_test.py](bindings/python/cntk/learners/tests/learner_test.py)
- [bindings/python/cntk/logging/progress_print.py](bindings/python/cntk/logging/progress_print.py)
- [bindings/python/cntk/ops/sequence/__init__.py](bindings/python/cntk/ops/sequence/__init__.py)
- [bindings/python/cntk/ops/tests/function_tests.py](bindings/python/cntk/ops/tests/function_tests.py)
- [bindings/python/cntk/ops/tests/kernel_test.py](bindings/python/cntk/ops/tests/kernel_test.py)
- [bindings/python/cntk/ops/tests/sequence_test.py](bindings/python/cntk/ops/tests/sequence_test.py)
- [bindings/python/cntk/tests/attributes_test.py](bindings/python/cntk/tests/attributes_test.py)
- [bindings/python/doc/layerref.rst](bindings/python/doc/layerref.rst)

</details>



This document provides an overview of the neural network layer types available in CNTK (Microsoft Cognitive Toolkit) and how they can be composed to create different model architectures. It covers the basic building blocks for creating neural networks, from simple dense layers to complex recurrent structures. For information about the training system, see [Training System](#4).

## Layer Architecture in CNTK

CNTK implements layers as composable function objects that encapsulate both the layer's computation and its parameters. Layers in CNTK follow a functional programming approach, where layer objects are functions that can be applied to inputs to produce outputs.

The layer architecture in CNTK is designed to be:
- Composable: Layers can be stacked and combined in various ways
- Flexible: Supports different types of neural network architectures
- Efficient: Optimized for both CPU and GPU execution

### Layer Hierarchy

```mermaid
graph TD
    subgraph "Layer Types"
        BasicLayers["Basic Layers"] --> Dense["Dense (Fully Connected)"]
        BasicLayers --> Embedding["Embedding"]
        
        ConvLayers["Convolutional Layers"] --> Conv["Convolution"]
        ConvLayers --> ConvTrans["ConvolutionTranspose"]
        ConvLayers --> Pooling["Pooling (Max/Avg)"]
        ConvLayers --> SeqConv["SequentialConvolution"]
        
        RecLayers["Recurrent Layers"] --> LSTM["LSTM"]
        RecLayers --> GRU["GRU"]
        RecLayers --> RNNStep["RNNStep"]
        
        SpecialLayers["Special Layers"] --> Dropout["Dropout"]
        SpecialLayers --> BN["BatchNormalization"]
        SpecialLayers --> LN["LayerNormalization"]
        SpecialLayers --> Stabilizer["Stabilizer"]

        HigherOrder["Higher-Order Functions"] --> Sequential["Sequential"]
        HigherOrder --> Recurrence["Recurrence"]
        HigherOrder --> For["For"]
    end
```

Sources:
- [bindings/python/cntk/layers/layers.py](bindings/python/cntk/layers/layers.py)
- [bindings/python/cntk/layers/blocks.py](bindings/python/cntk/layers/blocks.py)
- [bindings/python/cntk/layers/higher_order_layers.py](bindings/python/cntk/layers/higher_order_layers.py)

### Implementation Architecture

```mermaid
graph TD
    subgraph "Python API (User-Facing)"
        PyLayer["Python Layer Functions"]
        PyOps["Python Operations"]
    end
    
    subgraph "C++ Implementation (Backend)"
        ComputeNode["ComputationNode"]
        ConvNode["ConvolutionNodeBase"]
        LSTMNode["LSTMNode"]
        
        ConvEngine["ConvolutionEngine"]
        CuDnnEngine["CuDnnConvolutionEngine"]
        RefEngine["ReferenceConvolutionEngine"]
        LegacyEngine["LegacyConvolutionEngine"]
        GemmEngine["GemmConvolutionEngine"]
    end
    
    PyLayer --> PyOps
    PyOps --> ComputeNode
    
    ComputeNode --> ConvNode
    ComputeNode --> LSTMNode
    
    ConvNode --> ConvEngine
    ConvEngine --> CuDnnEngine
    ConvEngine --> RefEngine
    ConvEngine --> LegacyEngine
    ConvEngine --> GemmEngine
```

Sources:
- [Source/ComputationNetworkLib/ConvolutionNodes.h](Source/ComputationNetworkLib/ConvolutionNodes.h)
- [Source/Math/CuDnnConvolutionEngine.cu](Source/Math/CuDnnConvolutionEngine.cu)
- [Source/Math/ConvolutionEngine.cpp](Source/Math/ConvolutionEngine.cpp)

## Basic Layers

### Dense Layer

The Dense layer (also known as fully connected layer) applies a linear transformation followed by an optional activation function:

```
y = activation(input @ W + b)
```

Where:
- `W` is the weight matrix
- `b` is the bias vector
- `activation` is the optional activation function

Dense layers are created using the `Dense` function:

```python
Dense(shape, activation=identity, init=glorot_uniform(), bias=True)
```

Key parameters:
- `shape`: Output dimension
- `activation`: Activation function (default is identity)
- `init`: Weight initialization (default is glorot_uniform)
- `bias`: Whether to include a bias term (default is True)

Example:
```python
h = Dense(1024, activation=relu)(features)
```

Sources:
- [bindings/python/cntk/layers/layers.py:24-151](bindings/python/cntk/layers/layers.py:24-151)

### Embedding Layer

The Embedding layer converts discrete tokens (like words) into dense vectors. It works by using a lookup table where each token maps to a vector:

```python
Embedding(shape=None, init=glorot_uniform(), weights=None)
```

Key parameters:
- `shape`: Dimension of the embedding vectors
- `weights`: Optional pre-trained embedding matrix

The implementation performs a matrix multiplication with a one-hot encoded input vector, which effectively selects the corresponding row from the embedding matrix.

Example:
```python
e = Embedding(300)(word_input)  # 300-dimensional word embeddings
```

Sources:
- [bindings/python/cntk/layers/layers.py:154-243](bindings/python/cntk/layers/layers.py:154-243)

## Convolutional Layers

### Convolution

CNTK supports n-dimensional convolution operations through the `Convolution` layer. This includes 1D, 2D, and 3D convolutions commonly used in computer vision and signal processing tasks.

#### Convolution Architecture

```mermaid
graph TD
    subgraph "Convolution Layer Structure"
        ConvNode["ConvolutionNode"] --> ConvGeometry["ConvolveGeometry"]
        ConvNode --> ConvEngine["ConvolutionEngine"]
        ConvEngine --> CuDnnEngine["CuDnn (GPU)"]
        ConvEngine --> RefEngine["Reference (CPU/GPU)"]
        ConvEngine --> GemmEngine["GEMM-based (CPU)"]
    end
```

Sources:
- [Source/ComputationNetworkLib/ConvolutionNodes.h:462-768](Source/ComputationNetworkLib/ConvolutionNodes.h:462-768)
- [Source/Math/ConvolutionEngine.cpp:12-769](Source/Math/ConvolutionEngine.cpp:12-769)

The Convolution layer applies filters (kernels) to input data using the following parameters:

```python
Convolution(filter_shape, num_filters, activation=identity, init=glorot_uniform(), 
            pad=False, strides=1, sharing=True, bias=True)
```

Key parameters:
- `filter_shape`: Shape of the convolution kernel
- `num_filters`: Number of filters (output feature maps)
- `strides`: Step size when applying the filter
- `pad`: Whether to pad the input to maintain output dimensions
- `sharing`: Whether to use the same filter at each position

CNTK supports two memory layouts for convolution:
1. **CHW/cudnn mode**: Channels are planes (used by GPU implementation)
2. **HWC/legacy mode**: Channels are tuples of scalars (used by the legacy implementation)

Example:
```python
# 2D convolution with 64 filters of size 3x3
conv = Convolution((3,3), 64, activation=relu)(input)
```

Sources:
- [bindings/python/cntk/layers/layers.py:272-463](bindings/python/cntk/layers/layers.py:272-463)
- [Source/ComputationNetworkLib/ConvolutionNodes.h:15-461](Source/ComputationNetworkLib/ConvolutionNodes.h:15-461)

### SequentialConvolution

The SequentialConvolution layer applies convolution operations over sequences. This is useful for processing variable-length inputs like video or text data.

```python
SequentialConvolution(filter_shape, num_filters, activation=identity,
                     pad=False, strides=1, sharing=True, bias=True)
```

The primary difference from standard convolution is that SequentialConvolution convolves over the dynamic (sequence) axis as well.

Example:
```python
# Sequential convolution for text or time-series data
seq_conv = SequentialConvolution((5,4), 128, activation=relu)(sequence_input)
```

Sources:
- [bindings/python/cntk/layers/layers.py:278-463](bindings/python/cntk/layers/layers.py:278-463)

### Pooling Layers

Pooling layers reduce the spatial dimensions of the input by applying a statistic (max or average) over a local neighborhood.

CNTK supports:
- MaxPooling: Takes the maximum value in each window
- AveragePooling: Takes the average value in each window

```python
MaxPooling(filter_shape, strides=None)
AveragePooling(filter_shape, strides=None)
```

Sources:
- [bindings/python/cntk/ops/tests/kernel_test.py:198-250](bindings/python/cntk/ops/tests/kernel_test.py:198-250)

## Recurrent Layers

Recurrent neural networks (RNNs) process sequential data by maintaining a state that can capture temporal dependencies. CNTK provides several recurrent layer types.

### Recurrent Layer Structure

```mermaid
graph TD
    subgraph "Recurrent Layer Architecture"
        RecurrenceHOF["Recurrence (Higher-Order Function)"]
        RecurrentBlock["RecurrentBlock (LSTM/GRU/RNNStep)"]
        
        RecurrenceHOF --> RecurrentBlock
        RecurrentBlock --> LSTM["LSTM Cell"]
        RecurrentBlock --> GRU["GRU Cell"]
        RecurrentBlock --> RNNStep["RNN Cell"]
        
        LSTM --> Parameters["Weights & Biases"]
        LSTM --> Gates["Gates (input, forget, output)"]
    end
```

Sources:
- [bindings/python/cntk/layers/blocks.py:198-354](bindings/python/cntk/layers/blocks.py:198-354)

### LSTM (Long Short-Term Memory)

LSTM cells maintain a cell state and hidden state, with gates controlling the flow of information:

```python
LSTM(shape, cell_shape=None, activation=tanh, use_peepholes=False,
     init=glorot_uniform(), init_bias=0, enable_self_stabilization=False)
```

Key parameters:
- `shape`: Output dimension
- `cell_shape`: Optional different dimension for the cell state
- `activation`: Activation function (default is tanh)
- `use_peepholes`: Whether to use peephole connections

The LSTM implementation includes input, forget, and output gates that control information flow in the cell.

Example:
```python
lstm_layer = Recurrence(LSTM(512))(input_sequence)
```

Sources:
- [bindings/python/cntk/layers/blocks.py:356-389](bindings/python/cntk/layers/blocks.py:356-389)

### GRU (Gated Recurrent Unit)

GRU is a simpler variant of LSTM with fewer parameters:

```python
GRU(shape, init=glorot_uniform(), activation=tanh,
    init_bias=0, enable_self_stabilization=False)
```

Key parameters:
- `shape`: Output dimension
- `activation`: Activation function (default is tanh)

GRU has update and reset gates that control the memory flow.

Example:
```python
gru_layer = Recurrence(GRU(256))(input_sequence)
```

### RNNStep

RNNStep is the simplest recurrent unit, which applies a weight matrix and activation:

```python
RNNStep(shape, activation=tanh, init=glorot_uniform(),
        init_bias=0, enable_self_stabilization=False)
```

### Recurrence Higher-Order Function

Recurrent layers in CNTK are typically used with the `Recurrence` higher-order function, which applies a recurrent operation repeatedly over a sequence:

```python
Recurrence(step_function, go_backwards=False, initial_state=0)
```

Key parameters:
- `step_function`: The function to apply recurrently (e.g., LSTM, GRU, RNNStep)
- `go_backwards`: Whether to process the sequence in reverse
- `initial_state`: Initial state for the recurrence

Example:
```python
# Bidirectional LSTM
fwd = Recurrence(LSTM(512))(sequence)
bwd = Recurrence(LSTM(512), go_backwards=True)(sequence)
bidirectional = splice(fwd, bwd)
```

Sources:
- [bindings/python/cntk/layers/sequence.py](bindings/python/cntk/layers/sequence.py)

## Special Layers

### Dropout

Dropout is a regularization technique that randomly sets a fraction of inputs to zero during training:

```python
Dropout(drop_rate=0.5)
```

Key parameters:
- `drop_rate`: Probability of setting an element to zero (default is 0.5)

### BatchNormalization

BatchNormalization normalizes inputs to have zero mean and unit variance:

```python
BatchNormalization(map_rank=1, normalization_time_constant=5000, blend_time_constant=0,
                  epsilon=0.00001, use_cntk_engine=False)
```

### LayerNormalization

LayerNormalization normalizes across the feature dimension for each training example:

```python
LayerNormalization(initial_scale=1, initial_bias=0, epsilon=0.00001)
```

### Stabilizer

Stabilizer helps improve training stability for recurrent networks by learning a scaling factor:

```python
Stabilizer(steepness=4, enable_self_stabilization=True)
```

Sources:
- [bindings/python/cntk/layers/blocks.py:137-196](bindings/python/cntk/layers/blocks.py:137-196)

## Higher-Order Functions

CNTK provides several higher-order functions that make it easy to compose layers into complex architectures.

### Sequential

Sequential applies a list of layers (or functions) in sequence:

```python
Sequential([layer1, layer2, layer3])
```

Example:
```python
model = Sequential([
    Embedding(300),
    Recurrence(LSTM(512)),
    Dense(10, activation=softmax)
])
```

### For

For repeats a layer or a function multiple times:

```python
For(N, layer_factory)
```

Example:
```python
# Stack 3 LSTM layers
stacked_lstm = For(3, lambda: Recurrence(LSTM(512)))
```

Sources:
- [bindings/python/cntk/layers/higher_order_layers.py](bindings/python/cntk/layers/higher_order_layers.py)

## Building Common Model Architectures

The following diagram shows how layers can be combined to create common neural network architectures:

```mermaid
graph TD
    subgraph "Common Neural Network Architectures"
        MLP["Multilayer Perceptron"]
        CNN["Convolutional Neural Network"]
        RNN["Recurrent Neural Network"]
        
        MLP --> MLP_Layers["Input → Dense → Dense → Output"]
        
        CNN --> CNN_Layers["Input → Conv → Pool → Conv → Pool → Dense → Output"]
        
        RNN --> RNN_Layers["Input → Embedding → LSTM/GRU → Dense → Output"]
        
        Seq2Seq["Sequence-to-Sequence"] --> Seq2Seq_Arch["Encoder (RNN) → Decoder (RNN)"]
    end
```

### Multilayer Perceptron (MLP)

```python
model = Sequential([
    Dense(1024, activation=relu),
    Dense(512, activation=relu),
    Dense(num_classes, activation=softmax)
])
```

### Convolutional Neural Network (CNN)

```python
model = Sequential([
    Convolution((5,5), 32, activation=relu),
    MaxPooling((3,3), strides=2),
    Convolution((3,3), 64, activation=relu),
    MaxPooling((3,3), strides=2),
    Dense(1024, activation=relu),
    Dense(num_classes, activation=softmax)
])
```

### Recurrent Neural Network (RNN)

```python
model = Sequential([
    Embedding(300),
    Recurrence(LSTM(512)),
    Dense(num_classes, activation=softmax)
])
```

### Bidirectional RNN

```python
model = Sequential([
    Embedding(300),
    Sequential([
        (Recurrence(LSTM(512)), Recurrence(LSTM(512), go_backwards=True)),
        splice
    ]),
    Dense(num_classes, activation=softmax)
])
```

## Layer Implementation Details

### Convolution Engines

CNTK provides several convolution engine implementations optimized for different scenarios:

1. **Reference Engine**: Works for any convolution configuration but is slow (CPU/GPU)
2. **cuDNN Engine**: Optimized for GPU using NVIDIA's cuDNN library
3. **GEMM Engine**: Uses matrix multiplication for convolution (CPU)
4. **Legacy Engine**: For backward compatibility

The convolution engine selection is based on:
- Device type (CPU vs. GPU)
- Convolution parameters
- Feature-sharing configuration

Sources:
- [Source/Math/ConvolutionEngine.h:18-28](Source/Math/ConvolutionEngine.h:18-28)
- [Source/Math/ConvolutionEngine.cpp:258-295](Source/Math/ConvolutionEngine.cpp:258-295)

### Convolution Memory Layouts

CNTK supports two memory layouts for convolution data:

1. **CHW/cudnn mode**: Used by default for GPU via cuDNN
   ```
   [W x H x C x N] where N=batch size, C=channels, H=height, W=width
   ```

2. **HWC/legacy mode**: Used by the legacy implementation
   ```
   [C x W x H x N] where N=batch size, C=channels, H=height, W=width
   ```

Sources:
- [Source/ComputationNetworkLib/ConvolutionNodes.h:22-47](Source/ComputationNetworkLib/ConvolutionNodes.h:22-47)
- [Source/Math/CuDnnConvolutionEngine.cu:23-28](Source/Math/CuDnnConvolutionEngine.cu:23-28)

## Optimizing Layer Performance

### GPU Acceleration

CNTK uses cuDNN for optimized GPU convolution and recurrent network operations. The cuDNN engine automatically selects the most efficient algorithm based on:

- Input dimensions
- Kernel size
- Available GPU memory
- Whether deterministic algorithms are enforced

For half-precision (FP16) operations, tensor cores are automatically enabled on supported hardware.

Sources:
- [Source/Math/CuDnnConvolutionEngine.cu:113-116](Source/Math/CuDnnConvolutionEngine.cu:113-116)
- [Source/Math/CuDnnConvolutionEngine.cu:502-554](Source/Math/CuDnnConvolutionEngine.cu:502-554)

### Memory Usage Optimization

Convolution operations can use large amounts of temporary memory. CNTK provides options to control memory usage:

- `max_temp_mem_size_in_samples`: Limits temporary memory usage
- Memory-efficient algorithms for forward/backward passes
- Auto-tuning for selecting the best algorithm within memory constraints

Sources:
- [Source/Math/CuDnnConvolutionEngine.cu:565-607](Source/Math/CuDnnConvolutionEngine.cu:565-607)

## Summary

CNTK provides a comprehensive set of layer types that can be combined to create a wide variety of neural network architectures. The key layer types include:

1. **Basic Layers**: Dense, Embedding
2. **Convolutional Layers**: Convolution, SequentialConvolution, Pooling
3. **Recurrent Layers**: LSTM, GRU, RNNStep
4. **Special Layers**: Dropout, BatchNormalization, LayerNormalization
5. **Higher-Order Functions**: Sequential, For, Recurrence

These layers are implemented with high-performance backends, including GPU-optimized operations via cuDNN, and can be easily composed to build complex neural network architectures.

---

# Page: Feed-Forward Networks

# Feed-Forward Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples/Image/Classification/MLP/Python/SimpleMNIST.py](Examples/Image/Classification/MLP/Python/SimpleMNIST.py)
- [Examples/SequenceClassification/SimpleExample/Python/SequenceClassification.py](Examples/SequenceClassification/SimpleExample/Python/SequenceClassification.py)
- [Scripts/install/linux/install-cntk.sh](Scripts/install/linux/install-cntk.sh)
- [Source/CNTKv2LibraryDll/Learner.cpp](Source/CNTKv2LibraryDll/Learner.cpp)
- [Source/CNTKv2LibraryDll/Learner.h](Source/CNTKv2LibraryDll/Learner.h)
- [Tests/EndToEndTests/CNTKv2Python/Tutorials/CNTK_301_Image_Recognition_with_Deep_Transfer_Learning_test.py](Tests/EndToEndTests/CNTKv2Python/Tutorials/CNTK_301_Image_Recognition_with_Deep_Transfer_Learning_test.py)
- [Tests/UnitTests/V2LibraryTests/LearnerTests.cpp](Tests/UnitTests/V2LibraryTests/LearnerTests.cpp)
- [Tools/samples.json](Tools/samples.json)
- [Tools/test-samples-json.ps1](Tools/test-samples-json.ps1)
- [Tutorials/CNTK_101_LogisticRegression.ipynb](Tutorials/CNTK_101_LogisticRegression.ipynb)
- [Tutorials/CNTK_102_FeedForward.ipynb](Tutorials/CNTK_102_FeedForward.ipynb)
- [Tutorials/CNTK_103A_MNIST_DataLoader.ipynb](Tutorials/CNTK_103A_MNIST_DataLoader.ipynb)
- [Tutorials/CNTK_202_Language_Understanding.ipynb](Tutorials/CNTK_202_Language_Understanding.ipynb)
- [Tutorials/CNTK_204_Sequence_To_Sequence.ipynb](Tutorials/CNTK_204_Sequence_To_Sequence.ipynb)
- [Tutorials/CNTK_301_Image_Recognition_with_Deep_Transfer_Learning.ipynb](Tutorials/CNTK_301_Image_Recognition_with_Deep_Transfer_Learning.ipynb)
- [Tutorials/NumpyInterop/FeedForwardNet.py](Tutorials/NumpyInterop/FeedForwardNet.py)
- [bindings/python/cntk/layers/__init__.py](bindings/python/cntk/layers/__init__.py)
- [bindings/python/cntk/layers/blocks.py](bindings/python/cntk/layers/blocks.py)
- [bindings/python/cntk/layers/higher_order_layers.py](bindings/python/cntk/layers/higher_order_layers.py)
- [bindings/python/cntk/layers/layers.py](bindings/python/cntk/layers/layers.py)
- [bindings/python/cntk/layers/models/__init__.py](bindings/python/cntk/layers/models/__init__.py)
- [bindings/python/cntk/layers/models/attention.py](bindings/python/cntk/layers/models/attention.py)
- [bindings/python/cntk/layers/sequence.py](bindings/python/cntk/layers/sequence.py)
- [bindings/python/cntk/layers/tests/higher_order_layers_test.py](bindings/python/cntk/layers/tests/higher_order_layers_test.py)
- [bindings/python/cntk/layers/tests/layers_test.py](bindings/python/cntk/layers/tests/layers_test.py)
- [bindings/python/cntk/learners/__init__.py](bindings/python/cntk/learners/__init__.py)
- [bindings/python/cntk/learners/tests/learner_test.py](bindings/python/cntk/learners/tests/learner_test.py)
- [bindings/python/cntk/logging/progress_print.py](bindings/python/cntk/logging/progress_print.py)
- [bindings/python/cntk/ops/sequence/__init__.py](bindings/python/cntk/ops/sequence/__init__.py)
- [bindings/python/cntk/ops/tests/function_tests.py](bindings/python/cntk/ops/tests/function_tests.py)
- [bindings/python/cntk/ops/tests/sequence_test.py](bindings/python/cntk/ops/tests/sequence_test.py)
- [bindings/python/doc/concepts.rst](bindings/python/doc/concepts.rst)
- [bindings/python/doc/conf.py](bindings/python/doc/conf.py)
- [bindings/python/doc/examples.rst](bindings/python/doc/examples.rst)
- [bindings/python/doc/gettingstarted.rst](bindings/python/doc/gettingstarted.rst)
- [bindings/python/doc/index.rst](bindings/python/doc/index.rst)
- [bindings/python/doc/layerref.rst](bindings/python/doc/layerref.rst)
- [bindings/python/doc/sequence.rst](bindings/python/doc/sequence.rst)
- [bindings/python/doc/setup.rst](bindings/python/doc/setup.rst)
- [bindings/python/doc/simplenet.py](bindings/python/doc/simplenet.py)
- [bindings/python/doc/simplernn.py](bindings/python/doc/simplernn.py)
- [bindings/python/doc/test/simplenet_test.py](bindings/python/doc/test/simplenet_test.py)
- [bindings/python/doc/test/simplernn_test.py](bindings/python/doc/test/simplernn_test.py)
- [bindings/python/doc/tutorials.rst](bindings/python/doc/tutorials.rst)
- [bindings/python/setup.py](bindings/python/setup.py)

</details>



Feed-Forward Networks (FFNs) are a fundamental neural network architecture in CNTK where information flows in one direction from input to output without cycles or loops. This document covers the implementation, configuration, and usage of feed-forward networks in the Microsoft Cognitive Toolkit (CNTK). For recurrent networks, see [Recurrent Networks and LSTM](#7.2), and for convolutional networks, see [Convolutional Networks](#7.3).

## Architecture and Implementation

Feed-forward networks in CNTK are built primarily using the `Dense` layer class, which implements a fully-connected layer of neurons. Each layer applies a linear transformation followed by an optional non-linear activation function.

```mermaid
graph LR
    subgraph "Dense Layer Implementation"
        x["x (input)"] --> times["times(x, W)"]
        times --> plus["plus(times, b)"]
        plus --> activation["activation(plus)"]
        W["W (Parameter)"] --> times
        b["b (Parameter)"] --> plus
        activation --> output["Layer Output"]
    end
```

The `Dense` layer implements the mathematical operation: `activation(input @ W + b)` where:
- `input` is the input tensor
- `W` is the weight matrix (a trainable Parameter in CNTK)
- `b` is the bias vector (optional, also a Parameter)
- `activation` is a non-linear function like ReLU, sigmoid, or softmax

Sources: [bindings/python/cntk/layers/layers.py:24-151]()

### Key Parameters of Dense Layer

| Parameter | Description | Default |
|------------|-------------|---------|
| `shape` | Output dimension (vector or tensor) | Required |
| `activation` | Non-linear function | `identity` |
| `init` | Weight initialization method | `glorot_uniform()` |
| `input_rank` | Inferred axes to add to W | `None` |
| `bias` | Whether to include bias | `True` |
| `init_bias` | Initial bias value | `0` |

Sources: [bindings/python/cntk/layers/layers.py:92-99]()

### Example Feed-Forward Network Architecture

```mermaid
graph TD
    subgraph "Feed-Forward Network"
        input["InputVariable (features)"] --> dense1["Dense(hidden_dim, relu)"]
        dense1 --> dense2["Dense(hidden_dim, relu)"]
        dense2 --> output["Dense(num_classes, softmax)"]
    end
```

In this architecture, each Dense layer's output becomes the input to the next layer, forming a chain of transformations that progressively extract and combine features from the input data.

Sources: [bindings/python/doc/gettingstarted.rst:77-106](), [Tutorials/CNTK_102_FeedForward.ipynb]()

## Creating Feed-Forward Networks in CNTK

### Basic Network Creation

CNTK provides several ways to create feed-forward networks:

1. **Direct Layer Chaining**:
```python
x = C.input_variable(input_dim)
h1 = Dense(hidden_dim, activation=C.relu)(x)
h2 = Dense(hidden_dim, activation=C.relu)(h1)
output = Dense(num_classes, activation=C.softmax)(h2)
```

2. **Using Sequential**:
```python
model = Sequential([
    Dense(hidden_dim, activation=C.relu),
    Dense(hidden_dim, activation=C.relu),
    Dense(num_classes, activation=C.softmax)
])
output = model(x)
```

Sources: [bindings/python/cntk/layers/higher_order_layers.py:1-17](), [Tutorials/CNTK_102_FeedForward.ipynb]()

### Advanced Configuration

#### Handling Different Input Types

The `Dense` layer in CNTK can handle different input types:

```python
# Vector input (standard case)
x = C.input_variable(3)
h = Dense(5, activation=C.relu)(x)  # Output shape: (5,)

# Tensor input (e.g., from convolutional layer)
x = C.input_variable((64, 16, 16))  # e.g. image with 64 channels
y = Dense(5, activation=C.softmax)(x)  # Output shape: (5,)

# Controlling which dimensions to project
x = C.input_variable((10, 3, 3))
# Only project last 2 dimensions, keep first dimension
y = Dense(5, activation=C.softmax, input_rank=2)(x)  # Output shape: (10, 5)
```

The ability to handle tensor inputs makes it easy to connect Dense layers to convolutional layers in more complex networks.

Sources: [bindings/python/cntk/layers/layers.py:52-87]()

## Training Feed-Forward Networks

Training feed-forward networks in CNTK follows the standard machine learning pipeline:

```mermaid
graph LR
    subgraph "Training Process"
        data["MinibatchSource"] --> model["Feed-Forward Model"]
        model --> loss["Loss Function<br>(cross_entropy, etc.)"]
        loss --> trainer["Trainer"]
        trainer --> learner["Learner<br>(sgd, adam, etc.)"]
        learner --> params["Parameters<br>(W, b)"]
        params --> model
    end
```

### Training Loop Example

```python
# Define model and loss
model = create_feed_forward_network()
loss = C.cross_entropy_with_softmax(model.output, labels)
error = C.classification_error(model.output, labels)

# Create learner and trainer
learner = C.sgd(model.parameters, 
                lr=C.learning_rate_schedule(0.02, C.UnitType.minibatch))
trainer = C.Trainer(model, (loss, error), [learner])

# Training loop
for epoch in range(num_epochs):
    for features, labels in data:
        # Update model parameters
        trainer.train_minibatch({x: features, y: labels})
```

Sources: [bindings/python/doc/gettingstarted.rst:77-106](), [Tutorials/CNTK_102_FeedForward.ipynb]()

### Available Learning Algorithms

CNTK provides multiple learning algorithms for parameter optimization:

| Learner | Description | Best Used For |
|---------|-------------|--------------|
| `sgd` | Stochastic Gradient Descent | Simple problems, baseline |
| `momentum_sgd` | SGD with momentum | Faster convergence than SGD |
| `nesterov` | Nesterov's Accelerated SGD | Better convergence properties |
| `adagrad` | Adaptive Gradient Algorithm | Sparse data |
| `adadelta` | Extension of AdaGrad | Reduces learning rate sensitivity |
| `adam` | Adaptive Moment Estimation | General-purpose, often works best |
| `fsadagrad` | Forward-stepwise AdaGrad | Specialized for LSTM training |

Sources: [bindings/python/cntk/learners/__init__.py:11-19]()

## Common Use Cases

### Classification Networks

Feed-forward networks excel at classification tasks, from simple binary problems to multi-class classification:

```python
# Binary classifier (e.g., cancer detection)
binary_model = Sequential([
    Dense(64, activation=C.relu),
    Dense(32, activation=C.relu),
    Dense(1, activation=C.sigmoid)
])

# Multi-class classifier (e.g., MNIST digits)
multiclass_model = Sequential([
    Dense(256, activation=C.relu),
    Dense(128, activation=C.relu),
    Dense(10, activation=C.softmax)
])
```

Sources: [Tutorials/CNTK_101_LogisticRegression.ipynb](), [Examples/Image/Classification/MLP/Python/SimpleMNIST.py]()

### Regression Networks

For regression tasks, the output layer typically uses no activation (or identity):

```python
# Regression network (e.g., house price prediction)
regression_model = Sequential([
    Dense(128, activation=C.relu),
    Dense(64, activation=C.relu),
    Dense(1)  # No activation for regression
])
```

Sources: [Tools/samples.json:289-297]()

### Transfer Learning

Feed-forward layers are commonly used in transfer learning, particularly at the end of pre-trained models:

```python
# Extract features from pre-trained model
base_model = load_pretrained_model()
features = base_model.features(input_variable)

# Add feed-forward layers for new task
classifier = Sequential([
    Dense(256, activation=C.relu),
    Dense(num_classes, activation=C.softmax)
])
new_model = classifier(features)
```

Sources: [Tutorials/CNTK_301_Image_Recognition_with_Deep_Transfer_Learning.ipynb:309-337]()

## Performance Considerations

Several factors can affect the performance of feed-forward networks:

1. **Initialization**: Proper weight initialization is crucial for deep networks. CNTK provides several methods including:
   - `glorot_uniform()`: Xavier/Glorot initialization with uniform distribution
   - `he_uniform()`: He initialization, better for ReLU activations

2. **Regularization**: To prevent overfitting, consider:
   - Dropout layers between Dense layers
   - L1/L2 regularization via the learner

3. **Normalization**: For faster training and better convergence:
   - BatchNormalization layers between Dense and activation
   - LayerNormalization for more stable training

Sources: [bindings/python/cntk/layers/blocks.py:37-53](), [bindings/python/cntk/layers/layers.py:137-141]()

## Integration with Other Network Types

Feed-forward networks can be combined with other architectures:

1. **With Convolutional Networks**:
   ```python
   model = Sequential([
       Convolution((5,5), 32, activation=C.relu),
       MaxPooling((3,3), strides=(2,2)),
       Dense(128, activation=C.relu),
       Dense(num_classes, activation=C.softmax)
   ])
   ```

2. **With Recurrent Networks**:
   ```python
   model = Sequential([
       Embedding(embedding_dim),
       Recurrence(LSTM(hidden_dim)),
       Dense(num_classes, activation=C.softmax)
   ])
   ```

Sources: [Tutorials/CNTK_202_Language_Understanding.ipynb](), [Tutorials/CNTK_204_Sequence_To_Sequence.ipynb]()

Feed-forward networks form the backbone of many neural network architectures in CNTK, providing a flexible and powerful foundation for a wide range of machine learning tasks.

---

# Page: Recurrent Networks and LSTM

# Recurrent Networks and LSTM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/ActionsLib/NDLNetworkBuilder.cpp](Source/ActionsLib/NDLNetworkBuilder.cpp)
- [Source/ActionsLib/NetworkDescriptionLanguage.cpp](Source/ActionsLib/NetworkDescriptionLanguage.cpp)
- [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs](Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs)
- [Source/CNTK/ModelEditLanguage.cpp](Source/CNTK/ModelEditLanguage.cpp)
- [Source/CNTKv2LibraryDll/Learner.cpp](Source/CNTKv2LibraryDll/Learner.cpp)
- [Source/CNTKv2LibraryDll/Learner.h](Source/CNTKv2LibraryDll/Learner.h)
- [Source/Common/Include/Sequences.h](Source/Common/Include/Sequences.h)
- [Source/ComputationNetworkLib/ComputationNetwork.cpp](Source/ComputationNetworkLib/ComputationNetwork.cpp)
- [Source/ComputationNetworkLib/ComputationNetwork.h](Source/ComputationNetworkLib/ComputationNetwork.h)
- [Source/ComputationNetworkLib/ComputationNetworkAnalysis.cpp](Source/ComputationNetworkLib/ComputationNetworkAnalysis.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkBuilder.cpp](Source/ComputationNetworkLib/ComputationNetworkBuilder.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkBuilder.h](Source/ComputationNetworkLib/ComputationNetworkBuilder.h)
- [Source/ComputationNetworkLib/ComputationNetworkEditing.cpp](Source/ComputationNetworkLib/ComputationNetworkEditing.cpp)
- [Source/ComputationNetworkLib/ComputationNetworkEvaluation.cpp](Source/ComputationNetworkLib/ComputationNetworkEvaluation.cpp)
- [Source/ComputationNetworkLib/ComputationNode.cpp](Source/ComputationNetworkLib/ComputationNode.cpp)
- [Source/ComputationNetworkLib/ComputationNode.h](Source/ComputationNetworkLib/ComputationNode.h)
- [Source/ComputationNetworkLib/InputAndParamNodes.cpp](Source/ComputationNetworkLib/InputAndParamNodes.cpp)
- [Source/ComputationNetworkLib/InputAndParamNodes.h](Source/ComputationNetworkLib/InputAndParamNodes.h)
- [Source/ComputationNetworkLib/LinearAlgebraNodes.h](Source/ComputationNetworkLib/LinearAlgebraNodes.h)
- [Source/ComputationNetworkLib/NonlinearityNodes.h](Source/ComputationNetworkLib/NonlinearityNodes.h)
- [Source/ComputationNetworkLib/RecurrentNodes.cpp](Source/ComputationNetworkLib/RecurrentNodes.cpp)
- [Source/ComputationNetworkLib/RecurrentNodes.h](Source/ComputationNetworkLib/RecurrentNodes.h)
- [Source/ComputationNetworkLib/ReshapingNodes.cpp](Source/ComputationNetworkLib/ReshapingNodes.cpp)
- [Source/ComputationNetworkLib/ReshapingNodes.h](Source/ComputationNetworkLib/ReshapingNodes.h)
- [Source/ComputationNetworkLib/TrainingNodes.h](Source/ComputationNetworkLib/TrainingNodes.h)
- [Source/Math/CommonMatrix.h](Source/Math/CommonMatrix.h)
- [Source/Math/TensorOps.h](Source/Math/TensorOps.h)
- [Tests/UnitTests/V2LibraryTests/LearnerTests.cpp](Tests/UnitTests/V2LibraryTests/LearnerTests.cpp)
- [bindings/python/cntk/initializer.py](bindings/python/cntk/initializer.py)
- [bindings/python/cntk/layers/__init__.py](bindings/python/cntk/layers/__init__.py)
- [bindings/python/cntk/layers/blocks.py](bindings/python/cntk/layers/blocks.py)
- [bindings/python/cntk/layers/higher_order_layers.py](bindings/python/cntk/layers/higher_order_layers.py)
- [bindings/python/cntk/layers/layers.py](bindings/python/cntk/layers/layers.py)
- [bindings/python/cntk/layers/models/__init__.py](bindings/python/cntk/layers/models/__init__.py)
- [bindings/python/cntk/layers/models/attention.py](bindings/python/cntk/layers/models/attention.py)
- [bindings/python/cntk/layers/sequence.py](bindings/python/cntk/layers/sequence.py)
- [bindings/python/cntk/layers/tests/higher_order_layers_test.py](bindings/python/cntk/layers/tests/higher_order_layers_test.py)
- [bindings/python/cntk/layers/tests/layers_test.py](bindings/python/cntk/layers/tests/layers_test.py)
- [bindings/python/cntk/learners/__init__.py](bindings/python/cntk/learners/__init__.py)
- [bindings/python/cntk/learners/tests/learner_test.py](bindings/python/cntk/learners/tests/learner_test.py)
- [bindings/python/cntk/logging/progress_print.py](bindings/python/cntk/logging/progress_print.py)
- [bindings/python/cntk/ops/sequence/__init__.py](bindings/python/cntk/ops/sequence/__init__.py)
- [bindings/python/cntk/ops/tests/function_tests.py](bindings/python/cntk/ops/tests/function_tests.py)
- [bindings/python/cntk/ops/tests/reshaping_test.py](bindings/python/cntk/ops/tests/reshaping_test.py)
- [bindings/python/cntk/ops/tests/sequence_test.py](bindings/python/cntk/ops/tests/sequence_test.py)
- [bindings/python/cntk/tests/initializer_test.py](bindings/python/cntk/tests/initializer_test.py)
- [bindings/python/doc/layerref.rst](bindings/python/doc/layerref.rst)

</details>



This document describes the implementation and usage of Recurrent Neural Networks (RNNs) and Long Short-Term Memory (LSTM) networks in the Microsoft Cognitive Toolkit (CNTK). It covers the core architectural components, implementation details, and usage patterns for both BrainScript and Python interfaces. For information about reinforcement learning models that may use recurrent networks, see [Reinforcement Learning](#7.4).

## Core Architecture of Recurrent Networks

Recurrent networks in CNTK are built on a set of core building blocks that allow information to flow across time steps within a sequence. This section describes these fundamental components.

```mermaid
graph TD
    subgraph "Core Recurrent Building Blocks"
        DVNB["DelayedValueNodeBase<br>Base abstraction for time delay"]
        PVN["PastValueNode<br>Access to previous time steps<br>(direction=-1)"]
        FVN["FutureValueNode<br>Access to future time steps<br>(direction=+1)"]
        
        DVNB --> PVN
        DVNB --> FVN
    end
    
    subgraph "LSTM Implementation"
        LSTMBlock["BS.RNNs.LSTMBlock<br>Core LSTM implementation"]
        PrevHook["PreviousHook<br>Accesses previous state"]
        RLSTM["RecurrentLSTMLayer<br>High-level LSTM layer"]
        
        PrevHook --> RLSTM
        LSTMBlock --> RLSTM
    end
    
    subgraph "Higher Level Abstractions"
        RLSTMS["RecurrentLSTMLayerStack<br>Multiple stacked LSTM layers"]
        OptRNN["OptimizedRNNStack<br>CuDNN optimized implementation"]
        
        RLSTM --> RLSTMS
        RLSTM -.-> OptRNN
    end
    
    PVN --> PrevHook
```

Sources: [Source/ComputationNetworkLib/RecurrentNodes.h:16-27](). [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:164-193]()

### Delayed Value Nodes

The foundation of recurrent networks in CNTK is built upon delayed value nodes. These nodes provide access to values from different time steps in a sequence.

```mermaid
classDiagram
    class IStatefulNode {
        +ExportState()
        +ImportState()
    }
    
    class DelayedValueNodeBase {
        -m_timeStep : size_t
        -m_defaultHiddenActivation : ElemType
        +Forward()
        +Backward()
    }
    
    class PastValueNode {
        +ForwardProp()
        +BackpropTo()
    }
    
    class FutureValueNode {
        +ForwardProp()
        +BackpropTo()
    }
    
    IStatefulNode <|-- DelayedValueNodeBase
    DelayedValueNodeBase <|-- PastValueNode
    DelayedValueNodeBase <|-- FutureValueNode
```

The core classes that implement this functionality are:

1. **DelayedValueNodeBase**: Abstract base class that provides common functionality for accessing time-delayed values. It's templated with the direction parameter that determines whether to look into the past (-1) or future (+1).

2. **PastValueNode**: Implements the functionality to access previous values in a sequence. This is the main building block used in left-to-right RNNs.

3. **FutureValueNode**: Implements the functionality to access future values in a sequence. This is used in right-to-left RNNs and bidirectional networks.

These nodes maintain stateful information and implement the `IStatefulNode` interface, which allows them to export and import their state for uses like beam search.

Sources: [Source/ComputationNetworkLib/RecurrentNodes.h:20-28](). [Source/ComputationNetworkLib/RecurrentNodes.cpp:1-13]()

## LSTM Implementation

LSTM networks in CNTK are implemented using the basic recurrent building blocks described above, with specialized components to handle the LSTM architecture.

```mermaid
graph TD
    Input["Input<br>x(t)"] --> Gates
    
    subgraph "LSTM Cell"
        Gates["Gates<br>(Input, Forget, Output)"] --> Cell["Cell State<br>c(t)"]
        PrevCell["Previous Cell State<br>c(t-1)"] --> Cell
        Cell --> Output["Output<br>h(t)"]
        PrevOutput["Previous Output<br>h(t-1)"] --> Gates
        
        subgraph "Optional Components"
            Peephole["Peephole Connections"] -.-> Gates
            Projection["Cell Projection"] -.-> Output
            SelfStab["Self Stabilization"] -.-> Output
        end
    end
    
    Output --> NextState["Next State"]
```

The LSTM implementation in CNTK includes:

1. **LSTMBlock**: The core implementation of the LSTM cell with input, forget, and output gates.

2. **PreviousHook**: Mechanism to retrieve previous state values (h and c), which can be configured to train initial states or for bidirectional processing.

3. **Optional Features**:
   - **Peepholes**: Connections from the cell state to the gates
   - **Cell Projection**: Projection layer after the cell output
   - **Self Stabilization**: Mechanisms to prevent gradient explosion/vanishing

BrainScript defines the `RecurrentLSTMLayer` that puts these components together:

```
RecurrentLSTMLayer {
    outputDim,                  // output dimension
    cellShape = None,           // if set then use a projection
    goBackwards = false,        // process sequence right-to-left
    usePeepholes = false,       // use peephole connections
    trainInitialState = false,  // learn the initial state
    enableSelfStabilization = false, // apply self-stabilization
    allowOptimizedEngine = false // use CuDNN when possible
}
```

For improved performance, CNTK can use an optimized implementation based on CuDNN when certain conditions are met.

Sources: [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:164-193](). [Source/ComputationNetworkLib/RecurrentNodes.h:25-28]()

## Stacked and Bidirectional Networks

CNTK supports creating more complex recurrent architectures including stacked LSTM layers and bidirectional networks.

```mermaid
graph TD
    Input["Input Sequence"] --> LSTM1_F["LSTM Layer 1<br>Forward"]
    Input --> LSTM1_B["LSTM Layer 1<br>Backward"]
    
    LSTM1_F --> LSTM2_F["LSTM Layer 2<br>Forward"]
    LSTM1_B --> LSTM2_B["LSTM Layer 2<br>Backward"]
    
    LSTM2_F --> Merge["Merge<br>(e.g., Concatenation)"]
    LSTM2_B --> Merge
    
    Merge --> Output["Output"]
    
    style LSTM1_F fill:#f9f9f9,stroke:#333
    style LSTM1_B fill:#f9f9f9,stroke:#333
    style LSTM2_F fill:#f9f9f9,stroke:#333
    style LSTM2_B fill:#f9f9f9,stroke:#333
```

### Stacked LSTM Layers

`RecurrentLSTMLayerStack` creates a stack of LSTM layers with different dimensions:

```
RecurrentLSTMLayerStack {
    layerDims,                  // array of dimensions for each layer
    cellShapes = None,          // optional projections for each layer
    usePeepholes = false,
    enableSelfStabilization = false,
    allowOptimizedEngine = false  // Use CuDNN if possible
}
```

When conditions allow, `OptimizedRNNStack` will be used instead, leveraging CuDNN for better performance.

### Bidirectional Networks

Bidirectional networks can be created by:
1. Setting `goBackwards = true` in one LSTM layer
2. Using both PastValueNode and FutureValueNode for forward and backward processing
3. Combining the outputs of both directions (typically through concatenation)

Sources: [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:200-222](). [Source/ComputationNetworkLib/RecurrentNodes.cpp:15-35]()

## Memory Management and Data Flow

Understanding the memory layout and data flow in recurrent networks is important for both performance and correctness.

```mermaid
graph TD
    subgraph "Memory Layout"
        MB["MBLayout<br>Sequence information"]
        FR["FrameRange<br>Subset of sequence"]
        MB --> FR
    end
    
    subgraph "Forward Propagation"
        Input["Input Data"] --> FwdState["Current State"]
        PrevFwdState["Previous State"] --> FwdState
        FwdState --> Output["Output"]
        FwdState --> NextState["Next State"]
    end
    
    subgraph "Backward Propagation"
        GradIn["Gradient Input"] --> GradComp["Gradient Computation"]
        PrevState["Previous State"] --> GradComp
        CurrState["Current State"] --> GradComp
        GradComp --> GradOut["Gradient Output"]
    end
```

### Sequence Representation

In CNTK, sequences are represented using:

1. **MBLayout**: Stores information about sequences in a minibatch, including sequence lengths and parallel sequences.

2. **FrameRange**: Defines a specific subset of frames to process, which is crucial for implementing recurrent operations.

### Forward and Backward Data Flow

During forward propagation:
1. Input data is combined with the previous recurrent state
2. The LSTM cell computes the new state and output
3. State information is passed to the next time step

During backward propagation:
1. Gradients are propagated through the network in reverse
2. Delayed value nodes ensure correct gradient flow across time steps
3. The IRecurrentNode interface coordinates sequential processing

Sources: [Source/Common/Include/Sequences.h:16-46](). [Source/ComputationNetworkLib/ComputationNetworkEvaluation.cpp:30-47]()

## Using RNNs and LSTMs in CNTK

Below are examples of how to use RNNs and LSTMs in both BrainScript and Python.

### BrainScript Usage

In BrainScript, LSTM layers can be created using the `RecurrentLSTMLayer` and `RecurrentLSTMLayerStack` functions:

```
# Basic LSTM layer
h = RecurrentLSTMLayer {outputDim=512} (features)

# LSTM with projection
h = RecurrentLSTMLayer {outputDim=512, cellShape=256} (features)

# Stacked LSTM
h = RecurrentLSTMLayerStack {layerDims=(512:256:128)} (features)

# Bidirectional LSTM (manual approach)
fwd = RecurrentLSTMLayer {outputDim=512, goBackwards=false} (features)
bwd = RecurrentLSTMLayer {outputDim=512, goBackwards=true} (features)
h = Splice (fwd, bwd)
```

### Python API Usage

The Python API provides several functions for creating recurrent networks:

```python
import cntk as C

# Basic LSTM
lstm = C.layers.LSTM(output_dim=512)
h = lstm(features)

# Stacked LSTM
stacked_lstm = C.layers.Sequential([
    C.layers.LSTM(output_dim=512),
    C.layers.LSTM(output_dim=256)
])
h = stacked_lstm(features)

# Bidirectional LSTM
bi_lstm = C.layers.Recurrence(C.layers.LSTM(output_dim=512))
bi_lstm_b = C.layers.Recurrence(C.layers.LSTM(output_dim=512), go_backwards=True)
h_fwd = bi_lstm(features)
h_bwd = bi_lstm_b(features)
h = C.splice(h_fwd, h_bwd)
```

Sources: [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:164-222](). [bindings/python/cntk/layers/sequence.py:1-4](). [bindings/python/cntk/layers/blocks.py:1-12]()

## Implementation Details and Optimizations

CNTK's implementation of recurrent networks includes several optimizations for performance and flexibility.

### Optimized Implementations

When conditions allow, CNTK can use:
- **CuDNN-based implementation** through `OptimizedRNNStack` for significantly better performance
- **Matrix optimizations** for efficient tensor operations
- **Memory sharing** to reduce memory footprint during training

### Feature Support

Additional features of the LSTM implementation include:
1. **Peephole connections**: Direct connections from cell state to gates
2. **Projection layers**: Reduce dimensionality after the LSTM cell
3. **Self-stabilization**: Techniques to prevent gradient explosion/vanishing
4. **Trainable initial states**: Learn the initial hidden and cell states
5. **Dropout support**: Apply dropout to input or recurrent connections

### Considerations for Training

When training recurrent networks in CNTK:
1. **Gradient clipping** is often important to prevent gradient explosion
2. **Layer normalization** can improve training stability 
3. **Proper initialization** of weights is critical for convergence
4. **Bidirectional networks** often perform better on sequence tasks like speech recognition or NLP

Sources: [Source/CNTK/BrainScript/CNTKCoreLib/CNTK.core.bs:172-178](). [Source/ComputationNetworkLib/ComputationNetwork.cpp:60-73]()

## Summary

CNTK provides a comprehensive implementation of recurrent networks and LSTM, with support for both basic usage and advanced features. The core architecture leverages delayed value nodes for sequence processing, with specialized components for LSTM cells and their variations. The implementation is optimized for performance using CuDNN where possible, and supports a wide range of configurations through both BrainScript and Python interfaces.

---

# Page: Convolutional Networks

# Convolutional Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CNTKv2LibraryDll/Learner.cpp](Source/CNTKv2LibraryDll/Learner.cpp)
- [Source/CNTKv2LibraryDll/Learner.h](Source/CNTKv2LibraryDll/Learner.h)
- [Source/ComputationNetworkLib/ConvolutionalNodes.h](Source/ComputationNetworkLib/ConvolutionalNodes.h)
- [Source/Math/ConvolutionEngine.cpp](Source/Math/ConvolutionEngine.cpp)
- [Source/Math/ConvolutionEngine.h](Source/Math/ConvolutionEngine.h)
- [Source/Math/ConvolveGeometry.h](Source/Math/ConvolveGeometry.h)
- [Source/Math/CuDnnConvolutionEngine.cu](Source/Math/CuDnnConvolutionEngine.cu)
- [Tests/UnitTests/MathTests/ConvolutionEngineTests.cpp](Tests/UnitTests/MathTests/ConvolutionEngineTests.cpp)
- [Tests/UnitTests/V2LibraryTests/LearnerTests.cpp](Tests/UnitTests/V2LibraryTests/LearnerTests.cpp)
- [bindings/python/cntk/layers/__init__.py](bindings/python/cntk/layers/__init__.py)
- [bindings/python/cntk/layers/blocks.py](bindings/python/cntk/layers/blocks.py)
- [bindings/python/cntk/layers/higher_order_layers.py](bindings/python/cntk/layers/higher_order_layers.py)
- [bindings/python/cntk/layers/layers.py](bindings/python/cntk/layers/layers.py)
- [bindings/python/cntk/layers/models/__init__.py](bindings/python/cntk/layers/models/__init__.py)
- [bindings/python/cntk/layers/models/attention.py](bindings/python/cntk/layers/models/attention.py)
- [bindings/python/cntk/layers/sequence.py](bindings/python/cntk/layers/sequence.py)
- [bindings/python/cntk/layers/tests/higher_order_layers_test.py](bindings/python/cntk/layers/tests/higher_order_layers_test.py)
- [bindings/python/cntk/layers/tests/layers_test.py](bindings/python/cntk/layers/tests/layers_test.py)
- [bindings/python/cntk/learners/__init__.py](bindings/python/cntk/learners/__init__.py)
- [bindings/python/cntk/learners/tests/learner_test.py](bindings/python/cntk/learners/tests/learner_test.py)
- [bindings/python/cntk/logging/progress_print.py](bindings/python/cntk/logging/progress_print.py)
- [bindings/python/cntk/ops/sequence/__init__.py](bindings/python/cntk/ops/sequence/__init__.py)
- [bindings/python/cntk/ops/tests/function_tests.py](bindings/python/cntk/ops/tests/function_tests.py)
- [bindings/python/cntk/ops/tests/kernel_test.py](bindings/python/cntk/ops/tests/kernel_test.py)
- [bindings/python/cntk/ops/tests/sequence_test.py](bindings/python/cntk/ops/tests/sequence_test.py)
- [bindings/python/cntk/tests/attributes_test.py](bindings/python/cntk/tests/attributes_test.py)
- [bindings/python/doc/layerref.rst](bindings/python/doc/layerref.rst)

</details>



This page documents the implementation and usage of Convolutional Neural Networks (CNNs) in CNTK. It covers both the underlying C++ implementation details and the Python API for defining and using convolutional networks in your models.

For information about recurrent networks, see [Recurrent Networks and LSTM](#7.2). For information about feed-forward networks, see [Feed-Forward Networks](#7.1).

## Core Architecture

CNTK implements convolutional networks through a layered architecture spanning from high-level Python APIs down to optimized C++ and GPU implementations:

```mermaid
graph TD
    subgraph "Python API"
        PythonLayers["Convolution Layer Classes"] --> PyConv["Convolution/Convolution2D/etc."]
        PyConv --> CNTKFunctions["CNTK Function Objects"]
    end
    
    subgraph "C++ Implementation"
        CNTKFunctions --> ConvNode["ConvolutionNode"] 
        ConvNode --> ConvEngine["ConvolutionEngine"]
        ConvEngine --> Implementations["Engine Implementations"]
        Implementations --> CuDNN["CuDNNEngine"]
        Implementations --> Reference["ReferenceEngine"]
        Implementations --> Gemm["GEMMEngine"]
    end
    
    subgraph "Geometry"
        ConvNode --> ConvGeo["ConvolveGeometry"]
        ConvGeo --> Shapes["Input/Output Shapes"]
        ConvGeo --> Maps["Convolution Maps"]
    end
```

Sources:
- [Source/ComputationNetworkLib/ConvolutionalNodes.h:15-73]()
- [Source/Math/ConvolutionEngine.h:18-35]()
- [bindings/python/cntk/layers/layers.py:273-463]()

### Class Hierarchy

The convolution implementation follows a hierarchical structure to support both convolution and pooling operations with shared functionality:

```mermaid
classDiagram
    ComputationNode <|-- ConvolutionNodeBase
    ConvolutionNodeBase <|-- ConvolutionNodeBaseExtended
    ConvolutionNodeBaseExtended <|-- ConvolutionNode
    
    class ComputationNode {
        +Forward()
        +Backward()
    }
    
    class ConvolutionNodeBase {
        +m_kernelShape
        +m_mapCount
        +m_stride
        +m_sharing
        +m_autoPad
        +m_lowerPad
        +m_upperPad
        +m_poolKind
        +m_convEng
    }
    
    class ConvolutionNodeBaseExtended {
        +m_dilation
        +m_groups
        +m_convolution2D
    }
    
    class ConvolutionNode {
        +ForwardProp()
        +BackpropTo()
        +ComputeTransforms()
    }
```

Key classes in the hierarchy:

- `ConvolutionNodeBase`: Base class for both convolution and pooling, handling shared properties like kernel shape, strides, and padding
- `ConvolutionNodeBaseExtended`: Adds convolution-specific features like dilation and groups
- `ConvolutionNode`: Implements the actual convolution operation with forward and backward passes
- `ConvolveGeometry`: Handles the mathematical calculations of shapes, padding, and mapping from input to output coordinates

Sources:
- [Source/ComputationNetworkLib/ConvolutionalNodes.h:15-276]()
- [Source/ComputationNetworkLib/ConvolutionalNodes.h:313-368]()
- [Source/ComputationNetworkLib/ConvolutionalNodes.h:467-768]()

### Storage Formats

CNTK supports two data layout formats for convolutional operations:

| Format | Description | Data Organization |
|--------|-------------|------------------|
| HWC (legacy) | "Height-Width-Channel" format | Each sample is stored as a column-major matrix (height, width) of float[numChannels] |
| CHW (cudnn) | "Channel-Height-Width" format | Channels are stored as planes, with each plane containing all height×width values for that channel |

The CHW format is the preferred format, especially for GPU computations with cuDNN. It's defined as:
```
input:   [W  x H  x C      x T]   or  ARRAY[1..T] OF ARRAY[1..C]  OF ARRAY[1..H]  OF ARRAY[1..W]
output:  [W' x H' x      K x T]   or  ARRAY[1..T] OF ARRAY[1..K] OF ARRAY[1..H'] OF ARRAY[1..W']
filter:  [W" x H" x C  x K    ]   or  ARRAY[1..K] OF ARRAY[1..C]  OF ARRAY[1..H]  OF ARRAY[1..W]
```

Where:
- T = batch size (samples)
- W, H = width, height (W', H' for output, W", H" for kernel)
- C = input channels
- K = output channels (feature maps)

Sources:
- [Source/ComputationNetworkLib/ConvolutionalNodes.h:21-47]()
- [Source/Math/CuDnnConvolutionEngine.cu:24-28]()

## Convolution Engines

CNTK provides multiple engine implementations optimized for different scenarios:

```mermaid
graph TD
    subgraph "ConvolutionEngine Architecture"
        Base["ConvolutionEngine"]
        Base --> Reference["ReferenceConvolutionEngine"]
        Base --> CuDNN["CuDnnConvolutionEngine"]
        Base --> GEMM["GemmConvolutionEngine"]
        Base --> Legacy["LegacyConvolutionEngine"]
        
        Reference --> Maps["Uses precomputed maps"]
        CuDNN --> cuDNNLib["Uses NVIDIA cuDNN library"]
        GEMM --> MatMul["Uses matrix multiplication"]
        Legacy --> HWCLayout["Uses HWC legacy layout"]
    end
```

### Engine Capabilities

| Engine | Description | Constraints | Performance |
|--------|-------------|-------------|-------------|
| ReferenceConvolutionEngine | Supports any convolution configuration | Works on all devices but slow | Baseline |
| CuDnnConvolutionEngine | Optimized using NVIDIA's cuDNN library | Requires GPU, limited to certain configurations | Fastest on GPU |
| GemmConvolutionEngine | Uses matrix multiplication (im2col + GEMM) | Requires full sharing, CPU only | Good for CPU |
| LegacyConvolutionEngine | Backward compatibility | HWC layout only | Limited optimization |

Engine selection happens in `ConvolutionEngine::Create()` based on parameters like:
- Device type (CPU/GPU)
- Image layout (CHW/HWC)
- Kernel configuration
- User preferences

Sources:
- [Source/Math/ConvolutionEngine.h:18-35]()
- [Source/Math/ConvolutionEngine.cpp:131-256]()
- [Source/Math/CuDnnConvolutionEngine.cu:209-456]()

## ConvolveGeometry

The `ConvolveGeometry` class handles the mathematical aspects of convolution operations, including:

- Calculation of output shapes based on input shapes, kernel size, stride, padding
- Management of padding (automatic or explicit)
- Creation of maps that define how input elements contribute to output elements
- Support for dilation and grouped convolutions

It precomputes several mapping structures that the convolution engines use for efficient implementation:

| Map | Purpose |
|-----|---------|
| MpRowCol | Maps from output cell index to input cell base index |
| MpRowIndices | Maps from output cell to indices in the kernel |
| Indices | Stores relative indices for efficient kernel application |
| MpRowIwht | Maps from output cell to weight array indices |
| MpRowRun | Maps from output cell to indices in the Runs array |

These precomputed maps make it possible to implement convolution efficiently for any configuration.

Sources:
- [Source/Math/ConvolveGeometry.h:13-76]()
- [Source/Math/ConvolveGeometry.h:80-102]()

## Python API for Convolutional Networks

CNTK provides a high-level Python API for defining convolutional networks:

### Convolution Layer Functions

| Function | Description | Use Case |
|----------|-------------|----------|
| `Convolution` | Generic ND convolution | General purpose |
| `Convolution1D` | 1D convolution | Text, time series |
| `Convolution2D` | 2D convolution | Images |
| `Convolution3D` | 3D convolution | Videos, volumetric data |
| `SequentialConvolution` | Convolution over sequences | Variable-length sequences |
| `ConvolutionTranspose` | Transposed convolution | Upsampling |

### Common Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `filter_shape` | Shape of convolution kernel | Required |
| `num_filters` | Number of output feature maps | Required |
| `activation` | Activation function | identity |
| `init` | Weight initialization | glorot_uniform() |
| `pad` | Add padding | False |
| `strides` | Stride size | 1 |
| `dilation` | Dilation rate | 1 |
| `groups` | Number of groups | 1 |
| `bias` | Include bias term | True |

### Example Usage

```python
import cntk as C
from cntk.layers import Convolution2D

# Create a 2D convolution layer with 64 filters of size 3x3
conv = Convolution2D(
    filter_shape=(3, 3),
    num_filters=64,
    activation=C.relu,
    pad=True
)

# Apply the convolution to input data
result = conv(input_data)
```

Sources:
- [bindings/python/cntk/layers/layers.py:276-463]()
- [bindings/python/cntk/layers/layers.py:1245-1360]()

## Implementation Details

### Forward Propagation

The forward pass in `ConvolutionNode` follows these steps:

1. Get the input values and kernel weights
2. Select the appropriate convolution engine
3. Perform the convolution operation through the engine
4. Apply the activation function (if specified)

The actual computation depends on the selected engine:
- CuDNN engine uses GPU-optimized CUDA kernels
- Reference engine uses precomputed maps from ConvolveGeometry
- GEMM engine uses matrix multiplication after im2col transformation

Sources:
- [Source/ComputationNetworkLib/ConvolutionalNodes.h:506-520]()
- [Source/Math/CuDnnConvolutionEngine.cu:272-324]()

### Backward Propagation

The backward pass computes gradients with respect to both inputs and weights:

1. `BackpropTo(inputIndex=0)`: Computes gradients for weights
   - Uses the BackwardKernel method of the convolution engine
   - Accumulates gradients if needed

2. `BackpropTo(inputIndex=1)`: Computes gradients for inputs
   - Uses the BackwardData method of the convolution engine
   - Handles regular and transposed convolutions differently

Sources:
- [Source/ComputationNetworkLib/ConvolutionalNodes.h:522-553]()
- [Source/Math/ConvolutionEngine.cpp:32-69]()
- [Source/Math/CuDnnConvolutionEngine.cu:326-389]()

### Memory Optimization

CNTK implements several optimizations for memory usage:

- Algorithm auto-tuning to find the most efficient implementation
- Workspace memory management for temporary computation
- Support for limiting maximum memory usage with `maxTempMemSizeInSamples`
- Special handling for half-precision (FP16) computation

The cuDNN engine particularly focuses on optimizing memory usage and performance through algorithm selection:

```
FindBestAlgo(batchSize, algo, workspaceSizeFinder, deterministicFinder, finder, staticFinder, workspace)
```

This method selects the best algorithm based on performance characteristics and available memory.

Sources:
- [Source/Math/CuDnnConvolutionEngine.cu:502-595]()
- [Source/ComputationNetworkLib/ConvolutionalNodes.h:711-734]()

## Advanced Features

### Dilated Convolutions

CNTK supports dilated convolutions (also known as atrous convolutions) which insert "holes" between kernel elements to increase the receptive field without increasing parameters. The `dilation` parameter controls this behavior.

### Grouped Convolutions

Grouped convolutions divide input and output channels into groups, with each group having its own set of filters. This reduces computation while maintaining expressiveness. The `groups` parameter specifies the number of groups.

### Transposed Convolution

Transposed convolution (sometimes called deconvolution) reverses the convolution process, useful for upsampling in semantic segmentation and generative models. Set the `transpose` parameter to `True` to use this mode.

Sources:
- [Source/ComputationNetworkLib/ConvolutionalNodes.h:320-340]()
- [Source/ComputationNetworkLib/ConvolutionalNodes.h:603-619]()
- [bindings/python/cntk/layers/layers.py:1361-1462]()

Sources:
- [Source/ComputationNetworkLib/ConvolutionalNodes.h:15-768]()
- [Source/Math/CuDnnConvolutionEngine.cu:1-595]()
- [bindings/python/cntk/layers/layers.py:276-1462]()
- [Source/Math/ConvolveGeometry.h:13-102]()

---

# Page: Reinforcement Learning

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples/ReinforcementLearning/DeepQNeuralNetwork.py](Examples/ReinforcementLearning/DeepQNeuralNetwork.py)
- [Examples/ReinforcementLearning/README.md](Examples/ReinforcementLearning/README.md)
- [Tests/EndToEndTests/CNTKv2Python/Examples/DeepQNeuralNetwork_test.py](Tests/EndToEndTests/CNTKv2Python/Examples/DeepQNeuralNetwork_test.py)

</details>



This document describes the reinforcement learning (RL) capabilities in CNTK, specifically focusing on the implementation of Deep Q-Network (DQN) for value-based reinforcement learning. For information about other neural network model types in CNTK, see [Feed-Forward Networks](#7.1), [Recurrent Networks and LSTM](#7.2), and [Convolutional Networks](#7.3).

## 1. Overview

CNTK provides an implementation of Deep Q-Learning, a value-based reinforcement learning method introduced by Mnih et al. in their 2015 Nature paper "Human-level control through deep reinforcement learning." The implementation uses CNTK's computational graph and training infrastructure to create agents that can learn to play Atari games using only raw pixel input.

The reinforcement learning module is designed to:
- Train agents using experience replay and target networks for stability
- Support epsilon-greedy exploration strategies
- Utilize convolutional neural networks for processing visual input
- Provide performance monitoring through TensorBoard

```mermaid
flowchart TD
    subgraph "Reinforcement Learning Process"
        direction LR
        Agent["DeepQAgent"] -->|"selects"| Action["action"]
        Action -->|"applied to"| Environment["Atari Environment"]
        Environment -->|"provides"| Observation["state, reward, done"]
        Observation -->|"stored in"| ReplayMemory["ReplayMemory"]
        ReplayMemory -->|"sampled for"| Training["Training Loop"]
        Training -->|"updates"| ActionValueNet["Action Value Network"]
        Training -->|"periodically<br>updates"| TargetNet["Target Network"]
        ActionValueNet -->|"informs"| Agent
    end
```

Sources: [Examples/ReinforcementLearning/DeepQNeuralNetwork.py:253-417](), [Examples/ReinforcementLearning/README.md:1-41]()

## 2. Deep Q-Network Architecture

The DQN implementation in CNTK follows the architecture described in the Nature DQN paper, using a series of convolutional layers followed by fully connected layers to approximate the Q-function (expected future rewards for each action given the current state).

### 2.1 Network Structure

The action value network is constructed using CNTK's layers API with the following architecture:

```mermaid
graph TD
    subgraph "Deep Q-Network Architecture"
        Input["Input (4x84x84)<br>4 frames of 84x84 pixels"] --> Conv1["Convolution2D<br>8x8 kernel, 16 filters<br>stride 4"]
        Conv1 --> Conv2["Convolution2D<br>4x4 kernel, 32 filters<br>stride 2"]
        Conv2 --> Conv3["Convolution2D<br>3x3 kernel, 32 filters<br>stride 1"]
        Conv3 --> FC["Dense<br>256 neurons"]
        FC --> Output["Dense<br>num_actions neurons<br>Linear activation"]
    end
```

The network takes as input a tensor of shape (4, 84, 84) representing four consecutive game frames that have been preprocessed to 84x84 grayscale images. The output layer has one neuron per possible action, with each neuron predicting the expected future reward for taking that action.

Sources: [Examples/ReinforcementLearning/DeepQNeuralNetwork.py:281-288]()

### 2.2 Double Network Approach

DQN uses two identical neural networks:
1. **Action Value Network**: Used for selecting actions and updated frequently
2. **Target Network**: Used for computing target Q-values, updated less frequently

This double network approach increases training stability by reducing the correlation between the predicted Q-values and the target Q-values.

Sources: [Examples/ReinforcementLearning/DeepQNeuralNetwork.py:293-294](), [Examples/ReinforcementLearning/DeepQNeuralNetwork.py:415-416]()

## 3. Key Components

### 3.1 Experience Replay Memory

The `ReplayMemory` class stores transitions (state, action, reward, done) from agent-environment interactions and provides functionality to sample random minibatches for training.

```mermaid
classDiagram
    class ReplayMemory {
        -_states: np.ndarray
        -_actions: np.ndarray
        -_rewards: np.ndarray
        -_terminals: np.ndarray
        -_pos: int
        -_count: int
        -_max_size: int
        -_history_length: int
        +append(state, action, reward, done)
        +sample(size): indexes
        +minibatch(size): tuple
        +get_state(index): state
    }
```

Key features of the `ReplayMemory`:
- Fixed-size circular buffer for efficient memory usage
- Stores raw states rather than processed history
- Constructs proper state representations on demand by combining multiple consecutive frames
- Avoids sampling transitions that span terminal states

Sources: [Examples/ReinforcementLearning/DeepQNeuralNetwork.py:22-137]()

### 3.2 State History Management

The `History` class manages the agent's short-term memory, keeping track of the N most recent frames to construct the current state representation:

```mermaid
classDiagram
    class History {
        -_buffer: np.ndarray
        +value: np.ndarray
        +append(state)
        +reset()
    }
```

This class helps maintain a consistent state representation by:
- Stacking consecutive frames to capture motion information
- Resetting when episodes terminate
- Providing a fixed-size sliding window over recent observations

Sources: [Examples/ReinforcementLearning/DeepQNeuralNetwork.py:140-172]()

### 3.3 Exploration Policy

The `LinearEpsilonAnnealingExplorer` implements an epsilon-greedy exploration strategy with linear annealing:

```mermaid
classDiagram
    class LinearEpsilonAnnealingExplorer {
        -_start: float
        -_stop: float
        -_steps: int
        -_step_size: float
        +__call__(num_actions): int
        -_epsilon(step): float
        +is_exploring(step): bool
    }
```

The exploration policy:
- Starts with a high exploration rate (e.g., epsilon = 1.0)
- Linearly decreases to a minimum value (e.g., epsilon = 0.1)
- Balances exploration (random actions) and exploitation (best known actions)

Sources: [Examples/ReinforcementLearning/DeepQNeuralNetwork.py:174-222]()

## 4. Training Process

### 4.1 Loss Function

The DQN implementation uses Huber Loss to improve training stability:

```
if |y - y_hat| < delta:
    loss = 0.5 * (y - y_hat)²
else:
    loss = delta * |y - y_hat| - 0.5 * delta²
```

This loss function is more robust to outliers than mean squared error, which is beneficial in reinforcement learning where reward distributions can have high variance.

Sources: [Examples/ReinforcementLearning/DeepQNeuralNetwork.py:225-250]()

### 4.2 Action Selection and Training Loop

The training process follows these main steps:

1. **State Preprocessing**: Convert raw RGB frames to 84x84 grayscale
2. **Action Selection**: Choose actions based on epsilon-greedy policy
3. **Environment Interaction**: Execute actions and observe outcomes
4. **Memory Update**: Store transitions in replay memory
5. **Network Training**: Sample minibatches and update network weights
6. **Target Network Update**: Periodically update target network

```mermaid
flowchart TD
    A["Start"] --> B["Initialize Networks and Memory"]
    B --> C["Observe Current State"]
    C --> D["Select Action<br>(epsilon-greedy)"]
    D --> E["Execute Action in Environment"]
    E --> F["Observe Reward and Next State"]
    F --> G["Store Transition in ReplayMemory"]
    G --> H{"Enough Steps?"}
    H -- No --> C
    H -- Yes --> I["Sample Minibatch from Memory"]
    I --> J["Compute Target Q-values<br>Using Target Network"]
    J --> K["Update Action Value Network"]
    K --> L{"Update Target?"}
    L -- Yes --> M["Copy Action Value Net to Target Net"]
    L -- No --> N["Next Step"]
    M --> N
    N --> C
```

Sources: [Examples/ReinforcementLearning/DeepQNeuralNetwork.py:330-417](), [Examples/ReinforcementLearning/DeepQNeuralNetwork.py:445-480]()

## 5. Implementation Details

### 5.1 DeepQAgent Class

The `DeepQAgent` class manages the entire reinforcement learning process:

| Method | Purpose |
|--------|---------|
| `__init__` | Initialize networks, memory, and training parameters |
| `act` | Select actions based on current state using epsilon-greedy |
| `observe` | Process environment feedback and store transitions |
| `train` | Sample from memory and update networks |
| `_plot_metrics` | Log metrics for visualization in TensorBoard |

Sources: [Examples/ReinforcementLearning/DeepQNeuralNetwork.py:253-430]()

### 5.2 Target Q-Value Computation

Target Q-values are computed using the Bellman equation:

```
Q_target = reward (if terminal state)
         = reward + gamma * max(Q'(s')) (otherwise)
```

Where:
- `Q'` is the target network
- `s'` is the next state
- `gamma` is the discount factor (typically 0.99)

This computation is implemented as a CNTK Function for efficient integration with the computational graph:

Sources: [Examples/ReinforcementLearning/DeepQNeuralNetwork.py:296-303]()

## 6. Usage Example

The DQN implementation in CNTK is designed to work with OpenAI Gym's Atari environments. A basic usage example:

```python
# Create environment
env = gym.make('Pong-v3')

# Create agent
agent = DeepQAgent((4, 84, 84), env.action_space.n)

# Training loop
current_state = as_ale_input(env.reset())
while training:
    # Select action
    action = agent.act(current_state)
    
    # Execute action
    new_state, reward, done, _ = env.step(action)
    new_state = as_ale_input(new_state)
    
    # Learn from experience
    agent.observe(current_state, action, reward, done)
    agent.train()
    
    current_state = new_state
    if done:
        current_state = as_ale_input(env.reset())
```

Sources: [Examples/ReinforcementLearning/DeepQNeuralNetwork.py:445-480](), [Tests/EndToEndTests/CNTKv2Python/Examples/DeepQNeuralNetwork_test.py:17-57]()

## 7. Limitations and Platform Support

The current implementation:
- Is only available on Linux due to dependencies on OpenAI Gym's Atari Learning Environment
- Focuses solely on Deep Q-Learning (not including policy gradient methods or actor-critic approaches)
- Is designed primarily for visual state spaces like Atari games

Sources: [Examples/ReinforcementLearning/README.md:38-41](), [Tests/EndToEndTests/CNTKv2Python/Examples/DeepQNeuralNetwork_test.py:14-19]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CNTK.Cpp.props](CNTK.Cpp.props)
- [Makefile](Makefile)
- [Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj](Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj)
- [Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj.filters](Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj.filters)
- [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp](Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp)
- [Source/CNTKv2LibraryDll/proto/onnx/ControlFlowHelper.h](Source/CNTKv2LibraryDll/proto/onnx/ControlFlowHelper.h)
- [Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp](Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp)
- [Source/CNTKv2LibraryDll/proto/onnx/Operators.cpp](Source/CNTKv2LibraryDll/proto/onnx/Operators.cpp)
- [Source/CNTKv2LibraryDll/proto/onnx/Operators.h](Source/CNTKv2LibraryDll/proto/onnx/Operators.h)
- [Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.cpp](Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.cpp)
- [Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.h](Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.h)
- [Source/Common/CrossProcessMutex.h](Source/Common/CrossProcessMutex.h)
- [Source/Common/ExceptionWithCallStack.cpp](Source/Common/ExceptionWithCallStack.cpp)
- [Source/Common/File.cpp](Source/Common/File.cpp)
- [Source/Common/Include/Basics.h](Source/Common/Include/Basics.h)
- [Source/Common/Include/Config.h](Source/Common/Include/Config.h)
- [Source/Common/Include/ExceptionWithCallStack.h](Source/Common/Include/ExceptionWithCallStack.h)
- [Source/Common/Include/File.h](Source/Common/Include/File.h)
- [Source/Common/Include/Platform.h](Source/Common/Include/Platform.h)
- [Source/Common/Include/basetypes.h](Source/Common/Include/basetypes.h)
- [Source/Common/Include/fileutil.h](Source/Common/Include/fileutil.h)
- [Source/Common/Include/latticearchive.h](Source/Common/Include/latticearchive.h)
- [Source/Common/Include/numahelpers.h](Source/Common/Include/numahelpers.h)
- [Source/Common/Include/ssematrix.h](Source/Common/Include/ssematrix.h)
- [Source/Common/fileutil.cpp](Source/Common/fileutil.cpp)
- [Source/ComputationNetworkLib/SpecialPurposeNodes.h](Source/ComputationNetworkLib/SpecialPurposeNodes.h)
- [Source/EvalDll/EvalDll.vcxproj.filters](Source/EvalDll/EvalDll.vcxproj.filters)
- [Source/Math/QuantizedMatrix.cpp](Source/Math/QuantizedMatrix.cpp)
- [Source/Math/ValueQuantizer.h](Source/Math/ValueQuantizer.h)
- [Source/Readers/BinaryReader/BinaryFile.cpp](Source/Readers/BinaryReader/BinaryFile.cpp)
- [Source/Readers/HTKMLFReader/msra_mgram.h](Source/Readers/HTKMLFReader/msra_mgram.h)
- [Source/Readers/LMSequenceReader/SequenceParser.cpp](Source/Readers/LMSequenceReader/SequenceParser.cpp)
- [Source/Readers/LMSequenceReader/SequenceParser.h](Source/Readers/LMSequenceReader/SequenceParser.h)
- [Source/Readers/UCIFastReader/UCIParser.cpp](Source/Readers/UCIFastReader/UCIParser.cpp)
- [Source/Readers/UCIFastReader/UCIParser.h](Source/Readers/UCIFastReader/UCIParser.h)
- [Source/SequenceTrainingLib/gammacalculation.h](Source/SequenceTrainingLib/gammacalculation.h)
- [Tools/devInstall/Linux/README.md](Tools/devInstall/Linux/README.md)
- [Tools/devInstall/Linux/install-swig.sh](Tools/devInstall/Linux/install-swig.sh)
- [Tools/devInstall/Windows/buildMklDnnVS17.bat](Tools/devInstall/Windows/buildMklDnnVS17.bat)
- [Tools/docker/CNTK-CPUOnly-Image/Dockerfile](Tools/docker/CNTK-CPUOnly-Image/Dockerfile)
- [Tools/docker/CNTK-GPU-Image/Dockerfile](Tools/docker/CNTK-GPU-Image/Dockerfile)
- [bindings/python/cntk/tests/onnx_model_test.py](bindings/python/cntk/tests/onnx_model_test.py)
- [bindings/python/cntk/tests/onnx_op_test.py](bindings/python/cntk/tests/onnx_op_test.py)
- [bindings/python/cntk/tests/onnx_sequence_test.py](bindings/python/cntk/tests/onnx_sequence_test.py)
- [bindings/python/cntk/tests/onnx_test_helper.py](bindings/python/cntk/tests/onnx_test_helper.py)
- [bindings/python/cntk/tests/onnx_test_runner/onnx_test_runner.exe](bindings/python/cntk/tests/onnx_test_runner/onnx_test_runner.exe)
- [bindings/python/cntk/tests/onnx_verify_helper.py](bindings/python/cntk/tests/onnx_verify_helper.py)
- [configure](configure)

</details>



This document covers specialized and advanced features of Microsoft's Cognitive Toolkit (CNTK) that extend its core functionality. These features provide additional capabilities for model interchange, specialized training, and deployment in diverse environments. This page assumes you're already familiar with the [Core Architecture](#2) and [Training System](#4) concepts.

## ONNX Support

CNTK provides robust support for the Open Neural Network Exchange (ONNX) format, enabling interoperability with other deep learning frameworks such as PyTorch, TensorFlow, and MXNet.

```mermaid
flowchart TD
    subgraph "CNTK Model Export"
        CNTKModel["CNTK Function"] --> CNTKToONNX["CNTKToONNXHelper"]
        CNTKToONNX --> ONNXGraph["ONNX Graph"]
        ONNXGraph --> SerializedONNX["Serialized ONNX Model"]
    end
    
    subgraph "CNTK Model Import"
        ONNXModel["ONNX Model"] --> ONNXToCNTK["ONNXToCNTKHelper"]
        ONNXToCNTK --> CNTKFunction["CNTK Function"]
    end
    
    subgraph "Operator Mapping"
        OpMapping["CNTK to ONNX Operator Map"]
        CNTKToONNX -.-> OpMapping
        ONNXToCNTK -.-> OpMapping
    end
```

Sources:
- [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp:44-46]()
- [Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp:34-38]()
- [Source/CNTKv2LibraryDll/proto/onnx/Operators.cpp:29-624]()

### Model Export

CNTK can export trained models to the ONNX format, allowing them to be used in other frameworks or deployed in production environments that support ONNX.

```mermaid
flowchart LR
    CNTKFunc["CNTK Function"] --> Process["Copy Process"]
    Process --> ONNXGraph["ONNX Graph"]
    Process -- "Map CNTK nodes to ONNX ops" --> OpMap["Operator Mapping Table"]
    Process -- "Handle special cases" --> SpecialHandlers["Special Handlers<br>(RNN, Softmax, etc.)"]
    Process -- "Post-processing" --> PostProcess["Post-processing<br>(Root nodes, etc.)"]
    ONNXGraph --> SerializeModel["Save ONNX Model"]
```

CNTK's ONNX export functionality is implemented in the `CNTKToONNXHelper` class, which converts CNTK computational graphs to ONNX format.

Key features:
- Support for external parameter files to reduce model size
- Handling of complex network architectures including RNNs
- Preservation of node names where possible
- Special handling for batch and sequence axes

Sources:
- [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp:44-46]()
- [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp:296-302]()
- [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp:36-37]()

### Model Import

CNTK can import models trained in other frameworks through the ONNX format, allowing leveraging of pre-trained models from the broader deep learning ecosystem.

```mermaid
flowchart LR
    ONNXModel["ONNX Model"] --> Parse["Parse ONNX Model"]
    Parse --> ProcessGraph["Process ONNX Graph"]
    ProcessGraph -- "Convert ONNX ops to CNTK" --> NodeConversion["Node Conversion"]
    ProcessGraph -- "Handle special cases" --> RNNSupport["RNN Support"]
    ProcessGraph -- "Process inputs" --> InputProcess["Process Model Inputs"]
    ProcessGraph --> CreateCNTKFunc["Create CNTK Function"]
```

The ONNX import capability is implemented in the `ONNXToCNTKHelper` class, which builds a CNTK computational graph from an ONNX model.

Key features:
- Support for most common ONNX operators
- Special handling for RNN/LSTM/GRU networks
- Type conversion between ONNX and CNTK data types
- Tensor reshaping and axis handling

Sources:
- [Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp:34-38]()
- [Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp:42-468]()

### Supported Operators

CNTK supports a wide range of operators for ONNX conversion, enabling compatibility with most common neural network architectures.

The following table shows some of the key operator mappings:

| CNTK Operator | ONNX Operator |
|---------------|---------------|
| Plus | Add |
| Minus | Sub |
| ElementTimes | Mul |
| ElementDivide | Div |
| Abs | Abs |
| Sqrt | Sqrt |
| Exp | Exp |
| Log | Log |
| Tanh | Tanh |
| Sigmoid | Sigmoid |
| ReLU | Relu |
| LeakyReLU | LeakyRelu |
| Pooling | MaxPool/AveragePool |
| Convolution | Conv |
| BatchNormalization | BatchNormalization |
| Dropout | Dropout |
| Times | MatMul |

Sources:
- [Source/CNTKv2LibraryDll/proto/onnx/Operators.cpp:29-624]()
- [bindings/python/cntk/tests/onnx_op_test.py:17-23]()

## Build System and Dependencies

CNTK provides a flexible build system that supports multiple platforms, configurations, and dependencies.

```mermaid
flowchart TD
    subgraph "Build Configuration"
        Configure["configure/CMake"] --> BuildType["Build Type<br>(Debug/Release)"]
        Configure --> Dependencies["Dependencies<br>(MKL, CUDA, etc.)"]
        Configure --> Features["Features<br>(Python, Java, etc.)"]
    end
    
    subgraph "Core Dependencies"
        MathLib["Math Libraries<br>(MKL/OpenBLAS)"]
        CUDA["CUDA (optional)"]
        CuDNN["cuDNN (optional)"]
        Protobuf["Protobuf"]
        Boost["Boost"]
        MPI["MPI (optional)"]
    end
    
    subgraph "Language Bindings"
        PythonBinding["Python Binding"]
        CSharpBinding["C# Binding"]
        JavaBinding["Java Binding"]
    end
    
    Dependencies --> MathLib
    Dependencies --> CUDA
    Dependencies --> CuDNN
    Dependencies --> Protobuf
    Dependencies --> Boost
    Dependencies --> MPI
    
    Features --> PythonBinding
    Features --> CSharpBinding
    Features --> JavaBinding
    
    PythonBinding --> SWIG["SWIG"]
    CSharpBinding --> SWIG
    JavaBinding --> SWIG
```

Sources:
- [Makefile:9-54]()
- [configure:10-121]()
- [CNTK.Cpp.props:4-58]()

### Building on Linux

On Linux, CNTK uses a configure script and Makefile system for building. The configure script detects dependencies and generates a Config.make file that is included by the Makefile.

Key configuration options:
- Math library selection (MKL, OpenBLAS)
- CUDA and cuDNN for GPU support
- Language bindings (Python, Java, C#)
- MPI for distributed training

```bash
./configure --with-cuda=/path/to/cuda --with-mkl=/path/to/mkl --python=yes
make -j $(nproc)
```

Sources:
- [configure:143-940]()
- [Makefile:52-112]()
- [Makefile:124-150]()

### Building on Windows

On Windows, CNTK uses Visual Studio projects and MSBuild for building. Configuration is done through property files and Visual Studio project settings.

Key configuration areas:
- Math library selection controlled via `MathLibrary` property
- GPU support controlled via CUDA and cuDNN properties
- Language bindings configured via project settings

Sources:
- [Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj:39-61]()
- [CNTK.Cpp.props:4-28]()
- [CNTK.Cpp.props:54-78]()

### Docker Support

CNTK provides Docker containers for both GPU and CPU-only environments, simplifying deployment and development.

```mermaid
flowchart TD
    subgraph "CNTK Docker Images"
        GPUImage["CNTK GPU Image"]
        CPUImage["CNTK CPU-Only Image"]
    end
    
    subgraph "Base Docker Images"
        NVIDIACuda["nvidia/cuda:10.0-cudnn7-devel-ubuntu16.04"]
        Ubuntu["ubuntu:16.04"]
    end
    
    subgraph "Components Installed"
        OpenMPI["OpenMPI 1.10.7"]
        MKL["Intel MKL"]
        OpenCV["OpenCV 3.1.0"]
        Python["Anaconda/Python"]
        DotNet[".NET Core SDK"]
    end
    
    NVIDIACuda --> GPUImage
    Ubuntu --> CPUImage
    
    GPUImage --> OpenMPI
    GPUImage --> MKL
    GPUImage --> OpenCV
    GPUImage --> Python
    GPUImage --> DotNet
    
    CPUImage --> OpenMPI
    CPUImage --> MKL
    CPUImage --> OpenCV
    CPUImage --> Python
    CPUImage --> DotNet
```

Key features of Docker support:
- Pre-configured environments with all dependencies
- GPU support via NVIDIA container runtime
- Python environment with necessary packages
- Options for CPU-only environments

Sources:
- [Tools/docker/CNTK-GPU-Image/Dockerfile:1-11]()
- [Tools/docker/CNTK-GPU-Image/Dockerfile:12-103]()
- [Tools/docker/CNTK-GPU-Image/Dockerfile:204-221]()
- [Tools/docker/CNTK-CPUOnly-Image/Dockerfile:1-7]()

## Special Purpose Nodes

CNTK provides specialized computation nodes for advanced scenarios beyond standard neural network operations.

```mermaid
flowchart TD
    subgraph "Special Purpose Nodes"
        Tracing["Tracing Nodes"]
        Sequence["Sequence Training Nodes"]
        Advanced["Advanced Math Nodes"]
    end
    
    subgraph "Tracing Nodes"
        TraceNode["TraceNode<br>(Debug/Visualization)"]
    end
    
    subgraph "Sequence Training Nodes"
        GammaCalc["GammaCalculation<br>(Sequence Training)"]
        LatticeArchive["LatticeArchive<br>(Speech Recognition)"]
    end
    
    Tracing --> TraceNode
    Sequence --> GammaCalc
    Sequence --> LatticeArchive
```

Sources:
- [Source/ComputationNetworkLib/SpecialPurposeNodes.h:27-70]()
- [Source/SequenceTrainingLib/gammacalculation.h:35-54]()
- [Source/Common/Include/latticearchive.h:9-26]()

### Tracing Node

The `TraceNode` allows for debugging and visualization of intermediate values in a computational graph. It can log values at user-specified intervals during training or evaluation.

Key features:
- Configurable logging frequency
- Support for both forward and backward pass tracing
- Customizable formatting options
- Ability to trace specific rows or time steps

Sample usage in configuration:
```
node = Trace(input, say='Layer output', frequency=10)
```

Sources:
- [Source/ComputationNetworkLib/SpecialPurposeNodes.h:27-70]()

### Sequence Training Nodes

CNTK provides specialized nodes for sequence training, particularly for speech recognition tasks.

The `GammaCalculation` class handles lattice-based sequence training for techniques like:
- Maximum Mutual Information (MMI)
- Minimum Phone Error (MPE)
- Minimum Word Error (MWE)
- Sequence Minimum Bayes Risk (sMBR)

These techniques are used in advanced speech recognition systems to optimize sequence-level criteria rather than just frame-level classifications.

The lattice architecture is used for efficient representation and computation of sequence probabilities, allowing for:
- Forward-backward algorithm over lattices
- Computation of gradients for sequence criteria
- Efficient GPU-based implementation

Sources:
- [Source/SequenceTrainingLib/gammacalculation.h:18-54]()
- [Source/Common/Include/latticearchive.h:9-26]()

## External Library Integration

CNTK integrates with multiple external libraries to provide optimized performance across different hardware platforms and scenarios.

```mermaid
flowchart LR
    subgraph "CNTK Core"
        Math["Math Engine"]
        NeuralNet["Neural Network"]
        Training["Training System"]
    end
    
    subgraph "Math Acceleration"
        MKL["Intel MKL"]
        OpenBLAS["OpenBLAS"]
        CUDA["NVIDIA CUDA"]
        CuDNN["NVIDIA cuDNN"]
    end
    
    subgraph "Model Exchange"
        ONNX["ONNX"]
        Protobuf["Protobuf"]
    end
    
    subgraph "Language Bindings"
        SWIG["SWIG"]
    end
    
    Math --> MKL
    Math --> OpenBLAS
    Math --> CUDA
    NeuralNet --> CuDNN
    NeuralNet --> ONNX
    ONNX --> Protobuf
    Training --> MPI["MPI"]
    Training --> NCCL["NVIDIA NCCL"]
    NeuralNet --> OpenCV["OpenCV"]
    
    CNTK["CNTK API"] --> SWIG
    SWIG --> Python["Python API"]
    SWIG --> Java["Java API"]
    SWIG --> CSharp["C# API"]
```

Key external libraries:
- Intel MKL for CPU-optimized math operations
- NVIDIA CUDA/cuDNN for GPU acceleration
- OpenMPI for distributed training
- ONNX for model interchange
- SWIG for language bindings

Sources:
- [configure:86-143]()
- [CNTK.Cpp.props:54-78]()
- [Tools/docker/CNTK-GPU-Image/Dockerfile:133-150]()

## Advanced Training Features

CNTK provides several advanced training features for optimizing complex models on large datasets.

### 1-bit SGD for Distributed Training

CNTK implements a specialized version of Stochastic Gradient Descent called 1-bit SGD, which greatly reduces communication bandwidth in distributed training by quantizing gradients.

Key features:
- Gradient quantization to 1 bit (sign only)
- Error feedback to maintain convergence
- Significant reduction in communication overhead
- Near-linear scaling with number of GPUs

This feature is enabled through the Multiverso library integration and can be configured in training scripts.

Sources:
- [configure:118-120]()
- [Makefile:741-750]()
- [CNTK.Cpp.props:120-124]()

### Block Momentum for Model Parallelism

CNTK supports block momentum for efficient model-parallel training, where different parts of a large model can be distributed across multiple devices.

Key features:
- Support for both data and model parallelism
- Efficient gradient aggregation
- Block-wise momentum updates
- Adaptive learning rate schemes

Sources:
- [configure:390-396]()
- [Makefile:709-715]()

## Binary Convolution Support

CNTK provides specialized support for binary convolution networks, which use binary weights and activations for highly efficient inference.

```mermaid
flowchart TD
    subgraph "Binary Convolution"
        BinaryConvLib["BinaryConvolution Library"]
        HalideIntegration["Halide Integration"]
        BinaryOps["Binary Operations"]
    end
    
    BinaryConvLib --> HalideIntegration
    BinaryConvLib --> BinaryOps
    BinaryOps --> XNORNet["XNOR-Net Implementation"]
    BinaryOps --> BNN["Binary Neural Networks"]
    
    subgraph "Application"
        MobileDeployment["Mobile Deployment"]
        LowPowerDevices["Low-Power Devices"]
    end
    
    BinaryConvLib --> MobileDeployment
    BinaryConvLib --> LowPowerDevices
```

Key features:
- Integration with Halide for efficient code generation
- Support for XNOR-Net style binary convolutions
- Significant reduction in model size and computation
- Optimized for deployment on resource-constrained devices

Sources:
- [Makefile:659-676]()
- [configure:52-54]()

## Custom Layer Extensions

CNTK provides mechanisms for extending its functionality with custom layers implemented in C++.

Examples of custom extensions:
- Proposal Layer for object detection networks (e.g., Faster R-CNN)
- C++ Extensibility Examples Library

This allows researchers and developers to implement specialized operations not provided in the core library while maintaining high performance.

Sources:
- [Makefile:682-697]()
- [Makefile:639-654]()

## Summary

CNTK's advanced features extend its core capabilities in several important directions:

1. **Model Interoperability**: ONNX support for exchanging models with other frameworks
2. **Flexible Building and Deployment**: Comprehensive build system and Docker support
3. **Specialized Training**: Advanced nodes for sequence training and debugging
4. **Distributed Training**: 1-bit SGD and block momentum for efficient scaling
5. **Hardware Optimization**: Support for binary convolutions and custom operators

These features make CNTK suitable for production deployments, advanced research, and integration with other tools in the deep learning ecosystem.

---

# Page: ONNX Support

# ONNX Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CNTK.Cpp.props](CNTK.Cpp.props)
- [Documentation/current_iteration.md](Documentation/current_iteration.md)
- [Makefile](Makefile)
- [Scripts/install/linux/conda-linux-cntk-py27-environment.yml](Scripts/install/linux/conda-linux-cntk-py27-environment.yml)
- [Scripts/install/linux/conda-linux-cntk-py34-environment.yml](Scripts/install/linux/conda-linux-cntk-py34-environment.yml)
- [Scripts/install/linux/conda-linux-cntk-py35-environment.yml](Scripts/install/linux/conda-linux-cntk-py35-environment.yml)
- [Scripts/install/linux/conda-linux-cntk-py36-environment.yml](Scripts/install/linux/conda-linux-cntk-py36-environment.yml)
- [Scripts/install/windows/conda-windows-cntk-py27-environment.yml](Scripts/install/windows/conda-windows-cntk-py27-environment.yml)
- [Scripts/install/windows/conda-windows-cntk-py34-environment.yml](Scripts/install/windows/conda-windows-cntk-py34-environment.yml)
- [Scripts/install/windows/conda-windows-cntk-py35-environment.yml](Scripts/install/windows/conda-windows-cntk-py35-environment.yml)
- [Scripts/install/windows/conda-windows-cntk-py36-environment.yml](Scripts/install/windows/conda-windows-cntk-py36-environment.yml)
- [Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj](Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj)
- [Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj.filters](Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj.filters)
- [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp](Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp)
- [Source/CNTKv2LibraryDll/proto/onnx/ControlFlowHelper.h](Source/CNTKv2LibraryDll/proto/onnx/ControlFlowHelper.h)
- [Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp](Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp)
- [Source/CNTKv2LibraryDll/proto/onnx/Operators.cpp](Source/CNTKv2LibraryDll/proto/onnx/Operators.cpp)
- [Source/CNTKv2LibraryDll/proto/onnx/Operators.h](Source/CNTKv2LibraryDll/proto/onnx/Operators.h)
- [Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.cpp](Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.cpp)
- [Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.h](Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.h)
- [Tests/EndToEndTests/CNTKv2Python/Tutorials/CNTK_FastRCNNEval_test.py](Tests/EndToEndTests/CNTKv2Python/Tutorials/CNTK_FastRCNNEval_test.py)
- [Tools/devInstall/Linux/README.md](Tools/devInstall/Linux/README.md)
- [Tools/devInstall/Linux/install-swig.sh](Tools/devInstall/Linux/install-swig.sh)
- [Tools/devInstall/Windows/buildMklDnnVS17.bat](Tools/devInstall/Windows/buildMklDnnVS17.bat)
- [Tools/docker/CNTK-CPUOnly-Image/Dockerfile](Tools/docker/CNTK-CPUOnly-Image/Dockerfile)
- [Tools/docker/CNTK-GPU-Image/Dockerfile](Tools/docker/CNTK-GPU-Image/Dockerfile)
- [bindings/python/cntk/tests/onnx_model_test.py](bindings/python/cntk/tests/onnx_model_test.py)
- [bindings/python/cntk/tests/onnx_op_test.py](bindings/python/cntk/tests/onnx_op_test.py)
- [bindings/python/cntk/tests/onnx_sequence_test.py](bindings/python/cntk/tests/onnx_sequence_test.py)
- [bindings/python/cntk/tests/onnx_test_helper.py](bindings/python/cntk/tests/onnx_test_helper.py)
- [bindings/python/cntk/tests/onnx_test_runner/onnx_test_runner.exe](bindings/python/cntk/tests/onnx_test_runner/onnx_test_runner.exe)
- [bindings/python/cntk/tests/onnx_verify_helper.py](bindings/python/cntk/tests/onnx_verify_helper.py)
- [configure](configure)

</details>



This page documents the ONNX (Open Neural Network Exchange) functionality in CNTK. It covers both exporting CNTK models to ONNX format and importing ONNX models into CNTK, along with the internal architecture that enables interoperability between these frameworks.

## What is ONNX?

ONNX is an open format designed to represent deep learning models. It enables AI developers to more easily move models between different frameworks (such as CNTK, PyTorch, and TensorFlow) by providing a common interchange format.

The ONNX support in CNTK allows:
- Exporting trained CNTK models to ONNX format for use in other frameworks
- Importing models trained in other frameworks (via ONNX) into CNTK
- Running imported models for inference within CNTK

## Architecture Overview

CNTK's ONNX support consists of two primary conversion paths: CNTK to ONNX export and ONNX to CNTK import. These conversions are handled by dedicated components that map between the different graph representations and operator semantics.

### High-Level Architecture

```mermaid
flowchart TB
    subgraph "CNTK"
        CNTKFunction["CNTK Function"]
        CNTKVariable["CNTK Variable"]
    end
    
    subgraph "Conversion Layer"
        CNTKToONNX["CNTKToONNX"]
        ONNXToCNTK["ONNXToCNTK"]
        OperatorMapping["Operator Mapping"]
        RNNHelper["RNN Helper"]
    end
    
    subgraph "ONNX"
        ONNXModel["ONNX Model"]
        ONNXNode["ONNX Node"]
        ONNXTensor["ONNX Tensor"]
    end
    
    CNTKFunction --> CNTKToONNX
    CNTKVariable --> CNTKToONNX
    CNTKToONNX --> ONNXModel
    CNTKToONNX --> ONNXNode
    CNTKToONNX --> ONNXTensor
    
    ONNXModel --> ONNXToCNTK
    ONNXNode --> ONNXToCNTK
    ONNXToCNTK --> CNTKFunction
    
    OperatorMapping -.-> CNTKToONNX
    OperatorMapping -.-> ONNXToCNTK
    RNNHelper -.-> CNTKToONNX
    RNNHelper -.-> ONNXToCNTK
```

Sources: [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp](), [Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp](), [Source/CNTKv2LibraryDll/proto/onnx/Operators.cpp](), [Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.cpp]()

### Key Components

```mermaid
classDiagram
    class CNTKToONNXHelper {
        +Copy(src, dst)
        -CreateNode()
        -ProcessInputs()
        -ProcessOutputs()
        -UniqueNodeNameStorage
    }
    
    class ONNXToCNTKHelper {
        +FromONNXNode()
        -CreateCNTKNode()
        -CreateConstant()
        -CreateFunction()
    }
    
    class Operators {
        +_cntkToONNXOpName
        +IsRNNOp()
        +IsSequenceOp()
    }
    
    class RNNHelper {
        +MapActivationNameONNXToCNTK()
        +MapActivationNameCNTKToONNX()
        +IsActivationOp()
    }
    
    CNTKToONNXHelper --> Operators : uses
    ONNXToCNTKHelper --> Operators : uses
    CNTKToONNXHelper --> RNNHelper : uses
    ONNXToCNTKHelper --> RNNHelper : uses
```

Sources: [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp:40-285](), [Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp:28-198](), [Source/CNTKv2LibraryDll/proto/onnx/Operators.cpp:29-429](), [Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.cpp:17-56]()

## Export Process (CNTK to ONNX)

The export process converts a CNTK `Function` to an ONNX model. This is handled primarily by the `CNTKToONNXHelper` class, which recursively traverses the CNTK computational graph and creates corresponding ONNX nodes.

### Export Workflow

```mermaid
flowchart TD
    Start["Start Export"] --> PrepareModel["Prepare CNTK Model"]
    PrepareModel --> TraverseGraph["Traverse Function Graph"]
    TraverseGraph --> ProcessNode["Process Node"]
    
    ProcessNode --> IsProcessed{"Already\nProcessed?"}
    IsProcessed -->|Yes| NextNode["Process Next Node"]
    IsProcessed -->|No| MapOperator["Map CNTK to ONNX Operator"]
    
    MapOperator --> ProcessInputs["Process Inputs"]
    ProcessInputs --> ProcessOutputs["Process Outputs"]
    ProcessOutputs --> CreateONNXNode["Create ONNX Node"]
    CreateONNXNode --> NextNode
    
    NextNode --> IsComplete{"All Nodes\nProcessed?"}
    IsComplete -->|No| ProcessNode
    IsComplete -->|Yes| FinalizeModel["Finalize ONNX Model"]
    FinalizeModel --> SaveModel["Save ONNX Model"]
    SaveModel --> End["End Export"]
```

Sources: [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp:304-336](), [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp:440-457]()

### Node Name Handling

CNTK allows duplicate node names, but ONNX requires unique names. The `UniqueNodeNameStorage` class in `CNTKToONNXHelper` ensures nodes are given unique names during export.

```mermaid
flowchart LR
    CNTKNode["CNTK Node\n(May have duplicate names)"] --> NameGenerator["UniqueNodeNameStorage"]
    NameGenerator --> ONNXNode["ONNX Node\n(Guaranteed unique names)"]
    
    subgraph "Name Generation Process"
        BaseNameExtract["Extract base name"]
        CheckUniqueness["Check if name is unique"]
        AppendPostfix["Append numeric postfix if needed"]
        StoreMapping["Store UID to name mapping"]
    end
    
    NameGenerator --> BaseNameExtract
    BaseNameExtract --> CheckUniqueness
    CheckUniqueness -->|Not Unique| AppendPostfix --> StoreMapping
    CheckUniqueness -->|Unique| StoreMapping
```

Sources: [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp:72-285]()

## Import Process (ONNX to CNTK)

The import process converts an ONNX model to a CNTK `Function`. This is handled by the `ONNXToCNTKHelper` class, which processes the ONNX graph and creates equivalent CNTK operations.

### Import Workflow

```mermaid
flowchart TD
    Start["Start Import"] --> LoadModel["Load ONNX Model"]
    LoadModel --> ParseGraph["Parse ONNX Graph"]
    ParseGraph --> ProcessNode["Process ONNX Node"]
    
    ProcessNode --> IsProcessed{"Already\nProcessed?"}
    IsProcessed -->|Yes| NextNode["Process Next Node"]
    IsProcessed -->|No| ProcessInputs["Process Node Inputs"]
    
    ProcessInputs --> MapOperator["Map ONNX to CNTK Operator"]
    MapOperator --> CreateCNTKFunction["Create CNTK Function"]
    CreateCNTKFunction --> NextNode
    
    NextNode --> IsComplete{"All Nodes\nProcessed?"}
    IsComplete -->|No| ProcessNode
    IsComplete -->|Yes| CreateRootFunction["Create Root CNTK Function"]
    CreateRootFunction --> End["End Import"]
```

Sources: [Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp:34-198]()

## Operator Mapping

A key aspect of ONNX support is mapping between CNTK and ONNX operators. The `Operators` class maintains a comprehensive mapping table.

### Operator Mapping Table

Here's a subset of the operator mappings between CNTK and ONNX:

| CNTK Operator | ONNX Operator | Attributes Mapped |
|---------------|---------------|-------------------|
| Plus | Add | - |
| Minus | Sub | - |
| ElementTimes | Mul | - |
| ElementDivide | Div | - |
| Abs | Abs | - |
| Sigmoid | Sigmoid | - |
| Tanh | Tanh | - |
| ReLU | Relu | - |
| Softmax | Softmax | axis |
| Pooling (max) | MaxPool | poolingWindowShape, strides, autoPadding |
| Pooling (avg) | AveragePool | poolingWindowShape, strides, autoPadding |
| Convolution | Conv | kernelShape, strides, autoPadding, dilation |
| ConvolutionTranspose | ConvTranspose | kernelShape, strides, autoPadding, dilation, outputShape |
| BatchNormalization | BatchNormalization | spatial, epsilon |
| ReduceElements (Sum) | ReduceSum | axisVec, reductionKeepDimensions |
| ReduceElements (Mean) | ReduceMean | axisVec, reductionKeepDimensions |

Sources: [Source/CNTKv2LibraryDll/proto/onnx/Operators.cpp:29-429]()

## Sequence and RNN Support

CNTK provides special handling for sequence data and RNN models in ONNX conversion. This includes support for advanced RNN loops in ONNX export.

### RNN Operations Support

```mermaid
flowchart TD
    RNNOp["RNN Operation"] --> RNNTypeCheck{"Operation Type"}
    RNNTypeCheck -->|"LSTM"| LSTMProcess["Process LSTM specific attributes"]
    RNNTypeCheck -->|"GRU"| GRUProcess["Process GRU specific attributes"]
    RNNTypeCheck -->|"RNN"| SimpleRNNProcess["Process Simple RNN attributes"]
    
    LSTMProcess --> CreateRNNNode["Create RNN Node"]
    GRUProcess --> CreateRNNNode
    SimpleRNNProcess --> CreateRNNNode
    
    CreateRNNNode --> MapActivations["Map Activations between frameworks"]
    MapActivations --> HandleBidirectional["Handle bidirectional if needed"]
    HandleBidirectional --> ProcessSequence["Process sequence inputs/outputs"]
```

Sources: [Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.cpp](), [bindings/python/cntk/tests/onnx_op_test.py:418-438]()

### Sequence Axis Handling

CNTK and ONNX handle sequence dimensions differently, requiring special processing during conversion.

```mermaid
flowchart LR
    subgraph "CNTK Representation"
        CNTKSeq["[batch, sequence, features]"]
    end
    
    subgraph "ONNX Representation"
        ONNXSeq["[sequence, batch, features]"]
    end
    
    CNTKSeq --> TransposeDynamic["transpose_dynamic_axis()"]
    TransposeDynamic --> ONNXSeq
    ONNXSeq --> TransposeBack["transpose_dynamic_axis()"]
    TransposeBack --> CNTKSeq
```

Sources: [bindings/python/cntk/tests/onnx_test_helper.py:32-38](), [bindings/python/cntk/tests/onnx_op_test.py:195-206]()

## Large Model Support

CNTK supports exporting models larger than 2GB in ONNX format. This is particularly important for large-scale neural networks.

The large model support is implemented via:
- Parameters in ONNX models can be saved in external files when they exceed a size threshold
- Use of external location is controlled by the parameter `use_external_files_to_store_parameters`

```mermaid
flowchart TD
    ExportStart["Start Export"] --> CheckSize{"Parameter\nSize Check"}
    CheckSize -->|"Size < Threshold"| InlineStorage["Store in model file"]
    CheckSize -->|"Size >= Threshold"| ExternalStorage["Store in external file"]
    
    InlineStorage --> ContinueExport["Continue export process"]
    ExternalStorage --> ContinueExport
    ContinueExport --> ExportComplete["Export complete"]
```

Sources: [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp:34-37](), [Documentation/current_iteration.md:3-6]()

## Usage Examples

### Exporting a CNTK Model to ONNX

```python
import cntk as C

# Create or load your CNTK model
model = C.load_model('my_model.model')

# Export to ONNX format
model.save('model.onnx', format=C.ModelFormat.ONNX)

# For large models, use external files for parameters
model.save('large_model.onnx', format=C.ModelFormat.ONNX, 
           use_external_files_to_store_parameters=True)
```

### Importing an ONNX Model into CNTK

```python
import cntk as C

# Load an ONNX model into CNTK
loaded_model = C.Function.load('model.onnx', format=C.ModelFormat.ONNX)

# Use the loaded model for inference
result = loaded_model.eval({loaded_model.arguments[0]: input_data})
```

Sources: [bindings/python/cntk/tests/onnx_op_test.py:248-250](), [bindings/python/cntk/tests/onnx_op_test.py:115-117]()

## Testing and Verification

CNTK includes a comprehensive test suite for ONNX integration that verifies both operator-level and model-level conversions.

### Test Components

```mermaid
flowchart TD
    subgraph "Test Types"
        OpTests["Operator Tests\n(onnx_op_test.py)"]
        ModelTests["Model Tests\n(onnx_model_test.py)"]
    end
    
    subgraph "Test Helpers"
        TestHelper["onnx_test_helper.py\n(Data handling)"]
        VerifyHelper["onnx_verify_helper.py\n(Result verification)"]
    end
    
    OpTests --> TestHelper
    OpTests --> VerifyHelper
    ModelTests --> TestHelper
    ModelTests --> VerifyHelper
    
    subgraph "Verification Methods"
        DataConversion["Data conversion between frameworks"]
        ModelEquivalence["Model equivalence checking"]
        ONNXRuntime["Verification with ONNX Runtime"]
    end
    
    VerifyHelper --> DataConversion
    VerifyHelper --> ModelEquivalence
    VerifyHelper --> ONNXRuntime
```

Sources: [bindings/python/cntk/tests/onnx_op_test.py](), [bindings/python/cntk/tests/onnx_model_test.py](), [bindings/python/cntk/tests/onnx_test_helper.py](), [bindings/python/cntk/tests/onnx_verify_helper.py]()

### Known Limitations

Some operations and model types have known limitations in the ONNX conversion process:

1. **Operations with limited support**:
   - Certain shape operations (Shape, Size)
   - Some RNN variants with specific configurations
   - Certain reduction operations (ReduceLogSum)

2. **Sequence handling complexities**:
   - Different sequence axis conventions between frameworks
   - Special handling required for bidirectional RNNs

3. **Skipped test cases**:
   - Certain tests are skipped due to implementation differences or limitations
   - See `skip_model_names` in [bindings/python/cntk/tests/onnx_model_test.py:53-98]()

Sources: [bindings/python/cntk/tests/onnx_model_test.py:53-98](), [bindings/python/cntk/tests/onnx_verify_helper.py:13-20]()

## Environment Setup

To use ONNX functionality with CNTK, the ONNX package must be installed. CNTK conda environment configurations include ONNX as a dependency:

```yaml
dependencies:
  - pip:
    - onnx==1.2.2
```

Sources: [Scripts/install/linux/conda-linux-cntk-py35-environment.yml:40](), [Scripts/install/linux/conda-linux-cntk-py36-environment.yml:40]()

## Build Configuration

CNTK's build system includes specific configurations for ONNX support:

```mermaid
flowchart TD
    BuildSystem["CNTK Build System"] --> ONNXPaths["ONNX paths configuration"]
    ONNXPaths --> MakefileConfig["Makefile configuration\nONNX_PATH, ONNX_REPO_PATH"]
    ONNXPaths --> VCProjConfig["Visual Studio project configuration\nONNX includes and libraries"]
    
    BuildSystem --> CompilerFlags["Compiler flags"]
    CompilerFlags --> ONNXNamespace["ONNX_NAMESPACE=onnx"]
    CompilerFlags --> ONNXML["ONNX_ML=1"]
    
    BuildSystem --> Dependencies["Dependencies"]
    Dependencies --> Protobuf["Protocol Buffers"]
```

Sources: [Makefile:97-102](), [Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj:69](), [Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj:87](), [Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj:104]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CNTK.Cpp.props](CNTK.Cpp.props)
- [Documentation/current_iteration.md](Documentation/current_iteration.md)
- [Makefile](Makefile)
- [Scripts/install/linux/conda-linux-cntk-py27-environment.yml](Scripts/install/linux/conda-linux-cntk-py27-environment.yml)
- [Scripts/install/linux/conda-linux-cntk-py34-environment.yml](Scripts/install/linux/conda-linux-cntk-py34-environment.yml)
- [Scripts/install/linux/conda-linux-cntk-py35-environment.yml](Scripts/install/linux/conda-linux-cntk-py35-environment.yml)
- [Scripts/install/linux/conda-linux-cntk-py36-environment.yml](Scripts/install/linux/conda-linux-cntk-py36-environment.yml)
- [Scripts/install/windows/conda-windows-cntk-py27-environment.yml](Scripts/install/windows/conda-windows-cntk-py27-environment.yml)
- [Scripts/install/windows/conda-windows-cntk-py34-environment.yml](Scripts/install/windows/conda-windows-cntk-py34-environment.yml)
- [Scripts/install/windows/conda-windows-cntk-py35-environment.yml](Scripts/install/windows/conda-windows-cntk-py35-environment.yml)
- [Scripts/install/windows/conda-windows-cntk-py36-environment.yml](Scripts/install/windows/conda-windows-cntk-py36-environment.yml)
- [Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj](Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj)
- [Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj.filters](Source/CNTKv2LibraryDll/CNTKv2LibraryDll.vcxproj.filters)
- [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp](Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp)
- [Source/CNTKv2LibraryDll/proto/onnx/ControlFlowHelper.h](Source/CNTKv2LibraryDll/proto/onnx/ControlFlowHelper.h)
- [Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp](Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp)
- [Source/CNTKv2LibraryDll/proto/onnx/Operators.cpp](Source/CNTKv2LibraryDll/proto/onnx/Operators.cpp)
- [Source/CNTKv2LibraryDll/proto/onnx/Operators.h](Source/CNTKv2LibraryDll/proto/onnx/Operators.h)
- [Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.cpp](Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.cpp)
- [Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.h](Source/CNTKv2LibraryDll/proto/onnx/RNNHelper.h)
- [Tests/EndToEndTests/CNTKv2Python/Tutorials/CNTK_FastRCNNEval_test.py](Tests/EndToEndTests/CNTKv2Python/Tutorials/CNTK_FastRCNNEval_test.py)
- [Tools/devInstall/Linux/README.md](Tools/devInstall/Linux/README.md)
- [Tools/devInstall/Linux/install-swig.sh](Tools/devInstall/Linux/install-swig.sh)
- [Tools/devInstall/Windows/buildMklDnnVS17.bat](Tools/devInstall/Windows/buildMklDnnVS17.bat)
- [Tools/docker/CNTK-CPUOnly-Image/Dockerfile](Tools/docker/CNTK-CPUOnly-Image/Dockerfile)
- [Tools/docker/CNTK-GPU-Image/Dockerfile](Tools/docker/CNTK-GPU-Image/Dockerfile)
- [bindings/python/cntk/tests/onnx_model_test.py](bindings/python/cntk/tests/onnx_model_test.py)
- [bindings/python/cntk/tests/onnx_op_test.py](bindings/python/cntk/tests/onnx_op_test.py)
- [bindings/python/cntk/tests/onnx_sequence_test.py](bindings/python/cntk/tests/onnx_sequence_test.py)
- [bindings/python/cntk/tests/onnx_test_helper.py](bindings/python/cntk/tests/onnx_test_helper.py)
- [bindings/python/cntk/tests/onnx_test_runner/onnx_test_runner.exe](bindings/python/cntk/tests/onnx_test_runner/onnx_test_runner.exe)
- [bindings/python/cntk/tests/onnx_verify_helper.py](bindings/python/cntk/tests/onnx_verify_helper.py)
- [configure](configure)

</details>



This document provides a comprehensive guide to the CNTK build system and external dependencies. It explains how to build CNTK from source on different platforms, lists all required and optional dependencies, and describes the build configuration options. For information about deploying pre-built CNTK packages, see [Installation](#1).

## Build System Overview

CNTK has a multi-platform build system supporting Windows and Linux environments with different configurations for CPU-only and GPU-enabled builds. The build system uses platform-specific tools while maintaining a consistent build process across environments.

```mermaid
flowchart TD
    subgraph "Build Entry Points"
        Windows["Windows Build<br>(Visual Studio/MSBuild)"] --> WinProps["CNTK.Cpp.props<br>CNTK.Common.props"]
        Linux["Linux Build<br>(Makefile)"] --> Configure["configure<br>script"]
        Docker["Docker Build<br>(Dockerfile)"] --> DockerBuild["Pre-configured<br>build environment"]
    end

    subgraph "Build Steps"
        ConfigStep["1. Configure Dependencies"] --> CompileStep["2. Compile Core<br>Components"]
        CompileStep --> BindingsStep["3. Generate Language<br>Bindings (optional)"]
        BindingsStep --> PackageStep["4. Create Packages<br>(optional)"]
    end

    subgraph "Output Artifacts"
        LibDir["lib directory<br>(shared libraries)"]
        BinDir["bin directory<br>(executables)"]
        PythonDir["python directory<br>(Python modules)"]
    end

    WinProps --> ConfigStep
    Configure --> ConfigStep
    DockerBuild --> ConfigStep
    PackageStep --> LibDir
    PackageStep --> BinDir
    PackageStep --> PythonDir
```

Sources: [Makefile:1-467](Makefile:1-467), [configure:1-100](configure:1-100), [CNTK.Cpp.props:1-50](CNTK.Cpp.props:1-50), [Tools/docker/CNTK-GPU-Image/Dockerfile:1-60](Tools/docker/CNTK-GPU-Image/Dockerfile:1-60), [Tools/docker/CNTK-CPUOnly-Image/Dockerfile:1-50](Tools/docker/CNTK-CPUOnly-Image/Dockerfile:1-50)

## Platform-Specific Build Systems

### Linux Build System

On Linux, CNTK uses a GNU Make-based build system with a `configure` script to detect and configure dependencies. The main components are:

1. **configure script**: Detects dependencies, checks system compatibility, and generates the `Config.make` file
2. **Makefile**: Defines build targets, compilation flags, and the build process
3. **Docker containers**: Provide pre-configured build environments with all dependencies

The Linux build provides the following key targets:
- `all`: Builds all libraries and command-line executables
- `build`: Builds only the core libraries
- `python`: Builds Python bindings
- `java`: Builds Java bindings
- `csharp`: Builds C# bindings

To build CNTK on Linux:

1. Run the configure script with desired options:
   ```
   ./configure --with-cuda=/path/to/cuda --with-mkl=/path/to/mkl [other options]
   ```
2. Run make with the desired target:
   ```
   make [target] -j $(nproc)
   ```

Sources: [Makefile:50-467](Makefile:50-467), [configure:10-60](configure:10-60)

### Windows Build System

On Windows, CNTK uses Visual Studio and MSBuild with a system of property sheets and project files:

1. **CNTK.Cpp.props**: Defines common build properties, including dependency paths
2. **CNTKv2LibraryDll.vcxproj**: Visual Studio project file for the core CNTK library
3. **CNTK.sln**: Visual Studio solution file that includes all projects

Build configurations on Windows include:
- Debug/Release: Build type
- CPU-only/GPU: With or without CUDA support
- UWP (Universal Windows Platform): For Windows Store applications

To build CNTK on Windows:
1. Open `CNTK.sln` in Visual Studio 
2. Choose the desired configuration (Debug/Release, CPU/GPU)
3. Build the solution

Sources: [CNTK.Cpp.props:1-139](CNTK.Cpp.props:1-139), [CNTKv2LibraryDll.vcxproj:1-100](CNTKv2LibraryDll.vcxproj:1-100)

## Dependencies Management

CNTK has a comprehensive dependency management system that handles different versions and configurations of dependencies.

```mermaid
graph TD
    subgraph "Core Math Libraries"
        MKL["MKL<br>(Intel Math Kernel Library)"]
        OpenBLAS["OpenBLAS<br>(Alternative to MKL)"]
    end

    subgraph "GPU Acceleration"
        CUDA["CUDA Toolkit"]
        cuDNN["cuDNN<br>(Deep Neural Network Library)"]
        CUB["CUB<br>(CUDA Primitives)"]
        NCCL["NCCL<br>(NVIDIA Collective Communication)"]
        GDK["GDK<br>(GPU Deployment Kit)"]
    end

    subgraph "Distributed Training"
        MPI["MPI<br>(Message Passing Interface)"]
        ASGD["1-bit SGD<br>(via Multiverso)"]
    end

    subgraph "Common Dependencies"
        Boost["Boost<br>(C++ Libraries)"]
        Protobuf["Protocol Buffers<br>(Data Serialization)"]
        OpenCV["OpenCV<br>(Computer Vision)"]
        LibZip["libzip<br>(ZIP archive support)"]
    end

    subgraph "Language Bindings"
        SWIG["SWIG<br>(Interface Generator)"]
        Python["Python<br>(2.7/3.4/3.5/3.6)"]
        JDK["JDK<br>(Java Development Kit)"]
        DotNet["MSSdotNetCore<br>(C# Support)"]
    end

    subgraph "Optional Components"
        Kaldi["Kaldi<br>(Speech Recognition)"]
        Halide["Halide<br>(Binary Convolution)"]
    end
```

Sources: [Makefile:75-250](Makefile:75-250), [configure:13-108](configure:13-108), [CNTK.Cpp.props:4-77](CNTK.Cpp.props:4-77)

### Core Dependencies

These dependencies are required for all CNTK builds:

| Dependency | Purpose | Required Version | Notes |
|------------|---------|------------------|-------|
| Boost | C++ libraries | 1.60.0+ | Core algorithms and data structures |
| Protobuf | Data serialization | 3.1.0+ | Model serialization and ONNX support |
| MKL or OpenBLAS | Math operations | MKL 2018.0.3+ | Linear algebra operations |
| libzip | ZIP file support | 1.1.2+ | Reading/writing ZIP archives |

Sources: [Makefile:128-135](Makefile:128-135), [configure:85-95](configure:85-95), [Tools/docker/CNTK-GPU-Image/Dockerfile:80-111](Tools/docker/CNTK-GPU-Image/Dockerfile:80-111)

### GPU Dependencies

These additional dependencies are required for GPU-enabled builds:

| Dependency | Purpose | Required Version | Notes |
|------------|---------|------------------|-------|
| CUDA | GPU programming | 10.0 | GPU computation support |
| cuDNN | Deep learning primitives | 7.3+ | Optimized neural network operations |
| CUB | CUDA primitives | 1.8.0+ | GPU algorithm primitives |
| NCCL | Multi-GPU communication | 2.3+ | Optimized GPU communication (optional) |
| GDK | GPU monitoring | - | NVML for GPU monitoring |

Sources: [Makefile:113-183](Makefile:113-183), [configure:126-161](configure:126-161), [CNTK.Cpp.props:113-126](CNTK.Cpp.props:113-126)

### Language Binding Dependencies

Dependencies for building language bindings:

| Language | Dependencies | Notes |
|----------|--------------|-------|
| Python | SWIG 3.0.10+, Python 2.7/3.4/3.5/3.6 | Most commonly used binding |
| Java | SWIG 3.0.10+, JDK 8+ | For Java applications |
| C# | SWIG 3.0.10+, .NET Core SDK | For .NET applications |

Sources: [Makefile:342-386](Makefile:342-386), [configure:276-391](configure:276-391), [Scripts/install/linux/conda-linux-cntk-py35-environment.yml:1-41](Scripts/install/linux/conda-linux-cntk-py35-environment.yml:1-41)

### Optional Dependencies

| Dependency | Purpose | Notes |
|------------|---------|-------|
| OpenCV | Image processing | Required for image readers |
| MPI | Distributed training | Required for multi-node training |
| Kaldi | Speech processing | Optional for speech recognition |
| Halide | Binary convolution | Optional for binary neural networks |

Sources: [Makefile:88-101](Makefile:88-101), [configure:152-176](configure:152-176), [Tools/docker/CNTK-GPU-Image/Dockerfile:88-174](Tools/docker/CNTK-GPU-Image/Dockerfile:88-174)

## Build Configuration Options

CNTK supports various build configurations through command-line options (Linux) or build configurations (Windows).

### Linux Configuration Options

The `configure` script supports many options to customize the build:

| Option | Purpose | Default |
|--------|---------|---------|
| `--with-cuda` | Enable GPU support with CUDA | Auto-detected |
| `--with-cudnn` | Path to cuDNN installation | Auto-detected |
| `--with-mkl` | Use Intel MKL | Auto-detected |
| `--with-openblas` | Use OpenBLAS (alternative to MKL) | Not used |
| `--python` | Enable Python bindings | No |
| `--with-py-versions` | Specify Python versions | None |
| `--java` | Enable Java bindings | No |
| `--csharp` | Enable C# bindings | No |
| `--with-kaldi` | Enable Kaldi integration | Not used |
| `--mpi` | Enable MPI for distributed training | Yes |
| `--asgd` | Enable 1-bit SGD via Multiverso | Yes |
| `--with-code-coverage` | Enable code coverage | No |

Example usage:

```bash
./configure --with-cuda=/usr/local/cuda --with-cudnn=/usr/local/cudnn --with-mkl=/usr/local/mkl --python=yes --with-py-versions="35 36"
```

Sources: [configure:397-440](configure:397-440), [Makefile:447-635](Makefile:447-635)

### Windows Build Configurations

In Visual Studio, you can select from predefined build configurations:

| Configuration | Purpose |
|---------------|---------|
| Debug | Debug build with minimal optimization |
| Release | Optimized build for production |
| Debug_CpuOnly | Debug build without GPU support |
| Release_CpuOnly | Release build without GPU support |
| Debug_UWP | Debug build for Universal Windows Platform |
| Release_UWP | Release build for Universal Windows Platform |

Windows builds are configured through environment variables and property sheets:

| Variable | Purpose |
|----------|---------|
| `CUDA_PATH_V10_0` | Path to CUDA 10.0 installation |
| `CUDNN_PATH` | Path to cuDNN installation |
| `MKL_PATH` | Path to MKL installation |
| `OPENCV_PATH` | Path to OpenCV installation |
| `BOOST_INCLUDE_PATH` | Path to Boost headers |
| `BOOST_LIB_PATH` | Path to Boost libraries |
| `PROTOBUF_PATH` | Path to Protobuf installation |

Sources: [CNTK.Cpp.props:4-77](CNTK.Cpp.props:4-77), [CNTKv2LibraryDll.vcxproj:4-31](CNTKv2LibraryDll.vcxproj:4-31)

## Build Process Internals

The build process consists of several steps that generate the CNTK libraries and executables.

```mermaid
flowchart TD
    subgraph "CNTK Build Components"
        Math["Cntk.Math Library<br>Matrix Operations"] --> Core["Cntk.Core Library<br>Core Functionality"]
        PerfProfiler["Performance Profiler<br>Profiling Tools"] --> Core
        Core --> Readers["Data Readers<br>Input Processing"]
        Core --> Eval["Evaluation Library<br>Model Evaluation"]
        Core --> LangBindings["Language Bindings<br>Python/C#/Java"]
    end

    subgraph "External Dependencies Integration"
        MathBackend["Math Backend<br>MKL/OpenBLAS"] --> Math
        GPUBackend["GPU Backend<br>CUDA/cuDNN"] --> Math
        Serialization["Serialization<br>Protobuf"] --> Core
        ModelExchange["Model Exchange<br>ONNX Support"] --> Core
    end

    subgraph "Build Process Steps"
        Configure["1. Configure<br>Environment"] --> BuildMath["2. Build Math<br>Library"]
        BuildMath --> BuildCore["3. Build Core<br>Library"]
        BuildCore --> BuildReaders["4. Build<br>Readers"]
        BuildReaders --> BuildEval["5. Build<br>Eval Library"]
        BuildEval --> BuildBindings["6. Build Language<br>Bindings (Optional)"]
    end
```

Sources: [Makefile:332-456](Makefile:332-456), [Makefile:613-635](Makefile:613-635), [CNTKv2LibraryDll.vcxproj.filters:1-65](CNTKv2LibraryDll.vcxproj.filters:1-65)

### Core Components

The CNTK codebase is structured into several components that are built in dependency order:

1. **Math Library (`Cntk.Math`)**: Fundamental matrix operations, CPU/GPU implementations
   - Files: `Math/*.cpp`, `Math/*.cu`
   - Dependencies: MKL/OpenBLAS, CUDA/cuDNN (for GPU)

2. **Core Library (`Cntk.Core`)**: Central neural network functionality
   - Files: `CNTKv2LibraryDll/*.cpp`
   - Dependencies: Math Library, Protobuf

3. **Data Readers**: Input data processing components
   - Files: `Readers/*/*.cpp`
   - Dependencies: Core Library

4. **Evaluation Library**: Model evaluation components
   - Files: `EvalDll/*.cpp`
   - Dependencies: Core Library

5. **Language Bindings**: Python, C#, Java interfaces
   - Files: Generated by SWIG
   - Dependencies: Core Library, SWIG

Sources: [Makefile:385-462](Makefile:385-462), [Makefile:603-633](Makefile:603-633), [CNTKv2LibraryDll.vcxproj:67-95](CNTKv2LibraryDll.vcxproj:67-95)

### ONNX Support

CNTK includes support for the Open Neural Network Exchange (ONNX) format, which allows models to be exchanged with other deep learning frameworks.

Key ONNX components:
- `CNTKToONNX.cpp`: Converts CNTK models to ONNX format
- `ONNXToCNTK.cpp`: Converts ONNX models to CNTK format
- `Operators.cpp`: Maps CNTK operators to ONNX operators

ONNX support is built into the Core Library and doesn't require additional build steps.

Sources: [Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp:1-50](Source/CNTKv2LibraryDll/proto/onnx/CNTKToONNX.cpp:1-50), [Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp:1-50](Source/CNTKv2LibraryDll/proto/onnx/ONNXToCNTK.cpp:1-50), [Source/CNTKv2LibraryDll/proto/onnx/Operators.cpp:1-50](Source/CNTKv2LibraryDll/proto/onnx/Operators.cpp:1-50)

## Docker Build Environment

CNTK provides Docker images for both CPU-only and GPU-enabled builds, which include all required dependencies:

```mermaid
flowchart TD
    BaseImage["Ubuntu 16.04 Base Image"] --> InstallBasic["Install Basic Dependencies<br>Build Tools, Libraries"]
    InstallBasic --> InstallMath["Install Math Libraries<br>MKL/OpenBLAS"]
    InstallMath --> InstallCUDA["Install CUDA Components<br>(GPU Image Only)"]
    InstallCUDA --> InstallOptional["Install Optional Dependencies<br>Kaldi, OpenCV"]
    InstallOptional --> InstallPython["Install Python Environment<br>Anaconda, Dependencies"]
    InstallPython --> BuildCNTK["Build CNTK<br>From Source"]
    BuildCNTK --> FinalImage["Final Docker Image<br>Ready to Use"]
```

The Docker builds provide a consistent environment and are especially useful for:
- Continuous integration builds
- Development environments
- Production deployments

Sources: [Tools/docker/CNTK-GPU-Image/Dockerfile:1-260](Tools/docker/CNTK-GPU-Image/Dockerfile:1-260), [Tools/docker/CNTK-CPUOnly-Image/Dockerfile:1-150](Tools/docker/CNTK-CPUOnly-Image/Dockerfile:1-150)

### GPU Docker Image

The GPU Docker image (`CNTK-GPU-Image/Dockerfile`) is based on NVIDIA's CUDA image and includes:
- CUDA 10.0, cuDNN 7.3
- MKL 2018.0.3
- OpenMPI 1.10.7
- Boost 1.60.0, Protobuf 3.1.0
- Python environment with necessary packages
- Pre-built CNTK binaries

Example build command:
```bash
docker build -t cntk:gpu -f CNTK-GPU-Image/Dockerfile .
```

Sources: [Tools/docker/CNTK-GPU-Image/Dockerfile:1-200](Tools/docker/CNTK-GPU-Image/Dockerfile:1-200)

### CPU-Only Docker Image

The CPU-only Docker image (`CNTK-CPUOnly-Image/Dockerfile`) is similar but without GPU components:
- Based on Ubuntu 16.04
- MKL 2018.0.3
- OpenMPI 1.10.7
- Boost 1.60.0, Protobuf 3.1.0
- Python environment with necessary packages
- Pre-built CNTK CPU-only binaries

Example build command:
```bash
docker build -t cntk:cpu -f CNTK-CPUOnly-Image/Dockerfile .
```

Sources: [Tools/docker/CNTK-CPUOnly-Image/Dockerfile:1-150](Tools/docker/CNTK-CPUOnly-Image/Dockerfile:1-150)

## Python Environment and Packages

CNTK supports multiple Python versions (2.7, 3.4, 3.5, 3.6) with specific package dependencies defined in conda environment files.

Key Python dependencies:
- NumPy 1.11.2
- SciPy 0.18.1
- Jupyter 1.0.0
- Matplotlib 2.0.0
- Protobuf 3.6.0
- ONNX 1.2.2 (for model interoperability)

The Python environment is set up using conda and the predefined environment files:
- `conda-linux-cntk-py35-environment.yml`
- `conda-linux-cntk-py36-environment.yml`
- `conda-linux-cntk-py27-environment.yml`
- `conda-windows-cntk-py35-environment.yml`

Sources: [Scripts/install/linux/conda-linux-cntk-py35-environment.yml:1-41](Scripts/install/linux/conda-linux-cntk-py35-environment.yml:1-41), [Scripts/install/linux/conda-linux-cntk-py36-environment.yml:1-41](Scripts/install/linux/conda-linux-cntk-py36-environment.yml:1-41)

## Common Build Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| CUDA not found | CUDA_PATH not set or incorrect | Set CUDA_PATH to the correct CUDA 10.0 installation directory |
| cuDNN not found | CUDNN_PATH not set or incorrect | Set CUDNN_PATH to the cuDNN installation directory |
| MKL not found | MKL_PATH not set or incorrect | Set MKL_PATH to the MKL installation directory |
| Python bindings fail | SWIG version mismatch | Ensure SWIG 3.0.10 or higher is installed |
| Build fails on Windows | Visual Studio version mismatch | Use Visual Studio 2017 v15.9 for CUDA 10 compatibility |
| Missing dependencies on Linux | Required packages not installed | Check the list of required packages in Dockerfile |

Sources: [Documentation/current_iteration.md:1-19](Documentation/current_iteration.md:1-19), [Makefile:427-635](Makefile:427-635), [configure:447-635](configure:447-635)

## Recent Updates

Recent changes to the build system (as of the current iteration):
- Moved to CUDA 10 for both Windows and Linux
- Support for exporting larger than 2GB models in ONNX format
- Updated dependencies for ONNX export/import
- Updated Visual Studio requirements to VS2017 v15.9 for Windows builds

Sources: [Documentation/current_iteration.md:1-19](Documentation/current_iteration.md:1-19), [CNTK.Cpp.props:113-126](CNTK.Cpp.props:113-126)

---

# Page: Special Purpose Nodes

# Special Purpose Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/Common/CrossProcessMutex.h](Source/Common/CrossProcessMutex.h)
- [Source/Common/ExceptionWithCallStack.cpp](Source/Common/ExceptionWithCallStack.cpp)
- [Source/Common/File.cpp](Source/Common/File.cpp)
- [Source/Common/Include/Basics.h](Source/Common/Include/Basics.h)
- [Source/Common/Include/Config.h](Source/Common/Include/Config.h)
- [Source/Common/Include/ExceptionWithCallStack.h](Source/Common/Include/ExceptionWithCallStack.h)
- [Source/Common/Include/File.h](Source/Common/Include/File.h)
- [Source/Common/Include/Platform.h](Source/Common/Include/Platform.h)
- [Source/Common/Include/basetypes.h](Source/Common/Include/basetypes.h)
- [Source/Common/Include/fileutil.h](Source/Common/Include/fileutil.h)
- [Source/Common/Include/latticearchive.h](Source/Common/Include/latticearchive.h)
- [Source/Common/Include/numahelpers.h](Source/Common/Include/numahelpers.h)
- [Source/Common/Include/ssematrix.h](Source/Common/Include/ssematrix.h)
- [Source/Common/fileutil.cpp](Source/Common/fileutil.cpp)
- [Source/ComputationNetworkLib/SpecialPurposeNodes.h](Source/ComputationNetworkLib/SpecialPurposeNodes.h)
- [Source/EvalDll/EvalDll.vcxproj.filters](Source/EvalDll/EvalDll.vcxproj.filters)
- [Source/Math/QuantizedMatrix.cpp](Source/Math/QuantizedMatrix.cpp)
- [Source/Math/ValueQuantizer.h](Source/Math/ValueQuantizer.h)
- [Source/Readers/BinaryReader/BinaryFile.cpp](Source/Readers/BinaryReader/BinaryFile.cpp)
- [Source/Readers/HTKMLFReader/msra_mgram.h](Source/Readers/HTKMLFReader/msra_mgram.h)
- [Source/Readers/LMSequenceReader/SequenceParser.cpp](Source/Readers/LMSequenceReader/SequenceParser.cpp)
- [Source/Readers/LMSequenceReader/SequenceParser.h](Source/Readers/LMSequenceReader/SequenceParser.h)
- [Source/Readers/UCIFastReader/UCIParser.cpp](Source/Readers/UCIFastReader/UCIParser.cpp)
- [Source/Readers/UCIFastReader/UCIParser.h](Source/Readers/UCIFastReader/UCIParser.h)
- [Source/SequenceTrainingLib/gammacalculation.h](Source/SequenceTrainingLib/gammacalculation.h)

</details>



Special Purpose Nodes in CNTK are specialized computation nodes designed for specific tasks that aren't covered by the standard neural network operations. These nodes implement functionality for debugging, sequence training with lattices, and other specialized capabilities that extend beyond the common neural network operations found in the core network architecture.

For information about standard neural network computation nodes, see [Core Architecture](#2) and [Function Types](#2.2).

## Overview of Special Purpose Nodes

The CNTK framework includes several specialized nodes to facilitate specific tasks:

1. **TraceNode**: A debugging node that prints or logs values during computation 
2. **SequenceWithSoftmaxNode**: Implements word-lattice based sequence training criterion
3. **LatticeSequenceWithSoftmaxNode**: An improved version of SequenceWithSoftmaxNode that uses a newer deserializer
4. **GMMLogLikelihoodNode**: (Coming soon) A node for Gaussian Mixture Model log likelihood calculations

```mermaid
graph TD
    subgraph "Special Purpose Nodes"
        TraceN["TraceNode"]
        SeqSN["SequenceWithSoftmaxNode"]
        LatticeSeqSN["LatticeSequenceWithSoftmaxNode"]
        GMMN["GMMLogLikelihoodNode<br>(Coming soon)"]
    end
    
    subgraph "CNTK Computation Hierarchy"
        CompNode["ComputationNode<ElemType>"]
        CompNodeNL["ComputationNodeNonLooping<ElemType>"]
    end
    
    subgraph "Supporting Components"
        GammaCal["GammaCalculation"]
        LatticeArch["lattice<br>(Lattice Archive)"]
    end
    
    CompNode --> TraceN
    CompNodeNL --> SeqSN
    SeqSN --> LatticeSeqSN
    CompNode --> GMMN
    
    GammaCal --> SeqSN
    GammaCal --> LatticeSeqSN
    LatticeArch --> SeqSN
    LatticeArch --> LatticeSeqSN
```

Sources:
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:25-26]()
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:31-70]()
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:439-687]()
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:697-745]()
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:72-436]() (commented out)

## TraceNode

The TraceNode is a diagnostic node that traces (logs/prints) a node's value during computation. It's particularly useful for debugging network behavior during training or inference.

### Purpose and Functionality

TraceNode monitors the values of another node and can output these values to the console or log file based on the configured frequency. It can be used to:

1. Debug intermediate computations in a network
2. Monitor gradients during training
3. Inspect specific activation patterns

```mermaid
graph LR
    subgraph "TraceNode Data Flow"
        Input["Input Node<br>Values/Gradients"] --> 
        TraceN["TraceNode<br>(Monitoring)"] --> 
        Output["Formatted Output<br>to Console/Log"]
    end
    
    subgraph "Configuration Parameters"
        TraceN --- msg["message: Log prefix string"]
        TraceN --- freq["logFrequency: How often to log"]
        TraceN --- first["logFirst: Log first N iterations"]
        TraceN --- grad["logGradientToo: Log gradients"]
        TraceN --- fmt["formattingOptions: Output format"]
        TraceN --- rowLimit["onlyUpToRow: Row limit"]
        TraceN --- tLimit["onlyUpToT: Time limit"]
    end
```

### Implementation Details

TraceNode inherits from ComputationNode and implements NumInputs<1>, meaning it takes exactly one input (the node to trace). The class handles both forward and backward passes, but does not contribute to the actual computation - it only monitors and logs values.

Key implementation characteristics:
- Forward pass: Logs the node values according to the specified frequency
- Backward pass: Can also log gradients if configured to do so
- Does not affect the computation results of other nodes

Sources:
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:31-70]()
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:47-48]()
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:52-53]()

## Sequence Training Nodes

CNTK provides specialized nodes for sequence training with lattices, particularly useful for speech recognition and other sequential learning tasks.

### SequenceWithSoftmaxNode

This node implements a word-lattice based sequence training criterion using a Microsoft-proprietary lattice format. It's designed for tasks like speech recognition where training needs to consider multiple possible sequence alignments.

```mermaid
flowchart TD
    subgraph "SequenceWithSoftmaxNode Components"
        direction LR
        Input1["Labels<br>(Input 0)"] --> 
        SwSN["SequenceWithSoftmaxNode"] --> 
        Output["Sequence Training<br>Criterion Value"]
        
        Input2["Network Output<br>(Input 1)"] --> SwSN
        Input3["Log Likelihoods<br>(Input 2)"] --> SwSN
        
        SwSN --- SoftmaxR["m_softmaxOfRight<br>(Stores softmax of input)"]
        SwSN --- LogSoftmaxR["m_logSoftmaxOfRight<br>(Stores log softmax)"]
        SwSN --- GammaL["m_gammaFromLattice<br>(Stores lattice posteriors)"]
    end
    
    subgraph "External Components"
        HMM["m_hmm<br>(Senone HMM definition)"] --> SwSN
        LatticesV["m_lattices<br>(Reference lattices)"] --> SwSN
        GammaCalc["m_gammaCalculator<br>(Gamma calculation)"] --> SwSN
    end
```

#### Implementation Details

- Takes three inputs:
  1. Labels (frame-level phone labels)
  2. Network output (prediction)
  3. Log likelihoods

- Uses:
  - HMM state definitions
  - Reference word lattices
  - Gamma calculation to compute frame-level posteriors

- The node computes sequence-level criterion values (like MMI) by:
  1. Converting network outputs to posteriors using softmax
  2. Computing reference alignments from lattices
  3. Calculating sequence-level gradients

Sources:
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:439-687]()
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:447-456]()
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:459-462]()
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:558-597]()
[Source/SequenceTrainingLib/gammacalculation.h:34-37]()
[Source/SequenceTrainingLib/gammacalculation.h:87-251]()

### LatticeSequenceWithSoftmaxNode

This node extends the SequenceWithSoftmaxNode by using a newer deserializer for lattices. It inherits from SequenceWithSoftmaxNode and adds additional functionality for modern lattice handling.

```mermaid
flowchart TD
    subgraph "LatticeSequenceWithSoftmaxNode Extensions"
        LSN["LatticeSequenceWithSoftmaxNode"] --> 
        Config["Configuration Handling<br>From Files"]
        
        LSN --> PathHandling["Path Management<br>For models and lattices"]
        
        LSN --- SymListPath["m_symListPath<br>(Symbol list path)"]
        LSN --- PhonePath["m_phonePath<br>(Phone definitions)"]
        LSN --- StateListPath["m_stateListPath<br>(State list path)"]
        LSN --- TransProbPath["m_transProbPath<br>(Transition probs)"]
        LSN --- LatticeConfigPath["m_latticeConfigPath<br>(Lattice config)"]
    end
    
    subgraph "Inheritance Structure"
        SwSN["SequenceWithSoftmaxNode"] --> LSN
        NumInputs4["NumInputs<4>"] --> LSN
    end
```

#### Implementation Details

- Extends SequenceWithSoftmaxNode with a fourth input containing lattice information
- Adds configuration for loading model files:
  - Symbol list path
  - Phone definition path
  - State list path
  - Transition probability path
  - Lattice configuration path
- Implements automatic loading and initialization of HMM models and lattice configurations

Sources:
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:697-745]()
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:698-706]()
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:708-734]()

## Lattice Processing

Both sequence training nodes rely on lattice archives to represent possible word sequences. The system uses a proprietary lattice format implemented in `latticearchive.h`.

```mermaid
flowchart TD
    subgraph "Lattice System Components"
        lattice["lattice class<br>(One lattice in memory)"] --> 
        header["header_v1_v2<br>(Metadata)"]
        
        lattice --> nodeinfo["nodeinfo<br>(Nodes in lattice)"]
        lattice --> edgeinfo["edgeinfo<br>(Edges in lattice)"]
        lattice --> aligninfo["aligninfo<br>(Alignments)"]
        
        header --- numnode["numnodes: Number of nodes"]
        header --- numedge["numedges: Number of edges"]
        header --- framedur["frameduration: Time unit"]
        header --- numframe["numframes: Number of frames"]
    end
    
    subgraph "Lattice Operations"
        ForwardBackward["forwardbackward<br>(Computes posteriors)"] --> lattice
        BuildUnique["builduniquealignments<br>(Deduplicates alignments)"] --> lattice
    end
```

The lattice system implements:
- Storage for speech recognition word lattices
- Efficient representation of alternative hypotheses
- Forward-backward algorithm for computing posteriors
- Specialized alignment information for sequence training

Sources:
[Source/Common/Include/latticearchive.h:67-69]()
[Source/Common/Include/latticearchive.h:71-86]()
[Source/Common/Include/latticearchive.h:93-105]()
[Source/Common/Include/latticearchive.h:216-338]()

## Gamma Calculation for Sequence Training

The `GammaCalculation` class is a core component for sequence training nodes, handling the computation of frame-level posteriors for lattice-based training.

```mermaid
flowchart TD
    subgraph "GammaCalculation Components"
        GammaCalc["GammaCalculation<ElemType>"] -->
        calgammaformb["calgammaformb()<br>(Main calculation function)"]
        
        GammaCalc --> SetGammar["SetGammarCalculationParams()<br>(Configuration)"]
        GammaCalc --> doCTC["doCTC()<br>(CTC score calculation)"]
    end
    
    subgraph "Parameters"
        SeqGammarCalParam["SeqGammarCalParam"] --> GammaCalc
        SeqGammarCalParam --- amf["amf: Acoustic model factor"]
        SeqGammarCalParam --- lmf["lmf: Language model factor"]
        SeqGammarCalParam --- wp["wp: Word penalty"]
        SeqGammarCalParam --- bMMIfactor["bMMIfactor: Boosting factor"]
        SeqGammarCalParam --- sMBRmode["sMBRmode: MBR training mode"]
    end
    
    subgraph "Matrix Operations"
        CopyMatrix["Matrix copy operations<br>Between formats"] --> GammaCalc
        ParallelLattice["parallellattice<br>(GPU computation)"] --> GammaCalc
    end
```

The GammaCalculation class provides:
- Frame-level posterior calculation for sequence training
- Support for MMI and sMBR training criteria
- GPU acceleration for lattice computations
- Helper methods for CTC (Connectionist Temporal Classification) score calculation
- Conversion utilities between different matrix formats

Sources:
[Source/SequenceTrainingLib/gammacalculation.h:34-37]()
[Source/SequenceTrainingLib/gammacalculation.h:18-33]()
[Source/SequenceTrainingLib/gammacalculation.h:87-251]()
[Source/SequenceTrainingLib/gammacalculation.h:265-377]()

## Coming Soon: GMMLogLikelihoodNode

While currently commented out in the code with `#ifdef COMING_SOON`, the GMMLogLikelihoodNode is designed to calculate the log likelihood of a feature given parameters of a Gaussian mixture model (GMM) with shared diagonal variance.

```mermaid
flowchart TD
    subgraph "GMMLogLikelihoodNode Structure"
        GMMLLN["GMMLogLikelihoodNode<ElemType>"] -->
        FwdProp["ForwardProp<br>(Likelihood calculation)"]
        
        GMMLLN --> BckProp["BackpropTo<br>(Gradient calculation)"]
        
        FwdProp --> CalcMetrics["Calculates normed deviations<br>and likelihoods"]
        BckProp --> GradientUpdates["Updates gradients for<br>means, stddevs, priors"]
    end
    
    subgraph "Inputs"
        InputUP["unnormedPrior<br>(Input 0)"] --> GMMLLN
        InputMeans["means<br>(Input 1)"] --> GMMLLN
        InputLogStdDevs["logStdDevs<br>(Input 2)"] --> GMMLLN
        InputFeatures["features<br>(Input 3)"] --> GMMLLN
    end
    
    subgraph "Intermediate Calculations"
        GMMLLN --- Prior["m_prior<br>(Normalized weights)"]
        GMMLLN --- NormedDev["m_normedDeviation<br>(Normalized distances)"]
        GMMLLN --- StdDev["m_stddev<br>(Standard deviations)"]
        GMMLLN --- Posterior["m_posterior<br>(Component posteriors)"]
    end
```

This node will implement:
- GMM log likelihood computation for features
- Forward and backward passes for GMM parameter estimation
- Distance calculation between features and Gaussian components
- Posterior computation for mixture components

The commented code shows a detailed implementation of both forward and backward passes, with careful handling of vector operations for efficiency.

Sources:
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:72-436]() (commented out)
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:84-85]()
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:97-153]()
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:252-359]()

## Summary

Special Purpose Nodes in CNTK provide specialized functionality beyond standard neural network operations:

| Node Type | Purpose | Key Features |
|-----------|---------|--------------|
| TraceNode | Debugging | Logs values/gradients during computation |
| SequenceWithSoftmaxNode | Sequence Training | Word-lattice based training criterion |
| LatticeSequenceWithSoftmaxNode | Enhanced Sequence Training | Uses newer deserializer with improved configuration |
| GMMLogLikelihoodNode | GMM Computation | Calculates GMM log likelihood (coming soon) |

These nodes extend CNTK's capabilities for specialized tasks, particularly in the areas of debugging and sequence-based training for speech recognition and similar applications. They integrate with CNTK's core computational architecture while providing task-specific functionality.

Sources:
[Source/ComputationNetworkLib/SpecialPurposeNodes.h:25-26]()