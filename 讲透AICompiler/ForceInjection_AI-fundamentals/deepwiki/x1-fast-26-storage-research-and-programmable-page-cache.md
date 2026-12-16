<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · extra page FAST'26 Storage Research and Programmable Page Cache · fetched 2026-11-17 -->

# FAST'26 Storage Research and Programmable Page Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09_inference_system/assets/pgc-04-kv-quadrant.png](09_inference_system/assets/pgc-04-kv-quadrant.png)
- [09_inference_system/assets/pgc-05-aiturbo-arch.png](09_inference_system/assets/pgc-05-aiturbo-arch.png)
- [09_inference_system/assets/pgc-06-solidattention.png](09_inference_system/assets/pgc-06-solidattention.png)
- [09_inference_system/assets/pgc-07-bidaw.png](09_inference_system/assets/pgc-07-bidaw.png)
- [09_inference_system/assets/pgc-08-cacheslide.png](09_inference_system/assets/pgc-08-cacheslide.png)
- [09_inference_system/deployment/fast26-programmable-page-cache.md](09_inference_system/deployment/fast26-programmable-page-cache.md)
- [09_inference_system/kv_cache/03_fast26/aiturbo.md](09_inference_system/kv_cache/03_fast26/aiturbo.md)
- [09_inference_system/kv_cache/03_fast26/bidaw.md](09_inference_system/kv_cache/03_fast26/bidaw.md)
- [09_inference_system/kv_cache/03_fast26/cacheslide.md](09_inference_system/kv_cache/03_fast26/cacheslide.md)
- [09_inference_system/kv_cache/03_fast26/fast26-kv-storage-five-scenarios.md](09_inference_system/kv_cache/03_fast26/fast26-kv-storage-five-scenarios.md)
- [09_inference_system/kv_cache/03_fast26/references/aiturbo-report.md](09_inference_system/kv_cache/03_fast26/references/aiturbo-report.md)
- [09_inference_system/kv_cache/03_fast26/references/bidaw-report.md](09_inference_system/kv_cache/03_fast26/references/bidaw-report.md)
- [09_inference_system/kv_cache/03_fast26/references/cacheslide-report.md](09_inference_system/kv_cache/03_fast26/references/cacheslide-report.md)
- [09_inference_system/kv_cache/03_fast26/references/solidattention-report.md](09_inference_system/kv_cache/03_fast26/references/solidattention-report.md)
- [09_inference_system/kv_cache/03_fast26/solidattention.md](09_inference_system/kv_cache/03_fast26/solidattention.md)

</details>



## Purpose and Scope
This document provides a comprehensive technical synthesis of storage research presented at FAST'26 (24th USENIX Conference on File and Storage Technologies) focusing on AI and Large Language Model (LLM) serving workloads. It examines five distinct KV-storage and model-loading scenarios where traditional memory-resident abstractions fail, analyzing the underlying hardware-software conflicts, system architectures, data flows, and code/runtime entities. The scope covers edge computing (SolidAttention), agentic workflows (CacheSlide), interactive multi-round dialog (Bidaw), disaggregated cloud data centers (AITurbo), and MaaS cold-start model loading (Programmable Page Cache / modelFS).

---

## 1. Overview: The Five KV-Storage Scenarios and Quadrant Framework
When LLM infrastructure encounters memory constraints, KV caches and model weights must spill over to secondary storage (SSDs or disaggregated remote nodes). Standard operating system storage stacks and naive caching primitives fail in these scenarios due to a mismatch between fine-grained, dynamic AI access patterns and coarse-grained storage optimization. 

The FAST'26 "AI and LLMs" sessions highlighted that no single solution fits all deployment tiers. Instead, five distinct scenarios address specific systemic friction points across edge devices, autonomous agents, consumer chat services, enterprise cloud infrastructure, and cluster initialization [09_inference_system/kv_cache/03_fast26/fast26-kv-storage-five-scenarios.md:1-24]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PC["AI PC Memory Constrained"]
        Agent["Agentic Workflow"]
        Chat["Interactive Dialog"]
        Cloud["Disaggregated Cloud"]
        MaaS["Model Cold Start"]
    end

    subgraph "Code_Entity_Space"
        SA["SolidAttention: KVConsolidator / SpeculativePrefetcher"]
        CS["CacheSlide: CCPE / WCA / SLIDE"]
        BD["Bidaw: disk-HRRN Scheduler / GhostCache"]
        AT["AITurbo: group_putfile / BilinearWritePlanner"]
        PPC["PPC/modelFS: RFS / CPRT / MAIO"]
    end

    PC --> SA
    Agent --> CS
    Chat --> BD
    Cloud --> AT
    MaaS --> PPC
```
*(Sources: `09_inference_system/kv_cache/03_fast26/fast26-kv-storage-five-scenarios.md:1-24`())*

---

## 2. SolidAttention: Low-Latency SSD-Based Serving on Memory-Constrained PCs
On edge devices and AI PCs with 8–16 GB of main memory, running a modern LLM (e.g., Llama-3.1-8B) with a 128k context window requires over 16 GB of KV cache alone—exceeding weight footprints by 4x. Naive offloading suffers because dynamic sparse attention produces fine-grained random I/O, whereas SSDs achieve optimal bandwidth only under coarse-grained sequential operations [09_inference_system/kv_cache/03_fast26/solidattention.md:1-17]().

### Core Implementation and Data Flow
SolidAttention resolves this root conflict through three tightly coupled components:
1. **`KV Consolidator`**: Interleaves Key and V vectors at the token granularity (`k/v pair`). At model initialization, projection weights for K and V are pre-concatenated into a unified tensor, executing a single matrix multiplication that directly outputs interleaved layouts. Kernel execution uses a fixed stride (`2H`, where `H` is the hidden dimension) to logically separate tensors without physical rearrangement, incurring ≤2% runtime overhead [09_inference_system/kv_cache/03_fast26/solidattention.md:25-33]().
2. **`Speculative Prefetcher`**: Exploits the empirical observation that adjacent sparse attention iterations share ~81% of block selection choices. It classifies blocks into deterministic initialization/local windows and speculative top-$k$ selected blocks, fetching speculative blocks during attention execution gaps [09_inference_system/kv_cache/03_fast26/solidattention.md:25-36]().
3. **`SSD-aware Scheduler`**: Decomposes attention layers into fine-grained microtasks (`q_proj`, `kv_proj`, `store`, `prefetch`, `select`, `load`), constructs a Direct Acyclic Graph (DAG) for critical-path scheduling, and uses Latest Start Time (LST) prioritization alongside synchronized buffer reuse [09_inference_system/kv_cache/03_fast26/solidattention.md:37-38]().

```mermaid
graph TD
    subgraph "Execution_Pipeline"
        QP["q_proj"] --> SEL["select"]
        SEL --> LD["load_missing_blocks"]
        KVP["kv_proj"] --> ST["store_kv_pair"]
        LD --> ATTN["attention_kernel"]
        ST --> ATTN
    end

    subgraph "Storage_Layer"
        SSD["NVMe_SSD_Storage"] -->|Interleaved_Read| LD
        ST -->|Strided_2H_Write| SSD
    end
```
*(Sources: `09_inference_system/kv_cache/03_fast26/solidattention.md:13-38`())*

---

## 3. CacheSlide: Cross Position-Aware KV Cache Reuse for Agent Workflows
Agentic workflows (e.g., Reflexion, MemGPT, SWE-Agent) construct multi-turn prompts consisting of system prompts, updated user logs, and fixed tool specifications. While prefix caching works well for static text, agent updates cause **RPDC (Relative-Position-Dependent Caching)**: reusable segments maintain consistent relative ordering, but their absolute token positions drift continuously between turns [09_inference_system/kv_cache/03_fast26/cacheslide.md:1-10]().

### Core Implementation and Data Flow
CacheSlide bypasses Position-Mismatch Key-Value Deviation (PMKD) via three mechanisms integrated into an extended vLLM 0.8.5 runtime:
1. **`CCPE (Chunked Contextual Position Encoding)`**: Replaces absolute RoPE embeddings with CoPE (Contextual Position Encoding) where adjacent tokens share indices, making KV representations robust to position shifts. Adapter-based continued pretraining updates attention weights without altering the base model backbone [09_inference_system/kv_cache/03_fast26/cacheslide.md:29]().
2. **`WCA (Weighted Correction Attention)`**: Rather than recomputing all tokens, Layer 1 performs full prefill, calculates token-level deviation scores, and selects ~12% of tokens with the highest deviation for partial recomputation. Every 4 layers, a CKSim cosine-similarity gate purges converged tokens from the recomputation set [09_inference_system/kv_cache/03_fast26/cacheslide.md:31]().
3. **`SLIDE (Spill-awareness & Intra-layer Decoupling)`**: Decouples layer-level read and write queues to eliminate serialization locks. During eviction pressures, clean pages are spilled first, while dirty pages containing selected correction tokens are coalesced into sequential SSD writes [09_inference_system/kv_cache/03_fast26/cacheslide.md:33]().

```mermaid
graph TD
    subgraph "Agent_Request"
        Prompt["System + Updated + Fixed Segments"] --> CCPE["CCPE Chunking Engine"]
    end
    subgraph "Compute_Engine"
        CCPE --> HashLookup["Hash Map KV Retrieval"]
        HashLookup --> WCA["WCA 12퍼_Token_Correction"]
        WCA --> Gate["CKSim_Gating_Every_4_Layers"]
    end
    subgraph "Storage_Tier"
        Gate --> SLIDE["SLIDE Dirty Page Eviction"]
        SLIDE --> NVMe["SSD Spill Buffer"]
    end
```
*(Sources: `09_inference_system/kv_cache/03_fast26/cacheslide.md:25-33`())*

---

## 4. Bidaw: Two-Tier Storage Scheduling for Interactive Dialog
In interactive multi-round dialog systems, storing historical KV caches across a two-tier hierarchy (Host DRAM performance layer + SSD capacity layer) introduces severe tail latency and throughput degradation when computation engines and storage layers operate without mutual awareness [09_inference_system/kv_cache/03_fast26/bidaw.md:1-10]().

### Core Implementation and Data Flow
Bidaw introduces bidirectional computation-storage awareness:
1. **`disk-HRRN Scheduler`**: Separates requests into a `ready` queue (serviced immediately via FCFS) and a `preparing` queue governed by the disk-HRRN response ratio formula (`Response Ratio = 1 + (Wait Time / KV Size)`). Small KV requests are prioritized while preventing starvation of large requests [09_inference_system/kv_cache/03_fast26/bidaw.md:27]().
2. **`Reply-Length Predictive Eviction`**: Utilizes the linguistic insight that longer generated model replies correlate with longer user reading/thinking times (Spearman rank correlation 0.94–0.98). A ghost cache simulates Belady's optimal eviction to estimate hit probabilities across weight-distance buckets, evicting KV caches with the lowest total hit potential [09_inference_system/kv_cache/03_fast26/bidaw.md:29-35]().
3. **`Selective Tensor Caching`**: Evaluates intermediate tensor formats to cache only those with high storage-to-computation cost-efficiency ratios (e.g., tensor format index 6 scoring ~51.0) [09_inference_system/kv_cache/03_fast26/bidaw.md:33]().

```mermaid
graph TD
    subgraph "Computation_Scheduler"
        Req["Incoming Dialog Request"] --> QCheck{"KV in DRAM?"}
        QCheck -- "Yes" --> Ready["Ready Queue (FCFS)"]
        QCheck -- "No" --> Prep["Preparing Queue (disk-HRRN)"]
        Prep --> SSDLoad["Background SSD Prefetch"]
        SSDLoad --> Ready
    end
    subgraph "Storage_Eviction"
        Gen["Model Generation Reply"] --> Len["Reply Length Monitor"]
        Len --> Ghost["Ghost Cache Hit Probability Estimator"]
        Ghost --> Evict["Lowest Potential KV Evicted to SSD"]
    end
```
*(Sources: `09_inference_system/kv_cache/03_fast26/bidaw.md:21-36`())*

---

## 5. AITurbo: Grouped I/O API for Disaggregated Cloud Storage
Training checkpoint writes and elastic inference reads saturate disaggregated cloud storage fabrics. Compute fabrics provide high bandwidth (200 Gbps/XPU), whereas storage networks lag (100 Gbps/node). AITURBO bridges this gap by exposing group I/O semantics that allow the storage layer to globally optimize redundant transfers [09_inference_system/kv_cache/03_fast26/aiturbo.md:1-16]().

### Core Implementation and Data Flow
1. **`Grouped I/O API`**: Replaces standard file calls with `group_putfile` and `group_getfile`, accepting a `group=` parameter and returning dual futures (`future_0` for host DRAM staging completion; `future_1` for backend persistence) [09_inference_system/kv_cache/03_fast26/aiturbo.md:17]().
2. **`XPU-Accelerated BLAKE3 & Bilinear Write Planner`**: Computes checksums on XPU hardware (reducing 1 GB hashing time from 35.6 ms on CPU to 7.8 ms) to perform intra-group deduplication. A bilinear programming solver minimizes transfer completion time subject to network constraints, caching plans across job lifecycles [09_inference_system/kv_cache/03_fast26/aiturbo.md:25-29]().
3. **`Compute-Fabric Broadcast Chains`**: For group read requests, redundant blocks are fetched once from storage to a single node and propagated across XPUs via customized, low-latency point-to-point QP connections (15 ms setup) instead of slow NCCL communicators [09_inference_system/kv_cache/03_fast26/aiturbo.md:33-35]().

```mermaid
graph TD
    subgraph "Client_Group_Nodes"
        XPU1["XPU 1"] -->|BLAKE3_Hash| Deduper["Job Controller Dedup"]
        XPU2["XPU 2"] -->|BLAKE3_Hash| Deduper
    end
    subgraph "Host_Staging"
        Deduper --> DRAM["Host DRAM Staging Buffer future_0"]
        DRAM -->|Bilinear Write Plan| StorageBackend["Cloud Storage Backend future_1"]
    end
    subgraph "Read_Broadcast"
        StorageBackend -->|Single Read Copy| NodeA["Node A DRAM"]
        NodeA -->|Compute Fabric QP Chain| NodeB["Node B XPU"]
    end
```
*(Sources: `09_inference_system/kv_cache/03_fast26/aiturbo.md:17-35`())*

---

## 6. Programmable Page Cache (PPC / modelFS) for MaaS Cold Starts
Model loading for large models (e.g., DeepSeek-R1-671B, Qwen2.5-72B) consumes up to 70% of startup time because standard Linux page cache prefetchers and LRU eviction policies are blind to model loading access patterns [09_inference_system/kv_cache/03_fast26/fast26-kv-storage-five-scenarios.md:65](), [09_inference_system/deployment/fast26-programmable-page-cache.md:1-19]().

### Core Implementation and Data Flow
The Programmable Page Cache (PPC) architecture, implemented in openEuler as `ModelFS`, decouples policy execution from kernel internals:
1. **`RFS (Routing File System)`**: A VFS-level stacking read-only file system module that intercepts page cache misses without modifying native filesystems. Missing I/O events are propagated non-blocking to user space via UPC (User-space Process Calls) [09_inference_system/deployment/fast26-programmable-page-cache.md:41-45]().
2. **`CPRT (Cache Policy Runtime)`**: A user-space VFS-like runtime framework where dynamic policy libraries (`.so`) handle prefetch and eviction callbacks [09_inference_system/deployment/fast26-programmable-page-cache.md:44]().
3. **`MAIO (Model-Accelerated I/O)`**: Leverages service startup templates to execute three optimization mechanisms:
   - *Interruptible Prefetching*: Maximizes SSD throughput while immediately pausing for non-I/O framework initialization tasks [09_inference_system/deployment/fast26-programmable-page-cache.md:55]().
   - *XPU NUMA Affinity*: Pins loaded pages to the specific NUMA node associated with target accelerator cards [09_inference_system/deployment/fast26-programmable-page-cache.md:58]().
   - *Burn-after-Reading (BAR)*: Immediately evicts weight pages from the page cache once transferred to accelerator memory, preventing memory bloat [09_inference_system/deployment/fast26-programmable-page-cache.md:59]().

```mermaid
graph TD
    subgraph "Kernel_Space"
        App["LLM Serving Inference Engine"] -->|Read / mmap| RFS["RFS Stacking File System"]
        RFS -->|Cache Miss Event| UPC["UPC Non-Blocking Queue"]
    end
    subgraph "User_Space"
        UPC --> CPRT["CPRT Cache Policy Runtime"]
        CPRT --> MAIO["MAIO Strategy Engine"]
        MAIO --> Prefetch["Interruptible Prefetch"]
        MAIO --> Affinity["XPU NUMA Pinning"]
        MAIO --> Evict["Burn-After-Reading Eviction"]
    end
    subgraph "Hardware"
        MAIO --> NVMe["NVMe SSD Storage"]
    end
```
*(Sources: `09_inference_system/deployment/fast26-programmable-page-cache.md:41-59`())*

---

## 7. Synthesis: Eviction Paradigms and Storage-Caching Trade-offs
A cross-cutting analysis of FAST'26 storage research reveals that the efficacy of any KV or model caching system depends directly on the semantic information content of its eviction and prefetch algorithms:

| System | Target Workload | Primary Bottleneck | Core Storage Mechanism | Key Performance Metric |
| :--- | :--- | :--- | :--- | :--- |
| **SolidAttention** | AI PC (Batch=1, 128k Context) | Fine-grained random I/O vs SSD sequential preference | Token-level K/V interleaving + Speculative prefetch | Up to 3.1× speedup; −46% energy |
| **CacheSlide** | Agentic Workflows | Position-drift (RPDC) breaking prefix reuse | CoPE encoding + WCA 12% token correction + SLIDE dirty page management | 3.11–4.3× lower latency; 3.5–5.8× higher QPS |
| **Bidaw** | Interactive Multi-Round Dialog | Computation-storage mutual blindness | disk-HRRN scheduling + reply-length ghost cache eviction | Up to 3.58× lower latency; −57% queue time |
| **AITurbo** | Disaggregated Cloud Training/Serving | Cloud storage bandwidth exhaustion | Grouped I/O API (`group_putfile`) + host DRAM staging + XPU BLAKE3 | Up to 5.9× faster checkpoint writes |
| **PPC / modelFS** | MaaS Model Cold Start | OS kernel page cache blindness to one-off weight reads | RFS stacking filesystem + CPRT runtime + MAIO policies | Up to 79% reduction in loading latency |

*(Sources: `09_inference_system/kv_cache/03_fast26/fast26-kv-storage-five-scenarios.md:13-22`(), `09_inference_system/deployment/fast26-programmable-page-cache.md:61`())*

---

