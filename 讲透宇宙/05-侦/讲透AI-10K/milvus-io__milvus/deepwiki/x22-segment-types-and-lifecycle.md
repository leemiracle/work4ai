<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Segment Types and Lifecycle · fetched 2026-11-19 -->

# Segment Types and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/core/src/common/Utils.h](internal/core/src/common/Utils.h)
- [internal/core/src/common/VectorTrait.h](internal/core/src/common/VectorTrait.h)
- [internal/core/src/mmap/ChunkData.h](internal/core/src/mmap/ChunkData.h)
- [internal/core/src/mmap/ChunkVector.h](internal/core/src/mmap/ChunkVector.h)
- [internal/core/src/mmap/ChunkedColumnTest.cpp](internal/core/src/mmap/ChunkedColumnTest.cpp)
- [internal/core/src/query/CachedSearchIteratorTest.cpp](internal/core/src/query/CachedSearchIteratorTest.cpp)
- [internal/core/src/segcore/ChunkedSegmentSealedImpl.cpp](internal/core/src/segcore/ChunkedSegmentSealedImpl.cpp)
- [internal/core/src/segcore/ChunkedSegmentSealedImpl.h](internal/core/src/segcore/ChunkedSegmentSealedImpl.h)
- [internal/core/src/segcore/ChunkedSegmentSealedTest.cpp](internal/core/src/segcore/ChunkedSegmentSealedTest.cpp)
- [internal/core/src/segcore/ConcurrentVector.cpp](internal/core/src/segcore/ConcurrentVector.cpp)
- [internal/core/src/segcore/ConcurrentVector.h](internal/core/src/segcore/ConcurrentVector.h)
- [internal/core/src/segcore/ConcurrentVectorTest.cpp](internal/core/src/segcore/ConcurrentVectorTest.cpp)
- [internal/core/src/segcore/InsertRecord.h](internal/core/src/segcore/InsertRecord.h)
- [internal/core/src/segcore/SegmentGrowingImpl.cpp](internal/core/src/segcore/SegmentGrowingImpl.cpp)
- [internal/core/src/segcore/SegmentGrowingImpl.h](internal/core/src/segcore/SegmentGrowingImpl.h)
- [internal/core/src/segcore/SegmentGrowingTest.cpp](internal/core/src/segcore/SegmentGrowingTest.cpp)
- [internal/core/src/segcore/SegmentInterface.cpp](internal/core/src/segcore/SegmentInterface.cpp)
- [internal/core/src/segcore/SegmentInterface.h](internal/core/src/segcore/SegmentInterface.h)
- [internal/core/src/segcore/SegmentLoadInfo.cpp](internal/core/src/segcore/SegmentLoadInfo.cpp)
- [internal/core/src/segcore/SegmentLoadInfo.h](internal/core/src/segcore/SegmentLoadInfo.h)
- [internal/core/src/segcore/SegmentLoadInfoTest.cpp](internal/core/src/segcore/SegmentLoadInfoTest.cpp)
- [internal/core/src/segcore/reduce/Reduce.cpp](internal/core/src/segcore/reduce/Reduce.cpp)
- [internal/core/src/segcore/reduce/Reduce.h](internal/core/src/segcore/reduce/Reduce.h)
- [internal/core/src/segcore/segment_c.cpp](internal/core/src/segcore/segment_c.cpp)
- [internal/core/src/segcore/segment_c.h](internal/core/src/segcore/segment_c.h)
- [internal/core/unittest/test_sealed.cpp](internal/core/unittest/test_sealed.cpp)
- [internal/util/segcore/reduce.go](internal/util/segcore/reduce.go)

</details>



This document explains the different segment types in Milvus's core engine (Segcore) and how segments transition through their lifecycle states. Segments are the fundamental data storage units in Milvus, containing collections of rows with their associated field data, indexes, and metadata.

For query execution on segments, see [Search and Query Execution](#2.5.3). For segment loading on QueryNode, see [Segment Loader and Manager](#2.5.1). For segment allocation and coordination at the cluster level, see [Segment Allocation and Flushing](#2.3.4).

---

## Segment Types Overview

Milvus uses three primary segment types, each serving a distinct role in the data ingestion and query pipeline:

| Segment Type | Mutability | Location | Primary Use Case | Implementation |
|--------------|------------|----------|------------------|----------------|
| **Growing** | Mutable | DataNode memory | Real-time inserts and deletes | `SegmentGrowingImpl` [internal/core/src/segcore/SegmentGrowingImpl.h:84]() |
| **Sealed** | Immutable | QueryNode (memory/disk) | Indexed search and queries | `ChunkedSegmentSealedImpl` [internal/core/src/segcore/ChunkedSegmentSealedImpl.h:104]() |
| **L0** | Append-only | QueryNode memory | Delete record buffering | Special sealed segment [internal/core/src/segcore/SegmentInterface.h:200-202]() |

Sources: [internal/core/src/segcore/SegmentGrowingImpl.h:84](), [internal/core/src/segcore/ChunkedSegmentSealedImpl.h:104](), [internal/core/src/segcore/SegmentInterface.h:200-202]()

---

## Segment Type Characteristics

### Growing Segments

Growing segments are mutable data structures that accept real-time inserts and deletes. They reside in DataNode memory during data ingestion and in QueryNode memory for streaming queries.

**Key characteristics:**
- **Mutable data structure**: Supports continuous `Insert()` and `Delete()` operations via `SegmentGrowingImpl` [internal/core/src/segcore/SegmentGrowingImpl.h:89-105]().
- **Concurrent vector storage**: Uses `ConcurrentVector<T>` and `ThreadSafeValidData` for thread-safe field data and null bitmap storage [internal/core/src/segcore/ConcurrentVector.h:62]().
- **Interim indexing**: Optional in-memory indexes for vector fields when enabled [internal/core/src/segcore/SegmentGrowingImpl.h:128-131]().
- **PK lookup management**: Maintains internal mapping for primary key containment and lookup via `InsertRecord<false>` [internal/core/src/segcore/InsertRecord.h:427]().

Sources: [internal/core/src/segcore/SegmentGrowingImpl.h:84-230](), [internal/core/src/segcore/ConcurrentVector.h:62-140]()

### Sealed Segments

Sealed segments are immutable, optimized for high-performance queries. They transition from growing segments when flush triggers occur (size limits, time thresholds, or manual sealing).

**Key characteristics:**
- **Immutable storage**: No modifications after sealing; optimized for read-heavy workloads through `ChunkedSegmentSealedImpl` [internal/core/src/segcore/ChunkedSegmentSealedImpl.h:104]().
- **Chunked column format**: Data stored in columnar chunks for efficient scanning via `ChunkedColumnInterface` [internal/core/src/mmap/ChunkedColumnInterface.h]().
- **Full indexing support**: Supports all Knowhere index types (HNSW, IVF, DiskANN, etc.) loaded via `LoadIndex()` [internal/core/src/segcore/ChunkedSegmentSealedImpl.cpp:116-120]().
- **Memory-mapped I/O**: Optional mmap integration via `MmapManager` to reduce memory footprint [internal/core/src/segcore/ChunkedSegmentSealedImpl.h:85]().

Sources: [internal/core/src/segcore/ChunkedSegmentSealedImpl.h:104-150](), [internal/core/src/segcore/ChunkedSegmentSealedImpl.cpp:116-120]()

### L0 Segments

L0 segments are special sealed segments containing only delete records. They serve as a buffering layer for deletes before propagation to sealed segments during compaction.

**Key characteristics:**
- **Delete-only storage**: Contains primary keys and timestamps of deleted entities managed by `DeletedRecord` [internal/core/src/segcore/DeletedRecord.h:69-112]().
- **Applied at query time**: Delete filters are applied dynamically to sealed segment search results [internal/core/src/segcore/SegmentInterface.h:188-191]().
- **Small memory footprint**: Only stores PK and timestamp index structures [internal/core/src/segcore/DeletedRecord.h:51]().

Sources: [internal/core/src/segcore/DeletedRecord.h:69-185](), [internal/core/src/segcore/SegmentInterface.h:188-191]()

---

## Segment Creation, Initialization & Lifecycle

### Segment Factory and Code Entity Mapping

Segments are instantiated via C API bridge functions in `segment_c.cpp` which invoke `CreateSegment()` to dispatch to either `SegmentGrowingImpl` or `ChunkedSegmentSealedImpl`.

Diagram: Segment Creation Architecture & Code Entities
```mermaid
graph TB
    Client["Go/CGO Caller"] -->|"NewSegment / NewSegmentWithLoadInfo"| CAPI["segment_c.cpp:<br/>CreateSegment()"]
    CAPI -->|"SegmentType::Growing"| GrowingFactory["CreateGrowingSegment()<br/>SegmentGrowingImpl"]
    CAPI -->|"SegmentType::Sealed / Indexing"| SealedFactory["CreateSealedSegment()<br/>ChunkedSegmentSealedImpl"]
    
    GrowingFactory --> GrowingImpl["SegmentGrowingImpl<br/>(internal/core/src/segcore/SegmentGrowingImpl.h)"]
    SealedFactory --> SealedImpl["ChunkedSegmentSealedImpl<br/>(internal/core/src/segcore/ChunkedSegmentSealedImpl.h)"]
    
    GrowingImpl -.->|"implements"| Interface["SegmentInterface<br/>(internal/core/src/segcore/SegmentInterface.h)"]
    SealedImpl -.->|"implements"| Interface
```
Sources: [internal/core/src/segcore/segment_c.cpp:107-138](), [internal/core/src/segcore/SegmentInterface.h:123]()

### Growing Segment Initialization Workflow

```mermaid
sequenceDiagram
    participant Caller as segment_c.cpp
    participant SegGrowing as SegmentGrowingImpl
    participant InsRec as InsertRecord<false>
    participant DelRec as DeletedRecord
    
    Caller->>SegGrowing: CreateGrowingSegment(schema, index_meta, segment_id, config)
    SegGrowing->>InsRec: Constructor initializes schema & ConcurrentVectors
    SegGrowing->>DelRec: Constructor initializes delete timestamp index
    SegGrowing-->>Caller: Returns std::unique_ptr<SegmentInterface>
```
Sources: [internal/core/src/segcore/SegmentGrowingImpl.cpp:182-219](), [internal/core/src/segcore/SegmentGrowingImpl.h:84-130]()

---

## InsertRecord, DeletedRecord, and SegmentLoadInfo Mechanism

### Data Structures for Mutation and Storage

- **`InsertRecord`**: Manages insert data storage. `InsertRecord<false>` uses `ConcurrentVector<T>` for growing segments, whereas `InsertRecord<true>` uses optimized offset structures (`CompressedInt64PkArray`) for sealed segments [internal/core/src/segcore/InsertRecord.h:53-439]().
- **`DeletedRecord`**: Tracks deletions across segments. It supports `StreamPush` and `InternalPush` to map primary keys to segment offsets and populate internal delete bitsets [internal/core/src/segcore/DeletedRecord.h:117-182]().
- **`SegmentLoadInfo`**: Protobuf-backed metadata structure defining manifest paths, field data binlogs, index parameters, and column groups (`ColumnGroups`) used by `ChunkedSegmentSealedImpl` to load storage data [internal/core/src/segcore/SegmentLoadInfo.cpp:39-76]().

Diagram: Segment Load and Manifest Resolution
```mermaid
graph TB
    LoadInfo["SegmentLoadInfo<br/>(SegmentLoadInfo.cpp)"] -->|"GetColumnGroups()"| LoonManifest["GetLoonManifest()<br/>(milvus-storage)"]
    LoonManifest --> ColumnGroups["milvus_storage::api::ColumnGroups"]
    ColumnGroups --> ChunkReader["OpenChunkReaderSync()<br/>ChunkedSegmentSealedImpl.cpp"]
    ChunkReader --> SealedStorage["ChunkedColumn / ChunkedColumnGroup<br/>(ChunkedSegmentSealedImpl)"]
```
Sources: [internal/core/src/segcore/SegmentLoadInfo.cpp:39-76](), [internal/core/src/segcore/ChunkedSegmentSealedImpl.cpp:183-200](), [internal/core/src/segcore/ChunkedSegmentSealedImpl.h:104]()

---

## Summary Table: Segment Type Comparison

| Aspect | Growing Segment | Sealed Segment | L0 Segment |
|--------|----------------|----------------|------------|
| **Implementation** | `SegmentGrowingImpl` [internal/core/src/segcore/SegmentGrowingImpl.h:84]() | `ChunkedSegmentSealedImpl` [internal/core/src/segcore/ChunkedSegmentSealedImpl.h:104]() | Special sealed segment [internal/core/src/segcore/SegmentInterface.h:200-202]() |
| **Mutability** | Mutable [internal/core/src/segcore/SegmentGrowingImpl.h:89]() | Immutable [internal/core/src/segcore/ChunkedSegmentSealedImpl.h:104]() | Append-only deletes [internal/core/src/segcore/DeletedRecord.h:69]() |
| **Storage format** | `ConcurrentVector<T>` [internal/core/src/segcore/ConcurrentVector.h:15]() | Chunked columnar [internal/core/src/mmap/ChunkedColumnInterface.h]() | Columnar delete logs [internal/core/src/segcore/DeletedRecord.h:51]() |
| **Primary key index** | `InsertRecord<false>` [internal/core/src/segcore/InsertRecord.h:427]() | `InsertRecord<true>` / Compressed array [internal/core/src/segcore/InsertRecord.h:53]() | `DeletedRecord` index [internal/core/src/segcore/DeletedRecord.h:117]() |
| **Vector indexes** | Optional interim [internal/core/src/segcore/SegmentGrowingImpl.h:128]() | Full Knowhere indexes [internal/core/src/segcore/ChunkedSegmentSealedImpl.cpp:116]() | N/A |
| **Delete support** | `Delete()` with PK lookup [internal/core/src/segcore/SegmentGrowingImpl.h:103]() | Via `LoadDeletedRecord()` [internal/core/src/segcore/ChunkedSegmentSealedImpl.h:123]() | Only delete records [internal/core/src/segcore/DeletedRecord.h:100]() |

Sources: [internal/core/src/segcore/SegmentGrowingImpl.h:84](), [internal/core/src/segcore/ChunkedSegmentSealedImpl.h:104](), [internal/core/src/segcore/SegmentInterface.h:200-202](), [internal/core/src/segcore/ConcurrentVector.h:15](), [internal/core/src/segcore/InsertRecord.h:53-427](), [internal/core/src/segcore/DeletedRecord.h:51-117]()

---

