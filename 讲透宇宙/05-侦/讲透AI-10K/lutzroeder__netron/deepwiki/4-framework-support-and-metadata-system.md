<!-- source: DeepWiki mcp.deepwiki.com · repo lutzroeder/netron · page 4 Framework Support and Metadata System · fetched 2026-11-19 -->

# Framework Support and Metadata System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/armnn-metadata.json](source/armnn-metadata.json)
- [source/caffe2-metadata.json](source/caffe2-metadata.json)
- [source/dagre.js](source/dagre.js)
- [source/dl4j-metadata.json](source/dl4j-metadata.json)
- [source/grapher.css](source/grapher.css)
- [source/grapher.js](source/grapher.js)
- [source/keras-metadata.json](source/keras-metadata.json)
- [source/onnx-metadata.json](source/onnx-metadata.json)
- [source/tf-metadata.json](source/tf-metadata.json)
- [source/torch-metadata.json](source/torch-metadata.json)
- [source/worker.js](source/worker.js)

</details>



## Overview

The Framework Support and Metadata System provides detailed operation definitions and type information for machine learning frameworks supported by Netron. The metadata system consists of comprehensive JSON files that define operations, their parameters, types, and usage examples for each supported framework.

This system enables Netron to:
- Display human-readable operation names and descriptions
- Show parameter types and constraints
- Provide contextual help and documentation
- Validate operation usage and compatibility
- Support framework-specific visualization features

For information about how these metadata files are consumed by the model loading process, see [Model Loading System](#3).

**Framework Metadata Architecture**

```mermaid
flowchart TD
    subgraph "Framework Metadata System"
        ModelFactory["ModelFactoryService"] --> MetadataLoader["Metadata Loader"]
        
        MetadataLoader --> ONNXMeta["onnx-metadata.json"]
        MetadataLoader --> TFMeta["tf-metadata.json"] 
        MetadataLoader --> KerasMeta["keras-metadata.json"]
        MetadataLoader --> Caffe2Meta["caffe2-metadata.json"]
        MetadataLoader --> ArmNNMeta["armnn-metadata.json"]
        MetadataLoader --> TorchMeta["torch-metadata.json"]
        MetadataLoader --> DL4JMeta["dl4j-metadata.json"]
        
        ONNXMeta --> EnrichedModel["Enriched Model"]
        TFMeta --> EnrichedModel
        KerasMeta --> EnrichedModel
        Caffe2Meta --> EnrichedModel
        ArmNNMeta --> EnrichedModel
        TorchMeta --> EnrichedModel
        DL4JMeta --> EnrichedModel
        
        EnrichedModel --> GraphRenderer["grapher.Graph"]
        GraphRenderer --> DagreLayout["dagre.layout"]
        DagreLayout --> Visualization["SVG Visualization"]
    end
```

Sources: [source/onnx-metadata.json](), [source/tf-metadata.json](), [source/keras-metadata.json](), [source/caffe2-metadata.json](), [source/armnn-metadata.json](), [source/torch-metadata.json](), [source/dl4j-metadata.json](), [source/grapher.js](), [source/dagre.js]()

## Supported Frameworks

Netron supports multiple ML frameworks through dedicated metadata files that define operations and their properties:

| Framework | Metadata File | Operations Count | Key Features |
|-----------|---------------|-----------------|--------------|
| ONNX | onnx-metadata.json | 400+ | Versioned operators, type constraints, examples |
| TensorFlow | tf-metadata.json | 1000+ | Comprehensive attribute definitions, tensor shapes |
| Keras | keras-metadata.json | 100+ | Layer-focused, categorical organization |
| Caffe2 | caffe2-metadata.json | 300+ | Operator descriptions with examples |
| Arm NN | armnn-metadata.json | 50+ | Hardware-optimized layer definitions |
| Torch (Legacy) | torch-metadata.json | 50+ | Legacy Torch/cuDNN operations |
| DeepLearning4J | dl4j-metadata.json | 20+ | Java-based framework support |

Each framework uses a specific metadata schema optimized for that framework's operation model and parameter structure.

Sources: [source/onnx-metadata.json](), [source/tf-metadata.json](), [source/keras-metadata.json](), [source/caffe2-metadata.json](), [source/armnn-metadata.json](), [source/torch-metadata.json](), [source/dl4j-metadata.json]()

## Metadata System

### Metadata Structure Variations

Different frameworks use varying metadata schemas optimized for their specific needs. The core metadata provides operation definitions, parameter specifications, and usage documentation.

**ONNX Metadata Schema**

```mermaid
classDiagram
    class ONNXOperator {
        +string name
        +string module
        +int version
        +string description
        +Attribute[] attributes
        +Input[] inputs
        +Output[] outputs
        +TypeConstraint[] type_constraints
        +Example[] examples
        +int min_input
        +int max_input
        +int min_output
        +int max_output
    }
    
    class ONNXAttribute {
        +string name
        +string type
        +string description
        +any default
        +boolean required
    }
    
    class TypeConstraint {
        +string type_param_str
        +string[] allowed_type_strs
        +string description
    }
    
    ONNXOperator "1" -- "many" ONNXAttribute
    ONNXOperator "1" -- "many" TypeConstraint
```

**TensorFlow Metadata Schema**

```mermaid
classDiagram
    class TensorFlowOperator {
        +string name
        +string summary
        +string description
        +TFAttribute[] attributes
        +TFInput[] inputs
        +TFOutput[] outputs
    }
    
    class TFAttribute {
        +string name
        +string type
        +string description
        +any default
        +int minimum
    }
    
    class TFInput {
        +string name
        +string description
        +string typeAttr
        +string numberAttr
        +boolean isRef
        +int type
    }
    
    TensorFlowOperator "1" -- "many" TFAttribute
    TensorFlowOperator "1" -- "many" TFInput
```

Sources: [source/onnx-metadata.json:1-150](), [source/tf-metadata.json:1-150]()

### Framework-Specific Metadata Examples

Each framework uses a metadata structure tailored to its operation model:

**ONNX `Abs` Operation Example**

```json
{
  "name": "Abs",
  "module": "ai.onnx",
  "version": 13,
  "description": "Absolute takes one input data (Tensor<T>) and produces one output data (Tensor<T>) where absolute value, y = abs(x), is applied to the tensor elementwise.",
  "inputs": [
    {
      "name": "X",
      "type": "T",
      "description": "Input tensor"
    }
  ],
  "min_input": 1,
  "max_input": 1,
  "outputs": [
    {
      "name": "Y", 
      "type": "T",
      "description": "Output tensor"
    }
  ],
  "min_output": 1,
  "max_output": 1,
  "type_constraints": [
    {
      "description": "Constrain input and output types to all numeric tensors.",
      "type_param_str": "T",
      "allowed_type_strs": [
        "tensor(uint8)", "tensor(uint16)", "tensor(uint32)", "tensor(uint64)",
        "tensor(int8)", "tensor(int16)", "tensor(int32)", "tensor(int64)",
        "tensor(float16)", "tensor(float)", "tensor(double)", "tensor(bfloat16)"
      ]
    }
  ]
}
```

**TensorFlow `Add` Operation Example**

```json
{
  "name": "Add",
  "summary": "Returns x + y element-wise.",
  "description": "*NOTE*: `Add` supports broadcasting. `AddN` does not...",
  "attributes": [
    {
      "name": "T",
      "type": "type",
      "description": "Must be one of the following: `bfloat16`, `float16`, `float32`, `float64`, `uint8`, `int8`, `int16`, `int32`, `int64`, `complex64`, `complex128`, `string`."
    }
  ],
  "inputs": [
    {
      "name": "x",
      "typeAttr": "T"
    },
    {
      "name": "y", 
      "typeAttr": "T"
    }
  ],
  "outputs": [
    {
      "name": "z",
      "typeAttr": "T"
    }
  ]
}
```

**Keras `LayerNormalization` Example**

```json
{
  "name": "LayerNormalization",
  "module": "keras.layers",
  "category": "Normalization",
  "description": "Layer normalization layer (Ba et al., 2016)...",
  "attributes": [
    {
      "name": "axis",
      "description": "Integer or List/Tuple. The axis or axes to normalize across..."
    },
    {
      "name": "epsilon", 
      "description": "Small float added to variance to avoid dividing by zero."
    }
  ],
  "inputs": [
    {"name": "input"},
    {"name": "gamma"},
    {"name": "beta"}
  ]
}
```

Sources: [source/onnx-metadata.json:100-150](), [source/tf-metadata.json:228-254](), [source/keras-metadata.json:319-394]()

## Graph Visualization Integration

The metadata system integrates with Netron's graph visualization components to provide rich interactive displays:

**Visualization Pipeline**

```mermaid
flowchart TD
    MetadataJSON["Framework Metadata JSON"] --> OperationInfo["Operation Information"]
    OperationInfo --> GrapherNode["grapher.Node"]
    
    GrapherNode --> NodeHeader["grapher.Node.Header"]
    GrapherNode --> ArgumentList["grapher.ArgumentList"] 
    GrapherNode --> NodeCanvas["grapher.Node.Canvas"]
    
    NodeHeader --> NodeRendering["SVG Node Rendering"]
    ArgumentList --> NodeRendering
    NodeCanvas --> NodeRendering
    
    subgraph "Layout System"
        GrapherGraph["grapher.Graph"] --> DagreLayout["dagre.layout"]
        DagreLayout --> WorkerJS["worker.js"]
        WorkerJS --> PositionedNodes["Positioned Nodes"]
    end
    
    NodeRendering --> GrapherGraph
    PositionedNodes --> FinalVisualization["Interactive SVG Graph"]
```

**Node Type Classification from Metadata**

```mermaid
flowchart LR
    subgraph "Metadata Categories"
        LayerOps["Layer Operations<br>(Conv, Dense, etc.)"]
        ActivationOps["Activation Operations<br>(ReLU, Sigmoid, etc.)"]
        PoolOps["Pooling Operations<br>(MaxPool, AvgPool, etc.)"]
        NormOps["Normalization Operations<br>(BatchNorm, LayerNorm, etc.)"]
        TensorOps["Tensor Operations<br>(Reshape, Concat, etc.)"]
    end
    
    LayerOps --> NodeTypeLayer["node-item-type-layer"]
    ActivationOps --> NodeTypeActivation["node-item-type-activation"]
    PoolOps --> NodeTypePool["node-item-type-pool"]
    NormOps --> NodeTypeNorm["node-item-type-normalization"]
    TensorOps --> NodeTypeTensor["node-item-type-tensor"]
    
    subgraph "CSS Styling"
        NodeTypeLayer --> LayerCSS["rgb(51, 85, 136)"]
        NodeTypeActivation --> ActivationCSS["rgb(112, 41, 33)"]
        NodeTypePool --> PoolCSS["rgb(51, 85, 51)"]
        NodeTypeNorm --> NormCSS["rgb(51, 85, 68)"]
        NodeTypeTensor --> TensorCSS["rgb(89, 66, 59)"]
    end
```

Sources: [source/grapher.js:326-424](), [source/grapher.css:27-37](), [source/dagre.js:8-324](), [source/worker.js:14-24]()

## Metadata Loading and Usage Flow

The metadata system integrates with model factories to enrich parsed models with operation definitions:

**Metadata Integration Sequence**

```mermaid
sequenceDiagram
    participant ModelFile as "Model File"
    participant ModelFactory as "ModelFactory"
    participant MetadataSystem as "Metadata System"
    participant GrapherSystem as "grapher.Graph"
    participant DagreLayout as "dagre.layout"
    
    ModelFile->>ModelFactory: "Load model"
    ModelFactory->>ModelFactory: "Parse binary format"
    ModelFactory->>MetadataSystem: "Load framework metadata JSON"
    MetadataSystem->>ModelFactory: "Return operation definitions"
    ModelFactory->>ModelFactory: "Enrich nodes with metadata"
    ModelFactory->>GrapherSystem: "Create graph nodes"
    GrapherSystem->>GrapherSystem: "Build SVG elements"
    GrapherSystem->>DagreLayout: "Calculate layout"
    DagreLayout->>GrapherSystem: "Return positioned nodes"
    GrapherSystem->>GrapherSystem: "Render interactive visualization"
```

This process enables:

1. **Operation Identification**: Match binary operation codes to human-readable names
2. **Parameter Validation**: Use type constraints and attribute definitions to validate model structure
3. **Documentation Display**: Show operation descriptions, input/output specifications, and examples
4. **Visual Categorization**: Apply category-based styling and organization to graph nodes
5. **Interactive Features**: Enable detailed property inspection and operation help

Sources: [source/grapher.js:106-324](), [source/dagre.js:8-58](), [source/worker.js:11-30]()

## Framework-Specific Metadata Features

Each framework's metadata is structured to support its unique operation model and parameter conventions:

### ONNX Metadata Features

- **Versioned Operations**: Multiple versions of the same operation with different capabilities
- **Type Constraints**: Detailed tensor type validation using `type_constraints` arrays
- **Comprehensive Examples**: Code examples with expected inputs and outputs
- **Module Organization**: Operations grouped by module (`ai.onnx`, `ai.onnx.ml`, etc.)

### TensorFlow Metadata Features  

- **Attribute Type System**: Rich type annotations (`type`, `shape`, `int64`, etc.)
- **Reference Parameters**: Support for reference inputs with `isRef` flag
- **Numeric Attributes**: Min/max constraints for numeric parameters
- **Comprehensive Summaries**: Brief summaries plus detailed descriptions

### Keras Metadata Features

- **Layer-Centric**: Focused on layer definitions rather than low-level operations
- **Categorical Organization**: Clear categorization (Normalization, Pool, Activation, etc.)
- **Usage Examples**: Practical code examples showing layer usage patterns
- **Flexible Attributes**: Support for complex attribute specifications

### Hardware-Specific Metadata

**Arm NN**: Optimized for ARM processors with hardware-specific attributes like `DataLayout`
**Caffe2**: Focus on operator descriptions with detailed examples and use cases
**Legacy Torch**: Support for older Torch and cuDNN operations with compatibility attributes

Sources: [source/onnx-metadata.json:1-50](), [source/tf-metadata.json:1-100](), [source/keras-metadata.json:1-50](), [source/armnn-metadata.json:1-50](), [source/caffe2-metadata.json:1-100](), [source/torch-metadata.json:1-50]()

## Metadata Maintenance and Updates

The metadata files are comprehensive resources containing hundreds to thousands of operation definitions:

**Metadata File Statistics**

| Framework | Approximate Size | Key Characteristics |
|-----------|------------------|-------------------|
| TensorFlow | ~2.7MB | Most comprehensive, 1000+ operations |
| ONNX | ~800KB | Versioned operations, detailed type constraints |
| Caffe2 | ~1MB | Extensive examples and documentation |
| Keras | ~250KB | Layer-focused, well-organized categories |
| Arm NN | ~6KB | Hardware-optimized, concise definitions |
| Torch Legacy | ~5KB | Compatibility operations for older models |
| DeepLearning4J | ~2KB | Java framework essentials |

**Metadata Update Process**

```mermaid
flowchart TD
    FrameworkUpdates["Framework Updates"] --> MetadataRefresh["Metadata Refresh Process"]
    
    MetadataRefresh --> ONNXUpdate["ONNX: Extract from operator schemas"]
    MetadataRefresh --> TFUpdate["TensorFlow: Parse operation definitions"]  
    MetadataRefresh --> KerasUpdate["Keras: Extract layer documentation"]
    
    ONNXUpdate --> ValidationProcess["Validation & Testing"]
    TFUpdate --> ValidationProcess
    KerasUpdate --> ValidationProcess
    
    ValidationProcess --> MetadataJSON["Updated Metadata JSON Files"]
    MetadataJSON --> NetronIntegration["Netron Integration Testing"]
```

This maintenance ensures Netron remains compatible with evolving ML frameworks while providing accurate operation documentation and type information.

Sources: [source/onnx-metadata.json](), [source/tf-metadata.json](), [source/keras-metadata.json](), [source/caffe2-metadata.json](), [source/armnn-metadata.json](), [source/torch-metadata.json](), [source/dl4j-metadata.json]()

## Conclusion

The Framework Support and Metadata System is a critical component of Netron that enables it to support a wide range of machine learning frameworks. By separating the schema (binary structure) from the metadata (descriptive information), Netron can efficiently:

1. Parse models from different frameworks
2. Provide rich, human-readable information about operations
3. Maintain support for new framework versions
4. Create a consistent user experience across different model types

This architecture allows Netron to act as a universal model viewer for the machine learning ecosystem.

For information on adding support for new frameworks, see [Adding Support for New Formats](#8.1).

---

