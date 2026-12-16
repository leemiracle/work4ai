<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-tensorrt · page 4 API Reference · fetched 2026-11-17 -->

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

