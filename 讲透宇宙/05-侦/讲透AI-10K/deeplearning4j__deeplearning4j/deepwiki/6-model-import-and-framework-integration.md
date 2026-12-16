<!-- source: DeepWiki mcp.deepwiki.com · repo deeplearning4j/deeplearning4j · page 6 Model Import and Framework Integration · fetched 2026-11-19 -->

# Model Import and Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codegen/libnd4j-gen/src/main/java/org/nd4j/descriptor/OpDeclarationDescriptor.java](codegen/libnd4j-gen/src/main/java/org/nd4j/descriptor/OpDeclarationDescriptor.java)
- [codegen/libnd4j-gen/src/main/java/org/nd4j/descriptor/proposal/impl/Libnd4jArgDescriptorSource.java](codegen/libnd4j-gen/src/main/java/org/nd4j/descriptor/proposal/impl/Libnd4jArgDescriptorSource.java)
- [datavec/pom.xml](datavec/pom.xml)
- [deeplearning4j/deeplearning4j-modelimport/src/main/java/org/deeplearning4j/nn/modelimport/keras/layers/attention/KerasAttentionLayer.java](deeplearning4j/deeplearning4j-modelimport/src/main/java/org/deeplearning4j/nn/modelimport/keras/layers/attention/KerasAttentionLayer.java)
- [deeplearning4j/deeplearning4j-modelimport/src/main/java/org/deeplearning4j/nn/modelimport/keras/layers/recurrent/KerasRnnUtils.java](deeplearning4j/deeplearning4j-modelimport/src/main/java/org/deeplearning4j/nn/modelimport/keras/layers/recurrent/KerasRnnUtils.java)
- [deeplearning4j/deeplearning4j-nn/src/main/java/org/deeplearning4j/nn/conf/graph/DotProductAttentionVertex.java](deeplearning4j/deeplearning4j-nn/src/main/java/org/deeplearning4j/nn/conf/graph/DotProductAttentionVertex.java)
- [deeplearning4j/deeplearning4j-nn/src/main/java/org/deeplearning4j/nn/conf/layers/DotProductAttentionLayer.java](deeplearning4j/deeplearning4j-nn/src/main/java/org/deeplearning4j/nn/conf/layers/DotProductAttentionLayer.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/ops/SDBaseOps.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/ops/SDBaseOps.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseReduceOp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseReduceOp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Split.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Split.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/ops/NDBase.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/factory/ops/NDBase.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/resources/nd4j-op-def.pbtxt](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/resources/nd4j-op-def.pbtxt)
- [nd4j/nd4j-backends/nd4j-backend-impls/pom.xml](nd4j/nd4j-backends/nd4j-backend-impls/pom.xml)
- [nd4j/nd4j-serde/nd4j-arrow/pom.xml](nd4j/nd4j-serde/nd4j-arrow/pom.xml)
- [nd4j/nd4j-serde/pom.xml](nd4j/nd4j-serde/pom.xml)
- [nd4j/nd4j-tensorflow/pom.xml](nd4j/nd4j-tensorflow/pom.xml)
- [nd4j/samediff-import/pom.xml](nd4j/samediff-import/pom.xml)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/hooks/PreImportHook.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/hooks/PreImportHook.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/OnnxRuleDeclarations.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/OnnxRuleDeclarations.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/BatchNormalization.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/BatchNormalization.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Cast.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Cast.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Clip.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Clip.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/ConstantOfShape.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/ConstantOfShape.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Conv.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Conv.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Expand.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Expand.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalAveragePooling.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalAveragePooling.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalMaxPooling.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalMaxPooling.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/If.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/If.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Maximum.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Maximum.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Minimum.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Minimum.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/NonZero.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/NonZero.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Resize.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Resize.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/RoiAlign.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/RoiAlign.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Slice.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Slice.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Split.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Split.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Unsqueeze.kt](nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Unsqueeze.kt)
- [nd4j/samediff-import/samediff-import-onnx/src/main/resources/onnx-mapping-ruleset.pbtxt](nd4j/samediff-import/samediff-import-onnx/src/main/resources/onnx-mapping-ruleset.pbtxt)
- [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt](nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt)
- [nd4j/samediff-import/samediff-import-tensorflow/src/main/resources/tensorflow-mapping-ruleset.pbtxt](nd4j/samediff-import/samediff-import-tensorflow/src/main/resources/tensorflow-mapping-ruleset.pbtxt)

</details>



The Model Import and Framework Integration system in DeepLearning4J enables importing neural network models from external frameworks into SameDiff, DL4J's automatic differentiation library. This functionality allows leveraging pre-trained models from popular frameworks without having to reimplement or retrain them.

The system currently supports two major model import formats:
- **ONNX (Open Neural Network Exchange)** - A standard format that serves as a bridge between frameworks like PyTorch, TensorFlow, and others
- **TensorFlow** - Direct import from TensorFlow SavedModel and frozen graph formats

Additionally, the system integrates with DataVec for data preprocessing and Apache Arrow for efficient data serialization and interchange.

## Architecture Overview

The model import system translates models from their original format into SameDiff graphs that can be executed by DL4J. This translation involves several key components working together across multiple frameworks:

**Framework Integration Architecture**
```mermaid
graph TD
    subgraph "Framework Import System"
        ImportAPI["SameDiff Import API"] --> OnnxParser["ONNX Parser"]
        ImportAPI --> TfParser["TensorFlow Parser"]
        ImportAPI --> DataVecIntegration["DataVec Integration"]
        
        OnnxParser --> OnnxRegistry["onnxOpRegistry"]
        TfParser --> TfRegistry["tensorflowOpRegistry"]
        
        OnnxRegistry --> OnnxHooks["ONNX PreImportHooks"]
        TfRegistry --> TfHooks["TensorFlow PreImportHooks"]
        
        OnnxHooks --> OnnxRules["ONNX Mapping Rules"]
        TfHooks --> TfRules["TensorFlow Mapping Rules"]
        
        OnnxRules --> SameDiffGraph["SameDiff Graph Creation"]
        TfRules --> SameDiffGraph
        
        DataVecIntegration --> ArrowSerialization["Apache Arrow Serialization"]
        ArrowSerialization --> SameDiffGraph
    end
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt:33-36](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:35-40](), [nd4j/nd4j-serde/nd4j-arrow/pom.xml]()

### Operation Mapping Registry

The `OpMappingRegistry` is a central component that maintains mappings between operations in source frameworks and their equivalent SameDiff operations. Each framework has its own registry with specific mapping processes.

**Multi-Framework Operation Mapping**
```mermaid
graph TD
    subgraph "Framework Registries"
        OnnxRegistry["onnxOpRegistry"] --> OnnxMappingProcess["OnnxMappingProcess"]
        TfRegistry["tensorflowOpRegistry"] --> TfMappingProcess["TensorflowMappingProcess"]
    end
    
    subgraph "ONNX Mappings"
        OnnxMappingProcess --> OnnxOps["ONNX Operations"]
        OnnxOps --> OnnxAdd["Add → add"]
        OnnxOps --> OnnxConv["Conv → conv2d"]
        OnnxOps --> OnnxMaxPool["MaxPool → maxpool2d"]
    end
    
    subgraph "TensorFlow Mappings"
        TfMappingProcess --> TfOps["TensorFlow Operations"]
        TfOps --> TfConv2D["Conv2D → conv2d"]
        TfOps --> TfMatMul["MatMul → matmul"]
        TfOps --> TfAddN["AddN → mergesum"]
    end
    
    OnnxOps --> SameDiffOps["SameDiff Operations"]
    TfOps --> SameDiffOps
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt:33-36](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:35-40](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:112-117]()

For example, here's how operations are mapped in both frameworks:

**ONNX Add Operation Mapping:**
```kotlin
val add = OnnxMappingProcess(
    inputFrameworkOpName = "Add",
    opName = "add",
    tensorMappingRules = listOf(mappingNDArrayInputs(mutableMapOf("input" to "A","y" to "B"))),
    attributeMappingRules = booleanConstant(inputName = "inPlace",constantValue = false,argumentIndex = 0),
    opMappingRegistry = onnxOpRegistry)
```

**TensorFlow AddN Operation Mapping:**
```kotlin
val addN = TensorflowMappingProcess(
    inputFrameworkOpName = "AddN",
    opName = "mergesum",
    tensorMappingRules = listOf(mappingListNDArrays(mutableMapOf("input" to "inputs"))),
    opMappingRegistry = tensorflowOpRegistry
)
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt:126-131](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:112-117]()

### Pre-Import Hooks

For operations that require special handling, the system uses `PreImportHook` implementations. These hooks are called before an operation is imported and can perform custom transformations.

**PreImportHook Implementation Architecture**
```mermaid
graph TD
    subgraph "PreImportHook System"
        PreImportHookInterface["PreImportHook Interface"] --> OnnxImplementations["ONNX Implementations"]
        PreImportHookInterface --> TfImplementations["TensorFlow Implementations"]
        
        OnnxImplementations --> Conv["Conv"]
        OnnxImplementations --> GlobalMaxPooling["GlobalMaxPooling"]
        OnnxImplementations --> GlobalAveragePooling["GlobalAveragePooling"]
        OnnxImplementations --> Slice["Slice"]
        OnnxImplementations --> Cast["Cast"]
        OnnxImplementations --> Resize["Resize"]
        OnnxImplementations --> Clip["Clip"]
        OnnxImplementations --> Unsqueeze["Unsqueeze"]
        
        TfImplementations --> BiasAddResult["BiasAddResult"]
        TfImplementations --> StopGradient["StopGradient"]
        TfImplementations --> CheckNumerics["CheckNumerics"]
    end
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalMaxPooling.kt:33](), [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Conv.kt:50](), [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/hooks/PreImportHook.kt]()

For example, the `GlobalMaxPooling` hook implements the ONNX "GlobalMaxPool" operation using SameDiff operations:

```kotlin
@PreHookRule(nodeNames = [], opNames = ["GlobalMaxPool"], frameworkName = "onnx")
class GlobalMaxPooling: PreImportHook {
    override fun doImport(...): Map<String, List<SDVariable>> {
        val inputVariable = sd.getVariable(op.inputsToOp[0])
        val rankOf = sd.rank(inputVariable)
        val range = sd.range(sd.constant(0),rankOf,sd.constant(1),DataType.INT64)
        val sizes = sd.concat(0,sd.constant(2).castTo(DataType.INT64),
                              sd.prod(range.shape()).sub(2.0).castTo(DataType.INT64))
        val split = sd.splitV(range,sizes,2,0)
        val output = sd.math.reduceMax(outputNames[0],inputVariable,split[1],true)
        return mapOf(output.name() to listOf(output))
    }
}
```

### Mapping Rules

Mapping rules define how attributes and tensors from source frameworks are mapped to SameDiff operations. These rules are defined in protobuf format for both supported frameworks.

**Framework Mapping Rules Architecture**
```mermaid
graph TD
    subgraph "Framework Mapping Rules"
        OnnxRules["onnx-mapping-ruleset.pbtxt"] --> OnnxTensorRules["ONNX Tensor Mapping"]
        OnnxRules --> OnnxAttrRules["ONNX Attribute Mapping"]
        
        TfRules["tensorflow-mapping-ruleset.pbtxt"] --> TfTensorRules["TensorFlow Tensor Mapping"]
        TfRules --> TfAttrRules["TensorFlow Attribute Mapping"]
        
        OnnxTensorRules --> SameDiffOps["SameDiff Operations"]
        OnnxAttrRules --> SameDiffOps
        TfTensorRules --> SameDiffOps
        TfAttrRules --> SameDiffOps
    end
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/resources/onnx-mapping-ruleset.pbtxt](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/resources/tensorflow-mapping-ruleset.pbtxt]()

## Framework Import Process

The model import process is similar across frameworks but with framework-specific parsers and registries. The general workflow follows these steps:

### Common Import Workflow

1. **Parse the Model**: Framework-specific parsers extract model structure, operations, tensors, and attributes from the source format.

2. **Initialize SameDiff Graph**: A new SameDiff graph is created to represent the imported model.

3. **Process Operations**: For each operation in the source model:
   - Look up the operation in the framework-specific `OpMappingRegistry`
   - If a `PreImportHook` is registered for the operation, apply it to handle special cases
   - Apply mapping rules to convert framework tensors and attributes to SameDiff equivalents
   - Create the corresponding SameDiff operation and add it to the graph

4. **Create Variables**: Create SameDiff variables for model inputs and outputs based on the source model's specifications.

5. **Finalize Graph**: Connect the operations in the SameDiff graph and make it ready for execution.

**Framework-Specific Import Flow**
```mermaid
graph TD
    subgraph "Import Process Flow"
        SourceModel["Source Model"] --> FrameworkParser["Framework Parser"]
        FrameworkParser --> OnnxParser["ONNX Parser"]
        FrameworkParser --> TensorFlowParser["TensorFlow Parser"]
        
        OnnxParser --> OnnxRegistry["onnxOpRegistry"]
        TensorFlowParser --> TfRegistry["tensorflowOpRegistry"]
        
        OnnxRegistry --> OpLookup["Operation Lookup"]
        TfRegistry --> OpLookup
        
        OpLookup --> PreImportHooks["PreImportHooks"]
        PreImportHooks --> MappingRules["Apply Mapping Rules"]
        MappingRules --> SameDiffGraph["SameDiff Graph"]
        
        SameDiffGraph --> InferenceSession["InferenceSession"]
        InferenceSession --> ArrayCacheMemoryMgr["ArrayCacheMemoryMgr"]
    end
```

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt:33-36](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:35-40](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/ops/SDBaseOps.java]()

## Memory Management During Import

The model import process uses an `ArrayCacheMemoryMgr` to efficiently manage memory during import. This component:

1. Allocates arrays needed during the import process
2. Caches arrays for reuse to reduce memory allocation overhead
3. Releases arrays when they are no longer needed

```mermaid
graph TD
    subgraph "Memory Management"
        ImportProcess["Import Process"] --> MemoryManager["ArrayCacheMemoryMgr"]
        MemoryManager --> Allocate["allocate()"]
        MemoryManager --> Release["release()"]
        MemoryManager --> Cache["Array Cache"]
        Cache --> LRU["LRU Eviction Policy"]
    end
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:184-207](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:297-389]()

## Supported Framework Operations

The import system supports a comprehensive range of operations across both ONNX and TensorFlow frameworks:

### ONNX Operations

| Category | Operations |
|----------|------------|
| **Math Operations** | Add, Mul, Sub, Div, Mod, Round, Floor, Neg, Sigmoid |
| **Neural Network** | Conv, MaxPool, AveragePool, GlobalAveragePool, GlobalMaxPool, BatchNorm |
| **Activations** | Sigmoid, Tanh, LeakyRelu, HardSigmoid, LogSoftmax, Softmax |
| **Tensor Operations** | Reshape, Transpose, Concat, Gather, GatherND, Slice, Squeeze, Unsqueeze |
| **Logical Operations** | Equal, Greater, Less, GreaterOrEqual, LessOrEqual, Or, And, Xor |
| **Reduction Operations** | ReduceMax, ReduceMin, ReduceMean, ArgMax, ArgMin |
| **Sequence Operations** | SequenceConstruct, SequenceAt, SequenceEmpty, SequenceErase |

### TensorFlow Operations

| Category | Operations |
|----------|------------|
| **Math Operations** | Add, AddV2, Mul, Sub, Div, FloorDiv, Mod, Square, Sqrt, Abs |
| **Neural Network** | Conv2D, MaxPool, AvgPool, AvgPool3D, BiasAdd |
| **Activations** | Sigmoid, Tanh, Relu, LeakyRelu, Softmax |
| **Tensor Operations** | Concat, ConcatV2, Split, Reshape, Transpose, Gather |
| **Logical Operations** | Equal, Greater, Less, GreaterEqual, LessEqual |
| **Reduction Operations** | Mean, Sum, Max, Min, Prod, ArgMax, ArgMin |
| **Control Flow** | Merge, Switch, Assert, StopGradient |

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/OnnxOpDeclarations.kt:39-59](), [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/definitions/TensorflowOpDeclarations.kt:42-104]()

## Data Serialization and Framework Integration

### Apache Arrow Integration

The system integrates with Apache Arrow for efficient data serialization and interchange, particularly useful for large-scale data processing pipelines.

**Apache Arrow Integration Architecture**
```mermaid
graph TD
    subgraph "Data Serialization Flow"
        DataVec["DataVec"] --> ArrowVector["Apache Arrow Vector"]
        ArrowVector --> ArrowMemory["Arrow Memory Management"]
        ArrowMemory --> nd4jArrow["nd4j-arrow"]
        nd4jArrow --> SameDiff["SameDiff Integration"]
        
        ArrowVector --> ArrowFormat["Arrow Format"]
        ArrowFormat --> DataInterchange["Cross-Platform Data Interchange"]
    end
```

Sources: [nd4j/nd4j-serde/nd4j-arrow/pom.xml:62-67](), [datavec/pom.xml:49](), [nd4j/nd4j-serde/pom.xml:46-54]()

### Complex Operation Handling

Some operations require special handling due to differences between frameworks and SameDiff:

1. **Convolutional Operations** - Different data format conventions (NCHW vs NHWC) require format conversions
2. **Pooling Operations** - Global pooling operations need dimension reduction handling
3. **Dimension Manipulations** - Operations like Reshape, Transpose, and Squeeze require careful shape inference
4. **Control Flow** - TensorFlow control flow operations need special graph construction

The `PreImportHook` implementations handle these special cases to ensure correct conversion.

**Complex Operation Examples:**

- **Conv Operation**: Handles weight permutation, padding modes, and data format conversions
- **GlobalMaxPooling**: Implements global pooling using reduce operations with dynamic dimension handling
- **Slice Operation**: Converts ONNX slice semantics to SameDiff strided slice operations

Sources: [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Conv.kt:73-137](), [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/GlobalMaxPooling.kt:34-52](), [nd4j/samediff-import/samediff-import-onnx/src/main/kotlin/org/nd4j/samediff/frameworkimport/onnx/definitions/implementations/Slice.kt:44-95]()

## Troubleshooting Common Issues

- **Unsupported Operations**: If an operation in the imported model is not supported, you may need to implement a custom operation handler.
- **Memory Issues**: Large models might require significant memory. Ensure your JVM has enough heap space allocated. You can configure the memory management parameters with:
  ```java
  ArrayCacheMemoryMgr.setMaxMemFrac(0.5); // Allocate up to 50% of available memory
  ```
- **Version Compatibility**: Ensure that the ONNX version used to export the model is compatible with the version supported by DL4J.
- **Input Shape Mismatches**: Check that input tensors match the expected shapes when running the imported model.

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:144-146]()

## Future Developments

While ONNX is currently the primary supported format, the architecture is designed to support additional formats in the future. The `OpMappingRegistry` and hook-based approach provide a flexible framework that can be extended for other model formats.

---

