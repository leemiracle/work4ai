<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · extra page SGLang Scheduler, Overlap Execution and Radix Caching · fetched 2026-11-17 -->

# SGLang Scheduler, Overlap Execution and Radix Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/kv_cache/01_concepts/capacity_planning/assets/kvpool-01-three-states.png](09_inference_system/kv_cache/01_concepts/capacity_planning/assets/kvpool-01-three-states.png)
- [09_inference_system/kv_cache/01_concepts/capacity_planning/assets/kvpool-02-l1l2-flow.png](09_inference_system/kv_cache/01_concepts/capacity_planning/assets/kvpool-02-l1l2-flow.png)
- [09_inference_system/kv_cache/01_concepts/capacity_planning/assets/kvpool-03-lifecycle.png](09_inference_system/kv_cache/01_concepts/capacity_planning/assets/kvpool-03-lifecycle.png)
- [09_inference_system/kv_cache/01_concepts/capacity_planning/hbm_kv_pool_concurrency.md](09_inference_system/kv_cache/01_concepts/capacity_planning/hbm_kv_pool_concurrency.md)
- [09_inference_system/kv_cache/01_concepts/pd_transfer/03-dcp-pd-transfer.md](09_inference_system/kv_cache/01_concepts/pd_transfer/03-dcp-pd-transfer.md)
- [09_inference_system/kv_cache/01_concepts/pd_transfer/assets/dcp-01-topo.png](09_inference_system/kv_cache/01_concepts/pd_transfer/assets/dcp-01-topo.png)
- [09_inference_system/kv_cache/01_concepts/pd_transfer/assets/dcp-02-relay.png](09_inference_system/kv_cache/01_concepts/pd_transfer/assets/dcp-02-relay.png)
- [09_inference_system/sglang/README.md](09_inference_system/sglang/README.md)
- [09_inference_system/sglang/assets/dpa-01-owner.png](09_inference_system/sglang/assets/dpa-01-owner.png)
- [09_inference_system/sglang/assets/dpa-02-merge.png](09_inference_system/sglang/assets/dpa-02-merge.png)
- [09_inference_system/sglang/assets/dpa-03-axes.png](09_inference_system/sglang/assets/dpa-03-axes.png)
- [09_inference_system/sglang/assets/inference-pipeline.html](09_inference_system/sglang/assets/inference-pipeline.html)
- [09_inference_system/sglang/assets/scheduler-visual.gif](09_inference_system/sglang/assets/scheduler-visual.gif)
- [09_inference_system/sglang/assets/scheduler-visual.html](09_inference_system/sglang/assets/scheduler-visual.html)
- [09_inference_system/sglang/assets/swa-branching-before-after.svg](09_inference_system/sglang/assets/swa-branching-before-after.svg)
- [09_inference_system/sglang/assets/swa-branching-insert-tree.svg](09_inference_system/sglang/assets/swa-branching-insert-tree.svg)
- [09_inference_system/sglang/assets/swa-branching-two-boundaries.svg](09_inference_system/sglang/assets/swa-branching-two-boundaries.svg)
- [09_inference_system/sglang/chunked_prefill.md](09_inference_system/sglang/chunked_prefill.md)
- [09_inference_system/sglang/hisparse_deep_dive.md](09_inference_system/sglang/hisparse_deep_dive.md)
- [09_inference_system/sglang/sglang-0.5.16-release.md](09_inference_system/sglang/sglang-0.5.16-release.md)
- [09_inference_system/sglang/sglang-dp-attention-dcp.md](09_inference_system/sglang/sglang-dp-attention-dcp.md)
- [09_inference_system/sglang/sglang-kv-pool-management.md](09_inference_system/sglang/sglang-kv-pool-management.md)
- [09_inference_system/sglang/sglang-overlap-scheduling.md](09_inference_system/sglang/sglang-overlap-scheduling.md)
- [09_inference_system/sglang/sglang-scheduler.md](09_inference_system/sglang/sglang-scheduler.md)
- [09_inference_system/sglang/sglang-swa-branching-point-cache.md](09_inference_system/sglang/sglang-swa-branching-point-cache.md)
- [09_inference_system/sglang/sglang-unified-radix-tree.md](09_inference_system/sglang/sglang-unified-radix-tree.md)

</details>



## Purpose and Scope
This document provides a comprehensive technical breakdown of the SGLang inference engine core runtime subsystems. It details the mechanics of the SGLang scheduler, CPU-GPU overlap execution (`event_loop_overlap`), memory management across the KV pool hierarchy (`UnifiedRadixTree`, `PrefillAdder`, `retract_decode`), and advanced parallelization frameworks such as DP attention and Decode Context Parallelism (DCP), alongside hierarchical caching (`HiCache`) and sparse execution (`HiSparse`).

---

## 1. KV Pool Management and UnifiedRadixTree

SGLang manages GPU HBM allocation for K/V tensors through three collaborating data structures: **KV Pool** (physical storage), **Radix Tree** (logical prefix index), and **ReqToTokenPool** (request view) [09_inference_system/sglang/sglang-kv-pool-management.md:18-21]().

```mermaid
graph TD
    subgraph RadixTreeSpace ["python/sglang/srt/mem_cache/radix_cache.py"]
        RT["UnifiedRadixTree / TreeNode"]
    end
    subgraph ReqPoolSpace ["python/sglang/srt/mem_cache/memory_pool.py"]
        R2T["ReqToTokenPool"]
    end
    subgraph KVPoolSpace ["python/sglang/srt/mem_cache/allocator/base.py"]
        KVP["KV Pool (GPU HBM)"]
    end

    RT -->|"match_prefix (slot indices)"| R2T
    R2T -->|"attention kernel indexing"| KVP
    KVP -->|"cache_finished_req"| RT
```
*Figure 1: Single-directional data flow cycle across Radix Tree, ReqToTokenPool, and KV Pool.*

Sources: `09_inference_system/sglang/sglang-kv-pool-management.md`, `09_inference_system/sglang/sglang-unified-radix-tree.md`

### 1.1 Physical Storage and Logical Indexing
* **KV Pool (`memory_pool.py`)**: A continuously allocated tensor in GPU HBM containing non-per-request physical isolation [09_inference_system/sglang/sglang-kv-pool-management.md:88-91](). It supports MHA, MLA, and PageMajor envelopes [09_inference_system/sglang/sglang-kv-pool-management.md:105-111]().
* **Radix Tree (`radix_cache.py`)**: Organizes slot indices by token sequences (`TreeNode`), supporting path sharing, boundary-splitting without data copying, and `lock_ref` reference counting to protect active tokens from eviction [09_inference_system/sglang/sglang-kv-pool-management.md:114-165]().
* **UnifiedRadixTree (`unified_radix_cache.py`)**: Consolidates distinct trees (`RadixCache`, `MambaRadixCache`, `SWARadixCache`) into a single component-agnostic structure using `COMPONENT_REGISTRY` (`FULL`, `MAMBA`, `SWA`) [09_inference_system/sglang/sglang-unified-radix-tree.md:100-123](). Each component maintains an independent `UnifiedLRUList` [09_inference_system/sglang/sglang-unified-radix-tree.md:139-143]().

Sources: `09_inference_system/sglang/sglang-kv-pool-management.md`, `09_inference_system/sglang/sglang-unified-radix-tree.md`

---

## 2. Scheduler Mechanics, PrefillAdder and Chunked Prefill

The SGLang scheduler coordinates requests via a priority queue favoring Prefill over Decode phases, managed through strict token memory budgets.

### 2.1 Prefill Budget and Admission Control
* **PrefillAdder (`prefill_budget.py`)**: Evaluates token admission constraints using available GPU tokens plus evictable prefix cache memory [09_inference_system/kv_cache/01_concepts/capacity_planning/hbm_kv_pool_concurrency.md:41-54]().
* **`remaining_total`**: Computes available capacity by reserving space for prompt lengths, maximum new tokens, and page alignments (`new_token_ratio_tracker.py`) [09_inference_system/kv_cache/01_concepts/capacity_planning/hbm_kv_pool_concurrency.md:48-52]().
* **`retract_decode`**: Under acute memory pressure, the scheduler retracts active decode requests, forcing them back to waiting states or preempting them to reclaim HBM block allocations.

Sources: `09_inference_system/sglang/README.md`, `09_inference_system/kv_cache/01_concepts/capacity_planning/hbm_kv_pool_concurrency.md`

---

## 3. Overlap Execution (`event_loop_overlap`)

SGLang utilizes a CPU-GPU dual-pipeline framework to overlap asynchronous CPU request management and scheduling overheads with active GPU forward passes.

```mermaid
graph TD
    subgraph CPUSpace ["CPU Event Loop"]
        EL["event_loop_overlap"] -->| "get_next_batch_to_run" | RQ["result_queue"]
        FM["FutureMap"] -->| "relay input IDs" | GPUSpace
    end
    subgraph GPUSpace ["GPU Execution Pipeline"]
        FW["Model Forward Execution"] -->| "fetch batch inputs" | RQ
    end
```
*Figure 2: Dual-pipeline interaction separating CPU scheduling loops from GPU kernel execution.*

Sources: `09_inference_system/sglang/README.md`

---

## 4. SWA Branching-Point Cache

In hybrid attention topologies (e.g., DeepSeek models combining Full attention and Sliding Window Attention), KV caches maintain separate boundaries. SGLang resolves cache misses introduced by SWA window rollbacks using branching-point caches (`swa_branching_seqlen`) [09_inference_system/sglang/sglang-swa-branching-point-cache.md:11-17]().

```mermaid
graph TD
    subgraph MatchPhase ["Match & Finalize (`swa.py`)"]
        FR["Full Hit Length L"] -->| "page_align" | AP["aligned_seqlen"]
        AP -->|"compare > swa_boundary_len"| BR["swa_branching_seqlen"]
    end
    subgraph InsertPhase ["Cache Insertion (`swa.py`)"]
        BR -->|"prepare_for_caching_req"| IP["InsertParams.swa_branching_seqlen"]
        IP -->|"extend window insert"| TS["Tombstone / SWA Window Cache"]
    end
```
*Figure 3: Derivation of `swa_branching_seqlen` and window insertion workflow.*

Sources: `09_inference_system/sglang/sglang-swa-branching-point-cache.md`

---

## 5. DP Attention and Decode Context Parallelism (DCP)

To manage memory footprints and memory bandwidth constraints for massive MoE and ultra-long context models, SGLang implements two orthogonal parallelism axes [09_inference_system/sglang/sglang-dp-attention-dcp.md:5-17]().

```mermaid
graph TD
    subgraph DPAttention ["dp-attention (`dp_attention.py`)"]
        RReq["Requests Partitioned across DP Ranks"] -->| "Independent Attention" | MoE["Global Token All-Gather / MoE Router"]
    end
    subgraph DCPParallel ["Decode Context Parallelism (`comm.py`)"]
        Seq["Long Sequence Position p"] -->| "Owner Rule: p % c == r" | Shard["Local KV Shard Storage (1/c)"]
        Shard -->| "LSE-weighted Merge" | Out["Log-Sum-Exp Attention Output Synthesis"]
    end
```
*Figure 4: Parallelism axis layout separating DP attention request distribution from DCP sequence partitioning.*

Sources: `09_inference_system/sglang/sglang-dp-attention-dcp.md`, `09_inference_system/kv_cache/01_concepts/pd_transfer/03-dcp-pd-transfer.md`

* **dp-attention**: Partitions requests across data-parallel ranks while gathering tokens globally for MoE routing layers, reducing MLA KV replication overheads (`srt/layers/dp_attention.py`, `data_parallel_controller.py`) [09_inference_system/sglang/sglang-dp-attention-dcp.md:15-23]().
* **DCP**: Shards single-request sequence tokens across ranks using an owner-rule mapping (`p % c == r`), widening virtual address spaces (`kernels/ops/memory/virtual_slot.py`) and combining partial attention outputs via log-sum-exp (LSE) reductions (`kernels/ops/attention/dcp_kernels.py`) [09_inference_system/sglang/sglang-dp-attention-dcp.md:29-42]().

Sources: `09_inference_system/sglang/sglang-dp-attention-dcp.md`, `09_inference_system/kv_cache/01_concepts/pd_transfer/03-dcp-pd-transfer.md`

---

## 6. HiCache and HiSparse Integration

### 6.1 HiCache Multi-Tiered Storage
`HiCache` (`hiradix_cache.py`) bridges GPU HBM (L1), CPU DRAM (L2), and NVMe or remote storage (L3) [09_inference_system/sglang/README.md:11](). It uses `HiRadixTree` and `page_first` memory layouts to orchestrate zero-copy data migration, backup policies, and `load_back` recovery operations [09_inference_system/sglang/README.md:11]().

Sources: `09_inference_system/sglang/README.md`

### 6.2 HiSparse Selective Loading
`HiSparse` elevates sparse attention selection logic from attention kernels to the system coordinator layer via page-level selective loading (`swap_in_selected_pages`), fused top-k execution (`plan_topk_v2`), and dual-mode index translation (RAGGED/PAGED) [09_inference_system/sglang/README.md:18]().

Sources: `09_inference_system/sglang/README.md`

---

