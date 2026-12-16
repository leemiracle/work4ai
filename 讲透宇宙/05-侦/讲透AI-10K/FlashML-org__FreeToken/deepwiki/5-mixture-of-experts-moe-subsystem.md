<!-- source: DeepWiki mcp.deepwiki.com · repo FlashML-org/FreeToken · page 5 Mixture-of-Experts (MoE) Subsystem · fetched 2026-11-19 -->

# Mixture-of-Experts (MoE) Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models.md](docs/models.md)
- [python/freetoken/kernel/backend.py](python/freetoken/kernel/backend.py)
- [python/freetoken/layers/moe.py](python/freetoken/layers/moe.py)
- [python/freetoken/models/glm4_moe/moe.py](python/freetoken/models/glm4_moe/moe.py)
- [python/freetoken/models/glm5_next/moe.py](python/freetoken/models/glm5_next/moe.py)
- [python/freetoken/models/glm_moe_dsa/moe.py](python/freetoken/models/glm_moe_dsa/moe.py)
- [python/freetoken/models/minimax_m3/moe.py](python/freetoken/models/minimax_m3/moe.py)
- [python/freetoken/models/register.py](python/freetoken/models/register.py)
- [python/freetoken/moe/fused.py](python/freetoken/moe/fused.py)
- [tests/moe/test_fused_moe.py](tests/moe/test_fused_moe.py)

</details>



The Mixture-of-Experts (MoE) subsystem manages the lifecycle, routing layers, and execution strategies for sparse expert models. It supports various hardware residency configurations and quantization formats (such as FP8, NVFP4, and MXFP4), abstracting execution complexity behind unified operator interfaces [docs/models.md:37-50]().

---

## Execution Strategies and Routing Layers

FreeToken provides multiple MoE execution strategies configurable via `--moe-strategy` (with `--moe-backend` accepted as an alias) [docs/models.md:37-50]():

| Strategy | Description | Code Reference |
| :--- | :--- | :--- |
| `fused` | All expert weights are fully resident in GPU VRAM, utilizing optimized Triton grouped GEMM kernels. | [python/freetoken/moe/fused.py:192-381]() |
| `offload` | Expert weights reside in pinned host RAM, managed via a GPU-resident LRU cache (`OffloadMoeCache`) with PCIe streaming on cache misses. | [docs/models.md:41-43]() |
| `cpu` | Expert computations for cache misses are offloaded entirely to a multi-threaded host CPU executor. | [docs/models.md:44]() |
| `hybrid` | A bandwidth-adaptive backend that overlaps PCIe weight transfers to the GPU with simultaneous CPU compute for a calculated fraction of experts. | [docs/models.md:45-46]() |
| `auto` | Automatically resolves to `fused` for dense architectures and `offload` (upgraded to `hybrid` when a benchmark profile recommends it) for sparse MoE models. | [docs/models.md:47-50]() |

Routing is handled by model-specific blocks—such as `Glm5NextSparseBlock` [python/freetoken/models/glm5_next/moe.py:29-50]() and `MiniMaxM3SparseMoeBlock` [python/freetoken/models/minimax_m3/moe.py:31-62]()—which compute top-$k$ routing scores, biases, and group-limited selections before dispatching tokens to `MoELayer` or `OffloadMoELayer` [python/freetoken/layers/moe.py:29-185]().

### System Entity Map: MoE Execution Strategies

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLStrategy["MoE Execution Strategy"]
        NLRouter["Router and Top-K Selection"]
        NLExecution["Expert GEMM Computation"]
    end

    subgraph "Code Entity Space"
        EngineConfig["EngineConfig (--moe-strategy) (python/freetoken/engine/engine.py:16)"]
        TopKRouter["fused_topk (python/freetoken/moe/fused.py:33-45)"]
        ResidentLayer["MoELayer (python/freetoken/layers/moe.py:29-146)"]
        OffloadLayer["OffloadMoELayer (python/freetoken/layers/moe.py:148-185)"]
        FusedImpl["fused_experts_impl (python/freetoken/moe/fused.py:192-382)"]
    end

    NLStrategy --> EngineConfig
    NLRouter --> TopKRouter
    NLExecution --> ResidentLayer
    NLExecution --> OffloadLayer
    EngineConfig -- "dispatches" --> ResidentLayer
    EngineConfig -- "dispatches" --> OffloadLayer
    TopKRouter -- "routes" --> ResidentLayer
    ResidentLayer -- "executes" --> FusedImpl
```
**Sources:** [docs/models.md:37-50](), [python/freetoken/layers/moe.py:29-185](), [python/freetoken/moe/fused.py:33-45]()

---

## Expert Bank Lifecycle and Residency

Expert weights are organized into sharded host memory allocations known as expert banks. The cache infrastructure supports both standard HuggingFace `safetensors` checkpoints and pre-converted FreeToken Weight (`FTW`) formats [docs/models.md:53-56](). 

Weights are pinned in host RAM (`ExpertBank`/`HostBank`) and transferred asynchronously via batched memory operations into the GPU-resident cache (`OffloadMoeCache`) [docs/models.md:41-43](). 

For full technical details on cache residency, parallel `O_DIRECT` loading, LRU eviction policies, and format repacking, see [Expert Banks and Offload Cache](#5.1).

### System Entity Map: Expert Storage and Residency

```mermaid
graph LR
    subgraph "Natural Language Space"
        DiskStorage["Disk Checkpoint Storage"]
        HostResidency["Host RAM Residency"]
        GPUCache["GPU LRU Cache"]
    end

    subgraph "Code Entity Space"
        FTWReader["FTWReader (python/freetoken/checkpoint/reader.py)"]
        HostBank["ExpertBank (python/freetoken/moe/offload_cache.py)"]
        OffloadCache["OffloadMoeCache (python/freetoken/moe/offload_cache.py)"]
    end

    DiskStorage --> FTWReader
    FTWReader -- "loads into" --> HostBank
    HostBank -- "pins in RAM" --> OffloadCache
    OffloadCache -- "caches via PCIe" --> GPUCache
```
**Sources:** [docs/models.md:53-56](), [python/freetoken/moe/offload_cache.py:17-78]()

---

## The $q^*$ Bandwidth-Adaptive Policy

When running under the `hybrid` execution strategy, FreeToken calculates an optimal `fetch_fraction` to balance work between PCIe transfers and host CPU compute [docs/models.md:45-46](). This policy is calibrated using system profiling data collected via `ft bench bw` [docs/models.md:46]().

For detailed coverage of the `CpuMoeExecutor` thread pool, PCIe-compute overlap mechanics, and the bandwidth-adaptive policy, see [CPU MoE Executor and Hybrid Backend](#5.2).

Sources: [docs/models.md:37-50]()

---

## Child Pages

- **[Expert Banks and Offload Cache](#5.1)** — Loading expert weights from disk (FTW fast path vs safetensors), pinned host RAM ExpertBanks/HostBank residency, GPU OffloadMoeCache with LRU eviction, parallel O_DIRECT loading, NVFP4 repacking.
- **[CPU MoE Executor and Hybrid Backend](#5.2)** — CpuMoeExecutor thread pool, hybrid fetch-fraction calculation from benchbw profiles, overlap of PCIe transfers with CPU compute.

---

