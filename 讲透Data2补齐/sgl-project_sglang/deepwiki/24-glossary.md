<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 24 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/sglang/kernels/ops/kvcache/pd_dcp_gather.py](python/sglang/kernels/ops/kvcache/pd_dcp_gather.py)
- [python/sglang/srt/arg_groups/fields/disagg.py](python/sglang/srt/arg_groups/fields/disagg.py)
- [python/sglang/srt/disaggregation/base/conn.py](python/sglang/srt/disaggregation/base/conn.py)
- [python/sglang/srt/disaggregation/common/conn.py](python/sglang/srt/disaggregation/common/conn.py)
- [python/sglang/srt/disaggregation/common/dcp_pack.py](python/sglang/srt/disaggregation/common/dcp_pack.py)
- [python/sglang/srt/disaggregation/common/utils.py](python/sglang/srt/disaggregation/common/utils.py)
- [python/sglang/srt/disaggregation/decode.py](python/sglang/srt/disaggregation/decode.py)
- [python/sglang/srt/disaggregation/fake/conn.py](python/sglang/srt/disaggregation/fake/conn.py)
- [python/sglang/srt/disaggregation/mooncake/conn.py](python/sglang/srt/disaggregation/mooncake/conn.py)
- [python/sglang/srt/disaggregation/mori/conn.py](python/sglang/srt/disaggregation/mori/conn.py)
- [python/sglang/srt/disaggregation/nixl/conn.py](python/sglang/srt/disaggregation/nixl/conn.py)
- [python/sglang/srt/disaggregation/prefill.py](python/sglang/srt/disaggregation/prefill.py)
- [python/sglang/srt/disaggregation/utils.py](python/sglang/srt/disaggregation/utils.py)
- [python/sglang/srt/hardware_backend/mlx/scheduler_mixin.py](python/sglang/srt/hardware_backend/mlx/scheduler_mixin.py)
- [python/sglang/srt/managers/schedule_batch.py](python/sglang/srt/managers/schedule_batch.py)
- [python/sglang/srt/managers/scheduler.py](python/sglang/srt/managers/scheduler.py)
- [python/sglang/srt/managers/scheduler_pp_mixin.py](python/sglang/srt/managers/scheduler_pp_mixin.py)
- [python/sglang/srt/mem_cache/common.py](python/sglang/srt/mem_cache/common.py)
- [python/sglang/srt/mem_cache/pool_host/group.py](python/sglang/srt/mem_cache/pool_host/group.py)
- [test/manual/mem_cache/unified_transfer_compare.py](test/manual/mem_cache/unified_transfer_compare.py)
- [test/registered/amd/disaggregation/test_mori_backend_basic.py](test/registered/amd/disaggregation/test_mori_backend_basic.py)
- [test/registered/kernels/ops/kvcache/test_pd_dcp_gather.py](test/registered/kernels/ops/kvcache/test_pd_dcp_gather.py)
- [test/registered/unit/disaggregation/test_dcp_pack.py](test/registered/unit/disaggregation/test_dcp_pack.py)
- [test/registered/unit/disaggregation/test_decode_queue_cleanup.py](test/registered/unit/disaggregation/test_decode_queue_cleanup.py)
- [test/registered/unit/disaggregation/test_deferred_decode_kv_release.py](test/registered/unit/disaggregation/test_deferred_decode_kv_release.py)
- [test/registered/unit/disaggregation/test_disaggregation_wire.py](test/registered/unit/disaggregation/test_disaggregation_wire.py)
- [test/registered/unit/disaggregation/test_fake_kv_sender.py](test/registered/unit/disaggregation/test_fake_kv_sender.py)
- [test/registered/unit/disaggregation/test_mooncake_deferred_kv_release.py](test/registered/unit/disaggregation/test_mooncake_deferred_kv_release.py)
- [test/registered/unit/disaggregation/test_mooncake_transfer_batching.py](test/registered/unit/disaggregation/test_mooncake_transfer_batching.py)
- [test/registered/unit/disaggregation/test_mori_deferred_kv_release.py](test/registered/unit/disaggregation/test_mori_deferred_kv_release.py)
- [test/registered/unit/disaggregation/test_nixl_backend_basic.py](test/registered/unit/disaggregation/test_nixl_backend_basic.py)
- [test/registered/unit/disaggregation/test_nixl_deferred_kv_release.py](test/registered/unit/disaggregation/test_nixl_deferred_kv_release.py)
- [test/registered/unit/disaggregation/test_prefill_send_protection.py](test/registered/unit/disaggregation/test_prefill_send_protection.py)
- [test/registered/unit/disaggregation/test_receiver_connection_pool.py](test/registered/unit/disaggregation/test_receiver_connection_pool.py)
- [test/registered/unit/hardware_backend/mlx/test_attention_patching.py](test/registered/unit/hardware_backend/mlx/test_attention_patching.py)
- [test/registered/unit/hardware_backend/mlx/test_scheduler_mixin.py](test/registered/unit/hardware_backend/mlx/test_scheduler_mixin.py)
- [test/registered/unit/managers/test_priority_scheduling_disaggregation.py](test/registered/unit/managers/test_priority_scheduling_disaggregation.py)
- [test/registered/unit/mem_cache/test_decode_radix_lock_ref.py](test/registered/unit/mem_cache/test_decode_radix_lock_ref.py)
- [test/registered/unit/mem_cache/test_decode_retraction_backup.py](test/registered/unit/mem_cache/test_decode_retraction_backup.py)
- [test/registered/unit/mem_cache/test_minimax_m31_cache_transfer.py](test/registered/unit/mem_cache/test_minimax_m31_cache_transfer.py)

</details>



This page serves as a high-level index to SGLang-specific terminology, codebase jargon, abbreviations, and domain concepts. It maps high-level runtime and distributed abstractions to their corresponding implementation files and modules, pointing to specialized child pages for exhaustive definitions [python/sglang/srt/managers/schedule_batch.py:36-48]().

---

## 1. Runtime, Scheduling, and Memory Terms

The core serving runtime (SRT) manages incoming prompts, schedules requests into execution batches, allocates token-to-KV memory pools, and interfaces with hardware execution backends via components such as `ScheduleBatch` and `ForwardBatch` [python/sglang/srt/managers/schedule_batch.py:36-48](). Server arguments and process-wide configurations are managed via server parameter groups and inspected through runtime context modules [python/sglang/srt/managers/scheduler.py:41-60]().

### Natural Language to Code Entity Mapping: Runtime and Scheduling

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        Req["Request"]
        Batch["Scheduler Batch"]
        Forward["Forward Batching"]
        Runner["Model Execution Runner"]
    end
    subgraph CodeEntity["Code Entity Space"]
        ReqClass["Req [python/sglang/srt/managers/schedule_batch.py:36-48]()"]
        BatchClass["ScheduleBatch [python/sglang/srt/managers/schedule_batch.py:36-48]()"]
        ForwardClass["ForwardBatch [python/sglang/srt/managers/schedule_batch.py:36-48]()"]
        RunnerClass["ModelRunner [python/sglang/srt/managers/scheduler.py:72-76]()"]
    end
    Req --> ReqClass
    Batch --> BatchClass
    Forward --> ForwardClass
    Runner --> RunnerClass
```
Sources: [python/sglang/srt/managers/schedule_batch.py:36-48](), [python/sglang/srt/managers/scheduler.py:41-76]()

For details on core SRT runtime terms, request lifecycle states, KV cache allocation, RadixCache, HiCache, HiSparse, and CUDA graphs, see [Glossary: Runtime, Scheduling, and Memory Terms](#24.1) [python/sglang/srt/managers/schedule_batch.py:36-48]().

---

## 2. Distributed, Quantization, Multimodal, and Router Terms

Distributed execution strategies span Tensor Parallelism (TP), Pipeline Parallelism (PP), Data Parallelism (DP), Expert Parallelism (EP), and Context Parallelism (CP), coordinated via parallel state utilities [python/sglang/srt/managers/scheduler.py:120-124](). Quantization configurations and transfer mechanisms (such as Mooncake and NIXL) coordinate state transfers and weight management across disaggregated instances [python/sglang/srt/disaggregation/mooncake/conn.py:67-70](), [python/sglang/srt/disaggregation/nixl/conn.py:40-40]().

### Natural Language to Code Entity Mapping: Distributed and Configuration

```mermaid
flowchart TD
    subgraph NL["Natural Language Space"]
        TPPP["Tensor & Pipeline Parallelism"]
        Quant["Quantization & Disaggregation"]
        Context["Runtime Context & Server Args"]
        Transfer["Transfer Backends"]
    end
    subgraph CE["Code Entity Space"]
        ParallelState["parallel_state [python/sglang/srt/managers/scheduler.py:120-124]()"]
        MooncakeEngine["mooncake_transfer_engine [python/sglang/srt/disaggregation/mooncake/conn.py:67-70]()"]
        NixlConn["NixlKVManager [python/sglang/srt/disaggregation/nixl/conn.py:40-40]()"]
        RuntimeCtx["runtime_context [python/sglang/srt/managers/scheduler.py:41-60]()"]
    end
    TPPP --> ParallelState
    Quant --> MooncakeEngine
    Context --> RuntimeCtx
    Transfer --> NixlConn
```
Sources: [python/sglang/srt/managers/scheduler.py:41-60](), [python/sglang/srt/managers/scheduler.py:120-124](), [python/sglang/srt/disaggregation/mooncake/conn.py:67-70](), [python/sglang/srt/disaggregation/nixl/conn.py:40-40]()

For definitions of TP/PP/DP/EP/CP, disaggregation architectures, transfer backends (MORI, NIXL, Mooncake), quantization schemes, VLM processors, routing/gateway vocabulary, and simulator concepts, see [Glossary: Distributed, Quantization, Multimodal, and Router Terms](#24.2) [python/sglang/srt/disaggregation/base/conn.py:30-40]().

---

## Child Pages

- [Glossary: Runtime, Scheduling, and Memory Terms](#24.1) — Defines core SRT runtime terms, including `Req`, `ScheduleBatch`, `ForwardBatch`, `ServerArgs`, KV cache structures, RadixCache/HiCache/HiSparse hierarchies, and CUDA graphs [python/sglang/srt/managers/schedule_batch.py:36-48]().
- [Glossary: Distributed, Quantization, Multimodal, and Router Terms](#24.2) — Defines distributed and advanced terms, including TP/PP/DP/EP/CP parallelism, disaggregation and transfer backends, quantization schemes, VLM processors, routing/gateway vocabulary, and simulator tooling [python/sglang/srt/disaggregation/base/conn.py:30-40]().

Sources: [python/sglang/srt/managers/schedule_batch.py:36-48](), [python/sglang/srt/disaggregation/base/conn.py:30-40]()

---

