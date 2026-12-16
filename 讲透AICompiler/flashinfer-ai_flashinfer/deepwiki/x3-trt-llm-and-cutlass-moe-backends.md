<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · extra page TRT-LLM and CUTLASS MoE Backends · fetched 2026-11-17 -->

# TRT-LLM and CUTLASS MoE Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_trtllm_gen_fused_moe_autotuner.py](benchmarks/bench_trtllm_gen_fused_moe_autotuner.py)
- [csrc/fused_moe/cutlass_backend/cutlass_fused_moe_kernels.cuh](csrc/fused_moe/cutlass_backend/cutlass_fused_moe_kernels.cuh)
- [csrc/fused_moe/cutlass_backend/flashinfer_cutlass_fused_moe_binding.cu](csrc/fused_moe/cutlass_backend/flashinfer_cutlass_fused_moe_binding.cu)
- [csrc/fused_moe/trtllm_backend/trtllm_fused_moe_dev_kernel.cu](csrc/fused_moe/trtllm_backend/trtllm_fused_moe_dev_kernel.cu)
- [csrc/fused_moe/trtllm_backend/trtllm_fused_moe_routing_common.cu](csrc/fused_moe/trtllm_backend/trtllm_fused_moe_routing_common.cu)
- [csrc/fused_moe/trtllm_backend/trtllm_fused_moe_routing_deepseek.cu](csrc/fused_moe/trtllm_backend/trtllm_fused_moe_routing_deepseek.cu)
- [csrc/fused_moe/trtllm_backend/trtllm_fused_moe_routing_llama4.cu](csrc/fused_moe/trtllm_backend/trtllm_fused_moe_routing_llama4.cu)
- [csrc/nv_internal/tensorrt_llm/cutlass_extensions/include/cutlass_extensions/detail/collective/mixed_input_utils.hpp](csrc/nv_internal/tensorrt_llm/cutlass_extensions/include/cutlass_extensions/detail/collective/mixed_input_utils.hpp)
- [csrc/nv_internal/tensorrt_llm/cutlass_extensions/include/cutlass_extensions/epilogue/thread/fused_activations.h](csrc/nv_internal/tensorrt_llm/cutlass_extensions/include/cutlass_extensions/epilogue/thread/fused_activations.h)
- [csrc/nv_internal/tensorrt_llm/cutlass_extensions/include/cutlass_extensions/gemm/collective/sm90_mma_array_tma_gmma_rs_warpspecialized_mixed_input_.hpp](csrc/nv_internal/tensorrt_llm/cutlass_extensions/include/cutlass_extensions/gemm/collective/sm90_mma_array_tma_gmma_rs_warpspecialized_mixed_input_.hpp)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/cutlass_heuristic.cpp](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/cutlass_heuristic.cpp)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/cutlass_type_conversion.h](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/cutlass_type_conversion.h)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/include/common.h](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/include/common.h)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/include/moe_gemm_kernels.h](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/include/moe_gemm_kernels.h)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/include/moe_kernels.h](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/include/moe_kernels.h)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/launchers/moe_gemm_tma_ws_launcher.inl](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/launchers/moe_gemm_tma_ws_launcher.inl)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/launchers/moe_gemm_tma_ws_mixed_input_launcher.inl](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/launchers/moe_gemm_tma_ws_mixed_input_launcher.inl)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_kernels_bf16_fp4.cu](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_kernels_bf16_fp4.cu)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_kernels_fp16_fp4.cu](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_kernels_fp16_fp4.cu)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_mixed_utils.cu](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_mixed_utils.cu)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_mixed_utils.h](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_mixed_utils.h)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_template_dispatch.h](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_template_dispatch.h)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_template_dispatch_tma_ws.h](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_template_dispatch_tma_ws.h)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_template_dispatch_tma_ws_mixed_dtype.h](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_template_dispatch_tma_ws_mixed_dtype.h)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_tma_warp_specialized_input.cu](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_gemm_tma_warp_specialized_input.cu)
- [csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_tma_warp_specialized_traits.h](csrc/nv_internal/tensorrt_llm/kernels/cutlass_kernels/moe_gemm/moe_tma_warp_specialized_traits.h)
- [csrc/nv_internal/tensorrt_llm/thop/fp4Op.cpp](csrc/nv_internal/tensorrt_llm/thop/fp4Op.cpp)
- [csrc/trtllm_batched_gemm_runner.cu](csrc/trtllm_batched_gemm_runner.cu)
- [csrc/trtllm_fused_moe_kernel_launcher.cu](csrc/trtllm_fused_moe_kernel_launcher.cu)
- [csrc/trtllm_fused_moe_runner.cu](csrc/trtllm_fused_moe_runner.cu)
- [flashinfer/compilation_context.py](flashinfer/compilation_context.py)
- [flashinfer/fused_moe/core.py](flashinfer/fused_moe/core.py)
- [flashinfer/jit/gemm/cutlass/generate_kernels.py](flashinfer/jit/gemm/cutlass/generate_kernels.py)
- [flashinfer/tllm_enums.py](flashinfer/tllm_enums.py)
- [include/flashinfer/cutlass_utils.cuh](include/flashinfer/cutlass_utils.cuh)
- [include/flashinfer/trtllm/batched_gemm/KernelRunner.h](include/flashinfer/trtllm/batched_gemm/KernelRunner.h)
- [include/flashinfer/trtllm/fused_moe/DevKernel.h](include/flashinfer/trtllm/fused_moe/DevKernel.h)
- [include/flashinfer/trtllm/fused_moe/RoutingCustomPolicy.cuh](include/flashinfer/trtllm/fused_moe/RoutingCustomPolicy.cuh)
- [include/flashinfer/trtllm/fused_moe/RoutingKernel.cuh](include/flashinfer/trtllm/fused_moe/RoutingKernel.cuh)
- [include/flashinfer/trtllm/fused_moe/RoutingKernel.h](include/flashinfer/trtllm/fused_moe/RoutingKernel.h)
- [include/flashinfer/trtllm/fused_moe/runner.h](include/flashinfer/trtllm/fused_moe/runner.h)
- [tests/moe/test_dpsk_fused_moe_fp8.py](tests/moe/test_dpsk_fused_moe_fp8.py)
- [tests/moe/test_trtllm_cutlass_fused_moe.py](tests/moe/test_trtllm_cutlass_fused_moe.py)
- [tests/moe/test_trtllm_gen_fused_moe.py](tests/moe/test_trtllm_gen_fused_moe.py)
- [tests/moe/test_trtllm_gen_moe_pdl_ordering.py](tests/moe/test_trtllm_gen_moe_pdl_ordering.py)
- [tests/moe/test_trtllm_gen_routed_fused_moe.py](tests/moe/test_trtllm_gen_routed_fused_moe.py)
- [tests/moe/trtllm_gen_fused_moe_utils.py](tests/moe/trtllm_gen_fused_moe_utils.py)
- [tests/moe/utils.py](tests/moe/utils.py)

</details>



FlashInfer integrates high-performance fused Mixture of Experts (MoE) execution pathways by leveraging the TensorRT-LLM `trtllm-gen` fused MoE runner infrastructure (`PermuteGemm1`, `Gemm2`, `RoutingKernel`) and specialized CUTLASS grouped GEMM backends. This page details the architectural design, implementation details, runtime heuristics, and Python/C++ bindings for both MoE subsystems.

---

## 1. The `trtllm-gen` Fused MoE Runner Architecture

The `trtllm-gen` fused MoE architecture optimizes sparse model execution by eliminating intermediate global memory roundtrips between token routing, first-stage GEMM with activation (FC1 + Gate), second-stage GEMM (FC2), and weight accumulation. 

### Key Subcomponents
* **`RoutingKernel`**: Implements specialized token-routing strategies (such as `Default`, `Renormalize`, `DeepSeekV3`, `Sigmoid`, `TopKSigmoid`, and `Llama4`) defined in [include/flashinfer/trtllm/fused_moe/runner.h:41-65](). Managed by `tensorrt_llm::kernels::trtllmgen_moe::Routing::Runner`, it computes router logit normalization, top-k selection, expert counts histograms, and generates the permutation mapping tables `expanded_idx_to_permuted_idx` and `permuted_idx_to_token_idx` [csrc/trtllm_fused_moe_kernel_launcher.cu:135-166]().
* **`PermuteGemm1`**: Fuses token reordering/permutation with the first GEMM (FC1 projection combined with gate projection) and applies gated activation functions such as SwiGLU, GeGLU, or SiTU [csrc/trtllm_fused_moe_runner.cu:108-130](). It accepts configuration options via `TrtllmGenBatchedGemmRunner` and aligns valid dimensions using `alignValidDim()` [csrc/trtllm_fused_moe_runner.cu:97-104]().
* **`Gemm2`**: Computes the second GEMM (FC2 projection) over the activated intermediate states, reducing back to the hidden dimension and scattering/finalizing results back to the original token sequence order.

Sources:
- `include/flashinfer/trtllm/fused_moe/runner.h`
- `csrc/trtllm_fused_moe_kernel_launcher.cu`
- `csrc/trtllm_fused_moe_runner.cu`

---

## 2. CUTLASS MoE GEMM Backend

The CUTLASS MoE backend provides a robust grouped GEMM implementation using TMA (Tensor Memory Accelerator) warp-specialized kernels and mixed-input precision support [csrc/fused_moe/cutlass_backend/cutlass_fused_moe_kernels.cuh:60]().

### Implementation and Heuristics
* **`FusedMoeRunner`**: Defined in [csrc/fused_moe/cutlass_backend/flashinfer_cutlass_fused_moe_binding.cu:125](), this class acts as a TVM FFI module wrapper interfacing with `kernels::CutlassMoeFCRunnerInterface` to dispatch dynamically compiled CUTLASS MoE GEMM configurations.
* **Data Type Dispatching**: Supports runtime switching across data types (FP16, BF16, FP8 e4m3/e5m2, and NVFP4/MXFP4 quantization formats) via `switch_output_type()` [csrc/fused_moe/cutlass_backend/flashinfer_cutlass_fused_moe_binding.cu:127-155]().
* **`ActivationParams`**: Manages activation functions and per-expert scale factors (e.g., `swiglu_alpha`, `swiglu_beta`, `situ_beta`, `clamped_relu2_limit`) parsed through `checkedActivationParams()` [csrc/fused_moe/cutlass_backend/flashinfer_cutlass_fused_moe_binding.cu:98-123]().

Sources:
- `csrc/fused_moe/cutlass_backend/cutlass_fused_moe_kernels.cuh`
- `csrc/fused_moe/cutlass_backend/flashinfer_cutlass_fused_moe_binding.cu`

---

## 3. Data Flow and Execution Pipeline

The execution flow for the `trtllm-gen` fused MoE runner maps input hidden states and router logits through routing metadata generation, token permutation, dual GEMM stages, and final reduction.

```mermaid
graph TD
    subcode["Natural Language & Python API Space"]
        A["Hidden States & Router Logits"] --> B["flashinfer.fused_moe.core.TrtllmMoERoutingMetadataSlot"]
    end

    subcode2["Code Entity Space (C++)"]
        B --> C["tensorrt_llm::kernels::trtllmgen_moe::Routing::Runner::run"]
        C --> D["RoutingMetadataBuffers"]
        D --> E["PermuteGemm1::run (FC1 + Gated Activation)"]
        E --> F["Gemm2 (FC2 Projection & Reduction)"]
        F --> G["Finalized Output Hidden States"]
    end
```
Sources:
- `flashinfer/fused_moe/core.py`
- `include/flashinfer/trtllm/fused_moe/runner.h`
- `csrc/trtllm_fused_moe_kernel_launcher.cu`

The CUTLASS backend pipeline routes grouped MoE requests through the Python-to-FFI binder down to the specialized template dispatchers:

```mermaid
graph TD
    subcode["Python Interface"]
        AA["cutlass_fused_moe()"] --> BB["tvm::ffi::ModuleObj"]
    end

    subcode2["C++ Binding & CUTLASS Code Space"]
        BB --> CC["FusedMoeRunner::switch_output_type"]
        CC --> DD["kernels::CutlassMoeFCRunner"]
        DD --> EE["TmaWarpSpecializedGroupedGemmInput"]
        EE --> FF["CUTLASS Grouped GEMM Kernels"]
    end
```
Sources:
- `csrc/fused_moe/cutlass_backend/flashinfer_cutlass_fused_moe_binding.cu`
- `csrc/fused_moe/cutlass_backend/cutlass_fused_moe_kernels.cuh`

---

## 4. Python API Bindings and Configuration

Python wrappers in `flashinfer/fused_moe/core.py` expose high-level functions for both runners, handling tensor layout validation, weight shuffling, and quantization metadata generation.

* **Routing Metadata Management**: `TrtllmMoERoutingMetadataSlot` [flashinfer/fused_moe/core.py:134-167]() stores graph-stable metadata slots including `total_num_padded_tokens`, `expanded_idx_to_permuted_idx`, `permuted_idx_to_token_idx`, and `expert_count_histogram`.
* **Quantization and Scaling**: Integrates recipe resolvers such as `dispatchNVFP44Over6Config()` [csrc/fused_moe/cutlass_backend/cutlass_fused_moe_kernels.cuh:143-189]() and dynamic per-tensor or block-scaled quantization structures used in DeepSeek and NVFP4/MXFP4 inference paths.

Sources:
- `flashinfer/fused_moe/core.py`
- `csrc/trtllm_fused_moe_kernel_launcher.cu`

---

