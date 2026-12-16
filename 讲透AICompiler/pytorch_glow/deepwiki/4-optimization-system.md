<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/glow · page 4 Optimization System · fetched 2026-11-17 -->

# Optimization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def](include/glow/Optimizer/GraphOptimizer/FunctionPasses.def)
- [lib/Backends/CPU/Transforms.cpp](lib/Backends/CPU/Transforms.cpp)
- [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp](lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp)
- [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp](lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp)
- [tests/unittests/GraphOptzTest.cpp](tests/unittests/GraphOptzTest.cpp)

</details>



The Optimization System in Glow is responsible for transforming neural network computation graphs to improve performance, reduce memory usage, and enable efficient execution on target hardware. This page describes the architecture and components of the optimization framework, the standard optimization pipeline, and the various types of optimization passes available in Glow.

For information about specific graph optimizations, see [Graph Optimization](#4.1). For backend-specific optimizations, see [Backend-Specific Optimizations](#4.2).

## Architecture Overview

The Glow Optimization System uses a pass-based architecture where individual optimization passes are organized into pipelines and applied to functions in a specific order. Each pass transforms the graph in some way, and the collection of these transformations produces an optimized computational graph.

```mermaid
flowchart TD
    subgraph "Input"
        IR["Function/Graph"]
    end
    
    subgraph "Optimization System"
        direction TB
        PM["FunctionPassPipeline"] --> PassManager["FunctionPassManager"]
        PassManager --> Pass1["Optimization Pass 1"]
        PassManager --> Pass2["Optimization Pass 2"]
        PassManager --> PassN["Optimization Pass N"]
        Pass1 --> Graph1["Transformed Graph"]
        Pass2 --> Graph2["Transformed Graph"]
        PassN --> GraphN["Final Optimized Graph"]
    end
    
    IR --> PM
    GraphN --> Output["Optimized Function/Graph"]
```

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:56-283]()

## Core Components

### FunctionPassPipeline

The `FunctionPassPipeline` is a collection of optimization passes that are applied in sequence to a function. Glow provides several predefined pipelines for different scenarios:

1. `createDefaultGraphOptimizationPassPipeline()` - The standard optimization pipeline
2. `createFP16GraphOptimizationPassPipeline()` - A specialized pipeline for FP16 optimizations
3. `createDefaultFoldPassPipeline()` - A pipeline focused on folding operations

```mermaid
classDiagram
    class FunctionPassPipeline {
        +vector~FunctionPassConfig~ configs
        +pushBack(FunctionPassConfig)
        +clear()
        +size()
        +at(idx)
        +initFromFile(filename)
        +dumpToFile(filename)
    }
    
    class FunctionPassConfig {
        +FunctionPassID passID
        +ConvergenceMode convergenceMode
        +CompilationModes enabledModes
        +DCERequiredMode dceMode
        +getNameOfPass()
        +getPassID()
        +getConvergenceMode()
        +getEnabledCompilationModes()
        +getDCERequiredMode()
    }
    
    FunctionPassPipeline "1" *-- "many" FunctionPassConfig
```

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:56-288]()

### FunctionPassConfig

Each optimization pass is configured with a `FunctionPassConfig` that specifies:

- **Pass ID**: Identifies the specific optimization pass
- **Convergence Mode**: Controls how many times a pass is run
  - `OnePass`: Run the pass once
  - `UntilFixedPoint`: Run until no more changes are made
- **Compilation Modes**: Specifies whether the pass applies to inference, training, or both
- **DCE Required Mode**: Specifies whether DCE should be run before the pass

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:283-359]()

## Standard Optimization Pipeline

The default optimization pipeline applies a series of passes in a specific order to maximize the effectiveness of optimizations. The pipeline is defined in `createDefaultGraphOptimizationPassPipeline()`.

```mermaid
flowchart TB
    Start["Input Graph"] --> EliminateNoop["EliminateNoop"]
    EliminateNoop --> SinkCode["SinkCode (Until Fixed Point)"]
    SinkCode --> ConvTranspose["ConvTransposeBiasAddFold"]
    ConvTranspose --> TransposeReshape["OptimizeTransposeIntoReshape"]
    TransposeReshape --> ArithNodes["OptimizeArithmeticNodes"]
    ArithNodes --> FoldLayerNorm["FoldLayerNormArithmetic"]
    FoldLayerNorm --> OptReshape["OptimizeReshape"]
    OptReshape --> TransposeConst["TransposeConstants"]
    TransposeConst --> CSE["CSE"]
    CSE --> MergePad["MergePadIntoConvolution"]
    MergePad --> SmallConv["OptimizeSmallConv"]
    
    subgraph "Middle Passes"
        MatMulMerge["MergeMatMulOnLHS/RHS"]
        BatchedAdd["MergeBatchedAdd"]
        ReduceMean["OptimizeReduceMean"]
        BatchNorm["OptimizeBatchNorm"]
        Quantization["OptimizeQuantization"]
    end
    
    SmallConv --> MatMulMerge
    MatMulMerge --> BatchedAdd
    BatchedAdd --> ReduceMean
    ReduceMean --> BatchNorm
    BatchNorm --> Quantization
    
    Quantization --> SinkReshapes["SinkReshapes (Until Fixed Point)"]
    SinkReshapes --> FinalDCE["DCE"]
    FinalDCE --> End["Optimized Graph"]
```

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:58-221]()

## Optimization Pass Types

Glow includes a comprehensive set of optimization passes defined in `FunctionPasses.def`. Here are some key categories:

### 1. Dead Code Elimination (DCE)

Removes nodes that have no users and don't produce outputs or have side effects. This keeps the graph clean and reduces memory usage.

```cpp
bool DCE::run(Function *F, const CompilationContext &cctx) {
  // Remove unused nodes and constants
}
```

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:197-246]()

### 2. Code Motion Passes

These passes move operations around the graph to enable further optimizations:

- **SinkCode**: Moves operations down the graph (e.g., pushes Transpose below other operations)
- **HoistCode**: Moves operations up the graph 
- **SinkReshapes**: Specifically targets Reshape operations for sinking

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:652-983](), [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:22-24]()

### 3. Common Subexpression Elimination (CSE)

Identifies and eliminates redundant computations by reusing results.

Sources: [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:41]()

### 4. Node-Specific Optimizations

Optimizations targeting specific types of operations:

- **OptimizeBatchNorm**: Merges batch normalization into convolution when possible
- **OptimizeConvolutions**: Optimizes convolution operations
- **OptimizeArithmeticNodes**: Simplifies arithmetic operations using algebraic identities
- **OptimizeReshape**: Eliminates unnecessary reshape operations
- **OptimizeSplat**: Optimizes splat (broadcasting) operations

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:389-399](), [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:25-54]()

### 5. Operation Folding Passes

These passes combine multiple operations into simpler equivalents:

- **FoldLayerNormArithmetic**: Folds arithmetic ops with layer normalization
- **FoldArithmeticChainUnderConvIntoBN**: Folds arithmetic chains into batch normalization
- **FoldMinMaxToClip**: Converts min+max operations to a single clip
- **FoldExpSumDivIntoSoftmax**: Folds operations into softmax

Sources: [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:34-35](), [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:74-77]()

### 6. Quantization Optimizations

Specialized optimizations for quantized networks:

- **OptimizeQuantization**: General quantization optimizations
- **OptimizeConcatQuantization**: Optimizes concatenation with quantization
- **OptimizeQuantizeClip**: Combines quantization and clip operations
- **SinkConcatBelowQuantize**: Restructures concat and quantize operations

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:588-628](), [include/glow/Optimizer/GraphOptimizer/FunctionPasses.def:50-70]()

## Backend-Specific Optimizations

In addition to the general optimizations, backends can register their own specialized optimizations through the `transformPostLowering` method:

```mermaid
flowchart LR
    Graph["Original Graph"] --> Pipeline["General Optimization Pipeline"]
    Pipeline --> Lowering["Graph Lowering"]
    Lowering --> BackendOpt["Backend-Specific Optimizations"]
    BackendOpt --> Final["Final Graph"]
    
    subgraph "Backend-Specific"
        CPU["CPU Backend Optimizations"]
        OpenCL["OpenCL Backend Optimizations"]
        NNPI["NNPI Backend Optimizations"]
    end
    
    BackendOpt --> CPU
    BackendOpt --> OpenCL
    BackendOpt --> NNPI
```

For example, the CPU backend implements specialized convolution optimizations:

- **CPUConvDKKC8Node**: Optimized convolution with specialized filter memory layout
- **CPUMaxSplatNode**: Specialized implementation for Max operations with splat inputs

Sources: [lib/Backends/CPU/Transforms.cpp:26-154]()

## Invoking the Optimization System

The optimization system can be invoked using the `optimize` function or by directly creating and running a `FunctionPassPipeline`:

```cpp
// Using the default pipeline
glow::optimize(function, compilationContext);

// Using a custom pipeline
FunctionPassManager FPM("CustomFPM", customPipelineConfigs);
FPM.run(function, compilationContext);
```

Sources: [tests/unittests/GraphOptzTest.cpp:57-70]()

## Example Optimization: BatchNorm Folding

One of the key optimizations in Glow is folding batch normalization into preceding convolution operations to improve performance. This optimization demonstrates how graph transformations can significantly reduce computational overhead.

```mermaid
flowchart LR
    subgraph "Before Optimization"
        direction TB
        Input1["Input"] --> Conv1["Convolution"]
        Conv1 --> BN1["BatchNormalization"]
        BN1 --> Output1["Output"]
    end
    
    subgraph "After Optimization"
        direction TB
        Input2["Input"] --> OptConv["Optimized Convolution\n(with adjusted weights)"]
        OptConv --> Output2["Output"]
    end
```

The optimization works by:
1. Identifying a Conv -> BatchNorm pattern
2. Computing new weights and biases for the convolution that incorporate the batch normalization
3. Replacing both nodes with a single optimized convolution

Sources: [lib/Optimizer/GraphOptimizer/GraphOptimizer.cpp:389-414](), [tests/unittests/GraphOptzTest.cpp:389-414]()

## Convergence Modes and Iteration

Some optimizations are more effective when applied multiple times. Glow supports two convergence modes:

1. **OnePass**: The pass is applied once
2. **UntilFixedPoint**: The pass is repeatedly applied until no more changes are made

Passes like `SinkCode` and `OptimizeQuantization` use the `UntilFixedPoint` mode to ensure maximum optimization.

Sources: [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:66-69](), [lib/Optimizer/GraphOptimizerPipeline/FunctionPassPipeline.cpp:159]()

## Testing and Verification

Glow includes a comprehensive test suite for the optimization system in `GraphOptzTest.cpp`. Each test verifies that an optimization correctly transforms the graph without changing its semantics. This is done by:

1. Creating an unoptimized function
2. Running optimizations
3. Comparing the numerical output with the original function

Sources: [tests/unittests/GraphOptzTest.cpp:81-115](), [tests/unittests/GraphOptzTest.cpp:389-414]()

---

