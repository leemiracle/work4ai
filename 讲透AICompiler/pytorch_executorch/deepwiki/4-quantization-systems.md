<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/executorch · page 4 Quantization Systems · fetched 2026-11-17 -->

# Quantization Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/arm/_passes/normalize_while_initial_args_pass.py](backends/arm/_passes/normalize_while_initial_args_pass.py)
- [backends/arm/common/annotation_meta.py](backends/arm/common/annotation_meta.py)
- [backends/arm/quantizer/arm_quantizer.py](backends/arm/quantizer/arm_quantizer.py)
- [backends/arm/quantizer/arm_quantizer_utils.py](backends/arm/quantizer/arm_quantizer_utils.py)
- [backends/arm/quantizer/quantization_config.py](backends/arm/quantizer/quantization_config.py)
- [backends/arm/quantizer/quantizer_support.py](backends/arm/quantizer/quantizer_support.py)
- [backends/arm/test/misc/test_int64.py](backends/arm/test/misc/test_int64.py)
- [backends/arm/test/misc/test_quant_custom_meta.py](backends/arm/test/misc/test_quant_custom_meta.py)
- [backends/arm/test/misc/test_rescale_range.py](backends/arm/test/misc/test_rescale_range.py)
- [backends/arm/test/misc/test_shared_qspecs.py](backends/arm/test/misc/test_shared_qspecs.py)
- [backends/arm/test/models/test_nn_functional.py](backends/arm/test/models/test_nn_functional.py)
- [backends/arm/test/models/test_torch_functions.py](backends/arm/test/models/test_torch_functions.py)
- [backends/arm/test/ops/test_alias_copy.py](backends/arm/test/ops/test_alias_copy.py)
- [backends/arm/test/ops/test_arange.py](backends/arm/test/ops/test_arange.py)
- [backends/arm/test/ops/test_as_strided_copy.py](backends/arm/test/ops/test_as_strided_copy.py)
- [backends/arm/test/ops/test_eye.py](backends/arm/test/ops/test_eye.py)
- [backends/arm/test/ops/test_log1p.py](backends/arm/test/ops/test_log1p.py)
- [backends/arm/test/ops/test_ones.py](backends/arm/test/ops/test_ones.py)
- [backends/arm/test/ops/test_while.py](backends/arm/test/ops/test_while.py)
- [backends/arm/test/ops/test_zeros.py](backends/arm/test/ops/test_zeros.py)
- [backends/arm/test/passes/test_canonicalize_view_copy_permute_pass.py](backends/arm/test/passes/test_canonicalize_view_copy_permute_pass.py)
- [backends/arm/test/passes/test_fuse_view_copy.py](backends/arm/test/passes/test_fuse_view_copy.py)
- [backends/arm/test/quantizer/test_uint8_io_quantization.py](backends/arm/test/quantizer/test_uint8_io_quantization.py)
- [backends/cadence/aot/BUCK](backends/cadence/aot/BUCK)
- [backends/cadence/aot/compiler.py](backends/cadence/aot/compiler.py)
- [backends/cadence/aot/compiler_utils.py](backends/cadence/aot/compiler_utils.py)
- [backends/cadence/aot/decompose_ops.py](backends/cadence/aot/decompose_ops.py)
- [backends/cadence/aot/export_example.py](backends/cadence/aot/export_example.py)
- [backends/cadence/aot/functions.yaml](backends/cadence/aot/functions.yaml)
- [backends/cadence/aot/functions_hifi.yaml](backends/cadence/aot/functions_hifi.yaml)
- [backends/cadence/aot/fuse_ops.py](backends/cadence/aot/fuse_ops.py)
- [backends/cadence/aot/memory_constraints.py](backends/cadence/aot/memory_constraints.py)
- [backends/cadence/aot/memory_planning.py](backends/cadence/aot/memory_planning.py)
- [backends/cadence/aot/memory_planning_algo.py](backends/cadence/aot/memory_planning_algo.py)
- [backends/cadence/aot/ops_registrations.py](backends/cadence/aot/ops_registrations.py)
- [backends/cadence/aot/pass_utils.py](backends/cadence/aot/pass_utils.py)
- [backends/cadence/aot/passes.py](backends/cadence/aot/passes.py)
- [backends/cadence/aot/quantizer/fusion_pass.py](backends/cadence/aot/quantizer/fusion_pass.py)
- [backends/cadence/aot/quantizer/patterns.py](backends/cadence/aot/quantizer/patterns.py)
- [backends/cadence/aot/quantizer/quantizer.py](backends/cadence/aot/quantizer/quantizer.py)
- [backends/cadence/aot/quantizer/utils.py](backends/cadence/aot/quantizer/utils.py)
- [backends/cadence/aot/ref_implementations.py](backends/cadence/aot/ref_implementations.py)
- [backends/cadence/aot/remove_ops.py](backends/cadence/aot/remove_ops.py)
- [backends/cadence/aot/reorder_ops.py](backends/cadence/aot/reorder_ops.py)
- [backends/cadence/aot/replace_ops.py](backends/cadence/aot/replace_ops.py)
- [backends/cadence/aot/simplify_ops.py](backends/cadence/aot/simplify_ops.py)
- [backends/cadence/aot/tests/test_fusion_ops_passes.py](backends/cadence/aot/tests/test_fusion_ops_passes.py)
- [backends/cadence/aot/tests/test_memory_passes.py](backends/cadence/aot/tests/test_memory_passes.py)
- [backends/cadence/aot/tests/test_quantizer_ops.py](backends/cadence/aot/tests/test_quantizer_ops.py)
- [backends/cadence/aot/tests/test_ref_implementations.py](backends/cadence/aot/tests/test_ref_implementations.py)
- [backends/cadence/aot/tests/test_remove_ops_passes.py](backends/cadence/aot/tests/test_remove_ops_passes.py)
- [backends/cadence/aot/tests/test_reorder_ops_passes.py](backends/cadence/aot/tests/test_reorder_ops_passes.py)
- [backends/cadence/aot/tests/test_replace_ops_passes.py](backends/cadence/aot/tests/test_replace_ops_passes.py)
- [backends/cadence/aot/tests/test_simplify_ops_passes.py](backends/cadence/aot/tests/test_simplify_ops_passes.py)
- [backends/cadence/aot/tests/test_type_dispatch_passes.py](backends/cadence/aot/tests/test_type_dispatch_passes.py)
- [backends/cadence/aot/type_dispatch.py](backends/cadence/aot/type_dispatch.py)
- [backends/cadence/aot/utils.py](backends/cadence/aot/utils.py)
- [backends/cadence/generic/operators/op_quantized_max_pool2d.cpp](backends/cadence/generic/operators/op_quantized_max_pool2d.cpp)
- [backends/cadence/generic/operators/op_quantized_max_pool2d.h](backends/cadence/generic/operators/op_quantized_max_pool2d.h)
- [backends/cadence/generic/operators/op_quantized_max_pool2d_nhwc.cpp](backends/cadence/generic/operators/op_quantized_max_pool2d_nhwc.cpp)
- [backends/cadence/generic/operators/targets.bzl](backends/cadence/generic/operators/targets.bzl)
- [backends/cadence/hifi/operators/op_quantized_max_pool2d_nhwc.cpp](backends/cadence/hifi/operators/op_quantized_max_pool2d_nhwc.cpp)
- [backends/cadence/hifi/operators/targets.bzl](backends/cadence/hifi/operators/targets.bzl)
- [backends/cortex_m/test/misc/test_portable_int8.py](backends/cortex_m/test/misc/test_portable_int8.py)
- [backends/transforms/fuse_view_copy.py](backends/transforms/fuse_view_copy.py)
- [backends/transforms/test/test_fuse_view_copy.py](backends/transforms/test/test_fuse_view_copy.py)
- [examples/arm/quantizer_tutorial.ipynb](examples/arm/quantizer_tutorial.ipynb)
- [util/activation_memory_profiler.py](util/activation_memory_profiler.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the quantization infrastructure in ExecuTorch. Quantization enables models to execute efficiently on resource-constrained hardware by converting floating-point operations and weights to lower-precision integer arithmetic (such as `int8`, `int16`, or `int4`). ExecuTorch achieves this through deep integration with `torchao` and the PyTorch 2.0 Export (`PT2E`) framework.

This is a **PARENT** page. For deep technical details, implementation specifics, and advanced usage, refer to the child pages:
- **[Quantization Framework and Patterns](#4.1)** — Detailed exploration of the `prepare_pt2e`/`convert_pt2e` lifecycle, `QuantizationPattern`, quantization annotations, Q/DQ node injection, custom quantized kernels, and quantization fusion passes.
- **[Backend-Specific Quantization](#4.2)** — Comprehensive guide to hardware-specific quantizers (`ArmQuantizer`, `CadenceQuantizer`, `XNNPACKQuantizer`, `QnnQuantizer`, `TOSAQuantizer`, etc.), their supported quantization schemes (per-tensor, per-channel, block-wise, symmetric/asymmetric), and Quantization-Aware Training (QAT) flows.

---

## Quantization Strategy Overview

ExecuTorch adopts a graph-based quantization model centered around `torchao`. The compilation flow captures a PyTorch `torch.nn.Module`, annotates operations and tensors with quantization specifications, inserts observers or fake-quantization modules via `prepare_pt2e()`, calibrates with representative data, and converts the annotated graph via `convert_pt2e()` into decomposed quantized operators (`quantize_per_tensor`, `dequantize_per_tensor`, etc.).

### Natural Language Space to Code Entity Space: Quantization Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        PT2E["PT2E Quantization Workflow"]
        ConfigGen["Quantization Configuration"]
        Calibration["Calibration & PTQ"]
        QAT["Quantization-Aware Training"]
    end

    subgraph "Code Entity Space"
        direction LR
        Prep["torchao.quantization.pt2e.prepare_pt2e()"]
        Conv["torchao.quantization.pt2e.convert_pt2e()"]
        PrepQAT["torchao.quantization.pt2e.prepare_qat_pt2e()"]
        ArmQ["executorch.backends.arm.quantizer.arm_quantizer.ArmQuantizer"]
        CadenceQ["executorch.backends.cadence.aot.quantizer.quantizer.CadenceQuantizer"]
    end

    PT2E -.-> Prep
    PT2E -.-> Conv
    ConfigGen -.-> ArmQ
    ConfigGen -.-> CadenceQ
    Calibration -.-> Prep
    QAT -.-> PrepQAT
```
Sources: [backends/arm/quantizer/arm_quantizer.py:89-93](), [backends/cadence/aot/compiler.py:79-146]()

---

## Quantization Framework and Patterns

The core quantization framework relies on `torchao` abstractions to manipulate FX graphs prior to lowering them into the Edge dialect. Quantization specifications (`QuantizationSpec`) define parameters like `qscheme`, data types (`ScalarType`), and ranges. Backends and the core runtime cooperate to identify fusible patterns (such as convolution followed by ReLU or batch normalization) and insert efficient quantized kernel variants (`op_quantize.cpp`, `op_dequantize.cpp`, `op_embedding.cpp`).

For a detailed walkthrough of graph annotation, annotation patterns, Q/DQ node insertion rules, and optimization passes like `QuantFusionPass`, see [Quantization Framework and Patterns](#4.1).

Sources: [backends/cadence/aot/compiler.py:170-175](), [backends/arm/quantizer/arm_quantizer.py:57-61]()

---

## Backend-Specific Quantization

Different hardware targets impose unique constraints on quantization schemes, alignment, zero-point representations, and bit-widths (e.g., `int4`, `int8`, `int16`, or `int32` biases). ExecuTorch backends implement custom subclassed quantizers inheriting from `torchao` quantizer interfaces to validate and annotate graphs according to target hardware capabilities.

For backend-specific configurations, compile specs, activation/weight quantization mappings, and QAT integration for `ArmQuantizer`, `CadenceQuantizer`, `XNNPACKQuantizer`, `QnnQuantizer`, `TOSAQuantizer`, and others, see [Backend-Specific Quantization](#4.2).

Sources: [backends/arm/quantizer/arm_quantizer.py:57-62](), [backends/cadence/aot/quantizer/quantizer.py:27-30]()

---

## Quantization Testing and Validation

ExecuTorch provides testing harnesses and validation utilities across backends to verify numerical parity between original floating-point models and their quantized counterparts. These test runners automate export, preparation, calibration, conversion, and execution against reference models.

### Natural Language Space to Code Entity Space: Backend Quantization Testing

```mermaid
graph TD
    subgraph "Natural Language Space"
        TestHarness["Backend Quantization Test Suite"]
        TesterRun["Execution & Numerical Validation"]
    end

    subgraph "Code Entity Space"
        direction LR
        TestRef["TestRefImplementations"]
        CadenceComp["executorch.backends.cadence.aot.compiler.prepare_pt2"]
        ArmTest["executorch.backends.arm.quantizer.arm_quantizer.ArmQuantizer"]
        TesterClass["executorch.backends.cadence.aot.tests.test_ref_implementations.TestRefImplementations"]
    end

    TestHarness -.-> CadenceComp
    TestHarness -.-> ArmTest
    TesterRun -.-> TestRef
    TesterRun -.-> TesterClass
```
Sources: [backends/cadence/aot/tests/test_ref_implementations.py:23-23](), [backends/cadence/aot/compiler.py:79-85]()

Sources: [backends/cadence/aot/tests/test_ref_implementations.py:23-25](), [backends/cadence/aot/compiler.py:79-85]()

---

