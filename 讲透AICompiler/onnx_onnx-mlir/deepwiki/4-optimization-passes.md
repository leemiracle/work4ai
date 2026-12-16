<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-mlir · page 4 Optimization Passes · fetched 2026-11-17 -->

# Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Dialect/ONNX/Transforms/CMakeLists.txt](src/Dialect/ONNX/Transforms/CMakeLists.txt)
- [src/Dialect/ONNX/Transforms/Decompose.cpp](src/Dialect/ONNX/Transforms/Decompose.cpp)
- [src/Dialect/ONNX/Transforms/Decompose.td](src/Dialect/ONNX/Transforms/Decompose.td)
- [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp](src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp)
- [src/Dialect/ONNX/Transforms/Passes.td](src/Dialect/ONNX/Transforms/Passes.td)
- [test/mlir/onnx/onnx_decompose.mlir](test/mlir/onnx/onnx_decompose.mlir)
- [test/mlir/onnx/onnx_expand_attention_mask.mlir](test/mlir/onnx/onnx_expand_attention_mask.mlir)

</details>



This section provides an overview of the optimization passes in ONNX-MLIR that transform, rewrite, and simplify high-level ONNX operations while preserving model semantics. These passes operate primarily on the ONNX dialect to improve computational efficiency, eliminate redundancy, and prepare the graph for lower-level lowering and hardware acceleration.

For detailed information, refer to the child pages:
- [Canonicalization Pass](#4.1)
- [Constant Propagation](#4.2)
- [Shape Simplification](#4.3)
- [Decomposition, Recomposition and Fusion](#4.4)

## Architecture Overview

Optimization passes in ONNX-MLIR are structured as modular MLIR passes registered through CMake and pass definition files [src/Dialect/ONNX/Transforms/CMakeLists.txt:1-196](), [src/Dialect/ONNX/Transforms/Passes.td:1-57](). They bridge high-level model structures and lower-level code generation targets.

Diagram: Optimization Passes Architecture Mapping
```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        PassManager["Pass Management & Scheduling"]
        Canonicalization["Canonicalization & Rewriting"]
        ConstProp["Constant Folding & Propagation"]
        ShapeSimplification["Shape Simplification"]
        DecompFusion["Decomposition & Fusion"]
    end

    subgraph CodeEntity["Code Entity Space"]
        OMOpTransform["OMOpTransform (OMOpTransform/ONNXOpTransformPass.cpp)"]
        OMONNXRewrite["OMONNXRewrite (OMONNXRewrite/ConstProp.cpp, Decompose.cpp, Recompose.cpp)"]
        OMShapeSimplify["OMONNXSimplifyShapeRelatedOps (SimplifyShapeRelatedOps.cpp)"]
        OMFusion["OMFusionOpTransform (FusionOpTransform.cpp, ExpandAttentionMask.cpp)"]
    end

    PassManager --> OMOpTransform
    Canonicalization --> OMONNXRewrite
    ConstProp --> OMONNXRewrite
    ShapeSimplification --> OMShapeSimplify
    DecompFusion --> OMFusion
```
Sources: [src/Dialect/ONNX/Transforms/CMakeLists.txt:7-196](), [src/Dialect/ONNX/Transforms/Passes.td:16-55]()

## Pipeline Flow

The optimization pipeline executes passes sequentially or via driver mechanisms to refine the ONNX graph before translation to the Krnl or Linalg dialects.

Diagram: Optimization Pipeline Flow
```mermaid
flowchart LR
    subgraph "Optimization Pipeline"
        Input["ONNX Model IR"] --> Decomp["Decomposition (Decompose.cpp)"]
        Decomp --> Const["Constant Propagation (ConstProp.cpp)"]
        Const --> Canon["Canonicalization (Canonicalize.cpp)"]
        Canon --> Shape["Shape Simplification (SimplifyShapeRelatedOps.cpp)"]
        Shape --> Fusion["Fusion & Recomposition (FusionOpTransform.cpp)"]
        Fusion --> Output["Optimized ONNX IR"]
    end
```
Sources: [src/Dialect/ONNX/Transforms/CMakeLists.txt:7-139](), [src/Dialect/ONNX/Transforms/Decompose.cpp:1-42]()

---

## 4.1 Canonicalization Pass

The canonicalization pass transforms operations into a standardized form, enabling pattern-based optimizations such as operation fusion (`MatMul` + `Add` $\rightarrow$ `Gemm`, `Conv` + `BatchNorm`), transpose optimization, reshape simplification, and identity elimination. It leverages MLIR pattern matchers and declarative rewrite rules (`.td`) to clean up redundant nodes.

For details, see [Canonicalization Pass](#4.1).

Sources: [src/Dialect/ONNX/Transforms/CMakeLists.txt:78-96]()

---

## 4.2 Constant Propagation

Constant propagation evaluates operations with static constant operands at compile time. It uses utility frameworks like `ElementsAttrBuilder`, `WideNum`, `Strides`, and memory management structures like `DisposableElementsAttr` to handle large model weights and tensors efficiently without excessive memory overhead.

For details, see [Constant Propagation](#4.2).

Sources: [src/Dialect/ONNX/Transforms/CMakeLists.txt:78-86]()

---

## 4.3 Shape Simplification

Shape-related optimizations focus on resolving and simplifying dynamic and static tensor shapes. This includes Shape-to-Dim conversion, dimension constant folding, dynamic dimension analysis (`DimAnalysis`), and propagation of tensor shapes across complex subgraphs.

For details, see [Shape Simplification](#4.3).

Sources: [src/Dialect/ONNX/Transforms/CMakeLists.txt:129-140]()

---

## 4.4 Decomposition, Recomposition and Fusion

Complex or specialized ONNX operations are broken down into primitive operations via `Decompose.cpp` and `Decompose.td` [src/Dialect/ONNX/Transforms/Decompose.cpp:11-38](), [src/Dialect/ONNX/Transforms/Decompose.td:1-120](). Conversely, the `Recompose` patterns rebuild fused operations, the `FusionOp` framework groups operations for target execution [src/Dialect/ONNX/Transforms/CMakeLists.txt:9-38](), and specialized passes like `ExpandAttentionMaskPass` expand attention masks in `MatMul-Add-Softmax` patterns to eliminate broadcasting [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp:11-55](), [test/mlir/onnx/onnx_expand_attention_mask.mlir:1-15]().

Diagram: Decomposition and Fusion Components
```mermaid
flowchart TD
    subgraph "Decomposition & Fusion Infrastructure"
        DecomposeFiles["Decompose.cpp / Decompose.td"] --> Primitives["Primitive ONNX Ops"]
        FusionHelper["FusionOpHelper / FusionOpTransform.cpp"] --> FusedOps["ONNXFusedOp"]
        AttentionMask["ExpandAttentionMask.cpp"] --> BroadcastOpt["Expanded Mask / No-Broadcast Add"]
    end
```
Sources: [src/Dialect/ONNX/Transforms/Decompose.cpp:11-38](), [src/Dialect/ONNX/Transforms/Decompose.td:1-120](), [src/Dialect/ONNX/Transforms/ExpandAttentionMask.cpp:11-55](), [src/Dialect/ONNX/Transforms/CMakeLists.txt:9-38]()

For details, see [Decomposition, Recomposition and Fusion](#4.4).

---

