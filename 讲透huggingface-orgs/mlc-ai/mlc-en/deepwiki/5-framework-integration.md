<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-en · page 5 Framework Integration · fetched 2026-11-18 -->

# Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_integration/index.md](chapter_integration/index.md)

</details>



This document covers how MLC integrates with external machine learning frameworks to import and translate models into the MLC compilation pipeline. The focus is on the programmatic construction of IRModule from framework-native representations, with particular emphasis on PyTorch integration through FX graph tracing and the BlockBuilder API.

For details about the specific PyTorch integration implementation, see [PyTorch Integration](#5.1). For information about integrating with external runtime libraries, see [External Libraries](#5.2).

## Purpose and Integration Architecture

Framework integration in MLC serves as the entry point for bringing existing ML models from popular frameworks into the MLC compilation flow. The system provides programmatic tools to construct IRModule representations from framework-native computational graphs.

```mermaid
graph TB
    subgraph "External_Frameworks" ["External ML Frameworks"]
        PyTorch["torch.nn.Module<br/>PyTorch Models"]
        Weights["nn.Parameter<br/>Model Parameters"]
    end
    
    subgraph "MLC_Integration_Layer" ["MLC Integration Layer"] 
        FXTrace["fx.symbolic_trace<br/>Graph Extraction"]
        NodeMap["node_map<br/>FX to Relax Translation"]
        BlockBuilder["relax.BlockBuilder<br/>IR Construction"]
    end
    
    subgraph "MLC_IR_System" ["MLC IR System"]
        RelaxFunc["relax.Function<br/>High-level Graph"]
        TensorIRFunc["T.prim_func<br/>Primitive Functions"]
        IRModule["IRModule<br/>Complete Module"]
    end
    
    PyTorch --> FXTrace
    Weights --> NodeMap
    FXTrace --> NodeMap
    NodeMap --> BlockBuilder
    BlockBuilder --> RelaxFunc
    BlockBuilder --> TensorIRFunc
    RelaxFunc --> IRModule
    TensorIRFunc --> IRModule
    
    style PyTorch fill:#f9f9f9
    style BlockBuilder fill:#e1f5fe
    style IRModule fill:#e8f5e8
```

**Framework Integration Architecture**

Sources: [chapter_integration/index.md:1-30]()

## Tensor Expression API for TensorIR Creation

The tensor expression (TE) API provides a domain-specific language for building TensorIR functions programmatically. This API allows composition of operations and automatic fusion.

### Core TE Components

The TE API centers around `te.Tensor` objects that represent computations with tracked shapes and data types:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `te.placeholder` | Input tensor declaration | Creates input tensors with specified shapes |
| `te.compute` | Element-wise computation | Defines computation lambda functions |
| `te.create_prim_func` | Function generation | Converts TE graph to TensorIR function |

```mermaid
graph LR
    subgraph "TE_Creation_Flow" ["Tensor Expression Creation Flow"]
        Placeholder["te.placeholder<br/>(128, 128)"]
        Compute["te.compute<br/>lambda i,j: computation"]
        CreateFunc["te.create_prim_func<br/>([inputs], outputs)"]
    end
    
    subgraph "Generated_TensorIR" ["Generated TensorIR"]
        PrimFunc["T.prim_func<br/>Optimizable Function"]
        Loops["for loops<br/>Iteration Structure"]
        Buffers["T.Buffer<br/>Memory Layout"]
    end
    
    Placeholder --> Compute
    Compute --> CreateFunc
    CreateFunc --> PrimFunc
    PrimFunc --> Loops
    PrimFunc --> Buffers
```

**Tensor Expression to TensorIR Generation Flow**

Key TE functions like `te_matmul` and `te_relu` demonstrate composable operation definitions:

- `te_matmul`: Uses `te.reduce_axis` for reduction computations [chapter_integration/index.md:65-71]()
- `te_relu`: Uses `te.max` for element-wise operations [chapter_integration/index.md:88-90]()
- Composition: Operations can be chained to create fused functions [chapter_integration/index.md:111-118]()

Sources: [chapter_integration/index.md:32-126]()

## BlockBuilder API for IRModule Construction

The `relax.BlockBuilder` API provides structured construction of `relax.Function` objects within IRModule containers. It manages scoping, variable creation, and function emission.

### BlockBuilder Scope Management

```mermaid
graph TD
    subgraph "BlockBuilder_Scopes" ["BlockBuilder Scope Hierarchy"]
        FunctionScope["bb.function('main')<br/>Function Definition"]
        DataflowScope["bb.dataflow()<br/>Computational Graph"]
        EmitTE["bb.emit_te<br/>Tensor Operations"]
        EmitOutput["bb.emit_output<br/>Block Output"]
        EmitFuncOutput["bb.emit_func_output<br/>Function Return"]
    end
    
    subgraph "Generated_Relax" ["Generated Relax IR"]
        RelaxFunc["@R.function<br/>def main(...)"]
        DataflowBlock["with R.dataflow()<br/>Computation Block"]
        CallDPS["R.call_dps_packed<br/>TensorIR Calls"]
        DataflowVar["lv: R.Tensor<br/>Intermediate Results"]
    end
    
    FunctionScope --> RelaxFunc
    DataflowScope --> DataflowBlock
    EmitTE --> CallDPS
    EmitTE --> DataflowVar
    EmitOutput --> DataflowBlock
    EmitFuncOutput --> RelaxFunc
```

**BlockBuilder API to Relax IR Mapping**

The BlockBuilder maintains variable types and scoping:
- `relax.Var`: Input parameters and function outputs
- `relax.DataflowVar`: Intermediate computations within dataflow blocks
- Automatic function generation through `bb.emit_te` calls [chapter_integration/index.md:191-197]()

Sources: [chapter_integration/index.md:127-228]()

## PyTorch Model Import Pipeline

The PyTorch integration pipeline transforms `torch.nn.Module` objects into IRModule through FX graph tracing and node-by-node translation.

### FX Graph Translation Architecture

```mermaid
graph TB
    subgraph "PyTorch_Model" ["PyTorch Model"]
        TorchModule["nn.Module<br/>Model Definition"]
        Parameters["nn.Parameter<br/>Learned Weights"]
        Forward["forward()<br/>Computation Logic"]
    end
    
    subgraph "FX_Tracing" ["TorchFX Tracing"]
        SymbolicTrace["fx.symbolic_trace<br/>Graph Extraction"]
        FXGraph["fx.Graph<br/>Node Representation"]
        FXNodes["fx.Node<br/>Individual Operations"]
    end
    
    subgraph "Translation_Engine" ["from_fx Translation"]
        NodeMap["node_map<br/>{fx.Node: relax.Var}"]
        CallFunctionMap["call_function_map<br/>Operation Mappings"]
        CallModuleMap["call_module_map<br/>Module Mappings"]
    end
    
    subgraph "MLC_Output" ["MLC IRModule"]
        RelaxVars["relax.Var<br/>Translated Variables"]
        TensorIRCalls["call_dps_packed<br/>TensorIR Functions"]
        IRModuleOutput["IRModule<br/>Complete Translation"]
    end
    
    TorchModule --> SymbolicTrace
    Parameters --> NodeMap
    SymbolicTrace --> FXGraph
    FXGraph --> FXNodes
    FXNodes --> NodeMap
    NodeMap --> RelaxVars
    CallFunctionMap --> TensorIRCalls
    CallModuleMap --> TensorIRCalls
    RelaxVars --> IRModuleOutput
    TensorIRCalls --> IRModuleOutput
```

**PyTorch to IRModule Translation Pipeline**

### Translation Logic Components

The `from_fx` function implements the core translation logic with these key components:

| FX Node Type | Handler | Purpose |
|--------------|---------|---------|
| `placeholder` | Input variable creation | Creates `relax.Var` for model inputs |
| `get_attr` | Parameter mapping | Converts `nn.Parameter` to `relax.const` |
| `call_function` | Function mapping | Maps torch functions to TensorIR operations |
| `call_module` | Module mapping | Maps `nn.Module` instances to operations |
| `output` | Output emission | Marks function return values |

Key mapping functions demonstrate the translation patterns:
- `map_matmul`: Translates `torch.matmul` to `te_matmul` [chapter_integration/index.md:329-332]()
- `map_relu`: Translates `torch.relu` to `te_relu` [chapter_integration/index.md:334-336]()
- `map_nn_linear`: Handles `nn.Linear` modules with weights and biases [chapter_integration/index.md:433-439]()

Sources: [chapter_integration/index.md:229-348](), [chapter_integration/index.md:392-468]()

## High-Level vs Low-Level Translation Approaches

MLC supports two primary translation strategies: direct TensorIR generation through TE API and high-level operator abstraction through `relax.op`.

### Translation Strategy Comparison

```mermaid
graph TB
    subgraph "PyTorch_Operation" ["PyTorch nn.Linear"]
        TorchLinear["torch.nn.Linear<br/>weight, bias parameters"]
    end
    
    subgraph "Low_Level_Path" ["Low-Level TensorIR Path"]
        TEDense["bb.emit_te(topi.nn.dense, x, w)<br/>Direct TensorIR Generation"]
        TEAdd["bb.emit_te(topi.add, y, b)<br/>Bias Addition"]
        CallDPS["R.call_dps_packed<br/>TensorIR Function Calls"]
    end
    
    subgraph "High_Level_Path" ["High-Level Operator Path"]
        RelaxLinear["bb.emit(relax.op.linear(x, w, b))<br/>Built-in Operator"]
        HighLevelCall["R.linear<br/>High-level Abstraction"]
    end
    
    subgraph "Optimization_Opportunities" ["Further Optimization"]
        GraphOpt["Graph Optimization<br/>Pattern Matching, Fusion"]
        TensorIRSchedule["TensorIR Scheduling<br/>Hardware Optimization"]
        LibraryCall["Library Integration<br/>Vendor Optimized"]
    end
    
    TorchLinear --> TEDense
    TorchLinear --> RelaxLinear
    TEDense --> TEAdd
    TEAdd --> CallDPS
    RelaxLinear --> HighLevelCall
    
    CallDPS --> TensorIRSchedule
    HighLevelCall --> GraphOpt
    GraphOpt --> TensorIRSchedule
    GraphOpt --> LibraryCall
```

**Translation Strategy Decision Tree**

### Strategy Trade-offs

| Approach | Advantages | Use Cases | Limitations |
|----------|------------|-----------|-------------|
| **Low-Level TensorIR** | Direct control, custom optimization | Novel operations, specialized hardware | More implementation work, manual optimization |
| **High-Level Operators** | Built-in optimizations, easier maintenance | Standard operations, rapid prototyping | Limited customization, dependency on built-ins |

The high-level approach uses `relax.op` functions like:
- `relax.op.linear`: Combines matrix multiplication and bias addition [chapter_integration/index.md:483]()
- `relax.op.nn.relu`: Standard activation function [chapter_integration/index.md:477]()

Sources: [chapter_integration/index.md:470-503]()

## Integration Workflow and Best Practices

The complete integration workflow follows a structured approach from model definition through IRModule generation and execution.

### End-to-End Integration Process

```mermaid
flowchart TD
    subgraph "Model_Preparation" ["Model Preparation"]
        DefineModel["Define nn.Module<br/>Model Architecture"]
        LoadWeights["Load Parameters<br/>Pretrained Weights"]
    end
    
    subgraph "Translation_Setup" ["Translation Configuration"]
        CreateMappings["Define Mapping Functions<br/>call_function_map, call_module_map"]
        InputShapes["Specify Input Shapes<br/>Static Shape Information"]
    end
    
    subgraph "FX_Processing" ["FX Graph Processing"]
        TraceFX["fx.symbolic_trace(model)<br/>Extract Computation Graph"]
        ProcessNodes["Process fx.Graph.nodes<br/>Topological Order"]
    end
    
    subgraph "IRModule_Generation" ["IRModule Construction"]
        BuildIR["from_fx() Translation<br/>BlockBuilder Construction"]
        ValidateIR["Validate IRModule<br/>Type Checking"]
    end
    
    subgraph "Execution_Pipeline" ["Execution and Testing"]
        CompileIR["relax.build(IRModule)<br/>Target Compilation"]
        CreateVM["relax.VirtualMachine<br/>Runtime Environment"]
        TestResults["Validate Outputs<br/>Numerical Correctness"]
    end
    
    DefineModel --> LoadWeights
    LoadWeights --> CreateMappings
    CreateMappings --> InputShapes
    InputShapes --> TraceFX
    TraceFX --> ProcessNodes
    ProcessNodes --> BuildIR
    BuildIR --> ValidateIR
    ValidateIR --> CompileIR
    CompileIR --> CreateVM
    CreateVM --> TestResults
```

**Complete Framework Integration Workflow**

### Key Implementation Considerations

1. **Shape Information**: Static shapes must be provided for FX tracing [chapter_integration/index.md:340]()
2. **Parameter Handling**: `nn.Parameter` objects are converted using `map_param` helper [chapter_integration/index.md:274-277]()
3. **Attribute Access**: `fetch_attr` utility handles nested module attributes [chapter_integration/index.md:279-287]()
4. **Output Validation**: Numerical correctness verification against original framework [chapter_integration/index.md:418-423](), [chapter_integration/index.md:460-468]()

The integration process enables seamless transition from framework development to MLC optimization and deployment pipelines, maintaining model accuracy while enabling hardware-specific optimizations.

Sources: [chapter_integration/index.md:351-468](), [chapter_integration/index.md:504-517]()

---

