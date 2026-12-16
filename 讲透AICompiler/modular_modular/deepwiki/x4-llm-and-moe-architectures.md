<!-- source: DeepWiki mcp.deepwiki.com · repo modular/modular · extra page LLM and MoE Architectures · fetched 2026-11-17 -->

# LLM and MoE Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [max/kernels/benchmarks/gpu/linalg/bench_router_gate_prefill_sm100.mojo](max/kernels/benchmarks/gpu/linalg/bench_router_gate_prefill_sm100.mojo)
- [max/kernels/benchmarks/gpu/linalg/bench_router_gemv_sm100.mojo](max/kernels/benchmarks/gpu/linalg/bench_router_gemv_sm100.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_moe_create_indices_prefill.mojo](max/kernels/benchmarks/gpu/nn/bench_moe_create_indices_prefill.mojo)
- [max/kernels/benchmarks/gpu/nn/bench_moe_glue_chain.mojo](max/kernels/benchmarks/gpu/nn/bench_moe_glue_chain.mojo)
- [max/kernels/src/nn/moe.mojo](max/kernels/src/nn/moe.mojo)
- [max/kernels/src/nn/moe_indices_packed.mojo](max/kernels/src/nn/moe_indices_packed.mojo)
- [max/kernels/src/nn/routed_rows_finalize.mojo](max/kernels/src/nn/routed_rows_finalize.mojo)
- [max/kernels/src/nn/sampling/dspark_draft.mojo](max/kernels/src/nn/sampling/dspark_draft.mojo)
- [max/kernels/test/gpu/fuzz/fuzz_moe_router.mojo](max/kernels/test/gpu/fuzz/fuzz_moe_router.mojo)
- [max/kernels/test/gpu/linalg/test_router_gate_mixed_gemv_amd.mojo](max/kernels/test/gpu/linalg/test_router_gate_mixed_gemv_amd.mojo)
- [max/kernels/test/gpu/linalg/test_router_gate_mixed_gemv_sm100.mojo](max/kernels/test/gpu/linalg/test_router_gate_mixed_gemv_sm100.mojo)
- [max/kernels/test/gpu/nn/test_moe_gather_quantize.mojo](max/kernels/test/gpu/nn/test_moe_gather_quantize.mojo)
- [max/kernels/test/gpu/nn/test_moe_indices.mojo](max/kernels/test/gpu/nn/test_moe_indices.mojo)
- [max/kernels/test/gpu/nn/test_moe_routing_packed.mojo](max/kernels/test/gpu/nn/test_moe_routing_packed.mojo)
- [max/kernels/test/gpu/nn/test_moe_routing_pdl.mojo](max/kernels/test/gpu/nn/test_moe_routing_pdl.mojo)
- [max/kernels/test/gpu/nn/test_warp_bitonic_sort.mojo](max/kernels/test/gpu/nn/test_warp_bitonic_sort.mojo)
- [max/python/max/pipelines/architectures/deepseekV2/model.py](max/python/max/pipelines/architectures/deepseekV2/model.py)
- [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py](max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py)
- [max/python/max/pipelines/architectures/deepseekV3/model.py](max/python/max/pipelines/architectures/deepseekV3/model.py)
- [max/python/max/pipelines/architectures/deepseekV3/model_config.py](max/python/max/pipelines/architectures/deepseekV3/model_config.py)
- [max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py](max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py)
- [max/python/max/pipelines/architectures/deepseekV3_2/layers/indexer.py](max/python/max/pipelines/architectures/deepseekV3_2/layers/indexer.py)
- [max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py](max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py)
- [max/python/max/pipelines/architectures/deepseekV3_2/model.py](max/python/max/pipelines/architectures/deepseekV3_2/model.py)
- [max/python/max/pipelines/architectures/deepseekV3_2/model_config.py](max/python/max/pipelines/architectures/deepseekV3_2/model_config.py)
- [max/python/max/pipelines/architectures/deepseekV3_2_modulev3/layers/indexer.py](max/python/max/pipelines/architectures/deepseekV3_2_modulev3/layers/indexer.py)
- [max/python/max/pipelines/architectures/deepseekV3_2_nextn/deepseekV3_2_nextn.py](max/python/max/pipelines/architectures/deepseekV3_2_nextn/deepseekV3_2_nextn.py)
- [max/python/max/pipelines/architectures/deepseekV3_nextn/deepseekV3_nextn.py](max/python/max/pipelines/architectures/deepseekV3_nextn/deepseekV3_nextn.py)
- [max/python/max/pipelines/architectures/deepseekV3_nextn/model.py](max/python/max/pipelines/architectures/deepseekV3_nextn/model.py)
- [max/python/max/pipelines/architectures/deepseekV41/deepseekV41.py](max/python/max/pipelines/architectures/deepseekV41/deepseekV41.py)
- [max/python/max/pipelines/architectures/deepseekV41/dspark_drafter.py](max/python/max/pipelines/architectures/deepseekV41/dspark_drafter.py)
- [max/python/max/pipelines/architectures/deepseekV41/kv_leaves.py](max/python/max/pipelines/architectures/deepseekV41/kv_leaves.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/__init__.py](max/python/max/pipelines/architectures/deepseekV41/layers/__init__.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/attention.py](max/python/max/pipelines/architectures/deepseekV41/layers/attention.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/compressor.py](max/python/max/pipelines/architectures/deepseekV41/layers/compressor.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/csa2.py](max/python/max/pipelines/architectures/deepseekV41/layers/csa2.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/dspark.py](max/python/max/pipelines/architectures/deepseekV41/layers/dspark.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/dspark_moe.py](max/python/max/pipelines/architectures/deepseekV41/layers/dspark_moe.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/hyper_connection.py](max/python/max/pipelines/architectures/deepseekV41/layers/hyper_connection.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/indexer.py](max/python/max/pipelines/architectures/deepseekV41/layers/indexer.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/moe.py](max/python/max/pipelines/architectures/deepseekV41/layers/moe.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/mxfp8_matmul.py](max/python/max/pipelines/architectures/deepseekV41/layers/mxfp8_matmul.py)
- [max/python/max/pipelines/architectures/deepseekV41/layers/query.py](max/python/max/pipelines/architectures/deepseekV41/layers/query.py)
- [max/python/max/pipelines/architectures/deepseekV41/model.py](max/python/max/pipelines/architectures/deepseekV41/model.py)
- [max/python/max/pipelines/architectures/deepseekV41/model_config.py](max/python/max/pipelines/architectures/deepseekV41/model_config.py)
- [max/python/max/pipelines/architectures/deepseekV41/spec_adapters.py](max/python/max/pipelines/architectures/deepseekV41/spec_adapters.py)
- [max/python/max/pipelines/architectures/deepseekV41/weight_adapters.py](max/python/max/pipelines/architectures/deepseekV41/weight_adapters.py)
- [max/python/max/pipelines/architectures/dflash2_qwen3_5/arch.py](max/python/max/pipelines/architectures/dflash2_qwen3_5/arch.py)
- [max/python/max/pipelines/architectures/dflash2_qwen3_5/model.py](max/python/max/pipelines/architectures/dflash2_qwen3_5/model.py)
- [max/python/max/pipelines/architectures/glm5_1/model_config.py](max/python/max/pipelines/architectures/glm5_1/model_config.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/kimi_k3.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/kimi_k3.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/amd_w4a8_validation.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/amd_w4a8_validation.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/attn_residual.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/attn_residual.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/decoder_layer.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/decoder_layer.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/mla_attention.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/mla_attention.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/mlp.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/mlp.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/moe_latent.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/moe_latent.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/moe_router.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/moe_router.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/tensor_parallel.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/layers/tensor_parallel.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/model_config.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/scripts/verify_full_depth.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/scripts/verify_full_depth.py)
- [max/python/max/pipelines/architectures/kimi_k3_modulev3/weight_adapters.py](max/python/max/pipelines/architectures/kimi_k3_modulev3/weight_adapters.py)
- [max/python/max/pipelines/architectures/mtp_qwen3_5/arch.py](max/python/max/pipelines/architectures/mtp_qwen3_5/arch.py)
- [max/python/max/pipelines/architectures/mtp_qwen3_5/model.py](max/python/max/pipelines/architectures/mtp_qwen3_5/model.py)
- [max/python/max/pipelines/architectures/qwen2_5vl/nn/visual_transformer.py](max/python/max/pipelines/architectures/qwen2_5vl/nn/visual_transformer.py)
- [max/python/max/pipelines/architectures/qwen3_5/arch.py](max/python/max/pipelines/architectures/qwen3_5/arch.py)
- [max/python/max/pipelines/architectures/qwen3_5/batch_processor.py](max/python/max/pipelines/architectures/qwen3_5/batch_processor.py)
- [max/python/max/pipelines/architectures/qwen3_5/layers/attention.py](max/python/max/pipelines/architectures/qwen3_5/layers/attention.py)
- [max/python/max/pipelines/architectures/qwen3_5/layers/gated_deltanet.py](max/python/max/pipelines/architectures/qwen3_5/layers/gated_deltanet.py)
- [max/python/max/pipelines/architectures/qwen3_5/layers/visual_transformer.py](max/python/max/pipelines/architectures/qwen3_5/layers/visual_transformer.py)
- [max/python/max/pipelines/architectures/qwen3_5/model.py](max/python/max/pipelines/architectures/qwen3_5/model.py)
- [max/python/max/pipelines/architectures/qwen3_5/model_config.py](max/python/max/pipelines/architectures/qwen3_5/model_config.py)
- [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py](max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py)
- [max/python/max/pipelines/architectures/qwen3_5/state_cache.py](max/python/max/pipelines/architectures/qwen3_5/state_cache.py)
- [max/python/max/pipelines/architectures/qwen3_5/vision_packing.py](max/python/max/pipelines/architectures/qwen3_5/vision_packing.py)
- [max/python/max/pipelines/architectures/qwen3_5/weight_adapters.py](max/python/max/pipelines/architectures/qwen3_5/weight_adapters.py)
- [max/python/max/pipelines/architectures/qwen3vl_moe/nn/data_processing.py](max/python/max/pipelines/architectures/qwen3vl_moe/nn/data_processing.py)
- [max/python/max/pipelines/architectures/qwen3vl_moe/nn/visual_transformer.py](max/python/max/pipelines/architectures/qwen3vl_moe/nn/visual_transformer.py)
- [max/tests/integration/architectures/deepseekV3_2/test_indexer.py](max/tests/integration/architectures/deepseekV3_2/test_indexer.py)
- [max/tests/integration/architectures/deepseekV3_2/test_mla_sparse_decode_graph_gpu.py](max/tests/integration/architectures/deepseekV3_2/test_mla_sparse_decode_graph_gpu.py)
- [max/tests/integration/architectures/deepseekV41/BUILD.bazel](max/tests/integration/architectures/deepseekV41/BUILD.bazel)
- [max/tests/integration/architectures/deepseekV41/bench_prefill_glue.py](max/tests/integration/architectures/deepseekV41/bench_prefill_glue.py)
- [max/tests/integration/architectures/deepseekV41/prefill_glue_cases.py](max/tests/integration/architectures/deepseekV41/prefill_glue_cases.py)
- [max/tests/integration/architectures/deepseekV41/test_arch_registration.py](max/tests/integration/architectures/deepseekV41/test_arch_registration.py)
- [max/tests/integration/architectures/deepseekV41/test_dspark_draft_block.py](max/tests/integration/architectures/deepseekV41/test_dspark_draft_block.py)
- [max/tests/integration/architectures/deepseekV41/test_dspark_engram_lookback_overlap.py](max/tests/integration/architectures/deepseekV41/test_dspark_engram_lookback_overlap.py)
- [max/tests/integration/architectures/deepseekV41/test_dspark_graph_construction.py](max/tests/integration/architectures/deepseekV41/test_dspark_graph_construction.py)
- [max/tests/integration/architectures/deepseekV41/test_dspark_replica_head_gpu.py](max/tests/integration/architectures/deepseekV41/test_dspark_replica_head_gpu.py)
- [max/tests/integration/architectures/deepseekV41/test_kv_leaves.py](max/tests/integration/architectures/deepseekV41/test_kv_leaves.py)
- [max/tests/integration/architectures/deepseekV41/test_mhc_mxfp8_gpu.py](max/tests/integration/architectures/deepseekV41/test_mhc_mxfp8_gpu.py)
- [max/tests/integration/architectures/deepseekV41/test_mxfp4_experts_gpu.py](max/tests/integration/architectures/deepseekV41/test_mxfp4_experts_gpu.py)
- [max/tests/integration/architectures/deepseekV41/test_mxfp8_matmul_op_gpu.py](max/tests/integration/architectures/deepseekV41/test_mxfp8_matmul_op_gpu.py)
- [max/tests/integration/architectures/deepseekV41/test_prefill_glue_gpu.py](max/tests/integration/architectures/deepseekV41/test_prefill_glue_gpu.py)
- [max/tests/integration/architectures/deepseekV41/test_query_fused_norm_quant_gpu.py](max/tests/integration/architectures/deepseekV41/test_query_fused_norm_quant_gpu.py)
- [max/tests/integration/architectures/deepseekV41/test_replay_dspark.py](max/tests/integration/architectures/deepseekV41/test_replay_dspark.py)
- [max/tests/integration/architectures/deepseekV41/test_routed_expert_format.py](max/tests/integration/architectures/deepseekV41/test_routed_expert_format.py)
- [max/tests/integration/architectures/deepseekV41/test_swa_floor.py](max/tests/integration/architectures/deepseekV41/test_swa_floor.py)
- [max/tests/integration/architectures/deepseekV41/test_weight_adapters.py](max/tests/integration/architectures/deepseekV41/test_weight_adapters.py)
- [max/tests/integration/architectures/glm5_1/test_indexer.py](max/tests/integration/architectures/glm5_1/test_indexer.py)
- [max/tests/integration/architectures/glm5_1/torch_reference/modeling_glm.py](max/tests/integration/architectures/glm5_1/torch_reference/modeling_glm.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/BUILD.bazel](max/tests/integration/architectures/kimi_k3_modulev3/BUILD.bazel)
- [max/tests/integration/architectures/kimi_k3_modulev3/_tp_model_test_utils.py](max/tests/integration/architectures/kimi_k3_modulev3/_tp_model_test_utils.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_attn_residual.py](max/tests/integration/architectures/kimi_k3_modulev3/test_attn_residual.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_decoder_layer_mla_ragged.py](max/tests/integration/architectures/kimi_k3_modulev3/test_decoder_layer_mla_ragged.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_ep_decoder_layer.py](max/tests/integration/architectures/kimi_k3_modulev3/test_ep_decoder_layer.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_kda_attention_parity.py](max/tests/integration/architectures/kimi_k3_modulev3/test_kda_attention_parity.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_kda_attention_parity_original_gate.py](max/tests/integration/architectures/kimi_k3_modulev3/test_kda_attention_parity_original_gate.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_mla_attention.py](max/tests/integration/architectures/kimi_k3_modulev3/test_mla_attention.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_mla_attention_ragged.py](max/tests/integration/architectures/kimi_k3_modulev3/test_mla_attention_ragged.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_mlp.py](max/tests/integration/architectures/kimi_k3_modulev3/test_mlp.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_model_config.py](max/tests/integration/architectures/kimi_k3_modulev3/test_model_config.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_model_kda_shared_pool.py](max/tests/integration/architectures/kimi_k3_modulev3/test_model_kda_shared_pool.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_model_mla_ragged.py](max/tests/integration/architectures/kimi_k3_modulev3/test_model_mla_ragged.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_moe_gather_quantize_wiring.py](max/tests/integration/architectures/kimi_k3_modulev3/test_moe_gather_quantize_wiring.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_moe_latent_megaffn_gpu.py](max/tests/integration/architectures/kimi_k3_modulev3/test_moe_latent_megaffn_gpu.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_moe_latent_mxfp4_gpu.py](max/tests/integration/architectures/kimi_k3_modulev3/test_moe_latent_mxfp4_gpu.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_moe_router.py](max/tests/integration/architectures/kimi_k3_modulev3/test_moe_router.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_tp_attention.py](max/tests/integration/architectures/kimi_k3_modulev3/test_tp_attention.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_tp_attn_residual.py](max/tests/integration/architectures/kimi_k3_modulev3/test_tp_attn_residual.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_tp_decoder_layer.py](max/tests/integration/architectures/kimi_k3_modulev3/test_tp_decoder_layer.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_tp_lazy_load.py](max/tests/integration/architectures/kimi_k3_modulev3/test_tp_lazy_load.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_tp_mlp_moe.py](max/tests/integration/architectures/kimi_k3_modulev3/test_tp_mlp_moe.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_tp_model.py](max/tests/integration/architectures/kimi_k3_modulev3/test_tp_model.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_weight_adapters.py](max/tests/integration/architectures/kimi_k3_modulev3/test_weight_adapters.py)
- [max/tests/integration/architectures/qwen3_5/BUILD.bazel](max/tests/integration/architectures/qwen3_5/BUILD.bazel)
- [max/tests/integration/architectures/qwen3_5/test_config_init.py](max/tests/integration/architectures/qwen3_5/test_config_init.py)
- [max/tests/integration/architectures/qwen3_5/test_gdn_prefill_routing.py](max/tests/integration/architectures/qwen3_5/test_gdn_prefill_routing.py)
- [max/tests/integration/architectures/qwen3_5/test_mixed_step_chunk.py](max/tests/integration/architectures/qwen3_5/test_mixed_step_chunk.py)
- [max/tests/integration/architectures/qwen3_5/test_mrope.py](max/tests/integration/architectures/qwen3_5/test_mrope.py)
- [max/tests/integration/architectures/qwen3_5/test_tokenizer.py](max/tests/integration/architectures/qwen3_5/test_tokenizer.py)
- [max/tests/integration/architectures/qwen3_5/test_vision_cache.py](max/tests/integration/architectures/qwen3_5/test_vision_cache.py)
- [max/tests/integration/architectures/qwen3_5/test_vision_clip_graph.py](max/tests/integration/architectures/qwen3_5/test_vision_clip_graph.py)
- [max/tests/integration/nn/test_moe_router_fused_scores_gpu.py](max/tests/integration/nn/test_moe_router_fused_scores_gpu.py)
- [max/tests/integration/nn/test_moe_routing_packed_gpu.py](max/tests/integration/nn/test_moe_routing_packed_gpu.py)
- [max/tests/integration/nn/test_routed_rows_norm_gpu.py](max/tests/integration/nn/test_routed_rows_norm_gpu.py)
- [max/tests/integration/nn/test_router_gate_mixed_gemv_gpu.py](max/tests/integration/nn/test_router_gate_mixed_gemv_gpu.py)

</details>



This page covers the technical implementation of Large Language Models (LLMs) and Mixture-of-Experts (MoE) architectures within the MAX AI platform. It details model pipelines, weight adapters, state management for hybrid architectures (e.g., linear attention and full attention), and specialized layers such as Multi-Latent Attention (MLA), Expert Parallelism (EP) communication, sparse latent attention, gated delta networks, and quantized grouped matrix multiplication.

---

## 1. Architecture Family Mapping (Natural Language Space to Code Entity Space)

The MAX engine implements modern transformer variants, hybrid state-space models, and sparse mixture-of-experts architectures through modular pipeline and graph construction classes. The mapping from conversational model families to underlying MAX code entities is structured as follows.

### Diagram: Architecture Family Mapping to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DeepSeek[""DeepSeek V3 / V3.2 / V4.1""]
        Qwen[""Qwen 3.5 Hybrid / DeltaNet""]
        Kimi[""Kimi K3 / K2.5 Multimodal MoE""]
        Llama[""Llama 3 / Standard Transformers""]
    end

    subgraph "CodeEntitySpace"
        DS_Mod[""max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:DeepseekV3""]
        DS_V2[""max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:DeepseekV3_2""]
        QW_Mod[""max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:Qwen3_5FullAttentionBlock""]
        DN_Mod[""max/python/max/pipelines/architectures/qwen3_5/layers/gated_deltanet.py:GatedDeltaNet""]
        KM_Mod[""max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py:KimiK3ModelConfig""]
        LL_Mod[""max/python/max/pipelines/architectures/deepseekV3/model.py:DeepseekV3Model""]
    end

    DeepSeek --> DS_Mod
    DeepSeek --> DS_V2
    Qwen --> QW_Mod
    Qwen --> DN_Mod
    Kimi --> KM_Mod
    Llama --> LL_Mod
```
Sources: `max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:89-138` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:89-138](), `max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:86-112` [max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:86-112](), `max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180` [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180](), `max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py:123-166` [max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py:123-166]()

---

## 2. DeepSeek V3, V3.2, V4.1, and Sparse Latent Attention

DeepSeek architectures utilize Multi-Latent Attention (MLA) and Sparse Latent Attention to compress key-value caches into lower-dimensional latent vectors, combined with massive Mixture-of-Experts (MoE) layers featuring shared and routed experts.

### Parallelism Modes and Configuration
`DeepseekV3` and `DeepseekV3_2` support core execution modes defined via `ParallelismMode` (`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:89-107` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:89-107]()):
- `DP_EP`: Data-parallel attention combined with expert-parallel MoE. No inter-device communication is required on the residual attention path (`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:96-98` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:96-98]()).
- `TP_EP`: Tensor-parallel attention coupled with expert-parallel MoE. A reduce-scatter operation occurs after attention to transition hidden states to sequence-parallel `[S/P, H]` format, followed by an allgather after MoE (`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:99-105` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:99-105]()).
- `TP_TP`: Pure tensor parallelism across both attention and MoE (`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:106-107` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:106-107]()).

Validation functions such as `_validate_parallelism_config` enforce that multi-GPU deployments configure expert parallelism (`ep_config`) appropriately when data-parallel attention is enabled (`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:108-138` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:108-138](), `max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:86-112` [max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:86-112]()).

### DeepSeek V3.2 Sparse Latent Attention
DeepSeek V3.2 introduces `_select_rows` and index-sharing schedules (`indexer_types`), where `full` layers run an `Indexer` to select top-k physical cache rows, and `shared` layers reuse previous top-k selections (`max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py:114-180` [max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py:114-180]()).
- **Indexer Validation**: Ensures that indexer schedules start with `full` so that subsequent layers have a valid prior top-k selection to reference (`max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:114-126` [max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:114-126]()).
- **Sparse Prefill and Decode Routing**: Prefill routes through combined prefill/decode ops or sparse decode kernels depending on supported head counts (`max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py:50-101` [max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py:50-101]()).

### Diagram: Sparse Latent Attention Data Flow
```mermaid
graph TD
    subgraph "SparseMLAFlow"
        InputQuery[""Input Hidden States X""] --> IndexerModule[""Indexer Top-K Selection""]
        IndexerModule --> TopKIndices[""Top-K Indices Tensor""]
        TopKIndices --> MLAKernel[""sparse_mla_decode_graph / mla_prefill_decode_graph""]
        MLAKernel --> CacheFetch[""PagedCacheValues / MLA Cache Rows""]
        CacheFetch --> AttentionOut[""Attention Output Projection""]
    end
```
Sources: `max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:89-138` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:89-138](), `max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:86-126` [max/python/max/pipelines/architectures/deepseekV3_2/deepseekV3_2.py:86-126](), `max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py:114-180` [max/python/max/pipelines/architectures/deepseekV3_2/layers/sparse_mla.py:114-180]()

---

## 3. Qwen 3.5 Hybrid Architecture and State Cache

Qwen 3.5 implements a hybrid architecture combining recurrent linear attention blocks (`GatedDeltaNet`) with traditional multi-head full attention transformer blocks (`Qwen3_5FullAttentionBlock`) (`max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:13-85` [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:13-85](), `max/python/max/pipelines/architectures/qwen3_5/model_config.py:100-131` [max/python/max/pipelines/architectures/qwen3_5/model_config.py:100-131]()).

### GatedDeltaNet and State Management
Linear attention layers bypass traditional KV caches by maintaining recurrent hidden states across generation steps via `GatedDeltaNet` and state accessors (`max/python/max/pipelines/architectures/qwen3_5/state_cache.py:73-85` [max/python/max/pipelines/architectures/qwen3_5/state_cache.py:73-85]()). The configuration (`Qwen3_5Config`) supports storage dtype overrides via `storage_dtype` to control recurrence precision (`max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:70-74` [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:70-74]()).

### Diagram: Qwen 3.5 Hybrid Block Topology
```mermaid
graph TD
    subgraph "Qwen35HybridPipeline"
        InputTokens[""Input Tokens & Embeddings""] --> Selector{""Layer Selector""}
        Selector -->|Full Attention| FullAttnBlock[""Qwen3_5FullAttentionBlock (KV Cache)""]
        Selector -->|Linear Attention| DeltaNetBlock[""GatedDeltaNet (Recurrent State Pool)""]
        FullAttnBlock --> ShardedMLP[""Sharded MLP & RMSNorm & Allreduce""]
        DeltaNetBlock --> ShardedMLP
    end
```
Sources: `max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180` [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180](), `max/python/max/pipelines/architectures/qwen3_5/model_config.py:100-168` [max/python/max/pipelines/architectures/qwen3_5/model_config.py:100-168]()

---

## 4. MoE Layers, Indexing Kernels (`moe.mojo`), and Quantization

Mixture-of-Experts (MoE) layers route tokens dynamically to a subset of available feed-forward expert networks. MAX implements MoE via `MoE` and specialized expert classes, supported by high-performance Mojo routing and indexing kernels (`max/kernels/src/nn/moe.mojo:13-45` [max/kernels/src/nn/moe.mojo:13-45]()).

### Routing Index Generation in Mojo
The kernel `moe_create_indices_kernel` builds routing indices in a single cooperative thread array (CTA) using block-wide scans (`max/kernels/src/nn/moe.mojo:110-189` [max/kernels/src/nn/moe.mojo:110-189]()). It groups tokens by their assigned expert so downstream grouped matrix multiplication kernels can process each expert's tokens contiguously (`max/kernels/src/nn/moe.mojo:180-194` [max/kernels/src/nn/moe.mojo:180-194]()).
- `expert_usage_stats`: Tracks the largest per-expert token count and total experts (`max/kernels/src/nn/moe.mojo:163-169` [max/kernels/src/nn/moe.mojo:163-169]()).
- `restore_token_order`: Inverts expert-parallel ordering back to original sequence token positions (`max/kernels/src/nn/moe.mojo:149-155` [max/kernels/src/nn/moe.mojo:149-155]()).

Sources: `max/kernels/src/nn/moe.mojo:13-194` [max/kernels/src/nn/moe.mojo:13-194]()

---

## 5. Expert Parallelism (EP) and Communication Engine

When expert counts exceed single-device capacity, Expert Parallelism (EP) shards experts across multiple cluster ranks using `EPBatchManager`, `EPConfig`, and `EPCommInitializer` (`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:41-56` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:41-56](), `max/python/max/pipelines/architectures/deepseekV3_2/model.py:121-169` [max/python/max/pipelines/architectures/deepseekV3_2/model.py:121-169]()).

### Token Dispatch and Rank Synchronization
Communication helper classes manage token reordering, atomics counters, and dispatch buffers across ranks (`max/python/max/pipelines/architectures/deepseekV3/model.py:73-75` [max/python/max/pipelines/architectures/deepseekV3/model.py:73-75]()). Rank send token limits are dynamically computed via helper functions (`ep_max_rank_send_tokens_for_pipeline`) to size communication buffers appropriately during model initialization (`max/python/max/pipelines/architectures/deepseekV3_2/model.py:134-153` [max/python/max/pipelines/architectures/deepseekV3_2/model.py:134-153]()).

Sources: `max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:41-56` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:41-56](), `max/python/max/pipelines/architectures/deepseekV3_2/model.py:121-169` [max/python/max/pipelines/architectures/deepseekV3_2/model.py:121-169]()

---

## 6. Summary Table of Core LLM / MoE Entities

| Architecture | Model Class / File | Key Features & Optimizations |
| :--- | :--- | :--- |
| **DeepSeek V3/V3.2/V4.1** | `DeepseekV3`<br>`max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:86-107]() | Multi-Latent Attention (MLA), Sparse Latent Attention, shared/routed experts, FP8/NVFP4 grouped GEMMs. |
| **Qwen 3.5** | `Qwen3_5FullAttentionBlock`<br>`max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py` [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180]() | Hybrid architecture, GatedDeltaNet linear attention, recurrent state pools, M-RoPE. |
| **Kimi K3** | `KimiK3ModelConfig`<br>`max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py` [max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py:123-166]() | Full-depth ModuleV3 assembly, KDA/MLA attention mixture, EP communication and MoE latent gating. |

Sources: `max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:86-107` [max/python/max/pipelines/architectures/deepseekV3/deepseekV3.py:86-107](), `max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180` [max/python/max/pipelines/architectures/qwen3_5/qwen3_5.py:117-180](), `max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py:123-166` [max/python/max/pipelines/architectures/kimi_k3_modulev3/model.py:123-166]()

---

