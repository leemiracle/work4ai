<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-mlir · page 6 Helper Utilities and Infrastructure · fetched 2026-11-17 -->

# Helper Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp](src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp)
- [src/Dialect/Krnl/DialectBuilder.cpp](src/Dialect/Krnl/DialectBuilder.cpp)
- [src/Dialect/Krnl/DialectBuilder.hpp](src/Dialect/Krnl/DialectBuilder.hpp)
- [src/Dialect/Krnl/Krnl.td](src/Dialect/Krnl/Krnl.td)
- [src/Dialect/Krnl/KrnlHelper.cpp](src/Dialect/Krnl/KrnlHelper.cpp)
- [src/Dialect/Krnl/KrnlHelper.hpp](src/Dialect/Krnl/KrnlHelper.hpp)
- [src/Dialect/Krnl/KrnlOps.cpp](src/Dialect/Krnl/KrnlOps.cpp)
- [src/Dialect/Krnl/KrnlOps.hpp](src/Dialect/Krnl/KrnlOps.hpp)
- [src/Dialect/Mlir/DialectBuilder.cpp](src/Dialect/Mlir/DialectBuilder.cpp)
- [src/Dialect/Mlir/DialectBuilder.hpp](src/Dialect/Mlir/DialectBuilder.hpp)
- [src/Dialect/Mlir/DialectBuilder.hpp.inc](src/Dialect/Mlir/DialectBuilder.hpp.inc)
- [src/Support/Diagnostic.cpp](src/Support/Diagnostic.cpp)
- [src/Support/Diagnostic.hpp](src/Support/Diagnostic.hpp)

</details>



This page provides a high-level overview of the shared utility systems, builder classes, shape computation helpers, and diagnostic infrastructure used throughout the ONNX-MLIR codebase. These utilities abstract away MLIR boilerplate, unify expression handling across dialects, and ensure consistent error reporting during compilation.

For detailed information, refer to the child pages:
- For builder systems and target vector support, see [Multi-Dialect Builders](#6.1).
- For symbolic shape handling and index expressions, see [Index Expressions and Shape Computation](#6.2).
- For operation shape helpers, interfaces, and diagnostics, see [Operation Helper Classes](#6.3).

## Purpose and Scope

Helper utilities in ONNX-MLIR bridge high-level ONNX semantics and low-level MLIR/Krnl construction. They are organized into three core pillars:
1. **Multi-Dialect Builders**: Streamline the creation of operations across `krnl`, `math`, `memref`, `vector`, and `affine` dialects [src/Dialect/Mlir/DialectBuilder.hpp:37-66]().
2. **Index Expressions**: Provide unified handling of static and dynamic dimensions during loop bound calculation and shape inference [src/Dialect/Krnl/KrnlHelper.hpp:22]().
3. **Operation Helper Classes & Diagnostics**: Manage shape inference contexts (`ONNXOpShapeHelper`), verification interfaces, and structured diagnostic messages [src/Support/Diagnostic.hpp:27-80]().

```mermaid
graph TB
    subgraph "Infrastructure & Utilities"
        DB["Multi-Dialect Builders<br/>(KrnlBuilder, MathBuilder, etc.)"]
        IE["Index Expressions<br/>(IndexExpr, IndexExprBuilder)"]
        OH["Operation Helpers & Diagnostics<br/>(ONNXOpShapeHelper, Diagnostic)"]
    end
    
    subgraph "Compilation Pipeline Roles"
        Lowering["ONNX-to-Krnl Lowering & SIMD Generation"]
        ShapeInf["Shape Inference & Loop Bounds"]
        Verif["Semantic Verification & Error Emissions"]
    end
    
    DB --> Lowering
    IE --> ShapeInf
    OH --> Verif
    
    style DB fill:#f9f9f9
    style IE fill:#f9f9f9
    style OH fill:#f9f9f9
```

**Diagram: Overview of Helper Utilities and Infrastructure**

Sources: [src/Dialect/Mlir/DialectBuilder.hpp:37-66](), [src/Dialect/Krnl/KrnlHelper.hpp:22](), [src/Support/Diagnostic.hpp:27-80]()

## Multi-Dialect Builders

The builder infrastructure centers around `DialectBuilder` and composite wrappers like `MultiDialectBuilder`. They allow developers to instantiate and mix builders for `KrnlBuilder`, `MathBuilder`, `MemRefBuilder`, `VectorBuilder`, and others using clean, template-based member access without manual boilerplate [src/Dialect/Mlir/DialectBuilder.hpp:37-66]().

For details on the builder hierarchy, pattern expansion, and vector machine support (`VectorMachineSupport`), see [Multi-Dialect Builders](#6.1).

Sources: [src/Dialect/Mlir/DialectBuilder.hpp:37-66]()

## Index Expressions and Shape Computation

To handle both compile-time static dimensions and runtime dynamic dimensions uniformly, ONNX-MLIR employs the `IndexExpr` framework [src/Dialect/Krnl/KrnlHelper.hpp:22](). Backed by `IndexExprBuilder` and `DimsExpr`, this system translates shape attributes and tensor dimensions into affine expressions or SSA values seamlessly.

For details on expression construction, lowering to affine maps, and use in loop bound calculations, see [Index Expressions and Shape Computation](#6.2).

Sources: [src/Dialect/Krnl/KrnlHelper.hpp:22]()

## Operation Helper Classes and Diagnostics

Operations in the ONNX dialect rely on helper classes—most notably the `ONNXOpShapeHelper` hierarchy—to compute output shapes and manage type inferences prior to lowering. Additionally, the `Diagnostic` class provides standardized error emission utilities for attribute out-of-range checks, rank mismatches, and unexpected dimensions [src/Support/Diagnostic.hpp:27-80]().

```mermaid
graph LR
    subgraph "Diagnostic API"
        Diag["onnx_mlir::Diagnostic"]
        EmitRange["emitAttributeOutOfRangeError"]
        EmitRank["emitInputsMustHaveSameRankError"]
        EmitVal["emitDimensionHasUnexpectedValueError"]
    end
    
    subgraph "Target"
        Op["mlir::Operation"]
    end
    
    Diag --> EmitRange
    Diag --> EmitRank
    Diag --> EmitVal
    
    EmitRange --> Op
    EmitRank --> Op
    EmitVal --> Op
    
    style Diag fill:#f9f9f9
```

**Diagram: Diagnostic Utility Interaction with Operations**

For details on shape helper hierarchies, dialect interfaces (`ShapeInference`, `ResultTypeInference`, `HasOnnxSubgraph`), and diagnostic methods, see [Operation Helper Classes](#6.3).

Sources: [src/Support/Diagnostic.hpp:27-80](), [src/Support/Diagnostic.cpp:21-71]()

---

