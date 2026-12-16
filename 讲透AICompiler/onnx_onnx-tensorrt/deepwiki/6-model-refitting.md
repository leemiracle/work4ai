<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-tensorrt · page 6 Model Refitting · fetched 2026-11-17 -->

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

