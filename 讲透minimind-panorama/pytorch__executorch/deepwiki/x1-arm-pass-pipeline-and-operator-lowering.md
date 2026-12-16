<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/executorch · extra page Arm Pass Pipeline and Operator Lowering · fetched 2026-11-26 -->

# Arm Pass Pipeline and Operator Lowering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/arm/SYMINT_ET_LOWERING.md](backends/arm/SYMINT_ET_LOWERING.md)
- [backends/arm/_passes/__init__.py](backends/arm/_passes/__init__.py)
- [backends/arm/_passes/accumulate_index_put_pass.py](backends/arm/_passes/accumulate_index_put_pass.py)
- [backends/arm/_passes/arm_pass.py](backends/arm/_passes/arm_pass.py)
- [backends/arm/_passes/arm_pass_manager.py](backends/arm/_passes/arm_pass_manager.py)
- [backends/arm/_passes/arm_pass_utils.py](backends/arm/_passes/arm_pass_utils.py)
- [backends/arm/_passes/broadcast_args_pass.py](backends/arm/_passes/broadcast_args_pass.py)
- [backends/arm/_passes/canonicalize_gather_pass.py](backends/arm/_passes/canonicalize_gather_pass.py)
- [backends/arm/_passes/cast_int64_pass.py](backends/arm/_passes/cast_int64_pass.py)
- [backends/arm/_passes/cast_to_int32_pass.py](backends/arm/_passes/cast_to_int32_pass.py)
- [backends/arm/_passes/convert_split_to_slice.py](backends/arm/_passes/convert_split_to_slice.py)
- [backends/arm/_passes/convert_squeezes_to_view.py](backends/arm/_passes/convert_squeezes_to_view.py)
- [backends/arm/_passes/decompose_add_sub_alpha_pass.py](backends/arm/_passes/decompose_add_sub_alpha_pass.py)
- [backends/arm/_passes/decompose_addmm_pass.py](backends/arm/_passes/decompose_addmm_pass.py)
- [backends/arm/_passes/decompose_as_strided_copy_pass.py](backends/arm/_passes/decompose_as_strided_copy_pass.py)
- [backends/arm/_passes/decompose_batch_norm_no_stats.py](backends/arm/_passes/decompose_batch_norm_no_stats.py)
- [backends/arm/_passes/decompose_cosine_similarity_pass.py](backends/arm/_passes/decompose_cosine_similarity_pass.py)
- [backends/arm/_passes/decompose_cumsum_pass.py](backends/arm/_passes/decompose_cumsum_pass.py)
- [backends/arm/_passes/decompose_div_pass.py](backends/arm/_passes/decompose_div_pass.py)
- [backends/arm/_passes/decompose_div_tensor_mode.py](backends/arm/_passes/decompose_div_tensor_mode.py)
- [backends/arm/_passes/decompose_embedding_pass.py](backends/arm/_passes/decompose_embedding_pass.py)
- [backends/arm/_passes/decompose_floor_divide_pass.py](backends/arm/_passes/decompose_floor_divide_pass.py)
- [backends/arm/_passes/decompose_glu_pass.py](backends/arm/_passes/decompose_glu_pass.py)
- [backends/arm/_passes/decompose_grouped_conv_pass.py](backends/arm/_passes/decompose_grouped_conv_pass.py)
- [backends/arm/_passes/decompose_groupnorm_pass.py](backends/arm/_passes/decompose_groupnorm_pass.py)
- [backends/arm/_passes/decompose_index_select_to_gather_pass.py](backends/arm/_passes/decompose_index_select_to_gather_pass.py)
- [backends/arm/_passes/decompose_index_tensor_to_gather_pass.py](backends/arm/_passes/decompose_index_tensor_to_gather_pass.py)
- [backends/arm/_passes/decompose_layernorm_pass.py](backends/arm/_passes/decompose_layernorm_pass.py)
- [backends/arm/_passes/decompose_leaky_relu_pass.py](backends/arm/_passes/decompose_leaky_relu_pass.py)
- [backends/arm/_passes/decompose_linalg_vector_norm_pass.py](backends/arm/_passes/decompose_linalg_vector_norm_pass.py)
- [backends/arm/_passes/decompose_linear_pass.py](backends/arm/_passes/decompose_linear_pass.py)
- [backends/arm/_passes/decompose_logit_pass.py](backends/arm/_passes/decompose_logit_pass.py)
- [backends/arm/_passes/decompose_meandim_pass.py](backends/arm/_passes/decompose_meandim_pass.py)
- [backends/arm/_passes/decompose_ne_pass.py](backends/arm/_passes/decompose_ne_pass.py)
- [backends/arm/_passes/decompose_permute_for_u55_pass.py](backends/arm/_passes/decompose_permute_for_u55_pass.py)
- [backends/arm/_passes/decompose_round_pass.py](backends/arm/_passes/decompose_round_pass.py)
- [backends/arm/_passes/decompose_select.py](backends/arm/_passes/decompose_select.py)
- [backends/arm/_passes/decompose_sign_pass.py](backends/arm/_passes/decompose_sign_pass.py)
- [backends/arm/_passes/decompose_var_pass.py](backends/arm/_passes/decompose_var_pass.py)
- [backends/arm/_passes/decorate_fp32_to_int32_casting_pass.py](backends/arm/_passes/decorate_fp32_to_int32_casting_pass.py)
- [backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py](backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py)
- [backends/arm/_passes/fuse_batch_norm2d_pass.py](backends/arm/_passes/fuse_batch_norm2d_pass.py)
- [backends/arm/_passes/fuse_constant_ops_pass.py](backends/arm/_passes/fuse_constant_ops_pass.py)
- [backends/arm/_passes/insert_data_layout_casts_pass.py](backends/arm/_passes/insert_data_layout_casts_pass.py)
- [backends/arm/_passes/insert_dynamic_padding.py](backends/arm/_passes/insert_dynamic_padding.py)
- [backends/arm/_passes/insert_rescales_pass.py](backends/arm/_passes/insert_rescales_pass.py)
- [backends/arm/_passes/insert_table_ops.py](backends/arm/_passes/insert_table_ops.py)
- [backends/arm/_passes/match_arg_ranks_pass.py](backends/arm/_passes/match_arg_ranks_pass.py)
- [backends/arm/_passes/propagate_view_copy_permute_pass.py](backends/arm/_passes/propagate_view_copy_permute_pass.py)
- [backends/arm/_passes/replace_scalar_with_tensor_pass.py](backends/arm/_passes/replace_scalar_with_tensor_pass.py)
- [backends/arm/_passes/resolve_view_copy_inferred_dim_pass.py](backends/arm/_passes/resolve_view_copy_inferred_dim_pass.py)
- [backends/arm/_passes/rewrite_conv_pass.py](backends/arm/_passes/rewrite_conv_pass.py)
- [backends/arm/_passes/rewrite_high_rank_singleton_permute_pass.py](backends/arm/_passes/rewrite_high_rank_singleton_permute_pass.py)
- [backends/arm/_passes/scalars_to_attribute_pass.py](backends/arm/_passes/scalars_to_attribute_pass.py)
- [backends/arm/_passes/size_adjust_input_pass.py](backends/arm/_passes/size_adjust_input_pass.py)
- [backends/arm/_passes/symbolic_shape_utils.py](backends/arm/_passes/symbolic_shape_utils.py)
- [backends/arm/_passes/symbolic_value_range.py](backends/arm/_passes/symbolic_value_range.py)
- [backends/arm/_passes/unsqueeze_scalar_placeholders_pass.py](backends/arm/_passes/unsqueeze_scalar_placeholders_pass.py)
- [backends/arm/operator_support/__init__.py](backends/arm/operator_support/__init__.py)
- [backends/arm/operator_support/embedding_support.py](backends/arm/operator_support/embedding_support.py)
- [backends/arm/operator_support/ethos_u55_support.py](backends/arm/operator_support/ethos_u55_support.py)
- [backends/arm/operator_support/gather_support.py](backends/arm/operator_support/gather_support.py)
- [backends/arm/operator_support/index_select_support.py](backends/arm/operator_support/index_select_support.py)
- [backends/arm/operator_support/index_tensor_support.py](backends/arm/operator_support/index_tensor_support.py)
- [backends/arm/operator_support/minmax_support.py](backends/arm/operator_support/minmax_support.py)
- [backends/arm/operator_support/symint_arithmetic_support.py](backends/arm/operator_support/symint_arithmetic_support.py)
- [backends/arm/operator_support/tosa_profile_supported_op_lists.py](backends/arm/operator_support/tosa_profile_supported_op_lists.py)
- [backends/arm/operator_support/tosa_supported_operators.py](backends/arm/operator_support/tosa_supported_operators.py)
- [backends/arm/operator_support/unfold_copy_support.py](backends/arm/operator_support/unfold_copy_support.py)
- [backends/arm/operators/__init__.py](backends/arm/operators/__init__.py)
- [backends/arm/operators/op_tosa_conv2d.py](backends/arm/operators/op_tosa_conv2d.py)
- [backends/arm/operators/op_tosa_depthwise_conv2d.py](backends/arm/operators/op_tosa_depthwise_conv2d.py)
- [backends/arm/quantizer/quantization_annotator.py](backends/arm/quantizer/quantization_annotator.py)
- [backends/arm/test/misc/test_high_rank_permute_view_invariants.py](backends/arm/test/misc/test_high_rank_permute_view_invariants.py)
- [backends/arm/test/misc/test_mixed_type_lowering.py](backends/arm/test/misc/test_mixed_type_lowering.py)
- [backends/arm/test/misc/test_symbolic_materialization_helper.py](backends/arm/test/misc/test_symbolic_materialization_helper.py)
- [backends/arm/test/misc/test_transpose_counts.py](backends/arm/test/misc/test_transpose_counts.py)
- [backends/arm/test/misc/tosa_dialect/test_tosa_shape_support.py](backends/arm/test/misc/tosa_dialect/test_tosa_shape_support.py)
- [backends/arm/test/ops/test_batch_norm.py](backends/arm/test/ops/test_batch_norm.py)
- [backends/arm/test/ops/test_div_tensor_mode.py](backends/arm/test/ops/test_div_tensor_mode.py)
- [backends/arm/test/ops/test_embedding.py](backends/arm/test/ops/test_embedding.py)
- [backends/arm/test/ops/test_gather.py](backends/arm/test/ops/test_gather.py)
- [backends/arm/test/ops/test_gelu.py](backends/arm/test/ops/test_gelu.py)
- [backends/arm/test/ops/test_index_copy.py](backends/arm/test/ops/test_index_copy.py)
- [backends/arm/test/ops/test_index_put.py](backends/arm/test/ops/test_index_put.py)
- [backends/arm/test/ops/test_index_select.py](backends/arm/test/ops/test_index_select.py)
- [backends/arm/test/ops/test_index_tensor.py](backends/arm/test/ops/test_index_tensor.py)
- [backends/arm/test/ops/test_leaky_relu.py](backends/arm/test/ops/test_leaky_relu.py)
- [backends/arm/test/ops/test_multihead_attention.py](backends/arm/test/ops/test_multihead_attention.py)
- [backends/arm/test/ops/test_pixel_shuffling.py](backends/arm/test/ops/test_pixel_shuffling.py)
- [backends/arm/test/ops/test_round.py](backends/arm/test/ops/test_round.py)
- [backends/arm/test/ops/test_scalars.py](backends/arm/test/ops/test_scalars.py)
- [backends/arm/test/ops/test_slice_scatter.py](backends/arm/test/ops/test_slice_scatter.py)
- [backends/arm/test/ops/test_unfold_copy.py](backends/arm/test/ops/test_unfold_copy.py)
- [backends/arm/test/passes/test_cast_int64_pass.py](backends/arm/test/passes/test_cast_int64_pass.py)
- [backends/arm/test/passes/test_decompose_embedding_pass.py](backends/arm/test/passes/test_decompose_embedding_pass.py)
- [backends/arm/test/passes/test_decompose_groupnorm_pass.py](backends/arm/test/passes/test_decompose_groupnorm_pass.py)
- [backends/arm/test/passes/test_decompose_index_tensor_to_gather_pass.py](backends/arm/test/passes/test_decompose_index_tensor_to_gather_pass.py)
- [backends/arm/test/passes/test_decompose_linear_pass.py](backends/arm/test/passes/test_decompose_linear_pass.py)
- [backends/arm/test/passes/test_decompose_select_pass.py](backends/arm/test/passes/test_decompose_select_pass.py)
- [backends/arm/test/passes/test_decorate_fp32_to_int32_casting_pass.py](backends/arm/test/passes/test_decorate_fp32_to_int32_casting_pass.py)
- [backends/arm/test/passes/test_dim_maps.py](backends/arm/test/passes/test_dim_maps.py)
- [backends/arm/test/passes/test_fold_qdq_pass.py](backends/arm/test/passes/test_fold_qdq_pass.py)
- [backends/arm/test/passes/test_fuse_batchnorm_pass.py](backends/arm/test/passes/test_fuse_batchnorm_pass.py)
- [backends/arm/test/passes/test_fuse_constant_ops_pass.py](backends/arm/test/passes/test_fuse_constant_ops_pass.py)
- [backends/arm/test/passes/test_insert_data_layout_casts_pass.py](backends/arm/test/passes/test_insert_data_layout_casts_pass.py)
- [backends/arm/test/passes/test_insert_dynamic_padding_pass.py](backends/arm/test/passes/test_insert_dynamic_padding_pass.py)
- [backends/arm/test/passes/test_insert_rescale_i32_pass.py](backends/arm/test/passes/test_insert_rescale_i32_pass.py)
- [backends/arm/test/passes/test_insert_table_ops_pass.py](backends/arm/test/passes/test_insert_table_ops_pass.py)
- [backends/arm/test/passes/test_ioquantization_pass.py](backends/arm/test/passes/test_ioquantization_pass.py)
- [backends/arm/test/passes/test_permute_view_swap.py](backends/arm/test/passes/test_permute_view_swap.py)
- [backends/arm/test/passes/test_propagate_permutes_views_pass.py](backends/arm/test/passes/test_propagate_permutes_views_pass.py)
- [backends/arm/test/passes/test_rank_match_after_propagation.py](backends/arm/test/passes/test_rank_match_after_propagation.py)
- [backends/arm/test/passes/test_rescale_pass.py](backends/arm/test/passes/test_rescale_pass.py)
- [backends/arm/test/passes/test_resolve_view_copy_inferred_dim_pass.py](backends/arm/test/passes/test_resolve_view_copy_inferred_dim_pass.py)
- [backends/arm/test/passes/test_rewrite_conv_pass.py](backends/arm/test/passes/test_rewrite_conv_pass.py)
- [backends/arm/test/passes/test_size_adjust_input_pass.py](backends/arm/test/passes/test_size_adjust_input_pass.py)
- [backends/arm/test/passes/test_symbolic_value_range.py](backends/arm/test/passes/test_symbolic_value_range.py)
- [backends/arm/test/passes/test_unsqueeze_before_repeat_pass.py](backends/arm/test/passes/test_unsqueeze_before_repeat_pass.py)
- [backends/arm/test/passes/test_view_permute_swap.py](backends/arm/test/passes/test_view_permute_swap.py)
- [backends/arm/tosa/dialect/__init__.py](backends/arm/tosa/dialect/__init__.py)
- [backends/arm/tosa/dialect/ops/conv2d.py](backends/arm/tosa/dialect/ops/conv2d.py)
- [backends/arm/tosa/dialect/ops/conv3d.py](backends/arm/tosa/dialect/ops/conv3d.py)
- [backends/arm/tosa/dialect/ops/depthwise_conv2d.py](backends/arm/tosa/dialect/ops/depthwise_conv2d.py)
- [backends/transforms/dim_maps.py](backends/transforms/dim_maps.py)
- [backends/transforms/propagate_view_copy_permute_pass.py](backends/transforms/propagate_view_copy_permute_pass.py)
- [backends/transforms/replace_scalar_with_tensor.py](backends/transforms/replace_scalar_with_tensor.py)
- [backends/transforms/test/test_propagate_view_copy_permute_pass.py](backends/transforms/test/test_propagate_view_copy_permute_pass.py)

</details>



## Purpose and Scope

This wiki page details the Arm backend graph transformation pipeline within ExecuTorch (`backends/arm/`), focusing on the `ArmPassManager` orchestration, Quantization-Dequantization (QDQ) folding, rescale and table insertion, operator decompositions (such as `meandim`, `layernorm`, `linear`, and `conv` rewrites), permute and view propagation, and hardware-specific operator support checks for TOSA profiles and Ethos-U55/U85 NPUs.

---

## 1. Arm Pass Manager & Stage Orchestration

The Arm pass pipeline transforms an EXIR graph into a form fully compliant with TOSA specifications and target hardware constraints. This pipeline is managed by `ArmPassManager`, which sequences normalization, dtype casting, constant folding, decomposition, and layout optimization passes.

```mermaid
graph TD
    subgraph "ArmPassManager"
        A["ArmPassManager.run()"] --> B["FoldAndAnnotateQParamsPass"]
        B --> C["Decomposition Passes (Linear, LayerNorm, Conv)"]
        C --> D["PropagateViewCopyPermuteUpPass / DownPass"]
        D --> E["InsertTableOpsPass & InsertRescalePass"]
        E --> F["TOSA Dialect Conversion (ExirToTosaPass)"]
    end
```
*Sources: `backends/arm/_passes/arm_pass_manager.py:1-212`()*, `backends/arm/_passes/__init__.py:1-119`()

---

## 2. Quantization, QDQ Folding, and Rescale/Table Insertion

Quantization handling in the Arm backend relies heavily on folding Quantize (Q) and Dequantize (DQ) nodes into operator metadata, inserting necessary rescale nodes for fixed-point arithmetic, and mapping unsupported unary functions to lookup tables (LUTs).

### QDQ Folding
The pass `FoldAndAnnotateQParamsPass` traverses the graph, strips explicit `quantize_per_tensor`/`dequantize_per_tensor` nodes around targeted operators, and saves quantization parameters (`QuantArgs`) directly into the FX node's `.meta` dictionary under `"input_qparams"` and `"output_qparams"`.

```mermaid
sequenceGraph
    participant FX as "FX Graph"
    participant FQ as "FoldAndAnnotateQParamsPass"
    participant META as "Node Meta Store"
    
    FX->>FQ: Encounter Q -> Op -> DQ chain
    FQ->>META: Extract scale, zero_point, dtype
    FQ->>META: Store in node.meta["input_qparams"] / ["output_qparams"]
    FQ->>FX: Erase Q/DQ nodes, update Op to consume quantized inputs
```
*Sources: `backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py:98-124`()*, `backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py:126-174`()

### Table and Rescale Operations
Unary elementwise operations that lack direct hardware support (such as `erf`, `exp`, `log`, `sigmoid`, `tanh`, or custom special variants like `softplus` and `gelu`) are rewritten into TOSA table lookup operations via `TableOps`.

```mermaid
graph LR
    U["Unary Op (e.g., aten.sigmoid)"] --> T["TableOps Helper"]
    T --> I["InsertTableOpsPass"]
    I --> R["TOSA TABLE Operator"]
```
*Sources: `backends/arm/_passes/insert_table_ops.py:30-84`()*, `backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py:18-24`()

---

## 3. Operator Decomposition Passes

To bridge PyTorch/EXIR operators to the primitive instruction set of TOSA, multiple specialized decomposition passes break down complex high-level operators into primitive tensor manipulations.

* **`DecomposeMeanDimPass`**: Rewrites reduction `mean` operations into `sum` followed by division or scaling.
* **`DecomposeLayerNormPass`**: Breaks down `layer_norm` into mean, variance, normalization, scaling (`gamma`), and bias (`beta`) primitives.
* **`DecomposeLinear` (`DecomposeLinearPass`)**: Converts `linear` layers into matrix multiplication (`matmul`) and addition (`add`).
* **`RewriteConvPass`**: Transforms high-level convolution representations to align with TOSA convolution data formats, stride constraints, and padding configurations.

```mermaid
graph TD
    subgraph "Decomposition Passes"
    LD["DecomposeLinearPass"] --> MM["aten.mm + aten.add"]
    LN["DecomposeLayerNormPass"] --> RED["Reduce Mean & Var + Elementwise Ops"]
    MD["DecomposeMeanDimPass"] --> SM["aten.sum + Multiply (Scale)"]
    RC["RewriteConvPass"] --> TC["TOSA Conv2d / DepthwiseConv2d"]
    end
```
*Sources: `backends/arm/_passes/arm_pass_manager.py:78-90`()*, `backends/arm/_passes/arm_pass_manager.py:178-186`()

---

## 4. Permute and View Propagation

Memory layout and tensor dimension order adjustments are handled by view and permute propagation passes to minimize redundant data movement and transpose operations in hardware.

* **`PropagateViewCopyPermuteUpPass` / `PropagateViewCopyPermuteDownPass`**: Push view and permute operations past elementwise or layout-transparent operators to combine them with preceding or succeeding transposes.
* **`CanonicalizeViewCopyPermutePass`**: Cleans up redundant or no-op view/permute sequences.

```mermaid
graph LR
    V1["aten.view_copy"] --> P1["aten.permute_copy"]
    P1 --> Prop["PropagateViewCopyPermuteUpPass"]
    Prop --> Merged["Optimized Layout Transformation"]
```
*Sources: `backends/arm/_passes/arm_pass_manager.py:18-20`()*, `backends/arm/_passes/arm_pass_manager.py:161-163`()

---

## 5. Operator Support Checks and TOSA/Ethos-U Profile Constraints

Before partitioning a graph for TOSA delegation, operator support checks validate that every node complies with the target TOSA specification profile (e.g., INT vs. FP profiles) and hardware constraints such as those imposed by Arm Ethos-U55 and Ethos-U85 NPUs.

### Operator Support Validation Architecture
The class `SupportedTOSAOperatorCheck` serves as the base checker interface, registering handlers via `register_tosa_support_check`. Specialized checkers like `EthosU55DtypeSupport` enforce strict datatype rules (e.g., restricting convolutions and activations to `int8`/`int16` and biases to `int32`), while `EthosU55NotSupported` explicitly filters out unsupported operators.

```mermaid
graph TD
    subgraph "Support Verification"
    Node["fx.Node"] --> Check["SupportedTOSAOperatorCheck.is_node_supported"]
    Check --> Spec["Check TosaSpecification (FP/INT)"]
    Spec --> U55["EthosU55DtypeSupport"]
    U55 -->|Valid Dtype & Profile| Accept["Delegate to TOSA"]
    U55 -->|Unsupported Dtype/Op| Reject["WhyNoPartitionReporter.report_reject"]
    end
```
*Sources: `backends/arm/operator_support/tosa_supported_operators.py:90-137`()*, `backends/arm/operator_support/ethos_u55_support.py:59-168`()

### TOSA Profile Supported Lists
Supported operators are categorized by profile flags and feature sets, referencing explicit EXIR operator overload definitions:
* **`TOSA_PRO_INT_SupportList`**: Contains integer-profile operations natively supported or handled via pre-quantization decompositions and table lookups.
* **`TOSA_PRO_FP_SupportList`**: Includes floating-point operations available under floating-point TOSA profiles.

*Sources: `backends/arm/operator_support/tosa_profile_supported_op_lists.py:20-159`()*, `backends/arm/operator_support/tosa_supported_operators.py:68-75`()

---

