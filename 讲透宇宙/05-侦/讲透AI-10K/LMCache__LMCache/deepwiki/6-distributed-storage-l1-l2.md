<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 6 Distributed Storage (L1/L2) · fetched 2026-11-19 -->

# Distributed Storage (L1/L2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/distributed/l1_manager/l1-manager-types.md](docs/design/v1/distributed/l1_manager/l1-manager-types.md)
- [docs/design/v1/distributed/l2_adapters/overall.md](docs/design/v1/distributed/l2_adapters/overall.md)
- [docs/design/v1/distributed/memory_tags.md](docs/design/v1/distributed/memory_tags.md)
- [lmcache/v1/distributed/api.py](lmcache/v1/distributed/api.py)
- [lmcache/v1/distributed/config.py](lmcache/v1/distributed/config.py)
- [lmcache/v1/distributed/l1_manager/shadow.py](lmcache/v1/distributed/l1_manager/shadow.py)
- [lmcache/v1/distributed/memory_manager/__init__.py](lmcache/v1/distributed/memory_manager/__init__.py)
- [lmcache/v1/distributed/memory_manager/shadow_l1_memory_manager.py](lmcache/v1/distributed/memory_manager/shadow_l1_memory_manager.py)
- [lmcache/v1/memory_management.py](lmcache/v1/memory_management.py)
- [tests/v1/distributed/borrowing_mock.py](tests/v1/distributed/borrowing_mock.py)
- [tests/v1/distributed/test_multi_l1_serving.py](tests/v1/distributed/test_multi_l1_serving.py)
- [tests/v1/distributed/test_prefetch_controller.py](tests/v1/distributed/test_prefetch_controller.py)
- [tests/v1/distributed/test_shadow_l1_manager.py](tests/v1/distributed/test_shadow_l1_manager.py)

</details>



## Purpose and Scope

The `StorageManager` serves as the central coordination layer for multi-tier cache storage in LMCache's multiprocess (MP) mode [lmcache/v1/distributed/storage_manager.py:2-4](). It integrates local fast memory (L1) and various persistent L2 storage backends into a unified system, managing asynchronous data flow, consistency, locking, and eviction policies [lmcache/v1/distributed/storage_manager.py:131-182]().

This page provides a high-level overview of the tiered storage architecture, encompassing the L1 memory tier, L2 persistent adapters, background controllers for prefetching, storing, and eviction, and serialization/serde pipelines. Detailed technical specifics are delegated to child pages:

- [L1 Manager and Memory Tier](#6.1) — L1Manager, TTL locks, DRAM/devdax/GDS L1 memory managers, reserve/finish read/write flows and memory tags.
- [Storage Manager and Controllers](#6.2) — DistributedStorageManager, prefetch controller and policies, store controller/write policy, eviction controller, quota manager and adapter lifecycle.
- [L2 Adapters](#6.3) — Overview of the L2 adapter interface, factory, reconfiguration, serde wrappers and fault injection. Links to child pages for adapter families.
- [Serialization, Compression and Codecs](#6.4) — L2 serde pipeline, CacheGen arithmetic coding, fp8/quantization codecs, key/namespace codecs and kv_codec formats.

Sources: [lmcache/v1/distributed/storage_manager.py:2-4](), [lmcache/v1/distributed/storage_manager.py:131-182]()

---

## Architectural Overview

The tiered storage architecture coordinates operations between local memory (`L1ManagerInterface`) and external/persistent storage backends (`L2AdapterInterface`) [lmcache/v1/distributed/storage_manager.py:148-182](). Background controller loops handle prefetching, writing, and eviction asynchronously using event notification file descriptors (`eventfds`) [docs/design/v1/distributed/l2_adapters/overall.md:35-38]().

Title: Storage Orchestration Code Entity Architecture
```mermaid
flowchart TD
    SM["StorageManager (storage_manager.py)"]
    L1["L1ManagerInterface (internal_api.py)"]
    PC["PrefetchController (prefetch_controller.py)"]
    SC["StoreController (store_controller.py)"]
    L2["L2AdapterInterface (base.py)"]
    QM["QuotaManager (quota_manager.py)"]
    L1E["L1EvictionController (eviction_controller.py)"]

    SM -->|"creates"| L1
    SM -->|"spawns"| PC
    SM -->|"spawns"| SC
    SM -->|"manages"| QM
    PC -->|"locks and admits"| L1
    PC -->|"reads from"| L2
    SC -->|"subscribes to L1"| L1
    SC -->|"writes to"| L2
    L1E -->|"evicts from"| L1
```

Sources: [lmcache/v1/distributed/storage_manager.py:148-182](), [lmcache/v1/distributed/storage_controllers/prefetch_controller.py:3-17](), [lmcache/v1/distributed/storage_controllers/store_controller.py:3-158]()

---

## 6.1 L1 Manager and Memory Tier

The L1 tier is managed by implementations of `L1ManagerInterface`, providing object lifecycle state machines for cached memory chunks [docs/design/v1/distributed/l1_manager/l1-manager-types.md:3-6](). It differentiates between resident objects and staging objects across distinct storage media such as pinned host DRAM (`DramL1Manager`), Device-DAX arenas (`DevDaxL1Manager`), and GPUDirect Storage (GDS) slabs (`GdsL1Manager`) [docs/design/v1/distributed/l1_manager/l1-manager-types.md:9-15](). Concurrency relies on `TTLLock` primitives for fine-grained write and read locks [lmcache/v1/distributed/l1_manager/shadow.py:10-10]().

For deep technical details, reserve/finish flows, and TTL locking semantics, see [L1 Manager and Memory Tier](#6.1).

Sources: [docs/design/v1/distributed/l1_manager/l1-manager-types.md:3-15](), [lmcache/v1/distributed/l1_manager/shadow.py:10-10]()

---

## 6.2 Storage Manager and Controllers

The `StorageManager` instantiates and coordinates specialized controllers that manage asynchronous data movement [lmcache/v1/distributed/storage_manager.py:131-182](). 

- **PrefetchController**: Executes two-phase lookup-and-load pipelines from L2 adapters into L1 [docs/design/v1/distributed/l2_adapters/overall.md:20-28]().
- **StoreController**: Listens for L1 write completions and asynchronously replicates data to L2 backends [docs/design/v1/distributed/l2_adapters/overall.md:20-28]().
- **Eviction Controllers**: Maintain watermarks and evict items based on policies like LRU or ARC [lmcache/v1/distributed/config.py:131-133]().
- **QuotaManager**: Enforces capacity allocations across namespaces [lmcache/v1/distributed/storage_manager.py:57]().

Title: Prefetch and Store Controller Sequence
```mermaid
sequenceDiagram
    participant SM as "StorageManager (storage_manager.py)"
    participant PC as "PrefetchController (prefetch_controller.py)"
    participant L1 as "L1Manager (base.py)"
    participant L2 as "L2AdapterInterface (base.py)"

    SM->>PC: "submit_prefetch_task(spec)"
    PC->>L1: "reserve_read() / reserve_write()"
    PC->>L2: "submit_lookup_and_lock_task()"
    L2-->>PC: "query_lookup_and_lock_result()"
    PC->>L2: "submit_load_task(keys, objs)"
    L2-->>PC: "query_load_result()"
```

Sources: [lmcache/v1/distributed/storage_manager.py:131-182](), [docs/design/v1/distributed/l2_adapters/overall.md:20-28]()

For detailed control loops, dynamic adapter registration (`add_l2_adapter`, `delete_l2_adapter`), and policies, see [Storage Manager and Controllers](#6.2).

---

## 6.3 L2 Adapters

Persistent storage backends implement `L2AdapterInterface` [docs/design/v1/distributed/l2_adapters/overall.md:32-37](). Adapters expose asynchronous handles with separate event file descriptors for stores, lookups, and loads [docs/design/v1/distributed/l2_adapters/overall.md:35-38](). 

The adapter ecosystem spans native C++ connectors (`csrc/storage_backends`), cloud/remote adapters (S3, Mooncake, NIXL), and raw block or Device-DAX adapters (`DaxL2Adapter`) [docs/design/v1/distributed/memory_tags.md:110-119](). Reconfiguration and fault injection are wrapped via `SerdeL2AdapterWrapper` [docs/design/v1/distributed/memory_tags.md:119-119]().

For adapter families, factory patterns, and reconfiguration flows, see [L2 Adapters](#6.3).

Sources: [docs/design/v1/distributed/l2_adapters/overall.md:32-38](), [docs/design/v1/distributed/memory_tags.md:110-119]()

---

## 6.4 Serialization, Compression and Codecs

Data crossing the L2 boundary is processed by the serialization pipeline (`create_serde_processor`) [lmcache/v1/distributed/storage_manager.py:58](). This layer handles:
- Object serialization and deserialization wrappers.
- CacheGen arithmetic coding and compression codecs.
- FP8 and quantization codecs for KV cache compaction.
- Key and namespace codecs mapping `ObjectKey` structures to backend-specific identifiers [lmcache/v1/distributed/api.py:204-209]().

For codec implementations and format layouts, see [Serialization, Compression and Codecs](#6.4).

Sources: [lmcache/v1/distributed/storage_manager.py:58](), [lmcache/v1/distributed/api.py:204-209]()

---

# References to Child Pages

- [L1 Manager and Memory Tier](#6.1)
- [Storage Manager and Controllers](#6.2)
- [L2 Adapters](#6.3)
- [Serialization, Compression and Codecs](#6.4)

---

