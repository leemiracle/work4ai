<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Cat Dialect · fetched 2026-11-17 -->

# Cat Dialect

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



## Purpose and Scope

The Cat (Computation Acceleration Templates) dialect is a specialized MLIR dialect in ByteIR that represents fused, layout-specific operations for matrix multiplication, batch matrix multiplication, and other linear algebra kernels. Cat serves as an intermediate representation between high-level MHLO operations and the runtime Byre dialect, enabling optimized code generation for GPU and CPU backends.

This document covers Cat dialect operations, layout specifications, conversion patterns, and integration with the compilation pipeline. For information about the higher-level MHLO dialect, see [MHLO Dialect](#4.2.1). For information about the runtime Byre dialect, see [Byre Dialect](#4.2.2). For details on the conversion process, see [HloToCat Conversion](#4.3.3).

## Operation Taxonomy

The Cat dialect provides specialized operations organized into four main categories:

### GEMM (General Matrix Multiply) Operations

GEMM operations perform matrix multiplication between 2D tensors with support for different memory layouts:

| Operation | Layout | Bias | Permute | Description |
|-----------|--------|------|---------|-------------|
| `cat.gemm_rrr` | Row-Row-Row | No | No | Standard matrix multiply |
| `cat.gemm_rcr` | Row-Column-Row | No | No | RHS transposed |
| `cat.gemm_rrr_bias` | Row-Row-Row | Yes | No | GEMM with bias addition |
| `cat.gemm_rcr_bias` | Row-Column-Row | Yes | No | GEMM with bias (RHS transposed) |
| `cat.gemm_rcr_permute` | Row-Column-Row | No | Yes | GEMM with 0-2-1-3 permute |
| `cat.gemm_rrr_permute` | Row-Row-Row | No | Yes | GEMM with 0-2-1-3 permute |

Layout notation: The three letters indicate the memory layout for (LHS, RHS, Output). "R" means row-major (last dimension is contiguous), "C" means column-major (first dimension is contiguous).

**Sources:** [compiler/lib/Dialect/Cat/IR/CatDialect.cpp:127-165](), [compiler/include/byteir/Dialect/Cat/IR/CatOps.td]()

### BMM (Batch Matrix Multiply) Operations

BMM operations perform batched matrix multiplication on 3D tensors:

```mermaid
graph TD
    subgraph "BMM Operation Categories"
        Basic["Basic BMM<br/>cat.bmm_rrr<br/>cat.bmm_rcr<br/>cat.bmm_crr<br/>cat.bmm_ccr"]
        Transpose["Transposed Output<br/>cat.bmm_rrc<br/>cat.bmm_rcc<br/>cat.bmm_crc<br/>cat.bmm_ccc"]
        Permute["With Permute<br/>cat.bmm_rrr_permute<br/>cat.bmm_rcr_permute"]
        Add["With Addition<br/>cat.bmm_rrr_add<br/>cat.bmm_rcr_add<br/>cat.bmm_crr_add"]
    end
    
    BMM["BMM Operations<br/>3D Batched MatMul"]
    BMM --> Basic
    BMM --> Transpose
    BMM --> Permute
    BMM --> Add
```

**Diagram: BMM operation variants organized by functionality**

**Sources:** [compiler/lib/Dialect/Cat/IR/CatDialect.cpp:110-121](), [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:124-230]()

### Activation and Normalization Operations

| Operation | Description | Attributes |
|-----------|-------------|------------|
| `cat.softmax` | Softmax activation | `axis: IntegerAttr` |
| `cat.layernorm` | Layer normalization | `axis: ArrayAttr`, `epsilon: FloatAttr` |

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:64-122]()

### Convolution Operations

| Operation | Layout | Bias | Description |
|-----------|--------|------|-------------|
| `cat.conv2d_nhwc_fhwc_nhwc` | NHWC | No | 2D convolution |
| `cat.conv2d_bias_nhwc_fhwc_nhwc` | NHWC | Yes | 2D convolution with bias |

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:309-397]()

## Layout Specification System

Cat operations use a string-based layout specification to encode memory layouts precisely:

```mermaid
graph LR
    subgraph "Layout Encoding"
        RRR["rrr<br/>LHS: Row-major<br/>RHS: Row-major<br/>Out: Row-major"]
        RCR["rcr<br/>LHS: Row-major<br/>RHS: Column-major<br/>Out: Row-major"]
        CRR["crr<br/>LHS: Column-major<br/>RHS: Row-major<br/>Out: Row-major"]
        CCR["ccr<br/>LHS: Column-major<br/>RHS: Column-major<br/>Out: Row-major"]
    end
    
    Verification["VerifyGemmLayout()<br/>VerifyBMMLayout()"]
    
    RRR -.-> Verification
    RCR -.-> Verification
    CRR -.-> Verification
    CCR -.-> Verification
```

**Diagram: Layout encoding system for matrix operations**

### Layout Verification

The Cat dialect implements compile-time verification of layout constraints:

```cpp
LogicalResult VerifyGemmLayout(Value lhs, Value rhs, Value out, StringRef layoutStr)
```

This function validates that tensor dimensions are compatible with the specified layout. For example, for "rrr" layout, it checks that `lhs.shape[1] == rhs.shape[0]`.

**Sources:** [compiler/lib/Dialect/Cat/IR/CatDialect.cpp:35-71]()

### Permute Operations

Some Cat operations support a `0-2-1-3` permutation on the output:

For `cat.gemm_rcr_permute` with attributes `t1` and `t2`:
- Input: `(M, K)` × `(N, K)` → `(M, N)`
- Reshape: `(M, N)` → `(B, t1, t2, D)` where `B * t1 = M` and `t2 * D = N`
- Permute: `(B, t1, t2, D)` → `(B, t2, t1, D)`

**Sources:** [compiler/lib/Dialect/Cat/IR/CatDialect.cpp:73-107]()

## Conversion from MHLO to Cat

The `FuseMhloToCat` pass converts MHLO operations into Cat dialect operations using pattern-based rewriting:

```mermaid
graph TB
    subgraph "MHLO Operations"
        Dot["mhlo.dot"]
        DotGeneral["mhlo.dot_general"]
        Transpose["mhlo.transpose"]
        Add["mhlo.add"]
        Broadcast["mhlo.broadcast_in_dim"]
        CustomCall["mhlo.custom_call"]
        Conv["mhlo.convolution"]
    end
    
    subgraph "Pattern Matching"
        DotPattern["MhloDotToGemmRRRPattern"]
        TransDotPattern["MhloTransposeDotToGemmRCRPattern"]
        BiasPattern["MhloDotBroadcastAddToGemmRRRBiasPattern"]
        PermutePattern["MhloCatGemmRCRTransToCatGemmRCRPermutePattern"]
        SoftmaxPattern["ConvertSoftmax"]
        LayerNormPattern["ConvertLayerNorm"]
    end
    
    subgraph "Cat Operations"
        GemmRRR["cat.gemm_rrr"]
        GemmRCR["cat.gemm_rcr"]
        GemmBias["cat.gemm_rrr_bias"]
        GemmPermute["cat.gemm_rcr_permute"]
        Softmax["cat.softmax"]
        LayerNorm["cat.layernorm"]
    end
    
    Dot --> DotPattern --> GemmRRR
    Transpose --> TransDotPattern
    Dot --> TransDotPattern --> GemmRCR
    Dot --> BiasPattern
    Broadcast --> BiasPattern
    Add --> BiasPattern --> GemmBias
    GemmRCR --> PermutePattern --> GemmPermute
    CustomCall --> SoftmaxPattern --> Softmax
    CustomCall --> LayerNormPattern --> LayerNorm
```

**Diagram: MHLO to Cat conversion pattern flow**

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:36-346]()

### Key Conversion Patterns

#### Pattern 1: Basic GEMM Conversion

```
mhlo.dot(lhs, rhs) → cat.gemm_rrr(lhs, rhs)
```

Implemented in `MhloDotToGemmRRRPattern` at [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:204-211]()

#### Pattern 2: Transpose Fusion

```
mhlo.dot(lhs, mhlo.transpose(rhs, [1,0])) → cat.gemm_rcr(lhs, rhs)
```

Implemented in `MhloTransposeDotToGemmRCRPattern` at [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:217-229]()

#### Pattern 3: Bias Addition Fusion

```
mhlo.add(mhlo.dot_general(lhs, rhs), mhlo.broadcast_in_dim(bias)) 
  → cat.gemm_rcr_bias(lhs, rhs, bias)
```

Requires dimension number matching and bias shape validation.

Implemented in `MhloDotGeneralBiasToCatGemmRCRBiasPattern` at [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:50-56]()

#### Pattern 4: Permute Fusion

```
mhlo.transpose(mhlo.reshape(cat.gemm_rcr(lhs, rhs)), [0,2,1,3]) 
  → cat.gemm_rcr_permute(lhs, rhs, t1, t2)
```

The `t1` and `t2` parameters are extracted from the reshape dimensions.

Implemented in `MhloCatGemmRCRTransToCatGemmRCRPermutePattern` at [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:110-118]()

#### Pattern 5: Softmax Conversion

```
mhlo.custom_call(@byteir.softmax, input, byteir_attrs={axis=N}) 
  → cat.softmax(input, axis=N)
```

The conversion extracts the `axis` attribute from `byteir_attrs` and may insert type conversion if needed.

Implementation at [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:64-95]()

#### Pattern 6: Layer Normalization Conversion

```
mhlo.custom_call(@byteir.layer_norm, input, scale, bias, 
                 byteir_attrs={axis=[...], epsilon=E}) 
  → cat.layernorm(input, scale, bias, axis=[...], epsilon=E)
```

Implementation at [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:97-122]()

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td](), [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp]()

### Advanced Fusion Patterns

The Cat dialect supports sophisticated multi-operation fusion:

#### BMM-Reshape-Transpose to BMM-Transpose

```
mhlo.transpose(
  mhlo.reshape(cat.bmm_rrr(lhs, rhs)), 
  [0,1,3,2]
) → cat.bmm_rrc(lhs, rhs)
```

This pattern eliminates the intermediate reshape and fuses the transpose into the BMM operation.

Implemented in `ConvertBmmReshapeTransposeToBmmReshape` at [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:232-284]()

#### Transpose-Reshape-BMM to BMM with Layout Change

```
cat.bmm_rrr(lhs, mhlo.reshape(mhlo.transpose(rhs, [0,1,3,2]))) 
  → cat.bmm_rcr(lhs, mhlo.reshape(rhs))
```

This optimizes by changing the BMM layout instead of performing transpose.

Implemented in `ConvertTransposeReshapeBmmRrrToBmmRcr` at [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:176-230]()

#### Transpose-GEMM to BMM

```
cat.gemm_rrr(mhlo.transpose(x, [1,0]), y) 
  → mhlo.reshape(cat.bmm_crr(mhlo.reshape(x), mhlo.reshape(y)))
```

Converts 2D GEMM with transpose to 3D BMM operations which may have better kernel implementations.

Implemented in `ConvertTransposeGemmRrrToBmmCrr` at [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:126-173]()

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:124-326]()

## Pass Implementation

The `FuseMhloToCatPass` is implemented as a greedy pattern rewriter pass:

```cpp
struct FuseMhloToCatPass : public FuseMhloToCatBase<FuseMhloToCatPass> {
  void runOnOperation() override {
    RewritePatternSet patterns(&getContext());
    populateFuseMhloToCatPattern(patterns);
    FrozenRewritePatternSet frozenPatterns(std::move(patterns));
    if (failed(applyPatternsAndFoldGreedily(funcOp, frozenPatterns))) {
      signalPassFailure();
    }
  }
};
```

The pass is registered as `-fuse-mhlo-to-cat` in the command-line interface.

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:328-346]()

### Pattern Population

The `populateFuseMhloToCatPattern` function registers all conversion patterns:

```cpp
void populateFuseMhloToCatPattern(RewritePatternSet &patterns) {
  populateWithGenerated(patterns);  // TableGen patterns
  patterns.add<ConvertSoftmax,
               ConvertLayerNorm,
               ConvertTransposeGemmRrrToBmmCrr,
               ConvertTransposeReshapeBmmRrrToBmmRcr,
               ConvertBmmReshapeTransposeToBmmReshape<...>,
               ...>();
}
```

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:348-365]()

## Integration in Compilation Pipeline

The Cat dialect sits at a critical juncture in the ByteIR compilation pipeline:

```mermaid
graph TB
    MHLO["MHLO Dialect<br/>High-level operations<br/>mhlo.dot, mhlo.convolution"]
    
    subgraph "Graph Optimization Phase"
        HloGraph["hlo-graph-opt<br/>Canonicalization"]
        HloFusion["hlo-fusion-opt<br/>Element Fusion<br/>MatMul Epilogue"]
    end
    
    subgraph "Cat Conversion Phase"
        FuseMhloToCat["fuse-mhlo-to-cat<br/>Pattern Matching<br/>Layout Selection"]
    end
    
    subgraph "Cat Dialect"
        CatGemm["cat.gemm_*<br/>cat.bmm_*"]
        CatActivation["cat.softmax<br/>cat.layernorm"]
        CatConv["cat.conv2d_*"]
    end
    
    subgraph "Lowering Phase"
        CatToLinalg["cat-to-linalg<br/>cat-to-gpu"]
        LinalgOpt["linalg-tensor-opt"]
    end
    
    Byre["Byre Dialect<br/>Runtime IR<br/>byre.compute"]
    
    MHLO --> HloGraph --> HloFusion
    HloFusion --> FuseMhloToCat
    FuseMhloToCat --> CatGemm
    FuseMhloToCat --> CatActivation
    FuseMhloToCat --> CatConv
    
    CatGemm --> CatToLinalg
    CatActivation --> CatToLinalg
    CatConv --> CatToLinalg
    
    CatToLinalg --> LinalgOpt --> Byre
```

**Diagram: Cat dialect integration in the ByteIR compilation pipeline**

The Cat dialect operates after high-level MHLO optimizations but before lowering to Linalg or GPU dialects. This position allows:

1. **Fusion opportunities**: Multiple MHLO operations are fused into single Cat operations
2. **Layout optimization**: Explicit layout encoding enables backend-specific optimizations
3. **Backend targeting**: Cat operations map cleanly to AIT (AITemplate) and Triton kernels

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp](), Architecture Diagram 3

## Example Transformations

### Example 1: GEMM with Bias

**Input MHLO:**
```mlir
func.func @gemm_bias(%lhs: tensor<8192x768xf32>, 
                     %rhs: tensor<2304x768xf32>, 
                     %bias: tensor<2304xf32>) -> tensor<8192x2304xf32> {
  %0 = "mhlo.dot_general"(%lhs, %rhs) {
    dot_dimension_numbers = #mhlo.dot<
      lhs_contracting_dimensions = [1], 
      rhs_contracting_dimensions = [1]>
  } : (tensor<8192x768xf32>, tensor<2304x768xf32>) -> tensor<8192x2304xf32>
  %1 = "mhlo.broadcast_in_dim"(%bias) {
    broadcast_dimensions = dense<1> : tensor<1xi64>
  } : (tensor<2304xf32>) -> tensor<8192x2304xf32>
  %2 = mhlo.add %0, %1 : tensor<8192x2304xf32>
  return %2 : tensor<8192x2304xf32>
}
```

**Output Cat:**
```mlir
func.func @gemm_bias(%lhs: tensor<8192x768xf32>, 
                     %rhs: tensor<2304x768xf32>, 
                     %bias: tensor<2304xf32>) -> tensor<8192x2304xf32> {
  %0 = cat.gemm_rcr_bias %lhs, %rhs, %bias 
    : (tensor<8192x768xf32>, tensor<2304x768xf32>, tensor<2304xf32>) 
    -> tensor<8192x2304xf32>
  return %0 : tensor<8192x2304xf32>
}
```

Three MHLO operations (dot_general, broadcast_in_dim, add) are fused into a single `cat.gemm_rcr_bias` operation.

**Sources:** [compiler/test/Conversion/HloToCat/fused_ops.mlir:29-39]()

### Example 2: BMM with Permute

**Input MHLO:**
```mlir
func.func @bmm_permute(%lhs: tensor<384x256x256xf32>, 
                       %rhs: tensor<384x256x64xf32>) 
                       -> tensor<64x256x6x64xf32> {
  %0 = "mhlo.dot_general"(%lhs, %rhs) {
    dot_dimension_numbers = #mhlo.dot<
      lhs_batching_dimensions = [0], 
      rhs_batching_dimensions = [0], 
      lhs_contracting_dimensions = [2], 
      rhs_contracting_dimensions = [1]>
  } : (tensor<384x256x256xf32>, tensor<384x256x64xf32>) 
    -> tensor<384x256x64xf32>
  %1 = mhlo.reshape %0 : (tensor<384x256x64xf32>) 
    -> tensor<64x6x256x64xf32>
  %2 = "mhlo.transpose"(%1) {
    permutation = dense<[0, 2, 1, 3]> : tensor<4xi64>
  } : (tensor<64x6x256x64xf32>) -> tensor<64x256x6x64xf32>
  return %2 : tensor<64x256x6x64xf32>
}
```

**Output Cat:**
```mlir
func.func @bmm_permute(%lhs: tensor<384x256x256xf32>, 
                       %rhs: tensor<384x256x64xf32>) 
                       -> tensor<64x256x6x64xf32> {
  %0 = cat.bmm_rrr_permute %lhs, %rhs {shape = 6 : i64} 
    : (tensor<384x256x256xf32>, tensor<384x256x64xf32>) 
    -> tensor<64x256x6x64xf32>
  return %0 : tensor<64x256x6x64xf32>
}
```

Three operations (dot_general, reshape, transpose) are fused into `cat.bmm_rrr_permute`.

**Sources:** [compiler/test/Conversion/HloToCat/fused_ops.mlir:41-50]()

### Example 3: Softmax

**Input MHLO:**
```mlir
func.func @softmax(%input: tensor<64x6x256x256xf32>) 
                   -> tensor<64x6x256x256xf32> {
  %0 = "mhlo.custom_call"(%input) {
    api_version = 1 : i32, 
    backend_config = "", 
    byteir_attrs = {axis = 3 : i64}, 
    call_target_name = "byteir.softmax", 
    has_side_effect = false
  } : (tensor<64x6x256x256xf32>) -> tensor<64x6x256x256xf32>
  return %0 : tensor<64x6x256x256xf32>
}
```

**Output Cat:**
```mlir
func.func @softmax(%input: tensor<64x6x256x256xf32>) 
                   -> tensor<64x6x256x256xf32> {
  %0 = cat.softmax %input {axis = 3 : i64} 
    : (tensor<64x6x256x256xf32>) -> tensor<64x6x256x256xf32>
  return %0 : tensor<64x6x256x256xf32>
}
```

The custom call is converted to a first-class Cat operation.

**Sources:** [compiler/test/Conversion/HloToCat/fused_ops.mlir:136-143]()

## Interaction with Canonicalization

Cat operations participate in canonicalization passes to enable further optimizations:

```mermaid
graph LR
    subgraph "Canonicalization Patterns"
        CatGemmBias["cat.gemm_rcr + bias"]
        MhloBroadcast["mhlo.broadcast_in_dim"]
        MhloAdd["mhlo.add"]
    end
    
    subgraph "Result"
        CatFused["cat.gemm_rcr_bias"]
    end
    
    CatGemmBias --> MhloBroadcast --> MhloAdd --> CatFused
```

**Diagram: Incremental fusion through canonicalization**

The canonicalization infrastructure allows Cat operations to be further fused with subsequent MHLO operations, enabling multi-stage optimization.

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td:66-80]()

## Testing and Validation

Cat dialect transformations are tested through:

1. **FileCheck tests**: Verify IR transformations at [compiler/test/Conversion/HloToCat/fused_ops.mlir]()
2. **Numerical tests**: Validate correctness against reference implementations
3. **Verification functions**: Compile-time checks in [compiler/lib/Dialect/Cat/IR/CatDialect.cpp:35-107]()

Example test structure:
```mlir
// RUN: byteir-opt -fuse-mhlo-to-cat --canonicalize --cse %s | FileCheck %s

func.func @test_name(...) -> ... {
  // Input MHLO operations
}
// CHECK-LABEL: func.func @test_name
// CHECK-NEXT: cat.operation_name
// CHECK-NEXT: return
```

**Sources:** [compiler/test/Conversion/HloToCat/fused_ops.mlir:1-10]()

---

