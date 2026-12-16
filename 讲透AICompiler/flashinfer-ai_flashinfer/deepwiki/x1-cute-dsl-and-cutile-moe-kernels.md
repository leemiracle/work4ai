<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · extra page CuTe DSL and cuTile MoE Kernels · fetched 2026-11-17 -->

# CuTe DSL and cuTile MoE Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_moe_deepseek.py](benchmarks/bench_moe_deepseek.py)
- [benchmarks/data/sm120_bf16_tc_decode_20261024.json](benchmarks/data/sm120_bf16_tc_decode_20261024.json)
- [csrc/moe_utils_binding.cu](csrc/moe_utils_binding.cu)
- [csrc/nv_internal/include/tensorrt_llm/common/config.h](csrc/nv_internal/include/tensorrt_llm/common/config.h)
- [csrc/nv_internal/tensorrt_llm/kernels/cuteDslKernels/moeUtils.cu](csrc/nv_internal/tensorrt_llm/kernels/cuteDslKernels/moeUtils.cu)
- [csrc/nv_internal/tensorrt_llm/kernels/cuteDslKernels/moeUtils.h](csrc/nv_internal/tensorrt_llm/kernels/cuteDslKernels/moeUtils.h)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_kernels.cuh](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_kernels.cuh)
- [docs/design_docs/cute_dsl_moe_sm90.md](docs/design_docs/cute_dsl_moe_sm90.md)
- [docs/sm120_w4a16_decode.md](docs/sm120_w4a16_decode.md)
- [flashinfer/cute_dsl/fp4_common.py](flashinfer/cute_dsl/fp4_common.py)
- [flashinfer/fused_moe/cute_dsl/b12x_moe.py](flashinfer/fused_moe/cute_dsl/b12x_moe.py)
- [flashinfer/fused_moe/cute_dsl/blackwell/blockscaled_contiguous_gather_grouped_gemm_act_fusion.py](flashinfer/fused_moe/cute_dsl/blackwell/blockscaled_contiguous_gather_grouped_gemm_act_fusion.py)
- [flashinfer/fused_moe/cute_dsl/blackwell/blockscaled_contiguous_grouped_gemm_finalize_fusion.py](flashinfer/fused_moe/cute_dsl/blackwell/blockscaled_contiguous_grouped_gemm_finalize_fusion.py)
- [flashinfer/fused_moe/cute_dsl/blackwell/moe_finalize.py](flashinfer/fused_moe/cute_dsl/blackwell/moe_finalize.py)
- [flashinfer/fused_moe/cute_dsl/blackwell/moe_w4a16.py](flashinfer/fused_moe/cute_dsl/blackwell/moe_w4a16.py)
- [flashinfer/fused_moe/cute_dsl/blackwell/moe_w4a16_kernel.py](flashinfer/fused_moe/cute_dsl/blackwell/moe_w4a16_kernel.py)
- [flashinfer/fused_moe/cute_dsl/blackwell/utils.py](flashinfer/fused_moe/cute_dsl/blackwell/utils.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/__init__.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/__init__.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/_moe_dynamic/gated.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/_moe_dynamic/gated.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/_moe_dynamic/generic.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/_moe_dynamic/generic.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_direct_micro_kernel.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_direct_micro_kernel.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_dispatch.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_dispatch.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_dynamic_kernel.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_dynamic_kernel.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_micro_kernel.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_micro_kernel.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_static_kernel.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_static_kernel.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_activations.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_activations.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_compiler.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_compiler.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_fp4_helpers.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_fp4_helpers.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_host.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_host.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_kernel.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_kernel.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_prepare.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_prepare.py)
- [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_route_pack.py](flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_route_pack.py)
- [flashinfer/fused_moe/cute_dsl/blockscaled_contiguous_gather_grouped_gemm_act_fusion.py](flashinfer/fused_moe/cute_dsl/blockscaled_contiguous_gather_grouped_gemm_act_fusion.py)
- [flashinfer/fused_moe/cute_dsl/blockscaled_contiguous_grouped_gemm_finalize_fusion.py](flashinfer/fused_moe/cute_dsl/blockscaled_contiguous_grouped_gemm_finalize_fusion.py)
- [flashinfer/fused_moe/cute_dsl/fused_moe.py](flashinfer/fused_moe/cute_dsl/fused_moe.py)
- [flashinfer/fused_moe/cute_dsl/hopper/contiguous_gather_grouped_gemm_act_fusion.py](flashinfer/fused_moe/cute_dsl/hopper/contiguous_gather_grouped_gemm_act_fusion.py)
- [flashinfer/fused_moe/cute_dsl/hopper/contiguous_grouped_gemm_finalize_fusion.py](flashinfer/fused_moe/cute_dsl/hopper/contiguous_grouped_gemm_finalize_fusion.py)
- [flashinfer/fused_moe/cute_dsl/moe_utils.py](flashinfer/fused_moe/cute_dsl/moe_utils.py)
- [flashinfer/fused_moe/cute_dsl/rubin/blockscaled_contiguous_gather_grouped_gemm_swiglu_fusion.py](flashinfer/fused_moe/cute_dsl/rubin/blockscaled_contiguous_gather_grouped_gemm_swiglu_fusion.py)
- [flashinfer/fused_moe/cute_dsl/rubin/blockscaled_contiguous_grouped_gemm_finalize_fusion.py](flashinfer/fused_moe/cute_dsl/rubin/blockscaled_contiguous_grouped_gemm_finalize_fusion.py)
- [flashinfer/fused_moe/cute_dsl/sm90_contiguous_gather_grouped_gemm_act_fusion.py](flashinfer/fused_moe/cute_dsl/sm90_contiguous_gather_grouped_gemm_act_fusion.py)
- [flashinfer/fused_moe/cute_dsl/sm90_contiguous_grouped_gemm_finalize_fusion.py](flashinfer/fused_moe/cute_dsl/sm90_contiguous_grouped_gemm_finalize_fusion.py)
- [flashinfer/fused_moe/cute_dsl/sm90_fused_moe.py](flashinfer/fused_moe/cute_dsl/sm90_fused_moe.py)
- [flashinfer/fused_moe/cute_dsl/sm90_tuner.py](flashinfer/fused_moe/cute_dsl/sm90_tuner.py)
- [flashinfer/fused_moe/cute_dsl/tuner.py](flashinfer/fused_moe/cute_dsl/tuner.py)
- [flashinfer/trace/templates/moe.py](flashinfer/trace/templates/moe.py)
- [tests/moe/test_b12x_fused_moe.py](tests/moe/test_b12x_fused_moe.py)
- [tests/moe/test_b12x_w4a16_bf16_tc_decode.py](tests/moe/test_b12x_w4a16_bf16_tc_decode.py)
- [tests/moe/test_b12x_w4a16_fp16_direct.py](tests/moe/test_b12x_w4a16_fp16_direct.py)
- [tests/moe/test_b12x_w4a16_grid_barrier.py](tests/moe/test_b12x_w4a16_grid_barrier.py)
- [tests/moe/test_b12x_w4a16_large_bank.py](tests/moe/test_b12x_w4a16_large_bank.py)
- [tests/moe/test_b12x_w4a16_prepare.py](tests/moe/test_b12x_w4a16_prepare.py)
- [tests/moe/test_b12x_w4a16_route_pack.py](tests/moe/test_b12x_w4a16_route_pack.py)
- [tests/moe/test_b12x_w4a16_scratch.py](tests/moe/test_b12x_w4a16_scratch.py)
- [tests/moe/test_b12x_w4a16_small_experts.py](tests/moe/test_b12x_w4a16_small_experts.py)
- [tests/moe/test_cute_dsl_bf16_gather_grouped_gemm.py](tests/moe/test_cute_dsl_bf16_gather_grouped_gemm.py)
- [tests/moe/test_cute_dsl_bf16_grouped_gemm_finalize.py](tests/moe/test_cute_dsl_bf16_grouped_gemm_finalize.py)
- [tests/moe/test_cute_dsl_bf16_moe.py](tests/moe/test_cute_dsl_bf16_moe.py)
- [tests/moe/test_cute_dsl_fused_moe.py](tests/moe/test_cute_dsl_fused_moe.py)
- [tests/moe/test_cute_dsl_mxfp8_moe.py](tests/moe/test_cute_dsl_mxfp8_moe.py)

</details>



## Purpose and Scope

This document provides technical documentation for FlashInfer's CuTe DSL Mixture of Experts (MoE) kernel subsystem. It covers the architecture of block-scaled grouped General Matrix Multiply (GEMM) operations with fused activation and finalize stages, hardware-specific implementations across Hopper (SM90), Blackwell (SM100), Rubin (SM107), and Blackwell GeForce / Ada-successor (SM12x) architectures, W4A16 decode kernels, and the autotuning framework (`[flashinfer/fused_moe/cute_dsl/tuner.py]()`).

---

## 1. Core Architecture and API Design

The CuTe DSL MoE framework exposes two primary Python APIs for executing fused block-scaled MoE computations: a functional API (`cute_dsl_fused_moe`) suitable for rapid prototyping and auto-tuning, and a stateful wrapper API (`CuteDslMoEWrapper`) designed for production inference and CUDA Graph capture/replay [flashinfer/fused_moe/cute_dsl/fused_moe.py:17-51]().

```mermaid
graph TD
    UserReq["User Request"] --> FunApi["cute_dsl_fused_moe()"]
    UserReq --> WrapperApi["CuteDslMoEWrapper.run()"]
    
    FunApi --> AutoTuner["AutoTuner Selection"]
    WrapperApi --> PersistentRes["Persistent CUDA Stream/Events"]
    
    AutoTuner --> Dispatcher["Mode-Specific Runners"]
    PersistentRes --> Dispatcher
    
    Dispatcher --> Gemm1["Gather + GEMM1 + Activation Fusion"]
    Gemm1 --> Gemm2["Grouped GEMM2 + Finalize Fusion"]
    Gemm2 --> Output["Final Scatter / Reduced Output"]

    subgraph "Code Entities"
    FunApi
    WrapperApi
    AutoTuner
    Dispatcher
    Gemm1
    Gemm2
    end
```
*Figure 1: High-level data flow and API dispatch mapping for CuTe DSL MoE operations.*

Sources: `[flashinfer/fused_moe/cute_dsl/fused_moe.py:17-51]()`, `[flashinfer/fused_moe/cute_dsl/tuner.py:18-43]()`

---

## 2. Grouped GEMM Fusion Stages: Act and Finalize Fusion

The execution pipeline splits into two primary grouped GEMM phases connected via permuted intermediate activations and block scales:

1. **GEMM1 (Gather + Activation Fusion)**: Computes the gate/up projection. It consumes input tokens, applies expert routing assignments, gathers tokens into contiguous expert blocks, performs the grouped GEMM, and applies fused activations (e.g., `Swiglu`, `GegluTanh`, `Relu2`, `ClampedRelu2`) [flashinfer/fused_moe/cute_dsl/fused_moe.py:97-102]().
2. **GEMM2 (Finalize Fusion)**: Computes the down projection. It loads the permuted intermediate activation tensor, multiplies by expert down-weights (`w2`), performs a fused finalize operation via `permuted_idx_to_expanded_idx`, multiplies by router normalization weights (`token_final_scales`), and scatter-reduces back to the output token layout [flashinfer/fused_moe/cute_dsl/blockscaled_contiguous_grouped_gemm_finalize_fusion.py:23-41]().

```mermaid
graph LR
    Input["Input Activations X & SFA"] --> Gemm1Op["blockscaled_contiguous_gather_grouped_gemm_act_fusion"]
    Gemm1Op --> Intermed["Permuted Intermediate C & SF_C"]
    Intermed --> Gemm2Op["blockscaled_contiguous_grouped_gemm_finalize_fusion"]
    Gemm2Op --> Scatter["Fused Finalize & Scatter-Reduce"]
    Scatter --> FinalOut["Output Tensor C"]

    subgraph "Code Entity Space"
    Gemm1Op
    Gemm2Op
    end
```
*Figure 2: Data pipeline between GEMM1 activation fusion and GEMM2 finalize fusion.*

Sources: `[flashinfer/fused_moe/cute_dsl/blockscaled_contiguous_grouped_gemm_finalize_fusion.py:23-41]`, `[flashinfer/fused_moe/cute_dsl/fused_moe.py:97-102]()`

---

## 3. Hardware Architecture Variants

The CuTe DSL MoE backend targets distinct NVIDIA architectures with specialized tile shapes, memory layouts, and instruction sets:

| Architecture | Compute Capability | Key Kernel Classes / Modules | Supported Quantization / Precision |
| :--- | :--- | :--- | :--- |
| **Hopper** | SM90 | `sm90_contiguous_grouped_gemm_finalize_fusion.py` | MXFP4, MXFP8, BF16 |
| **Blackwell** | SM100 / SM103 | `Sm100BlockScaledContiguousGroupedGemmFinalizeFusionKernel` | NVFP4 (W4A4), W4A16, MXFP8/MXFP4 |
| **Rubin** | SM107 | `Sm107BlockScaledContiguousGroupedGemmFinalizeFusionKernel` | Specialized NVFP4 / B-reuse layouts |
| **Blackwell GeForce** | SM120 / SM121 (`b12x`) | `MoEDynamicKernel`, `MoEMicroKernel`, `MoEDirectMicroKernel` | BF16 input with packed NVFP4 weights |

```mermaid
graph TD
    ArchCheck["Device Compute Capability"] -->|SM90| HopperImpl["sm90_contiguous_grouped_gemm_finalize_fusion.py"]
    ArchCheck -->|SM100/103| BlackwellImpl["Sm100BlockScaledContiguousGroupedGemmFinalizeFusionKernel"]
    ArchCheck -->|SM107| RubinImpl["Sm107BlockScaledContiguousGroupedGemmFinalizeFusionKernel"]
    ArchCheck -->|SM120/121| B12xImpl["MoEDynamicKernel / MoEMicroKernel"]

    subgraph "Code Entity Space"
    HopperImpl
    BlackwellImpl
    RubinImpl
    B12xImpl
    end
```
*Figure 3: Hardware architecture routing to specific CuTe DSL kernel implementations.*

Sources: `[flashinfer/fused_moe/cute_dsl/blockscaled_contiguous_grouped_gemm_finalize_fusion.py:63-86]`, `[flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_dispatch.py:1-59]`, `[tests/moe/test_cute_dsl_fused_moe.py:80-140]()`

---

## 4. W4A16 Decode & Specialized Kernels (`b12x`)

For SM120/SM121 architectures, FlashInfer implements specialized execution paths optimized for low token counts (decode workloads) [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_dispatch.py:1-6]:
- **Direct Micro Kernels (`MoEDirectMicroKernel`)**: Executes small decode batches via CUDA-core dot products and register-resident staging without launching full TMA/MMA pipelines for very small routed pair counts (`_DIRECT_MICRO_CUTOVER_PAIRS`) [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_dispatch.py:90-98].
- **Micro Kernels (`MoEMicroKernel`)**: Optimized for decode-sized token batches (`_MICRO_MAX_TOKENS = 8`) sharing input activations across experts [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_dispatch.py:86-94].
- **Static vs. Dynamic Kernels (`MoEStaticKernel`, `MoEDynamicKernel`)**: Dynamically selected based on routed row counts and density thresholds to balance persistent task queue distribution [flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_dispatch.py:1-5, 110-140].

Sources: `[flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_dispatch.py:1-140]`, `[flashinfer/fused_moe/cute_dsl/blackwell_sm12x/moe_w4a16_kernel.py:1-40]()`

---

## 5. Autotuning and Tactic Selection

The autotuner module (`[flashinfer/fused_moe/cute_dsl/tuner.py]()`) evaluates performance across architectural tactical parameters to select optimal configurations [flashinfer/fused_moe/cute_dsl/tuner.py:17-43]:
- **Blackwell Tactic Format**: `(mma_tiler_mn, cluster_shape_mn, raster_along_m)` for both GEMM1 and GEMM2 [flashinfer/fused_moe/cute_dsl/tuner.py:23-25]. Valid tile sizes are restricted to `VALID_TILE_SIZES = (128, 256)` [flashinfer/fused_moe/cute_dsl/tuner.py:176].
- **Rubin Tactic Format**: Includes 3-tuple `mma_tiler`, `mma_inst_shape`, `cluster_shape_mn`, and `raster_along_m` supporting B-matrix reuse [flashinfer/fused_moe/cute_dsl/tuner.py:26, 180-182].

Sources: `[flashinfer/fused_moe/cute_dsl/tuner.py:17-182]()`

---

