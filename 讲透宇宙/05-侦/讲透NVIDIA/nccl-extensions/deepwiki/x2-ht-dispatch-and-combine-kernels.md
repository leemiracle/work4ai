<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nccl-extensions · extra page HT Dispatch and Combine Kernels · fetched 2026-11-24 -->

# HT Dispatch and Combine Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/ht_ep.cuh](nccl_ep/device/ht_ep.cuh)
- [nccl_ep/device/ht_ep_adapter.cu](nccl_ep/device/ht_ep_adapter.cu)
- [nccl_ep/device/ht_ep_adapter.cuh](nccl_ep/device/ht_ep_adapter.cuh)
- [nccl_ep/device/ht_ep_configs.cuh](nccl_ep/device/ht_ep_configs.cuh)
- [nccl_ep/device/jit/ht_combine_jit.cuh](nccl_ep/device/jit/ht_combine_jit.cuh)
- [nccl_ep/device/jit/ht_dispatch_jit.cuh](nccl_ep/device/jit/ht_dispatch_jit.cuh)
- [nccl_ep/tests/test_ht_combine_pp_interleave.cu](nccl_ep/tests/test_ht_combine_pp_interleave.cu)
- [nccl_ep/tests/test_ht_dispatch_pp_interleave.cu](nccl_ep/tests/test_ht_dispatch_pp_interleave.cu)

</details>



This page documents the High-Throughput (HT) expert parallelism dispatch and combine kernels, device-side structures, TMA-based pull/push stages, warp-specialized pipeline layouts, and local reduction/duplication primitives implemented in `nccl_ep/device/ht_ep.cuh` [nccl_ep/device/ht_ep.cuh:1-163]() and its associated JIT launchers and configurations [nccl_ep/device/jit/ht_dispatch_jit.cuh:1-165](), [nccl_ep/device/jit/ht_combine_jit.cuh:1-163](), [nccl_ep/device/ht_ep_configs.cuh:1-84]().

---

## 1. HT Core Device Structures and Constants

The HT architecture relies on compile-time configurable warp groups, memory region descriptors, and register-resident accumulator bounds defined in `ht_ep.cuh` and `ht_ep_configs.cuh`.

- **Accumulator Budget**: `NCCL_EP_COMBINE_MAX_ACC` defines the maximum number of register-resident `float2` accumulators (`acc_token_fp32[NUM_ACC]`) per thread, defaulting to `64` to fit within the `255`-register-per-thread budget while avoiding local memory spills for hidden dimensions up to `7168` [nccl_ep/device/ht_ep.cuh:14-27]().
- **Warp Specialization (`warp_group`)**: Cooperative work is divided among specialized warp groups (`GIN_GROUP`, `LSA_G2S_GROUP`, `LSA_S2G_GROUP`, `MAP_GROUP`, `PAD_GROUP`, `HEAD_EXTRA_GROUP`) parameterized by their warp count and starting warp rank [nccl_ep/device/ht_ep.cuh:141-157](), [nccl_ep/device/jit/ht_dispatch_jit.cuh:32-47]().
- **Configuration Defaults**: Global pipeline counts, stage depths, and SM allocations (e.g., `NCCL_EP_HT_DISPATCH_STAGES = 12`, `NCCL_EP_HT_COMBINE_RED_WARPS = 4`) govern the staging queues and ring buffers [nccl_ep/device/ht_ep_configs.cuh:17-59]().

Sources: [nccl_ep/device/ht_ep.cuh:14-163](), [nccl_ep/device/ht_ep_configs.cuh:1-84](), [nccl_ep/device/jit/ht_dispatch_jit.cuh:32-47]()

---

## 2. TMA Pull Stages and Ingest Pipelines

The pull dispatch path uses a read-once-scatter-many pattern mediated by `PullTmaStage`. A remote row is fetched via asynchronous bulk tensor memory access (`cp.async.bulk`) into per-warp shared memory and subsequently scattered to multiple Expert Memory (EM) slots.

### Data Flow and Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["RemoteGlobalMemory"] -->|"Remote Row Fetch"| B["PerWarpSmemBuffer"]
      B -->|"Scatter Store"| C["LocalEMSlots"]
    end
    subgraph "Code Entity Space"
      D["PullTmaStage<kRowBytes>"] -->|"issue() / load()"| E["cp.async.bulk"]
      E -->|"mbarrier arrival"| F["mbarrier_try_wait_parity"]
      F -->|"store()"| G["cp.async.bulk_commit_group"]
    end
```

- **`PullTmaStage::init`**: Initializes the 16B-aligned row buffer and per-warp `mbarrier` structure [nccl_ep/device/ht_ep.cuh:75-93]().
- **`PullTmaStage::issue` and `wait`**: Issues an asynchronous bulk copy from global to shared memory and blocks on `mbarrier_try_wait_parity` until transaction arrival [nccl_ep/device/ht_ep.cuh:103-121]().
- **`PullTmaStage::store`**: Commits asynchronous bulk stores from shared memory back to global EM target rows [nccl_ep/device/ht_ep.cuh:123-129]().
- **Flow Synchronization**: `bulk_wait_reads()` and `bulk_drain()` coordinate completion tracking without stalling the streaming pipeline [nccl_ep/device/ht_ep.cuh:63-71]().

Sources: [nccl_ep/device/ht_ep.cuh:43-130]()

---

## 3. Combine Reduce and Push Pipelines

Combine kernels (`combine_kernel_impl`) perform expert reduction and push-back of token partials. The warp allocation and pipeline geometry are orchestrated via `compute_combine_warp_layout` [nccl_ep/device/jit/ht_combine_jit.cuh:31-69]().

### Warp Group Organization in Combine

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Intra-LSA Reduction"] --> B["Cross-LSA Reduction"]
      B --> C["G2S Staging Pipeline"]
      C --> D["RDMA Push Transport"]
    end
    subgraph "Code Entity Space"
      E["LSA_RED_GROUP"] --> F["CROSS_LSA_RED_GROUP"]
      F --> G["LSA_G2S_GROUP"]
      G --> H["CROSS_LSA_G2S_GROUP"]
      H --> I["GIN_GROUP"]
    end
```

- **Accumulation Loops**: Reduction warps process token partials into thread-local float registers (`acc_token_fp32`), constrained by `NCCL_EP_COMBINE_MAX_ACC` [nccl_ep/device/ht_ep.cuh:14-27]().
- **Pipeline Stage Allocation**: Single-LSA teams prioritize deep G2S queues (`NCCL_EP_HT_COMBINE_LSA_STAGES_G2S = 12`), whereas multi-LSA RDMA configurations employ shallower pipelines (`NCCL_EP_HT_COMBINE_CROSS_LSA_STAGES_G2S = 4`) with dedicated cross-LSA RDMA warps (`CROSS_LSA_RDMA_GROUP_WARPS`) [nccl_ep/device/ht_ep_configs.cuh:41-52]().

Sources: [nccl_ep/device/ht_ep.cuh:14-27](), [nccl_ep/device/jit/ht_combine_jit.cuh:31-130](), [nccl_ep/device/ht_ep_configs.cuh:39-60]()

---

## 4. Local Permute, Duplicate, and Reduce Operations

When expert fanout requires local duplication or reduction (`NCCL_EP_HT_EM_LOCAL_DUP=1`), specialized pipelines handle intra-rank routing without traversing external interconnects [nccl_ep/device/ht_ep_configs.cuh:73-79]().

- **`local_dup` & `local_reduce`**: Configured with pipeline depths (`NCCL_EP_HT_LOCAL_DUP_PIPE_DEPTH = 8`, `NCCL_EP_HT_LOCAL_REDUCE_PIPE_DEPTH = 8`) [nccl_ep/device/ht_ep_configs.cuh:76-78]().
- **Warp Shuffle Broadcast**: `local_reduce` leverages `__shfl_sync` across lanes `0..PIPE_DEPTH-1` to broadcast cooperative G2S source lists directly within the warp, restricted to `PIPE_DEPTH <= 32` [nccl_ep/device/ht_ep_configs.cuh:80-84]().

Sources: [nccl_ep/device/ht_ep_configs.cuh:73-84]()

---

## 5. Warp Timing and JIT Launch Geometry

Runtime dispatch and combine execution paths are specialized via Just-In-Time compilation wrappers (`ht_dispatch_jit.cuh` and `ht_combine_jit.cuh`) [nccl_ep/device/jit/ht_dispatch_jit.cuh:1-165](), [nccl_ep/device/jit/ht_combine_jit.cuh:1-163]().

- **Dispatch Warp Layout (`compute_dispatch_warp_layout`)**: Calculates group warps for cross-LSA N2N, LSA G2S, LSA S2G, MAP tables, and PAD warps, ensuring a minimum of `kDispatchHeadWarps = 3` for barrier initialization and RDMA guarding [nccl_ep/device/jit/ht_dispatch_jit.cuh:32-81]().
- **Kernel Launchers (`launch_dispatch` / `launch_combine`)**: Assemble template instantiations matching the exact `lsa_team_size`, `hidden_dim`, quantization recipe, and layout (`NCCL_EP_LAYOUT_EXPERT_MAJOR`, `RANK_MAJOR`, `FLAT`) before invoking the compiled PTX entry point [nccl_ep/device/jit/ht_dispatch_jit.cuh:161-165](), [nccl_ep/device/jit/ht_combine_jit.cuh:132-145]().

Sources: [nccl_ep/device/jit/ht_dispatch_jit.cuh:32-165](), [nccl_ep/device/jit/ht_combine_jit.cuh:31-145]()

---

