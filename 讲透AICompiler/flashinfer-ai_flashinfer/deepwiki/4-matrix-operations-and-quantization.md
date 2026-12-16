<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · page 4 Matrix Operations and Quantization · fetched 2026-11-17 -->

# Matrix Operations and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/flashinfer_benchmark.py](benchmarks/flashinfer_benchmark.py)
- [benchmarks/routines/allreduce_comm.py](benchmarks/routines/allreduce_comm.py)
- [benchmarks/routines/attention.py](benchmarks/routines/attention.py)
- [benchmarks/routines/flashinfer_benchmark_utils.py](benchmarks/routines/flashinfer_benchmark_utils.py)
- [benchmarks/routines/gemm.py](benchmarks/routines/gemm.py)
- [benchmarks/routines/moe.py](benchmarks/routines/moe.py)
- [benchmarks/routines/unified_moe.py](benchmarks/routines/unified_moe.py)
- [benchmarks/samples/sample_testlist.txt](benchmarks/samples/sample_testlist.txt)
- [benchmarks/samples/sample_testlist_output.csv](benchmarks/samples/sample_testlist_output.csv)
- [benchmarks/samples/sample_testlist_output.txt](benchmarks/samples/sample_testlist_output.txt)
- [csrc/bmm_fp8.cu](csrc/bmm_fp8.cu)
- [csrc/flashinfer_gemm_binding.cu](csrc/flashinfer_gemm_binding.cu)
- [csrc/mm_bf16_cublaslt.cu](csrc/mm_bf16_cublaslt.cu)
- [docs/api/fused_moe.rst](docs/api/fused_moe.rst)
- [docs/api/testing.rst](docs/api/testing.rst)
- [docs/design_docs/flashinfer_moe_api.md](docs/design_docs/flashinfer_moe_api.md)
- [flashinfer/fused_moe/__init__.py](flashinfer/fused_moe/__init__.py)
- [flashinfer/fused_moe/api.py](flashinfer/fused_moe/api.py)
- [flashinfer/fused_moe/cutile/moe.py](flashinfer/fused_moe/cutile/moe.py)
- [flashinfer/fused_moe/layer.py](flashinfer/fused_moe/layer.py)
- [flashinfer/fused_moe/prepare.py](flashinfer/fused_moe/prepare.py)
- [flashinfer/fused_moe/runners.py](flashinfer/fused_moe/runners.py)
- [flashinfer/gemm/gemm_base.py](flashinfer/gemm/gemm_base.py)
- [flashinfer/gemm/kernels/dense_blockscaled_gemm_sm100.py](flashinfer/gemm/kernels/dense_blockscaled_gemm_sm100.py)
- [flashinfer/gemm/kernels/dense_blockscaled_gemm_sm107.py](flashinfer/gemm/kernels/dense_blockscaled_gemm_sm107.py)
- [flashinfer/gemm/kernels/dense_blockscaled_gemm_sm120_b12x.py](flashinfer/gemm/kernels/dense_blockscaled_gemm_sm120_b12x.py)
- [flashinfer/gemm/kernels/epilogue_utils.py](flashinfer/gemm/kernels/epilogue_utils.py)
- [flashinfer/gemm/kernels/grouped_gemm_masked_rubin.py](flashinfer/gemm/kernels/grouped_gemm_masked_rubin.py)
- [flashinfer/gemm/kernels/utils.py](flashinfer/gemm/kernels/utils.py)
- [flashinfer/jit/page.py](flashinfer/jit/page.py)
- [flashinfer/testing/__init__.py](flashinfer/testing/__init__.py)
- [flashinfer/testing/utils.py](flashinfer/testing/utils.py)
- [include/flashinfer/gemm/bmm_fp8.cuh](include/flashinfer/gemm/bmm_fp8.cuh)
- [include/flashinfer/gemm/mm_bf16_cublaslt.cuh](include/flashinfer/gemm/mm_bf16_cublaslt.cuh)
- [tests/attention/test_page.py](tests/attention/test_page.py)
- [tests/autotuner/test_autotuner_bmm_fp8.py](tests/autotuner/test_autotuner_bmm_fp8.py)
- [tests/autotuner/test_autotuner_cublaslt_tactics.py](tests/autotuner/test_autotuner_cublaslt_tactics.py)
- [tests/comm/test_trtllm_allreduce_dynamic_fp8_quant.py](tests/comm/test_trtllm_allreduce_dynamic_fp8_quant.py)
- [tests/comm/test_trtllm_mnnvl_allreduce_dynamic_fp8_quant.py](tests/comm/test_trtllm_mnnvl_allreduce_dynamic_fp8_quant.py)
- [tests/experimental/b12x/sequence/test_embedding.py](tests/experimental/b12x/sequence/test_embedding.py)
- [tests/gemm/test_bmm_mxfp8.py](tests/gemm/test_bmm_mxfp8.py)
- [tests/gemm/test_mm_bf16.py](tests/gemm/test_mm_bf16.py)
- [tests/gemm/test_mm_fp4.py](tests/gemm/test_mm_fp4.py)
- [tests/gemm/test_mm_mxfp8.py](tests/gemm/test_mm_mxfp8.py)
- [tests/gemm/test_unified_gemm_fuzz.py](tests/gemm/test_unified_gemm_fuzz.py)
- [tests/moe/test_unified_moe.py](tests/moe/test_unified_moe.py)
- [tests/moe/test_unified_moe_cutile.py](tests/moe/test_unified_moe_cutile.py)
- [tests/moe/test_unified_moe_cutlass.py](tests/moe/test_unified_moe_cutlass.py)
- [tests/moe/test_unified_moe_fp8.py](tests/moe/test_unified_moe_fp8.py)
- [tests/moe/test_unified_moe_fuzz.py](tests/moe/test_unified_moe_fuzz.py)
- [tests/moe_ep/test_sm90_push_fp8_gemm_contract.py](tests/moe_ep/test_sm90_push_fp8_gemm_contract.py)
- [tests/moe_ep/test_sm90_push_fp8_kernel.py](tests/moe_ep/test_sm90_push_fp8_kernel.py)

</details>



This page provides an architectural overview of FlashInfer's matrix multiplication (GEMM) operations, Mixture of Experts (MoE) kernel integration, quantization frameworks, backend dispatch systems, and router/tiny GEMM kernels. FlashInfer supports high-performance matrix operations across FP16, BF16, FP8, and FP4 data types for GPU architectures ranging from Ampere (SM80) to Hopper (SM90) and Blackwell (SM100/120).

As a parent page, this document summarizes the core components and links to detailed child pages for each sub-topic.

---

## System Architecture Overview

The following diagram bridges natural language functional concepts to code entity spaces within the codebase, illustrating how high-level APIs interface with backend dispatchers, autotuners, and execution runners.

**Diagram 1: Matrix Operations and Quantization Code Entity Map**
```mermaid
graph TB
    subgraph "PythonAPI_Layer"
        mm_bf16["mm_bf16<br/>flashinfer/gemm/gemm_base.py:45"]
        mm_fp8["mm_fp8<br/>flashinfer/gemm/gemm_base.py:47"]
        mm_fp4["mm_fp4<br/>flashinfer/gemm/gemm_base.py:46"]
        MoELayer["MoELayer<br/>flashinfer/fused_moe/layer.py"]
    end
    
    subgraph "Backend_Dispatch_and_Tuning"
        determine_gemm_backend["determine_gemm_backend<br/>flashinfer/gemm/gemm_base.py:158"]
        AutoTuner["AutoTuner<br/>flashinfer/autotuner/autotuner.py"]
    end
    
    subgraph "Execution_Runners_and_Backends"
        TrtllmGenBatchedGemmRunner["TrtllmGenBatchedGemmRunner<br/>csrc/trtllm_batched_gemm_runner.cu"]
        CuteDslFusedMoERunner["CuteDslFusedMoERunner<br/>flashinfer/fused_moe/runners.py"]
        CutlassFusedMoE["cutlass_fused_moe<br/>flashinfer/fused_moe/core.py:169"]
    end
    
    mm_bf16 --> determine_gemm_backend
    mm_fp8 --> determine_gemm_backend
    mm_fp4 --> determine_gemm_backend
    MoELayer --> AutoTuner
    determine_gemm_backend --> TrtllmGenBatchedGemmRunner
    AutoTuner --> CuteDslFusedMoERunner
    AutoTuner --> CutlassFusedMoE
```
Sources: [flashinfer/gemm/gemm_base.py:45-158](), [flashinfer/fused_moe/__init__.py:93](), [flashinfer/fused_moe/core.py:169]()

---

## 4.1 GEMM Operations and Backend Dispatch

FlashInfer exposes a comprehensive set of dense and batched matrix multiplication entry points in `flashinfer.gemm` (`[flashinfer/gemm/gemm_base.py:32-49]()`). These include standard precision functions (`mm_bf16`, `bmm_bf16`) as well as quantized variants (`mm_fp8`, `bmm_fp8`, `mm_fp4`, `mm_mxfp8`) (`[flashinfer/gemm/gemm_base.py:37-49]()`). 

Backend selection is handled automatically via `determine_gemm_backend()` (`[flashinfer/gemm/gemm_base.py:158]()`), which inspects hardware capabilities (Ampere SM80, Hopper SM90, Blackwell SM100/SM120) and tensor dimensions. Depending on heuristics, execution is dispatched to CUTLASS, cuDNN, TGV, cuBLASLt, cuTile, or CuTe DSL custom kernels.

For complete details on the GEMM API signatures, heuristic dispatch rules, and JIT/DSL compiler integration, see [GEMM Operations and Backend Dispatch](#4.1).

Sources: [flashinfer/gemm/gemm_base.py:32-158]()

---

## 4.2 Fused Mixture of Experts (MoE)

The Mixture of Experts (MoE) subsystem provides optimized, end-to-end fused execution for sparse transformer models. It combines token routing (supporting algorithms such as DeepSeekV3, Llama4, and MiniMax2), weight permutation, scale factor layout conversion, and expert GEMMs into a unified layer abstraction (`[flashinfer/fused_moe/__init__.py:93]`, `[flashinfer/fused_moe/api.py:102-122]()`).

To maximize hardware utilization, MoE kernels leverage specialized weight shuffling primitives and dispatch execution across CUTLASS, TensorRT-LLM, CuTe-DSL, and cuTile backends depending on the target architecture.

The following diagram maps the configuration and tensor packaging abstractions to their code definitions:

**Diagram 2: Fused MoE Configuration and Packaging Hierarchy**
```mermaid
graph LR
    subgraph "Configuration_Dataclasses"
        MoEConfig["MoEConfig<br/>flashinfer/fused_moe/api.py:104"]
        RoutingConfig["RoutingConfig<br/>flashinfer/fused_moe/api.py:105"]
        QuantConfig["QuantConfig<br/>flashinfer/fused_moe/api.py:152"]
    end
    
    subgraph "Runtime_Packs"
        MoEActivationPack["MoEActivationPack<br/>flashinfer/fused_moe/api.py:103"]
        MoEWeightPack["MoEWeightPack<br/>flashinfer/fused_moe/api.py:105"]
    end
    
    subgraph "Layer_API"
        MoELayer["MoELayer<br/>flashinfer/fused_moe/layer.py"]
    end
    
    MoEConfig --> RoutingConfig
    MoEConfig --> QuantConfig
    MoEActivationPack --> MoELayer
    MoEWeightPack --> MoELayer
    MoEConfig --> MoELayer
```
Sources: [flashinfer/fused_moe/api.py:102-152](), [flashinfer/fused_moe/__init__.py:93]()

For full documentation on routing strategies, fused GEMM stages, weight shuffling layouts, and the unified `MoELayer` API, see [Fused Mixture of Experts (MoE)](#4.2).

Sources: [flashinfer/fused_moe/__init__.py:93](), [flashinfer/fused_moe/api.py:102-152]()

---

## 4.3 FP4 and FP8 Quantization

FlashInfer implements advanced sub-byte and low-precision quantization formats designed for Tensor Core acceleration on Hopper and Blackwell architectures. Supported formats include NVFP4, MXFP4, MXFP8, and standard FP8 (E4M3/E5M2) with block-level scaling (`[flashinfer/fused_moe/api.py:82-99]()`).

The quantization infrastructure handles scale factor creation, block layout conversions, and memory reordering. CuTe DSL quantization utilities and helper functions ensure data is properly formatted for low-latency quantized GEMM execution.

For detailed information on quantization data types, scale factor layouts, block-scaling mechanics, and CuTe DSL utilities, see [FP4 and FP8 Quantization](#4.3).

Sources: [flashinfer/fused_moe/api.py:82-99]()

---

## 4.4 TensorRT-LLM Integration

FlashInfer integrates tightly with TensorRT-LLM to consume pre-compiled, highly optimized cubin artifacts for attention, MoE, batched GEMM, and multi-GPU communication (`[benchmarks/README.md:52-68]()`). 

Execution is orchestrated via specialized runners such as `TrtllmGenBatchedGemmRunner` (`[csrc/trtllm_batched_gemm_runner.cu:86-133]()`), which manage workspace buffers, heuristic querying, and kernel launch parameters. Artifact loading is handled dynamically through the `cubin_loader` subsystem (`[flashinfer/jit/cubin_loader.py:1-50]()`).

For comprehensive details on TRT-LLM backend integration, runner classes, and artifact management, see [TensorRT-LLM Integration](#4.4).

Sources: [benchmarks/README.md:52-68](), [csrc/trtllm_batched_gemm_runner.cu:86-133](), [flashinfer/jit/cubin_loader.py:1-50]()

---

## 4.5 Grouped and Groupwise Matrix Multiplication

Grouped matrix multiplication handles variable-length token batches and MoE expert GEMMs where each segment in a batch may have distinct M, N, or K dimensions (`[benchmarks/README.md:52-56]()`). 

FlashInfer provides `SegmentGEMMWrapper` along with `grouped_mm` APIs to coordinate multi-segment GEMM execution. Backend dispatch routes these requests to cuDNN, CUTLASS, or CuTe grouped execution engines based on input contiguity and shape properties.

For complete documentation on grouped GEMM APIs, segment descriptors, and execution wrappers, see [Grouped and Groupwise Matrix Multiplication](#4.5).

Sources: [benchmarks/README.md:52-56]()

---

## 4.6 Router GEMM and Tiny GEMM Kernels

FlashInfer provides specialized router GEMM utilities and tiny GEMM kernels (such as `tinygemm2` with `wgmma` and `tcgen05` variants) defined in `flashinfer/gemm/routergemm.py` (`[flashinfer/gemm/gemm_base.py:125]`). These kernels optimize low-latency operations like DeepSeekV3 fused routing and expert selection.

For details on router GEMM implementation, tiny GEMM variants, and integration into MoE routing pipelines, see [Router GEMM and Tiny GEMM Kernels](#4.6).

Sources: [flashinfer/gemm/gemm_base.py:125]()

---

