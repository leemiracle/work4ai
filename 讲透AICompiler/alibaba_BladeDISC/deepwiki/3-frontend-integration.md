<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/BladeDISC · page 3 Frontend Integration · fetched 2026-11-17 -->

# Frontend Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp](pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp)
- [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp](pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp)
- [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp](pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp)
- [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp](pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp)
- [pytorch_blade/tests/disc/ops/test_power.py](pytorch_blade/tests/disc/ops/test_power.py)
- [pytorch_blade/tests/disc/ops/test_scatter.py](pytorch_blade/tests/disc/ops/test_scatter.py)
- [tao/tao_bridge/common.cc](tao/tao_bridge/common.cc)
- [tao/tao_bridge/common.h](tao/tao_bridge/common.h)
- [tao/tao_bridge/common_test.cc](tao/tao_bridge/common_test.cc)
- [tao/tao_bridge/kernels/tao_compilation_cache.cc](tao/tao_bridge/kernels/tao_compilation_cache.cc)
- [tao/tao_bridge/kernels/tao_compilation_cache.h](tao/tao_bridge/kernels/tao_compilation_cache.h)
- [tao/tao_bridge/mlir/mlir_executable.cc](tao/tao_bridge/mlir/mlir_executable.cc)
- [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc](tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc)
- [tao/tao_bridge/tao_compilation_result.proto](tao/tao_bridge/tao_compilation_result.proto)
- [tao/tao_bridge/tf/defs.cc](tao/tao_bridge/tf/defs.cc)
- [tao/tao_bridge/tf/defs.h](tao/tao_bridge/tf/defs.h)
- [tao/tao_bridge/tf/xla_cluster_util.cc](tao/tao_bridge/tf/xla_cluster_util.cc)
- [tao/tao_bridge/tf/xla_op_registry.cc](tao/tao_bridge/tf/xla_op_registry.cc)
- [tao_compiler/mlir/disc/IR/disc_ral_ops.td](tao_compiler/mlir/disc/IR/disc_ral_ops.td)
- [tao_compiler/mlir/disc/transforms/codegen_utils.cc](tao_compiler/mlir/disc/transforms/codegen_utils.cc)
- [tao_compiler/mlir/disc/transforms/disc_lhlo_rewriter.cc](tao_compiler/mlir/disc/transforms/disc_lhlo_rewriter.cc)
- [tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.cc](tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.cc)
- [tao_compiler/mlir/disc/transforms/lhlo_legalize_roots_to_loops.cc](tao_compiler/mlir/disc/transforms/lhlo_legalize_roots_to_loops.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-lhlo-rewrite.mlir](tao_compiler/mlir/disc/transforms/tests/disc-lhlo-rewrite.mlir)

</details>



This document describes how BladeDISC integrates with frontend deep learning frameworks to enable compilation of computational graphs. BladeDISC provides frontend integration for PyTorch through TorchBlade and TensorFlow through the TAO Bridge, converting framework-specific representations into the compiler's internal MLIR-based intermediate representation.

For information about the core compilation pipeline that processes these converted representations, see [Core Compiler (DISC)](#2). For details about runtime execution after compilation, see [Runtime System](#5).

## System Architecture

```mermaid
graph TB
    subgraph "PyTorch Frontend"
        TSM["TorchScript Models"]
        DYN["Dynamo Models"] 
        TSA["TorchScript Analysis"]
        SA["Shape Analysis<br/>(ShapePropagator)"]
    end
    
    subgraph "TensorFlow Frontend"
        GD["GraphDef Models"]
        MFC["MarkForCompilationPassImpl"]
        TAO["TAO Bridge"]
    end
    
    subgraph "Operation Filtering"
        TMW["TorchMlirWhiteList"]
        OPF["Operation Filters"]
    end
    
    subgraph "MLIR Conversion"
        T2M["Torch→MHLO<br/>(ConvertAtenOp)"]
        TF2H["TF→HLO<br/>(Standard Pipeline)"]
        DCO["DiscDecomposeComplexOps"]
    end
    
    subgraph "Shape & Type System"
        TP["Type Propagation"]
        SI["Shape Inference"]
        DA["Dynamic Analysis"]
    end
    
    subgraph "Core Compiler"
        HLO["HLO Dialect"]
        DISC["DISC Pipeline"]
    end
    
    TSM --> TSA
    DYN --> TSA
    TSA --> SA
    SA --> TMW
    
    GD --> MFC
    MFC --> TAO
    TAO --> OPF
    
    TMW --> T2M
    OPF --> TF2H
    T2M --> DCO
    DCO --> HLO
    TF2H --> HLO
    
    SA --> TP
    TP --> SI
    SI --> DA
    DA --> HLO
    
    HLO --> DISC
```

Sources: [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:376-379](), [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc:93-140](), [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp:40-193](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp:54-98]()

## PyTorch Integration Architecture

```mermaid
graph TB
    subgraph "PyTorch Input Processing"
        JIT["torch.jit.script"]
        DYN["torch.compile<br/>(Dynamo)"]
        TS["TorchScript IR"]
    end
    
    subgraph "Shape Analysis Pipeline"
        SA_MAIN["ShapePropagator::propagateNode"]
        PA_BASE["PropertyPropBase"]
        NODE_PROC["Node Processing<br/>(processIf, processLoop)"]
        TYPE_INF["Type Inference"]
    end
    
    subgraph "Operation Support"
        WHITE_LIST["GetTorchMlirWhiteList()"]
        IS_SUPPORTED["IsTorchMlirSupported()"]
        OP_FILTER["TorchMlirOpFilter"]
    end
    
    subgraph "MLIR Conversion"
        CONV_ATEN["ConvertAtenOp<T>"]
        DECOMPOSE["DiscDecomposeComplexOps"]
        TORCH_TO_MHLO["TorchToMhlo Pipeline"]
    end
    
    subgraph "Output"
        MHLO_IR["MHLO IR"]
    end
    
    JIT --> TS
    DYN --> TS
    TS --> SA_MAIN
    SA_MAIN --> PA_BASE
    PA_BASE --> NODE_PROC
    NODE_PROC --> TYPE_INF
    
    TS --> WHITE_LIST
    WHITE_LIST --> IS_SUPPORTED
    IS_SUPPORTED --> OP_FILTER
    
    TYPE_INF --> CONV_ATEN
    OP_FILTER --> CONV_ATEN
    CONV_ATEN --> DECOMPOSE
    DECOMPOSE --> TORCH_TO_MHLO
    TORCH_TO_MHLO --> MHLO_IR
```

Sources: [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:376-379](), [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp:26-37](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp:76-85]()

The PyTorch integration follows a multi-stage pipeline starting with TorchScript IR analysis. The `ShapePropagator` class performs comprehensive shape and type analysis on the computational graph, while the operation filtering system determines which operations can be compiled by BladeDISC.

## TensorFlow Integration Architecture  

```mermaid
graph TB
    subgraph "TensorFlow Input"
        GRAPHDEF["GraphDef"]
        FUNCLIB["FunctionLibraryDefinition"]
    end
    
    subgraph "Clustering Pipeline"
        MARK_IMPL["MarkForCompilationPassImpl"]
        FIND_CANDIDATES["FindCompilationCandidates()"]
        BUILD_CLUSTERS["BuildInitialClusterSet()"]
        CONTRACT_EDGES["RunEdgeContractionLoop()"]
    end
    
    subgraph "Compilation Analysis"
        DEADNESS["DeadnessAnalysis"]
        RESOURCE_SAFETY["ResourceOperationSafetyAnalysis"] 
        DEVICE_COMPAT["Device Compatibility"]
    end
    
    subgraph "Cluster Management"
        CLUSTER_CLASS["Cluster"]
        CLUSTER_MERGE["Cluster::Merge()"]
        CLUSTER_VALIDATE["ShouldCompileCluster()"]
    end
    
    subgraph "Output Generation"
        CREATE_CLUSTERS["CreateClusters()"]
        XLA_CLUSTER_ATTR["_XlaCluster Attributes"]
    end
    
    GRAPHDEF --> MARK_IMPL
    FUNCLIB --> MARK_IMPL
    MARK_IMPL --> FIND_CANDIDATES
    FIND_CANDIDATES --> BUILD_CLUSTERS
    BUILD_CLUSTERS --> CONTRACT_EDGES
    
    CONTRACT_EDGES --> DEADNESS
    CONTRACT_EDGES --> RESOURCE_SAFETY
    CONTRACT_EDGES --> DEVICE_COMPAT
    
    DEADNESS --> CLUSTER_CLASS
    RESOURCE_SAFETY --> CLUSTER_CLASS
    DEVICE_COMPAT --> CLUSTER_CLASS
    CLUSTER_CLASS --> CLUSTER_MERGE
    CLUSTER_MERGE --> CLUSTER_VALIDATE
    
    CLUSTER_VALIDATE --> CREATE_CLUSTERS
    CREATE_CLUSTERS --> XLA_CLUSTER_ATTR
```

Sources: [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc:93-140](), [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc:145-255](), [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc:302-308]()

The TensorFlow integration uses the `MarkForCompilationPassImpl` class to identify and cluster operations suitable for compilation. This process involves sophisticated analysis of deadness predicates, resource variable safety, and device compatibility to determine valid compilation boundaries.

## Shape Analysis and Type Propagation

The shape analysis system is critical for frontend integration, enabling the compiler to understand tensor shapes and data types throughout the computational graph.

### Shape Propagation Pipeline

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| Base Framework | `PropertyPropBase` | Abstract base for property propagation |
| Shape Propagator | `ShapePropagator` | Concrete implementation for shape analysis |
| Node Processing | `propagateNode()` | Per-node shape inference |
| Control Flow | `processIf()`, `processLoop()` | Handle conditional and loop constructs |
| Type Merging | `mergeTypes()` | Unify types across control flow paths |

Sources: [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:153-169](), [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:171-197](), [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:627-872]()

### Key Shape Analysis Functions

The shape analysis implementation handles several critical scenarios:

- **Dynamic Shapes**: Uses `ShapeSymbol` to represent unknown dimensions at compile time
- **Broadcasting**: Implements tensor broadcasting rules through `broadcastBinary()` 
- **Control Flow**: Propagates shapes through `If` and `Loop` constructs with type unification
- **Representative Values**: Creates sample tensors via `representativeValue()` for shape inference

```mermaid
graph LR
    subgraph "Shape Symbol System"
        SS["ShapeSymbol"]
        STATIC["fromStaticSize()"]
        DYNAMIC["newSymbol()"]
    end
    
    subgraph "Type Propagation"
        MERGE["mergeTypes()"]
        UNIFY["unifyTypes()"]
        APPLY["applyTypes()"]
    end
    
    subgraph "Representative Execution"
        REP_VAL["representativeValue()"]
        RUN_OP["PropagateShapeOnNodeByRunningIt()"]
        EMPTY_TENSOR["at::empty_strided()"]
    end
    
    SS --> STATIC
    SS --> DYNAMIC
    STATIC --> MERGE
    DYNAMIC --> MERGE
    MERGE --> UNIFY
    UNIFY --> APPLY
    
    REP_VAL --> EMPTY_TENSOR
    EMPTY_TENSOR --> RUN_OP
    RUN_OP --> MERGE
```

Sources: [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:71-81](), [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:128-144](), [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:382-410](), [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:480-517]()

## Operation Support and Filtering

Frontend integration requires careful filtering of operations to ensure only supported operations reach the compiler pipeline.

### PyTorch Operation Whitelist

The PyTorch integration uses a comprehensive whitelist system defined in `GetTorchMlirWhiteList()`:

| Operation Category | Examples | Support Status |
|-------------------|----------|----------------|
| Basic Arithmetic | `aten::add`, `aten::mul`, `aten::div` | Full Support |
| Tensor Manipulation | `aten::reshape`, `aten::transpose`, `aten::view` | Full Support |
| Neural Network | `aten::conv2d`, `aten::linear`, `aten::batch_norm` | Full Support |
| Activation Functions | `aten::relu`, `aten::gelu`, `aten::sigmoid` | Full Support |
| Reduction Operations | `aten::sum`, `aten::mean`, `aten::max` | Full Support |
| Control Primitives | `prim::Constant`, `prim::ListConstruct` | Full Support |

Sources: [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp:40-193]()

### Operation Filtering Logic

```mermaid
graph TB
    subgraph "Input Analysis"
        NODE["torch::jit::Node"]
        SCHEMA["node.maybeSchema()"]
        KIND["node.kind()"]
    end
    
    subgraph "Filtering Decision"
        IS_SUPPORTED["IsTorchMlirSupported()"]
        WHITE_LIST_CHECK["GetTorchMlirWhiteList().find()"]
        PRIM_CHECK["node.kind().is_prim()"]
    end
    
    subgraph "Environment Overrides"
        WHITE_ENV["TORCH_MHLO_OP_WHITE_LIST"]
        BLACK_ENV["TORCH_MHLO_OP_BLACK_LIST"]
        FINAL_LIST["Final Whitelist"]
    end
    
    NODE --> SCHEMA
    NODE --> KIND
    SCHEMA --> IS_SUPPORTED
    KIND --> IS_SUPPORTED
    IS_SUPPORTED --> WHITE_LIST_CHECK
    IS_SUPPORTED --> PRIM_CHECK
    
    WHITE_LIST_CHECK --> WHITE_ENV
    PRIM_CHECK --> WHITE_ENV
    WHITE_ENV --> BLACK_ENV
    BLACK_ENV --> FINAL_LIST
```

Sources: [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp:26-37](), [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp:174-183]()

## MLIR Conversion Patterns

The frontend integration culminates in MLIR conversion patterns that transform framework-specific operations into the compiler's internal representation.

### PyTorch to MHLO Conversion

Key conversion patterns include:

- **`ConvertAtenOp<OperatorOp>`**: Handles generic PyTorch operators like `einsum` and `broadcast_in_dim`
- **`ConvertAtenBinaryBroadcastOp`**: Manages binary operations with broadcasting semantics  
- **`ConvertAtenUnaryOp`**: Converts unary operations like activations and math functions
- **`ConvertAtenExtractOp`**: Handles tensor indexing and item extraction

Sources: [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp:88-97](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp:188-220](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp:247-263]()

### Complex Operation Decomposition

The `DiscDecomposeComplexOps` pass handles decomposition of complex PyTorch operations into simpler primitives:

```mermaid
graph LR
    subgraph "Complex Operations"
        SPLIT["aten.split"]
        CHUNK["aten.chunk"] 
        SELU["aten.selu"]
        GLU["aten.glu"]
        CONV1D["aten.conv1d"]
    end
    
    subgraph "Decomposition Results"
        SLICE_OPS["Multiple aten.slice"]
        ELEM_OPS["Elementwise Operations"]
        CONV_OP["aten.convolution"]
        SIGMOID_MUL["aten.sigmoid + aten.mul"]
    end
    
    SPLIT --> SLICE_OPS
    CHUNK --> SLICE_OPS
    SELU --> ELEM_OPS
    GLU --> SIGMOID_MUL
    CONV1D --> CONV_OP
```

Sources: [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp:104-172](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp:237-267](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp:268-288]()

The frontend integration system ensures that deep learning frameworks can seamlessly interface with BladeDISC's compilation pipeline, providing comprehensive shape analysis, operation filtering, and MLIR conversion capabilities.

---

