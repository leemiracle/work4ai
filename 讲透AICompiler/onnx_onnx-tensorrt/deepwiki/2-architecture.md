<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-tensorrt · page 2 Architecture · fetched 2026-11-17 -->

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

