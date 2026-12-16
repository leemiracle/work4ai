<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 8 MoE and DeepSeek Models · fetched 2026-11-19 -->

# MoE and DeepSeek Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/sglang/kernels/ops/attention/dsv4/attn_metadata_kernels.py](python/sglang/kernels/ops/attention/dsv4/attn_metadata_kernels.py)
- [python/sglang/kernels/ops/attention/dsv4/sparse_prefill_kernels.py](python/sglang/kernels/ops/attention/dsv4/sparse_prefill_kernels.py)
- [python/sglang/kernels/ops/kvcache/__init__.py](python/sglang/kernels/ops/kvcache/__init__.py)
- [python/sglang/kernels/ops/kvcache/dsv41_window_layout.py](python/sglang/kernels/ops/kvcache/dsv41_window_layout.py)
- [python/sglang/srt/arg_groups/deepseek_v4_hook.py](python/sglang/srt/arg_groups/deepseek_v4_hook.py)
- [python/sglang/srt/layers/attention/deepseek_v4_backend.py](python/sglang/srt/layers/attention/deepseek_v4_backend.py)
- [python/sglang/srt/layers/attention/deepseek_v4_backend_hip_radix.py](python/sglang/srt/layers/attention/deepseek_v4_backend_hip_radix.py)
- [python/sglang/srt/layers/attention/dsv4/compressor.py](python/sglang/srt/layers/attention/dsv4/compressor.py)
- [python/sglang/srt/layers/attention/dsv4/compressor_v2.py](python/sglang/srt/layers/attention/dsv4/compressor_v2.py)
- [python/sglang/srt/layers/attention/dsv4/sparse_prefill_utils.py](python/sglang/srt/layers/attention/dsv4/sparse_prefill_utils.py)
- [python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py](python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py)
- [python/sglang/srt/mem_cache/dsv41_request_window.py](python/sglang/srt/mem_cache/dsv41_request_window.py)
- [python/sglang/srt/mem_cache/kv_cache_configurator.py](python/sglang/srt/mem_cache/kv_cache_configurator.py)
- [python/sglang/srt/mem_cache/memory_pool.py](python/sglang/srt/mem_cache/memory_pool.py)
- [python/sglang/srt/model_executor/encoder_swa_replay.py](python/sglang/srt/model_executor/encoder_swa_replay.py)
- [python/sglang/srt/model_executor/model_runner_components/kv_pool_runtime.py](python/sglang/srt/model_executor/model_runner_components/kv_pool_runtime.py)
- [python/sglang/srt/model_executor/pool_configurator.py](python/sglang/srt/model_executor/pool_configurator.py)
- [python/sglang/srt/models/deepseek_v4.py](python/sglang/srt/models/deepseek_v4.py)
- [test/manual/test_dsv41_ragged_prefill.py](test/manual/test_dsv41_ragged_prefill.py)
- [test/registered/attention/unittests/dsv4/test_deepseek_v4.py](test/registered/attention/unittests/dsv4/test_deepseek_v4.py)
- [test/registered/kernels/ops/attention/test_combine_topk_swa_indices.py](test/registered/kernels/ops/attention/test_combine_topk_swa_indices.py)
- [test/registered/kernels/ops/attention/test_dsv41_shared_prefill_kv.py](test/registered/kernels/ops/attention/test_dsv41_shared_prefill_kv.py)
- [test/registered/kernels/ops/attention/test_q8kv8_sparse_prefill_backend.py](test/registered/kernels/ops/attention/test_q8kv8_sparse_prefill_backend.py)
- [test/registered/kernels/ops/attention/test_sparse_mla_q8kv8_prefill_sm90.py](test/registered/kernels/ops/attention/test_sparse_mla_q8kv8_prefill_sm90.py)
- [test/registered/kernels/ops/kvcache/test_dsv41_request_window_copy.py](test/registered/kernels/ops/kvcache/test_dsv41_request_window_copy.py)
- [test/registered/unit/layers/attention/test_dsv4_cutedsl_h16_dispatch.py](test/registered/unit/layers/attention/test_dsv4_cutedsl_h16_dispatch.py)
- [test/registered/unit/layers/test_dsv41_late_layer_tail_readers.py](test/registered/unit/layers/test_dsv41_late_layer_tail_readers.py)
- [test/registered/unit/mem_cache/test_dsv4_compressed_pools.py](test/registered/unit/mem_cache/test_dsv4_compressed_pools.py)
- [test/registered/unit/model_executor/test_encoder_swa_replay.py](test/registered/unit/model_executor/test_encoder_swa_replay.py)
- [test/registered/unit/model_executor/test_kv_canary_headroom.py](test/registered/unit/model_executor/test_kv_canary_headroom.py)
- [test/registered/unit/model_executor/test_pool_configurator.py](test/registered/unit/model_executor/test_pool_configurator.py)

</details>



## Purpose and scope

This parent page provides a high-level map of SGLang’s Mixture-of-Experts (MoE) architecture and DeepSeek-specific model implementations. It connects the model's MoE layers, DeepSeek-specific attention and cache components, expert routing mechanisms, and optimization strategies, while detailed low-level implementations are delegated to the child pages. The DeepSeek-V4 model module integrates `FusedMoE`, MoE utilities, DeepSeek attention backends, and DeepSeek-specific transport helpers [python/sglang/srt/models/deepseek_v4.py:68-77](), [python/sglang/srt/models/deepseek_v4.py:109-115](), [python/sglang/srt/models/deepseek_v4.py:180-183]().

For deep technical details, see:
- [MoE Layer Architecture](#8.1)
- [DeepSeek Architecture and MLA](#8.2)
- [Expert Routing and Token Dispatch](#8.3)
- [MoE Quantization and Optimization](#8.4)

Sources: `python/sglang/srt/models/deepseek_v4.py:68-77`, `python/sglang/srt/models/deepseek_v4.py:109-115`, `python/sglang/srt/models/deepseek_v4.py:180-183`

---

## MoE Layer Architecture

In the DeepSeek-V4 model architecture, `FusedMoE` serves as the primary model-level MoE component [python/sglang/srt/models/deepseek_v4.py:110](). It interacts with `get_moe_a2a_backend` and shared expert utilities to manage expert computations across distributed ranks [python/sglang/srt/models/deepseek_v4.py:109-115](). Additionally, `OverlappedMoeTransport` is utilized to overlap communication and compute during expert execution [python/sglang/srt/models/deepseek_v4.py:185-186]().

The codebase separates expert computation, kernel selection, and model-level integration. For details on `FusedMoE` implementations, MoE runner backends, expert computation kernels, and FlashInfer/TrtLLM MoE integration, see [MoE Layer Architecture](#8.1).

### MoE Model and Dispatch Mapping

```mermaid
graph TD
    Model["DeepSeekV4 python/sglang/srt/models/deepseek_v4.py"] --> FusedMoE["FusedMoE python/sglang/srt/layers/moe/fused_moe_triton.py"]
    Model --> Transport["OverlappedMoeTransport python/sglang/srt/models/deepseek_common/moe_transport.py"]
    FusedMoE --> A2A["get_moe_a2a_backend python/sglang/srt/layers/moe/__init__.py"]
    FusedMoE --> Shared["get_num_fused_shared_experts python/sglang/srt/layers/moe/utils.py"]
```

Sources: `python/sglang/srt/models/deepseek_v4.py:109-115`, `python/sglang/srt/models/deepseek_v4.py:185-186`

---

## DeepSeek Architecture and MLA

DeepSeek models incorporate advanced attention mechanisms such as Multi-head Latent Attention (MLA) and sparse indexing strategies. The DeepSeek-V4 model relies on `DSV4Metadata`, `Compressor`, and `DeepseekV4AttnBackend` to coordinate attention execution [python/sglang/srt/models/deepseek_v4.py:68-77](), [python/sglang/srt/layers/attention/deepseek_v4_backend.py:60-89](). KV cache management is backed by `DeepSeekV4TokenToKVPool`, which handles specialized memory layouts for compressed and paged states [python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:50-55](), [python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:68]().

For comprehensive documentation on DeepSeek-V2/V3/V4 architectures, MLA, indexers (DSA/DSV4), and NSA attention, see [DeepSeek Architecture and MLA](#8.2).

### DeepSeek Attention and Caching Mappings

```mermaid
graph TD
    Model["DeepSeekV4 python/sglang/srt/models/deepseek_v4.py"] --> Backend["DeepseekV4AttnBackend python/sglang/srt/layers/attention/deepseek_v4_backend.py"]
    Model --> Comp["Compressor python/sglang/srt/layers/attention/dsv4/compressor.py"]
    Backend --> Pool["DeepSeekV4TokenToKVPool python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py"]
    Backend --> Cache["SparsePrefillChunkCache python/sglang/srt/layers/attention/dsv4/sparse_prefill_utils.py"]
```

Sources: `python/sglang/srt/models/deepseek_v4.py:68-77`, `python/sglang/srt/layers/attention/deepseek_v4_backend.py:60-89`, `python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:68`

---

## Expert Routing and Token Dispatch

Token dispatch and expert routing coordinate how tokens are assigned to sparse experts across distributed processes. The DeepSeek-V4 implementation integrates expert distribution recorders via `get_global_expert_distribution_recorder` and relies on all-to-all backends for token exchange [python/sglang/srt/models/deepseek_v4.py:57-58](), [python/sglang/srt/models/deepseek_v4.py:109](). 

For details on TopK routing algorithms, token dispatch mechanisms, hierarchical expert selection, and Expert Parallelism Load Balancer (EPLB), see [Expert Routing and Token Dispatch](#8.3).

Sources: `python/sglang/srt/models/deepseek_v4.py:57-58`, `python/sglang/srt/models/deepseek_v4.py:109-115`

---

## MoE Quantization and Optimization

MoE models demand specialized quantization schemes and kernel optimizations to maintain high throughput. DeepSeek-V4 integrates FP8 configuration classes (`Fp8Config`, `Fp8LinearMethod`), MXFP8 quantization utilities, and DeepGEMM scaling components (`DEEPGEMM_SCALE_UE8M0`) [python/sglang/srt/models/deepseek_v4.py:90-98](), [python/sglang/srt/models/deepseek_v4.py:116-125](). These components couple low-precision weight loading with specialized high-performance GEMM wrappers.

For details on MoE-specific quantization, DeepGEMM and CUTLASS kernels, mega-MoE structures, and two-batch overlap techniques, see [MoE Quantization and Optimization](#8.4).

Sources: `python/sglang/srt/models/deepseek_v4.py:90-98`, `python/sglang/srt/models/deepseek_v4.py:116-125`, `python/sglang/srt/models/deepseek_v4.py:180-183`

---

