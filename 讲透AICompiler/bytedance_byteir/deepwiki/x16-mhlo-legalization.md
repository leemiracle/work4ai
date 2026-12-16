<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page MHLO Legalization · fetched 2026-11-17 -->

# MHLO Legalization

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

MHLO Legalization is a transformation pass in the TensorFlow frontend that converts TensorFlow dialect operations to MHLO (Modular HLO) dialect operations. This pass is a critical component of the TensorFlow frontend compilation pipeline, enabling TensorFlow models to be lowered to the ByteIR compiler's intermediate representation.

For information about the broader TensorFlow frontend compilation pipeline, see [TensorFlow Frontend](#3.3). For dynamic shape handling in TensorFlow operations, see [Dynamic Shape Support](#3.3.2).

Sources: [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:1-40]()

## Overview

The `mhlo-legalize-tf-ext` pass converts specific TensorFlow operations that are not handled by the standard TensorFlow-to-MHLO conversion. The pass focuses on operations that require specialized handling for dynamic shapes, complex semantics, or optimized lowering patterns.

### Pass Architecture

```mermaid
graph TB
    TFOps["TensorFlow Operations<br/>tf.StridedSlice<br/>tf.BatchMatMulV2<br/>tf.Round<br/>tf.Tile<br/>tf.Reshape"]
    Pass["mhlo-legalize-tf-ext Pass"]
    Patterns["Conversion Patterns"]
    MHLOOps["MHLO Operations<br/>mhlo.slice<br/>mhlo.dynamic_slice<br/>mhlo.dot_general<br/>mhlo.round_nearest_even<br/>mhlo.dynamic_broadcast_in_dim"]
    
    TFOps --> Pass
    Pass --> Patterns
    Patterns --> MHLOOps
    
    StridedSlice["ConvertStridedSliceOp"]
    BatchMatMul["ConvertBatchMatMulV2Op"]
    Round["ConvertRoundOp"]
    Tile["ConvertTileOp"]
    Reshape["ConvertReshapeOp"]
    
    Patterns --> StridedSlice
    Patterns --> BatchMatMul
    Patterns --> Round
    Patterns --> Tile
    Patterns --> Reshape
```

Sources: [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:38-40](), [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:1-10]()

## Conversion Patterns

### StridedSlice Conversion

The `ConvertStridedSliceOp` pattern converts `tf.StridedSlice` operations to one of three MHLO operations depending on the operation's characteristics:

| Condition | Target MHLO Operation |
|-----------|----------------------|
| Static begin/end indices, static strides | `mhlo.slice` |
| Dynamic begin indices, static sizes, unit strides | `mhlo.dynamic_slice` |
| Dynamic begin/end indices or non-unit strides | `mhlo.real_dynamic_slice` |

```mermaid
graph TB
    Input["tf.StridedSlice<br/>(input, begin, end, strides)<br/>+ masks"]
    
    CheckStatic{"All static?<br/>begins, ends"}
    CheckDynamic{"Static sizes?<br/>Unit strides?"}
    
    StaticSlice["mhlo.slice<br/>(start_indices, limit_indices, strides)"]
    DynamicSlice["mhlo.dynamic_slice<br/>(input, start_indices, slice_sizes)"]
    RealDynamicSlice["mhlo.real_dynamic_slice<br/>(input, start, limit, strides)"]
    
    MaskProcessing["Mask Processing<br/>begin_mask<br/>end_mask<br/>shrink_axis_mask<br/>new_axis_mask<br/>ellipsis_mask"]
    
    ReverseOp["mhlo.reverse<br/>(if negative stride)"]
    ReshapeOp["mhlo.reshape or<br/>mhlo.dynamic_reshape<br/>(if masks present)"]
    
    Input --> MaskProcessing
    MaskProcessing --> CheckStatic
    CheckStatic -->|Yes| StaticSlice
    CheckStatic -->|No| CheckDynamic
    CheckDynamic -->|Yes| DynamicSlice
    CheckDynamic -->|No| RealDynamicSlice
    
    StaticSlice --> ReverseOp
    DynamicSlice --> ReverseOp
    RealDynamicSlice --> ReverseOp
    
    ReverseOp --> ReshapeOp
```

The conversion handles five different mask types that affect slicing behavior:

| Mask | Bits | Effect |
|------|------|--------|
| `begin_mask` | Bit i set | Ignore begin[i], start from 0 (or end if negative stride) |
| `end_mask` | Bit i set | Ignore end[i], slice to dimension size (or 0 if negative stride) |
| `shrink_axis_mask` | Bit i set | Dimension i has size 1 and is removed from output |
| `new_axis_mask` | Bit i set | Insert new dimension of size 1 at position i |
| `ellipsis_mask` | Bit i set | Expand to cover all remaining dimensions |

Sources: [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:98-697](), [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:2-137]()

#### StridedSlice Implementation Details

The `ConvertStridedSliceOp` class uses helper methods to handle different aspects of the conversion:

- `normalizeIndex()` - Converts negative indices to positive, handles boundary conditions
- `getDimSize()` - Extracts dimension size (static or dynamic) from tensor
- `getIndex()` - Extracts index values from begin/end/stride tensors
- `shapeBinary<T>()` - Performs shape computation operations (add/mul/div) on mixed static/dynamic values

Sources: [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:115-260]()

### BatchMatMulV2 Conversion

The `ConvertBatchMatMulV2Op` pattern converts `tf.BatchMatMulV2` to `mhlo.dot_general`. This pattern handles batched matrix multiplication with optional transpose flags.

```mermaid
graph LR
    Input["tf.BatchMatMulV2<br/>(lhs, rhs)<br/>adj_x, adj_y"]
    
    Config["Configure Dimensions<br/>batch_dimensions = [0..rank-2]<br/>contracting_dimensions<br/>based on adj_x, adj_y"]
    
    DotGeneral["mhlo.dot_general<br/>dot_dimension_numbers<br/>precision_config"]
    
    Input --> Config
    Config --> DotGeneral
```

**Dimension Configuration:**

| Parameter | When `adj_x = false` | When `adj_x = true` |
|-----------|---------------------|---------------------|
| LHS contracting dimension | `rank - 1` | `rank - 2` |

| Parameter | When `adj_y = false` | When `adj_y = true` |
|-----------|---------------------|---------------------|
| RHS contracting dimension | `rank - 2` | `rank - 1` |

Sources: [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:712-752](), [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:139-153]()

### Round Conversion

The `ConvertRoundOp` pattern converts `tf.Round` to MHLO operations based on the input element type:

```mermaid
graph TB
    Input["tf.Round<br/>(input)"]
    
    CheckType{"Element Type?"}
    
    Float["mhlo.round_nearest_even<br/>(input)"]
    Integer["Identity<br/>(no-op, return input)"]
    
    Input --> CheckType
    CheckType -->|"FloatType"| Float
    CheckType -->|"IntegerType"| Integer
```

Sources: [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:754-777](), [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:155-171]()

### Tile Conversion

The `ConvertTileOp` pattern converts `tf.Tile` to a combination of `mhlo.dynamic_broadcast_in_dim` and `mhlo.dynamic_reshape`. This conversion works by broadcasting the input tensor and then reshaping it to achieve the tiling effect.

```mermaid
graph TB
    Input["tf.Tile<br/>(input, multiples)"]
    
    ComputeShape["Compute Broadcast Shape<br/>broadcast_shape[2*i] = multiples[i]<br/>broadcast_shape[2*i+1] = input.dim[i]"]
    
    Broadcast["mhlo.dynamic_broadcast_in_dim<br/>(input, broadcast_shape)<br/>broadcast_dimensions = [1,3,5,...]"]
    
    Reshape["mhlo.dynamic_reshape<br/>(broadcast, output_shape)"]
    
    Input --> ComputeShape
    ComputeShape --> Broadcast
    Broadcast --> Reshape
```

**Example:** Tiling `tensor<1x64xf16>` with multiples `[1, 2]`:
1. Broadcast shape: `[1, 1, 2, 64]` (interleave multiples and dimensions)
2. Broadcast input to `[1, 1, 2, 64]` (broadcast dimensions `[1, 3]`)
3. Reshape to `[1, 128]` (final tiled output)

Sources: [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:779-852](), [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:172-189]()

### Reshape Conversion

The `ConvertReshapeOp` pattern converts `tf.Reshape` to either `mhlo.reshape` or `mhlo.dynamic_reshape` depending on whether the target shape is fully static or contains dynamic dimensions (represented by `-1`).

```mermaid
graph TB
    Input["tf.Reshape<br/>(tensor, shape)"]
    
    CheckShape{"Shape fully<br/>static?"}
    
    StaticReshape["mhlo.reshape<br/>(tensor)"]
    DynamicReshape["mhlo.dynamic_reshape<br/>(tensor, computed_shape)"]
    
    ComputeShape["Compute Dynamic Dimensions<br/>using shape dialect<br/>shape.num_elements<br/>shape.div"]
    
    Input --> CheckShape
    CheckShape -->|Yes| StaticReshape
    CheckShape -->|No| ComputeShape
    ComputeShape --> DynamicReshape
```

When the shape contains `-1`, the implementation uses shape dialect operations to compute the actual dimension size:

1. Calculate total number of elements using `shape.num_elements`
2. Divide by product of known dimensions using `shape.div`
3. Use result as the dynamic dimension size

Sources: [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:854-974](), [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:190-206]()

## Pass Registration and Usage

The `mhlo-legalize-tf-ext` pass is registered as part of the TensorFlow frontend transformation pipeline and can be invoked through the `tf-ext-opt` tool:

```bash
tf-ext-opt -mhlo-legalize-tf-ext input.mlir
```

The pass operates on `func.FuncOp` operations and uses greedy pattern rewriting to apply all conversion patterns until a fixed point is reached.

Sources: [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:17](), [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:1]()

## Dynamic Shape Support Integration

The legalized MHLO operations integrate with ByteIR's dynamic shape inference system. Several operations have registered shape inference functions:

| Operation | Shape Inference Registration |
|-----------|----------------------------|
| `mhlo.dot_general` | `registerDotGeneralInferReturnTypeComponents` |
| `mhlo.dynamic_broadcast_in_dim` | `registerDynamicBroadcastInDimInferReturnTypeComponents` |
| `mhlo.dynamic_reshape` | `registerDynamicReshapeInferReturnTypeComponents` |
| `mhlo.real_dynamic_slice` | `registerRealDynamicSliceInferReturnTypeComponents` |

For the StridedSlice custom call (when retained as a custom call rather than lowered):

- Static shape inference: `registerStridedSliceInferReturnTypeComponents`
- Bounded shape inference: `registerStridedSliceInferBoundedReturnTypeComponents`
- Shape reification: `registerStridedSliceReifyReturnTypeShapes`

Sources: [compiler/include/byteir/Dialect/mhlo/DynamicShapeOpRegister/Register.h:27-100](), [compiler/lib/Dialect/mhlo/DynamicShapeOpRegister/StridedSlice.cpp:1-371]()

## Test Coverage

The pass includes comprehensive test coverage for various scenarios:

| Test Case Category | Examples |
|-------------------|----------|
| StridedSlice variations | Dynamic rank, dynamic strides, begin/end masks, shrink masks, ellipsis masks, negative strides |
| Static vs dynamic | Static shapes, dynamic input shapes, dynamic begin/end indices |
| Edge cases | Removal of no-op slices, shape refinement from dynamic to static |
| Other operations | BatchMatMulV2 with static/dynamic shapes, Round with float/int types, Tile with dynamic shapes, Reshape with `-1` dimensions |

Sources: [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:1-206]()

---

