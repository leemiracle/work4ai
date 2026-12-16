<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 6 Tiered KV Cache System · fetched 2026-11-19 -->

# Tiered KV Cache System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cache/boundary_snapshot_store.py](omlx/cache/boundary_snapshot_store.py)
- [omlx/cache/paged_cache.py](omlx/cache/paged_cache.py)
- [omlx/cache/paged_ssd_cache.py](omlx/cache/paged_ssd_cache.py)
- [omlx/cache/prefix_cache.py](omlx/cache/prefix_cache.py)
- [omlx/cache/stats.py](omlx/cache/stats.py)
- [omlx/cache/vision_feature_cache.py](omlx/cache/vision_feature_cache.py)
- [omlx/integrations/dsh.py](omlx/integrations/dsh.py)
- [tests/test_boundary_snapshot_store.py](tests/test_boundary_snapshot_store.py)
- [tests/test_hot_cache.py](tests/test_hot_cache.py)
- [tests/test_paged_cache.py](tests/test_paged_cache.py)
- [tests/test_paged_ssd_cache.py](tests/test_paged_ssd_cache.py)
- [tests/test_prefix_cache.py](tests/test_prefix_cache.py)
- [tests/test_prefix_cache_gdn_split.py](tests/test_prefix_cache_gdn_split.py)
- [tests/test_vision_feature_cache.py](tests/test_vision_feature_cache.py)

</details>



This page describes the three-tier KV cache architecture in oMLX. This system enables high-performance inference on Apple Silicon by managing attention states across GPU memory, host RAM, and SSD storage. It supports block-level prefix reuse and persistent context that survives server restarts.

For detailed technical specifications of the components, see the following child pages:
- [Paged Cache Manager](#6.1) — Block-based memory management with copy-on-write semantics and rotating window support, including the `TieredCacheManager` and `HybridCache` configurations.
- [SSD Cache Persistence](#6.2) — Offloading cache blocks to disk in `safetensors` format with background I/O and hash-based subdirectory structures.
- [Block-Aware Prefix Cache](#6.3) — Prefix matching logic, hit detection, and integration with tiered storage layers.
- [Cache Corruption Recovery](#6.4) — Error detection and automatic retry mechanisms for handling cache corruption during generation, plus cache observability counters.

---

## Overview

oMLX implements a tiered caching strategy optimized for the unified memory architecture of macOS. Unlike standard inference engines that discard KV states after a request, oMLX treats the KV cache as a persistent, content-addressed database of model states.

**Key Architecture Tiers:**

| Tier | Location | Entity | Role |
|---|---|---|---|
| **L1: GPU/RAM** | Unified Memory | `PagedCacheManager` | Manages block metadata and active request tables. In "paged SSD-only" mode, it stores metadata while cache data resides on SSD. |
| **L2: Hot RAM** | Host RAM | `PagedSSDCacheManager` | An in-memory LRU tier (look-aside buffer) that prevents redundant SSD reads for recently accessed blocks. |
| **L3: Cold SSD** | Disk | `PagedSSDCacheManager` | Permanent storage using `.safetensors` files, enabling context persistence across restarts. |

Sources: [omlx/cache/paged_cache.py:15-26](), [omlx/cache/paged_ssd_cache.py:3-15](), [omlx/cache/prefix_cache.py:157-188]()

---

## High-Level Architecture

The following diagram illustrates how the different cache entities interact with the inference engine and the physical storage layers, bridging the natural language concepts to their underlying code entities.

**Figure: Tiered Cache Composition and Code Entities**

```mermaid
graph TD
    subgraph "Inference Engine Layer"
        SCHED["Scheduler\n(omlx/scheduler.py)"]
        BGEN["BatchGenerator\n(omlx/batch_generator.py)"]
    end

    subgraph "Prefix & Logic Layer"
        BAPC["BlockAwarePrefixCache\n(omlx/cache/prefix_cache.py)"]
    end

    subgraph "Storage & Metadata Layer"
        PCM["PagedCacheManager\n(omlx/cache/paged_cache.py)"]
        PSCM["PagedSSDCacheManager\n(omlx/cache/paged_ssd_cache.py)"]
        BSS["BoundarySnapshotSSDStore\n(omlx/cache/boundary_snapshot_store.py)"]
        HOT["Hot Cache\n(OrderedDict)"]
        SSD["SSD Files\n(.safetensors)"]
    end

    SCHED -->|Coordinates| BAPC
    BGEN -->|Loads Blocks| BAPC
    BAPC -->|Metadata Queries| PCM
    BAPC -->|Data I/O| PSCM
    BAPC -->|Non-sliceable Snapshots| BSS
    PSCM -->|LRU Tiering| HOT
    PSCM -->|Background Writes| SSD
    BSS -->|Temporary Storage| SSD
```

Sources: [omlx/cache/prefix_cache.py:190-205](), [omlx/cache/paged_ssd_cache.py:203-215](), [omlx/cache/boundary_snapshot_store.py:116-130](), [omlx/cache/prefix_cache.py:157-188]()

---

## Sub-Topics and Child Pages

### 6.1 Paged Cache Manager

The `PagedCacheManager` handles block-based memory management inspired by vLLM's block pool architecture, adapted for MLX on Apple Silicon. It manages physical blocks, reference counts, and copy-on-write (COW) semantics to enable efficient prefix sharing across concurrent requests. For models combining standard attention with recurrent or state-space layers, the `TieredCacheManager` and `HybridCache` configurations coordinate mixed cache types.

For full implementation details, see [Paged Cache Manager](#6.1).

Sources: [omlx/cache/paged_cache.py:1-26](), [omlx/cache/paged_cache.py:133-154]()

---

### 6.2 SSD Cache Persistence

To support massive context windows and long-term session recovery, the `PagedSSDCacheManager` offloads inactive cache blocks to disk. Blocks are serialized into `.safetensors` format using hash-based subdirectories for filesystem scalability. A background writer thread handles asynchronous I/O with bounded memory queues, ensuring that disk serialization does not block the main inference loop.

For full implementation details, see [SSD Cache Persistence](#6.2).

Sources: [omlx/cache/paged_ssd_cache.py:3-15](), [omlx/cache/paged_ssd_cache.py:61-75]()

---

### 6.3 Block-Aware Prefix Cache

The `BlockAwarePrefixCache` connects request prompts to cached prefix blocks via content-based chain hashing (`compute_block_hash`). It inspects prompt token sequences, detects cache hits across the hot RAM and cold SSD layers, and reconstructs valid cache structures for the inference engine.

For full implementation details, see [Block-Aware Prefix Cache](#6.3).

Sources: [omlx/cache/prefix_cache.py:3-7](), [omlx/cache/paged_cache.py:84-126]()

---

### 6.4 Cache Corruption Recovery

During long-running generation or under storage constraints, cache files or tensor buffers may experience corruption. oMLX implements robust error detection (such as checksum validation and Metal command buffer verification) paired with automatic retry mechanisms and fallback paths to maintain serving stability. Detailed observability counters track hit/miss ratios, write drops, and recovery events.

For full implementation details, see [Cache Corruption Recovery](#6.4).

Sources: [omlx/utils/fatal.py:18-20](), [omlx/cache/stats.py:197-225]()

---

