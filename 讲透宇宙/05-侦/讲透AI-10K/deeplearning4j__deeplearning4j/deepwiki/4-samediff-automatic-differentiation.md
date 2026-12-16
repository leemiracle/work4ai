<!-- source: DeepWiki mcp.deepwiki.com · repo deeplearning4j/deeplearning4j · page 4 SameDiff: Automatic Differentiation · fetched 2026-11-19 -->

# SameDiff: Automatic Differentiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/BaseOp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/scatter/ScatterAdd.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/scatter/ScatterAdd.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Gather.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/shape/Gather.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/comparison/CompareAndSet.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/comparison/CompareAndSet.java)
- [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/custom/Standardize.java](nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/impl/transforms/custom/Standardize.java)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/ir/IRAttribute.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/ir/IRAttribute.kt)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/AttributeValueType.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/AttributeValueType.kt)
- [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/ListNumberToNDArray.kt](nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/rule/attribute/ListNumberToNDArray.kt)
- [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/ir/TensorflowIRAttr.kt](nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/ir/TensorflowIRAttr.kt)
- [platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/MemoryMgrTest.java](platform-tests/src/test/java/org/eclipse/deeplearning4j/nd4j/autodiff/samediff/MemoryMgrTest.java)

</details>



SameDiff is the automatic differentiation engine within the DeepLearning4j ecosystem, providing computational graph construction and gradient computation capabilities. This system enables building complex machine learning models through symbolic computation graphs where operations are automatically differentiable.

For information about the broader ND4J array computation framework, see [ND4J API and Factory System](#3.1). For details about native operation execution, see [Operations Framework](#3.5).

## Core Architecture

SameDiff operates as a computational graph framework where variables (`SDVariable`) and operations (`DifferentialFunction`) form directed acyclic graphs that can be executed and automatically differentiated.

### Main Components

```mermaid
graph TB
    subgraph "Graph Construction"
        SD["SameDiff<br/>Main graph container"]
        SDVar["SDVariable<br/>Graph variables"]
        DiffFunc["DifferentialFunction<br/>Operations/nodes"]
    end
    
    subgraph "Execution Engine"
        InfSession["InferenceSession<br/>Execution context"]
        MemMgr["ArrayCacheMemoryMgr<br/>Memory management"]
        OpContext["OpContext<br/>Operation execution"]
    end
    
    subgraph "Operation Types"
        DynamicOp["DynamicCustomOp<br/>Custom operations"]
        BaseOp["BaseOp<br/>Standard operations"]
        SDMath["SDMath/SDNN/etc<br/>Operation builders"]
    end
    
    SD --> SDVar
    SD --> DiffFunc
    SD --> InfSession
    InfSession --> MemMgr
    InfSession --> OpContext
    DiffFunc --> DynamicOp
    DiffFunc --> BaseOp
    SD --> SDMath
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:113-220](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java:46-78](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java:53-98]()

### Variable and Operation Management

The `SameDiff` class maintains the computational graph through several key data structures:

| Structure | Type | Purpose |
|-----------|------|---------|
| `variables` | `PatriciaTrie<Variable>` | Stores variable metadata and relationships |
| `ops` | `Map<String, SameDiffOp>` | Maps operation names to operation instances |
| `sessions` | `Map<Long, InferenceSession>` | Thread-local execution sessions |
| `constantArrays` | `ArrayHolder` | Manages constant variable arrays |
| `variablesArrays` | `ArrayHolder` | Manages trainable variable arrays |

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:119-139]()

## Variable Types and Lifecycle

SameDiff supports different variable types that determine storage and computation behavior:

```mermaid
graph TD
    SDVar["SDVariable"]
    
    subgraph "Variable Types"
        Placeholder["PLACEHOLDER<br/>Input variables"]
        Constant["CONSTANT<br/>Immutable values"]
        Variable["VARIABLE<br/>Trainable parameters"]
        Array["ARRAY<br/>Computation results"]
        Sequence["SEQUENCE<br/>Sequential data"]
    end
    
    subgraph "Storage Location"
        ConstantStore["constantArrays<br/>ThreadSafeArrayHolder"]
        VariableStore["variablesArrays<br/>ThreadSafeArrayHolder"]
        EagerStore["eagerArrays<br/>ThreadSafeArrayHolder"]
        SessionStore["InferenceSession<br/>Temporary arrays"]
    end
    
    SDVar --> Placeholder
    SDVar --> Constant
    SDVar --> Variable
    SDVar --> Array
    SDVar --> Sequence
    
    Constant --> ConstantStore
    Variable --> VariableStore
    Array --> SessionStore
    Placeholder --> SessionStore
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SDVariable.java:67-78](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org4j/autodiff/samediff/SameDiff.java:132-139]()

## Automatic Differentiation Engine

The automatic differentiation system computes gradients through the `doDiff` method implemented by each `DifferentialFunction`:

```mermaid
graph LR
    subgraph "Forward Pass"
        Input["Input Variables"]
        Op1["Operation 1"]
        Op2["Operation 2"]
        Output["Output"]
    end
    
    subgraph "Backward Pass"
        GradOut["∂L/∂Output"]
        BackOp2["Op2.doDiff()"]
        BackOp1["Op1.doDiff()"]
        GradIn["∂L/∂Input"]
    end
    
    Input --> Op1
    Op1 --> Op2
    Op2 --> Output
    
    GradOut --> BackOp2
    BackOp2 --> BackOp1
    BackOp1 --> GradIn
    
    Op2 -.-> BackOp2
    Op1 -.-> BackOp1
```

The differentiation process involves:

1. **Forward execution**: Operations compute outputs and cache intermediate results
2. **Gradient propagation**: Each operation's `doDiff` method computes input gradients from output gradients
3. **Gradient accumulation**: Multiple paths to the same variable accumulate gradients via addition

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/functions/DifferentialFunction.java:751-787]()

## Execution Sessions and Memory Management

### Session-Based Execution

Execution occurs through `InferenceSession` instances that manage array allocation, operation execution, and memory cleanup:

```mermaid
graph TB
    subgraph "Execution Flow"
        SameDiff["SameDiff.output()"]
        Session["InferenceSession.exec()"]
        GetOutputs["getOutputs()"]
        DoExec["doExec()"]
        OpExecution["Operation Execution"]
    end
    
    subgraph "Memory Management"
        MemMgr["ArrayCacheMemoryMgr"]
        Allocate["allocate()"]
        Release["release()"]
        ArrayTracker["ArrayUseTracker"]
    end
    
    subgraph "Dependencies"
        DepTracker["HashDependencyTracker"]
        OpDep["OpDep"]
        PlaceholderDep["PlaceholderDep"]
        ConstantDep["ConstantDep"]
    end
    
    SameDiff --> Session
    Session --> GetOutputs
    GetOutputs --> DoExec
    DoExec --> OpExecution
    
    Session --> MemMgr
    MemMgr --> Allocate
    MemMgr --> Release
    Session --> ArrayTracker
    ArrayTracker --> DepTracker
    
    DepTracker --> OpDep
    DepTracker --> PlaceholderDep
    DepTracker --> ConstantDep
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java:94-98](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/InferenceSession.java:233-243]()

### Array Cache Memory Management

The `ArrayCacheMemoryMgr` implements automatic memory management with LRU-based caching:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Array reuse | LRU cache by shape/type | Minimize allocation overhead |
| Size limits | Configurable memory fraction | Prevent memory exhaustion |
| Thread safety | ThreadLocal storage | Concurrent execution support |
| Dependency tracking | Reference counting | Safe deallocation timing |

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/internal/memory/ArrayCacheMemoryMgr.java:51-82]()

## Operation Framework Integration

### Operation Types and Registration

SameDiff integrates with the broader ND4J operation framework through multiple operation types:

```mermaid
graph TB
    subgraph "Operation Hierarchy"
        DiffFunc["DifferentialFunction<br/>Base class"]
        CustomOp["DynamicCustomOp<br/>Flexible operations"]
        BaseOp["BaseOp<br/>Standard operations"]
        
        subgraph "Specific Operations"
            TransformOp["Transform Operations"]
            ReduceOp["Reduction Operations"]
            ScalarOp["Scalar Operations"]
            BroadcastOp["Broadcast Operations"]
        end
    end
    
    subgraph "Operation Builders"
        SDMath["SDMath<br/>Math operations"]
        SDNN["SDNN<br/>Neural network ops"]
        SDCNN["SDCNN<br/>Convolution ops"]
        SDRNN["SDRNN<br/>Recurrent ops"]
        SDLoss["SDLoss<br/>Loss functions"]
    end
    
    DiffFunc --> CustomOp
    DiffFunc --> BaseOp
    BaseOp --> TransformOp
    BaseOp --> ReduceOp
    BaseOp --> ScalarOp
    BaseOp --> BroadcastOp
    
    SDMath --> DiffFunc
    SDNN --> DiffFunc
    SDCNN --> DiffFunc
    SDRNN --> DiffFunc
    SDLoss --> DiffFunc
```

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:179-213](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java:57-107]()

### Custom Operation Execution

Custom operations extend `DynamicCustomOp` and integrate with the execution engine through:

1. **Argument processing**: Input tensors, scalar arguments, and attributes
2. **Shape inference**: Computing output shapes from input specifications  
3. **Execution context**: `OpContext` manages input/output arrays and execution parameters
4. **Gradient computation**: `doDiff` implementation for automatic differentiation

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java:320-427]()

## Integration with Framework Import

SameDiff supports model import from external frameworks through the import system:

```mermaid
graph LR
    subgraph "External Frameworks"
        TF["TensorFlow GraphDef"]
        ONNX["ONNX Models"]
    end
    
    subgraph "Import Pipeline"
        IRGraph["IRGraph<br/>Intermediate representation"]
        OpMapping["OpMappingRegistry<br/>Operation mapping"]
        AttrMapping["AttributeExtractionRule<br/>Attribute conversion"]
    end
    
    subgraph "SameDiff Integration"
        SDGraph["SameDiff Graph"]
        SDOps["SameDiff Operations"]
        SDVars["SameDiff Variables"]
    end
    
    TF --> IRGraph
    ONNX --> IRGraph
    IRGraph --> OpMapping
    OpMapping --> AttrMapping
    AttrMapping --> SDGraph
    SDGraph --> SDOps
    SDGraph --> SDVars
```

Sources: [nd4j/samediff-import/samediff-import-tensorflow/src/main/kotlin/org/nd4j/samediff/frameworkimport/tensorflow/ir/TensorflowIRAttr.kt:36-44](), [nd4j/samediff-import/samediff-import-api/src/main/kotlin/org/nd4j/samediff/frameworkimport/ir/IRAttribute.kt:33-78]()

## Eager vs Graph Execution

SameDiff supports both eager and graph execution modes:

| Mode | Behavior | Use Case |
|------|----------|----------|
| Graph mode | Builds computation graph, deferred execution | Training, optimization, model export |
| Eager mode | Immediate execution of operations | Debugging, interactive development |

In eager mode, operations execute immediately and store results in `eagerArrays`, while graph mode defers execution until explicit calls to output methods.

Sources: [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/autodiff/samediff/SameDiff.java:467-485](), [nd4j/nd4j-backends/nd4j-api-parent/nd4j-api/src/main/java/org/nd4j/linalg/api/ops/DynamicCustomOp.java:321-426]()

---

