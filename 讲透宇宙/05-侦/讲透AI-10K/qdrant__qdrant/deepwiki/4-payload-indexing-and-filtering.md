<!-- source: DeepWiki mcp.deepwiki.com · repo qdrant/qdrant · page 4 Payload Indexing and Filtering · fetched 2026-11-19 -->

# Payload Indexing and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/segment/src/data_types/index.rs](lib/segment/src/data_types/index.rs)
- [lib/segment/src/index/field_index/index_selector.rs](lib/segment/src/index/field_index/index_selector.rs)
- [lib/segment/src/index/struct_payload_index/build.rs](lib/segment/src/index/struct_payload_index/build.rs)
- [lib/segment/src/index/struct_payload_index/mod.rs](lib/segment/src/index/struct_payload_index/mod.rs)
- [lib/segment/tests/append_only_storages.rs](lib/segment/tests/append_only_storages.rs)

</details>



## Purpose and Scope

This document provides an overview of how Qdrant stores, indexes, and filters payload data attached to vector points. Payload is arbitrary JSON metadata associated with each point, and efficient filtering on payload fields is critical for combining semantic search with structured data queries.

This page covers:
- Payload storage architecture and implementations
- Index structure and lifecycle management  
- Filter types and condition evaluation
- Integration with vector search operations

For detailed information about specific field index types, see [Field Index Types](#4.1). For information about index creation strategies and storage backends, see [Index Selection and Storage Backends](#4.2). For nested arrays of objects, see [Nested Payload Indexing](#4.3). For full-text search and BM25 scoring, see [Full-Text Index and BM25 Scoring](#4.4). For text tokenization and analysis, see [Text Tokenization and Analysis](#4.5).

## Payload Storage Architecture

### Payload as JSON Metadata

Every point in Qdrant can have an associated payload - a JSON object containing arbitrary key-value pairs. This payload is stored separately from vector data and can be indexed for efficient filtering [lib/segment/src/payload_storage/payload_storage_enum.rs:19-26](), [lib/segment/src/index/field_index/mod.rs:35-49]().

Title: Payload Storage Entity Relationship
```mermaid
graph TB
    Point["Point<br/>(PointOffsetType)"]
    Vector["Vector Data<br/>(VectorInternal)"]
    Payload["Payload<br/>(serde_json::Map)"]
    PayloadStorage["PayloadStorageEnum<br/>JSON data store"]
    PayloadIndex["StructPayloadIndex<br/>Field indexes"]
    
    Point --> Vector
    Point --> Payload
    Payload --> PayloadStorage
    Payload --> PayloadIndex
    
    PayloadStorage --> InMemory["InMemoryPayloadStorage<br/>(Testing only)"]
    PayloadStorage --> MmapPayload["PayloadStorageImpl<br/>(Mmap/IoUring)"]
    
    PayloadIndex --> StructIndex["StructPayloadIndex<br/>Manages field indexes"]
    StructIndex --> FieldIndex["FieldIndex Enum<br/>(per field type)"]
```

**Sources**: [lib/segment/src/payload_storage/payload_storage_enum.rs:19-26](), [lib/segment/src/index/field_index/mod.rs:35-49](), [lib/segment/src/types.rs:33-47]()

### Storage Implementations

Qdrant provides multiple payload storage implementations optimized for different use cases. The `PayloadStorage` trait defines the interface for interacting with these backends [lib/segment/src/payload_storage/payload_storage_base.rs:1-20]().

| Storage Type | Implementation | Backing Store | Use Case |
|--------------|----------------|---------------|----------|
| **Mmap** | `PayloadStorageImpl` | Memory-mapped files | Default high-performance storage with persistence. [lib/segment/src/payload_storage/payload_storage_enum.rs:23-23]() |
| **IoUring** | `PayloadStorageImpl<IoUringFile>` | Linux io_uring | Optimized asynchronous I/O for Linux systems. [lib/segment/src/payload_storage/payload_storage_enum.rs:25-25]() |
| **In-Memory** | `InMemoryPayloadStorage` | RAM | Used primarily for testing environments. [lib/segment/src/payload_storage/payload_storage_enum.rs:21-22]() |

**Sources**: [lib/segment/src/payload_storage/payload_storage_enum.rs:48-156](), [lib/segment/src/payload_storage/payload_storage_base.rs:1-20]()

### Integration with Segments

Within each segment, payload storage and indexes work together. The `StructPayloadIndex` holds references to the storage and the `IdTracker` to resolve internal point offsets [lib/segment/src/index/struct_payload_index/mod.rs:65-84](). For small segments, a `PlainPayloadIndex` is used, which performs full scans without dedicated field indexes.

Title: Segment Payload Components
```mermaid
graph LR
    Segment["Segment"]
    IDTracker["IdTrackerEnum<br/>External ↔ Internal IDs"]
    PayloadStorage["PayloadStorageEnum<br/>JSON data"]
    PayloadIndex["PayloadIndex trait"]
    
    Segment --> IDTracker
    Segment --> PayloadStorage
    Segment --> PayloadIndex
    
    PayloadIndex -.reads.-> PayloadStorage
    PayloadIndex -.uses.-> IDTracker
    
    PayloadIndex --> StructPayloadIndex["StructPayloadIndex"]
    PayloadIndex --> PlainPayloadIndex["PlainPayloadIndex"]
```

**Sources**: [lib/segment/src/index/plain_payload_index.rs:39-44](), [lib/segment/src/index/payload_index_base.rs:162-180](), [lib/segment/src/index/struct_payload_index/mod.rs:65-84]()

## Payload Index Structure

### Index Management

`StructPayloadIndex` coordinates multiple field indexes [lib/segment/src/index/struct_payload_index/mod.rs:65-84](). It uses an `IndexesMap` (a hash map of `JsonPath` to `Vec<FieldIndex>`) to store the specific indexers for each payload field.

| Component | Role | Source |
|-----------|------|--------|
| `PayloadIndexRead` | Trait defining search operations (cardinality estimation, point querying). | [lib/segment/src/index/payload_index_base.rs:38-153]() |
| `PayloadIndex` | Trait for mutating operations (building and applying indexes). | [lib/segment/src/index/payload_index_base.rs:162-180]() |
| `PlainPayloadIndex` | A non-indexing implementation for small segments. | [lib/segment/src/index/plain_payload_index.rs:39-44]() |

**Sources**: [lib/segment/src/common/utils.rs:15-15](), [lib/segment/src/index/payload_index_base.rs:23-31]()

### FieldIndex: Per-Field Indexing

Each indexed field has one or more `FieldIndex` instances. The `FieldIndex` enum encapsulates different indexing strategies for various data types [lib/segment/src/index/field_index/index_selector.rs:39-132]().

| Index Type | Implementation | Data Types |
|------------|-----------|------------|
| Keyword | `MapIndex<String>` | Strings (Keyword) |
| Numeric | `NumericIndex<T>` | Integer, Float, Datetime |
| Geo | `GeoIndex` | Geo Points (Radius, Box) |
| Full-Text | `FullTextIndex` | Tokenized text |
| Bool | `BoolIndex` | Boolean values |

**Sources**: [lib/segment/src/index/field_index/index_selector.rs:39-132](), [lib/segment/src/index/field_index/mod.rs:8-20]()

## Filter Types and Conditions

### Filter Structure

Qdrant uses a boolean logic filter structure supporting complex queries defined in the `Filter` struct [lib/segment/src/types.rs:33-47]().

Title: Filter Logic Entity Space
```mermaid
graph TB
    Filter["Filter Struct"]
    
    Filter --> Must["must: Option&lt;Vec&lt;Condition&gt;&gt;"]
    Filter --> Should["should: Option&lt;Vec&lt;Condition&gt;&gt;"]
    Filter --> MustNot["must_not: Option&lt;Vec&lt;Condition&gt;&gt;"]
    Filter --> MinShould["min_should: Option&lt;MinShould&gt;"]
    
    Must --> Cond["Condition Enum"]
    
    Cond --> FieldCond["FieldCondition"]
    Cond --> IsEmpty["IsEmptyCondition"]
    Cond --> IsNull["IsNullCondition"]
    Cond --> HasId["HasIdCondition"]
    Cond --> HasVector["HasVectorCondition"]
    Cond --> Nested["NestedCondition"]
    Cond --> FilterCond["Condition::Filter(Filter)"]
```

**Sources**: [lib/segment/src/types.rs:33-47](), [lib/segment/src/payload_storage/query_checker.rs:29-54]()

### Condition Evaluation

Conditions are evaluated either by direct payload inspection or through optimized index lookups. For details on specific field index types, configurations, and storage backends, see [Field Index Types](#4.1) and [Index Selection and Storage Backends](#4.2).

**Sources**: [lib/segment/src/payload_storage/query_checker.rs:128-193](), [lib/segment/src/common/utils.rs:20-33]()

## Filter Execution Pipeline

### Cardinality Estimation

The query estimator calculates the expected number of points matching a filter. This is critical for query planning (e.g., deciding whether to use a payload index or a vector index first) [lib/segment/src/index/query_estimator.rs:133-154]().

Title: Cardinality Estimation Pipeline
```mermaid
graph TB
    Filter["Filter"] --> Estimator["query_estimator.rs"]
    Estimator --> CombineMust["combine_must_estimations()"]
    Estimator --> CombineShould["combine_should_estimations()"]
    Estimator --> CombineMinShould["combine_min_should_estimations()"]
    
    CombineMust --> Result["CardinalityEstimation<br/>(min, exp, max)"]
    
    Result --> Clauses["primary_clauses: Vec&lt;PrimaryCondition&gt;"]
```

**Sources**: [lib/segment/src/index/query_estimator.rs:133-154](), [lib/segment/src/index/query_estimator.rs:187-205](), [lib/segment/src/index/field_index/mod.rs:64-73]()

### Filter Context and Optimization

The `PayloadIndexRead` trait provides a `filter_context` method that returns an optimized filter container [lib/segment/src/index/payload_index_base.rs:78-82](). This object encapsulates the logic for checking points efficiently during search, often leveraging bitmasks or index-specific iterators.

**Sources**: [lib/segment/src/index/payload_index_base.rs:78-82](), [lib/segment/src/index/plain_payload_index.rs:133-144]()

---

