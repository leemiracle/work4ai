<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-tensorrt · page 1 Overview · fetched 2026-11-17 -->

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

