<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · extra page Layout and Precision Transformations · fetched 2026-11-19 -->

# Layout and Precision Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tvm/relax/transform/optimize_layout_transform.py](python/tvm/relax/transform/optimize_layout_transform.py)
- [python/tvm/relax/transform/remove_redundant_reshape.py](python/tvm/relax/transform/remove_redundant_reshape.py)
- [src/relax/analysis/layout_transformation.cc](src/relax/analysis/layout_transformation.cc)
- [src/relax/op/tensor/statistical.cc](src/relax/op/tensor/statistical.cc)
- [src/relax/transform/alter_op_impl.cc](src/relax/transform/alter_op_impl.cc)
- [src/relax/transform/convert_layout.cc](src/relax/transform/convert_layout.cc)
- [src/relax/transform/infer_amp_utils.cc](src/relax/transform/infer_amp_utils.cc)
- [src/relax/transform/infer_layout_utils.cc](src/relax/transform/infer_layout_utils.cc)
- [src/relax/transform/to_mixed_precision.cc](src/relax/transform/to_mixed_precision.cc)
- [tests/python/relax/test_analysis_suggest_layout_transforms.py](tests/python/relax/test_analysis_suggest_layout_transforms.py)
- [tests/python/relax/test_optimize_layout_transform.py](tests/python/relax/test_optimize_layout_transform.py)
- [tests/python/relax/test_remove_redundant_reshape.py](tests/python/relax/test_remove_redundant_reshape.py)
- [tests/python/relax/test_transform_alter_op_impl.py](tests/python/relax/test_transform_alter_op_impl.py)
- [tests/python/relax/test_transform_convert_layout.py](tests/python/relax/test_transform_convert_layout.py)
- [tests/python/relax/test_transform_to_mixed_precision.py](tests/python/relax/test_transform_to_mixed_precision.py)

</details>



This page documents the compilation passes and analysis tools in Apache TVM's Relax IR responsible for layout transformations, operator implementation alterations, automatic mixed precision casting, layout analysis, and redundant reshape elimination. These passes optimize tensor memory layouts and arithmetic precisions to target hardware-specific accelerators (such as TensorCores) efficiently.

---

## 1. Automatic Layout Conversion (`ConvertLayout`)

The `ConvertLayout` pass automatically rewrites tensor layouts in a Relax IRModule (e.g., transitioning convolutional layers from NCHW to NHWC format). It operates via a single forward pass implemented by `LayoutConvertMutator` [src/relax/transform/convert_layout.cc:81-85] that queries registered layout inference functions (`FRelaxInferLayout`) for each operator.

```mermaid
graph TD
    A["Input IRModule"] --> B["LayoutConvertMutator"]
    B --> C["InferLayout Function"]
    C --> D["LayoutConvertAttrs / IndexMap"]
    D --> E["RewriteExpr & Insert permute_dims"]
    E --> F["Converted IRModule"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Code-Entity Mapping for `ConvertLayout` Dataflow.*
Sources: `src/relax/transform/convert_layout.cc`

The rewriter computes index mappings using `tirx::SBijectiveLayout` [src/relax/transform/convert_layout.cc:98] and inserts `relax.permute_dims` or `relax.layout_transform` nodes when layout transitions occur between operators.

Sources: `src/relax/transform/convert_layout.cc`, `tests/python/relax/test_transform_convert_layout.py`

---

## 2. Operator Implementation Alteration (`AlterOpImpl`)

The `AlterOpImpl` pass replaces standard `call_tir` invocations with backend-optimized implementations based on operator attributes (specifically `kOperatorName`) [src/relax/transform/alter_op_impl.cc:21-25]. Managed by `AlterOpImplMutator` [src/relax/transform/alter_op_impl.cc:83-91], this pass maps high-level operators to specialized TensorIR functions and adjusts input/output tensor layouts.

```mermaid
graph TD
    A["AlterOpImplMutator"] --> B["VisitExpr_ CallObj"]
    B --> C["Lookup kOperatorName attribute"]
    C --> D{"Match op_impl_map?"}
    D -- Yes --> E["Get replacement tirx::Function"]
    D -- No --> F["Return original call"]
    E --> G["UpdateInputs with tensor_transforms"]
    G --> H["Construct updated Call with GlobalVar"]
    H --> I["TransformOutputs back to original layout"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Code-Entity Mapping for `AlterOpImplMutator` Execution Path.*
Sources: `src/relax/transform/alter_op_impl.cc`

Before replacement, the pass checks whether shape transformations are bijective using `IsTransformBijective` [src/relax/transform/alter_op_impl.cc:68-76].

Sources: `src/relax/transform/alter_op_impl.cc`, `tests/python/relax/test_transform_alter_op_impl.py`

---

## 3. Layout Transformation Analysis and Optimization

Layout transformation analysis (`src/relax/analysis/layout_transformation.cc`) inspects `tirx::Function` blocks to suggest consistent layout transformations across tensor definitions and usages.

### Spatial Layout Analysis
The analyzer extracts spatial access patterns using `IndexAnalyzer` [src/relax/analysis/layout_transformation.cc:64-97] and `GetSpatialLayout` [src/relax/analysis/layout_transformation.cc:115-133], mapping iterators from block iteration domains to tensor dimensions.

### Redundant Transform Cleanup (`OptimizeLayoutTransform`)
Chained layout transformations introduced by optimization passes are cleaned up by `OptimizeLayoutTransform` [python/tvm/relax/transform/optimize_layout_transform.py:30-48], which pattern-matches redundant `layout_transform` pairs and eliminates them when input and output shapes match [python/tvm/relax/transform/optimize_layout_transform.py:81-84].

Sources: `src/relax/analysis/layout_transformation.cc`, `python/tvm/relax/transform/optimize_layout_transform.py`, `tests/python/relax/test_optimize_layout_transform.py`

---

## 4. Automatic Mixed Precision (`ToMixedPrecision`)

The `ToMixedPrecision` pass automatically casts single-precision (`float32`) floating-point operations to lower-precision formats (`float16` or `bfloat16`) to exploit hardware acceleration features like TensorCores [src/relax/transform/to_mixed_precision.cc:53-70].

### Mixed Precision Policies
Operators are categorized under three policies defined in `GetMixedPrecisionInfo` [src/relax/transform/to_mixed_precision.cc:43-51]:
1. `kAlways`: Always cast arguments to lower precision (e.g., GEMM, convolutions) [src/relax/transform/to_mixed_precision.cc:67-70].
2. `kFollow`: Follow the argument precision type.
3. `kNever`: Retain high precision (`float32`) to prevent numerical instability (e.g., softmax) [src/relax/transform/to_mixed_precision.cc:73-76].

### DType Decision Collector
`DTypeDecisionCollector` uses a backward analysis pass operating over a semi-lattice (Unknown, Float16, Float32) to determine which variables can safely reside in `float16` storage without triggering unnecessary conversions [src/relax/transform/to_mixed_precision.cc:81-92].

Sources: `src/relax/transform/to_mixed_precision.cc`, `tests/python/relax/test_transform_to_mixed_precision.py`

---

## 5. Redundant Reshape Removal (`RemoveRedundantReshape`)

The `RemoveRedundantReshape` pass eliminates consecutive or no-op `relax.reshape` operations within Relax dataflow blocks [python/tvm/relax/transform/remove_redundant_reshape.py:53-65].

```mermaid
graph TD
    A["RemoveRedundantReshape"] --> B["Pattern Match: repeated_reshape / no_op_reshape"]
    B --> C["Check _can_reparent for zero/dynamic dims"]
    C --> D{"Safe to collapse?"}
    D -- Yes --> E["Rewrite call with combined target shape"]
    D -- No --> F["Keep original expression"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 3: Redundant Reshape Elimination Flow.*
Sources: `python/tvm/relax/transform/remove_redundant_reshape.py`

To handle symbolic dimensions and literal zeros (which mean "copy the corresponding input dimension"), `_can_reparent` dynamically re-resolves target shapes against input tensors before safely merging reshape operators [python/tvm/relax/transform/remove_redundant_reshape.py:31-49].

Sources: `python/tvm/relax/transform/remove_redundant_reshape.py`, `tests/python/relax/test_remove_redundant_reshape.py`

---

