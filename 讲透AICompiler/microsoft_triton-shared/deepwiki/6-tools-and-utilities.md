<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/triton-shared · page 6 Tools and Utilities · fetched 2026-11-17 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton-shared/Conversion/TritonArithToLinalg/ConversionTools.h](include/triton-shared/Conversion/TritonArithToLinalg/ConversionTools.h)
- [include/triton-shared/Conversion/TritonToLinalgExperimental/CollapseShape.h](include/triton-shared/Conversion/TritonToLinalgExperimental/CollapseShape.h)
- [lib/Conversion/TritonToLinalgExperimental/CollapseShape.cpp](lib/Conversion/TritonToLinalgExperimental/CollapseShape.cpp)
- [test/Conversion/TritonToLinalgExperimental/collapse_shape.mlir](test/Conversion/TritonToLinalgExperimental/collapse_shape.mlir)
- [tools/triton-shared-opt/RegisterTritonSharedDialects.h](tools/triton-shared-opt/RegisterTritonSharedDialects.h)

</details>



This document covers the command-line tools, utility functions, and optimization passes that support development and operation of the triton-shared compiler infrastructure. The primary tool is `triton-shared-opt`, which provides MLIR-based optimization and transformation capabilities. For detailed information about dialect registration and specific tool usage, see [triton-shared-opt and Dialect Registration](#6.1).

## Overview

The triton-shared toolchain includes several categories of utilities:
- Command-line tools for MLIR transformation and optimization
- Dialect registration infrastructure for extending MLIR with triton-shared functionality  
- Optimization passes for improving generated code performance
- Utility functions for common conversion operations

## Command-Line Tools

### triton-shared-opt Tool Architecture

```mermaid
graph TB
    A["triton-shared-opt CLI"] --> B["registerTritonSharedDialects()"]
    B --> C["mlir::registerAllPasses()"]
    B --> D["mlir::registerLinalgPasses()"]
    B --> E["Triton Pass Registration"]
    B --> F["Dialect Registry Insert"]
    
    E --> G["registerTritonToLinalgPass()"]
    E --> H["registerTritonArithToLinalgPasses()"]
    E --> I["registerStructuredToMemrefPasses()"]
    E --> J["registerCollapseShapePass()"]
    
    F --> K["TPtrDialect"]
    F --> L["TritonStructuredDialect"]
    F --> M["TritonDialect"]
    F --> N["LinalgDialect"]
    F --> O["MemRefDialect"]
    
    P["Input MLIR"] --> A
    A --> Q["Transformed MLIR"]
```

The `triton-shared-opt` tool serves as the primary command-line interface for applying transformations and optimizations to MLIR code. It extends the standard MLIR optimization tool with triton-shared specific dialects and passes.

Sources: [tools/triton-shared-opt/RegisterTritonSharedDialects.h:28-51]()

### Dialect Registration System

```mermaid
graph LR
    A["registerTritonSharedDialects()"] --> B["Pass Registration"]
    A --> C["Dialect Registration"]
    
    B --> D["registerTritonToLinalgExperimentalPasses()"]
    B --> E["registerTritonToStructuredPass()"]
    B --> F["registerTritonPtrToMemref()"]
    B --> G["registerUnstructuredToMemref()"]
    B --> H["registerAddLLVMDebugInfoPass()"]
    
    C --> I["tptr::TPtrDialect"]
    C --> J["tts::TritonStructuredDialect"]
    C --> K["ttx::TritonTilingExtDialect"]
    C --> L["mlir::triton::TritonDialect"]
    C --> M["Standard MLIR Dialects"]
```

The dialect registration function `registerTritonSharedDialects` centralizes the setup of all required MLIR components, ensuring that triton-shared passes and dialects are available for use.

Sources: [tools/triton-shared-opt/RegisterTritonSharedDialects.h:28-51]()

## Optimization Passes

### CollapseShape Pass System

The `CollapseShape` pass provides several optimization patterns that reduce tensor dimensionality to improve performance:

| Pattern Class | Target Operation | Optimization Strategy |
|---------------|------------------|----------------------|
| `CollapseFill` | `linalg.FillOp` | Collapse high-dimensional fills to 1D, then expand back |
| `CollapseTranspose` | `linalg.TransposeOp` | Reduce transpose dimensionality by grouping consecutive dimensions |
| `CollapseBroadCast` | `linalg.GenericOp` | Simplify broadcast operations with fewer dimensions |
| `CollapseReduce` | `linalg.ReduceOp` | Optimize reduction operations by collapsing non-reduction dimensions |

```mermaid
graph TD
    A["High-Rank Tensor Operation"] --> B["CollapseShape Pattern"]
    B --> C["tensor.collapse_shape"]
    C --> D["Lower-Rank Operation"]
    D --> E["tensor.expand_shape"]
    E --> F["Optimized Result"]
    
    G["CollapseFill"] --> H["1D Fill + Expand"]
    I["CollapseTranspose"] --> J["Simplified Permutation"]
    K["CollapseBroadCast"] --> L["Reduced Broadcast Dims"]
    M["CollapseReduce"] --> N["Fewer Reduction Loops"]
```

Sources: [lib/Conversion/TritonToLinalgExperimental/CollapseShape.cpp:40-511]()

### Example Transformations

The CollapseShape pass transforms operations like:

**Before (Fill Operation):**
```mlir
linalg.fill ins(%c1_i32 : i32) outs(%tensor : tensor<1x1x1x1x1x2x1xi32>)
```

**After (Optimized Fill):**
```mlir
%collapsed = tensor.collapse_shape %tensor [[0,1,2,3,4,5,6]]
%filled = linalg.fill ins(%c1_i32 : i32) outs(%collapsed : tensor<2xi32>)
%result = tensor.expand_shape %filled [[0,1,2,3,4,5,6]]
```

Sources: [test/Conversion/TritonToLinalgExperimental/collapse_shape.mlir:11-18]()

## Conversion Utilities

### Affine Map and Broadcasting Utilities

The `ConversionTools.h` header provides utility functions for common conversion operations:

```mermaid
graph LR
    A["ConversionTools"] --> B["getNParallelLoopsAttrs()"]
    A --> C["getBroadcastDims()"]
    A --> D["getBroadcastAffineMap()"]
    
    B --> E["SmallVector<IteratorType>"]
    C --> F["SmallVector<int64_t>"]
    D --> G["AffineMap"]
    
    H["Tensor Broadcasting"] --> C
    H --> D
    I["Linalg Operations"] --> B
    J["Pattern Matching"] --> B
    J --> C
    J --> D
```

### Key Utility Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `getNParallelLoopsAttrs(n)` | Generate n parallel loop iterator types | `SmallVector<utils::IteratorType>` |
| `getBroadcastDims(src, dst)` | Identify which dimensions need broadcasting | `SmallVector<int64_t>` |
| `getBroadcastAffineMap(context, inputShape, broadcastShape)` | Create affine map for broadcasting | `AffineMap` |

Sources: [include/triton-shared/Conversion/TritonArithToLinalg/ConversionTools.h:9-54]()

## Pass Infrastructure Integration

### Pass Registration and Execution

```mermaid
graph TB
    A["CollapseShapePass"] --> B["getDependentDialects()"]
    A --> C["runOnOperation()"]
    
    B --> D["registry.insert<LinalgDialect>"]
    B --> E["registry.insert<TensorDialect>"]
    
    C --> F["RewritePatternSet patterns"]
    F --> G["patterns.add<CollapseFill>"]
    F --> H["patterns.add<CollapseBroadCast>"]
    F --> I["patterns.add<CollapseTranspose>"]
    F --> J["patterns.add<CollapseReduce>"]
    
    K["applyPatternsGreedily()"] --> L["Success/Failure"]
    F --> K
```

The pass infrastructure follows standard MLIR patterns, with dependency registration and greedy pattern application for optimization.

Sources: [lib/Conversion/TritonToLinalgExperimental/CollapseShape.cpp:488-511]()

---

