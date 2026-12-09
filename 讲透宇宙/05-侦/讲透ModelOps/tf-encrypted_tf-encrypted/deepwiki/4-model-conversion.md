<!-- source: DeepWiki mcp.deepwiki.com · repo tf-encrypted/tf-encrypted · page 4 Model Conversion · fetched 2026-11-28 -->

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/convert/convert.py](tf_encrypted/convert/convert.py)

</details>



## Purpose and Scope

This document covers tf-encrypted's model conversion system, which transforms TensorFlow and ONNX models into tf-encrypted's secure computation format. The conversion pipeline enables existing plaintext models to be executed under secure multi-party computation protocols without requiring model retraining.

For information about the resulting Keras-compatible API after conversion, see [Keras Integration](#5). For details about the underlying MPC protocols that execute the converted models, see [MPC Protocols](#3.1).

## Conversion Pipeline Overview

The tf-encrypted model conversion system follows a multi-stage pipeline that standardizes different input formats through ONNX before generating secure computation graphs:

```mermaid
graph TB
    subgraph "Input Models"
        TFModel["TensorFlow Model (.pb)"]
        KerasModel["tf.keras.Model"]
        ONNXModel["ONNX Model (.onnx)"]
        ModelProto["onnx.ModelProto"]
    end
    
    subgraph "Conversion Pipeline"
        tf2onnx["tf2onnx.convert.from_keras"]
        ONNXLoader["onnx.load"]
        ModelProtoStage["ONNX ModelProto"]
    end
    
    subgraph "TFE Conversion"
        Converter["tf_encrypted.convert.Converter"]
        InitializerBuilder["_build_initializer"]
        NodeBuilder["_build_node"]
        ForwardBuilder["_build_forward"]
        BackwardBuilder["_build_backward"]
    end
    
    subgraph "Output"
        DefinedModel["DefinedModel (BaseModel)"]
        TFENodes["TFE Nodes"]
        ForwardFunc["Forward Function"]
        BackwardFunc["Backward Function"]
    end
    
    TFModel --> tf2onnx
    KerasModel --> tf2onnx
    ONNXModel --> ONNXLoader
    ModelProto --> ModelProtoStage
    
    tf2onnx --> ModelProtoStage
    ONNXLoader --> ModelProtoStage
    
    ModelProtoStage --> Converter
    Converter --> InitializerBuilder
    Converter --> NodeBuilder
    Converter --> ForwardBuilder
    Converter --> BackwardBuilder
    
    InitializerBuilder --> DefinedModel
    NodeBuilder --> TFENodes
    ForwardBuilder --> ForwardFunc
    BackwardBuilder --> BackwardFunc
    
    TFENodes --> DefinedModel
    ForwardFunc --> DefinedModel
    BackwardFunc --> DefinedModel
```

Sources: [tf_encrypted/convert/convert.py:51-109]()

## Supported Input Formats

The `Converter` class accepts multiple input model formats:

| Format | File Extension | Processing Method |
|--------|----------------|------------------|
| TensorFlow SavedModel | `.pb` | `tf.keras.load_model` → `tf2onnx.convert.from_keras` |
| Keras Model | N/A (object) | `tf2onnx.convert.from_keras` |
| ONNX Model | `.onnx` | `onnx.load` |
| ONNX ModelProto | N/A (object) | Direct processing |

All input formats are normalized to ONNX `ModelProto` format before TFE conversion begins. The system uses `tf2onnx` optimizers by default, with the ability to disable specific optimizations like batch normalization fusion.

Sources: [tf_encrypted/convert/convert.py:76-108]()

## The Converter Class

The `Converter` class manages the entire conversion process and maintains state during model transformation:

```mermaid
graph TB
    subgraph "Converter State"
        Config["config: Config"]
        Protocol["protocol: Protocol"]
        Initializers["initializers: dict"]
        TrainableWeights["trainable_weights: list"]
        NodeOp["node_op: dict"]
    end
    
    subgraph "Conversion Methods"
        Convert["convert()"]
        BuildInitializer["_build_initializer()"]
        BuildNode["_build_node()"]
        BuildForward["_build_forward()"]
        BuildBackward["_build_backward()"]
    end
    
    subgraph "Dependencies"
        GetConfig["get_config()"]
        SetProtocol["tfe.set_protocol()"]
        BuildNodeFunc["build_node()"]
        ModelProvider["model_provider: Player"]
    end
    
    Config --> Convert
    Protocol --> Convert
    GetConfig --> Config
    SetProtocol --> Protocol
    
    Convert --> BuildInitializer
    Convert --> BuildNode
    Convert --> BuildForward
    Convert --> BuildBackward
    
    BuildNodeFunc --> BuildNode
    ModelProvider --> BuildNode
    
    BuildInitializer --> Initializers
    BuildNode --> TrainableWeights
    BuildNode --> NodeOp
```

The constructor accepts optional `config` and `protocol` parameters, defaulting to global TFE settings. The `model_provider` parameter specifies which player will provide the model weights during secure computation.

Sources: [tf_encrypted/convert/convert.py:31-50](), [tf_encrypted/convert/convert.py:68-75]()

## Conversion Process Details

### Initializer Extraction

The `_build_initializer` method extracts model weights from ONNX initializers:

```mermaid
graph LR
    subgraph "ONNX Initializer"
        InitName["initializer.name"]
        InitDims["initializer.dims"]
        InitDataType["initializer.data_type"]
        InitRawData["initializer.raw_data"]
    end
    
    subgraph "Processing"
        MapDataType["TENSOR_TYPE_TO_NP_TYPE"]
        NumpyFromBuffer["np.frombuffer()"]
        Reshape["data.reshape()"]
        TensorConvert["tf.convert_to_tensor()"]
    end
    
    subgraph "Output"
        TFTensor["tf.Tensor"]
        InitializersDict["initializers[name]"]
    end
    
    InitDataType --> MapDataType
    InitRawData --> NumpyFromBuffer
    InitDims --> Reshape
    
    MapDataType --> NumpyFromBuffer
    NumpyFromBuffer --> Reshape
    Reshape --> TensorConvert
    TensorConvert --> TFTensor
    TFTensor --> InitializersDict
```

Sources: [tf_encrypted/convert/convert.py:171-182]()

### Node Building

The `_build_node` method constructs TFE computation nodes from ONNX graph nodes:

- Maps ONNX node inputs to either initializers or input shapes
- Calls `build_node` function from the nodes module to create TFE nodes
- Tracks output shapes for subsequent nodes

Sources: [tf_encrypted/convert/convert.py:184-208]()

### Forward Function Generation

The `_build_forward` method creates a closure that executes the model's forward pass:

```python
def forward_function(x):
    node_outputs = {}
    # Map inputs
    for index, input in enumerate(model_proto.graph.input):
        node_outputs[input.name] = x[index]
    # Execute nodes sequentially
    for node in nodes:
        # ... process each node
    # Return outputs
    return res
```

Sources: [tf_encrypted/convert/convert.py:210-231]()

## DefinedModel Output

The conversion process produces a `DefinedModel` class that extends `BaseModel` and provides the interface for secure computation:

```mermaid
graph TB
    subgraph "DefinedModel Components"
        TFENodes["tfe_nodes: dict"]
        ForwardFunc["forward_func: callable"]
        BackwardBuilder["backward_builder: callable"]
        Weights["weights: list"]
        BackwardFunc["backward_func: callable"]
    end
    
    subgraph "BaseModel Interface"
        Call["call(inputs)"]
        Backward["backward(d_y)"]
        Compile["compile(optimizer, loss)"]
    end
    
    subgraph "Runtime Dependencies"
        TFETensor["TFETensor inputs"]
        Optimizer["optimizer"]
        Loss["loss function"]
    end
    
    TFENodes --> Call
    ForwardFunc --> Call
    BackwardFunc --> Backward
    BackwardBuilder --> Compile
    
    TFETensor --> Call
    Optimizer --> Compile
    Loss --> Compile
    
    Call --> TFETensor
    Backward --> TFETensor
```

Key characteristics:
- **Lazy backward function creation**: The backward function is only built when `compile()` is called
- **TFETensor compatibility**: All inputs and outputs must be `TFETensor` instances
- **Weight aggregation**: Collects weights from all TFE nodes for optimization

Sources: [tf_encrypted/convert/convert.py:110-169]()

## Integration with MPC Protocols

The converted model integrates with tf-encrypted's protocol system through several mechanisms:

- **Protocol specification**: The `Converter` accepts a protocol parameter or uses the global protocol
- **Model provider**: Weights are associated with a specific player in the MPC setup
- **TFETensor operations**: All computations use protocol-specific tensor operations
- **Secure gradients**: The backward pass uses secure gradient computation

The conversion process is protocol-agnostic, allowing the same converted model to work with different MPC protocols (Pond, ABY3, SecureNN) by changing the global protocol configuration.

Sources: [tf_encrypted/convert/convert.py:42-46](), [tf_encrypted/convert/convert.py:68-75]()

---

