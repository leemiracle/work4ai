<!-- source: DeepWiki mcp.deepwiki.com · repo xerj-org/xerj · page 2 Core Engine · fetched 2026-11-19 -->

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/playbooks/LOSS_BATTLE_PLAN.md](demo/playbooks/LOSS_BATTLE_PLAN.md)
- [engine/crates/xerj-api/src/es_compat.rs](engine/crates/xerj-api/src/es_compat.rs)
- [engine/crates/xerj-api/src/native.rs](engine/crates/xerj-api/src/native.rs)
- [engine/crates/xerj-api/src/router.rs](engine/crates/xerj-api/src/router.rs)
- [engine/crates/xerj-common/Cargo.toml](engine/crates/xerj-common/Cargo.toml)
- [engine/crates/xerj-common/src/metrics.rs](engine/crates/xerj-common/src/metrics.rs)
- [engine/crates/xerj-engine/src/aggs.rs](engine/crates/xerj-engine/src/aggs.rs)
- [engine/crates/xerj-engine/src/bulk.rs](engine/crates/xerj-engine/src/bulk.rs)
- [engine/crates/xerj-engine/src/engine.rs](engine/crates/xerj-engine/src/engine.rs)
- [engine/crates/xerj-engine/src/fast_aggs.rs](engine/crates/xerj-engine/src/fast_aggs.rs)
- [engine/crates/xerj-engine/src/index.rs](engine/crates/xerj-engine/src/index.rs)
- [engine/crates/xerj-engine/src/lib.rs](engine/crates/xerj-engine/src/lib.rs)
- [engine/crates/xerj-engine/src/memtable.rs](engine/crates/xerj-engine/src/memtable.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap.rs](engine/crates/xerj-engine/tests/agg_bucket_cap.rs)
- [engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs](engine/crates/xerj-engine/tests/agg_bucket_cap_terms.rs)
- [engine/crates/xerj-engine/tests/agg_memory_budget.rs](engine/crates/xerj-engine/tests/agg_memory_budget.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs](engine/crates/xerj-engine/tests/fast_aggs_mixed_segment_suppression.rs)
- [engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs](engine/crates/xerj-engine/tests/fast_aggs_nested_object.rs)
- [engine/crates/xerj-engine/tests/integration.rs](engine/crates/xerj-engine/tests/integration.rs)
- [engine/crates/xerj-engine/tests/rc4_w2_storage_hardening.rs](engine/crates/xerj-engine/tests/rc4_w2_storage_hardening.rs)
- [engine/crates/xerj-storage/src/index_store.rs](engine/crates/xerj-storage/src/index_store.rs)
- [engine/crates/xerj-storage/src/lib.rs](engine/crates/xerj-storage/src/lib.rs)
- [engine/crates/xerj-storage/src/merge.rs](engine/crates/xerj-storage/src/merge.rs)
- [engine/crates/xerj-storage/src/segment.rs](engine/crates/xerj-storage/src/segment.rs)
- [engine/crates/xerj-storage/src/version_map.rs](engine/crates/xerj-storage/src/version_map.rs)
- [engine/crates/xerj-storage/src/wal_fsync.rs](engine/crates/xerj-storage/src/wal_fsync.rs)

</details>



The `xerj-engine` crate serves as the central integration hub of the XERJ system. It orchestrates the interaction between the storage layer, full-text search (FTS), vector indexing, and the query execution pipeline. It provides a unified API for managing multiple indices and ensures resource governance across all background tasks.

## The Engine and Index Structs

The core of the engine is built around two primary abstractions: the `Engine` and the `Index`.

*   **`Engine`**: Manages the global state, including a collection of named indices, cluster configuration, and process-wide resource pools [engine/crates/xerj-engine/src/engine.rs:97-134](). It handles index lifecycle events such as creation, deletion, and recovery of failed indices [engine/crates/xerj-engine/src/engine.rs:115-125]().
*   **`Index`**: A per-index coordinator that ties together the Write-Ahead Log (WAL), the sharded memtable, and the on-disk segment storage [engine/crates/xerj-engine/src/index.rs:1-38](). Each `Index` instance maintains its own schema, FTS readers, and HNSW vector graphs.

### Lifecycle Management
The engine manages the transition of documents from volatile memory to immutable disk segments. This involves:
1.  **Ingest**: Documents are written to the WAL and simultaneously inserted into the `FtsMemtable` [engine/crates/xerj-engine/src/lib.rs:8-9](). For details, see [Ingest Pipeline](#2.1).
2.  **Flush**: When the memtable reaches a threshold, it is drained and flushed to disk as a new segment, creating FTS postings and DocValues sidecars [engine/crates/xerj-engine/src/memtable.rs:130-166](). For details, see [Ingest Pipeline](#2.1).
3.  **Merge**: Background threads consolidate small segments into larger ones to optimize search performance and reclaim space from deleted documents [engine/crates/xerj-engine/src/index.rs:106-107](). For details, see [Ingest Pipeline](#2.1).

**Sources:**
- [engine/crates/xerj-engine/src/engine.rs:97-134]()
- [engine/crates/xerj-engine/src/index.rs:1-38]()
- [engine/crates/xerj-engine/src/memtable.rs:1-7]()
- [engine/crates/xerj-engine/src/lib.rs:1-10]()
- [engine/crates/xerj-engine/src/memtable.rs:130-166]()

## Subsystem Integration

The `xerj-engine` acts as the glue for several specialized crates:

| Subsystem | Crate | Role in Engine |
| :--- | :--- | :--- |
| **Storage** | `xerj-storage` | Provides the `IndexStore` and WAL for persistence [engine/crates/xerj-engine/src/index.rs:32-34](). For details, see [Storage Layer](#2.2). |
| **FTS** | `xerj-fts` | Handles BM25 scoring, tokenization, and inverted index lookups [engine/crates/xerj-engine/src/index.rs:17-22](). For details, see [Full-Text Search (FTS)](#2.3). |
| **Vector** | `xerj-vector` | Manages HNSW graphs and distance metrics for kNN search [engine/crates/xerj-engine/src/index.rs:35-37](). For details, see [Vector Search and AI Features](#4). |
| **Query** | `xerj-query` | Parses JSON requests into an AST and executes the search plan [engine/crates/xerj-engine/src/index.rs:23-31](). For details, see [Query Engine](#3). |

### Data Flow: Ingest to Search
The following diagram illustrates how the `Engine` coordinates the movement of data between code entities:

**Entity Integration Map**
```mermaid
graph TD
    subgraph "Ingest Path"
        A["bulk::process_bulk_request"] --> B["Index::index_document"]
        B --> C["WalWriter::append"]
        B --> D["ShardedFtsMemtable::insert"]
    end

    subgraph "Search Path"
        E["es_compat::es_search"] --> F["Index::search"]
        F --> G["FtsSearcher (Memtable)"]
        F --> H["FtsIndexReader (Segments)"]
        F --> I["HnswIndex (Vectors)"]
        F --> J["aggs::run_aggs_with_all"]
        F --> K["fast_aggs::execute_fast_aggs"]
    end

    subgraph "Coordination"
        L["Engine"] -- "owns" --> B
        L -- "manages" --> M["ResourceGovernor"]
    end
```
**Sources:**
- [engine/crates/xerj-engine/src/lib.rs:3-9]()
- [engine/crates/xerj-engine/src/index.rs:1-38]()
- [engine/crates/xerj-api/src/es_compat.rs:19-30]()
- [engine/crates/xerj-engine/src/bulk.rs:1-12]()
- [engine/crates/xerj-storage/src/wal.rs:1-10]()
- [engine/crates/xerj-engine/src/memtable.rs:1-7]()
- [engine/crates/xerj-engine/src/aggs.rs:177-179]()
- [engine/crates/xerj-engine/src/fast_aggs.rs:1-44]()

## Execution Model and Threading

XERJ uses a multi-pool Rayon architecture to prevent background maintenance from starving foreground search requests:

*   **`ingest_pool`**: Handles bulk parsing and memtable inserts [engine/crates/xerj-engine/src/lib.rs:108-139]().
*   **`background_pool`**: Dedicated to segment flushing and DocValues builds [engine/crates/xerj-engine/src/lib.rs:152-157]().
*   **`merge_pool`**: Used for heavy segment merging and FTS dictionary rebuilding [engine/crates/xerj-engine/src/lib.rs:166-171]().
*   **Global Pool**: Reserved for search fan-out and query execution [engine/crates/xerj-engine/src/lib.rs:95-103]().

**Threading and Resource Map**
```mermaid
graph LR
    subgraph "CPU Resources"
        IP["ingest_pool (nice 5)"]
        BP["background_pool (nice 10)"]
        MP["merge_pool (nice 15)"]
        GP["Global Rayon Pool (nice 0)"]
    end

    subgraph "Tasks"
        T1["bulk::parse_bulk_body"] --> IP
        T2["memtable::ShardedFtsMemtable::insert"] --> IP
        T3["IndexStore::flush"] --> BP
        T4["SegmentWriter::write_segment"] --> BP
        T5["IndexStore::merge_segments"] --> MP
        T6["Index::search_segments"] --> GP
        T7["fast_aggs::execute_fast_aggs"] --> GP
    end
```
**Sources:**
- [engine/crates/xerj-engine/src/lib.rs:89-157]()
- [engine/crates/xerj-engine/src/pools.rs:1-33]()
- [engine/crates/xerj-engine/src/lib.rs:166-171]()
- [engine/crates/xerj-engine/src/bulk.rs:1-12]()
- [engine/crates/xerj-engine/src/memtable.rs:1-7]()
- [engine/crates/xerj-storage/src/index_store.rs:1-11]()
- [engine/crates/xerj-storage/src/segment.rs:1-10]()
- [engine/crates/xerj-storage/src/merge.rs:1-10]()
- [engine/crates/xerj-engine/src/index.rs:1-38]()
- [engine/crates/xerj-engine/src/fast_aggs.rs:1-44]()

## Child Pages

For detailed technical information on the engine's subsystems, refer to the following child pages:

*   **[Ingest Pipeline](#2.1)**: Details on `bulk.rs`, the WAL-to-Memtable flow, and the `turbo_ingest` path.
*   **[Storage Layer](#2.2)**: Exploration of `xerj-storage`, the ZBS2 columnar format, and segment versioning.
*   **[Full-Text Search (FTS)](#2.3)**: Implementation of BM25 scoring and the `FtsMemtable` inverted index.
*   **[Aggregations](#2.4)**: The dual-path execution model (brute-force vs. columnar fast-path) for 60+ aggregation types.
*   **[Resource Governance](#2.5)**: How the `ResourceGovernor` manages memory budgets and applies backpressure.

---

