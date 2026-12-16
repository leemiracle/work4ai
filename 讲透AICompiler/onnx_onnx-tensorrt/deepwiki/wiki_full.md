# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Changelog.md](docs/Changelog.md)

</details>



## Purpose and Scope

ONNX-TensorRT is a parser and runtime backend that enables ONNX (Open Neural Network Exchange) models to be executed efficiently using NVIDIA's TensorRT inference engine. This system serves as a bridge between the open standard ONNX format and NVIDIA's highly optimized TensorRT inference platform, allowing for high-performance model deployment on NVIDIA GPUs.

This overview introduces the ONNX-TensorRT system architecture, key components, and workflows. For detailed information about building and installing the system, see [Build and Installation](#3). For API usage, see [API Reference](#4).

Sources: [README.md:3-7]()

## System Architecture

The ONNX-TensorRT system consists of several key components that work together to convert ONNX models into optimized TensorRT engines.

```mermaid
flowchart TD
    subgraph "Input"
        ONNXModel["ONNX Model (.onnx)"]
    end

    subgraph "ONNX-TensorRT Core"
        Parser["NvOnnxParser\n(IParser Interface)"]
        ModelImporter["ModelImporter\n(Conversion Engine)"]
        ImporterContext["ImporterContext\n(Conversion State)"]
        OpImporters["ONNX Operator Importers"]
    end

    subgraph "Output"
        TRTNetwork["TensorRT Network"]
        TRTEngine["TensorRT Engine"]
    end

    ONNXModel -->|"parse()"| Parser
    Parser -->|"implements"| ModelImporter
    ModelImporter -->|"uses"| ImporterContext
    ModelImporter -->|"calls"| OpImporters
    OpImporters -->|"create"| TRTNetwork
    TRTNetwork -->|"build"| TRTEngine
```

**Key Components:**
1. **NvOnnxParser (IParser)**: Interface for parsing ONNX models
2. **ModelImporter**: Core implementation that handles the conversion logic
3. **ImporterContext**: Manages state during the conversion process
4. **Operator Importers**: Specialized handlers for each ONNX operator
5. **TensorRT Network/Engine**: The output of the conversion process, ready for inference

Sources: [README.md:5-7](), [README.md:111-114]()

## Conversion Process

The following diagram illustrates the data flow during ONNX model conversion to TensorRT:

```mermaid
flowchart LR
    ONNXModel["ONNX Model"] --> Parser["NvOnnxParser"]
    Parser --> ModelImporter["ModelImporter"]
    
    subgraph "Conversion Process"
        ModelImporter -->|"parseGraph()"| GraphNodes["ONNX Graph Nodes"]
        GraphNodes -->|"For each node"| NodeImport["parseNode()"]
        NodeImport -->|"Find importer"| OpImporters["Operator Importers"]
        OpImporters -->|"Create"| TRTLayers["TensorRT Layers"]
        
        ModelImporter -.->|"Manages"| ImportContext["ImporterContext"]
        ImportContext -.->|"Registers"| TensorMap["Tensor Map"]
        ImportContext -.->|"Manages"| Weights["ShapedWeights"]
    end
    
    TRTLayers --> TRTNetwork["TensorRT Network"]
    TRTNetwork --> TRTEngine["TensorRT Engine"]
    TRTEngine --> Inference["Optimized Inference"]
```

The process begins when an ONNX model is passed to the parser, which traverses the model's computational graph. For each node in the graph, the system identifies the appropriate operator importer to convert the ONNX operation into one or more TensorRT layers. The resulting TensorRT network is then built into an optimized engine for efficient inference.

Sources: [README.md:95-107]()

## Component Relationships

This diagram shows the class relationships between the main components:

```mermaid
classDiagram
    class IParser {
        <<interface>>
        +parse(model)
        +parseFromFile(path)
        +supportsModel()
        +supportsOperator()
        +getNbErrors()
        +getError()
    }
    
    class ModelImporter {
        -ImporterContext mImporterCtx
        -StringMap~NodeImporter~ _op_importers
        +parse(model)
        +parseFromFile(path)
        +parseGraph()
        +parseNode()
    }
    
    class ImporterContext {
        -INetworkDefinition* network
        -StringMap~TensorOrWeights~ mTensors
        -WeightsContext mWeightsContext
        +registerTensor()
        +registerLayer()
        +createNamedTempWeights()
    }
    
    class ShapedWeights {
        +DataType type
        +void* values
        +nvinfer1::Dims shape
        +size_bytes()
    }
    
    IParser <|-- ModelImporter : implements
    ModelImporter --> ImporterContext : contains
    ImporterContext --> ShapedWeights : manages
```

The `IParser` interface defines the public API, implemented by `ModelImporter` which contains the core conversion logic. `ImporterContext` manages the conversion state, including tensors and weights referenced during the process.

Sources: [README.md:111-114]()

## Usage Interfaces

ONNX-TensorRT provides both C++ and Python interfaces for integration into different workflows:

### C++ API

```cpp
// Example C++ usage
#include "NvOnnxParser.h"

// Create the TensorRT network and parser
auto builder = nvinfer1::createInferBuilder(logger);
const auto explicitBatch = 1U << static_cast<uint32_t>(nvinfer1::NetworkDefinitionCreationFlag::kEXPLICIT_BATCH);
auto network = builder->createNetworkV2(explicitBatch);
auto parser = nvonnxparser::createParser(*network, logger);

// Parse ONNX model
parser->parseFromFile("model.onnx", 1);

// Build TensorRT engine
auto config = builder->createBuilderConfig();
auto engine = builder->buildEngineWithConfig(*network, *config);
```

### Python API

```python
# Example Python usage
import onnx
import onnx_tensorrt.backend as backend
import numpy as np

model = onnx.load("model.onnx")
engine = backend.prepare(model, device='CUDA:0')
input_data = np.random.random(size=(1, 3, 224, 224)).astype(np.float32)
output_data = engine.run(input_data)[0]
```

Sources: [README.md:95-107](), [README.md:110-114]()

## Key Features

ONNX-TensorRT offers several important capabilities:

1. **Broad Operator Support**: Supports a wide range of ONNX operators (see [Operator Support](#2.2) for details)
2. **Multiple Data Types**: Supports various precision levels including FP32, FP16, INT8, INT4, and more
3. **Dynamic Shapes**: Enables flexible input dimensions for deployed models
4. **Plugin System**: Allows extension with custom operators
5. **Model Refitting**: Supports updating weights without rebuilding the entire engine (see [Model Refitting](#6))

Sources: [docs/Changelog.md:5-11](), [docs/Changelog.md:15-18](), [docs/Changelog.md:81-86]()

## Supported TensorRT Versions

The current branch of ONNX-TensorRT supports TensorRT 10.9. For previous versions of TensorRT, refer to their respective branches in the repository.

Sources: [README.md:17-21]()

## Build Requirements

ONNX-TensorRT requires the following dependencies:
- Protobuf >= 3.0.x
- TensorRT 10.9
- TensorRT 10.9 open source libraries
- CUDA Toolkit

For detailed build instructions, see [Build and Installation](#3).

Sources: [README.md:29-46]()

## Integration with ML Frameworks

```mermaid
flowchart LR
    subgraph "ML Frameworks"
        PyTorch["PyTorch"]
        TF["TensorFlow"]
        Others["Other Frameworks"]
    end
    
    subgraph "ONNX-TensorRT Pipeline"
        ONNXModel["ONNX Model"]
        Parser["ONNX-TensorRT Parser"]
        Engine["TensorRT Engine"]
    end
    
    PyTorch -->|"export"| ONNXModel
    TF -->|"export"| ONNXModel
    Others -->|"export"| ONNXModel
    
    ONNXModel -->|"parse"| Parser
    Parser -->|"build"| Engine
    Engine -->|"inference"| Deployment["GPU Inference"]
```

ONNX-TensorRT serves as a deployment pathway for models trained in various ML frameworks. Models from PyTorch, TensorFlow, and other frameworks can be exported to the ONNX format and then converted to TensorRT for optimized inference.

Sources: [README.md:5-7](), [README.md:130-132]()

## Related Systems

ONNX-TensorRT is part of the broader TensorRT ecosystem. Related systems include:

- **TensorRT Core**: The underlying inference engine that ONNX-TensorRT targets
- **ONNX**: The open format standard for representing machine learning models
- **Polygraphy**: A tool for running and debugging deep learning models with TensorRT
- **TensorRT Samples**: Example applications showing TensorRT usage patterns

For information about the specific components within ONNX-TensorRT, see [Architecture](#2).

Sources: [README.md:66-79]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ImporterContext.hpp](ImporterContext.hpp)
- [ModelImporter.cpp](ModelImporter.cpp)
- [ModelImporter.hpp](ModelImporter.hpp)
- [NvOnnxParser.h](NvOnnxParser.h)

</details>



This document provides a comprehensive overview of the ONNX-TensorRT architecture, explaining the main components and their interactions. ONNX-TensorRT is a parser library that enables the conversion of ONNX (Open Neural Network Exchange) models into optimized TensorRT engines for efficient inference on NVIDIA GPUs. 

For information about building and installing the library, see [Build and Installation](#3). For API reference details, see [API Reference](#4).

## High-Level System Architecture

The following diagram illustrates the high-level architecture of ONNX-TensorRT:

```mermaid
flowchart TB
    subgraph "External Inputs"
        ONNX["ONNX Model (.onnx)"]
        ML_Frameworks["ML Frameworks
        (PyTorch, TensorFlow)"]
    end

    subgraph "ONNX-TensorRT Core"
        direction LR
        Parser["NvOnnxParser
        (IParser Interface)"]
        ModelImporter["ModelImporter
        (Main Conversion Engine)"]
        ImporterContext["ImporterContext
        (Conversion State)"]
        OpImporters["ONNX Operator Importers"]
    end

    subgraph "TensorRT"
        Network["TensorRT Network Definition"]
        Engine["TensorRT Engine"]
        Runtime["TensorRT Runtime"]
    end

    ML_Frameworks -->|"Export"| ONNX
    ONNX -->|"Input"| Parser
    Parser -->|"Implements"| ModelImporter
    ModelImporter -->|"Manages"| ImporterContext
    ModelImporter -->|"Uses"| OpImporters
    ModelImporter -->|"Populates"| Network
    Network -->|"Build"| Engine
    Engine -->|"Execute"| Runtime
```

Sources: [NvOnnxParser.h:174-407](), [ModelImporter.hpp:27-146](), [ModelImporter.cpp:122-251]()

ONNX-TensorRT bridges the gap between ONNX models and TensorRT's optimized inference engine. The system takes ONNX models as input and produces TensorRT engine definitions that can be built into runtime engines for efficient inference.

## Core Components

### Parser Interface (NvOnnxParser)

The `NvOnnxParser` interface defines the API for parsing ONNX models into TensorRT network definitions. It is the primary entry point for applications using ONNX-TensorRT.

```mermaid
classDiagram
    class IParser {
        <<interface>>
        +parse(void* serialized_onnx_model, size_t size): bool
        +parseFromFile(const char* onnxModelFile, int verbosity): bool
        +supportsModel(void* model, size_t size, SubGraphCollection_t& collection): bool
        +parseWithWeightDescriptors(void* model, size_t size): bool
        +supportsOperator(const char* op_name): bool
        +getNbErrors(): int
        +getError(int index): IParserError*
        +clearErrors(): void
        +getLayerOutputTensor(char* name, int64_t i): ITensor*
    }

    class ModelImporter {
        -StringMap~NodeImporter~ _op_importers
        -ImporterContext mImporterCtx
        -std::list~ModelProto~ mONNXModels
        +parse(void* model, size_t size): bool
        +parseFromFile(const char* file, int verbosity): bool
        +supportsModel(void* model, size_t size, SubGraphCollection_t& collection): bool
        +parseWithWeightDescriptors(void* model, size_t size): bool
        +supportsOperator(const char* op_name): bool
        -importModel(ModelProto model): void
    }

    IParser <|-- ModelImporter : implements
```

Sources: [NvOnnxParser.h:183-407](), [ModelImporter.hpp:27-146]()

The `IParser` interface defines the contract that all ONNX parsers must follow, while `ModelImporter` is the concrete implementation that converts ONNX models to TensorRT networks.

### ModelImporter

The `ModelImporter` class is the core component responsible for converting ONNX models to TensorRT network definitions. It implements the `NvOnnxParser` interface and orchestrates the entire conversion process.

Key responsibilities include:
- Parsing ONNX model files or serialized models
- Converting ONNX graphs to TensorRT networks
- Mapping ONNX operators to TensorRT layers
- Handling errors during conversion
- Supporting model compatibility checks

The conversion process flows through several methods:

```mermaid
flowchart TD
    Parse["parse() / parseFromFile()"] --> ImportModel["importModel()"]
    ImportModel --> ImportInputs["importInputs()"]
    ImportModel --> ParseGraph["parseGraph()"]
    ParseGraph --> ParseNode["parseNode()"]
    ParseNode --> OpImporters["Operator Importers"]
    ImportModel --> MarkOutputs["Mark Network Outputs"]
```

Sources: [ModelImporter.cpp:480-890](), [ModelImporter.hpp:51-146]()

### ImporterContext

The `ImporterContext` class maintains the state during the conversion process. It serves as a central repository for all tensors, weights, and metadata needed during the conversion.

```mermaid
classDiagram
    class ImporterContext {
        -INetworkDefinition* mNetwork
        -WeightsContext mWeightsContext
        -StringMap~TensorOrWeights~ mTensors
        -StringMap~TensorLocation~ mTensorLocations
        -StringMap~float~ mTensorRangeMins
        -StringMap~float~ mTensorRangeMaxes
        -StringMap~DataType~ mLayerPrecisions
        +network(): INetworkDefinition*
        +getWeightsContext(): WeightsContext&
        +tensors(): StringMap~TensorOrWeights~&
        +registerTensor(TensorOrWeights tensor, string basename): void
        +registerLayer(ILayer* layer, string basename): void
        +createNamedTempWeights(DataType, Dims): ShapedWeights
    }
```

Sources: [ImporterContext.hpp:79-388]()

Key responsibilities of the `ImporterContext` include:
- Managing the network definition being built
- Registering tensors with their names
- Managing weights and their conversions
- Tracking tensor locations and dynamic ranges
- Providing error reporting capabilities
- Supporting nested scope for subgraphs

### Conversion Process

The ONNX-TensorRT conversion follows a structured process to transform ONNX models into TensorRT networks:

```mermaid
flowchart TB
    ONNX["ONNX Model"] --> Deserialize["Deserialize Model"]
    Deserialize --> ImportWeights["Import Initializers (Weights)"]
    ImportWeights --> ImportInputs["Import Network Inputs"]
    ImportInputs --> SortNodes["Topologically Sort Nodes"]
    SortNodes --> ConvertNodes["Convert Nodes to Layers"]
    ConvertNodes --> MarkOutputs["Mark Network Outputs"]

    subgraph "Node Conversion"
        GetInputs["Get Node Inputs"] --> FindImporter["Find Operator Importer"]
        FindImporter --> CallImporter["Call Operator Importer"]
        CallImporter --> RegisterOutputs["Register Node Outputs"]
    end

    ConvertNodes -.->|"For each node"| GetInputs
```

Sources: [ModelImporter.cpp:339-392](), [ModelImporter.cpp:123-290]()

The conversion process begins with deserializing the ONNX model, importing weights and inputs, and then converting each node in topological order. Each node is processed by:

1. Finding the appropriate operator importer for the node's operation type
2. Collecting the node's inputs from previously registered tensors
3. Calling the operator importer to create TensorRT layers
4. Registering the node's outputs for use by subsequent nodes

## Operator Importers

Operator importers are functions that convert specific ONNX operators to TensorRT layers. Each importer handles a specific ONNX operator and creates the equivalent TensorRT representation.

```mermaid
classDiagram
    class NodeImporter {
        <<function>>
        +operator()(ImporterContext* ctx, NodeProto node, size_t nodeIdx, vector~TensorOrWeights~ inputs): vector~TensorOrWeights~
    }

    class OpStaticErrorChecker {
        <<function>>
        +operator()(ImporterContext* ctx, NodeProto node, vector~Status~ errors, size_t nodeIdx): void
    }
```

Sources: [ImporterContext.hpp:391-397](), [ModelImporter.cpp:134-189]()

The system uses a registry of operator importers, mapping ONNX operator names to their corresponding importer functions. When an ONNX node is encountered, the system looks up the appropriate importer in this registry and calls it to convert the node.

If an operator is not directly supported, the system tries to handle it through the plugin system.

## Plugin System

The plugin system extends ONNX-TensorRT to support custom operators not natively supported by TensorRT.

```mermaid
flowchart LR
    ONNX["ONNX Node"] --> OpLookup{"Operator\nSupported?"}
    OpLookup -->|"Yes"| StandardImport["Standard Importer"]
    OpLookup -->|"No"| PluginCheck{"Plugin\nAvailable?"}
    PluginCheck -->|"Yes"| ImportPlugin["Plugin Importer"]
    PluginCheck -->|"No"| Error["Error: Unsupported Operator"]
    
    StandardImport --> TRTLayer["TensorRT Layer"]
    ImportPlugin --> TRTLayer
```

Sources: [ModelImporter.cpp:111-121](), [ModelImporter.cpp:167-188]()

The plugin system works by:
1. Checking if an operator is supported natively
2. If not, checking if a plugin is registered for the operator
3. If a plugin is available, using it to implement the operator
4. Otherwise, reporting an error

## Error Handling

ONNX-TensorRT implements robust error handling to report issues during parsing and conversion:

```mermaid
classDiagram
    class IParserError {
        <<interface>>
        +code(): ErrorCode
        +desc(): const char*
        +file(): const char*
        +line(): int
        +func(): const char*
        +node(): int
        +nodeName(): const char*
        +nodeOperator(): const char*
    }

    class Status {
        -ErrorCode mCode
        -string mDesc
        -string mFile
        -int mLine
        -string mFunc
        -int mNode
        -string mNodeName
        -string mNodeOperator
        +Status(ErrorCode code, string desc, string file, int line, string func)
        +Status(ErrorCode code, string desc, string file, int line, string func, NodeProto node, int nodeIndex)
    }

    IParserError <|-- Status : implements
```

Sources: [NvOnnxParser.h:121-171]()

Errors are collected during the parsing process and can be retrieved through the parser interface. Each error includes detailed information about the issue, including:
- Error code and description
- Source file, line, and function where the error occurred
- Node index and name where the error occurred
- Operation type of the failing node

## Component Relationships

The following diagram shows the relationships between the key components of ONNX-TensorRT:

```mermaid
classDiagram
    class IParser {
        <<interface>>
    }
    
    class ModelImporter {
        -ImporterContext mImporterCtx
        -StringMap~NodeImporter~ _op_importers
    }
    
    class ImporterContext {
        -INetworkDefinition* mNetwork
        -WeightsContext mWeightsContext
        -StringMap~TensorOrWeights~ mTensors
    }
    
    class WeightsContext {
        -vector~ShapedWeights~ mWeights
    }
    
    class ShapedWeights {
        +DataType type
        +void* values
        +Dims shape
    }
    
    class TensorOrWeights {
        -ITensor* mTensor
        -ShapedWeights mWeights
        -bool mIsTensor
    }
    
    class NodeImporter {
        <<function>>
    }
    
    IParser <|-- ModelImporter : implements
    ModelImporter *-- ImporterContext : contains
    ModelImporter o-- NodeImporter : uses
    ImporterContext *-- WeightsContext : contains
    ImporterContext o-- TensorOrWeights : manages
    WeightsContext o-- ShapedWeights : creates and manages
    TensorOrWeights o-- ShapedWeights : may contain
```

Sources: [ModelImporter.hpp:27-146](), [ImporterContext.hpp:79-388](), [NvOnnxParser.h:183-407]()

This diagram shows how the components are related and how they work together to convert ONNX models to TensorRT networks.

## Data Flow

The following diagram illustrates the data flow through the ONNX-TensorRT system:

```mermaid
flowchart LR
    ONNX[("ONNX Model\n(.onnx)")] --> Parser["NvOnnxParser"]
    Parser --> ModelImporter["ModelImporter"]
    ModelImporter --> ImporterContext["ImporterContext"]
    
    subgraph "Node Processing"
        ImporterContext -->|"Input Tensors"| OpImporters["Operator Importers"]
        OpImporters -->|"Output Tensors"| ImporterContext
    end
    
    ImporterContext -->|"Network Definition"| TensorRT["TensorRT Engine"]
```

Sources: [ModelImporter.cpp:339-392](), [ModelImporter.cpp:727-807]()

The data flows from the ONNX model through the parser to the TensorRT network definition. Each node's inputs are retrieved from the `ImporterContext`, processed by operator importers, and the resulting outputs are stored back in the context for use by subsequent nodes.

## Summary

The ONNX-TensorRT architecture provides a flexible and robust system for converting ONNX models to TensorRT engines. The key components work together to interpret ONNX models, convert operators to TensorRT layers, and build optimized inference engines.

The system's modular design allows for extensibility through the plugin system and provides comprehensive error handling to aid in debugging conversion issues.

For more detailed information about the specific components, see:
- [Model Importer](#2.1) for details on the core conversion process
- [Operator Support](#2.2) for information on supported ONNX operators
- [Shape and Weight Handling](#2.3) for details on tensor shape management
- [Plugin System](#2.5) for information on extending operator support

---

# Page: Model Importer

# Model Importer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ImporterContext.hpp](ImporterContext.hpp)
- [ModelImporter.cpp](ModelImporter.cpp)
- [ModelImporter.hpp](ModelImporter.hpp)
- [NvOnnxParser.h](NvOnnxParser.h)

</details>



The Model Importer is the core component of ONNX-TensorRT that handles the conversion of ONNX models into optimized TensorRT engine representations. It translates ONNX operators and graphs into TensorRT layers and networks while preserving computational semantics. This document details the internal architecture, operation flow, and key components of the Model Importer system.

For information about which specific ONNX operators are supported, see [Operator Support](#2.2). For details on how shapes and weights are processed during conversion, see [Shape and Weight Handling](#2.3).

## Overview

The Model Importer implements the `IParser` interface defined in the ONNX-TensorRT public API. It acts as the translation layer between ONNX's open format representation and TensorRT's optimized runtime format, handling:

1. Parsing of serialized ONNX models
2. Converting ONNX graphs to TensorRT network definitions
3. Mapping ONNX operators to TensorRT layers
4. Managing model weights and tensor shapes
5. Error detection and reporting

```mermaid
flowchart TB
    subgraph "External"
        ONNXModel["ONNX Model\n(.onnx file or memory)"]
    end
    
    subgraph "Model Importer System"
        Parser["NvOnnxParser\n(IParser interface)"]
        ModelImporter["ModelImporter\nClass"]
        ImporterContext["ImporterContext\n(Conversion State)"]
        OpImporters["Operator Importers\n(ONNX → TensorRT)"]
    end
    
    subgraph "Output"
        TRTNetwork["TensorRT Network\nDefinition"]
    end
    
    ONNXModel --> Parser
    Parser --> ModelImporter
    ModelImporter --> ImporterContext
    ModelImporter --> OpImporters
    OpImporters --> TRTNetwork
    ImporterContext --> TRTNetwork
```

Sources: [NvOnnxParser.h:183-407](), [ModelImporter.hpp:27-146]()

## Class Structure

The Model Importer system is built around a few key classes that work together to perform the ONNX to TensorRT conversion:

```mermaid
classDiagram
    class IParser {
        <<interface>>
        +parse()
        +parseFromFile()
        +supportsModel()
        +parseWithWeightDescriptors()
        +supportsOperator()
        +getNbErrors()
        +getError()
    }
    
    class ModelImporter {
        -ImporterContext mImporterCtx
        -StringMap~NodeImporter~ _op_importers
        -std::list~ModelProto~ mONNXModels
        +parse()
        +parseFromFile()
        +supportsModel()
        +importModel()
        +parseWithWeightDescriptors()
    }
    
    class ImporterContext {
        -INetworkDefinition* network
        -WeightsContext mWeightsContext
        -StringMap~TensorOrWeights~ mTensors
        +registerTensor()
        +network()
        +tensors()
        +getWeightsContext()
    }
    
    class NodeImporter {
        <<function>>
    }
    
    IParser <|-- ModelImporter : implements
    ModelImporter *-- ImporterContext : contains
    ModelImporter *-- NodeImporter : contains map of
```

Sources: [ModelImporter.hpp:27-146](), [ImporterContext.hpp:79-381](), [NvOnnxParser.h:183-407]()

### Key Classes and Their Responsibilities

1. **ModelImporter**
   - Implements the `IParser` interface
   - Orchestrates the conversion process
   - Manages ONNX model parsing and TensorRT network construction
   - Holds operator importers that handle specific ONNX operators

2. **ImporterContext**
   - Maintains the state during model conversion
   - Manages tensors, weights, and network references
   - Tracks name scopes and tensor registrations
   - Provides helper methods for weight creation and tensor lookup

3. **NodeImporter**
   - Function type that converts specific ONNX operator types to TensorRT layers
   - Stored in a map in ModelImporter, keyed by operator type name

Sources: [ModelImporter.hpp:27-146](), [ImporterContext.hpp:390-397]()

## Conversion Process

The Model Importer follows a structured process to convert an ONNX model into a TensorRT network:

```mermaid
flowchart TD
    Start["Parse Request"] --> LoadModel["Load ONNX Model"]
    LoadModel --> ImportWeights["Import Initializers/Weights"]
    ImportWeights --> ImportInputs["Process Model Inputs"]
    ImportInputs --> TopoSort["Topologically Sort Graph"]
    
    TopoSort --> ProcessNodes["Process Nodes in Order"]
    
    subgraph "For Each Node"
        CheckNode["Static Node Validation"] --> GetImporter["Find Appropriate\nOperator Importer"]
        GetImporter --> ConvertNode["Convert ONNX Node\nto TensorRT Layer(s)"]
        ConvertNode --> RegisterOutputs["Register Node Outputs"]
    end
    
    ProcessNodes --> ProcessNodes
    ProcessNodes --> MarkOutputs["Mark Network Outputs"]
    MarkOutputs --> Done["Conversion Complete"]
```

Sources: [ModelImporter.cpp:727-890](), [ModelImporter.cpp:339-392]()

### Main Processing Steps

1. **Model Loading and Initial Setup**
   - Parse the serialized ONNX model
   - Extract model metadata and opset versions
   - Register output names to ensure uniqueness

2. **Weight/Initializer Import**
   - Convert ONNX weights to TensorRT weights
   - Register them in the ImporterContext

3. **Input Processing**
   - Create input tensors in the TensorRT network
   - Set appropriate data types and dimensions
   - Handle dimension names (if present)

4. **Graph Processing**
   - Sort nodes topologically to ensure proper execution order
   - Process each node in sorted order

5. **Node Conversion**
   - Validate node structure (static checks)
   - Find the appropriate operator importer
   - Convert the node to one or more TensorRT layers
   - Register output tensors

6. **Output Marking**
   - Mark appropriate tensors as network outputs
   - Set correct output data types

Sources: [ModelImporter.cpp:727-806](), [ModelImporter.cpp:339-392](), [ModelImporter.cpp:123-290]()

## Node Parsing Mechanism

The conversion of individual ONNX nodes to TensorRT layers is a key aspect of the Model Importer. This process involves:

```mermaid
flowchart LR
    ONNXNode["ONNX Node"] --> GetInputs["Gather Node Inputs"]
    GetInputs --> FindImporter["Find Operator Importer"]
    
    subgraph "Operator Importer Selection"
        StandardOp["Built-in Operator"]
        LocalFunction["Local Function"]
        PluginOp["Plugin Operator"]
    end
    
    FindImporter --> StandardOp
    FindImporter --> LocalFunction
    FindImporter --> PluginOp
    
    StandardOp --> ConvertOp["Convert to TensorRT Layer(s)"]
    LocalFunction --> ConvertOp
    PluginOp --> ConvertOp
    
    ConvertOp --> RegisterOutput["Register Output Tensors"]
```

Sources: [ModelImporter.cpp:123-290]()

### Node Conversion Process Details

1. **Input Assembly**
   - Gather all input tensors/weights for the node
   - Handle optional inputs (represented as empty strings)

2. **Operator Importer Selection**
   - Check if a built-in importer exists for the operator type
   - If not, check if it's a local function or can be handled by plugins
   - Fall back to plugin importer if no other option exists

3. **Conversion Execution**
   - Call the selected importer function to convert the ONNX node
   - The importer creates TensorRT layers and connects them to inputs
   - Returns the resulting output tensors

4. **Output Registration**
   - Register the outputs with the ImporterContext
   - Set appropriate output names
   - Perform validation (e.g., checking for unsupported UINT8 intermediate tensors)

The `parseNode` function in `ModelImporter.cpp` implements this process:

```
parseNode(
    ImporterContext* ctx, 
    ::ONNX_NAMESPACE::NodeProto const& node, 
    size_t const nodeIdx, 
    bool deserializingINetwork)
```

Sources: [ModelImporter.cpp:123-290]()

## Error Handling and Support Checking

The Model Importer includes mechanisms for error detection, reporting, and model compatibility checking:

### Error Collection

Errors occurring during parsing are stored in a collection and can be retrieved through the API. The error information includes:
- Error code
- Description
- Source file and line
- Node information (if applicable)

### Model Support Checking

Before full parsing, users can check if a model is supported:

```mermaid
flowchart TB
    CheckSupport["supportsModel() or\nsupportsModelV2()"] --> ParseAttempt["Attempt Parsing"]
    ParseAttempt --> CollectErrors["Collect Errors"]
    CollectErrors --> IdentifySubgraphs["Identify Supported\nSubgraphs"]
    IdentifySubgraphs --> ReturnResult["Return Support Status\nand Subgraph Information"]
```

The Model Importer can identify partially supported models and return information about which subgraphs are supported, allowing for potential fallback strategies.

Sources: [ModelImporter.cpp:480-626](), [NvOnnxParser.h:227-406]()

## Public API

The Model Importer exposes its functionality through the `IParser` interface with these primary methods:

| Method | Description |
|--------|-------------|
| `parse` | Parse a serialized ONNX model into a TensorRT network |
| `parseFromFile` | Parse an ONNX model file into a TensorRT network |
| `parseWithWeightDescriptors` | Parse with special handling for weights |
| `supportsModel` | Check if a model is supported (deprecated) |
| `supportsModelV2` | Improved model support checking with subgraph information |
| `supportsOperator` | Check if a specific operator type is supported |
| `getLayerOutputTensor` | Get a reference to a specific layer's output tensor |
| `getNbErrors`/`getError` | Access parsing errors |

Sources: [NvOnnxParser.h:183-407](), [ModelImporter.hpp:57-145]()

## Operator Importer System

The Model Importer uses a registry of operator importers to handle different ONNX operators:

```mermaid
flowchart TB
    OnnxNode["ONNX Node"] --> OpType{"Operator Type"}
    
    OpType --> BuiltIn["Built-in Operator\n(getBuiltinOpImporterMap)"]
    OpType --> LocalFn["Local Function\n(ctx->localFunctions)"]
    OpType --> Plugin["Plugin Fallback\n(FallbackPluginImporter)"]
    
    BuiltIn --> TensorRTLayers["TensorRT Layers"]
    LocalFn --> TensorRTLayers
    Plugin --> TensorRTLayers
```

The `_op_importers` map in ModelImporter holds all supported operator importers. When an operator is not directly supported, the system can:

1. Check if it's a local function (custom operator defined in the model)
2. Try to handle it through the plugin system
3. Report it as unsupported if no option works

Sources: [ModelImporter.cpp:134-189](), [ModelImporter.hpp:32-33]()

## Practical Usage

The typical usage pattern for the Model Importer is:

1. Create a TensorRT network definition
2. Create an instance of the parser
3. Call the parse method
4. Check for errors
5. If successful, use the network definition to build a TensorRT engine

```cpp
// Sample usage pattern (not actual code):
nvinfer1::IBuilder* builder = /* create builder */;
nvinfer1::INetworkDefinition* network = /* create network */;
nvonnxparser::IParser* parser = nvonnxparser::createParser(*network, *logger);

// Parse from file or memory
bool success = parser->parseFromFile(onnxModelPath, verbosity);
// OR
bool success = parser->parse(serializedModel, modelSize);

// Check for errors
if (!success) {
    for (int i = 0; i < parser->getNbErrors(); ++i) {
        std::cout << parser->getError(i)->desc() << std::endl;
    }
}
```

Sources: [NvOnnxParser.h:499-511]()

## Summary

The Model Importer is the cornerstone of ONNX-TensorRT, transforming ONNX models into optimized TensorRT networks. Its architecture provides:

1. A structured conversion process from ONNX to TensorRT
2. Extensibility through operator importers and plugins
3. Error detection and detailed reporting
4. Support checking for compatibility assessment
5. Handling of weights, tensor shapes, and data types

The system is designed to maximize compatibility with ONNX models while leveraging TensorRT's performance optimizations.

---

# Page: Operator Support

# Operator Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/operators.md](docs/operators.md)
- [onnxOpImporters.cpp](onnxOpImporters.cpp)

</details>



This page documents which ONNX operators are supported in the ONNX-TensorRT converter, how operators are implemented, and constraints that might affect your model conversion. For information about extending TensorRT with operators not natively supported, see [Plugin System](#2.5).

## Supported ONNX Operators and Data Types

ONNX-TensorRT supports operators from ONNX opset 9 to opset 22. The following data types are supported:

- FLOAT32, FLOAT16, BFLOAT16
- FP8, FP4
- INT32, INT64, INT8, INT4
- UINT8, BOOL

Notable limitations:
- DOUBLE has limited support - TensorRT attempts to cast DOUBLE to FLOAT, clamping values to ±FLT_MAX if necessary
- INT8, INT4, FP8, and FP4 are treated as "Quantized Types" with support only through quantization from higher-precision floating-point types
- UINT8 is only supported as network input or output tensor types

Sources: [docs/operators.md:5-13]()

## Operator Conversion Architecture

The ONNX-TensorRT system uses a registry of operator importers to convert ONNX operators to TensorRT layers. Each supported operator has a corresponding importer function.

```mermaid
graph TD
    ONNXModel["ONNX Model"] --> Parser["NvOnnxParser"]
    Parser --> ModelImporter["ModelImporter"]
    ModelImporter --> OpImporterMap["getBuiltinOpImporterMap()"]
    OpImporterMap --> |"Lookup by operator name"| OpImporter["Operator Importer Function"]
    OpImporter --> |"Creates"| TRTLayer["TensorRT Layer"]
    TRTLayer --> TRTNetwork["TensorRT Network"]
```

The key components of this architecture are:

1. **Operator Importer Map**: A registry mapping ONNX operator names to their import functions
2. **Operator Importer Functions**: Functions that convert specific ONNX operators to TensorRT layers
3. **Helper Functions**: Utilities for common conversion patterns (elementwise, unary, pooling, etc.)

Sources: [onnxOpImporters.cpp:38-42](), [onnxOpImporters.cpp:117-122]()

## Operator Registration Mechanism

Operators are registered using the `DEFINE_BUILTIN_OP_IMPORTER` macro, which declares, registers, and implements the conversion function:

```mermaid
classDiagram
    class StringMap~NodeImporter~ {
        +insert(op, importer)
    }
    
    class registerBuiltinOpImporter {
        +register(opName, importerFunction)
    }
    
    class DEFINE_BUILTIN_OP_IMPORTER {
        +declare function
        +register function
        +implement function
    }
    
    class NodeImporter {
        <<function>>
        +import(ctx, node, nodeIdx, inputs): NodeOutputs
    }
    
    DEFINE_BUILTIN_OP_IMPORTER --> registerBuiltinOpImporter: uses
    registerBuiltinOpImporter --> StringMap~NodeImporter~: inserts into
    NodeImporter --> StringMap~NodeImporter~: stored in
```

Example of an operator implementation:

```cpp
DEFINE_BUILTIN_OP_IMPORTER(Add)
{
    return elementwiseHelper(ctx, node, nodeIdx, inputs, nvinfer1::ElementWiseOperation::kSUM);
}
```

This registers the `Add` operator and implements it by using the `elementwiseHelper` function to convert it to a TensorRT elementwise operation of type `kSUM`.

Sources: [onnxOpImporters.cpp:64-74](), [onnxOpImporters.cpp:183-186]()

## Operator Implementation Categories

ONNX operators fall into several implementation patterns in ONNX-TensorRT:

```mermaid
graph TD
    ONNXOp["ONNX Operator"] --> Supported{"Implementation Type"}
    Supported -->|"Direct Mapping"| DirectLayer["Direct TensorRT Layer\ne.g., Conv, MatMul"]
    Supported -->|"Helper Function"| HelperFunction["Common Helper\ne.g., Add, Abs, Pooling"]
    Supported -->|"Complex Logic"| ComplexImpl["Complex Implementation\ne.g., LSTM, Loop, If"]
    Supported -->|"Not Supported"| Unsupported["Unsupported Operator"]
    Unsupported --> Plugins["Plugin System\n(Custom Implementation)"]
```

### Simple Helper-Based Implementations

Many operators use common helper functions that simplify their implementation:

| Helper Function | ONNX Operators | Implementation |
|-----------------|----------------|----------------|
| `unaryHelper` | Abs, Acos, Exp, Log, etc. | Convert to TensorRT unary layer |
| `elementwiseHelper` | Add, Mul, Div, Sub, etc. | Convert to TensorRT elementwise layer |
| `poolingHelper` | MaxPool, AveragePool | Convert to TensorRT pooling layer |
| `activationHelper` | Relu, Sigmoid, Tanh, etc. | Convert to TensorRT activation layer |

For example, the `Abs` operator:

```cpp
DEFINE_BUILTIN_OP_IMPORTER(Abs)
{
    return unaryHelper(ctx, node, nodeIdx, inputs.at(0), nvinfer1::UnaryOperation::kABS);
}
```

Sources: [onnxOpImporters.cpp:143-146](), [onnxOpImporters.cpp:183-186](), [onnxOpImporters.cpp:198-201]()

### Complex Operator Implementations

Complex operators like `Conv`, `LSTM`, or `Loop` have more elaborate implementations that handle multiple inputs, attributes, and TensorRT layer configurations.

For example, the `Conv` operator (simplified):

```cpp
DEFINE_BUILTIN_OP_IMPORTER(Conv)
{
    // Extract tensor and weights
    nvinfer1::ITensor* tensor = &convertToTensor(inputs.at(0), ctx);
    auto kernelWeights = inputs.at(1).weights();
    
    // Process dimensions and attributes
    OnnxAttrs attrs(node, ctx);
    int32_t ngroup = attrs.get("group", 1);
    
    // Create and configure the convolution layer
    nvinfer1::IConvolutionLayer* layer = ctx->network()->addConvolutionNd(
        *tensor, noutput, kernelSize, kernelWeights, biasWeights);
    layer->setStrideNd(strides);
    layer->setPaddingMode(paddingMode);
    // ...
    
    return {{layer->getOutput(0)}};
}
```

Sources: [onnxOpImporters.cpp:834-960]()

## Operator Support Matrix

ONNX-TensorRT provides a comprehensive support matrix of all ONNX operators. Here's a sample:

| Operator | Supported | Supported Types | Restrictions |
|----------|-----------|----------------|--------------|
| Abs | Y | FP32, FP16, BF16, INT32, INT64 | |
| Add | Y | FP32, FP16, BF16, INT32, INT64 | |
| AveragePool | Y | FP32, FP16, BF16 | 2D or 3D Pooling only. `dilations` must be empty or all ones |
| Conv | Y | FP32, FP16, BF16 | |
| DequantizeLinear | Y | INT8, FP8, FP4, INT4 | `x_zero_point` must be zero |
| LSTM | Y | FP32, FP16, BF16 | For bidirectional LSTMs, activation functions must be the same for forward and reverse passes |
| Loop | Y | FP32, FP16, BF16, INT32, INT64, BOOL | Scan output length cannot be dynamic |
| QuantizeLinear | Y | FP32, FP16, BF16 | `y_zero_point` must be 0 |

For the complete and current list, refer to the operators documentation in the repository.

Sources: [docs/operators.md:15-215]()

## Special Operator Handling

Several operator types have special handling in ONNX-TensorRT:

1. **Quantization Operators**: `QuantizeLinear` and `DequantizeLinear` have additional implementation paths for different numerical precisions like FP8 and INT4

```mermaid
graph TD
    QuantOp["QuantizeLinear/DequantizeLinear"] --> CheckImpl{"Implementation Path"}
    CheckImpl -->|"Standard path"| Standard["Standard INT8 Quantization"]
    CheckImpl -->|"Custom path"| Custom["Custom Type Quantization\n(FP8, INT4, etc.)"]
    Custom --> QuantDequantLinearHelper["QuantDequantLinearHelper\n(isCustomOp=true)"]
    Standard --> QuantDequantLinearHelper["QuantDequantLinearHelper\n(isCustomOp=false)"]
```

2. **Control Flow Operators**: `If`, `Loop`, and `Scan` require special handling of subgraphs and recurrent structures
3. **Recurrent Neural Networks**: `LSTM`, `GRU`, and `RNN` operations have complex implementations with multiple activation functions and bidirectional support

Sources: [onnxOpImporters.cpp:1388-1708](), [onnxOpImporters.cpp:2288-2412](), [onnxOpImporters.cpp:2414-2729]()

## Handling Unsupported Operators

When encountering an unsupported operator, you have several options:

1. **TensorRT Plugin System**: Implement custom operators using the TensorRT plugin API (see [Plugin System](#2.5))
2. **Model Modification**: Rewrite the model to use only supported operators
3. **Constant Folding**: Apply techniques like Polygraphy's constant folding to pre-compute parts of the graph

The system also has helper code for special handling of specific unsupported operations:

```cpp
bool onlySupportInt32TRTPlugin(std::string const& pluginName)
{
    // TRT plugins that don't support INT64 as inputs, but support INT32.
    static std::vector<std::string> const names = {
        "CustomQKVToContextPluginDynamic",
        "EfficientNMS_TRT",
        // ...
    };
    return std::find(names.begin(), names.end(), pluginName) != names.end();
}
```

Sources: [onnxOpImporters.cpp:124-141](), [onnxOpImporters.cpp:104-115]()

## Operator Implementation Check

To check if a specific operator is supported at runtime, use the `supportsOperator` method in the `IParser` interface:

```cpp
bool supportsOperator(const char* opName) const;
```

This allows applications to programmatically verify operator support before attempting conversion.

For more details on the implementation of specific operators, refer to the operator importers in the codebase. Each operator has a dedicated importer function that handles its conversion to TensorRT.

---

# Page: Shape and Weight Handling

# Shape and Weight Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ModelRefitter.hpp](ModelRefitter.hpp)
- [ShapeTensor.cpp](ShapeTensor.cpp)
- [ShapeTensor.hpp](ShapeTensor.hpp)
- [ShapedWeights.cpp](ShapedWeights.cpp)
- [ShapedWeights.hpp](ShapedWeights.hpp)
- [WeightsContext.cpp](WeightsContext.cpp)
- [WeightsContext.hpp](WeightsContext.hpp)

</details>



This page documents how ONNX-TensorRT processes tensor shapes and network weights during the conversion from ONNX models to TensorRT engines. For information about the core Model Importer process, see [Model Importer](#2.1), and for information about updating weights in existing engines, see [Model Refitting](#6).

## Overview

Shape and weight handling are two critical components of the ONNX-TensorRT conversion pipeline. The converter must accurately interpret ONNX tensor dimensions and efficiently manage weight data during the conversion process. This involves multiple challenges:

1. Handling dynamic shapes where dimensions are not known until runtime
2. Converting between different data type representations
3. Managing memory for weight data
4. Processing weights from external files
5. Supporting shape-related operations

The system uses two primary abstractions to handle these challenges:
- `ShapeTensor`: Represents tensor shapes during the conversion process
- `ShapedWeights`: Encapsulates weight data with associated shape information

```mermaid
graph TD
    subgraph "Shape and Weight Handling Components"
        ShapeTensor["ShapeTensor<br>Shape representation & operations"]
        ShapedWeights["ShapedWeights<br>Weight with shape information"]
        WeightsContext["WeightsContext<br>Weight management & conversion"]
        ModelRefitter["ModelRefitter<br>Updates engine weights"]
    end

    subgraph "Related Components"
        ModelImporter["ModelImporter<br>Main conversion engine"]
        ImporterContext["ImporterContext<br>Conversion state"]
        OpImporters["ONNX Op Importers<br>Individual operators"]
    end

    ModelImporter -->|Uses| ShapeTensor
    ModelImporter -->|Uses| ShapedWeights
    ImporterContext -->|Contains| WeightsContext
    OpImporters -->|Use| ShapeTensor
    OpImporters -->|Use| ShapedWeights
    ModelRefitter -->|Uses| WeightsContext
    WeightsContext -->|Creates| ShapedWeights
```

Sources: [ShapeTensor.hpp:1-264](), [ShapedWeights.hpp:1-64](), [WeightsContext.hpp:1-128](), [ModelRefitter.hpp:1-109]()

## Shape Representation

The `ShapeTensor` class is the central abstraction for handling tensor shapes in ONNX-TensorRT. It can represent both static shapes (known at conversion time) and dynamic shapes (determined at runtime).

### Key Properties of ShapeTensor

`ShapeTensor` has several important characteristics:
- Represents 0D (scalar) or 1D (vector) tensors of int64_t values
- Can hold both known values (for static shapes) and unknown values (for dynamic shapes)
- Provides operations for shape manipulation (add, multiply, concatenate, etc.)
- Bridges between TensorRT's static dimension representation and ONNX's dynamic shape capabilities

```mermaid
classDiagram
    class ShapeTensor {
        -int8_t mDepth
        -bool mAllValuesKnown
        -int8_t mRank
        -int32_t mSize
        -ITensor* mTensor
        -vector~int64_t~ mValues
        -bool mIsFloat
        +rankKnown() bool
        +rank() int32_t
        +sizeKnown() bool
        +size() int32_t
        +allValuesKnown() bool
        +isEmpty() bool
        +tensor(ctx) ITensor&
        +valueKnown(k) bool
        +operator[](k) int64_t
    }
    
    class ShapeTensorOperations {
        <<interface>>
        +add(ctx, x, y) ShapeTensor
        +sub(ctx, x, y) ShapeTensor
        +mul(ctx, x, y) ShapeTensor
        +concat(ctx, x, y) ShapeTensor
        +gather(ctx, data, indices) ShapeTensor
        +shapeOf(tensor) ShapeTensor
        +broadcast(ctx, x, y) ShapeTensor
    }
    
    ShapeTensor <|-- ShapeTensorOperations : implements
```

Sources: [ShapeTensor.hpp:19-157](), [ShapeTensor.cpp:15-146]()

### Shape Operations

ONNX-TensorRT provides a wide range of operations for manipulating shapes:

| Operation | Description | Implementation |
|-----------|-------------|----------------|
| add | Elementwise addition | [ShapeTensor.cpp:285-288]() |
| sub | Elementwise subtraction | [ShapeTensor.cpp:290-293]() |
| mul | Elementwise multiplication | [ShapeTensor.cpp:295-298]() |
| min/max | Elementwise min/max | [ShapeTensor.cpp:300-310]() |
| concat | Concatenation of tensors | [ShapeTensor.cpp:339-364]() |
| gather | Select elements from tensor | [ShapeTensor.cpp:366-384]() |
| shapeOf | Get shape of a tensor | [ShapeTensor.cpp:402-430]() |
| broadcast | Broadcast compatible shapes | [ShapeTensor.cpp:320-326]() |

These operations are used extensively by the Model Importer and operator importers to handle shape-related calculations during the conversion process.

Sources: [ShapeTensor.cpp:242-384]()

### Dynamic Shape Handling

One of the key capabilities of `ShapeTensor` is handling shapes that are not fully known at conversion time:

```mermaid
flowchart TD
    subgraph "Shape Handling Flow"
        direction LR
        Start["ONNX Shape"] --> IsStatic{"All dimensions\nknown?"}
        
        IsStatic -->|"Yes"| StaticPath["Create ShapeTensor\nwith known values"]
        IsStatic -->|"No"| DynamicPath["Create ShapeTensor\nwith ITensor reference"]
        
        StaticPath --> ShapeOps["Apply shape operations\n(add, mul, etc.)"]
        DynamicPath --> ShapeOps
        
        ShapeOps --> IsTRTLayer{"Used in TensorRT\nlayer?"}
        
        IsTRTLayer -->|"Yes"| LayerPath["Add shape as\nTensorRT layer input"]
        IsTRTLayer -->|"No"| DimPath["Convert to\nTensorRT Dims"]
    end
```

When dimensions are known at conversion time, they're stored directly in the `ShapeTensor`. For dynamic dimensions, the `ShapeTensor` tracks an `ITensor` reference, which will be computed at runtime by TensorRT.

Sources: [ShapeTensor.cpp:171-203](), [ShapeTensor.cpp:464-486]()

## Weight Representation and Management

ONNX-TensorRT provides mechanisms to efficiently handle model weights during conversion.

### ShapedWeights

The `ShapedWeights` class encapsulates weight data with shape information:

```mermaid
classDiagram
    class ShapedWeights {
        +DataType type
        +void* values
        +nvinfer1::Dims shape
        +const char* name
        +count() size_t
        +size_bytes() size_t
        +getName() const char*
        +setName(name) void
        +operator bool() bool
        +operator nvinfer1::Weights() 
        +at(index) T&
    }
```

Key features of `ShapedWeights`:
- Stores raw weight data with its shape and data type
- Provides methods to access weight elements
- Can be directly converted to TensorRT's `Weights` format
- Tracks the weight's name for debugging and reference

Sources: [ShapedWeights.hpp:13-59](), [ShapedWeights.cpp:14-76]()

### WeightsContext

The `WeightsContext` class manages weight data throughout the conversion process:

```mermaid
flowchart TD
    subgraph "ONNX Weight Conversion Process"
        ONNXWeight["ONNX TensorProto"] --> CheckLocation{"Data\nLocation?"}
        
        CheckLocation -->|"Internal"| Internal["Parse from\nTensorProto"]
        CheckLocation -->|"External"| External["Read from\nexternal file"]
        
        External --> TypeConversion
        Internal --> TypeConversion["Convert data types\nif needed"]
        
        TypeConversion --> CreateWeights["Create ShapedWeights\nwith correct type"]
        
        CreateWeights --> ManageMemory["Store in WeightsContext\nmemory management"]
    end
```

Key responsibilities of `WeightsContext`:
1. Converting ONNX weights to TensorRT format
2. Managing memory for weight data (creating and destroying)
3. Handling external weights (stored in separate files)
4. Converting between different data types (e.g., UINT8 to INT32, DOUBLE to FLOAT)

Sources: [WeightsContext.hpp:20-127](), [WeightsContext.cpp:14-467]()

### Data Type Conversion

During conversion, `WeightsContext` handles necessary data type conversions:

| Source Type | Target Type | Method |
|-------------|-------------|--------|
| UINT8 | INT32 | [WeightsContext.cpp:23-34]() |
| DOUBLE | FLOAT | [WeightsContext.cpp:36-66]() |
| INT32 (packed) | Various | [WeightsContext.cpp:68-78]() |
| FP16/BF16 | FP32 | [WeightsContext.hpp:118-125]() |

These conversions ensure compatibility with TensorRT's supported data types.

Sources: [WeightsContext.cpp:14-467]()

### External Weight Handling

ONNX models can store large weights in external files. `WeightsContext` provides functionality to load these external weights:

```mermaid
flowchart LR
    subgraph "External Weight Processing"
        ONNXModel["ONNX Model"] --> ExternalRef["External Weight\nReference"]
        ExternalRef --> ReadMetadata["Read location,\noffset, length"]
        ReadMetadata --> NormalizePath["Normalize file path"]
        NormalizePath --> ReadFile["Read data\nfrom file"]
        ReadFile --> ConvertData["Convert data\nif needed"]
        ConvertData --> CreateWeights["Create\nShapedWeights"]
    end
```

The process involves:
1. Reading metadata about the external weight (file path, offset, length)
2. Normalizing the file path (relative to the ONNX model location)
3. Reading the weight data from the file
4. Converting the data if necessary
5. Creating a `ShapedWeights` object with the loaded data

Sources: [WeightsContext.cpp:136-190](), [WeightsContext.cpp:217-303]()

## Integration with Model Conversion

Shape and weight handling are tightly integrated with the overall ONNX to TensorRT conversion process.

### ImporterContext Integration

The `ImporterContext` class contains a `WeightsContext` instance that manages all weights during conversion:

```mermaid
classDiagram
    class ImporterContext {
        -INetworkDefinition* network
        -StringMap~TensorOrWeights~ mTensors
        -WeightsContext mWeightsContext
        +registerTensor()
        +registerLayer()
        +createNamedTempWeights()
    }
    
    class WeightsContext {
        -vector~BufferPtr~ mWeightBuffers
        -string mOnnxFileLocation
        +convertOnnxWeights()
        +createTempWeights()
        +getFP32Values()
    }
    
    ImporterContext --> WeightsContext : contains
```

The `ImporterContext` uses `WeightsContext` to:
1. Create temporary weights for intermediate operations
2. Convert ONNX weights to TensorRT format
3. Manage memory for weight data

Sources: [WeightsContext.hpp:20-127]()

### Shape Transformations in Network Building

The `ShapeTensor` class provides methods for adding shape-related layers to the TensorRT network:

| Method | Description | Implementation |
|--------|-------------|----------------|
| addShuffle | Add reshape operation | [ShapeTensor.cpp:518-534]() |
| addSlice | Extract parts of a tensor | [ShapeTensor.cpp:536-549]() |
| addFill | Create tensor with constant values | [ShapeTensor.cpp:551-559]() |
| reshape | Apply reshape to tensor | [ShapeTensor.cpp:508-516]() |

These methods are used by operator importers to handle dynamic shapes and shape-related operations.

Sources: [ShapeTensor.cpp:508-559]()

## Model Refitting

The `ModelRefitter` class allows updating weights in an existing TensorRT engine without rebuilding it. It uses `WeightsContext` to handle weight data during the refitting process.

Key features:
- Updates weights in place without rebuilding the entire engine
- Handles conversion of ONNX weights to TensorRT format
- Uses `WeightsContext` for memory management
- Supports batch normalization weight updates

For more details about model refitting, see [Model Refitting](#6).

Sources: [ModelRefitter.hpp:31-107]()

## Weight Data Lifecycle

The lifecycle of weight data in ONNX-TensorRT is managed as follows:

```mermaid
flowchart TD
    subgraph "Weight Data Lifecycle"
        ONNXModel["ONNX Model"] --> LoadWeights["Load weights\nvia WeightsContext"]
        LoadWeights --> Convert["Convert to\nShapedWeights"]
        Convert --> UseInNetwork["Use in TensorRT\nnetwork definition"]
        UseInNetwork --> Serialize["Serialize TensorRT\nengine"]
        
        ExternalModel["ONNX Model\nwith external weights"] --> ReadExternal["Read external\nweights from files"]
        ReadExternal --> Convert
        
        RefitModel["Existing TensorRT\nengine"] --> LoadNewWeights["Load new weights\nvia ModelRefitter"]
        LoadNewWeights --> UpdateEngine["Update weights\nin engine"]
    end
```

The `WeightsContext` ensures weight data remains valid throughout the conversion process by managing memory allocation and deallocation.

Sources: [WeightsContext.cpp:193-467](), [ShapedWeights.cpp:14-76]()

## Common Operations and Patterns

The shape and weight handling system provides common patterns for converting ONNX operations to TensorRT:

### Shape Inference and Manipulation

Many ONNX operators require shape inference and manipulation. The `ShapeTensor` class provides a unified interface for these operations:

```
// Example sequence for shape manipulation:
ShapeTensor inputShape = shapeOf(input);                // Get input shape
ShapeTensor outputShape = add(ctx, inputShape, offset); // Modify shape
ITensor& output = reshape(ctx, data, outputShape);      // Apply new shape
```

### Weight Tensor Conversion

Converting ONNX weight tensors to TensorRT involves:

```
// Example sequence:
bool success = ctx->weightsContext.convertOnnxWeights(onnxTensor, &weights);
if (!success) {
    return false;
}
// Use weights in TensorRT layer
```

These patterns are used consistently throughout the operator importers.

Sources: [ShapeTensor.cpp:171-203](), [WeightsContext.cpp:195-467]()

## Summary

The shape and weight handling system in ONNX-TensorRT provides a robust framework for:
1. Representing and manipulating tensor shapes during conversion
2. Managing weight data efficiently
3. Supporting dynamic shapes in TensorRT
4. Converting between different data representations
5. Handling external weight files

These components work together to ensure accurate and efficient conversion from ONNX models to TensorRT engines, with support for both static and dynamic scenarios.

---

# Page: Utilities and Helper Functions

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ConditionalHelpers.cpp](ConditionalHelpers.cpp)
- [ConditionalHelpers.hpp](ConditionalHelpers.hpp)
- [Status.hpp](Status.hpp)
- [importerUtils.cpp](importerUtils.cpp)
- [importerUtils.hpp](importerUtils.hpp)
- [onnxOpCheckers.cpp](onnxOpCheckers.cpp)

</details>



This document details the support functions and utilities that enable the ONNX-TensorRT conversion process. These utilities handle common operations like tensor manipulation, type conversions, error handling, and operator-specific helpers that simplify the implementation of ONNX operators in TensorRT.

## Overview of Utility Categories

The ONNX-TensorRT codebase includes numerous utilities that support the core model conversion process. These utilities can be categorized based on their functionality:

```mermaid
graph TD
    subgraph "Utility Function Categories"
        TensorOps["Tensor Operations"]
        TypeConv["Type Conversions"]
        ErrorHandling["Error Handling"]
        OpHelpers["Operator Helpers"]
        PluginUtils["Plugin Utilities"]
        MathUtils["Mathematical Utilities"]
        ControlFlow["Control Flow Helpers"]
        Misc["Miscellaneous Utilities"]
    end
    
    Core["Core Model Conversion"]
    Core --> TensorOps
    Core --> TypeConv
    Core --> ErrorHandling
    Core --> OpHelpers
    Core --> PluginUtils
    Core --> MathUtils
    Core --> ControlFlow
    Core --> Misc
    
    TensorOps --> |"Examples"| TensorExamples["reshape, flatten,\nbroadcast, squeeze"]
    TypeConv --> |"Examples"| TypeExamples["convertDtype,\ncastHelper"]
    ErrorHandling --> |"Examples"| ErrorExamples["Status class,\nN_CHECK macro"]
    OpHelpers --> |"Examples"| OpExamples["activationHelper,\nelementwiseHelper"]
    PluginUtils --> |"Examples"| PluginExamples["createPlugin,\nimportPluginCreator"]
    MathUtils --> |"Examples"| MathExamples["calculateBias,\ndivCeil"]
    ControlFlow --> |"Examples"| ControlExamples["importSubgraph,\naddConditionalInputLayer"]
    Misc --> |"Examples"| MiscExamples["NameScope,\ngetNodeName"]
```

Sources: [importerUtils.hpp:1-520](), [Status.hpp:1-357](), [ConditionalHelpers.hpp:1-44]()

## Error Handling and Logging

The ONNX-TensorRT converter provides a robust error handling framework through the `Status` class and a set of macros.

### Status Class

The `Status` class encapsulates error information including:
- Error code
- Error description
- Source file and line number
- Node information

```mermaid
classDiagram
    class Status {
        -ErrorCode _code
        -string _desc
        -string _file
        -int _line
        -string _func
        -int _node
        -string _nodeName
        -string _nodeOperator
        +static Status success()
        +Status()
        +bool is_error()
        +bool is_success()
        +ErrorCode code()
        +char* desc()
    }
    
    class ValueOrStatus~T~ {
        -bool _is_error
        -T _value
        -Status _error
        +ValueOrStatus(T value)
        +ValueOrStatus(Status error)
        +bool is_error()
        +T value()
        +Status error()
    }
    
    Status <-- ValueOrStatus : uses
```

Sources: [Status.hpp:219-356]()

### Error Handling Macros

The codebase defines several macros to simplify error handling:

| Macro | Purpose |
|-------|---------|
| `LOG(msg, severity)` | Log a message with the specified severity |
| `LOG_VERBOSE`, `LOG_INFO`, etc. | Log at specific severity levels |
| `MAKE_ERROR` | Create a Status with error information |
| `ASSERT` | Check a condition and return an error if it fails |
| `CHECK_STATUS` | Check a Status and propagate it if it's an error |
| `N_CHECK` | Check for nullptr and throw an exception if found |

Sources: [Status.hpp:34-162]()

## Tensor Manipulation Utilities

These utilities allow manipulation of tensors during the conversion process.

### Tensor Shape Operations

Functions to transform tensor shapes for compatibility with TensorRT:

```mermaid
flowchart LR
    InputTensor["Input Tensor"] --> Broadcasting["broadcastTensor()"]
    InputTensor --> Reshaping["reshapeTensor()"]
    InputTensor --> Flattening["flattenTensor()"]
    InputTensor --> Squeezing["squeezeTensor()"]
    InputTensor --> Unsqueezing["unsqueezeTensor()"]
    InputTensor --> Transposing["transposeTensor()"]
    
    Broadcasting --> OutputTensor["Modified Tensor"]
    Reshaping --> OutputTensor
    Flattening --> OutputTensor
    Squeezing --> OutputTensor
    Unsqueezing --> OutputTensor
    Transposing --> OutputTensor
```

Key tensor manipulation functions:

| Function | Purpose |
|----------|---------|
| `broadcastTensor` | Add dimensions to a tensor to match a target dimensionality |
| `broadcastTensors` | Broadcast multiple tensors to a common shape |
| `flattenTensor` | Flatten a tensor along a specific axis |
| `squeezeTensor` | Remove dimensions of size 1 |
| `unsqueezeTensor` | Add dimensions of size 1 |
| `transposeTensor` | Reorder dimensions according to a permutation |
| `reshapeTensor` | Change the shape of a tensor |

Sources: [importerUtils.hpp:110-119](), [importerUtils.hpp:183-185](), [importerUtils.cpp:169-210](), [importerUtils.cpp:628-647]()

## Type Conversion Utilities

Utilities for converting between different types and representations of data.

### Common Type Conversion Functions

```mermaid
flowchart TD
    subgraph "Tensor Conversions"
        T2S["convertToScalar()"]
        S2V["convertScalarToVector()"]
        W2T["convertToTensor()"]
    end
    
    subgraph "Type Conversions"
        Cast["castHelper()"]
        ConvDtype["convertDtype()"]
        ConvAxis["convertAxis()"]
    end
    
    Tensor --> T2S --> Scalar
    Scalar --> S2V --> Vector
    Weights --> W2T --> Tensor
    
    ONNXType --> ConvDtype --> TRTType
    ONNXAxis --> ConvAxis --> TRTAxis
    Tensor --> Cast --> "Tensor\n(new type)"
```

Key conversion functions:

| Function | Purpose |
|----------|---------|
| `convertToTensor` | Convert weights to a tensor |
| `convertToScalar` | Convert a tensor or weights to a scalar |
| `convertScalarToVector` | Convert a scalar to a vector |
| `convertDtype` | Convert ONNX data type to TensorRT data type |
| `convertAxis` | Convert ONNX axis index to TensorRT axis index |
| `castHelper` | Add a Cast layer to change tensor data type |

Sources: [importerUtils.cpp:290-295](), [importerUtils.cpp:321-343](), [importerUtils.cpp:417-489](), [importerUtils.cpp:308-319]()

## ONNX Operator Helper Functions

These functions assist in implementing specific ONNX operators in TensorRT.

### Operator Helper Function Flow

```mermaid
flowchart LR
    ONNXNode["ONNX Node"] --> OpImporter["Operator Importer"]
    OpImporter --> |"Uses"| HelperFunctions["Helper Functions"]
    
    subgraph "Common Helper Functions"
        Activation["activationHelper()"]
        Elementwise["elementwiseHelper()"]
        Pooling["poolingHelper()"]
        ArgMinMax["argMinMaxHelper()"]
        Gather["gatherHelper()"]
        Reduce["reduceTensor()"]
    end
    
    HelperFunctions --> Activation
    HelperFunctions --> Elementwise
    HelperFunctions --> Pooling
    HelperFunctions --> ArgMinMax
    HelperFunctions --> Gather
    HelperFunctions --> Reduce
    
    Activation --> TRTLayer["TensorRT Layer"]
    Elementwise --> TRTLayer
    Pooling --> TRTLayer
    ArgMinMax --> TRTLayer
    Gather --> TRTLayer
    Reduce --> TRTLayer
```

Key operator helper functions:

| Function | Purpose |
|----------|---------|
| `activationHelper` | Create activation layers (ReLU, Sigmoid, etc.) |
| `elementwiseHelper` | Handle elementwise operations (Add, Mul, etc.) |
| `argMinMaxHelper` | Implement ArgMin and ArgMax operations |
| `poolingHelper` | Create pooling layers |
| `globalPoolingHelper` | Implement global pooling operations |
| `addClip` | Add a clip activation layer |
| `getKernelParams` | Extract kernel parameters for conv/pooling operations |

Sources: [importerUtils.cpp:44-62](), [importerUtils.cpp:581-626](), [importerUtils.cpp:77-167](), [importerUtils.cpp:770-853](), [importerUtils.cpp:871-879]()

### Element-wise Operations

Element-wise operations are common in neural networks and the codebase provides dedicated helpers:

```mermaid
flowchart TB
    Inputs["Input Tensors"] --> Check["elementwiseCheck()\nValidate inputs"]
    Check --> Broadcast["broadcastTensors()\nEnsure compatible shapes"]
    Broadcast --> ElementWise["addElementWise()\nCreate TensorRT layer"]
    ElementWise --> Output["Output Tensor"]
```

The `elementwiseHelper` function handles broadcasting and validation before creating the element-wise layer.

Sources: [importerUtils.cpp:536-579](), [importerUtils.cpp:581-626]()

## Plugin System Utilities

TensorRT plugins allow for custom operations not natively supported by TensorRT.

```mermaid
flowchart LR
    PluginName["Plugin Name"] --> ImportCreator["importPluginCreator()"]
    ImportCreator --> Registry["TensorRT Plugin Registry"]
    Registry --> Creator["Plugin Creator"]
    Creator --> |"If found"| CreatePlugin["createPlugin()"]
    Creator --> |"If not found"| Error["Error: Plugin not found"]
    CreatePlugin --> Plugin["TensorRT Plugin"]
    Plugin --> Network["TensorRT Network"]
```

Key plugin utilities:

| Function | Purpose |
|----------|---------|
| `importPluginCreator` | Get a plugin creator from the registry |
| `createPlugin` | Create a plugin instance |
| `PluginDeleter` | Custom deleter for plugin objects |

Sources: [importerUtils.hpp:33-36](), [importerUtils.hpp:249-260](), [importerUtils.cpp:18-21](), [importerUtils.cpp:894-922]()

## Control Flow Helpers

Helpers for implementing control flow operations like If/Then/Else and Loops.

### Conditional Helpers

The `ConditionalHelpers` module provides functions to handle ONNX's `If` operator:

```mermaid
flowchart TD
    subgraph "If Operator Conversion"
        direction LR
        Import["importSubgraph()"] --> NewLayers["New Layers"]
        NewLayers --> Inputs["getSubgraphInputs()"]
        Inputs --> AddInputs["addIfInputLayers()"]
        AddInputs --> Conditional["IIfConditional"]
    end
    
    ONNXIf["ONNX If Node"] --> |"Then Branch"| Import
    ONNXIf --> |"Else Branch"| Import
    Conditional --> TRTNetwork["TensorRT Network"]
```

Key conditional helper functions:

| Function | Purpose |
|----------|---------|
| `importSubgraph` | Import an ONNX subgraph into TensorRT |
| `getSubgraphInputs` | Find external inputs to a subgraph |
| `addIfInputLayers` | Add IIfConditionalInputLayer nodes |
| `addConditionalInputLayer` | Add a single conditional input layer |

Sources: [ConditionalHelpers.hpp:20-42](), [ConditionalHelpers.cpp:14-185]()

## Mathematical and Shape-related Utilities

Utilities for handling mathematical operations and shape manipulations.

```mermaid
flowchart LR
    subgraph "Shape Utilities"
        GetAxis["getAxisLength()"]
        Extract["extractDimension()"]
        Product["product()"]
        Concat["concat()"]
    end
    
    subgraph "Math Utilities"
        CalcBias["calculateBias()"]
        CalcPitch["calculatePitches()"]
        DivCeil["divCeil()"]
    end
    
    Tensor --> GetAxis --> Dimension
    Tensor --> Extract --> Dimension
    Dimensions --> Product --> ScalarValue
    Dimensions --> Concat --> NewDimensions
    
    Dimensions --> CalcPitch --> Pitches
    Dimensions --> CalcBias --> Bias
    Numbers --> DivCeil --> Result
```

Key mathematical utilities:

| Function | Purpose |
|----------|---------|
| `calculateBias` | Calculate bias for GatherElements |
| `calculatePitches` | Calculate pitch values for a given shape |
| `divCeil` | Ceiling division |
| `getAxisLength` | Get the length of a specific axis |
| `extractDimension` | Extract a specific dimension from a shape tensor |

Sources: [importerUtils.cpp:213-242](), [importerUtils.cpp:260-272](), [importerUtils.cpp:491-494](), [importerUtils.cpp:738-755](), [importerUtils.cpp:649-664]()

## Miscellaneous Utilities

Additional utilities that support various aspects of the conversion process.

### NameScope

`NameScope` is a RAII class that manages the context for name scoping:

```cpp
class NameScope {
public:
    NameScope(ImporterContext& context);
    ~NameScope();
private:
    ImporterContext& mContext;
};
```

When a `NameScope` object is created, it pushes a new name scope onto the context's stack, and when it goes out of scope, it pops the name scope.

### Additional Utilities

| Function/Class | Purpose |
|----------------|---------|
| `getNodeName` | Convert ONNX node name |
| `getSingleValueAsFloat` | Extract float value from weights |
| `addConstantScalar` | Add a scalar constant to the network |
| `N_CHECK` | Verify pointers are not null |
| `constantOfShape` | Create a tensor with a specified shape and constant value |

Sources: [importerUtils.hpp:397-412](), [importerUtils.hpp:40-50](), [importerUtils.cpp:855-868](), [importerUtils.cpp:297-306](), [Status.hpp:154-162]()

## Common Usage Patterns

Here are some typical ways the utility functions are used in the conversion process:

```mermaid
flowchart TD
    subgraph "ONNX to TensorRT Conversion Flow"
        direction TB
        ONNXNode["ONNX Node"] --> |"parseNode()"| NodeImporter["Node Importer"]
        NodeImporter --> CheckInputs["Validate inputs\n(notInvalidType)"]
        CheckInputs --> ConvertInputs["Convert inputs\n(convertToTensor)"]
        ConvertInputs --> HandleAttributes["Process attributes\n(OnnxAttrs)"]
        HandleAttributes --> |"Operator-specific"| HelperFunction["Helper function\n(e.g., activationHelper)"]
        HelperFunction --> CreateLayer["Create TensorRT layer"]
        CreateLayer --> |"N_CHECK"| ValidateLayer["Validate layer not null"]
        ValidateLayer --> RegisterLayer["Register layer\n(ctx->registerLayer)"]
        RegisterLayer --> ReturnOutputs["Return outputs"]
    end
```

Sources: [importerUtils.cpp:44-62](), [importerUtils.cpp:23-34](), [importerUtils.cpp:417-462]()

## Error Propagation Flow

The error handling system allows for consistent error reporting throughout the conversion process:

```mermaid
flowchart LR
    Operation["Operation"] --> |"CHECK_STATUS"| StatusCheck{"Success?"}
    StatusCheck --> |"Yes"| Continue["Continue execution"]
    StatusCheck --> |"No"| ReturnError["Return error Status"]
    
    Condition["Condition check"] --> |"ASSERT"| AssertCheck{"Condition true?"}
    AssertCheck --> |"Yes"| ContinueExec["Continue execution"]
    AssertCheck --> |"No"| MakeError["Create and return error"]
    
    Pointer["Pointer"] --> |"N_CHECK"| NullCheck{"Null?"}
    NullCheck --> |"No"| ReturnPointer["Return pointer"]
    NullCheck --> |"Yes"| ThrowException["Throw exception"]
```

Sources: [Status.hpp:52-73](), [Status.hpp:118-149](), [Status.hpp:154-162]()

This error propagation system ensures that errors are detected early and reported with appropriate context for easier debugging.

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ModelImporter.cpp](ModelImporter.cpp)
- [onnx2trt_common.hpp](onnx2trt_common.hpp)

</details>



The Plugin System within ONNX-TensorRT provides a flexible extension mechanism that supports custom ONNX operators not natively available in TensorRT. This document explains how the plugin system identifies, loads, and executes custom operators, allowing users to extend TensorRT's capabilities beyond its built-in operator set.

For information about operator importers in general, see [Operator Support](#2.2).

## Purpose and Scope

The Plugin System serves these primary functions:

1. Allows ONNX-TensorRT to support custom operators through TensorRT's plugin interface
2. Provides a fallback mechanism for unsupported ONNX operators
3. Enables model authors to extend TensorRT with domain-specific operations
4. Maintains backward compatibility with different plugin versions

## Plugin System Architecture

The Plugin System consists of multiple components that work together to detect and execute custom operators.

```mermaid
flowchart TB
    subgraph "ONNX Model Parsing"
        ONNXModel["ONNX Model"] --> ModelImporter
        ModelImporter --> NodeParsing["parseNode()"]
        NodeParsing --> OpCheck{"Is op_type\nsupported?"}
        OpCheck -->|"Yes"| BuiltinOp["Use built-in\noperator importer"]
        OpCheck -->|"No"| PluginCheck
    end
    
    subgraph "Plugin System"
        PluginCheck{"isNodeInPluginRegistry()"}
        PluginCheck -->|"Yes"| PluginImporter["FallbackPluginImporter"]
        PluginCheck -->|"No"| ErrorHandling["Error:\nUnsupported Operator"]
        
        PluginImporter --> PluginCreator["Plugin Creator"]
        PluginCreator --> PluginInstance["Plugin Instance"]
        PluginInstance --> TRTNetwork["Add to TensorRT Network"]
    end
    
    BuiltinOp --> TRTNetwork
```

**Plugin Detection Flow**

Sources: [ModelImporter.cpp:111-121](), [ModelImporter.cpp:167-189]()

## Plugin Registry Integration

The plugin system integrates with TensorRT's plugin registry to locate appropriate plugin implementations for unsupported operators.

```mermaid
classDiagram
    class ModelImporter {
        -ImporterContext mImporterCtx
        -StringMap~NodeImporter~ _op_importers
        +parse()
        +parseNode()
    }
    
    class ImporterContext {
        +isNodeInPluginRegistry()
        +importPluginCreator()
        +getUsedVCPluginLibraries()
    }
    
    class IPluginRegistry {
        <<interface>>
        +getPluginCreator()
        +registerCreator()
    }
    
    class IPluginCreator {
        <<interface>>
        +createPlugin()
        +getPluginName()
        +getPluginVersion()
        +getPluginNamespace()
    }
    
    class IPluginV2 {
        <<interface>>
        +getOutputDimensions()
        +configure()
        +enqueue()
    }
    
    ModelImporter --> ImporterContext : uses
    ImporterContext --> IPluginRegistry : queries
    IPluginRegistry --> IPluginCreator : returns
    IPluginCreator --> IPluginV2 : creates
```

**Plugin Class Relationships**

Sources: [onnx2trt_common.hpp:78-81](), [ModelImporter.cpp:113-120]()

## Plugin Detection and Fallback Mechanism

When ONNX-TensorRT encounters an operator that isn't directly supported by the built-in operator importers, it attempts to handle it using the plugin system through a fallback mechanism.

```mermaid
flowchart LR
    Node["ONNX Node"] --> Parser["Node Parser"]
    
    subgraph "Operator Resolution"
        Parser --> BuiltInCheck{"In built-in\noperators?"}
        BuiltInCheck -->|"Yes"| BuiltInImporter["Use built-in importer"]
        BuiltInCheck -->|"No"| LocalFunctionCheck
        
        LocalFunctionCheck{"In local\nfunctions?"}
        LocalFunctionCheck -->|"Yes"| PluginPrecedenceCheck
        LocalFunctionCheck -->|"No"| PluginFallback
        
        PluginPrecedenceCheck{"Is in plugin\nregistry?"}
        PluginPrecedenceCheck -->|"Yes"| PluginImporter["Use as plugin\n(takes precedence)"]
        PluginPrecedenceCheck -->|"No"| LocalImporter["Use local function\nimporter"]
        
        PluginFallback["Try fallback\nto plugin"]
    end
    
    BuiltInImporter --> TRTLayer["Create TensorRT Layer"]
    PluginImporter --> TRTLayer
    LocalImporter --> TRTLayer
    PluginFallback --> PluginRegistryCheck
    
    PluginRegistryCheck{"Found in\nplugin registry?"}
    PluginRegistryCheck -->|"Yes"| PluginCreate["Create Plugin Layer"]
    PluginRegistryCheck -->|"No"| Error["Error:\nUnsupported Node"]
    
    PluginCreate --> TRTLayer
```

**Operator Resolution Workflow**

Sources: [ModelImporter.cpp:166-189](), [ModelImporter.cpp:319-336]()

## Plugin Lookup and Creation

ONNX-TensorRT uses the `isNodeInPluginRegistry` function to check if a node can be treated as a plugin. This function examines node attributes to determine the plugin version and namespace, then attempts to find a matching plugin creator.

```mermaid
sequenceDiagram
    participant Parser as ModelImporter
    participant Ctx as ImporterContext
    participant Registry as TensorRT Plugin Registry
    participant Creator as Plugin Creator
    participant Plugin as Plugin Instance
    
    Parser->>Ctx: isNodeInPluginRegistry(node)
    Ctx->>Ctx: Extract plugin_version & plugin_namespace
    Ctx->>Registry: importPluginCreator(op_type, version, namespace)
    Registry->>Ctx: Return creator (or nullptr)
    
    alt Creator Found
        Ctx->>Parser: Return true
        Parser->>Creator: createPlugin(node_name, attrs)
        Creator->>Plugin: Create plugin instance
        Plugin->>Parser: Return plugin instance
        Parser->>Parser: Add plugin to TensorRT network
    else No Creator
        Ctx->>Parser: Return false
        Parser->>Parser: Report unsupported operator
    end
```

**Plugin Creation Sequence**

Sources: [ModelImporter.cpp:111-121](), [ModelImporter.cpp:174-177]()

## Plugin Versioning and Namespaces

The plugin system supports versioning and namespaces to allow multiple versions or variants of plugins to coexist. When looking up plugins, ONNX-TensorRT checks for these attributes:

| Attribute | Default | Purpose |
|-----------|---------|---------|
| `plugin_version` | "1" | Specifies which version of the plugin to use |
| `plugin_namespace` | "" | Specifies the namespace the plugin belongs to |

This versioning system enables backward compatibility and allows different implementations of the same operator to coexist.

Sources: [ModelImporter.cpp:113-115]()

## Plugin Library Tracking

ONNX-TensorRT keeps track of all plugin libraries used during model conversion. This information can be retrieved using the `getUsedVCPluginLibraries` method.

```mermaid
flowchart TB
    subgraph "Import Process"
        Import["importModel()"]
        Import --> Convert["Convert ONNX to TensorRT"]
        Convert --> Track["Track used plugin libraries"]
    end
    
    subgraph "Plugin Library Tracking"
        Track --> StoreList["Store library list\nin ModelImporter"]
        StoreList --> Expose["Expose via\ngetUsedVCPluginLibraries()"]
    end
    
    subgraph "API Usage"
        Client["Client Code"] --> Query["Query used plugins"]
        Query --> Load["Load required plugin libraries"]
    end
    
    Expose --> Query
```

**Plugin Library Tracking Flow**

Sources: [ModelImporter.cpp:882-889](), [ModelImporter.cpp:976-980]()

## Fallback Plugin Import Implementation

When a node operation is not natively supported, ONNX-TensorRT attempts to use the `FallbackPluginImporter`. This process involves:

1. Checking if the operation exists in the plugin registry
2. If found, creating a plugin instance with the appropriate parameters
3. Adding the plugin as a custom layer in the TensorRT network

The fallback mechanism provides graceful handling of unknown operators when possible, allowing models with custom operations to run if suitable plugins are available.

Sources: [ModelImporter.cpp:187-188](), [ModelImporter.cpp:333-334]()

## Best Practices for Plugin Usage

When working with the Plugin System, consider these best practices:

1. Register plugins before parsing ONNX models
2. Use appropriate version numbering for backward compatibility 
3. Implement proper serialization/deserialization for model saving
4. Consider performance implications of custom plugins vs. native TensorRT layers
5. Use namespaces to avoid conflicts with other plugins

## Summary

The Plugin System in ONNX-TensorRT provides a powerful extension mechanism that bridges the gap between ONNX's extensive operator support and TensorRT's optimized implementation. By allowing custom operator implementations, it enables the conversion of a wider range of models while maintaining TensorRT's performance benefits.

---

# Page: Build and Installation

# Build and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for building and installing ONNX-TensorRT, which enables ONNX models to run efficiently using NVIDIA's TensorRT inference engine. For information about the system architecture and components, see [Architecture](#2).

## Prerequisites

Before building ONNX-TensorRT, ensure you have the following dependencies installed:

| Dependency | Version | Notes |
|------------|---------|-------|
| CMake | 3.13+ | Required for build system |
| C++ Compiler | C++17 support | GCC, Clang, or MSVC |
| CUDA Toolkit | - | Typically in `/usr/local/cuda` |
| TensorRT | - | Headers and libraries |
| Protobuf | - | Library and compiler |

For the Python package, additional dependencies include:

| Dependency | Purpose |
|------------|---------|
| Python 3 | Runtime environment |
| pycuda | CUDA integration |
| numpy | Array operations |
| onnx | ONNX model handling |

Sources: [CMakeLists.txt:3-9](), [CMakeLists.txt:72-74](), [CMakeLists.txt:94-107]()

## Build System Overview

The following diagram illustrates the build components and their relationships:

```mermaid
graph TD
    subgraph "Source Code"
        ONNX["ONNX Submodule\n(third_party/onnx)"]
        Sources["C++ Source Files"]
    end
    
    subgraph "Build System"
        CMake["CMake Configuration"]
    end
    
    subgraph "Build Artifacts"
        Shared["nvonnxparser\n(Shared Library)"]
        Static["nvonnxparser_static\n(Static Library)"]
        ONNXIFI["trt_onnxify\n(Optional)"]
        Tests["getSupportedAPITest\n(Optional)"]
        PyPackage["onnx_tensorrt\n(Python Package)"]
    end
    
    subgraph "Dependencies"
        CUDA["CUDA Toolkit"]
        TRT["TensorRT"]
        Protobuf["Protobuf"]
    end
    
    Sources --> CMake
    ONNX --> CMake
    CMake --> Shared
    CMake --> Static
    CMake --> ONNXIFI
    CMake --> Tests
    CMake --> PyPackage
    
    CUDA --> CMake
    TRT --> CMake
    Protobuf --> CMake
    Protobuf --> ONNX
```

Sources: [CMakeLists.txt:39-60](), [CMakeLists.txt:151-170](), [CMakeLists.txt:175-178](), [CMakeLists.txt:184-186]()

## Getting the Source Code

First, clone the repository with its submodules:

```bash
git clone --recursive https://github.com/onnx/onnx-tensorrt.git
cd onnx-tensorrt
```

If you've already cloned without the `--recursive` flag, initialize and update the submodules:

```bash
git submodule update --init --recursive
```

Sources: [.gitmodules:1-4]()

## Building C++ Libraries

### CMake Configuration

Create a build directory and configure the project:

```bash
mkdir build
cd build
cmake ..
```

#### CMake Options

| Option | Description | Default |
|--------|-------------|---------|
| `-DTENSORRT_ROOT=<path>` | Path to TensorRT installation | Auto-detected |
| `-DCUDA_TOOLKIT_ROOT_DIR=<path>` | Path to CUDA Toolkit | `/usr/local/cuda` |
| `-DBUILD_ONNXIFI=ON/OFF` | Build ONNXIFI backend | OFF |
| `-DBUILD_API_TEST=ON/OFF` | Build API test executable | OFF |
| `-DONNX_NAMESPACE=<namespace>` | Custom namespace for ONNX | `onnx2trt_onnx` |

Sources: [CMakeLists.txt:94-96](), [CMakeLists.txt:104-107](), [CMakeLists.txt:62-64](), [CMakeLists.txt:183-186](), [CMakeLists.txt:86-89]()

### Build Process

The build process is illustrated in the following diagram:

```mermaid
flowchart TD
    subgraph "Library Generation"
        direction LR
        Build["make -j$(nproc)"] --> Shared["libnvonnxparser.so\n(or nvonnxparser_10.dll on Windows)"]
        Build --> Static["libnvonnxparser_static.a\n(or .lib on Windows)"]
        Build --> ONNXIFI["libtrt_onnxify.so\n(if BUILD_ONNXIFI=ON)"]
        Build --> Test["getSupportedAPITest\n(if BUILD_API_TEST=ON)"]
    end
    
    subgraph "Installation"
        Install["make install"] --> LibDir["Libraries\n/usr/local/lib"]
        Install --> IncludeDir["Headers\n/usr/local/include"]
    end
    
    Build --> Install
```

After configuration, build the libraries:

```bash
make -j$(nproc)
```

This will generate:
1. `libnvonnxparser.so` (shared library) on Linux/macOS, or `nvonnxparser_10.dll` on Windows
2. `libnvonnxparser_static.a` (static library) on Linux/macOS, or `.lib` on Windows 
3. `libtrt_onnxify.so` (if ONNXIFI support is enabled)
4. `getSupportedAPITest` (if API test is enabled)

Sources: [CMakeLists.txt:140-170](), [CMakeLists.txt:175-178](), [CMakeLists.txt:184-186]()

### Installing the Libraries

To install the libraries:

```bash
sudo make install
```

This installs:
- Libraries to `/usr/local/lib` (or system-specific location)
- Headers to `/usr/local/include`

Sources: [CMakeLists.txt:192-201]()

## Python Package Installation

ONNX-TensorRT provides a Python package that wraps the C++ libraries for easier integration with Python workflows.

### Dependencies

The Python package requires the following dependencies as specified in [setup.py:15-19]():

```bash
pip install pycuda numpy onnx
```

### Installation Methods

#### 1. Installing from Source

From the repository root directory:

```bash
pip install .
```

This builds and installs the `onnx_tensorrt` package.

#### 2. Using the Package

Here's how the Python package integrates with the C++ libraries:

```mermaid
graph TD
    subgraph "Python Layer"
        PyApp["Python Application"] --> Backend["onnx_tensorrt.backend"]
    end
    
    subgraph "C++ Libraries"
        Backend --> Parser["nvonnxparser"]
        Parser --> TRT["TensorRT Engine"]
    end
    
    subgraph "Model Flow"
        ONNXModel["ONNX Model"] --> Backend
        TRT --> Inference["Optimized Inference"]
    end
```

Sources: [setup.py:23-38]()

## Verification

### Verifying C++ Library Installation

Verify the C++ libraries are installed correctly:

```bash
ldconfig -p | grep nvonnxparser  # On Linux
```

### Verifying Python Package

To verify the Python package installation:

```python
import onnx_tensorrt
print(onnx_tensorrt.__version__)
```

## Troubleshooting

### Missing TensorRT Headers

If CMake cannot find TensorRT headers:

```bash
cmake -DTENSORRT_ROOT=/path/to/tensorrt ..
```

Sources: [CMakeLists.txt:104-107]()

### Missing CUDA Headers

If CMake cannot find CUDA headers:

```bash
cmake -DCUDA_TOOLKIT_ROOT_DIR=/path/to/cuda ..
```

Sources: [CMakeLists.txt:94-101]()

### Missing TensorRT Python Headers

If the TensorRT Python header `plugin.h` is not found, CMake will automatically download it from the NVIDIA GitHub repository.

Sources: [CMakeLists.txt:110-137]()

### Build Version Compatibility

ONNX-TensorRT is versioned to match TensorRT versions. The current version in the repository is `10.9.0`, which is designed to work with TensorRT 10.x.

Sources: [CMakeLists.txt:30-33]()

### Linking Errors

If you encounter linking errors related to missing TensorRT symbols, ensure the TensorRT library path is in your `LD_LIBRARY_PATH`:

```bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/path/to/tensorrt/lib
```

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ModelImporter.hpp](ModelImporter.hpp)
- [NvOnnxParser.h](NvOnnxParser.h)
- [onnx_tensorrt/__init__.py](onnx_tensorrt/__init__.py)

</details>



This document provides a comprehensive overview of the ONNX-TensorRT Application Programming Interfaces (APIs) that enable developers to integrate ONNX model conversion and inference capabilities into their applications. ONNX-TensorRT offers both C++ and Python interfaces for integrating ONNX models with NVIDIA's TensorRT inference engine.

For details about the underlying architecture and components, see [Architecture](#2). For information about build and installation, see [Build and Installation](#3).

Sources: [NvOnnxParser.h:14-17](), [onnx_tensorrt/__init__.py]()

## API Architecture

```mermaid
flowchart TD
    subgraph "Applications"
        CppApp["C++ Application"]
        PyApp["Python Application"]
    end
    
    subgraph "API Layer"
        CppAPI["C++ API (NvOnnxParser.h)"]
        PyAPI["Python API (onnx_tensorrt)"]
        
        PyAPI -->|"wraps"| CppAPI
    end
    
    subgraph "Core Interfaces"
        IParser["IParser Interface"]
        IParserRefitter["IParserRefitter Interface"]
        IParserError["IParserError Interface"]
    end
    
    subgraph "Implementation"
        ModelImporter["ModelImporter"]
        ImporterContext["ImporterContext"]
    end
    
    CppApp -->|"uses"| CppAPI
    PyApp -->|"uses"| PyAPI
    
    CppAPI -->|"exposes"| IParser
    CppAPI -->|"exposes"| IParserRefitter
    CppAPI -->|"uses"| IParserError
    
    IParser <|--|"implements"| ModelImporter
    ModelImporter -->|"uses"| ImporterContext
```

The diagram shows the layered architecture of the ONNX-TensorRT API. Applications can use either the C++ API directly or the Python API, which wraps the C++ implementation.

Sources: [NvOnnxParser.h](), [ModelImporter.hpp:27-32](), [onnx_tensorrt/__init__.py:3-5]()

## C++ API

The C++ API is defined in the `NvOnnxParser.h` header file and serves as the core interface for converting ONNX models to TensorRT engines.

### Primary Interfaces

#### IParser

The `IParser` interface is the main entry point for parsing ONNX models into TensorRT network definitions.

```mermaid
classDiagram
    class IParser {
        <<interface>>
        +parse(void const*, size_t, const char*)
        +parseFromFile(const char*, int)
        +parseWithWeightDescriptors(void const*, size_t)
        +supportsModel(void const*, size_t, SubGraphCollection_t&, const char*)
        +supportsOperator(const char*)
        +getNbErrors()
        +getError(int)
        +clearErrors()
        +setFlags(OnnxParserFlags)
        +getFlags()
        +getLayerOutputTensor(char const*, int64_t)
    }
```

Key methods:
- `parse()`: Converts a serialized ONNX model into a TensorRT network
- `parseFromFile()`: Parses an ONNX model from a file
- `supportsModel()`: Checks if a model can be converted to TensorRT
- `supportsOperator()`: Verifies if a specific ONNX operator is supported
- `getLayerOutputTensor()`: Retrieves an output tensor from a specific layer

Sources: [NvOnnxParser.h:183-407]()

#### IParserError

The `IParserError` interface provides detailed error information when parsing fails.

```mermaid
classDiagram
    class IParserError {
        <<interface>>
        +code()
        +desc()
        +file()
        +line()
        +func()
        +node()
        +nodeName()
        +nodeOperator()
        +localFunctionStack()
        +localFunctionStackSize()
    }
```

Key methods:
- `code()`: Returns the error code
- `desc()`: Provides a description of the error
- `file()`, `line()`, `func()`: Source location information
- `node()`, `nodeName()`, `nodeOperator()`: Information about the ONNX node where the error occurred

Sources: [NvOnnxParser.h:121-171]()

#### IParserRefitter

The `IParserRefitter` interface allows updating weights in an existing TensorRT engine without rebuilding it.

```mermaid
classDiagram
    class IParserRefitter {
        <<interface>>
        +refitFromBytes(void const*, size_t, char const*)
        +refitFromFile(char const*)
        +getNbErrors()
        +getError(int32_t)
        +clearErrors()
    }
```

Key methods:
- `refitFromBytes()`: Updates weights from a serialized ONNX model
- `refitFromFile()`: Updates weights from an ONNX model file

Sources: [NvOnnxParser.h:416-469]()

### Helper Functions

#### createParser

Creates an instance of `IParser` for converting ONNX models to TensorRT networks.

```cpp
IParser* createParser(nvinfer1::INetworkDefinition& network, nvinfer1::ILogger& logger)
```

Sources: [NvOnnxParser.h:499-511]()

#### createParserRefitter

Creates an instance of `IParserRefitter` for updating weights in an existing TensorRT engine.

```cpp
IParserRefitter* createParserRefitter(nvinfer1::IRefitter& refitter, nvinfer1::ILogger& logger)
```

Sources: [NvOnnxParser.h:522-535]()

### Error Handling

ONNX-TensorRT uses a comprehensive error reporting system with specific error codes:

| Error Code | Description |
|------------|-------------|
| `kSUCCESS` | Operation completed successfully |
| `kINTERNAL_ERROR` | Internal error |
| `kMEM_ALLOC_FAILED` | Memory allocation failed |
| `kINVALID_VALUE` | Invalid parameter value |
| `kINVALID_GRAPH` | Invalid ONNX graph |
| `kINVALID_NODE` | Invalid ONNX node |
| `kUNSUPPORTED_GRAPH` | Unsupported ONNX graph |
| `kUNSUPPORTED_NODE` | Unsupported ONNX node |
| `kUNSUPPORTED_NODE_ATTR` | Unsupported node attribute |
| `kUNSUPPORTED_NODE_INPUT` | Unsupported node input |
| `kUNSUPPORTED_NODE_DATATYPE` | Unsupported node data type |
| `kUNSUPPORTED_NODE_DYNAMIC` | Unsupported dynamic node |
| `kUNSUPPORTED_NODE_SHAPE` | Unsupported node shape |
| `kREFIT_FAILED` | Refit operation failed |

Sources: [NvOnnxParser.h:58-75]()

### Parser Flags

Parser behavior can be configured using flags:

```cpp
enum class OnnxParserFlag : int32_t {
    kNATIVE_INSTANCENORM = 0  // Use TensorRT's native InstanceNormalization
};
```

Flags can be set/cleared using methods on the `IParser` interface:
- `setFlag(OnnxParserFlag)`
- `clearFlag(OnnxParserFlag)`
- `getFlag(OnnxParserFlag)`
- `setFlags(OnnxParserFlags)`
- `getFlags()`

Sources: [NvOnnxParser.h:96-346]()

## Python API

The Python API is provided by the `onnx_tensorrt` package, which wraps the C++ implementation.

### Version Information

The package version can be accessed via:

```python
import onnx_tensorrt
print(onnx_tensorrt.__version__)  # e.g., "10.9.0"
```

Sources: [onnx_tensorrt/__init__.py:7]()

### Backend Module

The main functionality is exposed through the `backend` module:

```python
from onnx_tensorrt import backend
```

This module implements the standard ONNX Backend API, providing functions like:
- `prepare()`: Prepare an ONNX model for inference
- `run_model()`: Run inference on a prepared model
- `supports_model()`: Check if a model is supported

Sources: [onnx_tensorrt/__init__.py:5](), [ModelImporter.hpp:27-146]()

## API Integration Flow

```mermaid
flowchart TD
    A["Load ONNX Model"] --> B["Initialize TensorRT"]
    B --> C["Create Network Definition"]
    C --> D["Create ONNX Parser"]
    D --> E["Parse ONNX Model"]
    E --> F{"Parsing Successful?"}
    
    F -->|"Yes"| G["Build Engine"]
    F -->|"No"| H["Handle Errors"]
    H --> I["Get Error Details"]
    I --> J["Fix Issues"]
    J --> A
    
    G --> K["Serialize Engine (Optional)"]
    G --> L["Run Inference"]
    
    subgraph "Python API Path"
        M["Import onnx_tensorrt"] --> N["Load ONNX Model"]
        N --> O["Use backend.prepare()"]
        O --> P["Run Inference with engine.run()"]
    end
```

This diagram illustrates the typical workflow when integrating ONNX-TensorRT into applications, showing both the C++ and Python paths.

Sources: [NvOnnxParser.h:200-214](), [ModelImporter.hpp:60-63]()

## Implementation Relationships

```mermaid
classDiagram
    class IParser {
        <<interface>>
        +parse()
        +parseFromFile()
        +supportsModel()
        +supportsOperator()
    }
    
    class ModelImporter {
        -StringMap~NodeImporter~ _op_importers
        -ImporterContext mImporterCtx
        -std::vector~Status~ mErrors
        -nvonnxparser::OnnxParserFlags mOnnxParserFlags
        +parse()
        +parseFromFile()
        +supportsModel()
        +supportsOperator()
    }
    
    class ImporterContext {
        -INetworkDefinition* network
        -ILogger* logger
        +registerTensor()
        +findLayerOutputTensor()
    }
    
    class IParserError {
        <<interface>>
        +code()
        +desc()
        +file()
    }
    
    class Status {
        +ErrorCode code
        +std::string desc
        +std::string file
        +int line
        +std::string func
        +int node
        +std::string nodeName
    }
    
    IParser <|-- ModelImporter : implements
    ModelImporter --> ImporterContext : uses
    ModelImporter --> Status : contains
    IParserError <|.. Status : implements
```

The diagram shows the internal implementation relationships. `ModelImporter` is the concrete implementation of the `IParser` interface and uses `ImporterContext` to manage the conversion state.

Sources: [NvOnnxParser.h:174-407](), [ModelImporter.hpp:27-146]()

## Common Use Cases

### C++: Converting an ONNX Model to TensorRT

```cpp
// Create TensorRT builder and network
nvinfer1::IBuilder* builder = nvinfer1::createInferBuilder(logger);
const auto explicitBatch = 1U << static_cast<uint32_t>(nvinfer1::NetworkDefinitionCreationFlag::kEXPLICIT_BATCH);
nvinfer1::INetworkDefinition* network = builder->createNetworkV2(explicitBatch);

// Create ONNX parser
nvonnxparser::IParser* parser = nvonnxparser::createParser(*network, logger);

// Parse ONNX model
bool success = parser->parseFromFile("model.onnx", 0);

// Handle errors
if (!success) {
    for (int i = 0; i < parser->getNbErrors(); i++) {
        std::cout << parser->getError(i)->desc() << std::endl;
    }
    return;
}

// Build engine
// ...
```

### Python: Using ONNX-TensorRT for Inference

```python
import numpy as np
import onnx
from onnx_tensorrt import backend

# Load ONNX model
model = onnx.load("model.onnx")

# Prepare model for inference with TensorRT
engine = backend.prepare(model, device='CUDA:0')

# Run inference
input_data = np.random.random((1, 3, 224, 224)).astype(np.float32)
output = engine.run(input_data)[0]
```

Sources: [NvOnnxParser.h:199-214](), [ModelImporter.hpp:52-63]()

## Summary

ONNX-TensorRT provides a comprehensive API for converting ONNX models to TensorRT engines and performing optimized inference. The C++ API offers fine-grained control with interfaces like `IParser` and `IParserRefitter`, while the Python API provides a more convenient wrapper through the `onnx_tensorrt.backend` module.

Both APIs enable developers to leverage TensorRT's performance optimizations while maintaining compatibility with models trained in various deep learning frameworks that support the ONNX format.

---

# Page: C++ API

# C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ModelImporter.cpp](ModelImporter.cpp)
- [ModelImporter.hpp](ModelImporter.hpp)
- [NvOnnxParser.h](NvOnnxParser.h)

</details>



This document describes the C++ API provided by ONNX-TensorRT, focusing on the interfaces and classes used to parse ONNX models and convert them to TensorRT network definitions. For information about the Python API, see [Python API](#4.2). For details on the ONNXIFI backend implementation, see [ONNXIFI Backend](#5).

## Core Components

The C++ API is centered around the `IParser` interface which provides methods for parsing ONNX models and converting them to TensorRT network definitions.

```mermaid
classDiagram
    class "IParser" {
        <<interface>>
        +parse(serialized_onnx_model, size)
        +parseFromFile(onnxModelFile, verbosity)
        +parseWithWeightDescriptors(serialized_onnx_model, size)
        +supportsModel(serialized_onnx_model, size)
        +supportsModelV2(serialized_onnx_model, size)
        +supportsOperator(op_name)
        +getNbErrors()
        +getError(index)
        +clearErrors()
        +setFlags(onnxParserFlags)
        +getFlags()
        +getLayerOutputTensor(name, index)
    }
    
    class "ModelImporter" {
        -ImporterContext mImporterCtx
        -StringMap~NodeImporter~ _op_importers
        +parse(serialized_onnx_model, size)
        +parseFromFile(onnxModelFile, verbosity)
        +supportsModel(serialized_onnx_model, size)
        +importModel(model)
    }
    
    class "IParserError" {
        <<interface>>
        +code()
        +desc()
        +file()
        +line()
        +func()
        +node()
        +nodeName()
        +nodeOperator()
    }
    
    class "IParserRefitter" {
        <<interface>>
        +refitFromBytes(serialized_onnx_model, size)
        +refitFromFile(onnxModelFile)
        +getNbErrors()
        +getError(index)
        +clearErrors()
    }
    
    IParser <|.. ModelImporter : implements
    ModelImporter --> "IParserError" : reports
    IParser --> "IParserError" : returns
```

Sources: [NvOnnxParser.h:183-407](), [ModelImporter.hpp:27-146]()

### IParser Interface

The `IParser` interface defines the core functionality for parsing ONNX models and converting them to TensorRT network definitions. It is declared in [NvOnnxParser.h:183-407]() and provides the following key methods:

| Method | Description |
|--------|-------------|
| `parse` | Parse a serialized ONNX model into the TensorRT network |
| `parseFromFile` | Parse an ONNX model file (binary protobuf or text) |
| `parseWithWeightDescriptors` | Parse a serialized ONNX model with consideration of user-provided weights |
| `supportsModel` | Check whether TensorRT supports a particular ONNX model |
| `supportsModelV2` | Enhanced version of supportsModel with detailed results |
| `supportsOperator` | Check if a specific operator is supported |
| `getNbErrors` | Get the number of errors from parsing |
| `getError` | Get a specific error by index |
| `clearErrors` | Clear all error records |
| `getUsedVCPluginLibraries` | Query plugin libraries needed for version-compatible engines |
| `setFlags` | Set parser flags |

Sources: [NvOnnxParser.h:183-407]()

### ModelImporter Implementation

The `ModelImporter` class implements the `IParser` interface and handles the actual conversion from ONNX to TensorRT. It maintains an importer context, manages the parsing process, and provides detailed error reporting.

```mermaid
flowchart TD
    subgraph "ModelImporter Workflow"
        Input["Serialized ONNX Model"]
        Parser["ModelImporter::parse()"]
        Context["ImporterContext"]
        Network["TensorRT Network Definition"]
        
        Input --> Parser
        Parser --> |"Uses"| Context
        Context --> |"Builds"| Network
        
        Parser --> |"parseWithWeightDescriptors()"| Deserialize["Deserialize ONNX Model"]
        Deserialize --> |"importModel()"| ProcessGraph["Process Graph"]
        ProcessGraph --> |"parseGraph()"| ProcessNodes["Process Nodes"]
        ProcessNodes --> |"parseNode()"| ConvertOps["Convert ONNX Ops to TRT Layers"]
        ConvertOps --> |"Add to"| Network
    end
```

Sources: [ModelImporter.cpp:482-607](), [ModelImporter.cpp:684-725](), [ModelImporter.cpp:727-890]()

Key components of the `ModelImporter` class include:

- **ImporterContext**: Maintains the state during conversion, including tensors, weights, and operator importers.
- **NodeImporters**: Convert specific ONNX operators to TensorRT layers.
- **Error Handling**: Detailed error reporting with information about the specific node that caused the error.

Sources: [ModelImporter.hpp:36-44]()

## Creating and Using a Parser

### Parser Creation

To create an ONNX parser, use the `createParser` factory function:

```mermaid
sequenceDiagram
    participant Application
    participant "createParser()" as Factory
    participant "IParser" as Parser
    participant "INetworkDefinition" as Network
    participant "ILogger" as Logger
    
    Application->>Network: Create network
    Application->>Logger: Create logger
    Application->>Factory: createParser(network, logger)
    Factory->>Parser: Create ModelImporter
    Factory-->>Application: Return IParser*
    Application->>Parser: parse(onnxModel)
    Parser->>Network: Add layers
    Parser-->>Application: Return success/failure
```

Sources: [NvOnnxParser.h:499-511]()

The function takes an `INetworkDefinition` object and an `ILogger` object as parameters and returns an `IParser` object that can be used to parse ONNX models.

### Basic Usage Pattern

The typical workflow for using the C++ API involves:

1. Create a TensorRT network definition
2. Create an ONNX parser with the network definition
3. Parse an ONNX model
4. Check for parsing errors
5. Build an engine from the network

Example workflow:

```mermaid
flowchart LR
    subgraph "ONNX-TensorRT Parsing Workflow"
        direction TB
        
        CreateLogger["Create ILogger"]
        CreateBuilder["Create IBuilder"]
        CreateNetwork["Create INetworkDefinition"]
        CreateParser["Create Parser: createParser(network, logger)"]
        ParseModel["Parse Model: parser->parse(onnxModel)"]
        CheckErrors["Check Errors: parser->getNbErrors()"]
        BuildEngine["Build Engine: builder->buildSerializedNetwork()"]
        
        CreateLogger --> CreateBuilder
        CreateBuilder --> CreateNetwork
        CreateNetwork --> CreateParser
        CreateParser --> ParseModel
        ParseModel --> CheckErrors
        CheckErrors --> BuildEngine
    end
```

Sources: [NvOnnxParser.h:499-511]()

## Error Handling

The C++ API provides detailed error handling through the `IParserError` interface, which exposes information about parsing errors:

| Method | Description |
|--------|-------------|
| `code()` | Error code (from the `ErrorCode` enum) |
| `desc()` | Description of the error |
| `file()` | Source file where the error occurred |
| `line()` | Line number where the error occurred |
| `func()` | Function where the error occurred |
| `node()` | Index of the ONNX node that caused the error |
| `nodeName()` | Name of the node that caused the error |
| `nodeOperator()` | Type of the node operation that caused the error |

Sources: [NvOnnxParser.h:121-171](), [ModelImporter.cpp:87-109]()

Error handling example pattern:

```mermaid
flowchart TB
    subgraph "Error Handling Process"
        Parse["parser->parse(onnxModel)"]
        Check["parser->getNbErrors() > 0?"]
        GetErrors["Loop through errors"]
        LogError["Log error details"]
        Continue["Continue with engine building"]
        
        Parse --> Check
        Check -->|"Yes"| GetErrors
        GetErrors --> LogError
        Check -->|"No"| Continue
    end
```

Sources: [ModelImporter.cpp:954-969]()

## Advanced Features

### Operator Support Checking

Before parsing a complete model, you can check if specific operators are supported:

- `supportsOperator(op_name)`: Check if a specific ONNX operator is supported by the parser

This is useful for determining compatibility before attempting to parse a model.

Sources: [ModelImporter.cpp:673-682](), [NvOnnxParser.h:255]()

### Model Support Checking

To check if a complete model is supported:

- `supportsModel`: Check model compatibility and identify supported subgraphs
- `supportsModelV2`: Enhanced version that provides more detailed information about supported subgraphs

Sources: [ModelImporter.cpp:480-626](), [NvOnnxParser.h:373-406]()

### Weight Refitting

The `IParserRefitter` interface allows updating weights in an existing engine without rebuilding it:

```mermaid
flowchart LR
    subgraph "Weight Refitting Process"
        direction TB
        
        CreateRefitter["Create IRefitter"]
        CreateParserRefitter["Create ParserRefitter: createParserRefitter(refitter, logger)"]
        LoadNewWeights["Load new weights: refitter->refitFromBytes(onnxModel)"]
        CheckErrors["Check Errors: refitter->getNbErrors()"]
        UseEngine["Use updated engine"]
        
        CreateRefitter --> CreateParserRefitter
        CreateParserRefitter --> LoadNewWeights
        LoadNewWeights --> CheckErrors
        CheckErrors --> UseEngine
    end
```

Sources: [NvOnnxParser.h:416-468](), [NvOnnxParser.h:522-535]()

## Parser Configuration Flags

The parser behavior can be customized using flags:

| Flag | Description |
|------|-------------|
| `kNATIVE_INSTANCENORM` | Use TensorRT's native implementation of InstanceNormalization instead of plugins |

Methods for managing flags:
- `setFlags(flags)`: Set all flags
- `getFlags()`: Get all flags
- `setFlag(flag)`: Enable a specific flag
- `clearFlag(flag)`: Disable a specific flag
- `getFlag(flag)`: Check if a specific flag is enabled

Sources: [NvOnnxParser.h:96-114](), [ModelImporter.hpp:73-109]()

## Plugin Support

The parser can work with plugins to implement ONNX operations not natively supported by TensorRT. The `getUsedVCPluginLibraries` method returns a list of plugin libraries that are needed for version-compatible engine serialization.

Sources: [ModelImporter.cpp:976-980](), [NvOnnxParser.h:297]()

## Model Importer Internals

The parsing process follows these steps:

1. **Deserialization**: Converting the serialized ONNX model to an internal representation
2. **Graph Traversal**: Processing the graph in topological order
3. **Node Conversion**: Converting each ONNX node to TensorRT layers
4. **Tensor Registration**: Tracking tensors and weights throughout the process
5. **Output Marking**: Marking network outputs

```mermaid
sequenceDiagram
    participant Application
    participant ModelImporter
    participant ImporterContext
    participant Parser as "ONNX Parser Functions"
    participant TensorRT as "TensorRT Network"
    
    Application->>ModelImporter: parse(onnxModel)
    ModelImporter->>ModelImporter: parseWithWeightDescriptors(onnxModel)
    ModelImporter->>Parser: deserializeOnnxModel(onnxModel)
    ModelImporter->>ModelImporter: importModel(model)
    ModelImporter->>ImporterContext: importInputs(graph)
    ModelImporter->>Parser: parseGraph(graph)
    
    loop For each node in topological order
        Parser->>Parser: parseNode(node)
        Parser->>ImporterContext: registerTensor(outputTensor)
        Parser->>TensorRT: Add TensorRT layer
    end
    
    ModelImporter->>TensorRT: Mark outputs
    ModelImporter-->>Application: Return success/failure
```

Sources: [ModelImporter.cpp:338-392](), [ModelImporter.cpp:727-890]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [onnx_backend_test.py](onnx_backend_test.py)
- [onnx_tensorrt/__init__.py](onnx_tensorrt/__init__.py)
- [onnx_tensorrt/backend.py](onnx_tensorrt/backend.py)
- [onnx_tensorrt/tensorrt_engine.py](onnx_tensorrt/tensorrt_engine.py)

</details>



The ONNX-TensorRT Python API provides a standardized interface for converting ONNX models to TensorRT engines and running inference. This API implements the ONNX backend specification, making it compatible with standard ONNX workflows while leveraging TensorRT's optimized inference capabilities.

For information about the underlying C++ implementation, see [C++ API](#4.1).

## Module Structure

The Python API is organized into the following modules:

```mermaid
graph TD
    subgraph "onnx_tensorrt package"
        init["__init__.py\nVersion and imports"] --> backend["backend.py\nONNX backend implementation"]
        backend --> engine["tensorrt_engine.py\nTensorRT execution engine"]
    end
    
    user["User Application"] --> init
```

Sources: [onnx_tensorrt/__init__.py](), [onnx_tensorrt/backend.py](), [onnx_tensorrt/tensorrt_engine.py]()

## Core Components

The Python API consists of four main components that work together to provide the ONNX to TensorRT conversion and execution capabilities:

```mermaid
classDiagram
    class TensorRTBackend {
        <<ONNX Backend>>
        +prepare(model, device, **kwargs)
        +run_model(model, inputs, device, **kwargs)
        +run_node(node, inputs, device)
        +supports_device(device_str)
    }
    
    class TensorRTBackendRep {
        <<Model Representation>>
        -builder: trt.Builder
        -network: trt.Network
        -parser: trt.OnnxParser
        -config: trt.BuilderConfig
        -engine: Engine
        -dynamic: bool
        +run(inputs)
        -_build_engine(inputs)
    }
    
    class Engine {
        <<TensorRT Execution>>
        -engine: trt.ICudaEngine
        -context: trt.IExecutionContext
        -inputs: List[Binding]
        -outputs: List[Binding]
        -stream: pycuda.driver.Stream
        +run(inputs)
        +run_no_dma()
    }
    
    class Binding {
        <<Memory Management>>
        -name: str
        -is_input: bool
        -dtype: np.dtype
        -shape: tuple
        -_host_buf
        -_device_buf
        +host_buffer
        +device_buffer
        +get_async(stream)
    }
    
    TensorRTBackend ..> TensorRTBackendRep: creates
    TensorRTBackendRep *-- Engine: contains
    Engine *-- Binding: contains
```

Sources: [onnx_tensorrt/backend.py:228-270](), [onnx_tensorrt/backend.py:35-187](), [onnx_tensorrt/tensorrt_engine.py:87-139](), [onnx_tensorrt/tensorrt_engine.py:10-52]()

## Entry Points

The primary functions exposed by the API for users are:

| Function | Description |
|----------|-------------|
| `prepare(model, device='CUDA:0', **kwargs)` | Converts an ONNX model to a TensorRT engine |
| `run_model(model, inputs, device='CUDA:0', **kwargs)` | Compiles and runs an ONNX model in one step |
| `run_node(node, inputs, device='CUDA:0')` | Runs a single ONNX operation node |
| `supports_device(device_str)` | Checks if a device is supported (only CUDA is supported) |

Sources: [onnx_tensorrt/backend.py:267-270]()

## Execution Flow

The following diagram illustrates the execution flow from ONNX model to inference results:

```mermaid
sequenceDiagram
    participant User
    participant Backend as "TensorRTBackend"
    participant Rep as "TensorRTBackendRep"
    participant Parser as "trt.OnnxParser"
    participant Builder as "trt.Builder"
    participant Engine as "Engine class"
    participant CUDA as "CUDA Stream"
    
    User->>Backend: prepare(model)
    Backend->>Rep: new TensorRTBackendRep(model, device)
    Rep->>Builder: create_network()
    Rep->>Parser: parse(model_str)
    
    alt static shapes
        Rep->>Builder: build_serialized_network()
        Rep->>Engine: new Engine(engine)
    end
    
    Rep-->>User: backend_rep
    
    User->>Rep: run(inputs)
    
    alt dynamic shapes
        Rep->>Rep: _build_engine(inputs)
        Rep->>Engine: new Engine(engine)
    end
    
    Rep->>Engine: run(inputs)
    Engine->>Engine: Check input validity
    Engine->>CUDA: Copy inputs to device
    Engine->>CUDA: execute_async_v3()
    Engine->>CUDA: Copy outputs to host
    Engine->>Engine: stream.synchronize()
    Engine-->>Rep: results
    Rep-->>User: outputs_tuple
```

Sources: [onnx_tensorrt/backend.py:35-187](), [onnx_tensorrt/backend.py:148-187](), [onnx_tensorrt/tensorrt_engine.py:107-135]()

## The TensorRTBackendRep Class

The `TensorRTBackendRep` class handles the ONNX-to-TensorRT conversion process:

1. Creates a TensorRT network from an ONNX model
2. Configures the TensorRT builder
3. Builds a TensorRT engine (immediately for static shapes, deferred for dynamic shapes)
4. Provides a `run()` method for inference

Key initialization parameters:

| Parameter | Description |
|-----------|-------------|
| `model` | ONNX model (ModelProto object or serialized string) |
| `device` | CUDA device to use (e.g., 'CUDA:0') |
| `max_workspace_size` | Maximum GPU memory for TensorRT workspace (default: 1<<28) |
| `serialize_engine` | Whether to serialize the built engine |
| `verbose` | Enable verbose logging during build and execution |

Sources: [onnx_tensorrt/backend.py:35-101]()

## The Engine Class

The `Engine` class wraps a TensorRT engine and handles inference execution:

```mermaid
graph TD
    subgraph "Engine Initialization"
        Init["Engine.__init__()"] --> CreateBindings["Create Bindings"]
        CreateBindings --> AllocateBuffers["Allocate GPU/CPU Buffers"]
        AllocateBuffers --> CreateContext["Create Execution Context"]
    end
    
    subgraph "Engine Execution"
        Run["Engine.run()"] --> ValidateInputs["check_input_validity()"]
        ValidateInputs --> CopyToGPU["Copy inputs to GPU"]
        CopyToGPU --> Execute["context.execute_async_v3()"]
        Execute --> CopyFromGPU["Copy outputs from GPU"]
        CopyFromGPU --> Sync["stream.synchronize()"]
    end
```

Sources: [onnx_tensorrt/tensorrt_engine.py:87-139]()

## The Binding Class

The `Binding` class manages memory for inputs and outputs:

1. Handles lazy allocation of host and device memory
2. Provides type and shape information for tensors
3. Manages asynchronous data transfer between host and device

```mermaid
graph TD
    BindingInit["Binding.__init__()"] --> StoreMeta["Store tensor metadata"]
    
    subgraph "Memory Management"
        HostBuffer["host_buffer property"] --> LazyAllocHost["Allocate pagelocked memory if needed"]
        DeviceBuffer["device_buffer property"] --> LazyAllocDevice["Allocate GPU memory if needed"]
        GetAsync["get_async(stream)"] --> CopyDeviceToHost["Copy device to host memory"]
    end
    
    CheckValidity["check_input_validity()"] --> CheckShape["Check input tensor shape"]
    CheckValidity --> CheckDtype["Check input tensor dtype"]
```

Sources: [onnx_tensorrt/tensorrt_engine.py:10-52](), [onnx_tensorrt/tensorrt_engine.py:61-84]()

## Data Type Support

The Python API maps between TensorRT and NumPy data types:

| TensorRT Type | NumPy Type |
|---------------|------------|
| FLOAT | np.float32 |
| HALF | np.float16 |
| INT8 | np.int8 |
| BOOL | np.bool_ |
| INT32 | np.int32 |
| INT64 | np.int64 |

Sources: [onnx_tensorrt/tensorrt_engine.py:23-30]()

## Dynamic Shape Support

The Python API supports models with dynamic input shapes:

1. When a model with dynamic shapes is prepared, engine building is deferred
2. During the first call to `run()`, the engine is built based on the actual input dimensions
3. The optimization profile is set to match the provided input shapes

```python
# For a network with dynamic input shape:
engine = prepare(dynamic_model)
# Engine building happens here with the actual input shape
outputs = engine.run(input_data)
```

Sources: [onnx_tensorrt/backend.py:76-92](), [onnx_tensorrt/backend.py:102-136](), [onnx_tensorrt/backend.py:155-156]()

## Usage Examples

### Basic Usage

```python
import onnx
import numpy as np
from onnx_tensorrt.backend import prepare

# Load an ONNX model
model = onnx.load("model.onnx")

# Prepare the model for TensorRT inference
engine = prepare(model, device='CUDA:0')

# Create input data
input_data = np.random.randn(1, 3, 224, 224).astype(np.float32)

# Run inference
outputs = engine.run(input_data)

# Access the output by name
result = outputs.output_name
```

### Running a Specific Node

```python
import onnx
import numpy as np
from onnx_tensorrt.backend import run_node

# Create an ONNX node
node = onnx.helper.make_node(
    'Add',
    inputs=['x', 'y'],
    outputs=['z']
)

# Create input data
x = np.array([1, 2, 3]).astype(np.float32)
y = np.array([4, 5, 6]).astype(np.float32)

# Run the node
result = run_node(node, [x, y])
```

Sources: [onnx_tensorrt/backend.py:228-270](), [onnx_tensorrt/backend.py:35-187](), [onnx_tensorrt/backend.py:205-226]()

## Error Handling

The Python API provides detailed error information:

1. ONNX parsing errors include node information and description
2. Input validation errors check for shape and dtype mismatches
3. Type conversion is attempted for INT64 to INT32 when possible

Example of error handling during ONNX parsing:

```python
if not self.parser.parse(model_str):
    error = self.parser.get_error(0)
    msg = "While parsing node number %i:\n" % error.node()
    msg += ("%s:%i In function %s:\n[%i] %s" %
            (error.file(), error.line(), error.func(),
             error.code(), error.desc()))
    raise RuntimeError(msg)
```

Sources: [onnx_tensorrt/backend.py:63-69](), [onnx_tensorrt/tensorrt_engine.py:61-84]()

## Limitations

- Only CUDA devices are supported (`supports_device()` checks if the device type is CUDA)
- INT64 inputs are automatically converted to INT32 when possible
- Not all ONNX operators are supported by TensorRT (see the `onnx_backend_test.py` for supported ops)
- Some operations have shape limitations (e.g., 4D tensors for certain operators)

Sources: [onnx_tensorrt/backend.py:263-265](), [onnx_tensorrt/tensorrt_engine.py:73-83](), [onnx_backend_test.py:20-161]()

---

# Page: ONNXIFI Backend

# ONNXIFI Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ModelImporter.cpp](ModelImporter.cpp)
- [common.hpp](common.hpp)
- [getSupportedAPITest.cpp](getSupportedAPITest.cpp)
- [onnx_trt_backend.cpp](onnx_trt_backend.cpp)

</details>



## Purpose and Scope

The ONNXIFI (Open Neural Network Exchange Interface) Backend component provides a standardized interface for deploying ONNX models on NVIDIA TensorRT. It implements the [ONNXIFI specification](https://github.com/onnx/onnx/blob/main/docs/ONNXIFI.md) for hardware acceleration of ONNX models, allowing machine learning frameworks to transparently use TensorRT's optimized execution without needing to directly integrate with TensorRT's native API. This document covers the implementation details of the ONNXIFI backend in ONNX-TensorRT, its architecture, and how it interfaces with both the ONNX models and the TensorRT engine.

For information about the TensorRT model conversion process, see [Model Importer](#2.1). For details about the C++ API, see [C++ API](#4.1).

## Architecture Overview

The ONNXIFI Backend implementation follows a layered architecture that bridges the gap between the ONNXIFI standard interface and TensorRT's engine. The system handles device detection, model parsing, execution context creation, and synchronized inference.

```mermaid
flowchart TD
    subgraph "ONNXIFI Standard Interface"
        onnxGetBackendIDs["onnxGetBackendIDs()"]
        onnxInitBackend["onnxInitBackend()"]
        onnxInitGraph["onnxInitGraph()"]
        onnxSetGraphIO["onnxSetGraphIO()"]
        onnxRunGraph["onnxRunGraph()"]
        onnxEvent["onnxEvent Functions"]
    end

    subgraph "TensorRT ONNXIFI Implementation"
        BackendID["OnnxTensorRTBackendID"]
        BackendRep["OnnxTensorRTBackendRep"]
        GraphRep["GraphRep"]
        EventSystem["OnnxTensorRTEvent"]
    end

    subgraph "TensorRT Core"
        Builder["nvinfer1::IBuilder"]
        Network["nvinfer1::INetworkDefinition"]
        Parser["nvonnxparser::IParser"]
        Engine["nvinfer1::ICudaEngine"]
        Context["nvinfer1::IExecutionContext"]
    end

    onnxGetBackendIDs --> BackendID
    onnxInitBackend --> BackendRep
    onnxInitGraph --> GraphRep
    onnxSetGraphIO --> GraphRep
    onnxRunGraph --> GraphRep
    onnxEvent --> EventSystem
    
    BackendRep --> Builder
    BackendRep --> Network
    BackendRep --> Parser
    GraphRep --> Engine
    GraphRep --> Context
    
    Parser -.-> |"Parses ONNX model"| Network
    Builder -.-> |"Builds engine from network"| Engine
    Engine -.-> |"Creates execution context"| Context
```

Sources: [onnx_trt_backend.cpp:134-252](), [onnx_trt_backend.cpp:253-332](), [onnx_trt_backend.cpp:334-380](), [onnx_trt_backend.cpp:143-217]()

## Core Components

### ONNXIFI Backend Classes

```mermaid
classDiagram
    class OnnxTensorRTBackendID {
        +int device_id
        +OnnxTensorRTBackendID(int i)
    }
    
    class OnnxTensorRTBackendRep {
        -TRT_Logger trt_logger
        -cudaStream_t stream
        -std::shared_ptr~nvinfer1::IBuilder~ trt_builder_
        -std::shared_ptr~nvinfer1::INetworkDefinition~ trt_network_
        -std::shared_ptr~nvonnxparser::IParser~ parser_
        -int device_id_
        -size_t max_batch_size_
        -size_t max_workspace_size_
        +OnnxTensorRTBackendRep(const OnnxTensorRTBackendID&)
        +ImportModel(void const*, size_t, uint32_t, onnxTensorDescriptorV1 const*)
        +buildCudaEngine()
        +max_batch_size()
        +device_id()
        +stream()
    }
    
    class OnnxTensorRTEvent {
        -std::mutex mutex_
        -std::atomic<bool> fired_
        -cudaStream_t stream_
        -cudaEvent_t event_
        +OnnxTensorRTEvent(cudaStream_t)
        +Signal()
        +Wait()
        +CheckState(onnxEventState*)
    }
    
    class GraphRep {
        -std::shared_ptr~nvinfer1::ICudaEngine~ trt_engine_
        -std::shared_ptr~nvinfer1::IExecutionContext~ trt_executor_
        -std::vector~void*~ bindings_
        -std::unordered_map~std::string, const onnxTensorDescriptorV1*~ input_map_
        -std::unordered_map~std::string, const onnxTensorDescriptorV1*~ output_map_
        -std::unordered_map~std::string, void*~ device_buffers_
        -int device_id_
        -size_t max_batch_size_
        -size_t batch_size_
        -cudaStream_t stream_
        +GraphRep(OnnxTensorRTBackendRep*)
        +InitIO(uint32_t, const onnxTensorDescriptorV1*, uint32_t, const onnxTensorDescriptorV1*)
        +Run()
        -ClearDeviceBuffers()
        -CheckAndBindTensor(const nvinfer1::Dims&, const onnxTensorDescriptorV1&, bool)
    }
    
    OnnxTensorRTBackendID <-- OnnxTensorRTBackendRep : references
    OnnxTensorRTBackendRep <-- GraphRep : creates and uses
    OnnxTensorRTBackendRep <-- OnnxTensorRTEvent : creates events using stream
```

Sources: [onnx_trt_backend.cpp:134-141](), [onnx_trt_backend.cpp:143-217](), [onnx_trt_backend.cpp:253-332](), [onnx_trt_backend.cpp:334-380]()

### Data Flow During Execution

```mermaid
sequenceDiagram
    participant Client
    participant onnxifiAPI as "ONNXIFI API"
    participant BackendRep as "OnnxTensorRTBackendRep"
    participant GraphRep
    participant TensorRT as "TensorRT Engine"
    participant CUDA as "CUDA Runtime"
    
    Client->>onnxifiAPI: onnxGetBackendIDs()
    onnxifiAPI->>Client: backendIDs
    
    Client->>onnxifiAPI: onnxInitBackend(backendID)
    onnxifiAPI->>BackendRep: create
    BackendRep->>CUDA: cudaStreamCreate()
    BackendRep->>onnxifiAPI: backend handle
    
    Client->>onnxifiAPI: onnxInitGraph(backend, onnxModel)
    onnxifiAPI->>BackendRep: ImportModel(onnxModel)
    BackendRep->>TensorRT: parseWithWeightDescriptors()
    onnxifiAPI->>GraphRep: create
    GraphRep->>TensorRT: buildCudaEngine()
    GraphRep->>onnxifiAPI: graph handle
    
    Client->>onnxifiAPI: onnxSetGraphIO(graph, inputs, outputs)
    onnxifiAPI->>GraphRep: InitIO(inputs, outputs)
    GraphRep->>TensorRT: createExecutionContext()
    
    Client->>onnxifiAPI: onnxInitEvent(backend)
    onnxifiAPI->>Client: inputFence
    
    Client->>onnxifiAPI: onnxRunGraph(graph, inputFence, outputFence)
    onnxifiAPI->>GraphRep: Run()
    GraphRep->>CUDA: cudaMemcpyAsync(inputs)
    GraphRep->>TensorRT: enqueue(batch_size, bindings)
    GraphRep->>CUDA: cudaMemcpyAsync(outputs)
    onnxifiAPI->>Client: outputFence
    
    Client->>onnxifiAPI: onnxWaitEvent(outputFence.event)
    onnxifiAPI->>CUDA: cudaEventSynchronize()
    
    Client->>onnxifiAPI: onnxReleaseGraph/Backend/Event
```

Sources: [onnx_trt_backend.cpp:596-628](), [onnx_trt_backend.cpp:919-936](), [onnx_trt_backend.cpp:1027-1070](), [onnx_trt_backend.cpp:1074-1091](), [onnx_trt_backend.cpp:1093-1124]()

## Implementation Details

### Backend Identification and Initialization

The ONNXIFI Backend implementation in ONNX-TensorRT begins with device discovery. The system identifies all available CUDA devices and creates corresponding backend IDs:

1. `onnxGetBackendIDs()`: Discovers CUDA devices and creates `OnnxTensorRTBackendID` objects for each.
2. `onnxInitBackend()`: Creates an `OnnxTensorRTBackendRep` for a specific device, initializing TensorRT components.

Each backend ID is essentially a CUDA device identifier, while the backend representation contains the TensorRT builder, network, and parser objects needed for model conversion and execution.

```cpp
// Backend ID simply wraps a CUDA device ID
struct OnnxTensorRTBackendID {
    OnnxTensorRTBackendID(int i) : device_id(i) {}
    int device_id{0};
};

// Backend representation contains TensorRT components
class OnnxTensorRTBackendRep {
    // TensorRT components
    std::shared_ptr<nvinfer1::IBuilder> trt_builder_{nullptr};
    std::shared_ptr<nvinfer1::INetworkDefinition> trt_network_{nullptr};
    std::shared_ptr<nvonnxparser::IParser> parser_{nullptr};
    // CUDA components
    cudaStream_t stream_;
    int device_id_{0};
    // Configuration
    size_t max_batch_size_{128};
    size_t max_workspace_size_{1024UL * 1024UL * 1024UL * 2UL};
    // ...
};
```

Sources: [onnx_trt_backend.cpp:134-141](), [onnx_trt_backend.cpp:253-332](), [onnx_trt_backend.cpp:596-628](), [onnx_trt_backend.cpp:919-936]()

### Model Parsing and Graph Creation

When a client wants to execute an ONNX model, it follows these steps:

1. Call `onnxInitGraph()` with the ONNX model and backend handle
2. The backend calls `ImportModel()` to parse the ONNX model using TensorRT's parser
3. A `GraphRep` object is created, which builds a TensorRT engine from the network

The `GraphRep` is the core execution component, managing the TensorRT engine, execution context, and memory bindings:

```cpp
class GraphRep {
    // TensorRT execution components
    std::shared_ptr<nvinfer1::ICudaEngine> trt_engine_{nullptr};
    std::shared_ptr<nvinfer1::IExecutionContext> trt_executor_{nullptr};
    // Memory management
    std::vector<void*> bindings_;
    std::unordered_map<std::string, const onnxTensorDescriptorV1*> input_map_;
    std::unordered_map<std::string, const onnxTensorDescriptorV1*> output_map_;
    std::unordered_map<std::string, void*> device_buffers_;
    // ...
};
```

The `ImportModel` method in `OnnxTensorRTBackendRep` uses `nvonnxparser::IParser` to convert the ONNX model to a TensorRT network, handling any conversion errors and translating them to appropriate ONNXIFI status codes.

Sources: [onnx_trt_backend.cpp:282-310](), [onnx_trt_backend.cpp:334-380](), [onnx_trt_backend.cpp:1027-1070]()

### Input/Output Configuration and Memory Management

Once a graph is created, the client configures inputs and outputs using `onnxSetGraphIO()`. This function:

1. Validates input and output tensor descriptors
2. Registers input and output tensors with the graph
3. Allocates device memory for CPU-based tensors
4. Sets up binding points for the TensorRT execution context

The `InitIO` method in `GraphRep` handles this process, checking tensor shapes, data types, and memory types. It supports both CPU memory (`ONNXIFI_MEMORY_TYPE_CPU`) and CUDA memory (`ONNXIFI_MEMORY_TYPE_CUDA_BUFFER`). For CPU memory, it allocates corresponding device buffers for copying data during execution.

```cpp
onnxStatus GraphRep::InitIO(uint32_t inputsCount, 
                            const onnxTensorDescriptorV1* inputDescriptors, 
                            uint32_t outputsCount,
                            const onnxTensorDescriptorV1* outputDescriptors) {
    // Clear existing device buffers
    ClearDeviceBuffers();
    
    // Register inputs
    for (unsigned i = 0; i < inputsCount; ++i) {
        // Validate and register input tensors
        // ...
    }
    
    // Register outputs
    for (unsigned i = 0; i < outputsCount; ++i) {
        // Validate and register output tensors
        // ...
    }
    
    // Check and bind all tensors to TensorRT engine
    for (int b = 0; b < trt_engine_->getNbBindings(); ++b) {
        // Bind input or output tensor
        // ...
    }
    
    // Create execution context
    trt_executor_ = infer_object(trt_engine_->createExecutionContext());
    return ONNXIFI_STATUS_SUCCESS;
}
```

Sources: [onnx_trt_backend.cpp:391-428](), [onnx_trt_backend.cpp:431-531](), [onnx_trt_backend.cpp:1074-1091]()

### Execution and Synchronization

The execution process is handled by `onnxRunGraph()`, which:

1. Waits for the input fence event to signal readiness
2. Calls `GraphRep::Run()` to execute the TensorRT engine
3. Creates and signals an output fence event to indicate completion

The actual execution in `GraphRep::Run()` involves:

1. Copying input data from CPU to GPU (if needed)
2. Executing the TensorRT engine with the provided bindings
3. Copying output data from GPU to CPU (if needed)

```cpp
onnxStatus GraphRep::Run() {
    CudaDeviceGuard guard(device_id_);
    
    // Copy input data to device if necessary
    for (auto kv : device_buffers_) {
        auto it = input_map_.find(kv.first);
        if (it != input_map_.end()) {
            cudaMemcpyAsync(kv.second, (void*)(it->second->buffer),
                           GetTensorFootprint(*it->second),
                           cudaMemcpyHostToDevice, stream_);
        }
        // ...
    }
    
    // Run TensorRT engine
    trt_executor_->enqueue(batch_size_, bindings_.data(), stream_, nullptr);
    
    // Copy output data to host if necessary
    for (auto kv : device_buffers_) {
        auto it = output_map_.find(kv.first);
        if (it != output_map_.end()) {
            cudaMemcpyAsync((void*)(it->second->buffer), kv.second,
                           GetTensorFootprint(*it->second),
                           cudaMemcpyDeviceToHost, stream_);
        }
        // ...
    }
    
    return ONNXIFI_STATUS_SUCCESS;
}
```

The event system is used for synchronization. The `OnnxTensorRTEvent` class wraps CUDA events to provide synchronization primitives for the ONNXIFI interface:

```cpp
class OnnxTensorRTEvent {
    // Synchronization primitives
    std::mutex mutex_;
    std::atomic<bool> fired_{false};
    cudaStream_t stream_{0};
    cudaEvent_t event_;
    
    // Methods for signaling and waiting
    onnxStatus Signal();
    onnxStatus Wait();
    onnxStatus CheckState(onnxEventState* state);
};
```

Sources: [onnx_trt_backend.cpp:143-217](), [onnx_trt_backend.cpp:532-570](), [onnx_trt_backend.cpp:1093-1124]()

## ONNXIFI API Implementation

The ONNX-TensorRT ONNXIFI Backend implements all required functions from the ONNXIFI specification. The following table summarizes these functions and their purposes:

| Function | Purpose |
|----------|---------|
| `onnxGetBackendIDs` | Discover available TensorRT backend IDs (CUDA devices) |
| `onnxReleaseBackendID` | Release resources for a backend ID |
| `onnxGetBackendInfo` | Query capabilities and properties of a backend |
| `onnxGetBackendCompatibility` | Check if an ONNX model is compatible with a backend |
| `onnxInitBackend` | Initialize a backend with configuration properties |
| `onnxReleaseBackend` | Release resources for a backend |
| `onnxInitEvent` | Create a synchronization event |
| `onnxSignalEvent` | Signal an event as completed |
| `onnxWaitEvent` | Wait for an event to be signaled |
| `onnxGetEventState` | Query the state of an event |
| `onnxReleaseEvent` | Release resources for an event |
| `onnxInitGraph` | Create an executable graph from an ONNX model |
| `onnxSetGraphIO` | Configure inputs and outputs for a graph |
| `onnxRunGraph` | Execute a graph with the specified inputs and outputs |
| `onnxReleaseGraph` | Release resources for a graph |

Each function implements error handling using a try-catch mechanism wrapped in the `OnnxifiTryCatch` helper function to convert C++ exceptions to ONNXIFI status codes.

Sources: [onnx_trt_backend.cpp:572-594](), [onnx_trt_backend.cpp:596-1137]()

## Error Handling

The ONNXIFI Backend implementation includes thorough error handling that translates TensorRT and CUDA errors into standardized ONNXIFI status codes. When errors occur during model parsing, tensor validation, or execution, appropriate status codes are returned:

```cpp
onnxStatus OnnxTensorRTBackendRep::ImportModel(...) {
    // ...
    if (!succeeded) {
        const auto num_errors = parser_->getNbErrors();
        if (num_errors > 0) {
            const auto* error = parser_->getError(num_errors - 1);
            // ...
            switch (error->code()) {
                case nvonnxparser::ErrorCode::kMEM_ALLOC_FAILED: 
                    return ONNXIFI_STATUS_NO_SYSTEM_MEMORY;
                case nvonnxparser::ErrorCode::kMODEL_DESERIALIZE_FAILED: 
                    return ONNXIFI_STATUS_INVALID_PROTOBUF;
                case nvonnxparser::ErrorCode::kINVALID_VALUE: 
                    return ONNXIFI_STATUS_UNSUPPORTED_ATTRIBUTE;
                case nvonnxparser::ErrorCode::kINVALID_GRAPH:
                case nvonnxparser::ErrorCode::kINVALID_NODE: 
                    return ONNXIFI_STATUS_INVALID_MODEL;
                case nvonnxparser::ErrorCode::kUNSUPPORTED_NODE:
                case nvonnxparser::ErrorCode::kUNSUPPORTED_GRAPH: 
                    return ONNXIFI_STATUS_UNSUPPORTED_OPERATOR;
                default: 
                    return ONNXIFI_STATUS_INTERNAL_ERROR;
            }
        }
    }
    // ...
}
```

Source: [onnx_trt_backend.cpp:282-310]()

## Usage Flow

The typical usage flow for the ONNXIFI backend follows these steps:

1. **Discover and select a backend**
   - Call `onnxGetBackendIDs()` to get available backends
   - Choose a backend based on its properties via `onnxGetBackendInfo()`

2. **Initialize the backend and create a graph**
   - Call `onnxInitBackend()` to create a backend
   - Call `onnxInitGraph()` with an ONNX model to create a graph

3. **Configure inputs and outputs**
   - Prepare input and output tensor descriptors
   - Call `onnxSetGraphIO()` to configure the graph

4. **Execute the graph**
   - Initialize input and output fences with `onnxInitEvent()`
   - Fill input tensors with data
   - Call `onnxRunGraph()` to execute
   - Wait for completion using `onnxWaitEvent()` on the output fence
   - Process the results from output tensors

5. **Cleanup resources**
   - Release the graph, backend, and events using the respective release functions

Source: [onnx_trt_backend.cpp:596-1137]()

## Integration with ONNX-TensorRT

The ONNXIFI Backend integrates with the core ONNX-TensorRT functionality through the `ModelImporter` and parser components. When a model is imported, it leverages the same parsing functionality used by the C++ and Python APIs, ensuring consistent behavior across all interfaces.

```mermaid
flowchart LR
    subgraph "ONNX-TensorRT APIs"
        CPP["C++ API"]
        Python["Python API"]
        ONNXIFI["ONNXIFI Backend"]
    end
    
    subgraph "Core Components"
        ModelImporter["ModelImporter"]
        Parser["nvonnxparser::IParser"]
        OpImporters["Operator Importers"]
    end
    
    subgraph "TensorRT"
        Network["Network Definition"]
        Engine["CUDA Engine"]
    end
    
    CPP --> ModelImporter
    Python --> CPP
    ONNXIFI --> Parser
    Parser --> ModelImporter
    ModelImporter --> OpImporters
    ModelImporter --> Network
    Network --> Engine
```

The ONNXIFI Backend primarily uses the parser interface rather than directly using the `ModelImporter` class, but both ultimately utilize the same core conversion logic. This ensures that model compatibility and behavior is consistent regardless of which API is used.

Sources: [onnx_trt_backend.cpp:282-310](), [ModelImporter.cpp:479-577]()

## Conclusion

The ONNXIFI Backend in ONNX-TensorRT provides a standard, framework-agnostic way to accelerate ONNX models using TensorRT. It bridges the gap between the ONNXIFI specification and TensorRT's optimized execution capabilities, offering efficient inference with proper memory management and synchronization. The implementation handles device discovery, model parsing, memory management, and execution synchronization, making it suitable for integration into larger machine learning workflows and frameworks.

---

# Page: Model Refitting

# Model Refitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ModelImporter.cpp](ModelImporter.cpp)
- [ModelRefitter.hpp](ModelRefitter.hpp)
- [WeightsContext.cpp](WeightsContext.cpp)
- [WeightsContext.hpp](WeightsContext.hpp)

</details>



## Purpose and Scope

This document explains the model refitting functionality in the ONNX-TensorRT library. Model refitting allows for updating weights in an existing TensorRT engine without rebuilding the entire engine. This can be significantly faster than recreating the engine when only weights (not structure) change, such as after fine-tuning a model.

For information about general architecture, see [Architecture](#2), and for weight handling details, see [Shape and Weight Handling](#2.3).

## Overview of Model Refitting

Model refitting leverages TensorRT's native refitting capabilities to update weights in place. The refitting process takes a new ONNX model with updated weights and applies those weight changes to an existing TensorRT engine.

```mermaid
flowchart TD
    subgraph "Input"
        onnx["New ONNX Model\nwith Updated Weights"]
        trtEngine["Existing TensorRT\nEngine"]
    end
    
    subgraph "ONNX-TensorRT Refitter"
        refitter["ModelRefitter"]
        weightsContext["WeightsContext"]
        onnxParsing["Parse ONNX Weights"]
        weightMapping["Map ONNX Weights to\nTensorRT Weights"]
        batchNorm["Special Node Handling\n(BatchNorm, etc.)"]
    end
    
    subgraph "Output"
        updatedEngine["Updated TensorRT Engine\nwith New Weights"]
    end
    
    onnx --> onnxParsing
    trtEngine --> refitter
    onnxParsing --> weightMapping
    weightMapping --> refitter
    weightsContext --> onnxParsing
    refitter --> batchNorm
    refitter --> updatedEngine
```

Sources: [ModelRefitter.hpp:32-86](), [WeightsContext.hpp:14-104]()

## The ModelRefitter Class

The `ModelRefitter` class implements the `nvonnxparser::IParserRefitter` interface, providing the primary API for refitting operations. It uses TensorRT's `IRefitter` under the hood for the actual weight updates.

```mermaid
classDiagram
    class IParserRefitter {
        <<interface>>
        +refitFromBytes(void* serializedOnnxModel, size_t size, char* modelPath) bool
        +refitFromFile(char* onnxModelFile) bool
        +getNbErrors() int32_t
        +getError(index) IParserError
        +clearErrors() void
    }
    
    class ModelRefitter {
        -nvinfer1::IRefitter* mRefitter
        -nvinfer1::ILogger* mLogger
        -WeightsContext mWeightsContext
        -ONNX_NAMESPACE::ModelProto onnx_model
        -size_t nestedDepth
        -std::set<std::string> mBatchNormWeightNames
        -int64_t mBatchNormWeightSuffixCounter
        -size_t successfullyRefittedWeights
        -std::unordered_set<std::string> refittableWeights
        -std::unordered_set<std::string> refittedWeights
        -std::vector<Status> mErrors
        +refitFromBytes(void* serializedOnnxModel, size_t size, char* modelPath) bool
        +refitFromFile(char* onnxModelFile) bool
        +getNbErrors() int32_t
        +getError(index) IParserError
        +clearErrors() void
        -getRefittableWeights() std::unordered_set<std::string>
        -refitOnnxWeights(ModelProto) void
        -refitOnnxGraph(GraphProto) void
        -refitOnnxNode(NodeProto, GraphProto) void
        -refitOnnxBatchNormNode(NodeProto, GraphProto) void
        -refitOnnxConstantNode(NodeProto, std::string) void
        -refitOnnxIfNode(NodeProto) void
        -refitOnnxLoopNode(NodeProto) void
        -refitOnnxScanNode(NodeProto) void
    }
    
    class WeightsContext {
        -ILogger* mLogger
        -std::vector<BufferPtr> mWeightBuffers
        -std::string mOnnxFileLocation
        +convertOnnxWeights(TensorProto, ShapedWeights*, bool) bool
        +createTempWeights(ShapedWeights::DataType, Dims) ShapedWeights
        +createNamedWeights(...) ShapedWeights
        +getFP32Values(ShapedWeights) float*
    }
    
    IParserRefitter <|-- ModelRefitter : implements
    ModelRefitter --> WeightsContext : uses
```

Sources: [ModelRefitter.hpp:31-106](), [WeightsContext.hpp:20-103]()

### Key Components

The `ModelRefitter` class contains several important components:

1. **mRefitter**: The TensorRT `IRefitter` object that performs the actual weight updates
2. **mWeightsContext**: Manages weight ownership and conversions
3. **refittableWeights**: Set of weights that can be refitted in the engine
4. **refittedWeights**: Set of weights that have been successfully refitted 
5. **Error handling**: Tracks errors during refitting through the `mErrors` vector

Sources: [ModelRefitter.hpp:32-56]()

## Refitting Process

The refitting process follows these general steps:

1. Load the new ONNX model with updated weights
2. Identify which weights in the TensorRT engine can be refitted
3. Parse weights from the ONNX model
4. Map ONNX weights to their corresponding TensorRT weights
5. Apply the weight updates to the TensorRT engine
6. Handle special node types that require custom weight processing (e.g., BatchNorm)
7. Report success or errors

```mermaid
sequenceDiagram
    participant Client
    participant ModelRefitter
    participant WeightsContext
    participant TRTRefitter
    
    Client->>ModelRefitter: refitFromBytes() or refitFromFile()
    ModelRefitter->>ModelRefitter: Parse ONNX model
    ModelRefitter->>TRTRefitter: getAll() (get refittable weights)
    TRTRefitter-->>ModelRefitter: refittableWeights
    ModelRefitter->>ModelRefitter: refitOnnxWeights()
    
    loop For each graph in model
        ModelRefitter->>ModelRefitter: refitOnnxGraph()
        
        loop For each node in graph
            ModelRefitter->>ModelRefitter: refitOnnxNode()
            alt if Constant node
                ModelRefitter->>ModelRefitter: refitOnnxConstantNode()
            else if BatchNorm node
                ModelRefitter->>ModelRefitter: refitOnnxBatchNormNode()
            else if node with subgraph
                ModelRefitter->>ModelRefitter: refitOnnxIfNode()/refitOnnxLoopNode()/refitOnnxScanNode()
            end
            
            ModelRefitter->>WeightsContext: convertOnnxWeights()
            WeightsContext-->>ModelRefitter: ShapedWeights
            ModelRefitter->>TRTRefitter: setWeights()
            TRTRefitter-->>ModelRefitter: success/failure
        end
    end
    
    ModelRefitter->>TRTRefitter: refitWeightsIfRequired()
    TRTRefitter-->>ModelRefitter: success/failure
    ModelRefitter-->>Client: refitting result
```

Sources: [ModelRefitter.hpp:57-73]()

## Special Node Handling

The refitter has special handling for various ONNX node types:

### BatchNorm Nodes

BatchNorm nodes require special processing because the ONNX representation uses multiple weights (scale, bias, mean, variance) while TensorRT may have consolidated these. The refitter extracts all required parameters and updates them correctly.

### Nodes with Subgraphs

The refitter handles nodes that contain subgraphs:
- If nodes
- Loop nodes
- Scan nodes

For these nodes, the refitter recursively processes the subgraphs, applying weight updates to all nested nodes.

### Constant Nodes

Constant nodes in ONNX often represent weights directly. The refitter maps these constants to their corresponding weights in the TensorRT engine.

Sources: [ModelRefitter.hpp:70-73](), [ModelRefitter.hpp:63-64]()

## Working with Weights

The `WeightsContext` class plays a crucial role in the refitting process by:

1. Converting ONNX weights to the appropriate format for TensorRT
2. Handling data type conversions (e.g., FP16 to FP32)
3. Creating and managing temporary weights
4. Ensuring weight ownership is maintained throughout the refitting process

```mermaid
flowchart LR
    subgraph "ONNX Weight Types"
        onnxFloat["FLOAT"]
        onnxFp16["FLOAT16"]
        onnxInt8["INT8"]
        onnxInt32["INT32"]
        onnxDouble["DOUBLE"]
        onnxBF16["BFLOAT16"]
    end
    
    subgraph "WeightsContext"
        convertWeights["convertOnnxWeights()"]
        createTemp["createTempWeights()"]
        conversion["Type Conversions"]
    end
    
    subgraph "TensorRT Compatible Types"
        trtFloat["FLOAT"]
        trtFp16["FLOAT16"]
        trtInt8["INT8"]
        trtInt32["INT32"]
    end
    
    onnxFloat --> convertWeights
    onnxFp16 --> convertWeights
    onnxInt8 --> convertWeights
    onnxInt32 --> convertWeights
    onnxDouble --> convertWeights --> conversion
    onnxBF16 --> convertWeights --> conversion
    
    conversion --> createTemp
    createTemp --> trtFloat
    createTemp --> trtFp16
    createTemp --> trtInt8
    createTemp --> trtInt32
```

Sources: [WeightsContext.cpp:15-467](), [WeightsContext.hpp:44-97]()

## Using the ModelRefitter API

The `ModelRefitter` class provides two main methods for refitting:

1. `refitFromBytes`: Update weights from a serialized ONNX model in memory
2. `refitFromFile`: Update weights from an ONNX model file

```cpp
// Example usage
nvinfer1::IBuilder* builder = ...; // Create TensorRT builder
nvinfer1::INetworkDefinition* network = ...; // Create network definition
nvinfer1::ICudaEngine* engine = ...; // Build engine

// Create refitter
nvinfer1::IRefitter* trtRefitter = builder->createRefitter(*engine, logger);
nvonnxparser::IParserRefitter* refitter = new onnx2trt::ModelRefitter(trtRefitter, logger);

// Refit from file
bool success = refitter->refitFromFile("updated_model.onnx");

// Check for errors
if (!success) {
    for (int i = 0; i < refitter->getNbErrors(); i++) {
        auto* error = refitter->getError(i);
        // Handle error
    }
}

// Clean up
delete refitter;
```

Sources: [ModelRefitter.hpp:83-85](), [ModelRefitter.hpp:87-105]()

## Error Handling

The `ModelRefitter` class provides methods for checking and retrieving errors that occurred during the refitting process:

- `getNbErrors()`: Returns the number of errors that occurred
- `getError(index)`: Returns a specific error by index
- `clearErrors()`: Clears all errors

This allows for detailed debugging of any issues that occur during refitting.

Sources: [ModelRefitter.hpp:87-105]()

## Limitations and Considerations

When using model refitting, it's important to consider:

1. **Only weights can be refitted**: The structure of the network cannot be changed
2. **All weights must have the same shape**: The shapes of weights in the new model must match the shapes in the existing engine
3. **Data type limitations**: Some data type conversions are supported (e.g., DOUBLE to FLOAT), but not all
4. **Nested subgraphs**: There's a limit to how deeply nested subgraphs can be (typically 24 levels)

Sources: [ModelRefitter.hpp:46-49](), [WeightsContext.cpp:194-467]()

---

# Page: Data Types and Precision

# Data Types and Precision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [docs/operators.md](docs/operators.md)
- [half.h](half.h)
- [ieee_half.h](ieee_half.h)

</details>



This document describes the various data types supported by ONNX-TensorRT and how precision is handled during the conversion process from ONNX models to TensorRT engines. For information about the overall model conversion process, see [Model Importer](#2.1).

## Supported Data Types

ONNX-TensorRT supports a range of data types to accommodate different precision requirements in deep learning workloads. The following table summarizes the supported data types:

| Data Type | Description | Support Level |
|-----------|-------------|---------------|
| FLOAT32 (FP32) | 32-bit floating point | Fully supported |
| FLOAT16 (FP16) | 16-bit floating point | Fully supported |
| BFLOAT16 (BF16) | Brain Floating Point (16-bit) | Fully supported |
| INT32 | 32-bit signed integer | Fully supported |
| INT64 | 64-bit signed integer | Fully supported |
| BOOL | Boolean | Fully supported |
| DOUBLE | 64-bit floating point | Limited support (cast to FLOAT32) |
| INT8 | 8-bit signed integer | Supported as quantized type |
| INT4 | 4-bit signed integer | Supported as quantized type |
| FP8 | 8-bit floating point | Supported as quantized type |
| FP4 | 4-bit floating point | Supported as quantized type |
| UINT8 | 8-bit unsigned integer | Input/output tensors only |

Sources: [docs/operators.md:6-13]()

## Data Type Flow During Conversion

The following diagram illustrates how data types are handled during the ONNX to TensorRT conversion process:

```mermaid
flowchart LR
    subgraph "ONNX Model"
        ONNXTensors["ONNX Tensors\nwith Various Data Types"]
    end

    subgraph "ONNX-TensorRT Parser"
        ModelImporter["ModelImporter"]
        ImporterContext["ImporterContext"]
        TypeMapper["Type Mapping & Conversion"]
        WeightsHandler["ShapedWeights Handling"]
    end

    subgraph "TensorRT Engine"
        TRTNetwork["TensorRT Network"]
        TRTLayers["TensorRT Layers"]
    end

    ONNXTensors --> ModelImporter
    ModelImporter --> TypeMapper
    TypeMapper --> ImporterContext
    ImporterContext --> WeightsHandler
    WeightsHandler --> TRTNetwork
    TRTNetwork --> TRTLayers

    classDef default fill:#f9f,stroke:#333,stroke-width:1px;
```

Sources: [half.h:33-35]()

## Type Mapping and Conversions

ONNX-TensorRT performs type mapping between ONNX data types and TensorRT native types. The following diagram shows the relationship between these types:

```mermaid
graph TD
    subgraph "ONNX Data Types"
        ONNX_FP32["FLOAT"]
        ONNX_FP16["FLOAT16"]
        ONNX_INT32["INT32"]
        ONNX_INT64["INT64"]
        ONNX_BOOL["BOOL"]
        ONNX_DOUBLE["DOUBLE"]
        ONNX_INT8["INT8"]
        ONNX_UINT8["UINT8"]
        ONNX_BF16["BFLOAT16"]
        ONNX_FP8["FP8"]
        ONNX_FP4["FP4"]
        ONNX_INT4["INT4"]
    end

    subgraph "TensorRT Data Types"
        TRT_FP32["kFLOAT"]
        TRT_FP16["kHALF"]
        TRT_INT32["kINT32"]
        TRT_INT8["kINT8"]
        TRT_BOOL["kBOOL"]
        TRT_BF16["kBF16"]
        TRT_FP8["kFP8"]
    end

    ONNX_FP32 --> TRT_FP32
    ONNX_FP16 --> TRT_FP16
    ONNX_INT32 --> TRT_INT32
    ONNX_INT64 -- "Converted" --> TRT_INT32
    ONNX_BOOL --> TRT_BOOL
    ONNX_DOUBLE -- "Cast & Clamped" --> TRT_FP32
    ONNX_INT8 --> TRT_INT8
    ONNX_UINT8 -- "Input/Output Only" --> TRT_INT8
    ONNX_BF16 --> TRT_BF16
    ONNX_FP8 --> TRT_FP8
    ONNX_FP4 -- "Quantized" --> TRT_FP16
    ONNX_INT4 -- "Quantized" --> TRT_INT8

    classDef default fill:#f9f,stroke:#333,stroke-width:1px;
```

Sources: [docs/operators.md:6-13]()

## Special Handling for Different Data Types

### FP16 (Half-Precision) Handling

ONNX-TensorRT includes a custom IEEE 754-based half-precision floating-point implementation. The half-precision data type (FP16) is represented by the `float16` typedef, which is an alias for `half_float::half`.

```mermaid
classDiagram
    class half {
        +half()
        +half(float rhs)
        +operator float()
        +operator=(float rhs)
        -uint16 data_
    }
    
    class float16 {
        <<typedef>>
    }
    
    float16 --|> half : is a
    
    classDef default fill:#f9f,stroke:#333,stroke-width:1px;
```

Sources: [half.h:33-35](), [ieee_half.h:1092-1215]()

The `half` class enables:
- Construction from and conversion to single-precision float
- Basic arithmetic operations
- Proper handling of special values (INF, NaN)
- IEEE-compliant rounding modes

### Quantized Types (INT8, INT4, FP8, FP4)

INT8, INT4, FP8, and FP4 are treated as "Quantized Types" in TensorRT. Support for these types is available only through quantization from a floating-point type with higher precision. These types allow for model compression and acceleration but require special handling.

Key points about quantized types:
- They require explicit quantization steps
- Typically used with QuantizeLinear and DequantizeLinear operators
- May have restrictions on zero point values

Sources: [docs/operators.md:11-11]()

### Limited Support for DOUBLE

While ONNX models can contain DOUBLE (64-bit floating point) values, TensorRT has limited support for this type. When DOUBLE values are encountered:

1. The values are cast down to FLOAT32 (32-bit floating point)
2. Values outside the range of FLOAT32 are clamped to `±FLT_MAX`

This behavior is important to consider when working with models that contain large magnitude values that require high precision.

Sources: [docs/operators.md:9-9]()

## Data Type Restrictions in Operators

Different ONNX operators support different subsets of data types. The operator support matrix specifies which data types are supported for each operator. Here's a summary of some common patterns:

1. **Full-precision operations**: Most mathematical operations (Add, Mul, Div, etc.) support FP32, FP16, BF16, and often INT32/INT64
2. **Neural network layers**: Operators like Conv, BatchNormalization, and pooling layers typically support FP32, FP16, and BF16
3. **Boolean operations**: And, Or, Not, and Xor support only BOOL type
4. **Type-specific operations**: Some operators are designed for specific types only

Some examples of operator restrictions:
- `QuantizeLinear`: `y_zero_point` must be 0
- `DequantizeLinear`: `x_zero_point` must be 0
- `Cast`: Supports conversion between FP32, FP16, BF16, INT32, INT64, UINT8, and BOOL

Sources: [docs/operators.md:15-214]()

## Data Type Handling in ImporterContext

The ImporterContext class manages tensors and their data types throughout the conversion process. It provides methods for registering tensors, creating temporary weights with specific data types, and converting between different precision formats.

```mermaid
classDiagram
    class ImporterContext {
        -INetworkDefinition* network
        -StringMap~TensorOrWeights~ mTensors
        -WeightsContext mWeightsContext
        +registerTensor()
        +createNamedTempWeights()
    }
    
    class WeightsContext {
        +convertOnnxWeights()
        +createTempWeights()
    }
    
    class ShapedWeights {
        +DataType type
        +void* values
        +nvinfer1::Dims shape
        +size_bytes()
    }
    
    ImporterContext --> WeightsContext : contains
    WeightsContext --> ShapedWeights : creates
    
    classDef default fill:#f9f,stroke:#333,stroke-width:1px;
```

The `ShapedWeights` class holds the weight data along with its type information, providing a consistent interface for handling weights of different precisions.

## Precision Selection and Optimization

When converting from ONNX to TensorRT, the precision used in the resulting TensorRT engine can have significant impacts on:

1. **Inference speed**: Lower precision typically results in faster inference
2. **Memory usage**: Lower precision reduces memory footprint
3. **Accuracy**: Higher precision generally provides better accuracy

TensorRT provides mechanisms to build engines with different precision profiles:

- FP32 for highest accuracy
- FP16 for balanced performance and accuracy
- INT8 for maximum performance (requires calibration)
- Mixed precision for optimized performance

While ONNX-TensorRT preserves the precision information from the ONNX model, TensorRT's optimization process may automatically select optimal precision for different parts of the network based on the builder configuration.

## Compatibility Considerations

When working with different precision types in ONNX-TensorRT, keep these compatibility considerations in mind:

1. **DOUBLE precision loss**: Double-precision values are truncated to single-precision, which may affect results
2. **INT64 handling**: INT64 values are often converted to INT32, which may cause overflow for large values
3. **Quantized type requirements**: Working with quantized types like INT8 requires proper quantization steps
4. **Hardware-specific support**: Not all hardware accelerators support all precision types (especially for newer types like BF16, FP8)

For optimal model conversion, it's recommended to design ONNX models with TensorRT's supported data types and precision limitations in mind.

# Data Types and Precision

<max_thinking_length>32002</max_thinking_length>