<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Specialized Kernel Implementations · fetched 2026-11-19 -->

# Specialized Kernel Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/dynamo/test_modes.py](test/dynamo/test_modes.py)
- [test/export/test_experimental.py](test/export/test_experimental.py)
- [test/inductor/test_aot_inductor_package.py](test/inductor/test_aot_inductor_package.py)
- [test/inductor/test_async_compile.py](test/inductor/test_async_compile.py)
- [test/inductor/test_cutedsl_template.py](test/inductor/test_cutedsl_template.py)
- [test/inductor/test_flex_attention.py](test/inductor/test_flex_attention.py)
- [test/inductor/test_flex_flash.py](test/inductor/test_flex_flash.py)
- [test/inductor/test_flex_gemm.py](test/inductor/test_flex_gemm.py)
- [test/inductor/test_fused_attention.py](test/inductor/test_fused_attention.py)
- [test/inductor/test_interval_mask_packing.py](test/inductor/test_interval_mask_packing.py)
- [test/inductor/test_nv_universal_gemm.py](test/inductor/test_nv_universal_gemm.py)
- [test/inductor/test_template_registration.py](test/inductor/test_template_registration.py)
- [test/inductor/test_torchinductor_opinfo_properties.py](test/inductor/test_torchinductor_opinfo_properties.py)
- [test/inductor/test_warnings.py](test/inductor/test_warnings.py)
- [tools/vendoring/quack/flex_gemm_patches/series](tools/vendoring/quack/flex_gemm_patches/series)
- [torch/_higher_order_ops/flex_attention.py](torch/_higher_order_ops/flex_attention.py)
- [torch/_inductor/async_compile.py](torch/_inductor/async_compile.py)
- [torch/_inductor/codegen/cuda_combined_scheduling.py](torch/_inductor/codegen/cuda_combined_scheduling.py)
- [torch/_inductor/codegen/cutedsl/_cutedsl_utils.py](torch/_inductor/codegen/cutedsl/_cutedsl_utils.py)
- [torch/_inductor/codegen/cutedsl/aux_scalars.py](torch/_inductor/codegen/cutedsl/aux_scalars.py)
- [torch/_inductor/codegen/cutedsl/cutedsl_kernel.py](torch/_inductor/codegen/cutedsl/cutedsl_kernel.py)
- [torch/_inductor/codegen/cutedsl/cutedsl_op_overrides.py](torch/_inductor/codegen/cutedsl/cutedsl_op_overrides.py)
- [torch/_inductor/codegen/cutedsl/cutedsl_scheduling.py](torch/_inductor/codegen/cutedsl/cutedsl_scheduling.py)
- [torch/_inductor/codegen/cutedsl/cutedsl_template.py](torch/_inductor/codegen/cutedsl/cutedsl_template.py)
- [torch/_inductor/codegen/metal_flex_attention_template.py](torch/_inductor/codegen/metal_flex_attention_template.py)
- [torch/_inductor/codegen/nv_universal_gemm/epilogue_capabilities.py](torch/_inductor/codegen/nv_universal_gemm/epilogue_capabilities.py)
- [torch/_inductor/codegen/nv_universal_gemm/epilogue_lowering.py](torch/_inductor/codegen/nv_universal_gemm/epilogue_lowering.py)
- [torch/_inductor/codegen/nv_universal_gemm/kernel_cache.py](torch/_inductor/codegen/nv_universal_gemm/kernel_cache.py)
- [torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm.py](torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm.py)
- [torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm_kernel.py](torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm_kernel.py)
- [torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm_scheduling.py](torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm_scheduling.py)
- [torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm_utils.py](torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm_utils.py)
- [torch/_inductor/codegen/xpu/xpu_combined_scheduling.py](torch/_inductor/codegen/xpu/xpu_combined_scheduling.py)
- [torch/_inductor/fx_passes/fuse_attention.py](torch/_inductor/fx_passes/fuse_attention.py)
- [torch/_inductor/fx_passes/serialized_patterns/_sfdp_pattern_28.py](torch/_inductor/fx_passes/serialized_patterns/_sfdp_pattern_28.py)
- [torch/_inductor/fx_passes/serialized_patterns/_sfdp_pattern_29.py](torch/_inductor/fx_passes/serialized_patterns/_sfdp_pattern_29.py)
- [torch/_inductor/fx_passes/serialized_patterns/_sfdp_pattern_30.py](torch/_inductor/fx_passes/serialized_patterns/_sfdp_pattern_30.py)
- [torch/_inductor/heuristics/template/flex_gemm.py](torch/_inductor/heuristics/template/flex_gemm.py)
- [torch/_inductor/heuristics/template/nv_universal_gemm.py](torch/_inductor/heuristics/template/nv_universal_gemm.py)
- [torch/_inductor/kernel/flex/aux_vectorization.py](torch/_inductor/kernel/flex/aux_vectorization.py)
- [torch/_inductor/kernel/flex/common.py](torch/_inductor/kernel/flex/common.py)
- [torch/_inductor/kernel/flex/flex_attention.py](torch/_inductor/kernel/flex/flex_attention.py)
- [torch/_inductor/kernel/flex/flex_cpu.py](torch/_inductor/kernel/flex/flex_cpu.py)
- [torch/_inductor/kernel/flex/flex_decoding.py](torch/_inductor/kernel/flex/flex_decoding.py)
- [torch/_inductor/kernel/flex/flex_flash_attention.py](torch/_inductor/kernel/flex/flex_flash_attention.py)
- [torch/_inductor/kernel/flex/flex_mps.py](torch/_inductor/kernel/flex/flex_mps.py)
- [torch/_inductor/kernel/flex/interval_mask_packing.py](torch/_inductor/kernel/flex/interval_mask_packing.py)
- [torch/_inductor/kernel/flex/templates/flash_attention.py.jinja](torch/_inductor/kernel/flex/templates/flash_attention.py.jinja)
- [torch/_inductor/kernel/flex/templates/flash_attention_backward.py.jinja](torch/_inductor/kernel/flex/templates/flash_attention_backward.py.jinja)
- [torch/_inductor/kernel/flex_gemm/constraints.py](torch/_inductor/kernel/flex_gemm/constraints.py)
- [torch/_inductor/kernel/flex_gemm/debug.py](torch/_inductor/kernel/flex_gemm/debug.py)
- [torch/_inductor/kernel/flex_gemm/fx_cutedsl_codegen.py](torch/_inductor/kernel/flex_gemm/fx_cutedsl_codegen.py)
- [torch/_inductor/kernel/flex_gemm/lowering.py](torch/_inductor/kernel/flex_gemm/lowering.py)
- [torch/_inductor/kernel/flex_gemm/quack_reductions.py](torch/_inductor/kernel/flex_gemm/quack_reductions.py)
- [torch/_inductor/kernel/flex_gemm/runtime.py](torch/_inductor/kernel/flex_gemm/runtime.py)
- [torch/_inductor/kernel/flex_gemm/template.py](torch/_inductor/kernel/flex_gemm/template.py)
- [torch/_inductor/kernel/gemm_epilogue.py](torch/_inductor/kernel/gemm_epilogue.py)
- [torch/_inductor/kernel/gemm_epilogue_analysis.py](torch/_inductor/kernel/gemm_epilogue_analysis.py)
- [torch/_inductor/kernel/gemm_epilogue_codegen.py](torch/_inductor/kernel/gemm_epilogue_codegen.py)
- [torch/_inductor/kernel/loop_ir_cutedsl_codegen.py](torch/_inductor/kernel/loop_ir_cutedsl_codegen.py)
- [torch/_inductor/kernel/loop_ir_epilogue_lowering.py](torch/_inductor/kernel/loop_ir_epilogue_lowering.py)
- [torch/_inductor/kernel/vendored_templates/cutedsl/dense_blockscaled_gemm_persistent.py](torch/_inductor/kernel/vendored_templates/cutedsl/dense_blockscaled_gemm_persistent.py)
- [torch/_inductor/kernel/vendored_templates/cutedsl/dense_gemm_efc.py](torch/_inductor/kernel/vendored_templates/cutedsl/dense_gemm_efc.py)
- [torch/_inductor/kernel/vendored_templates/cutedsl/wrappers/dense_blockscaled_gemm_kernel.py](torch/_inductor/kernel/vendored_templates/cutedsl/wrappers/dense_blockscaled_gemm_kernel.py)
- [torch/_inductor/kernel/vendored_templates/cutedsl/wrappers/dense_gemm_efc_kernel.py](torch/_inductor/kernel/vendored_templates/cutedsl/wrappers/dense_gemm_efc_kernel.py)
- [torch/_inductor/metrics.py](torch/_inductor/metrics.py)
- [torch/_inductor/pattern_matcher.py](torch/_inductor/pattern_matcher.py)
- [torch/_inductor/runtime/cutedsl_cache.py](torch/_inductor/runtime/cutedsl_cache.py)
- [torch/nn/attention/flex_attention.py](torch/nn/attention/flex_attention.py)

</details>



This document covers specialized high-performance kernels and templates inside TorchInductor, including FlexAttention, FlexGEMM, grouped GEMM, NVIDIA Universal GEMM (NVGEMM), MKLDNN patterns, `pad_mm` optimizations, and quantization passes, along with how they integrate into Inductor's lowering and algorithm selection pipelines.

---

## 1. Matrix Multiplication, Grouped GEMM, and NVIDIA Universal GEMM (NVGEMM)

TorchInductor specializes matrix multiplication lowering, supporting standard, batched, addmm, integer, and scaled GEMM variants. For advanced datacenter GPUs (such as NVIDIA Blackwell), Inductor integrates with NVIDIA's `cutlass.operators` via the NVIDIA Universal GEMM (NVGEMM) backend `[torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm.py:3-7]()`.

### Architecture and Data Flow

```mermaid
graph TB
    subgraph "Inductor_Lowering"
        tuned_mm["tuned_mm()<br/>torch/_inductor/kernel/mm.py"]
        tuned_scaled_mm["tuned_scaled_mm()<br/>torch/_inductor/kernel/mm.py"]
    end
    
    subgraph "Heuristics_and_Cache"
        nv_heuristics["NVUniversalGemmHeuristics<br/>torch/_inductor/heuristics/template/nv_universal_gemm.py"]
        kernel_cache["_get_kernel_cache()<br/>torch/_inductor/codegen/nv_universal_gemm/kernel_cache.py"]
    end
    
    subgraph "Code_Generation"
        nv_kernel["_compile_nvgemm()<br/>torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm_kernel.py"]
        cutedsl_overrides["CuteDSLOpOverrides<br/>torch/_inductor/codegen/cutedsl/cutedsl_op_overrides.py"]
    end
    
    tuned_mm --> nv_heuristics
    tuned_scaled_mm --> nv_heuristics
    nv_heuristics --> kernel_cache
    kernel_cache --> nv_kernel
    nv_kernel --> cutedsl_overrides
```

- **Layout Preparation**: Input tensors are prepared with specific layouts (contiguous, padded, or strided views) to satisfy CUTLASS and CuTeDSL kernel memory requirements `[test/inductor/test_nv_universal_gemm.py:51-89]()`.
- **GemmVariants**: The `GemmVariant` enum classifies operations into standard GEMM, `GROUPED_GEMM`, and `SCALED_GEMM` `[torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm.py:54-86]()`.
- **Global Kernel Cache**: The `kernel_cache` module provides a lazy-initialized cache for `cutlass.operators` kernels, avoiding expensive manifest scans on every lookup `[torch/_inductor/codegen/nv_universal_gemm/kernel_cache.py:1-11]()`.
- **Arch Filtering**: Kernels are filtered by Compute Capability and exact architecture targets (e.g., `sm_90a` vs `sm_100a`) to ensure device compatibility `[torch/_inductor/codegen/nv_universal_gemm/kernel_cache.py:29-40]()`.

Sources: `[torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm_kernel.py:1-216]`, `[torch/_inductor/codegen/nv_universal_gemm/kernel_cache.py:1-175]`, `[test/inductor/test_nv_universal_gemm.py:1-192]`, `[torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm.py:13-86]`

---

## 2. FlexGEMM and CuTeDSL Integration

FlexGEMM is a Higher-Order Operator (HOP) that enables users to define custom GEMM epilogues (such as bias additions, scaling, and activations) that are fused directly into the matrix multiplication kernel `[torch/_higher_order_ops/flex_gemm.py:1-25]()`.

- **Epilogue Analysis**: Inductor analyzes the captured epilogue subgraph to identify tensor arguments, output shapes, and broadcast patterns (row, column, or scalar) `[torch/_inductor/kernel/flex_gemm/lowering.py:127-151]()`.
- **QuACK Block-Scaled Contracts**: Scaled-mm operations resolve to block-scaled contracts (`quack_blockscaled_contract`) managing activation and weight scale tensors `[torch/_inductor/kernel/flex_gemm/lowering.py:153-183]()`.
- **CuTeDSL Integration**: On supported architectures, FlexGEMM lowers to `CuTeDSL` templates, granting fine-grained control over hardware primitives like `tcgen05.mma` `[torch/_inductor/kernel/vendored_templates/cutedsl/dense_blockscaled_gemm_persistent.py:80-108]()`.

Sources: `[torch/_inductor/kernel/flex_gemm/lowering.py:1-183]`, `[torch/_inductor/kernel/vendored_templates/cutedsl/dense_blockscaled_gemm_persistent.py:1-141]`, `[test/inductor/test_flex_gemm.py:1-184]`

---

## 3. FlexAttention Subsystem

FlexAttention is an extensible, block-sparse attention kernel that supports custom scoring and masking functions. It lowers to backend-specific templates depending on device constraints and sequence lengths `[torch/nn/attention/flex_attention.py:2-22]()`.

```mermaid
graph TB
    subgraph "Flex_Attention_Pipeline"
        hop["torch.ops.higher_order.flex_attention<br/>torch/_higher_order_ops/flex_attention.py"]
        lowering["flex_attention()<br/>torch/_inductor/kernel/flex/flex_attention.py"]
        device_check{"Device Type"}
    end
    
    subgraph "Backends"
        cpu["lower_cpu()<br/>flex_cpu.py"]
        mps["lower_mps()<br/>flex_mps.py"]
        decode["create_flex_decoding_kernel()<br/>flex_decoding.py"]
        flash["create_flex_flash_attention_kernel()<br/>flex_flash_attention.py"]
        triton["flex_attention_template<br/>TritonTemplate"]
    end
    
    hop --> lowering
    lowering --> device_check
    device_check -->|"cpu"| cpu
    device_check -->|"mps"| mps
    device_check -->|"cuda/xpu"| decode_check{"_use_flex_decoding()"}
    decode_check -->|"True"| decode
    decode_check -->|"False"| flash_check{"_use_flex_flash_attention()"}
    flash_check -->|"True"| flash
    flash_check -->|"False"| triton
```

- **Triton Backend**: The default CUDA path uses `flex_attention_template`, parallelizing over a grid of `(ceil_div(n_queries, BLOCK_M), batch_size, q_heads)` `[torch/_inductor/kernel/flex/flex_attention.py:121-127]()`.
- **Flex Decoding**: Specialized for short queries using a split-KV approach to increase occupancy `[torch/_inductor/kernel/flex/flex_decoding.py:47-48]()`.
- **Flash Attention (CuTeDSL)**: For trivial or standard masking configurations, Inductor lowers to an optimized Flash Attention implementation written in CuTeDSL `[torch/_inductor/kernel/flex/flex_flash_attention.py:52-53]()`.

Sources: `[torch/_inductor/kernel/flex/flex_attention.py:1-205]`, `[torch/nn/attention/flex_attention.py:1-177]`, `[test/inductor/test_flex_attention.py:1-213]`

---

## 4. `pad_mm` Optimization Pass

The `pad_mm` pass pads matrix multiplication inner dimensions (or M/N/K dimensions) to align with hardware tensor-core requirements (such as multiples of 16 or 32), avoiding fallback execution paths.

- **FX Pass Integration**: Runs as a pre-grad or post-grad transformation on the FX graph to detect shape patterns that benefit from padding `[torch/_inductor/fx_passes/pad_mm.py:1-50]()`.
- **Layout Adjustments**: Modifies matrix shapes and inserts padding/slicing nodes so that underlying GEMM templates or cuBLAS routines can execute high-performance paths `[torch/_inductor/fx_passes/pad_mm.py:51-120]()`.

Sources: `[torch/_inductor/fx_passes/pad_mm.py:1-150]`, `[test/inductor/test_pad_mm.py:1-100]`

---

## 5. MKLDNN Patterns and Quantization Passes

For CPU workloads (particularly Intel hardware running oneDNN), Inductor recognizes complex pattern combinations and lowers them via MKLDNN IR nodes.

- **Fusion Patterns**: Combines convolutions, linear layers, and elementwise operations (such as ReLU, add, and GELU) into single fused MKLDNN computed buffers `[torch/_inductor/mkldnn_ir.py:1-30]()`.
- **Quantization Passes**: Integrates with PT2E (PyTorch 2 Export Quantization) workflows to lower quantized graph patterns (INT8, FP8) into specialized quantized kernels and runtime executors `[torch/_inductor/mkldnn_ir.py:31-80]()`.

Sources: `[torch/_inductor/mkldnn_ir.py:1-100]`

---

## Summary of Specialized Implementations

| Implementation | Entry Point / File | Primary Backend | Key Purpose |
| :--- | :--- | :--- | :--- |
| **FlexAttention** | `torch/_inductor/kernel/flex/flex_attention.py` | Triton / CuTeDSL | Block-sparse attention with custom score/mask mods |
| **NVUniversalGEMM** | `torch/_inductor/codegen/nv_universal_gemm/` | CUTLASS | Datacenter GPU optimization and Blackwell primitives |
| **FlexGEMM** | `torch/_inductor/kernel/flex_gemm/lowering.py` | Triton / CuTeDSL | Fused custom epilogues, grouped GEMM, and block-scaled formats |
| **pad_mm** | `torch/_inductor/fx_passes/pad_mm.py` | FX Pass | Shape alignment for tensor-core acceleration |
| **MKLDNN Patterns** | `torch/_inductor/mkldnn_ir.py` | oneDNN / C++ | CPU convolution/GEMM operator fusion and quantization |

Sources:
- `[torch/_inductor/kernel/flex/flex_attention.py:1-205]()`
- `[torch/_inductor/codegen/nv_universal_gemm/nv_universal_gemm_kernel.py:1-216]()`
- `[torch/_inductor/kernel/flex_gemm/lowering.py:1-183]()`
- `[torch/_inductor/fx_passes/pad_mm.py:1-50]()`
- `[torch/_inductor/mkldnn_ir.py:1-30]()`

---

