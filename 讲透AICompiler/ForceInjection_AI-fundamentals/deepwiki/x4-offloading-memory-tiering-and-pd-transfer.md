<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · extra page Offloading, Memory Tiering and PD Transfer · fetched 2026-11-17 -->

# Offloading, Memory Tiering and PD Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/assets/mtier-directkv-zerocopy.svg](09_inference_system/assets/mtier-directkv-zerocopy.svg)
- [09_inference_system/assets/mtier-ellm-elastic-pool.svg](09_inference_system/assets/mtier-ellm-elastic-pool.svg)
- [09_inference_system/assets/mtier-future-unified-namespace.svg](09_inference_system/assets/mtier-future-unified-namespace.svg)
- [09_inference_system/assets/mtier-neo-cpu-attention.svg](09_inference_system/assets/mtier-neo-cpu-attention.svg)
- [09_inference_system/assets/mtier-panorama-four-takes.svg](09_inference_system/assets/mtier-panorama-four-takes.svg)
- [09_inference_system/assets/mtier-strata-io-schedule.svg](09_inference_system/assets/mtier-strata-io-schedule.svg)
- [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md](09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md)
- [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md](09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md)
- [09_inference_system/kv_cache/04_memory_tiering/directkv.md](09_inference_system/kv_cache/04_memory_tiering/directkv.md)
- [09_inference_system/kv_cache/04_memory_tiering/ellm.md](09_inference_system/kv_cache/04_memory_tiering/ellm.md)
- [09_inference_system/kv_cache/04_memory_tiering/memory-tiering-overview.md](09_inference_system/kv_cache/04_memory_tiering/memory-tiering-overview.md)
- [09_inference_system/kv_cache/04_memory_tiering/neo.md](09_inference_system/kv_cache/04_memory_tiering/neo.md)
- [09_inference_system/kv_cache/04_memory_tiering/references/directkv-report.md](09_inference_system/kv_cache/04_memory_tiering/references/directkv-report.md)
- [09_inference_system/kv_cache/04_memory_tiering/references/ellm-report.md](09_inference_system/kv_cache/04_memory_tiering/references/ellm-report.md)
- [09_inference_system/kv_cache/04_memory_tiering/references/neo-report.md](09_inference_system/kv_cache/04_memory_tiering/references/neo-report.md)
- [09_inference_system/kv_cache/04_memory_tiering/references/papers/directkv-osdi26.pdf](09_inference_system/kv_cache/04_memory_tiering/references/papers/directkv-osdi26.pdf)
- [09_inference_system/kv_cache/04_memory_tiering/references/papers/ellm-arxiv-2506.15155.pdf](09_inference_system/kv_cache/04_memory_tiering/references/papers/ellm-arxiv-2506.15155.pdf)
- [09_inference_system/kv_cache/04_memory_tiering/references/papers/neo-arxiv-2411.01142.pdf](09_inference_system/kv_cache/04_memory_tiering/references/papers/neo-arxiv-2411.01142.pdf)
- [09_inference_system/kv_cache/04_memory_tiering/references/papers/strata-osdi26.pdf](09_inference_system/kv_cache/04_memory_tiering/references/papers/strata-osdi26.pdf)
- [09_inference_system/kv_cache/04_memory_tiering/references/strata-report.md](09_inference_system/kv_cache/04_memory_tiering/references/strata-report.md)
- [09_inference_system/kv_cache/04_memory_tiering/strata.md](09_inference_system/kv_cache/04_memory_tiering/strata.md)

</details>



## Purpose and Scope

This document covers section 6.2.2 of the AI-fundamentals knowledge base, focusing on advanced GPU memory tiering, offloading mechanisms, disaggregated prefill (PD) architectures, KV transfer protocols, and high-performance caching backends. As large language models scale to hundreds of thousands of context tokens, GPU High Bandwidth Memory (HBM) becomes a bottleneck. This page details four state-of-the-art memory tiering paradigms (**DirectKV**, **NEO**, **eLLM**, and **Strata**), enterprise-grade global KV stores (**Mooncake** and **LMCache**), and disaggregated prefill transfer frameworks (**NIXL**, **DCP relay**, and 4-axis handoff pipelines).

---

## 1. Memory Tiering Microarchitecture & L1-L4 Tiering

When KV cache overflows HBM, traditional systems use swap buffers or layer-by-layer page swapping, introducing severe interconnect latency and pipeline bubbles. Modern architectures break this constraint through zero-copy execution, compute offloading, unified memory abstractions, and GPU-assisted I/O schedulers.

### 1.1 DirectKV: Zero-Copy KV Offloading (OSDI '26)
DirectKV removes the traditional HBM staging buffer (`staging buffer`) entirely, allowing GPU attention kernels to read CPU-resident pinned KV cache directly via high-bandwidth interconnects like NVLink-C2C [09_inference_system/kv_cache/04_memory_tiering/directkv.md:1-17]().

*   **CPU-Aware Tiling**: Reverses the traditional matrix multiplication operand roles. The CPU-side $B$ tile (KV cache) is fetched once and reused across all index blocks, reducing CPU-to-GPU traffic from $O(n^3)$ to $O(n^2)$ [09_inference_system/kv_cache/04_memory_tiering/directkv.md:28-32]().
*   **Warp-Level Pipelining**: Employs three warp groups (`producer`, `consumer`, `storer`) where producers fetch tiles from host memory via TMA (Tensor Memory Accelerator) while consumers compute attention [09_inference_system/kv_cache/04_memory_tiering/directkv.md:36-41]().
*   **Kernel Fusion**: Fuses QKV projection with the attention kernel, keeping generated K/V tensors in Shared Memory (SMEM) to eliminate redundant round-trips to CPU memory [09_inference_system/kv_cache/04_memory_tiering/directkv.md:43-45]().

```mermaid
graph TD
    CPUMem["CPUDRAM_KVcache_Pinned"] -->| "NVLink-C2C Direct Read" | DirectKernel["DirectKV_AttentionKernel"]
    DirectKernel -->| "CPU-aware Tiling & SMEM" | SMEM["GPU_SMEM_Tensors"]
    SMEM -->| "Warp-Level Pipeline" | GPUEngine["GPU_HBM_Computation"]
```
*Sources: `09_inference_system/kv_cache/04_memory_tiering/directkv.md:1-55`*

### 1.2 NEO: Offloading Decoding Attention to CPU (MLSys '25)
NEO targets resource-constrained GPUs (such as T4 or A10G) where KV cache limits the maximum batch size. It observes that decoding attention is memory-bandwidth-bound on both hardware types, but the bandwidth gap between GPUs and host CPUs is much narrower (~3x) than their compute gap (~100x) [09_inference_system/kv_cache/04_memory_tiering/neo.md:1-18]().

*   **Asymmetric Pipelining**: Partitions KV cache into GPU-cache and CPU-cache. Decoding attention computations are delegated to host CPUs (`PACPU`), while linear layers and prefill stay on the GPU [09_inference_system/kv_cache/04_memory_tiering/neo.md:39-49]().
*   **Load-Aware Scheduling**: Every iteration, the scheduler constructs two sub-batches and balances execution times ($T_{ca0} \le T_{l1} + T_{ga0}$) to prevent CPU or GPU starvation [09_inference_system/kv_cache/04_memory_tiering/neo.md:64-95]().

```mermaid
graph TD
    Batch0["Batch_0_GPU_Linear_Prefill"] -->| "Layer-wise Swapping" | PCIeBus["PCIe_NVLink_Bus"]
    Batch1["Batch_1_CPU_DecodingAttn"] -->| "PACPU Execution" | CPURuntime["Host_CPU_Execution"]
    PCIeBank["CPU_Cache_KVStore"] --> Batch1
```
*Sources: `09_inference_system/kv_cache/04_memory_tiering/neo.md:1-95`*

### 1.3 eLLM: Elastic Memory Management (DAC '26)
eLLM addresses **space-wise internal fragmentation** caused by isolating activation memory pools (pre-allocated for worst-case contexts like 200K tokens) from KV cache pools [09_inference_system/kv_cache/04_memory_tiering/ellm.md:1-17]().

*   **eTensor Abstraction**: Logical isolation is maintained for KV and activations, but both share a unified physical memory pool [09_inference_system/kv_cache/04_memory_tiering/ellm.md:27-36]().
*   **Inflation and Deflation**: When KV pools exhaust physical blocks, `inflation` reclaims memory from the activation pool via lightweight GC and ownership transfer without data movement [09_inference_system/kv_cache/04_memory_tiering/ellm.md:44-50]().
*   **CPU DRAM Fallback**: Excess KV cache is offloaded to host DRAM during prefill, hiding transfer overhead behind $O(N^2)$ self-attention computations [09_inference_system/kv_cache/04_memory_tiering/ellm.md:52-56]().

```mermaid
graph TD
    KVAllocReq["KV_Allocation_Request"] -->| "Pool Exhausted" | InflationEngine["eLLM_Inflation_Engine"]
    InflationEngine -->| "Memory Reclamation" | ActivationPool["Activation_Memory_Pool"]
    ActivationPool -->| "Ownership Transfer" | UnifiedPool["Unified_Physical_Pool"]
    UnifiedPool -->| "On-demand Remapping" | VMMManager["GPU_VMM_Manager"]
```
*Sources: `09_inference_system/kv_cache/04_memory_tiering/ellm.md:1-55`*

### 1.4 Strata: Hierarchical Context Caching (OSDI '26)
Strata resolves the tension between fine-grained PagedAttention page sizes (1–32 tokens, which underutilize interconnect bandwidth) and large transfer requirements [09_inference_system/kv_cache/04_memory_tiering/strata.md:1-13]().

*   **GPU-Assisted I/O**: Replaces `cudaMemcpyAsync` with custom CUDA kernels (`GPU_assisted_IO_kernel`) utilizing thousands of threads to copy 128-byte chunks, achieving high throughput with minimal SM interference [09_inference_system/kv_cache/04_memory_tiering/strata.md:29-33]().
*   **Layout Transformation**: Translates between host/disk `page-first` layout and GPU `layer-first` layout on the fly during transfer [09_inference_system/kv_cache/04_memory_tiering/strata.md:37-39]().
*   **Cache-Aware Scheduler**: Integrates `delay hit` avoidance via transient nodes, load/compute balancing (`loading_bound`), and bubble-filling decoding batches [09_inference_system/kv_cache/04_memory_tiering/strata.md:41-53]().

```mermaid
graph TD
    HiRadixTree["HiRadixTree_TransientNode"] -->| "Delay Hit Check" | SchedCore["Strata_Scheduler"]
    SchedCore -->| "Load/Compute Ratio" | DeprioList["Deprioritized_Queue"]
    SchedCore -->| "Bundle Hit Match" | GPUKernel["GPU_Assisted_IO_Kernel"]
    GPUKernel -->| "Layer-first to Page-first" | StorageTier["Hierarchical_Storage_Tier"]
```
*Sources: `09_inference_system/kv_cache/04_memory_tiering/strata.md:1-58`*

---

## 2. Backend Storage Architectures: LMCache and Mooncake

### 2.1 Mooncake: KVCache-Centric Disaggregated Architecture
Developed by Moonshot AI for Kimi, Mooncake pools underutilized cluster resources (CPU DRAM, SSD, and NICs) into a centralized global KV cache [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md:1-8]().

*   **Conductor Scheduler**: Estimates transfer, queue, and prefill execution times (`T_transfer + T_queue + T_prefill`) to select optimal prefill instances based on prefix matching length [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md:64-70]().
*   **Chunked Pipeline Parallel (CPP)**: Splits long-context prefill inputs into large chunks (e.g., >1000 tokens) processed across pipeline stages to maximize Model Floating-Point Utilization (MFU) [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md:57-59]().
*   **Mooncake Store**: Uses content-addressed block hashing and LRU eviction policies, achieving global cache hit rates up to 2.36× higher than local DRAM [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md:38-44]().

### 2.2 LMCache and Compression Backends
LMCache provides modular backends for cross-instance and hierarchical storage tiering. It integrates streaming compression algorithms like **CacheGen** (reducing KV transmission volume by up to 4.3× with <2% accuracy loss) and manages deduplicated cache blocks across distributed serving nodes [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:35-41]().

---

## 3. Disaggregated Prefill KV Transfer, NIXL, and DCP Relay

In disaggregated prefill/decode (PD) deployments, state handoff efficiency determines overall serving throughput [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:1-18](). The optimization space spans four distinct axes:

```mermaid
graph TD
    PDHandoff["PD_State_Handoff"] --> Axis1["Compression: FP8 / CacheGen"]
    PDHandoff --> Axis2["Overlap: Chunk-wise Pipeline / Metadata First"]
    PDHandoff --> Axis3["Reuse: Cache-aware Routing / Deduplication"]
    PDHandoff --> Axis4["Isolation: Traffic Shaping / GPU Staging Buffers"]
```
*Sources: `09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:19-30`*

*   **Compression Axis**: Quantizes KV to FP8 or utilizes streaming codecs to reduce over-the-wire payload [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:35-40]().
*   **Overlap Axis**: Implements chunk-wise pipelines where each completed prefill chunk (`send_kv_chunk`) is transmitted concurrently with subsequent prefill calculations [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:53-57](). Control-plane metadata flows ahead via separate ZMQ channels to pre-allocate decode-side page tables (`DecodePreallocQueue`) [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:64-66]().
*   **Reuse Axis**: Utilizes cache-aware routers (e.g., `llm-d`, Mooncake Conductor) to match incoming request prefixes with existing remote store states, avoiding redundant transmission [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:71-82]().
*   **Isolation Axis**: Prevents RDMA data transfers from colliding with tensor-parallel all-reduce operations by staging data through dedicated GPU memory buffers [09_inference_system/kv_cache/01_concepts/pd_transfer/02-pd-state-handoff-optimization-map.md:90-93]().

---

## 4. Layer-wise Pipelines and Prefetching

Layer-wise pipelines decouple monolithic tensor transfers into asynchronous, per-layer streams. 

### 4.1 Execution Mechanics
1. **Asynchronous Computation and Handoff**: As each transformer layer completes its prefill forward pass, its KV cache block triggers an immediate asynchronous network copy (`cudaMemcpyAsync` or direct RDMA push) [09_inference_system/kv_cache/04_memory_tiering/neo.md:43-45]().
2. **Double-Buffering & Event Synchronization**: CUDA events (`cudaEvent_t`) synchronize layer readiness between the compute stream and the I/O transfer stream, allowing decoding compute cycles to hide memory fetch latency [09_inference_system/kv_cache/04_memory_tiering/strata.md:4-8]().
3. **Prefetching Policy**: Prefetch controllers monitor request queue headers and initiate background retrieval from SSD/DRAM storage tiers prior to the execution window, mitigating initial tail latencies (TTFT) [09_inference_system/kv_cache/04_memory_tiering/strata.md:5-7]().

---

## 5. Summary Table of Tiering Paradigms

| System / Paper | Core Innovation | Primary Interconnect Target | Key Performance Metric |
| :--- | :--- | :--- | :--- |
| **DirectKV** (OSDI '26) | Zero-copy direct read, CPU-aware tiling | NVLink-C2C (900 GB/s) | 43% lower HBM footprint, 1.2× speedup [09_inference_system/kv_cache/04_memory_tiering/directkv.md:7-17]() |
| **NEO** (MLSys '25) | Offload decoding attention to host CPU | PCIe / Host bus | Up to 7.5× peak throughput on T4 [09_inference_system/kv_cache/04_memory_tiering/neo.md:7-9]() |
| **eLLM** (DAC '26) | eTensor unified physical pool, inflation | PCIe / DRAM | 2.32× decoding throughput, 2.5× goodput [09_inference_system/kv_cache/04_memory_tiering/ellm.md:9-78]() |
| **Strata** (OSDI '26) | GPU-assisted I/O, cache-aware scheduler | PCIe 5.0 / NVLink | Up to 5× peak throughput over baseline [09_inference_system/kv_cache/04_memory_tiering/strata.md:9-67]() |

---

## Glossary

*   **eTensor**: eLLM's memory abstraction combining separate logical activations and KV cache into a unified physical pool [09_inference_system/kv_cache/04_memory_tiering/ellm.md:27-33]().
*   **DirectKV**: Zero-copy offloading mechanism eliminating GPU staging buffers for direct CPU KV access [09_inference_system/kv_cache/04_memory_tiering/directkv.md:7-15]().
*   **Conductor**: Mooncake's global KV-aware scheduler calculating cost-based route estimations [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md:7-19]().
*   **Delay Hit**: Caching phenomenon where concurrent requests miss on an in-flight object; mitigated via transient nodes [09_inference_system/kv_cache/04_memory_tiering/strata.md:19-45]().
*   **CPP (Chunked Pipeline Parallel)**: Moonshot AI's technique for splitting long prefill inputs across pipeline node groups [09_inference_system/kv_cache/02_systems/mooncake/mooncake_architecture.md:57-59]().

---

