<!-- source: DeepWiki mcp.deepwiki.com · repo redis/redis · page 4 Memory Management · fetched 2026-11-19 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bitops.c](src/bitops.c)
- [src/commands/pfmerge.json](src/commands/pfmerge.json)
- [src/config.h](src/config.h)
- [src/evict.c](src/evict.c)
- [src/expire.c](src/expire.c)
- [src/hyperloglog.c](src/hyperloglog.c)
- [src/redis-check-aof.c](src/redis-check-aof.c)
- [src/zmalloc.c](src/zmalloc.c)
- [src/zmalloc.h](src/zmalloc.h)
- [tests/integration/aof-multi-part.tcl](tests/integration/aof-multi-part.tcl)
- [tests/integration/aof-race.tcl](tests/integration/aof-race.tcl)
- [tests/integration/aof.tcl](tests/integration/aof.tcl)
- [tests/support/aofmanifest.tcl](tests/support/aofmanifest.tcl)
- [tests/unit/bitfield.tcl](tests/unit/bitfield.tcl)
- [tests/unit/bitops.tcl](tests/unit/bitops.tcl)
- [tests/unit/expire.tcl](tests/unit/expire.tcl)
- [tests/unit/hyperloglog.tcl](tests/unit/hyperloglog.tcl)
- [tests/unit/other.tcl](tests/unit/other.tcl)

</details>



This page provides an orientation to the Redis memory management subsystem. It covers the custom allocator wrapper (`zmalloc`), active defragmentation, key eviction, key expiration, and lazy freeing. It serves as the parent overview for three subsystem pages:

- For eviction algorithms (LRU/LFU), active/passive key expiration, hash field expiration (HFE), and maxmemory policies, see [Eviction and Expiration Policies](#4.1).
- For allocator internals, memory tracking, and defragmentation details, see [Memory Allocators and Defragmentation](#4.2).
- For the SDS string library, see [SDS String Library](#4.3).

---

## Subsystem Overview

Redis manages memory through several cooperating mechanisms. Every allocation goes through `zmalloc`, a thin wrapper that tracks usage and abstracts the backend allocator. Long-running servers accumulate heap fragmentation; the active defragmenter periodically relocates allocations to return pages to the OS. When the heap exceeds `maxmemory`, the eviction subsystem selects and removes keys. Separately, keys with TTLs are expired both lazily (on access) and actively (in cron jobs). Finally, large deletions are offloaded to background threads via lazy freeing to avoid latency spikes.

**Component diagram: memory management subsystems and their source files**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        REQ["ClientRequest"]
        CRON["BackgroundCron"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        SERVER["server.c"]
        ZMALLOC["zmalloc.c"]
        EXPIRE["expire.c"]
        EVICT["evict.c"]
        LAZY["lazyfree.c"]
        DEFRAG["defrag.c"]
        DICT["dict.c"]
        JEMALLOC["jemalloc"]
    end

    REQ --> SERVER
    CRON --> SERVER
    SERVER --> ZMALLOC
    SERVER --> EXPIRE["activeExpireCycle"]
    SERVER --> EVICT["performEvictions"]
    SERVER --> LAZY["lazyfree.c"]
    ZMALLOC --> JEMALLOC
    DEFRAG["activeDefragAlloc"] --> ZMALLOC
    EVICT --> DICT
    EXPIRE --> DICT
    LAZY --> ZMALLOC
```

Sources: [src/dict.c:28-28](), [src/expire.c:13-16](), [src/evict.c:13-16](), [src/defrag.c:21-24]()

---

## Allocator Selection

Redis supports multiple allocator backends, chosen at compile time. On Linux, `jemalloc` is the default because it offers superior fragmentation behavior and provides extensions required for active defragmentation, such as `je_get_defrag_hint` [src/defrag.c:144-144](). The `je_malloc_conf` settings in `zmalloc.c` override jemalloc defaults for specific tuning, such as `tcache_nslots_small_max` and `lg_tcache_nslots_mul` [tests/unit/other.tcl:37-40]().

| Feature | Requirement | Source Reference |
|---|---|---|
| Active Defrag | `HAVE_DEFRAG` (jemalloc) | [src/zmalloc.h:82-84]() |
| Memory Tracking | `zmalloc` wrapper | [src/zmalloc.c:106-117]() |
| Pointer Tagging | 8-byte alignment | [src/config.h:38-44]() |

Sources: [src/zmalloc.c:59-93](), [src/zmalloc.h:79-85](), [tests/unit/other.tcl:37-40]()

---

## The `zmalloc` Wrapper

Every Redis allocation flows through the `zmalloc` wrapper [src/zmalloc.c:98-114](). This layer tracks memory usage to enforce `maxmemory` limits and provide statistics for the `INFO memory` command using per-thread accounting slots (`used_memory`) [src/zmalloc.c:95-110]().

### Core Allocation Logic

Redis uses `zmalloc` for general allocations and specialized versions like `zmalloc_no_tcache` for defragmentation to ensure that pointers are truly moved rather than recycled from a thread-local cache [src/zmalloc.h:141-144]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        ALLOC["MemoryAllocation"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        ZMALLOC["zmalloc.c"]
        JE["je_malloc"]
        STATS["update_used_memory_entry"]
        CRON["serverCron"]
    end

    ALLOC --> ZMALLOC
    ZMALLOC --> JE
    JE --> STATS
    STATS --> CRON
```

Sources: [src/zmalloc.c:95-177](), [src/zmalloc.h:98-110]()

---

## Active Defragmentation

Active defragmentation incrementally relocates live allocations to compact heap regions. It identifies fragmented slabs by asking the allocator for hints via `je_get_defrag_hint` [src/defrag.c:144-144](). The `defrag.c` module implements the core logic, scanning the keyspace across multiple stages (e.g., `defragStageDbKeys`) [src/defrag.c:117-117](). The defragmentation process is controlled by configuration parameters like `active-defrag-threshold-lower` and `active-defrag-threshold-upper` [src/config.h:1-50]().

For details, see [Memory Allocators and Defragmentation](#4.2).

Sources: [src/defrag.c:1-120](), [src/zmalloc.h:79-85]()

---

## Key Eviction and Expiration

Redis maintains memory limits by removing keys when `maxmemory` is reached or when their Time-To-Live (TTL) expires.

### Maxmemory Eviction
When usage exceeds `server.maxmemory`, Redis executes the eviction policy. It uses an eviction pool (`EvictionPoolLRU`) of size 16 to store candidates ordered by idle time or frequency [src/evict.c:36-46]().
- **LRU/LFU**: Approximated via sampling `server.maxmemory_samples` keys [src/evict.c:134-141]().
- **TTL**: Evicts keys closest to expiration [src/evict.c:163-165]().

### Key Expiration
Expiration is managed via two main paths:
1. **Passive**: Checked during key lookup (lazy expiration).
2. **Active**: `activeExpireCycle` runs in the background, sampling keys from the `expires` dict [src/expire.c:96-128](). The `activeExpireCycleTryExpire` function attempts to expire a key and propagates the `DEL` command if successful [src/expire.c:40-54]().

**Hash Field Expiration (HFE):** Individual fields in a hash can expire independently, managed by the `activeSubexpires` callback which interacts with the `subexpires` ebuckets [src/expire.c:148-170]().

For details, see [Eviction and Expiration Policies](#4.1).

Sources: [src/evict.c:36-168](), [src/expire.c:40-170](), [tests/unit/expire.tcl:184-198]()

---

## Simple Dynamic Strings (SDS)

SDS is the string library used throughout Redis. It is binary-safe and optimizes memory by using different header types based on string length. In dictionary implementations, SDS strings are treated efficiently for key storage and lookup optimizations [src/config.h:38-44]().

For details, see [SDS String Library](#4.3).

Sources: [src/config.h:38-44](), [src/zmalloc.c:1-50]()

---

## Lazy Freeing

To prevent the main thread from blocking on large object deletions, Redis can offload freeing to background threads. This is monitored via metrics like `lazyfree_pending_objects`. The `deleteExpiredKeyAndPropagate` function, called during active expiration, handles the actual deletion and propagation, which can involve lazy freeing [src/expire.c:46-46]().

Sources: [src/expire.c:40-54](), [src/zmalloc.c:31-33]()

---

