<!-- source: DeepWiki mcp.deepwiki.com · repo modular/modular · extra page KV Cache Management · fetched 2026-11-17 -->

# KV Cache Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bazel/public-patches/efa_libfabric_prebuilt.BUILD](bazel/public-patches/efa_libfabric_prebuilt.BUILD)
- [bazel/public-patches/nixl_upstream.BUILD](bazel/public-patches/nixl_upstream.BUILD)
- [bazel/public-patches/tomlplusplus-visibility.patch](bazel/public-patches/tomlplusplus-visibility.patch)
- [bazel/public-patches/ucx_prebuilt.BUILD](bazel/public-patches/ucx_prebuilt.BUILD)
- [max/docs/site/serve/metrics.mdx](max/docs/site/serve/metrics.mdx)
- [max/kernels/src/kv_cache/mixed_step_split.mojo](max/kernels/src/kv_cache/mixed_step_split.mojo)
- [max/kernels/src/kv_cache/types.mojo](max/kernels/src/kv_cache/types.mojo)
- [max/kernels/src/layout/tensor_core_async.mojo](max/kernels/src/layout/tensor_core_async.mojo)
- [max/kernels/src/layout/tma_async.mojo](max/kernels/src/layout/tma_async.mojo)
- [max/kernels/src/linalg/arch/sm100/mma.mojo](max/kernels/src/linalg/arch/sm100/mma.mojo)
- [max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled/grouped_block_scaled_matmul.mojo](max/kernels/src/linalg/matmul/gpu/sm100_structured/grouped_block_scaled/grouped_block_scaled_matmul.mojo)
- [max/kernels/src/nn/attention/gpu/nvidia/sm100/nvfp4_kv_dequant.mojo](max/kernels/src/nn/attention/gpu/nvidia/sm100/nvfp4_kv_dequant.mojo)
- [max/kernels/src/nn/attention/mha_operand.mojo](max/kernels/src/nn/attention/mha_operand.mojo)
- [max/kernels/test/gpu/kv_cache/test_kv_rowmajor_fold_spike.mojo](max/kernels/test/gpu/kv_cache/test_kv_rowmajor_fold_spike.mojo)
- [max/kernels/test/gpu/kv_cache/test_pv_mnmajor_mma_spike.mojo](max/kernels/test/gpu/kv_cache/test_pv_mnmajor_mma_spike.mojo)
- [max/kernels/test/gpu/kv_cache/test_qk_kmajor_consumer_spike.mojo](max/kernels/test/gpu/kv_cache/test_qk_kmajor_consumer_spike.mojo)
- [max/kernels/test/gpu/kv_cache/test_qk_kmajor_mma_spike.mojo](max/kernels/test/gpu/kv_cache/test_qk_kmajor_mma_spike.mojo)
- [max/kernels/test/gpu/memory/test_tma_gather4.mojo](max/kernels/test/gpu/memory/test_tma_gather4.mojo)
- [max/kernels/test/gpu/nn/test_fused_qk_rms_norm_rope.mojo](max/kernels/test/gpu/nn/test_fused_qk_rms_norm_rope.mojo)
- [max/kernels/test/kv_cache/test_paged_kv_cache_types.mojo](max/kernels/test/kv_cache/test_paged_kv_cache_types.mojo)
- [max/python/docs/pipelines.kv_cache.rst](max/python/docs/pipelines.kv_cache.rst)
- [max/python/max/BUILD.bazel](max/python/max/BUILD.bazel)
- [max/python/max/_core/nixl.pyi](max/python/max/_core/nixl.pyi)
- [max/python/max/nn/_graph_ops/__init__.py](max/python/max/nn/_graph_ops/__init__.py)
- [max/python/max/nn/kv_cache/__init__.py](max/python/max/nn/kv_cache/__init__.py)
- [max/python/max/nn/kv_cache/cache_params.py](max/python/max/nn/kv_cache/cache_params.py)
- [max/python/max/nn/kv_cache/input_types.py](max/python/max/nn/kv_cache/input_types.py)
- [max/python/max/nn/kv_cache/metrics.py](max/python/max/nn/kv_cache/metrics.py)
- [max/python/max/pipelines/architectures/deepseekV3/BUILD.bazel](max/python/max/pipelines/architectures/deepseekV3/BUILD.bazel)
- [max/python/max/pipelines/architectures/deepseekV3/spec_adapters.py](max/python/max/pipelines/architectures/deepseekV3/spec_adapters.py)
- [max/python/max/pipelines/architectures/deepseekV3_2/BUILD.bazel](max/python/max/pipelines/architectures/deepseekV3_2/BUILD.bazel)
- [max/python/max/pipelines/architectures/unified_mtp_glm5_2/spec_adapters.py](max/python/max/pipelines/architectures/unified_mtp_glm5_2/spec_adapters.py)
- [max/python/max/pipelines/kv_cache/__init__.py](max/python/max/pipelines/kv_cache/__init__.py)
- [max/python/max/pipelines/kv_cache/config.py](max/python/max/pipelines/kv_cache/config.py)
- [max/python/max/pipelines/kv_cache/connectors/__init__.py](max/python/max/pipelines/kv_cache/connectors/__init__.py)
- [max/python/max/pipelines/kv_cache/connectors/dkv/connector.py](max/python/max/pipelines/kv_cache/connectors/dkv/connector.py)
- [max/python/max/pipelines/kv_cache/connectors/null_connector.py](max/python/max/pipelines/kv_cache/connectors/null_connector.py)
- [max/python/max/pipelines/kv_cache/connectors/tier_connector.py](max/python/max/pipelines/kv_cache/connectors/tier_connector.py)
- [max/python/max/pipelines/kv_cache/kv_connector.py](max/python/max/pipelines/kv_cache/kv_connector.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/__init__.py](max/python/max/pipelines/kv_cache/paged_kv_cache/__init__.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/_mixed_step_split.py](max/python/max/pipelines/kv_cache/paged_kv_cache/_mixed_step_split.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py](max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/kv_group_coordinator.py](max/python/max/pipelines/kv_cache/paged_kv_cache/kv_group_coordinator.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/recurrent_coordinator.py](max/python/max/pipelines/kv_cache/paged_kv_cache/recurrent_coordinator.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/scratch_coordinator.py](max/python/max/pipelines/kv_cache/paged_kv_cache/scratch_coordinator.py)
- [max/python/max/pipelines/kv_cache/paged_kv_cache/transfer_engine.py](max/python/max/pipelines/kv_cache/paged_kv_cache/transfer_engine.py)
- [max/python/max/pipelines/kv_cache/registry.py](max/python/max/pipelines/kv_cache/registry.py)
- [max/python/max/pipelines/speculative/BUILD.bazel](max/python/max/pipelines/speculative/BUILD.bazel)
- [max/python/max/pipelines/speculative/__init__.py](max/python/max/pipelines/speculative/__init__.py)
- [max/python/max/pipelines/speculative/adaptive_width.py](max/python/max/pipelines/speculative/adaptive_width.py)
- [max/python/max/pipelines/speculative/block_driver.py](max/python/max/pipelines/speculative/block_driver.py)
- [max/python/max/pipelines/speculative/config.py](max/python/max/pipelines/speculative/config.py)
- [max/python/max/pipelines/speculative/depth_schedule.py](max/python/max/pipelines/speculative/depth_schedule.py)
- [max/python/max/pipelines/speculative/driver.py](max/python/max/pipelines/speculative/driver.py)
- [max/python/max/pipelines/speculative/mla.py](max/python/max/pipelines/speculative/mla.py)
- [max/python/max/pipelines/speculative/spec_input_types.py](max/python/max/pipelines/speculative/spec_input_types.py)
- [max/python/max/pipelines/speculative/spec_target.py](max/python/max/pipelines/speculative/spec_target.py)
- [max/python/max/pipelines/speculative/spec_width_policy.py](max/python/max/pipelines/speculative/spec_width_policy.py)
- [max/python/max/pipelines/speculative/unified_graph_ops.py](max/python/max/pipelines/speculative/unified_graph_ops.py)
- [max/python/max/serve/pipelines/BUILD.bazel](max/python/max/serve/pipelines/BUILD.bazel)
- [max/python/max/serve/scheduler/BUILD.bazel](max/python/max/serve/scheduler/BUILD.bazel)
- [max/python/max/serve/scheduler/dp_padding.py](max/python/max/serve/scheduler/dp_padding.py)
- [max/python/max/serve/scheduler/text_generation_scheduler.py](max/python/max/serve/scheduler/text_generation_scheduler.py)
- [max/python/max/serve/scheduler/utils.py](max/python/max/serve/scheduler/utils.py)
- [max/python/max/serve/telemetry/common.py](max/python/max/serve/telemetry/common.py)
- [max/python/max/serve/telemetry/metrics.py](max/python/max/serve/telemetry/metrics.py)
- [max/tests/integration/architectures/deepseekV3_2/test_mla_sparse_nvfp4_graph_gpu.py](max/tests/integration/architectures/deepseekV3_2/test_mla_sparse_nvfp4_graph_gpu.py)
- [max/tests/integration/architectures/deepseekV41_modulev3/parallelism/test_dp_wiring.py](max/tests/integration/architectures/deepseekV41_modulev3/parallelism/test_dp_wiring.py)
- [max/tests/integration/architectures/deepseekV41_modulev3/testdata/abi_contract.json](max/tests/integration/architectures/deepseekV41_modulev3/testdata/abi_contract.json)
- [max/tests/integration/architectures/dflash_mimo_v2/mimo_dflash_harness.py](max/tests/integration/architectures/dflash_mimo_v2/mimo_dflash_harness.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/_paged_cache_test_utils.py](max/tests/integration/architectures/kimi_k3_modulev3/_paged_cache_test_utils.py)
- [max/tests/integration/architectures/kimi_k3_modulev3/test_mla_attention_latent_ragged.py](max/tests/integration/architectures/kimi_k3_modulev3/test_mla_attention_latent_ragged.py)
- [max/tests/integration/architectures/qwen3vl/tests/test_text_attention.py](max/tests/integration/architectures/qwen3vl/tests/test_text_attention.py)
- [max/tests/integration/kv_cache/BUILD.bazel](max/tests/integration/kv_cache/BUILD.bazel)
- [max/tests/integration/kv_cache/attention/BUILD.bazel](max/tests/integration/kv_cache/attention/BUILD.bazel)
- [max/tests/integration/kv_cache/attention/test_ragged_attention_gpu.py](max/tests/integration/kv_cache/attention/test_ragged_attention_gpu.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_block_manager.py](max/tests/integration/kv_cache/jenga/test_jenga_block_manager.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_cache_manager.py](max/tests/integration/kv_cache/jenga/test_jenga_cache_manager.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_connector.py](max/tests/integration/kv_cache/jenga/test_jenga_connector.py)
- [max/tests/integration/kv_cache/jenga/test_jenga_manager_connector.py](max/tests/integration/kv_cache/jenga/test_jenga_manager_connector.py)
- [max/tests/integration/kv_cache/jenga/test_kv_group_coordinator.py](max/tests/integration/kv_cache/jenga/test_kv_group_coordinator.py)
- [max/tests/integration/kv_cache/jenga/test_recurrent_state_geometry.py](max/tests/integration/kv_cache/jenga/test_recurrent_state_geometry.py)
- [max/tests/integration/kv_cache/jenga/test_recurrent_state_rendering.py](max/tests/integration/kv_cache/jenga/test_recurrent_state_rendering.py)
- [max/tests/integration/kv_cache/jenga/test_scratch_leaf.py](max/tests/integration/kv_cache/jenga/test_scratch_leaf.py)
- [max/tests/integration/kv_cache/jenga/test_state_checkpoints.py](max/tests/integration/kv_cache/jenga/test_state_checkpoints.py)
- [max/tests/integration/kv_cache/msa_mixed_split_cases.py](max/tests/integration/kv_cache/msa_mixed_split_cases.py)
- [max/tests/integration/kv_cache/test_dual_qk_fp8_kv_store_gpu.py](max/tests/integration/kv_cache/test_dual_qk_fp8_kv_store_gpu.py)
- [max/tests/integration/kv_cache/test_fused_qk_rms_norm_rope_fusion_gpu.py](max/tests/integration/kv_cache/test_fused_qk_rms_norm_rope_fusion_gpu.py)
- [max/tests/integration/kv_cache/test_kv_cache_distributed_gpu.py](max/tests/integration/kv_cache/test_kv_cache_distributed_gpu.py)
- [max/tests/integration/kv_cache/test_kv_cache_manager_distributed_gpu.py](max/tests/integration/kv_cache/test_kv_cache_manager_distributed_gpu.py)
- [max/tests/integration/kv_cache/test_msa_fp8_kv_store_gpu.py](max/tests/integration/kv_cache/test_msa_fp8_kv_store_gpu.py)
- [max/tests/integration/kv_cache/test_msa_mixed_split_gpu.py](max/tests/integration/kv_cache/test_msa_mixed_split_gpu.py)
- [max/tests/integration/kv_cache/test_msa_mixed_split_nvfp4_gpu.py](max/tests/integration/kv_cache/test_msa_mixed_split_nvfp4_gpu.py)
- [max/tests/integration/kv_cache/test_msa_mixed_split_postsubmit_gpu.py](max/tests/integration/kv_cache/test_msa_mixed_split_postsubmit_gpu.py)
- [max/tests/integration/kv_cache/test_multi_kv_cache_params.py](max/tests/integration/kv_cache/test_multi_kv_cache_params.py)
- [max/tests/integration/kv_cache/test_prefix_caching.py](max/tests/integration/kv_cache/test_prefix_caching.py)
- [max/tests/integration/kv_cache/test_tier_connector_plan.py](max/tests/integration/kv_cache/test_tier_connector_plan.py)
- [max/tests/integration/kv_cache/transfer_engine/BUILD.bazel](max/tests/integration/kv_cache/transfer_engine/BUILD.bazel)
- [max/tests/integration/kv_cache/transfer_engine/_transfer_engine_helpers.py](max/tests/integration/kv_cache/transfer_engine/_transfer_engine_helpers.py)
- [max/tests/integration/kv_cache/transfer_engine/conftest.py](max/tests/integration/kv_cache/transfer_engine/conftest.py)
- [max/tests/integration/kv_cache/transfer_engine/test_basic_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_basic_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_notification_latency.py](max/tests/integration/kv_cache/transfer_engine/test_notification_latency.py)
- [max/tests/integration/kv_cache/transfer_engine/test_read_transfer.py](max/tests/integration/kv_cache/transfer_engine/test_read_transfer.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv_concurrent_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv_concurrent_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv_dp2_tp2_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv_dp2_tp2_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv_heterogeneous_mla_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv_heterogeneous_mla_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv_multi_process_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv_multi_process_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv_multi_tensor_multi_process_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv_multi_tensor_multi_process_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_send_recv_multi_tensor_threaded_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_send_recv_multi_tensor_threaded_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_spawn_plugin_preload_gpu.py](max/tests/integration/kv_cache/transfer_engine/test_spawn_plugin_preload_gpu.py)
- [max/tests/integration/kv_cache/transfer_engine/test_transfer_engine_cross_node.py](max/tests/integration/kv_cache/transfer_engine/test_transfer_engine_cross_node.py)
- [max/tests/integration/kv_cache/transfer_engine/test_transfer_engine_dram.py](max/tests/integration/kv_cache/transfer_engine/test_transfer_engine_dram.py)
- [max/tests/integration/nn/kv_cache/test_cache_params.py](max/tests/integration/nn/kv_cache/test_cache_params.py)
- [max/tests/integration/nn/kv_cache/test_kv_cache_gpu.py](max/tests/integration/nn/kv_cache/test_kv_cache_gpu.py)
- [max/tests/integration/nn/kv_cache/test_kv_cache_manager.py](max/tests/integration/nn/kv_cache/test_kv_cache_manager.py)
- [max/tests/integration/nn/kv_cache/test_mixed_step_split_record.py](max/tests/integration/nn/kv_cache/test_mixed_step_split_record.py)
- [max/tests/integration/nn/kv_cache/test_prefix_cache_hit_counts.py](max/tests/integration/nn/kv_cache/test_prefix_cache_hit_counts.py)
- [max/tests/integration/pipelines/text_generation_pipeline/test_dp_padding.py](max/tests/integration/pipelines/text_generation_pipeline/test_dp_padding.py)
- [max/tests/integration/test_common/simple_kv_cache.py](max/tests/integration/test_common/simple_kv_cache.py)
- [max/tests/integration/unorganized/test_speculative_config.py](max/tests/integration/unorganized/test_speculative_config.py)
- [max/tests/tests/kv_cache/test_capacity.py](max/tests/tests/kv_cache/test_capacity.py)
- [max/tests/tests/kv_cache/test_kv_leaves.py](max/tests/tests/kv_cache/test_kv_leaves.py)
- [max/tests/tests/kv_cache/test_kv_manager_capacity.py](max/tests/tests/kv_cache/test_kv_manager_capacity.py)
- [max/tests/tests/kv_cache/test_registry.py](max/tests/tests/kv_cache/test_registry.py)
- [max/tests/tests/kv_cache/test_transfer_engine_multi_group.py](max/tests/tests/kv_cache/test_transfer_engine_multi_group.py)
- [max/tests/tests/nixl/BUILD.bazel](max/tests/tests/nixl/BUILD.bazel)
- [max/tests/tests/nixl/conftest.py](max/tests/tests/nixl/conftest.py)
- [max/tests/tests/nixl/test_nixl_gpu.py](max/tests/tests/nixl/test_nixl_gpu.py)
- [max/tests/tests/pipelines/lib/test_adaptive_verify_width.py](max/tests/tests/pipelines/lib/test_adaptive_verify_width.py)
- [max/tests/tests/pipelines/lib/test_arch_config.py](max/tests/tests/pipelines/lib/test_arch_config.py)
- [max/tests/tests/pipelines/lib/test_depth_schedule.py](max/tests/tests/pipelines/lib/test_depth_schedule.py)
- [max/tests/tests/pipelines/lib/test_verify_width.py](max/tests/tests/pipelines/lib/test_verify_width.py)
- [max/tests/tests/pipelines/test_block_driver.py](max/tests/tests/pipelines/test_block_driver.py)
- [max/tests/tests/pipelines/test_overlap_bitmask.py](max/tests/tests/pipelines/test_overlap_bitmask.py)
- [max/tests/tests/serve/scheduler/BUILD.bazel](max/tests/tests/serve/scheduler/BUILD.bazel)
- [max/tests/tests/serve/scheduler/conftest.py](max/tests/tests/serve/scheduler/conftest.py)
- [max/tests/tests/serve/scheduler/test_kv_connector_take_metrics.py](max/tests/tests/serve/scheduler/test_kv_connector_take_metrics.py)
- [max/tests/tests/serve/scheduler/test_scheduler.py](max/tests/tests/serve/scheduler/test_scheduler.py)
- [max/tests/tests/serve/scheduler/test_scheduler_metrics.py](max/tests/tests/serve/scheduler/test_scheduler_metrics.py)
- [max/tests/tests/serve/test_metrics.py](max/tests/tests/serve/test_metrics.py)
- [max/tests/tests/serve/test_metrics_exported_names.py](max/tests/tests/serve/test_metrics_exported_names.py)

</details>



This page details the implementation of KV (Key-Value) cache management within the MAX AI inference platform, focusing on the paged KV cache system. It covers core subsystems including block and cache managers, the Jenga block manager, prefix caching, cache parameters, KV connectors and tiered offload, the NIXL transfer engine for cross-node KV movement, and memory planners.

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py:14-16]()
- [max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py:14-16]()

## Paged KV Cache

The MAX AI platform utilizes a paged KV cache, dividing the cache into fixed-size blocks to decouple logical token sequences from physical storage. A lookup table (LUT) maps logical block indices to physical block IDs. Hardware-level acceleration is supported via asynchronous TMA (Tensor Memory Accelerator) operations and specialized cache structures implemented in Mojo [max/kernels/src/kv_cache/types.mojo:13-23]().

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py:14-16]()
- [max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py:14-16]()
- [max/kernels/src/kv_cache/types.mojo:13-23]()

## Block and Cache Managers

The KV cache system relies on two primary managers defined in Python: `BlockManager` and `PagedKVCacheManager`.

### BlockManager

The `BlockManager` [max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py:54-70]() manages low-level allocation and deallocation of KV cache blocks across replicas (`device_block_pools`), handles request pinning to specific replicas (`req_to_replica`), and implements cross-replica device prefix copying when enabled.

### PagedKVCacheManager

The `PagedKVCacheManager` [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py:111-175]() orchestrates request-level KV cache operations, interacting with the `BlockManager` to prepare runtime inputs (`lut_table_by_device`, `cache_lengths_by_device`).

Title: Code Entity Workflow for PagedKVCacheManager
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Request TextContext Initialization"] --> B["Claim Request to Replica"]
        B --> C["Allocate Block Slots"]
        C --> D["Retrieve Runtime Inputs"]
        D --> E["Execute Inference Step & Commit"]
        E --> F["Release Request & Blocks"]
    end
    subgraph "CodeEntitySpace"
        A --> T1["TextContext()"]
        B --> T2["PagedKVCacheManager.claim(ctx)"]
        C --> T3["PagedKVCacheManager.alloc(ctx)"]
        D --> T4["PagedKVCacheManager.runtime_inputs()"]
        E --> T5["PagedKVCacheManager.step(ctx)"]
        F --> T6["PagedKVCacheManager.release(ctx)"]
    end
    T3 --> T7["BlockManager.allocate_slots(ctx)"]
```
**Figure 1: Code Entity Workflow for PagedKVCacheManager**

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/block_manager.py:54-70]()
- [max/python/max/pipelines/kv_cache/paged_kv_cache/cache_manager.py:111-175]()

## Jenga Block Manager

The `JengaKVCacheManager` [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py:83-89]() implements a two-level huge-little block hierarchy inspired by the Jenga design [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py:13-21](), enabling fungible memory sharing across full attention, sliding window, recurrent states, and scratch spaces. Group identity and layout are governed by `KVCacheGroupId` [max/python/max/pipelines/kv_cache/cache_params.py:105-122]().

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py:83-89]()
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py:13-21]()
- [max/python/max/pipelines/kv_cache/cache_params.py:105-122]()

## Prefix Caching

Prefix caching identifies and reuses common blocks across requests. The `longest_joint_prefix_hit` [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py:34-34]() function evaluates joint prefix hits across leaves, while `compute_block_hashes` [max/python/max/pipelines/kv_cache/paged_kv_cache/_common.py]() generates block identities using configured hashing algorithms (`KVHashAlgo`) [max/python/max/pipelines/kv_cache/cache_params.py:89-90]().

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_manager.py:34-34]()
- [max/python/max/pipelines/kv_cache/cache_params.py:89-90]()

## KV Cache Parameters and Configuration

Parameters are structured via `KVCacheParamInterface` and configuration models. Caching behavior, hash algorithms, and memory tiers are parameterized to support diverse hardware and quantization formats.

Sources:
- [max/python/max/pipelines/kv_cache/cache_params.py:105-122]()

## KV Connectors and Tiered Offload

Connectors offload KV cache blocks to host memory, disk, or remote services using `KVConnector` interfaces.

### DKV Connector
`DKVConnector` [max/python/max/pipelines/kv_cache/connectors/dkv/connector.py:16-21]() acts as a thin shim over the `_DkvClient` [max/python/max/pipelines/kv_cache/connectors/dkv/connector.py:113-119]() FFI surface, delegating block transfers, NIXL agents, and control-plane RPCs to Rust.

Title: DKVConnector and _DkvClient Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["External KV Store Connection"] --> B["Prepare Load Request"]
        B --> C["Load Prepared Blocks"]
        C --> D["Offload KV Blocks"]
        D --> E["Touch Blocks & Telemetry"]
    end
    subgraph "CodeEntitySpace"
        A --> T1["DKVConnector"]
        B --> T2["_DkvClient.prepare_load()"]
        C --> T3["_DkvClient.load_prepared()"]
        D --> T4["_DkvClient.offload()"]
        E --> T5["_DkvClient.touch()"]
    end
    T2 --> F["NIXL_Agent"]
    T3 --> F
    T4 --> F
```
**Figure 2: DKVConnector and _DkvClient Architecture**

Sources:
- [max/python/max/pipelines/kv_cache/connectors/dkv/connector.py:16-119]()

## Transfer Engine (NIXL) and Cross-Node KV Movement

The NIXL transfer engine manages high-performance cross-node and cross-device block transfers using backend selections and environment configuration parameters.

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/transfer_engine.py:78-101]()

## Memory Planners

Memory planners estimate memory budgets and derive valid sequence lengths using methods such as `JengaKVCacheManager.max_seq_len_fitting_in_cache` and geometry planning utilities (`plan_jenga_geometry`) [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_pool.py:76-78]().

Sources:
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_cache_manager.py:83-89]()
- [max/python/max/pipelines/kv_cache/paged_kv_cache/jenga_block_pool.py:76-78]()

---

