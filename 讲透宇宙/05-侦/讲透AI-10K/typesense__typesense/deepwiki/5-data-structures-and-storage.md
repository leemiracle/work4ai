<!-- source: DeepWiki mcp.deepwiki.com · repo typesense/typesense · page 5 Data Structures and Storage · fetched 2026-11-19 -->

# Data Structures and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODO.md](TODO.md)
- [include/posting.h](include/posting.h)
- [include/posting_list.h](include/posting_list.h)
- [include/store.h](include/store.h)
- [src/posting.cpp](src/posting.cpp)
- [src/posting_list.cpp](src/posting_list.cpp)
- [test/collection_test.cpp](test/collection_test.cpp)
- [test/main.cpp](test/main.cpp)
- [test/posting_list_test.cpp](test/posting_list_test.cpp)
- [test/store_test.cpp](test/store_test.cpp)

</details>



This document covers Typesense's core data structures for efficient storage and retrieval, focusing on posting lists as the foundation of the inverted index system, along with the persistence layer that provides durable storage. The system employs adaptive data structures that optimize for both memory usage and query performance.

For information about how these data structures integrate with search operations, see [Text Search and ART Index](#4.1). For details about the persistence and distributed storage, see [Storage Layer and Persistence](#5.2).

## Posting Lists: Core Inverted Index Structure

Posting lists form the foundation of Typesense's inverted index, storing mappings from tokens to document IDs and their positions within documents. The system uses adaptive data structures that automatically switch between compact and full representations based on size.

### Posting List Architecture

```mermaid
graph TB
    subgraph "posting_t Interface"
        POSTING_T["posting_t"]
        IS_COMPACT["IS_COMPACT_POSTING()"]
        SET_COMPACT["SET_COMPACT_POSTING()"]
        RAW_PTR["RAW_POSTING_PTR()"]
    end
    
    subgraph "Compact Implementation"
        COMPACT_LIST["compact_posting_list_t"]
        COMPACT_DATA["id_offsets[]"]
        COMPACT_META["length, capacity, ids_length"]
    end
    
    subgraph "Full Implementation" 
        POSTING_LIST["posting_list_t"]
        ROOT_BLOCK["root_block"]
        ID_BLOCK_MAP["id_block_map"]
        BLOCK_CHAIN["block_t chain"]
    end
    
    subgraph "Block Structure"
        BLOCK_T["posting_list_t::block_t"]
        SORTED_IDS["sorted_array ids"]
        OFFSET_INDEX["sorted_array offset_index"]
        OFFSETS_ARRAY["array offsets"]
        NEXT_PTR["block_t* next"]
    end
    
    POSTING_T --> IS_COMPACT
    IS_COMPACT -->|"true"| COMPACT_LIST
    IS_COMPACT -->|"false"| POSTING_LIST
    
    COMPACT_LIST --> COMPACT_DATA
    COMPACT_LIST --> COMPACT_META
    
    POSTING_LIST --> ROOT_BLOCK
    POSTING_LIST --> ID_BLOCK_MAP
    POSTING_LIST --> BLOCK_CHAIN
    
    BLOCK_CHAIN --> BLOCK_T
    BLOCK_T --> SORTED_IDS
    BLOCK_T --> OFFSET_INDEX
    BLOCK_T --> OFFSETS_ARRAY
    BLOCK_T --> NEXT_PTR
```

The `posting_t` class provides a unified interface that automatically manages the transition between compact and full posting list formats based on a threshold of 64 elements (`COMPACT_LIST_THRESHOLD_LENGTH`).
Sources: [include/posting.h:9-12](), [include/posting.h:43-46](), [include/posting_list.h:50-77]()

### Compact Posting Lists

For small token frequencies, Typesense uses `compact_posting_list_t`, which stores data inline in a single memory allocation with format: `num_offsets, offset1..offsetn, id1 | num_offsets, offset1..offsetn, id2`.

```mermaid
graph TB
    subgraph "Compact List Memory Layout"
        HEADER["length, ids_length, capacity"]
        DATA1["num_offsets1, offset1, offset2, id1"]
        DATA2["num_offsets2, offset3, id2"]  
        DATA3["num_offsets3, offset4, offset5, offset6, id3"]
    end
    
    HEADER --> DATA1
    DATA1 --> DATA2
    DATA2 --> DATA3
    
    subgraph "Operations"
        UPSERT["upsert(id, offsets)"]
        ERASE["erase(id)"]
        CONTAINS["contains(id)"]
        TO_FULL["to_full_posting_list()"]
    end
    
    UPSERT -->|"grows beyond threshold"| TO_FULL
```

Key characteristics:
- Maximum 64 elements before conversion to full posting list.
- In-place updates with dynamic memory reallocation using `memmove` and `malloc`.
- Efficient for sparse tokens with few document occurrences.
Sources: [include/posting.h:14-41](), [src/posting.cpp:8-107](), [src/posting.cpp:136-155]()

### Full Posting Lists with Block Structure  

For larger posting lists, the system uses `posting_list_t` with a linked chain of blocks, each containing up to `BLOCK_MAX_ELEMENTS` (default 256) document IDs.

#### Block Structure

Each `posting_list_t::block_t` contains three specialized arrays:

| Array | Purpose | Class Type |
|-------|---------|-------------|
| `ids` | Document IDs | `sorted_array` |
| `offset_index` | Mapping to offset positions | `sorted_array` |
| `offsets` | Token positions within documents | `array` |

Sources: [include/posting_list.h:56-60](), [include/posting.h:46]()

#### Block Management and Splitting

When a block exceeds `BLOCK_MAX_ELEMENTS`, it automatically splits into two blocks to maintain balanced access times.

```mermaid
sequenceDiagram
    participant CLIENT as "Client"
    participant PL as "posting_list_t"
    participant BLOCK as "block_t"
    participant NEW_BLOCK as "new block_t"
    
    CLIENT->>PL: "upsert(id, offsets)"
    PL->>BLOCK: "Check capacity"
    BLOCK-->>PL: "Size >= BLOCK_MAX_ELEMENTS"
    PL->>NEW_BLOCK: "Create new block"
    PL->>PL: "split_block()"
    Note over PL: "Distribute elements evenly"
    PL->>PL: "Update id_block_map"
    PL-->>CLIENT: "Success"
```

The `id_block_map` maintains partial random access by mapping the last ID of each block to the block pointer, enabling efficient `skip_to` operations.
Sources: [include/posting_list.h:122-130](), [src/posting_list.cpp:376-446](), [src/posting_list.cpp:447-498]()

## Posting List Operations

### Insertion and Updates

The `upsert` operation handles both new insertions and updates to existing document IDs. For full posting lists, the system locates the appropriate block using `id_block_map.lower_bound(id)` and handles in-place updates when the offset count remains the same.
Sources: [src/posting.cpp:247-288](), [src/posting_list.cpp:10-137]()

### Iteration and Traversal

The `posting_list_t::iterator_t` provides efficient traversal with decompressed arrays for performance. It caches uncompressed `ids`, `offset_index`, and `offsets` pointers to avoid repeated decompression overhead during tight search loops.
Sources: [include/posting_list.h:79-117](), [src/posting_list.cpp:991-1004]()

## Set Operations on Posting Lists

Posting lists support efficient set operations for query processing, with optimized implementations for intersection and union.

### Intersection Operations

The `intersect` methods provide high-performance AND operations between multiple posting lists. The system uses specialized functions for different list counts, such as `equals2()` and `advance_non_largest2()` for two-list intersections.
Sources: [src/posting_list.cpp:708-756](), [include/posting_list.h:188-195]()

### Filtering and Context Operations

Posting lists integrate with filter results through `result_iter_state_t`. This structure tracks `excluded_result_ids` and `filter_ids` to skip documents that do not match the filter criteria or have been excluded (e.g., in a "NOT" query).
Sources: [include/posting_list.h:13-44](), [src/posting_list.cpp:794-809]()

## ID Lists (id_list_t and ids_t)

Typesense also utilizes `id_list_t` and `ids_t` for storing simple lists of document IDs without positions. These are used for operations like filtering where only document presence is required. Similar to posting lists, these support a compact representation (`compact_id_list_t`) for small sets.
Sources: [include/id_list.h:13-32](), [include/ids_t.h:13-41]()

## Storage Layer and Persistence

Typesense uses RocksDB as its underlying key-value store for persistence. The `Store` class abstracts RocksDB operations, providing methods for batch writes, scans, and Raft-compatible snapshots.

### Storage Abstraction (Store)

```mermaid
graph LR
    subgraph "Persistence Layer"
        STORE["Store"]
        RDB["rocksdb::DB"]
        WAL["Write Ahead Log"]
        BATCH["rocksdb::WriteBatch"]
    end
    
    subgraph "Key Types"
        DOC_KEY["Document Data"]
        SEQ_KEY["Sequence ID"]
        META_KEY["Metadata"]
    end
    
    STORE --> RDB
    STORE --> WAL
    RDB --> DOC_KEY
    RDB --> SEQ_KEY
    RDB --> META_KEY
    STORE -.-> BATCH
```

Key persistence features:
- **Batching**: Uses `rocksdb::WriteBatch` for atomic insertions.
- **Replication Support**: Provides `get_updates_since()` to retrieve WAL entries for follower synchronization.
- **Snapshots**: Supports `create_check_point()` for Raft snapshotting.
Sources: [include/store.h:54-130](), [test/store_test.cpp:6-119](), [TODO.md:99]()

For details on how the storage layer manages Raft logs and snapshots, see [Storage Layer and Persistence](#5.2).

---

