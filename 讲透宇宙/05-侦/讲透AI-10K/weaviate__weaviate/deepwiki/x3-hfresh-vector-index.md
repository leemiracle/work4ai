<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · extra page HFresh Vector Index · fetched 2026-11-19 -->

# HFresh Vector Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/repos/db/vector/hfresh/allow_list.go](adapters/repos/db/vector/hfresh/allow_list.go)
- [adapters/repos/db/vector/hfresh/allow_list_claim_order_test.go](adapters/repos/db/vector/hfresh/allow_list_claim_order_test.go)
- [adapters/repos/db/vector/hfresh/allow_list_test.go](adapters/repos/db/vector/hfresh/allow_list_test.go)
- [adapters/repos/db/vector/hfresh/analyze.go](adapters/repos/db/vector/hfresh/analyze.go)
- [adapters/repos/db/vector/hfresh/analyze_test.go](adapters/repos/db/vector/hfresh/analyze_test.go)
- [adapters/repos/db/vector/hfresh/config.go](adapters/repos/db/vector/hfresh/config.go)
- [adapters/repos/db/vector/hfresh/config_test.go](adapters/repos/db/vector/hfresh/config_test.go)
- [adapters/repos/db/vector/hfresh/helper_for_test.go](adapters/repos/db/vector/hfresh/helper_for_test.go)
- [adapters/repos/db/vector/hfresh/hfresh.go](adapters/repos/db/vector/hfresh/hfresh.go)
- [adapters/repos/db/vector/hfresh/hfresh_test.go](adapters/repos/db/vector/hfresh/hfresh_test.go)
- [adapters/repos/db/vector/hfresh/hnsw.go](adapters/repos/db/vector/hfresh/hnsw.go)
- [adapters/repos/db/vector/hfresh/index_metadata.go](adapters/repos/db/vector/hfresh/index_metadata.go)
- [adapters/repos/db/vector/hfresh/insert.go](adapters/repos/db/vector/hfresh/insert.go)
- [adapters/repos/db/vector/hfresh/insert_test.go](adapters/repos/db/vector/hfresh/insert_test.go)
- [adapters/repos/db/vector/hfresh/merge.go](adapters/repos/db/vector/hfresh/merge.go)
- [adapters/repos/db/vector/hfresh/merge_test.go](adapters/repos/db/vector/hfresh/merge_test.go)
- [adapters/repos/db/vector/hfresh/metrics.go](adapters/repos/db/vector/hfresh/metrics.go)
- [adapters/repos/db/vector/hfresh/posting.go](adapters/repos/db/vector/hfresh/posting.go)
- [adapters/repos/db/vector/hfresh/posting_map.go](adapters/repos/db/vector/hfresh/posting_map.go)
- [adapters/repos/db/vector/hfresh/posting_map_test.go](adapters/repos/db/vector/hfresh/posting_map_test.go)
- [adapters/repos/db/vector/hfresh/posting_size.go](adapters/repos/db/vector/hfresh/posting_size.go)
- [adapters/repos/db/vector/hfresh/reassign.go](adapters/repos/db/vector/hfresh/reassign.go)
- [adapters/repos/db/vector/hfresh/reassign_test.go](adapters/repos/db/vector/hfresh/reassign_test.go)
- [adapters/repos/db/vector/hfresh/recall_test.go](adapters/repos/db/vector/hfresh/recall_test.go)
- [adapters/repos/db/vector/hfresh/rng.go](adapters/repos/db/vector/hfresh/rng.go)
- [adapters/repos/db/vector/hfresh/search.go](adapters/repos/db/vector/hfresh/search.go)
- [adapters/repos/db/vector/hfresh/search_flat.go](adapters/repos/db/vector/hfresh/search_flat.go)
- [adapters/repos/db/vector/hfresh/search_flat_test.go](adapters/repos/db/vector/hfresh/search_flat_test.go)
- [adapters/repos/db/vector/hfresh/search_test.go](adapters/repos/db/vector/hfresh/search_test.go)
- [adapters/repos/db/vector/hfresh/split.go](adapters/repos/db/vector/hfresh/split.go)
- [adapters/repos/db/vector/hfresh/split_test.go](adapters/repos/db/vector/hfresh/split_test.go)
- [adapters/repos/db/vector/hfresh/store.go](adapters/repos/db/vector/hfresh/store.go)
- [adapters/repos/db/vector/hfresh/store_test.go](adapters/repos/db/vector/hfresh/store_test.go)
- [adapters/repos/db/vector/hfresh/task_queue.go](adapters/repos/db/vector/hfresh/task_queue.go)
- [adapters/repos/db/vector/hfresh/task_queue_test.go](adapters/repos/db/vector/hfresh/task_queue_test.go)
- [adapters/repos/db/vector/hfresh/version_map.go](adapters/repos/db/vector/hfresh/version_map.go)
- [adapters/repos/db/vector/hfresh/version_map_test.go](adapters/repos/db/vector/hfresh/version_map_test.go)
- [entities/vectorindex/hfresh/config.go](entities/vectorindex/hfresh/config.go)
- [entities/vectorindex/hfresh/config_test.go](entities/vectorindex/hfresh/config_test.go)
- [tools/dev/grafana/dashboards/spfresh.json](tools/dev/grafana/dashboards/spfresh.json)

</details>



The `HFresh` vector index is an implementation of the **SPFresh** algorithm, designed for Weaviate as a high-performance vector index combining clustering and graph-based techniques. It efficiently manages vector clusters (postings), supports dynamic maintenance through split, merge, and reassign operations, and persists data using an LSM-KV-backed store for durability and scalability.

## Overview and Purpose

HFresh aims to balance clustering-based storage efficiency with the high recall typically associated with graph-based vector indexes. It leverages an internal HNSW index to manage centroids (cluster representatives) and maintains vector postings associated with those centroids, using an elaborate persistent store and background maintenance queues.

The key capabilities include:
- Fast vector insertions and update operations with controlled synchronization.
- Efficient vector search that first finds candidate centroids and scans postings.
- Background workers performing split, merge, and reassign operations to maintain cluster quality and posting sizes.
- Persistent metadata and vector storage with versioning to support concurrency and deletion semantics.

Key architectural components are:
- **Centroids:** Managed by an internal `HNSWIndex`, providing fast cluster centroid nearest neighbor lookups.
- **Posting Store:** Persistent storage that holds actual vectors associated with centroid postings.
- **Posting Map:** Metadata cache linking posting IDs to their vector IDs.
- **Version Map:** Tracks vector versions and tombstones (deletions) to safely handle concurrent updates.
- **Task Queue:** Background job queues for maintenance operations (Analyze, Split, Merge, Reassign).
- **Quantization:** Uses a `BinaryRotationalQuantizer` to compress vectors for storage and distance computations.

Sources: [adapters/repos/db/vector/hfresh/hfresh.go:40-124](), [adapters/repos/db/vector/hfresh/store.go:70-140]()

---

## Data Flow: Insert and Search Operations

### Vector Insertion Path

The main insertion flow for a vector with ID happens via the `Add` method which normalizes, quantizes, and selects target postings (centroids) for insertion. Posts are appended, and maintenance operations are scheduled if needed.

```mermaid
graph TD
    "HFresh.Add(ctx, id, vector)" --> "normalizeVec(vector)"
    "normalizeVec(vector)" --> "initDimensions(vector)"
    "initDimensions(vector)" --> "BinaryRotationalQuantizer.Encode(vector)"
    "BinaryRotationalQuantizer.Encode(vector)" --> "RNGSelect(vector)"
    "RNGSelect(vector)" -- "Select target postings" --> "append(vector, postingID)"
    "append(vector, postingID)" --> "PostingStore.Append(postingID, vector)"
    "append(vector, postingID)" --> "PostingMap.FastAddVectorID(postingID, vectorID)"
    "append(vector, postingID)" --> "TaskQueue.EnqueueAnalyze(postingID)"
    
    subgraph "Code Entity Mapping"
      "HFresh.Add()" --- [adapters/repos/db/vector/hfresh/insert.go:53-114]
      "RNGSelect()" --- [adapters/repos/db/vector/hfresh/rng.go:1-50]()
      "PostingStore" --- [adapters/repos/db/vector/hfresh/store.go:82-140]()
      "TaskQueue" --- [adapters/repos/db/vector/hfresh/task_queue.go:44-158]()
    end
```

Steps summary:
- Vector is optionally normalized depending on configured distance.
- Vector dimensionality is initialized on the first insert.
- Vector encoded and compressed by the quantizer.
- `RNGSelect` assigns a vector to target centroids (postings).
- Vector is appended to each posting's storage and metadata map.
- Task queue enqueues an `Analyze` operation for background persistence and maintenance.

Sources: [adapters/repos/db/vector/hfresh/insert.go:53-114](), [adapters/repos/db/vector/hfresh/hfresh.go:119-180](), [adapters/repos/db/vector/hfresh/task_queue.go:44-158]()

---

### Vector Search Path

Searching a vector involves selecting relevant centroid postings and scanning their vectors for the closest matches.

```mermaid
graph TD
    "HFresh.SearchByVector(ctx, queryVector, k)" --> "Centroids.Search(queryVector, candidateCentroidNum)"
    "Centroids.Search()" -- "Top candidate centroids" --> "PostingStore.MultiGet(selectedCentroids)"
    "PostingStore.MultiGet()" --> "Scan individual postings' vectors"
    "Scan individual postings' vectors" --> "VersionMap.IsDeleted(vectorID)"
    "VersionMap.IsDeleted(vectorID)" -- "Filter deleted vectors" --> "Distance calculation"
    "Distance calculation" --> "ResultSet.Insert(id, dist)"
    "ResultSet" --> "Top K search results returned"
    
    subgraph "Code Entity Mapping"
      "Centroids" --- [adapters/repos/db/vector/hfresh/hnsw.go:97-97]()
      "VersionMap" --- [adapters/repos/db/vector/hfresh/version_map.go:76-130]()
      "ResultSet" --- [adapters/repos/db/vector/hfresh/search.go:90-180]()
    end
```

Steps summary:
- The internal HNSW index (`Centroids`) finds candidate closest cluster centroids.
- The postings (vectors) for those centroids are retrieved via a batched multi-get.
- Each vector is scanned, skipping deleted or duplicate entries.
- Distances are computed using the quantizer's decompression and rescore logic.
- The best `k` results are returned.

Sources: [adapters/repos/db/vector/hfresh/search.go:48-184](), [adapters/repos/db/vector/hfresh/version_map.go:76-130]()

---

## Posting Maps and Metadata

The **PostingMap** serves as an in-memory and on-disk cache mapping posting IDs (cluster centroid IDs) to their associated vector IDs. It optimizes the management of vector sets belonging to postings.

- **PostingMetadata** holds a compressed list of vector IDs linked to the posting.
- Uses a space-efficient `PackedPostingMetadata` byte format.
- Posting metadata is sharded and paged for large scale.
- The metadata is persisted to disk in a shared bucket with key prefix `postingMapBucketPrefixV2`.
- Supports fast concurrent reads with sharded locks and atomic pointer swaps.
- Updates to the posting map happen asynchronously after writes or maintenance tasks.

Key methods on PostingMap include:
- `Get(postingID)`: Retrieve published vector IDs.
- `SetVectorIDs(postingID, posting)`: Persist updated vector IDs.
- `FastAddVectorID(postingID, vectorID)`: Add vector ID in-memory, with asynchronous persistence.
- `Iter`: Iterate over all postings.

```mermaid
classDiagram
    class PostingMap {
        +Get(postingID uint64) *PostingMetadata
        +SetVectorIDs(postingID uint64, posting Posting) error
        +FastAddVectorID(postingID uint64, vectorID uint64) (uint32, error)
        +Iter() iter.Seq2[uint64, *PostingMetadata]
    }
    class PostingMetadata {
        <<struct>>
        -PackedPostingMetadata metadata
    }
    class PostingMapStore {
        -bucket bucketRef
        -keyPrefix []byte
        +Set(ctx, postingID, metadata) error
        +Get(ctx, postingID) ([]byte, error)
        +Delete(ctx, postingID) error
    }

    PostingMap ..> PostingMetadata : holds
    PostingMap ..> PostingMapStore : persists to
```

Sources: [adapters/repos/db/vector/hfresh/posting_map.go:30-219](), [adapters/repos/db/vector/hfresh/index_metadata.go:45-57]()

---

## Versioning and Deletions

HFresh tracks the version and deletion status of each vector to coordinate concurrent updates and garbage collection.

- Each vector has a 1-byte `VectorVersion` with:
  - 7 bits for a version number (1–127, with wrap-around skipping 0)
  - 1 tombstone bit marking deletion.
- `VersionMap` keeps versions both in memory for speed and persisted in an LSM-KV bucket (`versionMapBucketPrefix`).
- Version increments happen atomically with locks to ensure correctness.
- Deletions mark the tombstone bit and persist that state.
- During search, vectors marked deleted in the version map are skipped.
- Versions help detect stale vectors during reassign operations.

```mermaid
flowchart LR
  VectorID["Vector ID"] --> VersionMap
  VersionMap --> MemoryCache
  VersionMap --> PersistedStore
  MemoryCache --> readVersion()
  MemoryCache --> incrementVersion()
  MemoryCache --> markDeleted()
  PersistedStore --> loadVersion()
  PersistedStore --> persistVersion()
```

Sources: [adapters/repos/db/vector/hfresh/version_map.go:30-172](), [adapters/repos/db/vector/hfresh/search.go:121-138]()

---

## Background Maintenance and Task Queue

HFresh maintains index health and balance through asynchronous background operations managed by the `TaskQueue`. These operations keep postings balanced in size and ensure vectors are assigned to optimal postings.

**Task Queues:**
- Each maintenance operation (Analyze, Split, Merge, Reassign) has its own disk-backed queue (`queue.DiskQueue`) to guarantee persistence.
- Each queue uses a deduplicator (`PagedBitset`) to avoid repeating identical tasks.
- Queues are registered with a `Scheduler` that manages processing.

| Operation | Purpose | Trigger/Condition |
|------------|---------|-------------------|
| **Analyze** | Persist in-memory posting changes to disk and update the posting map. | After vector append or update. |
| **Split** | Partition a large posting into two smaller cluster postings using K-Means. | Posting size exceeds configured threshold. |
| **Merge** | Merge under-sized postings to prevent search inefficiencies. | Posting size is below a minimum threshold. |
| **Reassign** | Re-allocate vectors to different postings after splits or post-disappearance. | After split or if posting disappears during insert. |

### Split Operation Workflow

1. Obtain exclusive lock on the posting ID.
2. Retrieve the posting vectors from `PostingStore`.
3. Garbage collect deleted vectors with `VersionMap`.
4. Apply k-means clustering (via `splitPosting`) to split vectors into two groups.
5. Allocate two new posting IDs and insert new centroids into the HNSW index.
6. Persist the new postings and update their posting metadata.
7. Mark the old centroid as deleted (logical deletion).
8. Put an empty posting on the old posting ID to invalidate its contents and enable garbage collection.
9. Clear the split task deduplication marker and release locks.
10. Optionally enqueue reassign operations for vectors across the new postings.

Sources: [adapters/repos/db/vector/hfresh/task_queue.go:44-158](), [adapters/repos/db/vector/hfresh/split.go:28-196]()

---

## Quantization: Binary Rotational Quantizer

HFresh compresses the vector data via a `BinaryRotationalQuantizer` (RQ), which performs a lossy compression suited for efficient indexing and search.

- On insert, vectors are normalized (if needed), encoded, then compressed into a byte array.
- The compressed bytes are stored in the `PostingStore`.
- During search, the quantizer decompresses vectors for approximate distance calculation.
- After initial ranking, a rescoring step with full-precision vectors can refine results.

This quantization strategy balances storage overhead and recall, greatly improving search speed.

Sources: [adapters/repos/db/vector/hfresh/insert.go:60-115](), [adapters/repos/db/vector/hfresh/search.go:140-237]()

---

# Summary Mermaid Diagram: Natural Language to Code Entity Map

```mermaid
graph TD
    subgraph "HFresh Index Core"
    HFresh["HFresh (hfresh.go)"]
    Centroids["Centroids (hnsw.go)"]
    PostingStore["PostingStore (store.go)"]
    PostingMap["PostingMap (posting_map.go)"]
    VersionMap["VersionMap (version_map.go)"]
    TaskQueue["TaskQueue (task_queue.go)"]
    Quantizer["BinaryRotationalQuantizer (compressionhelpers)"]
    end

    subgraph "Insert Flow"
    UserInsert("User calls HFresh.Add()")
    UserInsert --> HFresh
    HFresh --> Quantizer --> PostingStore
    HFresh --> PostingMap
    HFresh --> TaskQueue
    HFresh --> Centroids
    end

    subgraph "Search Flow"
    UserSearch("User calls HFresh.SearchByVector()")
    UserSearch --> HFresh
    HFresh --> Centroids
    Centroids --> PostingStore
    PostingStore --> VersionMap
    VersionMap --> HFresh
    HFresh --> Quantizer
    end
```

Sources: Combined from all above source files and lines.

---

This page documents the internal mechanics of the HFresh vector index in Weaviate, providing insights into vector storage, versioned metadata management, task-driven background maintenance, and quantization-based compression. It bridges the conceptual design of a high-performance vector clustering index with the precise Go code implementations supporting it.

---

