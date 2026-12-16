<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 5 MLIR Compiler Infrastructure · fetched 2026-11-17 -->

# MLIR Compiler Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow/compiler/jit/flags.cc](tensorflow/compiler/jit/flags.cc)
- [tensorflow/compiler/jit/flags.h](tensorflow/compiler/jit/flags.h)
- [tensorflow/compiler/mlir/tensorflow/BUILD](tensorflow/compiler/mlir/tensorflow/BUILD)
- [tensorflow/compiler/mlir/tensorflow/tests/cannonicalize_ops_outside_compilation.mlir](tensorflow/compiler/mlir/tensorflow/tests/cannonicalize_ops_outside_compilation.mlir)
- [tensorflow/compiler/mlir/tensorflow/tests/device_copy.mlir](tensorflow/compiler/mlir/tensorflow/tests/device_copy.mlir)
- [tensorflow/compiler/mlir/tensorflow/tests/end-to-end-tpu-reshard-variables.mlir](tensorflow/compiler/mlir/tensorflow/tests/end-to-end-tpu-reshard-variables.mlir)
- [tensorflow/compiler/mlir/tensorflow/tests/ici_weight_distribution_non_spmd_clustering_end_to_end.mlir](tensorflow/compiler/mlir/tensorflow/tests/ici_weight_distribution_non_spmd_clustering_end_to_end.mlir)
- [tensorflow/compiler/mlir/tensorflow/tests/ici_weight_distribution_non_spmd_mlir_end_to_end.mlir](tensorflow/compiler/mlir/tensorflow/tests/ici_weight_distribution_non_spmd_mlir_end_to_end.mlir)
- [tensorflow/compiler/mlir/tensorflow/tests/ici_weight_distribution_spmd_clustering_end_to_end.mlir](tensorflow/compiler/mlir/tensorflow/tests/ici_weight_distribution_spmd_clustering_end_to_end.mlir)
- [tensorflow/compiler/mlir/tensorflow/tests/ici_weight_distribution_spmd_mlir_end_to_end.mlir](tensorflow/compiler/mlir/tensorflow/tests/ici_weight_distribution_spmd_mlir_end_to_end.mlir)
- [tensorflow/compiler/mlir/tensorflow/tests/mlprogram.mlir](tensorflow/compiler/mlir/tensorflow/tests/mlprogram.mlir)
- [tensorflow/compiler/mlir/tensorflow/tests/tpu-multiple-while-body-func.mlir](tensorflow/compiler/mlir/tensorflow/tests/tpu-multiple-while-body-func.mlir)
- [tensorflow/compiler/mlir/tensorflow/tests/tpu_bridge_v1/end_to_end.mlir](tensorflow/compiler/mlir/tensorflow/tests/tpu_bridge_v1/end_to_end.mlir)
- [tensorflow/compiler/mlir/tensorflow/tests/tpu_tail_with_tobool_op.mlir](tensorflow/compiler/mlir/tensorflow/tests/tpu_tail_with_tobool_op.mlir)
- [tensorflow/compiler/mlir/tensorflow/tests/xla_broadcast.mlir](tensorflow/compiler/mlir/tensorflow/tests/xla_broadcast.mlir)
- [tensorflow/compiler/mlir/tensorflow/tests/xla_rewrite.mlir](tensorflow/compiler/mlir/tensorflow/tests/xla_rewrite.mlir)
- [tensorflow/compiler/mlir/tensorflow/transforms/BUILD](tensorflow/compiler/mlir/tensorflow/transforms/BUILD)
- [tensorflow/compiler/mlir/tensorflow/transforms/bridge.cc](tensorflow/compiler/mlir/tensorflow/transforms/bridge.cc)
- [tensorflow/compiler/mlir/tensorflow/transforms/host_runtime/BUILD](tensorflow/compiler/mlir/tensorflow/transforms/host_runtime/BUILD)
- [tensorflow/compiler/mlir/tensorflow/transforms/host_runtime/lower_cluster_to_runtime_ops.cc](tensorflow/compiler/mlir/tensorflow/transforms/host_runtime/lower_cluster_to_runtime_ops.cc)
- [tensorflow/compiler/mlir/tensorflow/transforms/host_runtime/lower_cluster_to_runtime_ops.h](tensorflow/compiler/mlir/tensorflow/transforms/host_runtime/lower_cluster_to_runtime_ops.h)
- [tensorflow/compiler/mlir/tensorflow/transforms/host_runtime/lower_cluster_to_runtime_ops_test.cc](tensorflow/compiler/mlir/tensorflow/transforms/host_runtime/lower_cluster_to_runtime_ops_test.cc)
- [tensorflow/compiler/mlir/tensorflow/transforms/host_runtime/tpu_merge_variables_with_execute.cc](tensorflow/compiler/mlir/tensorflow/transforms/host_runtime/tpu_merge_variables_with_execute.cc)
- [tensorflow/compiler/mlir/tensorflow/transforms/host_runtime/tpu_metadata_utils.cc](tensorflow/compiler/mlir/tensorflow/transforms/host_runtime/tpu_metadata_utils.cc)
- [tensorflow/compiler/mlir/tensorflow/transforms/mlprogram.cc](tensorflow/compiler/mlir/tensorflow/transforms/mlprogram.cc)
- [tensorflow/compiler/mlir/tensorflow/transforms/passes.h](tensorflow/compiler/mlir/tensorflow/transforms/passes.h)
- [tensorflow/compiler/mlir/tensorflow/transforms/tensor_device_copy_conversion.cc](tensorflow/compiler/mlir/tensorflow/transforms/tensor_device_copy_conversion.cc)
- [tensorflow/compiler/mlir/tensorflow/transforms/tf_device_passes.td](tensorflow/compiler/mlir/tensorflow/transforms/tf_device_passes.td)
- [tensorflow/compiler/mlir/tensorflow/transforms/tf_passes.td](tensorflow/compiler/mlir/tensorflow/transforms/tf_passes.td)
- [tensorflow/compiler/mlir/tensorflow/transforms/xla_inline_device_ops.cc](tensorflow/compiler/mlir/tensorflow/transforms/xla_inline_device_ops.cc)
- [tensorflow/compiler/mlir/tensorflow/transforms/xla_rewrite.cc](tensorflow/compiler/mlir/tensorflow/transforms/xla_rewrite.cc)
- [tensorflow/compiler/mlir/tf2xla/internal/clustering_bridge_passes.cc](tensorflow/compiler/mlir/tf2xla/internal/clustering_bridge_passes.cc)
- [tensorflow/compiler/mlir/tf2xla/internal/clustering_bridge_passes.h](tensorflow/compiler/mlir/tf2xla/internal/clustering_bridge_passes.h)
- [tensorflow/compiler/mlir/tf2xla/internal/clustering_bridge_passes_test.cc](tensorflow/compiler/mlir/tf2xla/internal/clustering_bridge_passes_test.cc)
- [tensorflow/compiler/mlir/tf2xla/internal/passes/BUILD](tensorflow/compiler/mlir/tf2xla/internal/passes/BUILD)
- [tensorflow/compiler/mlir/tf2xla/internal/passes/clustering_passes.h](tensorflow/compiler/mlir/tf2xla/internal/passes/clustering_passes.h)
- [tensorflow/compiler/mlir/tf2xla/internal/passes/clustering_passes.td](tensorflow/compiler/mlir/tf2xla/internal/passes/clustering_passes.td)
- [tensorflow/compiler/mlir/tf2xla/internal/passes/verify_clustering_pass.cc](tensorflow/compiler/mlir/tf2xla/internal/passes/verify_clustering_pass.cc)
- [tensorflow/compiler/mlir/tf2xla/internal/passes/verify_clustering_pass_test.mlir](tensorflow/compiler/mlir/tf2xla/internal/passes/verify_clustering_pass_test.mlir)
- [tensorflow/compiler/mlir/tf2xla/internal/passes/xla_broadcast.cc](tensorflow/compiler/mlir/tf2xla/internal/passes/xla_broadcast.cc)
- [tensorflow/compiler/mlir/tf2xla/internal/utils/dialect_detection_utils.cc](tensorflow/compiler/mlir/tf2xla/internal/utils/dialect_detection_utils.cc)
- [tensorflow/compiler/mlir/tf2xla/internal/utils/dialect_detection_utils.h](tensorflow/compiler/mlir/tf2xla/internal/utils/dialect_detection_utils.h)
- [tensorflow/compiler/mlir/tf2xla/internal/utils/dialect_detection_utils_test.cc](tensorflow/compiler/mlir/tf2xla/internal/utils/dialect_detection_utils_test.cc)
- [tensorflow/core/api_def/base_api/api_def_TPUDummyInput.pbtxt](tensorflow/core/api_def/base_api/api_def_TPUDummyInput.pbtxt)
- [tensorflow/core/common_runtime/simplify_ici_dummy_variables_pass.cc](tensorflow/core/common_runtime/simplify_ici_dummy_variables_pass.cc)
- [tensorflow/core/common_runtime/simplify_ici_dummy_variables_pass.h](tensorflow/core/common_runtime/simplify_ici_dummy_variables_pass.h)
- [tensorflow/core/common_runtime/simplify_ici_dummy_variables_pass_test.cc](tensorflow/core/common_runtime/simplify_ici_dummy_variables_pass_test.cc)
- [tensorflow/core/common_runtime/testdata/simplify_ici_dummy_variables_pass_before.pbtxt](tensorflow/core/common_runtime/testdata/simplify_ici_dummy_variables_pass_before.pbtxt)
- [tensorflow/core/common_runtime/testdata/simplify_ici_dummy_variables_pass_updatevars_before.pbtxt](tensorflow/core/common_runtime/testdata/simplify_ici_dummy_variables_pass_updatevars_before.pbtxt)
- [tensorflow/tools/api/golden/v1/tensorflow.distribute.-run-options.pbtxt](tensorflow/tools/api/golden/v1/tensorflow.distribute.-run-options.pbtxt)
- [tensorflow/tools/api/golden/v1/tensorflow.tpu.-x-l-a-options.pbtxt](tensorflow/tools/api/golden/v1/tensorflow.tpu.-x-l-a-options.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.distribute.-run-options.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.distribute.-run-options.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.tpu.-x-l-a-options.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.tpu.-x-l-a-options.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.tpu.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.tpu.pbtxt)
- [third_party/tf_runtime/f16_attr.patch](third_party/tf_runtime/f16_attr.patch)
- [third_party/tf_runtime/pointer_union.patch](third_party/tf_runtime/pointer_union.patch)
- [third_party/tf_runtime/strict_properties.patch](third_party/tf_runtime/strict_properties.patch)
- [third_party/tf_runtime/workspace.bzl](third_party/tf_runtime/workspace.bzl)
- [third_party/xla/third_party/llvm/generated.patch](third_party/xla/third_party/llvm/generated.patch)
- [third_party/xla/third_party/llvm/repo_metadata.patch](third_party/xla/third_party/llvm/repo_metadata.patch)
- [third_party/xla/third_party/llvm/workspace.bzl](third_party/xla/third_party/llvm/workspace.bzl)
- [third_party/xla/third_party/shardy/temporary.patch](third_party/xla/third_party/shardy/temporary.patch)
- [third_party/xla/third_party/shardy/workspace.bzl](third_party/xla/third_party/shardy/workspace.bzl)
- [third_party/xla/third_party/stablehlo/temporary.patch](third_party/xla/third_party/stablehlo/temporary.patch)
- [third_party/xla/third_party/stablehlo/workspace.bzl](third_party/xla/third_party/stablehlo/workspace.bzl)
- [third_party/xla/third_party/triton/common/series.bzl](third_party/xla/third_party/triton/common/series.bzl)
- [third_party/xla/xla/hlo/builder/lib/math.cc](third_party/xla/xla/hlo/builder/lib/math.cc)
- [third_party/xla/xla/hlo/builder/lib/math.h](third_party/xla/xla/hlo/builder/lib/math.h)
- [third_party/xla/xla/hlo/translate/mhlo_to_hlo/tests/BUILD](third_party/xla/xla/hlo/translate/mhlo_to_hlo/tests/BUILD)
- [third_party/xla/xla/mlir_hlo/mhlo/IR/hlo_ops.cc](third_party/xla/xla/mlir_hlo/mhlo/IR/hlo_ops.cc)
- [third_party/xla/xla/mlir_hlo/mhlo/IR/hlo_ops.td](third_party/xla/xla/mlir_hlo/mhlo/IR/hlo_ops.td)
- [third_party/xla/xla/mlir_hlo/mhlo/transforms/chlo_legalize_to_hlo/chlo_legalize_to_hlo_pass.cc](third_party/xla/xla/mlir_hlo/mhlo/transforms/chlo_legalize_to_hlo/chlo_legalize_to_hlo_pass.cc)
- [third_party/xla/xla/mlir_hlo/mhlo/transforms/hlo_legalize_to_stablehlo/hlo_legalize_to_stablehlo.cc](third_party/xla/xla/mlir_hlo/mhlo/transforms/hlo_legalize_to_stablehlo/hlo_legalize_to_stablehlo.cc)
- [third_party/xla/xla/mlir_hlo/mhlo/transforms/stablehlo_legalize_to_hlo/stablehlo_legalize_to_hlo.cc](third_party/xla/xla/mlir_hlo/mhlo/transforms/stablehlo_legalize_to_hlo/stablehlo_legalize_to_hlo.cc)
- [third_party/xla/xla/mlir_hlo/stablehlo_ext/transforms/chlo_preserve_high_level_ops.cpp](third_party/xla/xla/mlir_hlo/stablehlo_ext/transforms/chlo_preserve_high_level_ops.cpp)
- [third_party/xla/xla/mlir_hlo/stablehlo_ext/transforms/chlo_recompose_ops.cpp](third_party/xla/xla/mlir_hlo/stablehlo_ext/transforms/chlo_recompose_ops.cpp)
- [third_party/xla/xla/mlir_hlo/tests/Dialect/chlo/chlo_legalize_to_mhlo.mlir](third_party/xla/xla/mlir_hlo/tests/Dialect/chlo/chlo_legalize_to_mhlo.mlir)
- [third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/canonicalize/canonicalize.mlir](third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/canonicalize/canonicalize.mlir)
- [third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/canonicalize/chlo_canonicalize.mlir](third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/canonicalize/chlo_canonicalize.mlir)
- [third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/canonicalize/convert.mlir](third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/canonicalize/convert.mlir)
- [third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/canonicalize/fold.mlir](third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/canonicalize/fold.mlir)
- [third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/hlo-legalize-to-stablehlo-experimental.mlir](third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/hlo-legalize-to-stablehlo-experimental.mlir)
- [third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/hlo-legalize-to-stablehlo.mlir](third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/hlo-legalize-to-stablehlo.mlir)
- [third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/ops.mlir](third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/ops.mlir)
- [third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/stablehlo-legalize-to-hlo.mlir](third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/stablehlo-legalize-to-hlo.mlir)
- [third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/verifier_while_op.mlir](third_party/xla/xla/mlir_hlo/tests/Dialect/mhlo/verifier_while_op.mlir)
- [third_party/xla/xla/mlir_hlo/tests/stablehlo_ext/chlo_preserve_high_level_ops.mlir](third_party/xla/xla/mlir_hlo/tests/stablehlo_ext/chlo_preserve_high_level_ops.mlir)
- [third_party/xla/xla/mlir_hlo/tests/stablehlo_ext/chlo_recompose_ops.mlir](third_party/xla/xla/mlir_hlo/tests/stablehlo_ext/chlo_recompose_ops.mlir)
- [third_party/xla/xla/mlir_hlo/utils/codegen_utils.cc](third_party/xla/xla/mlir_hlo/utils/codegen_utils.cc)
- [third_party/xla/xla/mlir_hlo/utils/convert_op_folder.cc](third_party/xla/xla/mlir_hlo/utils/convert_op_folder.cc)
- [third_party/xla/xla/tests/exhaustive/exhaustive_unary_test_ops.inc](third_party/xla/xla/tests/exhaustive/exhaustive_unary_test_ops.inc)

</details>



## Purpose and Scope

This page documents TensorFlow's MLIR-based compilation stack, which transforms TensorFlow operations through multiple intermediate representation (IR) dialects before lowering to executable code. The infrastructure includes the TensorFlow dialect (TF), MHLO (Machine Learning HLO), and StableHLO dialects, along with optimization passes and integration with external compilers.

For XLA-specific GPU compilation, see page 6 (XLA Compiler and Runtime). For TensorFlow Lite mobile compilation, see page 7 (TensorFlow Lite). For the overall system architecture, see page 1 (Overview).

This page covers:
- TensorFlow MLIR dialect (`tf`) - operation definitions, types, and semantics.
- MHLO and StableHLO dialects - high-level ML operation representations.
- Optimization passes - canonicalization, constant folding, and layout transformations.
- External compiler integration - LLVM, Triton, and StableHLO.
- Dialect conversion and lowering strategies.

Sources: [tensorflow/compiler/mlir/tensorflow/ir/tf_op_base.td:1-50](), [tensorflow/compiler/mlir/tensorflow/transforms/bridge.cc:32-57]()

## MLIR Infrastructure Overview

TensorFlow uses MLIR (Multi-Level Intermediate Representation) as the foundation for its compiler infrastructure. The system provides multiple dialect layers with increasing levels of abstraction, enabling modular transformations and optimizations.

### MLIR Dialect Hierarchy

TensorFlow uses a multi-level IR strategy where operations are progressively lowered through multiple dialects:

```mermaid
graph TB
    subgraph "Python and Graph Layer"
        TFPython["Python API / tf.function"]
        TFGraph["GraphDef protobuf"]
    end
    
    subgraph "TensorFlow MLIR Dialect [tensorflow/compiler/mlir/tensorflow/ir/]"
        TFDialect["tf_ops.td & tf_generated_ops.td"]
        TFExecutor["tf_executor_ops.td"]
    end
    
    subgraph "High-Level ML Dialects [third_party/xla/xla/mlir_hlo/]"
        MHLO["hlo_ops.td"]
        StableHLO["stablehlo/dialect/StablehloOps.td"]
    end
    
    subgraph "Optimization Passes & Bridges"
        Bridge["tensorflow/compiler/mlir/tensorflow/transforms/bridge.cc<br/>RunBridgeWithStandardPipeline"]
        Passes["tensorflow/compiler/mlir/tensorflow/transforms/passes.h<br/>CreateTFShapeInferencePass"]
    end
    
    TFPython --> TFGraph
    TFGraph --> TFDialect
    TFDialect --> TFExecutor
    TFExecutor --> MHLO
    TFExecutor --> StableHLO
    Bridge --> Passes
```

Sources: [tensorflow/compiler/mlir/tensorflow/ir/tf_op_base.td:1-50](), [tensorflow/compiler/mlir/tensorflow/transforms/bridge.cc:32-57](), [tensorflow/compiler/mlir/tensorflow/transforms/passes.h:104-106]()

### Key Dialect Roles

| Dialect | Location | Purpose | Key Files |
|---------|----------|---------|-----------|
| **TF** | `tensorflow/compiler/mlir/tensorflow/ir/` | TensorFlow operations and types | `tf_ops.td`, `tf_generated_ops.td` |
| **TF Executor** | `tensorflow/compiler/mlir/tensorflow/ir/` | Graph-based execution model | `tf_executor_ops.td` |
| **MHLO** | `xla/mlir_hlo/mhlo/IR/` | High-level ML operations for XLA | `hlo_ops.td`, `hlo_ops.cc` |
| **StableHLO** | `third_party/stablehlo/` | Version-stable ML operations | `StablehloOps.td` |
| **TFR** | `tensorflow/compiler/mlir/tfr/ir/` | Operation decomposition | `tfr_ops.td` |

Sources: [tensorflow/compiler/mlir/tensorflow/ir/tf_op_base.td:34-51](), [tensorflow/compiler/mlir/tensorflow/BUILD:37-42]()

## TensorFlow MLIR Dialect

The TensorFlow dialect (`tf`) is the primary representation of TensorFlow operations in MLIR. It defines operations that correspond to TensorFlow's operation registry.

### TF Dialect Structure

The TF dialect is defined across multiple files to optimize build performance and organization:

```mermaid
graph TB
    subgraph "Operation Definition Files [TableGen]"
        Base["tensorflow/compiler/mlir/tensorflow/ir/tf_op_base.td"]
        GenOps["tensorflow/compiler/mlir/tensorflow/ir/tf_generated_ops.td"]
        ManOps["tensorflow/compiler/mlir/tensorflow/ir/tf_ops.td"]
    end
    
    subgraph "Implementation Files [C++]"
        OpsAM["tensorflow/compiler/mlir/tensorflow/ir/tf_ops_a_m.cc"]
        OpsNZ["tensorflow/compiler/mlir/tensorflow/ir/tf_ops_n_z.cc"]
    end
    
    subgraph "Pass Execution Infrastructure"
        PassHeader["tensorflow/compiler/mlir/tensorflow/transforms/passes.h"]
        PassTD["tensorflow/compiler/mlir/tensorflow/transforms/tf_passes.td"]
    end
    
    Base --> GenOps
    Base --> ManOps
    GenOps --> OpsAM
    GenOps --> OpsNZ
    ManOps --> OpsAM
    ManOps --> OpsNZ
    PassHeader --> PassTD
```

Sources: [tensorflow/compiler/mlir/tensorflow/BUILD:37-61](), [tensorflow/compiler/mlir/tensorflow/transforms/passes.h:1-150](), [tensorflow/compiler/mlir/tensorflow/transforms/tf_passes.td:1-30]()

### TF Operation Categories

- **Arithmetic Operations**: Defined primarily in `tf_generated_ops.td`, including `TF_AbsOp`, `TF_AddOp`, `TF_AddV2Op`, and `TF_AddNOp` [tensorflow/compiler/mlir/tensorflow/ir/tf_generated_ops.td:43-176]().
- **Control Flow**: Manually defined operations such as `TF_CaseOp` and `TF_CaseRegionOp` [tensorflow/compiler/mlir/tensorflow/ir/tf_ops.td:65-188]().
- **Identity and Utility**: Operations like `TF_IdentityOp` handled via helper utilities such as `LookThroughIdentity` [tensorflow/compiler/mlir/tensorflow/ir/tf_ops_n_z.cc:101-107]().

Sources: [tensorflow/compiler/mlir/tensorflow/ir/tf_generated_ops.td:43-176](), [tensorflow/compiler/mlir/tensorflow/ir/tf_ops.td:65-188](), [tensorflow/compiler/mlir/tensorflow/ir/tf_ops_n_z.cc:101-107]()

## Child Pages & Detailed Sub-Topics

- [MHLO and StableHLO Dialects](#5.1) — Document the MHLO (MLIR HLO) and StableHLO dialect operations, their relationship, legalization passes between them, and the role of bounded dynamic shapes.
- [Type Inference and Broadcasting](#5.2) — Explain StableHLO's type inference system, bounded dynamic tensor types, NumPy-style broadcasting with `getNumpyBroadcastShape`, `ShapedTypeComponents`, and XLA shape inference/shape_util.
- [TF Dialect and Graph Import/Export](#5.3) — Document the TF MLIR dialect (`tf_generated_ops.td`, `tf_ops.td`), side-effect and resource alias analysis, GraphDef-to-MLIR import (`import_model.cc`), MLIR-to-graph export, and the `kernel_gen` MLIR kernel generation tooling.
- [Triton GPU Code Generation](#5.4) — Document Triton integration for GPU kernel generation, the three-stage compilation pipeline (`TTIR`→`TTGIR`→`LLIR`), fusion emitters, and platform-specific backends for CUDA and ROCm.
- [TF-to-XLA Bridge and JIT Compilation](#5.5) — Document the TF2XLA bridge including the MLIR bridge pass, mark-for-compilation pass, `XlaLaunchOp`, `XlaCallModule`, shape inference, and the JIT compilation pipeline from TF graphs to XLA computations.
- [Quantization Infrastructure](#5.6) — Document TensorFlow's quantization pipelines including TF quantization passes, StableHLO quantization, composite function lifting, quantize/dequantize patterns, and integration with TFLite and XLA backends.

Sources: [tensorflow/compiler/mlir/tensorflow/transforms/bridge.cc:32-57](), [tensorflow/compiler/mlir/tensorflow/transforms/passes.h:1-150]()

---

