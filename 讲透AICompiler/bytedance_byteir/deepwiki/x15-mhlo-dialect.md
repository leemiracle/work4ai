<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page MHLO Dialect · fetched 2026-11-17 -->

# MHLO Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/include/byteir/Dialect/mhlo/Passes.h](compiler/include/byteir/Dialect/mhlo/Passes.h)
- [compiler/include/byteir/Dialect/mhlo/Passes.td](compiler/include/byteir/Dialect/mhlo/Passes.td)
- [compiler/include/byteir/Dialect/mhlo/Transforms/CanonicalizeExt.h](compiler/include/byteir/Dialect/mhlo/Transforms/CanonicalizeExt.h)
- [compiler/include/byteir/Dialect/mhlo/Transforms/DecomposeMhloCustomCallOps.h](compiler/include/byteir/Dialect/mhlo/Transforms/DecomposeMhloCustomCallOps.h)
- [compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h](compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h)
- [compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h](compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h)
- [compiler/include/byteir/Transforms/CanonicalizeExt.h](compiler/include/byteir/Transforms/CanonicalizeExt.h)
- [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp](compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp)
- [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td](compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td)
- [compiler/lib/Dialect/Cat/IR/CatDialect.cpp](compiler/lib/Dialect/Cat/IR/CatDialect.cpp)
- [compiler/lib/Dialect/mhlo/CMakeLists.txt](compiler/lib/Dialect/mhlo/CMakeLists.txt)
- [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp](compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp)
- [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp](compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp)
- [compiler/lib/Pipelines/HloGraphOpt.cpp](compiler/lib/Pipelines/HloGraphOpt.cpp)
- [compiler/lib/Transforms/CanonicalizeExt.cpp](compiler/lib/Transforms/CanonicalizeExt.cpp)
- [compiler/numerical/hlo/canonicalize_ext.mlir](compiler/numerical/hlo/canonicalize_ext.mlir)
- [compiler/scripts/gen_testcases_and_check_diff.sh](compiler/scripts/gen_testcases_and_check_diff.sh)
- [compiler/test/Conversion/HloToCat/fused_ops.mlir](compiler/test/Conversion/HloToCat/fused_ops.mlir)
- [compiler/test/Dialect/Mhlo/transforms/aggressiveFusion.mlir](compiler/test/Dialect/Mhlo/transforms/aggressiveFusion.mlir)
- [compiler/test/Dialect/Mhlo/transforms/elementFusion.mlir](compiler/test/Dialect/Mhlo/transforms/elementFusion.mlir)
- [compiler/test/Dialect/Transform/canonicalize.mlir](compiler/test/Dialect/Transform/canonicalize.mlir)
- [compiler/test/Pipelines/LinalgTensorOpt/elementwiseCodegen.mlir](compiler/test/Pipelines/LinalgTensorOpt/elementwiseCodegen.mlir)
- [compiler/test/Transforms/CanonicalizeExt/deprecated.mlir](compiler/test/Transforms/CanonicalizeExt/deprecated.mlir)
- [compiler/test/Transforms/CanonicalizeExt/elementwise.mlir](compiler/test/Transforms/CanonicalizeExt/elementwise.mlir)
- [tests/numerical_test/mlir_tests/cpu_ops/custom_call_byteir_addn.mlir](tests/numerical_test/mlir_tests/cpu_ops/custom_call_byteir_addn.mlir)

</details>



The MHLO (Meta High-Level Operations) dialect serves as the primary intermediate representation in ByteIR's compilation pipeline. This page documents MHLO operations, optimization passes, and the role of MHLO in transforming frontend IR into lower-level representations.

For information about converting MHLO to specialized operations, see [HloToCat Conversion](#4.3.3). For details on fusion passes that operate on MHLO, see [Fusion Passes](#4.3.1). For shape inference capabilities, see [Bounded Shape Inference](#4.2.1) and [Static Shape Inference](#4.2.1).

## Role in ByteIR Compilation

MHLO acts as the convergence point for all frontend compilers (PyTorch, ONNX, TensorFlow). After frontend compilation produces StableHLO or MHLO, the ByteIR compiler applies a series of dialect-specific transformations before lowering to Cat dialect (specialized operations) or Byre dialect (runtime IR).

```mermaid
graph TB
    subgraph "Frontend Output"
        STABLEHLO["StableHLO / MHLO<br/>from Frontends"]
    end
    
    subgraph "MHLO Transformations"
        CANON["CanonicalizeExt<br/>Pattern Simplification"]
        FUSION["Fusion Passes<br/>GenericFusion Framework"]
        SHAPE["Shape Inference<br/>Static/Bounded/Reification"]
        CONVERT["Custom Call Conversion<br/>ConvertOpToCustomCall"]
    end
    
    subgraph "Lowering Targets"
        CAT["Cat Dialect<br/>Specialized Ops"]
        BYRE["Byre Dialect<br/>Runtime IR"]
    end
    
    STABLEHLO --> CANON
    CANON --> FUSION
    FUSION --> SHAPE
    SHAPE --> CONVERT
    CONVERT --> CAT
    CONVERT --> BYRE
```

**Sources:** [compiler/lib/Pipelines/HloGraphOpt.cpp:34-73]()

## Component Organization

The MHLO dialect implementation in ByteIR is organized into four main libraries, as defined in the CMake build system:

| Library | Components | Purpose |
|---------|------------|---------|
| `ByteIRMhloUtils` | FusionUtil, ShapeInferUtil, Util | Core utilities for fusion and shape inference |
| `ByteIRMhloDynamicShapeOpRegister` | Dynamic shape registrations for ops like Concatenate, Convolution, DotLike, Reduce | Enables shape inference for dynamic operations |
| `ByteIRMhloAnalysis` | DimFromBroadcast, ShapeAnalysis | Analysis passes for shape propagation |
| `ByteIRMhloPasses` | 30+ transformation passes | Optimization, fusion, and conversion passes |

**Sources:** [compiler/lib/Dialect/mhlo/CMakeLists.txt:1-143]()

```mermaid
graph LR
    subgraph "ByteIRMhloUtils"
        FUTIL["FusionUtil.cpp<br/>Fusion helpers"]
        SUTIL["ShapeInferUtil.cpp<br/>Shape utilities"]
        UTIL["Util.cpp<br/>General utilities"]
    end
    
    subgraph "ByteIRMhloDynamicShapeOpRegister"
        CONCAT["Concatenate.cpp"]
        CONV["Convolution.cpp"]
        DOT["DotLike.cpp"]
        REDUCE["Reduce.cpp"]
        RESHAPE["ReshapeLike.cpp"]
    end
    
    subgraph "ByteIRMhloAnalysis"
        DIMB["DimFromBroadcast.cpp"]
        SHANA["ShapeAnalysis.cpp"]
    end
    
    subgraph "ByteIRMhloPasses"
        CANON["CanonicalizeExt.cpp"]
        GENFUSE["GenericFusion.cpp"]
        FOLDER["HloFolder.cpp"]
        SIMPLIFY["HloSimplify.cpp"]
        SHAPE_INF["StaticShapeInference.cpp<br/>BoundedShapeInference.cpp"]
    end
    
    ByteIRMhloDynamicShapeOpRegister --> SHANA
    ByteIRMhloUtils --> GENFUSE
    ByteIRMhloAnalysis --> SHAPE_INF
```

**Sources:** [compiler/lib/Dialect/mhlo/CMakeLists.txt:1-143]()

## Transformation Passes

ByteIR provides over 30 transformation passes for MHLO operations, organized into several categories:

### Canonicalization and Simplification

| Pass | Command-Line Flag | Purpose |
|------|-------------------|---------|
| `CanonicalizeExt` | `-canonicalize-ext` | Extended canonicalization beyond upstream MLIR patterns |
| `HloFolder` | `-hlo-fold` | Constant folding for MHLO operations |
| `HloSimplify` | `-hlo-simplify` | Graph simplification patterns |
| `HloMoveDown` | `-hlo-move-down` | Move operations toward outputs |
| `HloMoveUp` | `-hlo-move-up` | Move operations toward inputs |

The `CanonicalizeExt` pass includes patterns not found in upstream MLIR:

- **FoldBroadcastInDimConstWithBinary**: Fold broadcast_in_dim of constants into binary operations
- **FoldBroadcastInDimReshape**: Merge broadcast_in_dim with reshape when broadcast dimensions can be reduced
- **SimplifyAddInsertSlicesToInsertSlices**: Convert addition of insert_slice chains to insert_slice concatenation
- **SimplifyFullInsertSlicesToConcat**: Replace complete insert_slice coverage with mhlo.concatenate
- **FoldConcatWithContinuousSlices**: Merge adjacent slices fed into concatenate
- **EliminateRedundantConvertFromI1**: Remove redundant convert chains from i1 types
- **FoldMultiplyZero**: Replace multiply-by-zero with constant zero

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp:67-1773](), [compiler/include/byteir/Dialect/mhlo/Transforms/CanonicalizeExt.h:1-70]()

### Fusion Passes

ByteIR implements a generic fusion framework with specialized fusion strategies:

```mermaid
graph TB
    subgraph "Generic Fusion Framework"
        CONFIG["GenericFuserConfig<br/>fuse_attr, fuse_candidate<br/>fuse_start, fuse_trigger<br/>fuse_with, valid_single_op<br/>valid_fusion_pattern"]
        PASS["GenericFusionPass<br/>Template Base Class"]
        CONFIG --> PASS
    end
    
    subgraph "Fusion Strategies"
        ELEM["ElementwiseFusion<br/>__byteir_elementwise_fusion__"]
        MATMUL["MatmulEpilogueFusion<br/>__byteir_matmul_epilogue_fusion__"]
        REDUCE["ReductionFusion<br/>__byteir_reduction_fusion__"]
        AGGR["HloAggressiveFusion<br/>__byteir_hlo_aggressive_fusion__"]
        CAT_F["CatFusion<br/>__byteir_cat_fusion__"]
        CONV["ConvForwardFusion<br/>ConvBackwardFusion"]
    end
    
    PASS --> ELEM
    PASS --> MATMUL
    PASS --> REDUCE
    PASS --> AGGR
    PASS --> CAT_F
    PASS --> CONV
```

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:38-672](), [compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h:1-113]()

#### Elementwise Fusion

The elementwise fusion pass (`-fuse-element`) clusters elementwise MHLO operations into `mhlo.fusion` regions marked with `__byteir_elementwise_fusion__` attribute.

**Fusible Operations:**
- Elementwise operations: `mhlo.add`, `mhlo.multiply`, `mhlo.abs`, etc.
- Splat constants: `mhlo.constant` with uniform values
- Layout operations: `mhlo.broadcast_in_dim`, `mhlo.reshape`
- RNG operations: `byteir.rng_uniform`, `byteir.rng_normal` custom calls

**Fusion Policies:**
```cpp
// From GenericFusion.cpp
bool isFusibleTrigger(Operation *op) {
  if (isMhloElementwiseOp(op) || isa<mhlo::ReshapeOp>(op) || 
      isCustomMhloRngOp(op)) {
    return true;
  }
  if (isa<mhlo::BroadcastInDimOp>(op)) {
    auto src = op->getOperand(0);
    if (isDeepMhloFoldable(src.getDefiningOp())) {
      return true;
    }
    if (isScalarElementwiseMhloOp(src.getDefiningOp())) {
      return useCount(src) == 1;
    }
  }
  return false;
}
```

**Example:**
```mlir
// Input
func.func @example(%arg0: tensor<4xf32>, %arg1: tensor<4xf32>) -> tensor<4xf32> {
  %0 = mhlo.add %arg0, %arg1 : tensor<4xf32>
  %1 = mhlo.abs %0 : tensor<4xf32>
  %2 = mhlo.add %1, %arg0 : tensor<4xf32>
  return %2 : tensor<4xf32>
}

// After -fuse-element
func.func @example(%arg0: tensor<4xf32>, %arg1: tensor<4xf32>) -> tensor<4xf32> {
  %0 = mhlo.fusion(%arg0, %arg1) {__byteir_elementwise_fusion__} {
    ^bb0(%a: tensor<4xf32>, %b: tensor<4xf32>):
      %1 = mhlo.add %a, %b : tensor<4xf32>
      %2 = mhlo.abs %1 : tensor<4xf32>
      %3 = mhlo.add %2, %a : tensor<4xf32>
      mhlo.return %3 : tensor<4xf32>
  } : (tensor<4xf32>, tensor<4xf32>) -> tensor<4xf32>
  return %0 : tensor<4xf32>
}
```

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:80-218](), [compiler/test/Dialect/Mhlo/transforms/elementFusion.mlir:1-205]()

#### Matmul Epilogue Fusion

The matmul epilogue fusion pass (`-fuse-matmul-epilogue`) fuses `mhlo.dot` or `mhlo.dot_general` operations with subsequent elementwise epilogue operations (bias addition, activation functions).

**Pattern:**
```
mhlo.dot → elementwise ops (add, broadcast, activation) → fused pattern
```

**Fusion Configuration:**
- **Start**: `mhlo.DotOp` operations
- **Trigger**: Any non-dot operation following the dot
- **Fusible With**: Elementwise operations, broadcasts, constants

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:224-256]()

#### Reduction Fusion

The reduction fusion pass (`-fuse-reduction`) fuses `mhlo.reduce` operations with their producer elementwise operations.

**Validation**: Only fuses if the reduction dimensions are not singleton (size 1), ensuring meaningful computation reduction.

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:263-334]()

#### Aggressive Fusion

The aggressive fusion pass (`-hlo-aggressive-fusion`) creates the largest possible fusion clusters, including non-elementwise operations like `mhlo.torch_index_select`.

**Modes:**
- **Default**: Fuses all compatible MHLO operations into clusters
- **Outline Only** (`disable-fusion`): Creates fusion regions for single operations without actually fusing multiple ops together

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:341-390](), [compiler/test/Dialect/Mhlo/transforms/aggressiveFusion.mlir:1-63]()

### Shape Inference Passes

| Pass | Purpose | Dynamic Support |
|------|---------|-----------------|
| `StaticShapeInference` | Infer static shapes using InferShapedTypeOpInterface | Static only |
| `BoundedShapeInference` | Infer bounded ranges for dynamic shapes | Dynamic bounds |
| `ShapeReification` | Reify shape computations as explicit operations | Both |
| `InsertShapeConstraint` | Insert shape.meet ops for constraint propagation | Both |

**Dynamic Shape Registration**: Over 15 operations have dynamic shape inference registered in `ByteIRMhloDynamicShapeOpRegister`:
- `Concatenate.cpp`: Dynamic concatenation shape inference
- `Convolution.cpp`: Dynamic convolution output shapes
- `DotLike.cpp`: Dynamic matmul shapes (dot, dot_general, batch_matmul)
- `Reduce.cpp`: Dynamic reduction shapes
- `ReshapeLike.cpp`: Dynamic reshape, flatten, squeeze
- `Softmax.cpp`: Custom softmax shape inference

**Sources:** [compiler/include/byteir/Dialect/mhlo/Passes.td:28-353](), [compiler/lib/Dialect/mhlo/CMakeLists.txt:23-59]()

### Layout and Transformation Passes

| Pass | Command-Line Flag | Purpose |
|------|-------------------|---------|
| `LayoutTransformation` | `-transform-layout` | Transform Conv2d, BatchNorm layouts (NCHW ↔ NHWC) |
| `MatmulLayoutTransform` | `-matmul-layout-transform` | Insert transposes to match target matmul layout |
| `FuseBMMDimension` | `-fuse-bmm-dimension` | Reshape bmm operators to 3D batch matmul |
| `FuseTransposeIntoDotGeneral` | `-fuse-transpose-into-dot-general` | Fold transpose into dot_general dimension numbers |

**Sources:** [compiler/include/byteir/Dialect/mhlo/Passes.td:219-231, 162-174]()

### Custom Call and Conversion Passes

| Pass | Purpose |
|------|---------|
| `ConvertOpToCustomCall` | Convert operations (e.g., `mhlo.rng`) to `mhlo.custom_call` |
| `DecomposeMhloCustomCallOps` | Decompose custom calls back to standard MHLO operations |
| `UnfuseBatchNorm` | Decompose batch normalization into multiply and add |

The `DecomposeMhloCustomCallOps` pass accepts a list of custom call names to preserve:
```cpp
// Example: Decompose all except "byteir.addn"
createDecomposeMhloCustomCallOpsPass(/*legalOps=*/{"byteir.addn"})
```

**Sources:** [compiler/include/byteir/Dialect/mhlo/Passes.td:76-124](), [compiler/include/byteir/Dialect/mhlo/Transforms/DecomposeMhloCustomCallOps.h:1-36]()

## HloGraphOpt Pipeline

The `hlo-graph-opt` pipeline orchestrates MHLO transformations in a specific order:

```mermaid
graph TB
    INPUT["MHLO from Frontend"]
    
    INLINE["Inliner<br/>Inline function calls"]
    CANON1["Canonicalizer<br/>Standard patterns"]
    
    EXPAND["ExpandHloTuples<br/>Flatten tuple arguments"]
    CSE["CSE<br/>Common subexpression elimination"]
    FLATTEN["FlattenTuple<br/>Eliminate tuple ops"]
    
    CLEANUP1["CleanUpExt<br/>Extended cleanup"]
    
    UNFUSE["UnfuseBatchNorm<br/>Decompose batch norm"]
    FOLD1["HloFolder<br/>First fold pass"]
    FOLD2["HloFolder<br/>Second fold pass"]
    SIMPLIFY["HloSimplify<br/>Graph simplification"]
    
    LEGALIZE["LegalizeDotToDotGeneral<br/>Normalize dot ops"]
    FUSE_TRANS["FuseTransposeIntoDotGeneral<br/>Fold transposes"]
    
    DECOMPOSE["DecomposeMhloCustomCallOps<br/>cpu target only"]
    CANON2["Canonicalizer<br/>cpu target only"]
    
    CONVERT_RNG["ConvertOpToCustomCall<br/>mhlo.rng → custom_call"]
    
    REWRITE["RewriteWithConstraint<br/>batch_norm_grad"]
    
    CONVERT_HLO["ConvertHloToTensor<br/>mhlo.scatter → insert_slice"]
    
    CLEANUP2["CleanUpExt<br/>Final cleanup"]
    
    OUTPUT["Optimized MHLO"]
    
    INPUT --> INLINE
    INLINE --> CANON1
    CANON1 --> EXPAND
    EXPAND --> CSE
    CSE --> FLATTEN
    FLATTEN --> CLEANUP1
    CLEANUP1 --> UNFUSE
    UNFUSE --> FOLD1
    FOLD1 --> FOLD2
    FOLD2 --> SIMPLIFY
    SIMPLIFY --> LEGALIZE
    LEGALIZE --> FUSE_TRANS
    FUSE_TRANS --> DECOMPOSE
    DECOMPOSE --> CANON2
    CANON2 --> CONVERT_RNG
    CONVERT_RNG --> REWRITE
    REWRITE --> CONVERT_HLO
    CONVERT_HLO --> CLEANUP2
    CLEANUP2 --> OUTPUT
```

**CPU-Specific Logic**: For CPU targets, `DecomposeMhloCustomCallOps` decomposes all custom calls to standard MHLO operations before lowering.

**Sources:** [compiler/lib/Pipelines/HloGraphOpt.cpp:34-73]()

## Pattern-Based Canonicalization

The `CanonicalizeExt` pass implements sophisticated pattern matching for MHLO operations:

### Broadcast and Reshape Folding

**Pattern: Fold Broadcast with Constant in Binary Op**

When a constant is broadcast and immediately used in a binary operation with another constant, both can be folded:

```mlir
// Before
%cst0 = mhlo.constant dense<1.0> : tensor<4xf32>
%cst1 = mhlo.constant dense<2.0> : tensor<4xf32>
%bcast = mhlo.broadcast_in_dim %cst0, dims=[0] : tensor<4xf32> -> tensor<3x4xf32>
%result = mhlo.add %bcast, %cst1 : tensor<3x4xf32>

// After
%cst = mhlo.constant dense<3.0> : tensor<3x4xf32>
```

**Supported Binary Operations**: `mhlo.add`, `mhlo.div`, `mhlo.max`, `mhlo.min`, `mhlo.mul`, `mhlo.subtract`, `mhlo.rem`

**Pattern: Fold Broadcast with Reshape**

```mlir
// Before
%reshape = mhlo.reshape %arg : tensor<2x3xf32> -> tensor<6xf32>
%bcast = mhlo.broadcast_in_dim %reshape, dims=[1] : tensor<6xf32> -> tensor<4x6xf32>

// After (broadcast dimensions reduced)
%bcast = mhlo.broadcast_in_dim %arg, dims=[1, 2] : tensor<2x3xf32> -> tensor<4x2x3xf32>
```

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp:79-176]()

### Insert Slice Simplification

**Pattern: Simplify Insert Slice Chains to Concatenate**

When insert_slice operations cover the entire destination tensor along a single axis without overlap, they can be replaced with a single concatenate:

```mlir
// Before
%init = mhlo.constant dense<0.0> : tensor<3x4xf32>
%slice0 = tensor.insert_slice %src0 into %init[0, 0][1, 4][1, 1] 
  : tensor<1x4xf32> into tensor<3x4xf32>
%slice1 = tensor.insert_slice %src1 into %slice0[1, 0][1, 4][1, 1]
  : tensor<1x4xf32> into tensor<3x4xf32>
%slice2 = tensor.insert_slice %src2 into %slice1[2, 0][1, 4][1, 1]
  : tensor<1x4xf32> into tensor<3x4xf32>

// After
%concat = mhlo.concatenate %src0, %src1, %src2, dim=0 
  : (tensor<1x4xf32>, tensor<1x4xf32>, tensor<1x4xf32>) -> tensor<3x4xf32>
```

**Implementation Details:**
- Builds `InsertedSliceChain` tracking axis, start/end positions, and source operations
- Verifies unit stride, static sizes, and single-axis slicing
- Checks for non-overlapping coverage and complete destination filling
- Sorts operations by offset before creating concatenate

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp:178-508]()

### Concatenate Optimization

**Pattern: Fold Concatenate with Continuous Slices**

Adjacent slices from the same source tensor can be merged:

```mlir
// Before
%slice0 = mhlo.slice %src[0:10, :] : tensor<100x64xf32> -> tensor<10x64xf32>
%slice1 = mhlo.slice %src[10:20, :] : tensor<100x64xf32> -> tensor<10x64xf32>
%concat = mhlo.concatenate %slice0, %slice1, dim=0 
  : (tensor<10x64xf32>, tensor<10x64xf32>) -> tensor<20x64xf32>

// After
%slice = mhlo.slice %src[0:20, :] : tensor<100x64xf32> -> tensor<20x64xf32>
```

**Pattern: Fold Concatenate with Slices and Reshape**

When multiple slices from the same source are reshaped and then concatenated, the pattern can be simplified:

```mlir
// Before - Extract slices from last dimension, reshape to add batch dim, concatenate
%src : tensor<128x128xf32>
%slice0 = mhlo.slice %src[:, 0:32] -> tensor<128x32xf32>
%reshape0 = mhlo.reshape %slice0 -> tensor<1x128x32xf32>
%slice1 = mhlo.slice %src[:, 32:64] -> tensor<128x32xf32>
%reshape1 = mhlo.reshape %slice1 -> tensor<1x128x32xf32>
%concat = mhlo.concatenate %reshape0, %reshape1, dim=0 -> tensor<2x128x32xf32>

// After - Single reshape with adjusted shape
%reshape = mhlo.reshape %src -> tensor<4x128x32xf32>
```

**Conditions:**
- Slices extract equal-sized chunks from the last dimension
- Reshape expands dimension at the concatenation axis
- All slices are from the same source tensor

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp:640-904]()

### Type Conversion Optimization

**Pattern: Eliminate Redundant Convert from i1**

Chains of convert operations from i1 can be simplified:

```mlir
// Before
%i1_val : tensor<12xi1>
%f32_val = mhlo.convert %i1_val : (tensor<12xi1>) -> tensor<12xf32>
%i4_val = mhlo.convert %f32_val : (tensor<12xf32>) -> tensor<12xi4>

// After
%i4_val = mhlo.convert %i1_val : (tensor<12xi1>) -> tensor<12xi4>
```

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp:608-630]()

### Arithmetic Simplification

**Pattern: Fold Multiply with Zero**

Multiplication by zero constant is replaced with the zero constant:

```mlir
// Before
%zero = mhlo.constant dense<0.0> : tensor<128x128xf32>
%result = mhlo.multiply %arg, %zero : tensor<128x128xf32>

// After
%result = mhlo.constant dense<0.0> : tensor<128x128xf32>
```

This pattern applies to both scalar and tensor zeros, handling splat constants efficiently.

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp:906-941](), [compiler/test/Transforms/CanonicalizeExt/elementwise.mlir:72-79]()

## Numerical Testing Framework

ByteIR includes a numerical testing framework for validating MHLO transformations:

**Test Structure:**
```bash
# Run pass and verify results match expected output
# RUN: byteir-opt %s -canonicalize-ext="blind-fold=true fold-limit=-1" -o %t
# RUN: FileCheck %s < %t
# RUN: python3 %S/numerical_test.py %s %t
```

The framework:
1. Applies transformation passes to MLIR input
2. Checks output structure with FileCheck patterns
3. Executes numerical validation by comparing results against reference implementations

**Example Test Case:**

```mlir
func.func @transpose_non_splat_constant() -> tensor<3x1x3x32x3xf32> {
  %0 = mhlo.constant dense<...> : tensor<1x3x3x3x32xf32>
  %1 = mhlo.transpose %0 {permutation = dense<[1,0,2,4,3]>} 
    : tensor<1x3x3x3x32xf32> -> tensor<3x1x3x32x3xf32>
  return %1 : tensor<3x1x3x32x3xf32>
}
// CHECK-LABEL: transpose_non_splat_constant
// CHECK-NOT: mhlo.transpose
```

After canonicalization, the transpose is folded into the constant, producing a directly transposed constant value.

**Sources:** [compiler/numerical/hlo/canonicalize_ext.mlir:1-12](), [compiler/test/Transforms/CanonicalizeExt/elementwise.mlir:1-80]()

## Custom Call Operations

ByteIR extends MHLO with custom call operations for specialized functionality:

| Custom Call Name | Purpose | Decomposition Available |
|------------------|---------|-------------------------|
| `byteir.rng_uniform` | Uniform random number generation | Yes |
| `byteir.rng_normal` | Normal distribution random numbers | Yes |
| `byteir.softmax` | Fused softmax with axis parameter | Yes |
| `byteir.layer_norm` | Layer normalization | Yes |
| `byteir.addn` | N-ary addition (optimized for >2 inputs) | Yes → `mhlo.add` for 2 inputs |
| `byteir.repeat` | Repeat operation for tensor expansion | No |

**Custom Call Attributes:**

Custom calls use the `byteir_attrs` dictionary attribute to store operation-specific parameters:

```mlir
// Softmax with axis specification
%result = mhlo.custom_call @byteir.softmax(%input) {
  byteir_attrs = {axis = 1 : i64}
} : (tensor<128x1024xf32>) -> tensor<128x1024xf32>

// Addn with grappler optimizer flag
%result = mhlo.custom_call @byteir.addn(%arg0, %arg1, %arg2) {
  byteir_attrs = {_grappler_ArithmeticOptimizer_AddOpsRewriteStage = true}
} : (tensor<128xf32>, tensor<128xf32>, tensor<128xf32>) -> tensor<128xf32>
```

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:40-53](), [compiler/test/Transforms/CanonicalizeExt/elementwise.mlir:64-70](), [tests/numerical_test/mlir_tests/cpu_ops/custom_call_byteir_addn.mlir:1-5]()

## Integration Points

### To Cat Dialect

MHLO operations are converted to Cat dialect specialized operations through pattern matching:

```mermaid
graph LR
    subgraph "MHLO Operations"
        DOT["mhlo.dot_general<br/>with bias/activation"]
        CONV["mhlo.convolution<br/>with bias"]
        SOFTMAX["mhlo.custom_call<br/>@byteir.softmax"]
    end
    
    subgraph "Cat Dialect Operations"
        GEMM["cat.gemm_rcr_bias<br/>Fused GEMM"]
        CONV2D["cat.conv2d_bias<br/>Fused Conv"]
        SOFT["cat.softmax<br/>Specialized Softmax"]
    end
    
    DOT --> GEMM
    CONV --> CONV2D
    SOFTMAX --> SOFT
```

**Pattern-Based Conversion:** The `FuseHloToCat` pass uses TableGen patterns to match MHLO operation sequences and convert them to Cat operations. For details, see [HloToCat Conversion](#4.3.3).

**Sources:** [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp:64-95](), [compiler/test/Conversion/HloToCat/fused_ops.mlir:1-28]()

### To Linalg Dialect

After fusion, elementwise MHLO operations within fusion regions are lowered to Linalg generic operations:

```mlir
// MHLO fusion
mhlo.fusion(%arg0, %arg1) {__byteir_elementwise_fusion__} {
  %add = mhlo.add %arg0, %arg1 : tensor<1024xf32>
  %abs = mhlo.abs %add : tensor<1024xf32>
  mhlo.return %abs : tensor<1024xf32>
}

// After lowering to Linalg
linalg.generic {
  indexing_maps = [affine_map<(d0) -> (d0)>, ...],
  iterator_types = ["parallel"]
} ins(%arg0, %arg1 : tensor<1024xf32>, tensor<1024xf32>) 
  outs(%init : tensor<1024xf32>) {
^bb0(%a: f32, %b: f32, %out: f32):
  %add = arith.addf %a, %b : f32
  %abs = math.absf %add : f32
  linalg.yield %abs : f32
}
```

**Sources:** [compiler/test/Pipelines/LinalgTensorOpt/elementwiseCodegen.mlir:1-60]()

## Pass Registration

All MHLO passes are registered through the `registerByteIRMhloPassesExt()` function:

```cpp
inline void registerByteIRMhloPassesExt() {
  // Passes from Passes.td (auto-generated)
  registerByteIRMhloPasses();
  
  // Manually registered fusion passes
  ::mlir::registerPass([]() -> std::unique_ptr<::mlir::Pass> {
    return mlir::createElementFusionPass();
  });
  
  ::mlir::registerPass([]() -> std::unique_ptr<::mlir::Pass> {
    return mlir::createConcatSliceFusionPass();
  });
  
  ::mlir::registerPass([]() -> std::unique_ptr<::mlir::Pass> {
    return mlir::createCatFusionPass();
  });
  
  ::mlir::registerPass([]() -> std::unique_ptr<::mlir::Pass> {
    return mlir::createMatmulEpilogueFusionPass();
  });
  
  ::mlir::registerPass([]() -> std::unique_ptr<::mlir::Pass> {
    return mlir::createHloAggressiveFusionPass();
  });
}
```

**Sources:** [compiler/include/byteir/Dialect/mhlo/Passes.h:51-78]()

## Testing and Validation

ByteIR's test infrastructure for MHLO includes:

1. **Unit Tests**: Individual pass tests in `compiler/test/Dialect/Mhlo/transforms/`
2. **Numerical Tests**: Validation against reference implementations in `compiler/numerical/hlo/`
3. **End-to-End Tests**: Full pipeline tests in `compiler/test/E2E/`
4. **FileCheck Verification**: Pattern matching for transformation correctness

**Test Generation Script:**

The `gen_testcases_and_check_diff.sh` script generates and validates E2E test cases:

```bash
#!/bin/bash
# Generate test cases for various backends
python3 gen_testcases.py --top-dir ../test/E2E/CUDA/AliasLikeGPU --category=E2E
python3 gen_testcases.py --top-dir ../test/E2E/Host/Case0 --category HostPipeline
python3 gen_testcases.py --top-dir ../test/E2E/Host/Transpose --category HostPipeline

# Verify no unexpected changes
git diff --quiet ../test/E2E
```

**Sources:** [compiler/scripts/gen_testcases_and_check_diff.sh:1-29]()

---

