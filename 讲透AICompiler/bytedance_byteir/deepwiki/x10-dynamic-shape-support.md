<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Dynamic Shape Support · fetched 2026-11-17 -->

# Dynamic Shape Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/include/byteir/Dialect/mhlo/DynamicShapeOpRegister/Register.h](compiler/include/byteir/Dialect/mhlo/DynamicShapeOpRegister/Register.h)
- [compiler/lib/Dialect/mhlo/DynamicShapeOpRegister/StridedSlice.cpp](compiler/lib/Dialect/mhlo/DynamicShapeOpRegister/StridedSlice.cpp)
- [compiler/test/Transforms/boundedShapeInference.mlir](compiler/test/Transforms/boundedShapeInference.mlir)
- [compiler/test/Transforms/shapeReification.mlir](compiler/test/Transforms/shapeReification.mlir)
- [compiler/test/Transforms/staticShapeInference.mlir](compiler/test/Transforms/staticShapeInference.mlir)
- [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir](frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir)
- [frontends/tf-frontend/tf_mlir_ext/tests/set_repeat_out_batch_size.mlir](frontends/tf-frontend/tf_mlir_ext/tests/set_repeat_out_batch_size.mlir)
- [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc](frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc)
- [frontends/tf-frontend/tf_mlir_ext/transforms/set_repeat_out_batch_size.cc](frontends/tf-frontend/tf_mlir_ext/transforms/set_repeat_out_batch_size.cc)

</details>



## Purpose and Scope

This document describes the TensorFlow frontend's dynamic shape support mechanisms in ByteIR. It covers how TensorFlow operations with dynamic (runtime-determined) shapes are converted to MHLO while preserving or inferring shape information. The document focuses on three shape inference strategies (static, bounded, and reification), the shape registration system, and specific operation conversions that handle dynamic shapes.

For information about the TensorFlow frontend's MHLO legalization passes, see [MHLO Legalization](#3.3.1). For general shape analysis across all dialects, see [Optimization Passes](#4.3).

## Overview of Shape Inference Mechanisms

ByteIR's TensorFlow frontend supports three complementary approaches to handling dynamic shapes:

| Mechanism | Description | Use Case |
|-----------|-------------|----------|
| **Static Shape Inference** | Resolves dynamic shapes to concrete dimensions at compile time | When all shape-determining inputs are constant or can be computed from static information |
| **Bounded Shape Inference** | Infers upper bounds for dynamic dimensions | When exact shapes are unknown but maximum sizes can be determined for buffer allocation |
| **Shape Reification** | Computes shapes at runtime using shape dialect operations | When shapes depend on runtime values and cannot be statically determined |

### Shape Inference Architecture

```mermaid
graph TB
    TFOp["TensorFlow Operation<br/>(tensor<?x?xf32>)"]
    
    StaticInfer["Static Shape Inference<br/>inferReturnTypeComponents()"]
    BoundedInfer["Bounded Shape Inference<br/>inferBoundedReturnTypeComponents()"]
    ReifyShapes["Shape Reification<br/>reifyReturnTypeShapes()"]
    
    StaticResult["Concrete Shape<br/>tensor<8x4xf32>"]
    BoundedResult["Bounded Shape<br/>tensor<?x?xf32><br/>{byteir.bounded_shape=[8,4]}"]
    ReifyResult["Runtime Shape Computation<br/>tensor<?x?xf32> + shape ops"]
    
    Registry["DynamicShapeOpRegister<br/>Registration System"]
    
    TFOp --> StaticInfer
    TFOp --> BoundedInfer
    TFOp --> ReifyShapes
    
    Registry --> StaticInfer
    Registry --> BoundedInfer
    Registry --> ReifyShapes
    
    StaticInfer --> StaticResult
    BoundedInfer --> BoundedResult
    ReifyShapes --> ReifyResult
```

**Sources:** [compiler/include/byteir/Dialect/mhlo/DynamicShapeOpRegister/Register.h:1-125]()

## Dynamic Shape Registration System

ByteIR provides a pluggable registration system for defining shape inference behavior for MHLO operations. This system allows operations to register callbacks for each of the three inference modes.

### Registration Interface

The registration system defines three primary registration functions:

```mermaid
graph LR
    subgraph "Registration Functions"
        RegStatic["registerXXXInferReturnTypeComponents()"]
        RegBounded["registerXXXInferBoundedReturnTypeComponents()"]
        RegReify["registerXXXReifyReturnTypeShapes()"]
    end
    
    subgraph "Registration Helpers"
        InferReg["InferReturnTypeComponentsRegistration"]
        BoundedReg["InferBoundedReturnTypeComponentsRegistration"]
        ReifyReg["ReifyReturnTypeShapesRegistration"]
    end
    
    subgraph "Registered Operations"
        Dot["mhlo.dot"]
        DotGeneral["mhlo.dot_general"]
        DynamicBcast["mhlo.dynamic_broadcast_in_dim"]
        RealDynSlice["mhlo.real_dynamic_slice"]
        StridedSlice["byteir.tf.StridedSlice"]
        Softmax["byteir.softmax"]
    end
    
    RegStatic --> InferReg
    RegBounded --> BoundedReg
    RegReify --> ReifyReg
    
    InferReg --> Dot
    InferReg --> DotGeneral
    InferReg --> DynamicBcast
    InferReg --> RealDynSlice
    InferReg --> StridedSlice
    
    BoundedReg --> StridedSlice
    
    ReifyReg --> Dot
    ReifyReg --> StridedSlice
```

**Sources:** [compiler/include/byteir/Dialect/mhlo/DynamicShapeOpRegister/Register.h:18-125]()

### Registered Operations

The following table lists key operations with registered shape inference:

| Operation | Static Inference | Bounded Inference | Reification |
|-----------|------------------|-------------------|-------------|
| `mhlo.convolution` | ✓ | - | - |
| `mhlo.dot` | ✓ | - | ✓ |
| `mhlo.dot_general` | ✓ | - | - |
| `mhlo.dynamic_broadcast_in_dim` | ✓ | - | ✓ |
| `mhlo.dynamic_reshape` | ✓ | - | - |
| `mhlo.real_dynamic_slice` | ✓ | - | - |
| `mhlo.reduce` | ✓ | - | - |
| `byteir.softmax` | ✓ | - | ✓ |
| `byteir.tf.StridedSlice` | ✓ | ✓ | ✓ |
| `byteir.non_zero` | - | ✓ | - |
| `byteir.dynamic_partition` | - | ✓ | - |

**Sources:** [compiler/include/byteir/Dialect/mhlo/DynamicShapeOpRegister/Register.h:44-77]()

## TensorFlow Operation Conversion with Dynamic Shapes

### StridedSlice Operation

The `tf.StridedSlice` operation is a complex example that demonstrates comprehensive dynamic shape handling. It supports multiple mask parameters that affect output shape computation.

#### StridedSlice Conversion Flow

```mermaid
graph TB
    Input["tf.StridedSlice<br/>input: tensor&lt;?x26xf16&gt;<br/>begin: tensor&lt;2xi32&gt;<br/>end: tensor&lt;2xi32&gt;<br/>strides: tensor&lt;2xi32&gt;<br/>begin_mask, end_mask, etc."]
    
    Analysis["ConvertStridedSliceOp Pattern<br/>Analyze masks and indices"]
    
    CheckStatic{"All begins/ends<br/>static?"}
    CheckStrides{"All strides = 1<br/>and sizes static?"}
    
    Reverse{"Negative<br/>strides?"}
    ReverseOp["mhlo.ReverseOp"]
    
    SliceOp["mhlo.SliceOp<br/>(static slice)"]
    DynSliceOp["mhlo.DynamicSliceOp<br/>(runtime begin, static size)"]
    RealDynSliceOp["mhlo.RealDynamicSliceOp<br/>(fully dynamic)"]
    
    Reshape{"Shrink/New<br/>axis mask?"}
    ReshapeOp["mhlo.ReshapeOp or<br/>mhlo.DynamicReshapeOp"]
    
    Output["MHLO Output"]
    
    Input --> Analysis
    Analysis --> Reverse
    Reverse -->|Yes| ReverseOp
    Reverse -->|No| CheckStatic
    ReverseOp --> CheckStatic
    
    CheckStatic -->|Yes| SliceOp
    CheckStatic -->|No| CheckStrides
    CheckStrides -->|Yes| DynSliceOp
    CheckStrides -->|No| RealDynSliceOp
    
    SliceOp --> Reshape
    DynSliceOp --> Reshape
    RealDynSliceOp --> Reshape
    
    Reshape -->|Yes| ReshapeOp
    Reshape -->|No| Output
    ReshapeOp --> Output
```

**Sources:** [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:98-697]()

#### Mask Processing

The `ConvertStridedSliceOp` pattern handles five types of masks that affect shape computation:

| Mask | Purpose | Effect on Shape |
|------|---------|----------------|
| `begin_mask` | Ignore begin index for dimension | Use 0 (or dim_size for negative stride) |
| `end_mask` | Ignore end index for dimension | Use dim_size (or 0 for negative stride) |
| `shrink_axis_mask` | Remove dimension from output | Dimension not present in output shape |
| `new_axis_mask` | Add dimension to output | Add dimension of size 1 |
| `ellipsis_mask` | Expand to multiple dimensions | Fill with SAME mask for omitted dims |

**Sources:** [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:106-397]()

#### Dynamic Shape Computation Example

For an operation like:
```mlir
func.func @dynamic_input_shape_StridedSlice(%arg0: tensor<?x26xf16>) 
    -> tensor<?x12xf16> {
  %0 = "tf.Const"() {value = dense<0> : tensor<2xi32>} : () -> tensor<2xi32>
  %1 = "tf.Const"() {value = dense<[0, 12]> : tensor<2xi32>} : () -> tensor<2xi32>
  %2 = "tf.Const"() {value = dense<1> : tensor<2xi32>} : () -> tensor<2xi32>
  %3 = "tf.StridedSlice"(%arg0, %0, %1, %2) 
    { begin_mask = 3 : i64, end_mask = 1 : i64 } 
    : (tensor<?x26xf16>, tensor<2xi32>, tensor<2xi32>, tensor<2xi32>) 
    -> tensor<?x12xf16>
  return %3 : tensor<?x12xf16>
}
```

The conversion generates:
- `mhlo.real_dynamic_slice` to handle the dynamic first dimension
- `mhlo.dynamic_reshape` to reshape the result

**Sources:** [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:118-128]()

### BatchMatMulV2 Operation

The `tf.BatchMatMulV2` operation demonstrates simpler dynamic shape handling:

```mermaid
graph LR
    Input["tf.BatchMatMulV2<br/>lhs: tensor&lt;?x246x16xf16&gt;<br/>rhs: tensor&lt;?x16x16xf16&gt;<br/>adj_x, adj_y"]
    
    Check["ConvertBatchMatMulV2Op<br/>Check rank and batch dims"]
    
    DotGeneral["mhlo.DotGeneralOp<br/>batching_dimensions=[0]<br/>contracting_dimensions"]
    
    Output["Output: tensor&lt;?x246x16xf16&gt;"]
    
    Input --> Check
    Check --> DotGeneral
    DotGeneral --> Output
```

The pattern:
1. Verifies both operands are ranked tensors
2. Checks batch dimensions are compatible
3. Computes dimension numbers based on `adj_x` and `adj_y`
4. Creates `mhlo.dot_general` with appropriate contracting/batching dimensions

**Sources:** [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:712-752](), [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:147-153]()

### Tile Operation

The `tf.Tile` operation uses `mhlo.dynamic_broadcast_in_dim` and `mhlo.dynamic_reshape` to replicate tensors:

```mermaid
graph TB
    TileOp["tf.Tile<br/>input: tensor&lt;1x64xf16&gt;<br/>multiples: tensor&lt;2xi32&gt;"]
    
    ExtractMultiples["Extract multiples using<br/>tensor.ExtractOp"]
    
    CreateBcastShape["Create broadcast shape:<br/>[mult[0], 1, mult[1], 64]"]
    
    Broadcast["mhlo.DynamicBroadcastInDimOp<br/>broadcast_dimensions=[1,3]"]
    
    Reshape["mhlo.DynamicReshapeOp<br/>to [mult[0], mult[1]*64]"]
    
    Output["Output: tensor&lt;1x?xf16&gt;"]
    
    TileOp --> ExtractMultiples
    ExtractMultiples --> CreateBcastShape
    CreateBcastShape --> Broadcast
    Broadcast --> Reshape
    Reshape --> Output
```

**Sources:** [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:779-852](), [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:172-188]()

### Reshape Operation

The `tf.Reshape` operation with `-1` dimensions uses shape dialect operations to compute the inferred dimension:

```mermaid
graph TB
    ReshapeOp["tf.Reshape<br/>tensor: tensor&lt;?x24xf16&gt;<br/>shape: [-1, 24, 1]"]
    
    GetInputShape["shape.shape_of<br/>Get input shape"]
    
    NumElements["shape.num_elements<br/>Compute total elements"]
    
    DivideShape["shape.div<br/>Divide by known dims (24*1)"]
    
    BuildShape["shape.from_extents<br/>Build output shape"]
    
    DynReshape["mhlo.DynamicReshapeOp"]
    
    Output["Output: tensor&lt;?x24x1xf16&gt;"]
    
    ReshapeOp --> GetInputShape
    GetInputShape --> NumElements
    NumElements --> DivideShape
    DivideShape --> BuildShape
    BuildShape --> DynReshape
    DynReshape --> Output
```

**Sources:** [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:854-947](), [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:190-206]()

## Shape Inference Pass Integration

### Static Shape Inference Pass

The static shape inference pass (`-static-shape-infer`) resolves dynamic shapes to concrete dimensions when possible:

**Input:**
```mlir
func.func @several_ops(%arg0: tensor<?x4xf32> {byteir.static_shape = [8, 4]}) 
    -> tensor<?x4xf32> {
  %0 = "mhlo.dot"(%arg0, %arg1) : (tensor<?x4xf32>, tensor<4x4xf32>) 
    -> tensor<?x4xf32>
  return %0 : tensor<?x4xf32>
}
```

**Output:**
```mlir
func.func @several_ops(%arg0: tensor<8x4xf32>) -> tensor<8x4xf32> {
  %0 = "mhlo.dot"(%arg0, %arg1) : (tensor<8x4xf32>, tensor<4x4xf32>) 
    -> tensor<8x4xf32>
  return %0 : tensor<8x4xf32>
}
```

The pass uses the `byteir.static_shape` attribute on arguments to propagate concrete shapes through operations.

**Sources:** [compiler/test/Transforms/staticShapeInference.mlir:1-49]()

### Bounded Shape Inference Pass

The bounded shape inference pass (`-bounded-shape-infer`) adds upper bound metadata to dynamic dimensions:

**Input:**
```mlir
func.func @main(%arg0: tensor<?x4xf32> {byteir.bounded_shape = [8, 4]}) 
    -> tensor<?x4xf32> {
  %0 = mhlo.add %arg0, %arg1 : tensor<?x4xf32>
  return %0 : tensor<?x4xf32>
}
```

**Output:**
```mlir
func.func @main(%arg0: tensor<?x4xf32, {byteir.bounded_shape = [8, 4]}>) 
    -> tensor<?x4xf32, {byteir.bounded_shape = [8, 4]}> {
  %0 = mhlo.add %arg0, %arg1 : tensor<?x4xf32, {byteir.bounded_shape = [8, 4]}>
  return %0 : tensor<?x4xf32, {byteir.bounded_shape = [8, 4]}>
}
```

Bounded shapes are encoded as type attributes and propagated through operations.

**Sources:** [compiler/test/Transforms/boundedShapeInference.mlir:1-121]()

### Shape Reification Pass

The shape reification pass (`-byteir-shape-reification`) replaces `shape.shape_of` operations with concrete shape computations:

**Input:**
```mlir
func.func @several_ops(%arg0: tensor<?x2xf32>) {
  %0 = "mhlo.dot"(%arg0, %arg1) : (tensor<?x2xf32>, tensor<2x4xf32>) 
    -> tensor<?x4xf32>
  %1 = shape.shape_of %0 : tensor<?x4xf32> -> tensor<2xindex>
}
```

**Output:**
```mlir
func.func @several_ops(%arg0: tensor<?x2xf32>) {
  %c0 = arith.constant 0 : index
  %c4 = arith.constant 4 : index
  %dim = tensor.dim %arg0, %c0 : tensor<?x2xf32>
  %shape = tensor.from_elements %dim, %c4 : tensor<2xindex>
}
```

This pass eliminates shape computations by reifying them based on registered shape inference functions.

**Sources:** [compiler/test/Transforms/shapeReification.mlir:1-97]()

## Shape Constraint Validation

ByteIR registers shape constraint validators for operations to ensure shape compatibility:

```mermaid
graph LR
    subgraph "Constraint Registration"
        ConcatConstraint["registerConcatenateShapeConstraints()"]
        DotGeneralConstraint["registerDotGeneralShapeConstraints()"]
        DynPartConstraint["registerDynamicPartitionShapeConstraints()"]
        DynReshapeConstraint["registerDynamicReshapeShapeConstraints()"]
        EinsumConstraint["registerEinsumShapeConstraints()"]
    end
    
    subgraph "Validation Points"
        Concat["mhlo.concatenate<br/>Check matching dims"]
        DotGen["mhlo.dot_general<br/>Check contracting dims"]
        DynPart["byteir.dynamic_partition<br/>Check partition bounds"]
        DynResh["mhlo.dynamic_reshape<br/>Check element count"]
        Einsum["mhlo.einsum<br/>Check dimension compatibility"]
    end
    
    ConcatConstraint --> Concat
    DotGeneralConstraint --> DotGen
    DynPartConstraint --> DynPart
    DynReshapeConstraint --> DynResh
    EinsumConstraint --> Einsum
```

**Sources:** [compiler/include/byteir/Dialect/mhlo/DynamicShapeOpRegister/Register.h:103-121]()

## Special Case: Repeat Operation

The TensorFlow frontend includes a special pass for setting static batch sizes on `tf.Repeat` operations:

The `SetRepeatOutBatchSizePass` (`-set-repeat-out-batch-size`) allows specifying a concrete batch size for the output of Repeat operations:

**Input:**
```mlir
func.func @repeat_dynamic(%arg0: tensor<4x6xf32>, %arg1: tensor<4xi32>) 
    -> tensor<?x6xf32> {
  %0 = "tf.Repeat"(%arg0, %arg1) : (tensor<4x6xf32>, tensor<4xi32>) 
    -> tensor<?x6xf32>
  return %0 : tensor<?x6xf32>
}
```

**With `-set-repeat-out-batch-size=128`:**
```mlir
func.func @repeat_dynamic(%arg0: tensor<4x6xf32>, %arg1: tensor<4xi32>) 
    -> tensor<128x6xf32> {
  %0 = "tf.Repeat"(%arg0, %arg1) : (tensor<4x6xf32>, tensor<4xi32>) 
    -> tensor<128x6xf32>
  return %0 : tensor<128x6xf32>
}
```

This pass is useful when the maximum repeat count is known from the application context.

**Sources:** [frontends/tf-frontend/tf_mlir_ext/transforms/set_repeat_out_batch_size.cc:1-123](), [frontends/tf-frontend/tf_mlir_ext/tests/set_repeat_out_batch_size.mlir:1-30]()

## Summary

The TensorFlow frontend's dynamic shape support provides:

1. **Three-tier shape inference**: Static, bounded, and runtime reification
2. **Pluggable registration**: Operations can register callbacks for each inference mode
3. **Complex operation handling**: Special logic for operations like `StridedSlice` with mask parameters
4. **Shape dialect integration**: Uses MLIR's shape dialect for runtime shape computation
5. **Pass-based propagation**: Multiple passes that propagate and refine shape information

This infrastructure enables the TensorFlow frontend to handle models with dynamic shapes while maximizing static shape information for optimization opportunities.

---

