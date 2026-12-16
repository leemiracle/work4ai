<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page HloToCat Conversion · fetched 2026-11-17 -->

# HloToCat Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/include/byteir/Dialect/mhlo/Transforms/CanonicalizeExt.h](compiler/include/byteir/Dialect/mhlo/Transforms/CanonicalizeExt.h)
- [compiler/include/byteir/Transforms/CanonicalizeExt.h](compiler/include/byteir/Transforms/CanonicalizeExt.h)
- [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp](compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp)
- [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td](compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td)
- [compiler/lib/Dialect/Cat/IR/CatDialect.cpp](compiler/lib/Dialect/Cat/IR/CatDialect.cpp)
- [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp](compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp)
- [compiler/lib/Transforms/CanonicalizeExt.cpp](compiler/lib/Transforms/CanonicalizeExt.cpp)
- [compiler/numerical/hlo/canonicalize_ext.mlir](compiler/numerical/hlo/canonicalize_ext.mlir)
- [compiler/test/Conversion/HloToCat/fused_ops.mlir](compiler/test/Conversion/HloToCat/fused_ops.mlir)
- [compiler/test/Dialect/Transform/canonicalize.mlir](compiler/test/Dialect/Transform/canonicalize.mlir)
- [compiler/test/Transforms/CanonicalizeExt/deprecated.mlir](compiler/test/Transforms/CanonicalizeExt/deprecated.mlir)
- [compiler/test/Transforms/CanonicalizeExt/elementwise.mlir](compiler/test/Transforms/CanonicalizeExt/elementwise.mlir)

</details>



## Overview

The HloToCat conversion transforms MHLO dialect operations into specialized Cat dialect operations that represent fused computational kernels. This conversion is a critical optimization step in the ByteIR compilation pipeline, enabling efficient execution of linear algebra and neural network operations by mapping high-level MHLO operations to optimized, fused implementations.

For information about the overall compilation pipeline and dialect architecture, see [Compiler Architecture](#4). For details about optimization passes that may precede or follow this conversion, see [Fusion Passes](#4.3.1) and [Canonicalization Passes](#4.3.2).

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:1-347]()

## Cat Dialect Operations

The Cat dialect provides specialized operations optimized for matrix multiplication, batch operations, and activation functions. These operations encode both the computation pattern and memory layout directly in the operation name.

### Operation Categories

| Category | Operations | Description |
|----------|-----------|-------------|
| **GEMM** | `GemmRRROp`, `GemmRCROp`, `GemmRRRBiasOp`, `GemmRCRBiasOp` | General matrix multiplication with layout variants |
| **GEMM Permute** | `GemmRRRPermuteOp`, `GemmRCRPermuteOp` | GEMM with integrated permutation (reshape + transpose fusion) |
| **BMM** | `BMMRRROp`, `BMMRCROp`, `BMMCRROp`, `BMMCCROp`, `BMMRRCOp`, `BMMRCCOp`, `BMMCRCOp`, `BMMCCCOp` | Batch matrix multiplication with all layout combinations |
| **BMM Permute** | `BMMRRRPermuteOp`, `BMMRCRPermuteOp` | BMM with integrated permutation |
| **BMM Add** | `BMMRRRAddOp`, `BMMCRRAddOp` | BMM with element-wise addition |
| **Activation** | `SoftmaxOp`, `LayerNormOp` | Fused activation operations |
| **Convolution** | `Conv2DBiasOp` | 2D convolution with bias |

**Sources:** [compiler/lib/Dialect/Cat/IR/CatDialect.cpp:1-166](), [compiler/test/Conversion/HloToCat/fused_ops.mlir:1-300]()

### Layout Encoding

Layout strings encode the transpose state of operands and results:
- **R** (row-major): No transpose
- **C** (column-major): Transposed

For a binary operation like GEMM or BMM with three tensors (LHS, RHS, Output), the layout string has three characters:
- **RRR**: `output = lhs @ rhs`
- **RCR**: `output = lhs @ transpose(rhs)`
- **CRR**: `output = transpose(lhs) @ rhs`
- **CCR**: `output = transpose(lhs) @ transpose(rhs)`

```mermaid
graph LR
    subgraph "Layout Examples"
        RRR["RRR Layout<br/>MxK @ KxN → MxN"]
        RCR["RCR Layout<br/>MxK @ NxK → MxN<br/>(RHS transposed)"]
        CRR["CRR Layout<br/>KxM @ KxN → MxN<br/>(LHS transposed)"]
    end
```

**Diagram: Common layout patterns in Cat operations**

**Sources:** [compiler/lib/Dialect/Cat/IR/CatDialect.cpp:36-71](), [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:33-38]()

## Conversion Flow

The conversion process identifies patterns in MHLO IR and replaces them with equivalent Cat operations. The transformation occurs in the `FuseMhloToCatPass` which applies pattern-based rewriting.

```mermaid
graph TB
    subgraph "MHLO Operations"
        DotOp["mhlo.dot"]
        DotGeneralOp["mhlo.dot_general"]
        TransposeOp["mhlo.transpose"]
        AddOp["mhlo.add"]
        BroadcastOp["mhlo.broadcast_in_dim"]
        CustomCallOp["mhlo.custom_call"]
        ReshapeOp["mhlo.reshape"]
        ConvOp["mhlo.convolution"]
    end
    
    subgraph "Pattern Matching"
        TableGenPatterns["TableGen Patterns<br/>FuseHloToCatPattern.td"]
        CppPatterns["C++ Patterns<br/>ConvertSoftmax<br/>ConvertLayerNorm<br/>ConvertTransposeGemmRrrToBmmCrr"]
    end
    
    subgraph "Cat Operations"
        GemmOps["cat.gemm_rrr<br/>cat.gemm_rcr<br/>cat.gemm_*_bias"]
        BmmOps["cat.bmm_rrr<br/>cat.bmm_rcr<br/>cat.bmm_crr<br/>cat.bmm_*_add"]
        PermuteOps["cat.gemm_*_permute<br/>cat.bmm_*_permute"]
        ActivationOps["cat.softmax<br/>cat.layernorm"]
        ConvOps["cat.conv2d_bias"]
    end
    
    DotOp --> TableGenPatterns
    DotGeneralOp --> TableGenPatterns
    TransposeOp --> TableGenPatterns
    AddOp --> TableGenPatterns
    BroadcastOp --> TableGenPatterns
    ReshapeOp --> TableGenPatterns
    ConvOp --> TableGenPatterns
    CustomCallOp --> CppPatterns
    
    TableGenPatterns --> GemmOps
    TableGenPatterns --> BmmOps
    TableGenPatterns --> PermuteOps
    TableGenPatterns --> ConvOps
    CppPatterns --> ActivationOps
    
    style TableGenPatterns fill:#f9f9f9
    style CppPatterns fill:#f9f9f9
```

**Diagram: HloToCat conversion flow showing MHLO operations, pattern matching infrastructure, and resulting Cat operations**

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:328-346](), [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:1-450]()

## Key Conversion Patterns

### Basic Matrix Operations

#### Dot → GEMM

Simple `mhlo.dot` operations convert to `cat.gemm_rrr`:

```mlir
// Before
%result = mhlo.dot %lhs, %rhs : (tensor<MxK>, tensor<KxN>) -> tensor<MxN>

// After
%result = cat.gemm_rrr %lhs, %rhs : (tensor<MxK>, tensor<KxN>) -> tensor<MxN>
```

**Pattern:** `MhloDotToGemmRRRPattern` in [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:204-211]()

#### Transpose + Dot → GEMM RCR

Transpose followed by dot converts to layout-encoded GEMM:

```mlir
// Before
%transposed = mhlo.transpose %rhs {permutation = [1, 0]}
%result = mhlo.dot %lhs, %transposed

// After
%result = cat.gemm_rcr %lhs, %rhs
```

**Pattern:** `MhloTransposeDotToGemmRCRPattern` in [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:217-229]()

**Sources:** [compiler/test/Conversion/HloToCat/fused_ops.mlir:105-122]()

### Fused Bias Operations

#### GEMM with Bias

Dot followed by broadcast and add fuses into single operation:

```mlir
// Before
%gemm = mhlo.dot %lhs, %rhs
%broadcast = mhlo.broadcast_in_dim %bias {broadcast_dimensions = [1]}
%result = mhlo.add %gemm, %broadcast

// After
%result = cat.gemm_rrr_bias %lhs, %rhs, %bias
```

**Pattern:** `MhloDotBroadcastAddToGemmRRRBiasPattern` in [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:235-261]()

**Sources:** [compiler/test/Conversion/HloToCat/fused_ops.mlir:3-14](), [compiler/test/Conversion/HloToCat/fused_ops.mlir:124-134]()

### Batch Matrix Operations

#### DotGeneral → BMM

Three-dimensional `mhlo.dot_general` with batch dimensions converts to BMM:

```mlir
// Before
%result = mhlo.dot_general %lhs, %rhs {
  dot_dimension_numbers = #mhlo.dot<
    lhs_batching_dimensions = [0],
    rhs_batching_dimensions = [0],
    lhs_contracting_dimensions = [2],
    rhs_contracting_dimensions = [1]>
} : (tensor<Bx256x256>, tensor<Bx256x64>) -> tensor<Bx256x64>

// After
%result = cat.bmm_rrr %lhs, %rhs
```

**Sources:** [compiler/test/Conversion/HloToCat/fused_ops.mlir:154-161](), [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:39-53]()

### Permute Fusion

#### GEMM with Permute

Reshape and transpose after GEMM fuses into permute variant:

```mlir
// Before
%gemm = cat.gemm_rcr %lhs, %rhs : (tensor<16384x4096>, tensor<4096x4096>) -> tensor<16384x4096>
%reshape = mhlo.reshape %gemm : tensor<16x1024x32x128>
%transpose = mhlo.transpose %reshape {permutation = [0, 2, 1, 3]}

// After
%result = cat.gemm_rcr_permute %lhs, %rhs, 32, 1024
```

The `t1` and `t2` attributes encode the reshape dimensions used in the permutation.

**Pattern:** `MhloCatGemmRCRTransToCatGemmRCRPermutePattern` in [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:110-118]()

**Sources:** [compiler/test/Conversion/HloToCat/fused_ops.mlir:29-39](), [compiler/lib/Dialect/Cat/IR/CatDialect.cpp:73-107]()

### Activation Functions

#### Softmax

Custom calls with `byteir.softmax` target convert to `cat.softmax`:

```cpp
struct ConvertSoftmax : public OpRewritePattern<mhlo::CustomCallOp> {
  LogicalResult matchAndRewrite(mhlo::CustomCallOp op,
                                PatternRewriter &rewriter) const override {
    if (op.getCallTargetName() != getSoftmaxName())
      return failure();
    // Extract axis attribute
    DictionaryAttr byteirAttrs = 
        cast<DictionaryAttr>(op->getAttr(getCustomCallAttrName()));
    auto axisAttr = cast<IntegerAttr>(byteirAttrs.get("axis"));
    
    // Create cat.softmax
    auto newOp = rewriter.create<cat::SoftmaxOp>(
        op.getLoc(), resultTy, op.getOperands()[0], axisAttr);
    rewriter.replaceOp(op, newOp.getResult());
    return success();
  }
};
```

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:64-95](), [compiler/test/Conversion/HloToCat/fused_ops.mlir:136-143]()

#### LayerNorm

Custom calls with `byteir.layer_norm` target convert to `cat.layernorm`:

```cpp
struct ConvertLayerNorm : public OpRewritePattern<mhlo::CustomCallOp> {
  LogicalResult matchAndRewrite(mhlo::CustomCallOp op,
                                PatternRewriter &rewriter) const override {
    if (op.getCallTargetName() != getLayerNormName())
      return failure();
    
    // Extract axis and epsilon attributes
    auto axisAttr = byteirAttrs.getAs<ArrayAttr>("axis");
    auto epsAttr = byteirAttrs.getAs<FloatAttr>("epsilon");
    
    // Create cat.layernorm
    auto newOp = rewriter.create<cat::LayerNormOp>(
        op.getLoc(), op.getResultTypes()[0], 
        op.getOperands()[0], op.getOperands()[1], op.getOperands()[2],
        axisAttr, epsAttr);
    rewriter.replaceOp(op, newOp.getResult());
    return success();
  }
};
```

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:97-122](), [compiler/test/Conversion/HloToCat/fused_ops.mlir:145-152]()

### Advanced Patterns

#### Transpose + GEMM → BMM CRR

Detects transpose of LHS in 2D GEMM and converts to 3D BMM with batch size 1:

```cpp
struct ConvertTransposeGemmRrrToBmmCrr : public OpRewritePattern<cat::GemmRRROp> {
  LogicalResult matchAndRewrite(cat::GemmRRROp op,
                                PatternRewriter &rewriter) const override {
    auto transpose_op = op.getLhs().getDefiningOp<mhlo::TransposeOp>();
    if (!transpose_op) return failure();
    
    // Verify transpose is [1, 0]
    SmallVector<int64_t> permutation;
    getValuesFromDenseIntElementsAttr(transpose_op.getPermutation(), permutation);
    if (permutation[0] != 1 || permutation[1] != 0) return failure();
    
    // Reshape to 3D with batch=1
    int64_t batch_shape = 1;
    auto lhs_shape = lhs.getType().getShape();
    RankedTensorType lhs_reshaped_type =
        RankedTensorType::get({batch_shape, lhs_shape[0], lhs_shape[1]}, ...);
    
    // Create BMM CRR and reshape back
    auto bmmCrrOp = rewriter.create<cat::BMMCRROp>(...);
    auto newOp = rewriter.create<mhlo::ReshapeOp>(..., bmmCrrOp);
    rewriter.replaceOp(op, newOp.getResult());
    return success();
  }
};
```

This pattern enables using batch matrix multiplication kernels for transposed GEMM operations.

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:124-173](), [compiler/test/Conversion/HloToCat/fused_ops.mlir:195-206]()

#### BMM + Reshape + Transpose → BMM Permute

Converts BMM followed by reshape and transpose into permuted BMM variants:

```cpp
template <typename SrcBmmType, typename DstBmmType>
struct ConvertBmmReshapeTransposeToBmmReshape : public OpRewritePattern<mhlo::TransposeOp> {
  LogicalResult matchAndRewrite(mhlo::TransposeOp op,
                                PatternRewriter &rewriter) const override {
    auto reshapeOp = op.getOperand().getDefiningOp<mhlo::ReshapeOp>();
    if (!reshapeOp || !reshapeOp.getResult().hasOneUse()) return failure();
    
    auto srcBmmOp = reshapeOp.getOperand().getDefiningOp<SrcBmmType>();
    if (!srcBmmOp || !srcBmmOp.getResult().hasOneUse()) return failure();
    
    // Verify permutation is [0, 1, 3, 2]
    // Verify reshape dimensions match pattern
    
    // Create destination BMM with swapped inner dimensions
    auto dstBmmOp = rewriter.create<DstBmmType>(
        op.getLoc(), dstBmmOpResultType, srcBmmOp.getLhs(), srcBmmOp.getRhs());
    
    // Reshape result
    auto newShapeOp = rewriter.create<mhlo::ReshapeOp>(
        op.getLoc(), op.getType(), dstBmmOp.getResult());
    rewriter.replaceOp(op, newShapeOp.getResult());
    return success();
  }
};
```

This template is instantiated for all BMM layout combinations (RRR↔RRC, RCR↔RCC, CRR↔CRC, CCR↔CCC).

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:232-284](), [compiler/test/Conversion/HloToCat/fused_ops.mlir:222-240]()

## Pattern Matching Infrastructure

The conversion uses two complementary pattern matching approaches:

```mermaid
graph TB
    subgraph "Pattern Sources"
        TDFile["FuseHloToCatPattern.td<br/>TableGen Definitions"]
        CppPatterns["C++ Pattern Classes<br/>OpRewritePattern specializations"]
    end
    
    subgraph "Generated Code"
        IncFile["FuseHloToCatPattern.inc<br/>Generated patterns"]
    end
    
    subgraph "Pattern Registration"
        PopulateFunc["populateFuseMhloToCatPattern()"]
        GenFunc["populateWithGenerated()"]
    end
    
    subgraph "Rewrite Engine"
        FrozenSet["FrozenRewritePatternSet"]
        GreedyRewrite["applyPatternsAndFoldGreedily()"]
    end
    
    TDFile -->|"mlir-tblgen"| IncFile
    IncFile --> GenFunc
    CppPatterns --> PopulateFunc
    GenFunc --> PopulateFunc
    
    PopulateFunc --> FrozenSet
    FrozenSet --> GreedyRewrite
    
    style TDFile fill:#f9f9f9
    style IncFile fill:#e8e8e8
```

**Diagram: Pattern matching infrastructure showing TableGen code generation and C++ pattern registration flow**

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:348-363](), [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:1-20]()

### TableGen Patterns

TableGen patterns declaratively specify transformations using constraints and native code calls:

```tablegen
def MhloDotToGemmRRRPattern
    : Pat<(MHLO_DotOp $lhs, $rhs, $precision),
          (Cat_GemmRRROp $lhs, $rhs),
          [(TwoRank $rhs), (TwoRank $lhs)]>;
```

**Key TableGen constructs:**

| Construct | Purpose | Example |
|-----------|---------|---------|
| `Constraint` | Verify conditions | `TwoRank`, `OneSize`, `Permute10Check` |
| `NativeCodeCall` | Execute C++ code | `GetLayoutFrom3DDotGeneralDimNums` |
| `Pat` | Define rewrite rule | `Pat<(source), (target), [constraints]>` |

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:25-230]()

### C++ Pattern Classes

Complex patterns requiring imperative logic use C++ `OpRewritePattern` specializations:

```mermaid
graph TB
    BasePattern["OpRewritePattern&lt;mhlo::CustomCallOp&gt;"]
    
    ConvertSoftmax["ConvertSoftmax"]
    ConvertLayerNorm["ConvertLayerNorm"]
    
    BasePattern2["OpRewritePattern&lt;cat::GemmRRROp&gt;"]
    ConvertTranspose["ConvertTransposeGemmRrrToBmmCrr"]
    
    BasePattern3["OpRewritePattern&lt;cat::BMMRRROp&gt;"]
    ConvertTranspose2["ConvertTransposeReshapeBmmRrrToBmmRcr"]
    ConvertBroadcast["ConvertBmmRRRBroadcastToReshapeGemmRRRReshape"]
    
    BasePattern --> ConvertSoftmax
    BasePattern --> ConvertLayerNorm
    BasePattern2 --> ConvertTranspose
    BasePattern3 --> ConvertTranspose2
    BasePattern3 --> ConvertBroadcast
```

**Diagram: C++ pattern class hierarchy showing custom conversion patterns**

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:64-326]()

## Layout Verification

Cat operations verify layout consistency using helper functions:

```cpp
LogicalResult VerifyBMMLayout(Value lhs, Value rhs, Value out,
                              llvm::StringRef layoutStr) {
  auto lhsShape = cast<ShapedType>(lhs.getType()).getShape();
  auto rhsShape = cast<ShapedType>(rhs.getType()).getShape();
  
  if (layoutStr == "rrr" && lhsShape[2] == rhsShape[1])
    return success();
  if (layoutStr == "rcr" && lhsShape[2] == rhsShape[2])
    return success();
  if (layoutStr == "crr" && lhsShape[1] == rhsShape[1])
    return success();
  if (layoutStr == "ccr" && lhsShape[1] == rhsShape[2])
    return success();
  
  return failure();
}
```

Each Cat operation's `verify()` method calls the appropriate verification function:

```cpp
LogicalResult BMMRRRPermuteOp::verify() {
  return VerifyBMMLayout(this->getLhs(), this->getRhs(), 
                         this->getOutput(), "rrr");
}
```

**Sources:** [compiler/lib/Dialect/Cat/IR/CatDialect.cpp:35-166]()

## Pass Integration

The `FuseMhloToCatPass` integrates into the compilation pipeline:

```cpp
struct FuseMhloToCatPass : public FuseMhloToCatBase<FuseMhloToCatPass> {
  void runOnOperation() override {
    MLIRContext &ctx = getContext();
    RewritePatternSet patterns(&ctx);
    auto funcOp = getOperation();

    populateFuseMhloToCatPattern(patterns);
    FrozenRewritePatternSet frozenPatterns(std::move(patterns));

    if (failed(applyPatternsAndFoldGreedily(funcOp, frozenPatterns))) {
      signalPassFailure();
    }
  }
};
```

The pass operates on `func.func` operations and applies all registered patterns using greedy rewriting until fixpoint.

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:328-344]()

## Relationship to Canonicalization

HloToCat conversion often works in tandem with canonicalization passes. The `CanonicalizeExt` pass includes patterns that simplify MHLO operations before or after Cat conversion:

**Pre-conversion simplifications:**
- Fold constant operations
- Eliminate redundant converts
- Simplify broadcast chains

**Post-conversion optimizations:**
- Dead code elimination of unused custom calls
- Constant folding in bias operations
- Shape inference and broadcast folding

**Sources:** [compiler/lib/Transforms/CanonicalizeExt.cpp:1-388](), [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp:1-2000]()

## Usage Example

A complete transformation pipeline might look like:

```bash
byteir-opt input.mlir \
  -hlo-graph-opt \
  -hlo-fusion-opt \
  -fuse-mhlo-to-cat \
  -canonicalize-ext \
  -cse
```

This sequence:
1. Performs high-level MHLO graph optimizations
2. Applies MHLO fusion patterns
3. Converts fused patterns to Cat operations
4. Canonicalizes the result
5. Eliminates common subexpressions

**Sources:** [compiler/test/Conversion/HloToCat/fused_ops.mlir:1]()

---

