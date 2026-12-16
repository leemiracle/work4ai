<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 9 Advanced Cache Features · fetched 2026-11-19 -->

# Advanced Cache Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/multiprocess/modules/blend.md](docs/design/v1/multiprocess/modules/blend.md)
- [lmcache/integration/vllm/kv_cache_groups.py](lmcache/integration/vllm/kv_cache_groups.py)
- [lmcache/v1/common/transfer_channel/__init__.py](lmcache/v1/common/transfer_channel/__init__.py)
- [lmcache/v1/common/transfer_channel/api.py](lmcache/v1/common/transfer_channel/api.py)
- [lmcache/v1/kv_layer_groups.py](lmcache/v1/kv_layer_groups.py)
- [lmcache/v1/multiprocess/modules/blend/lookup.py](lmcache/v1/multiprocess/modules/blend/lookup.py)
- [lmcache/v1/multiprocess/modules/blend/read_set.py](lmcache/v1/multiprocess/modules/blend/read_set.py)
- [lmcache/v1/multiprocess/modules/p2p_controller.py](lmcache/v1/multiprocess/modules/p2p_controller.py)
- [tests/v1/multiprocess/test_blend_store.py](tests/v1/multiprocess/test_blend_store.py)
- [tests/v1/test_kv_layer_groups_manager.py](tests/v1/test_kv_layer_groups_manager.py)

</details>



This page provides a high-level overview of advanced capabilities in LMCache that extend core KV cache management beyond standard prefix store and retrieve operations. These capabilities include cache blending (`CacheBlend`), peer-to-peer (P2P) cache sharing, disaggregated prefill (PD disaggregation), and hybrid attention model recipes.

For core multiprocess server architecture, see [MP Cache Server Architecture](#2); for transport layers, see [Transport Layer](#4).

---

## 9.1 Cache Blending (CacheBlend)

Cache blending enables KV cache reuse even when prompt tokens are not strict prefixes—such as concatenated or reordered document chunks—by matching chunk fingerprints and blending or recomputing tokens at non-prefix boundaries. This is crucial for Retrieval-Augmented Generation (RAG) and similar workflows.

The system uses blend modules like `BlendModule` [docs/design/v1/multiprocess/modules/blend.md:10-12](), lookup state machines via `LookupMixin` [lmcache/v1/multiprocess/modules/blend/lookup.py:98-100](), and group classification utilities `_classify_cb_read_groups` [lmcache/v1/multiprocess/modules/blend/read_set.py:44-50]() to handle chunk indexing, lookup, and store operations. 

For details, see [Cache Blending (CacheBlend)](#9.1).

### Cache Blending Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CacheBlendingAndLookup"]
        B["ReadSetClassification"]
    end
    subgraph "Code Entity Space"
        A --> C["LookupMixin\n[lmcache/v1/multiprocess/modules/blend/lookup.py:98-100]"]
        A --> D["BlendModule\n[docs/design/v1/multiprocess/modules/blend.md:10-12]"]
        B --> E["_classify_cb_read_groups\n[lmcache/v1/multiprocess/modules/blend/read_set.py:44-50]"]
    end
```
Sources: [docs/design/v1/multiprocess/modules/blend.md:10-12](), [lmcache/v1/multiprocess/modules/blend/lookup.py:98-100](), [lmcache/v1/multiprocess/modules/blend/read_set.py:44-50]()

---

## 9.2 P2P Cache Sharing

Peer-to-peer (P2P) cache sharing allows worker instances across different nodes or processes to exchange KV cache blocks directly without routing everything through centralized storage tiers. This reduces latency and offloads L2 backends during high-concurrency serving.

P2P sharing relies on specialized orchestration managed by `P2PController` [lmcache/v1/multiprocess/modules/p2p_controller.py:161-165](), L2 adapters, multi-channel transfer mechanisms, and transfer address descriptors like `TransferChannelAddress` [lmcache/v1/common/transfer_channel/api.py:10-15]() for low-level offset tracking.

For details, see [P2P Cache Sharing](#9.2).

Sources: [lmcache/v1/multiprocess/modules/p2p_controller.py:161-165](), [lmcache/v1/common/transfer_channel/api.py:10-15]()

---

## 9.3 Disaggregated Prefill

Disaggregated prefill (PD disaggregation) separates the prefill (prompt ingestion) compute phase from the decode (generation) phase across different worker instances or servers. LMCache manages the transfer of generated KV caches from prefill nodes to decode nodes using high-speed interconnects.

The architecture utilizes proxy servers, role configurations, shared storage, and NIXL-based transfer patterns to streamline the handoff of KV states between prefill and decode workers.

For details, see [Disaggregated Prefill](#9.3).

Sources: [docs/design/v1/multiprocess/modules/blend.md:1-5]()

---

## 9.4 Hybrid Models and Recipes

Hybrid models combine different attention mechanisms or state-space models—such as Mamba, KDA, and MLA (Multi-Level Attention)—within a single serving architecture. LMCache provides specialized support for handling varying KV layouts and layer structures.

The framework utilizes `KVLayerGroupsManager` [lmcache/v1/kv_layer_groups.py:44-50]() and `KernelGroupIdentity` [lmcache/v1/kv_layer_groups.py:61-70]() to organize layer formats, alongside integration checks such as `is_scratch_spec` [lmcache/integration/vllm/kv_cache_groups.py:46-55]() and `is_align_mode_mamba_spec` [lmcache/integration/vllm/kv_cache_groups.py:110-128]().

For details, see [Hybrid Models and Recipes](#9.4).

### Hybrid Models and Grouping Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["HybridModelKVGrouping"]
        B["ScratchAndStateInspection"]
    end
    subgraph "Code Entity Space"
        A --> C["KVLayerGroupsManager\n[lmcache/v1/kv_layer_groups.py:44-50]"]
        A --> D["KernelGroupIdentity\n[lmcache/v1/kv_layer_groups.py:61-70]"]
        B --> E["is_scratch_spec\n[lmcache/integration/vllm/kv_cache_groups.py:46-55]"]
        B --> F["is_align_mode_mamba_spec\n[lmcache/integration/vllm/kv_cache_groups.py:110-128]"]
    end
```
Sources: [lmcache/v1/kv_layer_groups.py:44-70](), [lmcache/integration/vllm/kv_cache_groups.py:46-128]()

---

This page summarizes advanced features that build upon core LMCache capabilities. Each section corresponds to a dedicated child page with in-depth technical detail, usage guidelines, and code examples.

# References

- Cache Blending: See [Cache Blending (CacheBlend)](#9.1)
- P2P Cache Sharing: See [P2P Cache Sharing](#9.2)
- Disaggregated Prefill: See [Disaggregated Prefill](#9.3)
- Hybrid Models and Recipes: See [Hybrid Models and Recipes](#9.4)

---

