<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/glow · page 3 Model Importers · fetched 2026-11-17 -->

# Model Importers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Flags/Flags.h](include/glow/Flags/Flags.h)
- [include/glow/Importer/CommonOperatorLoader.h](include/glow/Importer/CommonOperatorLoader.h)
- [include/glow/Importer/ONNXModelLoader.h](include/glow/Importer/ONNXModelLoader.h)
- [include/glow/Optimizer/GraphOptimizer/CompilationContext.h](include/glow/Optimizer/GraphOptimizer/CompilationContext.h)
- [lib/Flags/Flags.cpp](lib/Flags/Flags.cpp)
- [lib/Importer/Caffe2ModelLoader.cpp](lib/Importer/Caffe2ModelLoader.cpp)
- [lib/Importer/ONNXModelLoader.cpp](lib/Importer/ONNXModelLoader.cpp)
- [lib/Onnxifi/HostManagerOnnxifi.cpp](lib/Onnxifi/HostManagerOnnxifi.cpp)
- [tests/unittests/Caffe2ImporterTest.cpp](tests/unittests/Caffe2ImporterTest.cpp)
- [tests/unittests/OnnxExporterTest.cpp](tests/unittests/OnnxExporterTest.cpp)
- [tests/unittests/OnnxImporterTest.cpp](tests/unittests/OnnxImporterTest.cpp)
- [tests/unittests/Repro.cpp](tests/unittests/Repro.cpp)
- [torch_glow/src/CMakeLists.txt](torch_glow/src/CMakeLists.txt)
- [torch_glow/src/CachingGraphRunner.cpp](torch_glow/src/CachingGraphRunner.cpp)
- [torch_glow/src/CachingGraphRunner.h](torch_glow/src/CachingGraphRunner.h)
- [torch_glow/src/FuseKnownPatterns.cpp](torch_glow/src/FuseKnownPatterns.cpp)
- [torch_glow/src/FuseKnownPatterns.h](torch_glow/src/FuseKnownPatterns.h)
- [torch_glow/src/GlowFuser.cpp](torch_glow/src/GlowFuser.cpp)
- [torch_glow/src/GlowFuser.h](torch_glow/src/GlowFuser.h)
- [torch_glow/src/PyTorchCommon.cpp](torch_glow/src/PyTorchCommon.cpp)
- [torch_glow/src/PyTorchCommon.h](torch_glow/src/PyTorchCommon.h)
- [torch_glow/src/PyTorchModelLoader.cpp](torch_glow/src/PyTorchModelLoader.cpp)
- [torch_glow/src/PyTorchModelLoader.h](torch_glow/src/PyTorchModelLoader.h)
- [torch_glow/src/ShapeInferenceEngine.cpp](torch_glow/src/ShapeInferenceEngine.cpp)
- [torch_glow/src/ShapeInferenceEngine.h](torch_glow/src/ShapeInferenceEngine.h)
- [torch_glow/src/TorchGlowBackend.cpp](torch_glow/src/TorchGlowBackend.cpp)
- [torch_glow/src/TorchGlowBackend.h](torch_glow/src/TorchGlowBackend.h)
- [torch_glow/src/binding.cpp](torch_glow/src/binding.cpp)

</details>



Model importers are a critical component of the Glow compiler framework, responsible for loading models from various machine learning frameworks and converting them into Glow's internal representation. This page describes the model import infrastructure in Glow, including the supported formats, architecture, and implementation details.

## Overview

Glow supports importing models from the following formats:

- **ONNX**: The Open Neural Network Exchange format, an open ecosystem for interchangeable AI models
- **Caffe2**: Facebook's deep learning framework
- **PyTorch**: PyTorch models via JIT graphs through the torch_glow integration

Each importer translates the source framework's operations, tensor layouts, and other constructs into Glow's internal representation, allowing Glow to compile and optimize the models for various hardware targets.

```mermaid
flowchart TD
    subgraph "External Models"
        ONNX["ONNX Model"]
        Caffe2["Caffe2 Model"]
        PyTorch["PyTorch JIT Graph"]
    end
    
    subgraph "Glow Model Importers"
        ONNXLoader["ONNXModelLoader"]
        Caffe2Loader["Caffe2ModelLoader"]
        PyTorchLoader["PyTorchModelLoader"]
    end
    
    subgraph "Glow Compilation Pipeline"
        GlowIR["Glow IR (Function)"]
        Optimization["Graph Optimization"]
        Backend["Backend-specific Compilation"]
        Execution["Model Execution"]
    end
    
    ONNX --> ONNXLoader
    Caffe2 --> Caffe2Loader
    PyTorch --> PyTorchLoader
    
    ONNXLoader --> GlowIR
    Caffe2Loader --> GlowIR
    PyTorchLoader --> GlowIR
    
    GlowIR --> Optimization
    Optimization --> Backend
    Backend --> Execution
```

Sources: 
- [lib/Importer/ONNXModelLoader.cpp](lib/Importer/ONNXModelLoader.cpp)
- [lib/Importer/Caffe2ModelLoader.cpp](lib/Importer/Caffe2ModelLoader.cpp)
- [torch_glow/src/PyTorchModelLoader.cpp](torch_glow/src/PyTorchModelLoader.cpp)

## Common Infrastructure

All model importers in Glow share some common functionality through base classes that handle the translation of common operations and tensor representations.

### ProtobufLoader

The `ProtobufLoader` class serves as the base for both ONNX and Caffe2 loaders, providing functionality for:

- Maintaining a mapping between external node names and Glow NodeValues
- Creating and connecting Glow nodes
- Loading tensor data
- Managing placeholder creation

### CommonOperatorLoader

The `CommonOperatorLoader` template class extends `ProtobufLoader` and provides implementations for loading operators that are common between ONNX and Caffe2, such as:

- Basic arithmetic (Add, Mul, etc.)
- Convolution and pooling
- Activations (ReLU, Sigmoid, etc.)
- Tensor operations (Concat, Reshape, etc.)

```mermaid
classDiagram
    ProtobufLoader <|-- CommonOperatorLoader
    CommonOperatorLoader <|-- ONNXModelLoader
    CommonOperatorLoader <|-- Caffe2ModelLoader
    
    class ProtobufLoader {
        -nodeValueByName: Map~string, NodeValue~
        +createAndRegisterPlaceholder()
        +getNodeValueByName()
        +getOutputs()
    }
    
    class CommonOperatorLoader~OpType, AttrType~ {
        +loadWeight()
        +mergeMultidirectionalBroadcast()
    }
    
    class ONNXModelLoader {
        +loadModel()
        +loadProto()
        +setOnnxDefineSymbol()
    }
    
    class Caffe2ModelLoader {
        +loadProto()
        +loadProtoFile()
        +getBroadcast()
    }
```

Sources:
- [include/glow/Importer/CommonOperatorLoader.h](include/glow/Importer/CommonOperatorLoader.h)
- [include/glow/Importer/ProtobufLoader.h](include/glow/Importer/ProtobufLoader.h)

## ONNX Model Loader

The `ONNXModelLoader` loads models in ONNX format (both binary and text) into Glow.

### Key Features

- Supports both binary (.onnx) and text (.onnxtxt) formats
- Maps ONNX operations to Glow operations
- Handles quantized models
- Supports dynamic shapes through symbols
- Allows customization of tensor loading through extensions

### Loading Process

```mermaid
sequenceDiagram
    participant User as Code using ONNXModelLoader
    participant Loader as ONNXModelLoader
    participant Parser as ONNX Parser
    participant Glow as Glow Function
    
    User->>Loader: loadModel(filename, funcs...)
    Loader->>Parser: parseOnnxFile(filename)
    Parser-->>Loader: Return ModelProto
    
    loop For each initializer
        Loader->>Glow: Create Constant
    end
    
    loop For each input
        Loader->>Glow: Create Placeholder
    end
    
    loop For each node
        Loader->>Loader: Map ONNX op to Glow op
        Loader->>Glow: Create Node in Function
    end
    
    loop For each output
        Loader->>Glow: Register Save node
    end
    
    Loader-->>User: Return Success
```

### Usage Example

```cpp
// Create a Glow Function.
auto *F = mod.createFunction("main");

// Load ONNX model.
Placeholder *output;
ONNXModelLoader onnxLoader("model.onnx", {}, {}, *F);

// Get output placeholder.
output = EXIT_ON_ERR(onnxLoader.getSingleOutput());

// Run network.
updateInputPlaceholdersByName(...);
EE.compile(CompilationMode::Infer);
EE.run(bindings);
```

Sources:
- [lib/Importer/ONNXModelLoader.cpp](lib/Importer/ONNXModelLoader.cpp)
- [include/glow/Importer/ONNXModelLoader.h](include/glow/Importer/ONNXModelLoader.h)
- [tests/unittests/OnnxImporterTest.cpp](tests/unittests/OnnxImporterTest.cpp)

## Caffe2 Model Loader

The `Caffe2ModelLoader` loads models in Caffe2 format into Glow.

### Key Features

- Loads network description and weights from separate files
- Maps Caffe2 operations to Glow operations
- Supports quantized models
- Handles Caffe2-specific node attributes and parameters

### Loading Process

```mermaid
sequenceDiagram
    participant User as Code using Caffe2ModelLoader
    participant Loader as Caffe2ModelLoader
    participant Parser as Caffe2 Parser
    participant Glow as Glow Function
    
    User->>Loader: Caffe2ModelLoader(netFilename, weightFilename, inputs, types, F)
    Loader->>Parser: loadProtoFile(netFilename)
    Parser-->>Loader: Return NetDef (network description)
    Loader->>Parser: loadProtoFile(weightFilename)
    Parser-->>Loader: Return NetDef (weights)
    
    loop For each tensor in weights
        Loader->>Glow: Create Constant
    end
    
    loop For each input
        Loader->>Glow: Create Placeholder
    end
    
    loop For each node in network
        Loader->>Loader: Map Caffe2 op to Glow op
        Loader->>Glow: Create Node in Function
    end
    
    Loader-->>User: Return Success
```

### Usage Example

```cpp
// Create a Glow Function.
auto *F = mod.createFunction("main");

// Create a placeholder for input data.
auto *input = mod.createPlaceholder(ElemKind::FloatTy, {1, 3, 224, 224}, "input", false);

// Load Caffe2 model.
Placeholder *output;
Caffe2ModelLoader caffe2Loader(
    "predict_net.pb", "init_net.pb",
    {"input"}, {input->getType()}, *F);

// Get output placeholder.
output = EXIT_ON_ERR(caffe2Loader.getSingleOutput());

// Run network.
updateInputPlaceholdersByName(...);
EE.compile(CompilationMode::Infer);
EE.run(bindings);
```

Sources:
- [lib/Importer/Caffe2ModelLoader.cpp](lib/Importer/Caffe2ModelLoader.cpp)
- [include/glow/Importer/Caffe2ModelLoader.h](include/glow/Importer/Caffe2ModelLoader.h)
- [tests/unittests/Caffe2ImporterTest.cpp](tests/unittests/Caffe2ImporterTest.cpp)

## PyTorch Model Loader

The `PyTorchModelLoader` is part of the torch_glow integration and loads PyTorch JIT graphs into Glow.

### Key Features

- Loads PyTorch JIT IR directly
- Maps PyTorch operations to Glow operations
- Handles PyTorch tensor types and layouts
- Supports quantized operations
- Provides extensive customization through settings

### Architecture

The PyTorch model loader is more complex than the other importers because it integrates with PyTorch's JIT system and needs to handle PyTorch's dynamic features.

```mermaid
classDiagram
    class PyTorchModelLoader {
        +Function F_
        -valueMap_: Map~Value*, ValueMapping~
        -valueMapReverse_: Map~NodeValue, Value*~
        +loadJITGraph()
        -loadNode()
        -loadConstant()
        -loadAttributes()
    }
    
    class ValueMapping {
        -mappingType_: ValueMappingType
        -correctTypes_: vector~ScalarType~
        -nodeValue_: NodeValue
        -glowIValue_: unique_ptr~GlowIValue~
        +getMappedNodeValue()
        +getMappedGlowIValue()
    }
    
    class GlowIValue {
        -tag_: GlowIValueTag
        -payload_: variant~...~
        +isInt()
        +isTensor()
        +toInt()
        +toTensor()
    }
    
    PyTorchModelLoader --> ValueMapping : uses
    ValueMapping --> GlowIValue : contains
```

### Loading Process

The PyTorch model loader follows these steps:

1. Creates a mapping from PyTorch JIT Values to Glow NodeValues and IValues
2. Loads constants and attributes from the PyTorch module
3. Processes each node in the JIT graph, translating it to Glow operations
4. Sets up input and output placeholders
5. Returns the populated Glow Function

```mermaid
sequenceDiagram
    participant User as Code using PyTorchModelLoader
    participant Loader as PyTorchModelLoader
    participant JIT as PyTorch JIT IR
    participant Glow as Glow Function
    
    User->>Loader: loadJITGraph(F, graph, inputs, settings)
    
    loop For each input
        Loader->>Glow: Create Input Placeholder
    end
    
    Loader->>Loader: loadAttributes(graph, inputs)
    
    loop For each node in graph
        Loader->>Loader: Map PyTorch op to Glow op
        Loader->>Glow: Create Node in Function
    end
    
    loop For each graph output
        Loader->>Glow: Create Output Save Node
    end
    
    Loader-->>User: Return Success
```

### Integration with CachingGraphRunner

The PyTorch model loader is typically used via the `CachingGraphRunner`, which handles model compilation, caching, and execution:

```mermaid
flowchart TD
    PyTorch["PyTorch Model"] --> |JIT Graph| CachingGraphRunner
    
    subgraph "CachingGraphRunner"
        direction TB
        graphCache["Graph Cache"] --> |Hit| getEngine
        PyTorchModelLoader --> |Miss| compileGraph
        compileGraph --> |Generate| Function["Glow Function"]
        Function --> HostManager
        getEngine --> runGraph
    end
    
    HostManager --> |Compile| CompiledFunction
    runGraph --> |Execute| Output["Execution Results"]
```

Sources:
- [torch_glow/src/PyTorchModelLoader.cpp](torch_glow/src/PyTorchModelLoader.cpp)
- [torch_glow/src/PyTorchModelLoader.h](torch_glow/src/PyTorchModelLoader.h)
- [torch_glow/src/CachingGraphRunner.cpp](torch_glow/src/CachingGraphRunner.cpp)
- [torch_glow/src/PyTorchCommon.cpp](torch_glow/src/PyTorchCommon.cpp)

## Handling Quantized Models

All three model importers support loading quantized models, preserving quantization information throughout the compilation process.

### Key Components for Quantization

1. **Scale and Offset Loading**: Importers extract scale and offset values from the source model
2. **Type Conversion**: Maps source quantization types to Glow's quantized types
3. **Range Adjustment**: Handles different quantization ranges between frameworks
4. **Special Nodes**: Support for framework-specific quantized operations

### Quantized Tensor Loading

```mermaid
flowchart TD
    QuantizedTensor["Quantized Tensor from Model"] 
    --> CheckQuantParams["Check quantization parameters"]
    
    CheckQuantParams -->|"Single scale/offset"| SingleParams["Create quantized tensor with params"]
    CheckQuantParams -->|"Multiple scales/offsets"| MultiParams["Create tensor + separate scale/offset tensors"]
    
    SingleParams --> AdjustRange["Adjust quantization range if needed"]
    MultiParams --> AdjustRange
    
    AdjustRange --> FinalTensor["Final Glow Quantized Tensor"]
```

Sources:
- [include/glow/Importer/CommonOperatorLoader.h:96-279](include/glow/Importer/CommonOperatorLoader.h:96-279)
- [lib/Importer/ONNXModelLoader.cpp:137-171](lib/Importer/ONNXModelLoader.cpp:137-171)
- [lib/Importer/Caffe2ModelLoader.cpp:122-221](lib/Importer/Caffe2ModelLoader.cpp:122-221)
- [torch_glow/src/PyTorchModelLoader.cpp:42-46](torch_glow/src/PyTorchModelLoader.cpp:42-46)

## Extensions and Customizations

Each model importer provides mechanisms for customization:

### ONNX
- Symbol definition for dynamic shapes
- Custom operation loading
- RNN state configuration

### Caffe2
- Custom operator loading
- Layout customization (NCHW/NHWC)

### PyTorch
- Extensive settings via `PyTorchLoaderSettings`
- Custom operator registration
- Fusion control and debugging options

## Integration with Compilation Pipeline

After a model is imported, it goes through Glow's standard compilation pipeline:

1. **Graph Optimization**: Common optimizations like constant folding, CSE, etc.
2. **Backend-Specific Transformations**: Target-specific optimizations
3. **Code Generation**: Generation of executable code for the target platform
4. **Execution**: Running the model on the target hardware

The importers ensure that imported models have the correct structure and information needed for these subsequent phases.

## Conclusion

Model importers are a critical component of the Glow compiler framework, enabling it to support multiple ML frameworks while providing a unified compilation and optimization infrastructure. By translating model formats into Glow's internal representation, they allow Glow to optimize and deploy models from different frameworks to various hardware targets.

Sources:
- [include/glow/Importer/ONNXModelLoader.h](include/glow/Importer/ONNXModelLoader.h)
- [lib/Importer/ONNXModelLoader.cpp](lib/Importer/ONNXModelLoader.cpp)
- [include/glow/Importer/CommonOperatorLoader.h](include/glow/Importer/CommonOperatorLoader.h)
- [lib/Importer/Caffe2ModelLoader.cpp](lib/Importer/Caffe2ModelLoader.cpp)
- [torch_glow/src/PyTorchModelLoader.cpp](torch_glow/src/PyTorchModelLoader.cpp)
- [torch_glow/src/PyTorchModelLoader.h](torch_glow/src/PyTorchModelLoader.h)

---

