<!-- source: DeepWiki mcp.deepwiki.com · repo lutzroeder/netron · page 3 Model Loading System · fetched 2026-11-19 -->

# Model Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/coreml.js](source/coreml.js)
- [source/keras.js](source/keras.js)
- [source/mlir.js](source/mlir.js)
- [source/mxnet.js](source/mxnet.js)
- [source/onnx.js](source/onnx.js)
- [source/openvino.js](source/openvino.js)
- [source/paddle.js](source/paddle.js)
- [source/python.js](source/python.js)
- [source/pytorch-metadata.json](source/pytorch-metadata.json)
- [source/pytorch.js](source/pytorch.js)
- [source/tf.js](source/tf.js)
- [source/view.js](source/view.js)
- [test/models.json](test/models.json)
- [tools/pytorch_script.py](tools/pytorch_script.py)

</details>



The Model Loading System is responsible for identifying, loading, and parsing machine learning model files across different frameworks and formats. It provides a unified interface for handling over 20 different ML model formats including PyTorch, ONNX, TensorFlow, Keras, and many others.

For information about the core data structures used to represent loaded models, see [Core Data Structures](#3.2). For details about framework-specific implementations, see [Framework-Specific Loaders](#3.3).

## Architecture Overview

The Model Loading System follows a factory pattern where each supported format has its own `ModelFactory` implementation. The system uses a two-phase approach: format identification (`match`) followed by model loading (`open`).

```mermaid
graph TB
    subgraph "Model Loading Flow"
        User[User] --> |"file"| View[view.View]
        View --> |"context"| MFS[view.ModelFactoryService]
        MFS --> |"match()"| Factories[ModelFactory instances]
        Factories --> |"format match"| MFS
        MFS --> |"open()"| Factory[Selected ModelFactory]
        Factory --> |"Model"| View
        View --> |"Graph"| Renderer[Graph Renderer]
    end
    
    subgraph "ModelFactory Implementations"
        PytorchFactory[pytorch.ModelFactory]
        OnnxFactory[onnx.ModelFactory]
        TfFactory[tf.ModelFactory]
        KerasFactory[keras.ModelFactory]
        Other[15+ Other Factories]
    end
    
    Factories -.-> PytorchFactory
    Factories -.-> OnnxFactory
    Factories -.-> TfFactory
    Factories -.-> KerasFactory
    Factories -.-> Other
```

Sources: [source/view.js:27-28](), [source/view.js:417](), [source/view.js:424](), [source/pytorch.js:11-49](), [source/onnx.js:6-46](), [source/tf.js:10-234]()

## ModelFactoryService

The `view.ModelFactoryService` acts as the central coordinator for all model loading operations. It maintains a registry of format-specific factories and orchestrates the format detection and loading process.

### Format Detection Process

```mermaid
sequenceDiagram
    participant User
    participant View as view.View
    participant MFS as ModelFactoryService
    participant Factory1 as pytorch.ModelFactory
    participant Factory2 as onnx.ModelFactory
    participant FactoryN as Other Factories
    
    User->>View: "open(file)"
    View->>MFS: "accept(file, size)"
    
    loop For each registered factory
        MFS->>Factory1: "match(context)"
        Factory1-->>MFS: "match result / null"
        MFS->>Factory2: "match(context)"
        Factory2-->>MFS: "match result / null"
        MFS->>FactoryN: "match(context)"
        FactoryN-->>MFS: "match result / null"
    end
    
    MFS-->>View: "format supported / unsupported"
    
    Note over User,FactoryN: If format supported, proceed to loading
    
    View->>MFS: "open(context)"
    MFS->>Factory1: "open(context)"
    Factory1->>Factory1: "parse model"
    Factory1-->>MFS: "Model instance"
    MFS-->>View: "Model instance"
```

Sources: [source/view.js:417](), [source/view.js:420-452]()

### Context Object

The loading system uses a `context` object to encapsulate file information and provide utilities for format detection:

| Property | Type | Purpose |
|----------|------|---------|
| `identifier` | string | File name/path |
| `stream` | Stream | File content stream |
| `type` | string | Detected format type |
| `value` | any | Format-specific parsed data |

Sources: [source/pytorch.js:13-19](), [source/onnx.js:8-34]()

## Format Matching Strategies

Different model formats use various strategies for identification:

### File Extension Based
```javascript
// OpenVINO XML format detection
const tags = await context.tags('xml');
if (tags.has('net')) {
    return context.set('openvino.xml');
}
```

### Binary Signature Based  
```javascript
// Core ML binary signature detection
const signature = [0x12, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00];
if (stream.peek(signature.length).every((value, index) => value === signature[index])) {
    return context.set('coreml.pb');
}
```

### Content Structure Based
```javascript
// PyTorch container detection
const container = await pytorch.Container.open(context);
if (container) {
    return context.set(container.type, container);
}
```

Sources: [source/openvino.js:91-95](), [source/coreml.js:13-22](), [source/pytorch.js:14-18]()

## Model Factory Interface

Each format implements a consistent `ModelFactory` interface:

```mermaid
classDiagram
    class ModelFactory {
        <<interface>>
        +match(context) Promise~Context~
        +open(context) Promise~Model~
        +filter(context, match) boolean
    }
    
    class PytorchModelFactory {
        +match(context) Promise~Context~
        +open(context) Promise~Model~
        +filter(context, match) boolean
    }
    
    class OnnxModelFactory {
        +match(context) Promise~Context~  
        +open(context) Promise~Model~
        +filter(context, match) boolean
    }
    
    class TensorFlowModelFactory {
        +match(context) Promise~Context~
        +open(context) Promise~Model~
        +filter(context, match) boolean
    }
    
    ModelFactory <|-- PytorchModelFactory
    ModelFactory <|-- OnnxModelFactory  
    ModelFactory <|-- TensorFlowModelFactory
```

### Key Methods

- **`match(context)`**: Determines if the factory can handle the given file format
- **`open(context)`**: Creates a Model instance from the parsed content
- **`filter(context, match)`**: Resolves conflicts when multiple formats match

Sources: [source/pytorch.js:11-49](), [source/onnx.js:6-46](), [source/tf.js:10-244]()

## Container Format Support

The system supports various container and archive formats that may contain models:

### Archive Types
- **ZIP archives**: Extracted and contents analyzed
- **TAR archives**: Both compressed and uncompressed  
- **HDF5 files**: Hierarchical data format (Keras weights)
- **Protocol Buffers**: Binary and text formats

### Multi-file Models
Many formats consist of multiple files that must be loaded together:

```mermaid
graph LR
    subgraph "TensorFlow SavedModel"
        SM[saved_model.pb]
        V[variables/]
        A[assets/]
    end
    
    subgraph "PyTorch Model"  
        PT[model.pt]
        CODE[code/]
        DATA[data/]
    end
    
    subgraph "OpenVINO Model"
        XML[model.xml]
        BIN[model.bin]
    end
    
    subgraph "Keras Model"
        JSON[model.json] 
        H5[weights.h5]
    end
```

Sources: [source/tf.js:252-264](), [source/pytorch.js:44-48](), [source/openvino.js:102-131](), [source/keras.js:66-77]()

## Error Handling and Validation

The loading system includes comprehensive error handling:

### Format Validation
```javascript
try {
    const reader = await context.read('protobuf.binary');
    model = coreml.proto.Model.decode(reader);
} catch (error) {
    const message = error && error.message ? error.message : error.toString();
    throw new coreml.Error(`File format is not coreml.Model (${message.replace(/\.$/, '')}).`);
}
```

### Error Recovery
The system attempts graceful degradation when encountering issues:
- Partial model loading when some components are missing
- Fallback format detection when primary methods fail
- Warning generation for non-critical parsing errors

Sources: [source/coreml.js:90-96](), [source/view.js:380-414]()

## Test Model Coverage

The system maintains an extensive test suite covering format variations:

```mermaid
pie title "Test Model Distribution"
    "PyTorch" : 150
    "ONNX" : 100  
    "TensorFlow" : 80
    "Keras" : 60
    "Caffe" : 90
    "Other Formats" : 120
```

The test models include various scenarios:
- Valid models for format verification
- Invalid/corrupted files for error handling
- Edge cases and format variations
- Quantized and specialized model types

Sources: [test/models.json:1-10]()

---

