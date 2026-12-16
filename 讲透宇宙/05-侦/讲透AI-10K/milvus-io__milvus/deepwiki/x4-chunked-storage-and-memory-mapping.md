<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Chunked Storage and Memory Mapping · fetched 2026-11-19 -->

# Chunked Storage and Memory Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/core/src/common/Chunk.h](internal/core/src/common/Chunk.h)
- [internal/core/src/common/ChunkTarget.cpp](internal/core/src/common/ChunkTarget.cpp)
- [internal/core/src/common/ChunkTarget.h](internal/core/src/common/ChunkTarget.h)
- [internal/core/src/common/ChunkTest.cpp](internal/core/src/common/ChunkTest.cpp)
- [internal/core/src/common/ChunkWriter.cpp](internal/core/src/common/ChunkWriter.cpp)
- [internal/core/src/common/ChunkWriter.h](internal/core/src/common/ChunkWriter.h)
- [internal/core/src/common/VectorArrayChunkTest.cpp](internal/core/src/common/VectorArrayChunkTest.cpp)
- [internal/core/src/mmap/ChunkedColumn.h](internal/core/src/mmap/ChunkedColumn.h)
- [internal/core/src/mmap/ChunkedColumnGroup.h](internal/core/src/mmap/ChunkedColumnGroup.h)
- [internal/core/src/mmap/ChunkedColumnGroupTest.cpp](internal/core/src/mmap/ChunkedColumnGroupTest.cpp)
- [internal/core/src/mmap/ChunkedColumnInterface.h](internal/core/src/mmap/ChunkedColumnInterface.h)
- [internal/core/src/segcore/ChunkedSegmentSealedStorageV2Test.cpp](internal/core/src/segcore/ChunkedSegmentSealedStorageV2Test.cpp)
- [internal/core/src/segcore/MemoryPlannerTest.cpp](internal/core/src/segcore/MemoryPlannerTest.cpp)
- [internal/core/src/segcore/memory_planner.cpp](internal/core/src/segcore/memory_planner.cpp)
- [internal/core/src/segcore/memory_planner.h](internal/core/src/segcore/memory_planner.h)
- [internal/core/src/segcore/storagev1translator/ChunkTranslator.cpp](internal/core/src/segcore/storagev1translator/ChunkTranslator.cpp)
- [internal/core/src/segcore/storagev1translator/ChunkTranslator.h](internal/core/src/segcore/storagev1translator/ChunkTranslator.h)
- [internal/core/src/segcore/storagev1translator/DefaultValueChunkTranslator.cpp](internal/core/src/segcore/storagev1translator/DefaultValueChunkTranslator.cpp)
- [internal/core/src/segcore/storagev1translator/DefaultValueChunkTranslator.h](internal/core/src/segcore/storagev1translator/DefaultValueChunkTranslator.h)
- [internal/core/src/segcore/storagev1translator/DefaultValueChunkTranslatorTest.cpp](internal/core/src/segcore/storagev1translator/DefaultValueChunkTranslatorTest.cpp)
- [internal/core/src/segcore/storagev1translator/InterimSealedIndexTranslator.cpp](internal/core/src/segcore/storagev1translator/InterimSealedIndexTranslator.cpp)
- [internal/core/src/segcore/storagev1translator/InterimSealedIndexTranslator.h](internal/core/src/segcore/storagev1translator/InterimSealedIndexTranslator.h)
- [internal/core/src/segcore/storagev1translator/SealedIndexTranslator.cpp](internal/core/src/segcore/storagev1translator/SealedIndexTranslator.cpp)
- [internal/core/src/segcore/storagev1translator/SealedIndexTranslator.h](internal/core/src/segcore/storagev1translator/SealedIndexTranslator.h)
- [internal/core/src/segcore/storagev2translator/GroupCTMeta.h](internal/core/src/segcore/storagev2translator/GroupCTMeta.h)
- [internal/core/src/segcore/storagev2translator/GroupChunkTranslator.cpp](internal/core/src/segcore/storagev2translator/GroupChunkTranslator.cpp)
- [internal/core/src/segcore/storagev2translator/GroupChunkTranslator.h](internal/core/src/segcore/storagev2translator/GroupChunkTranslator.h)
- [internal/core/src/segcore/storagev2translator/GroupChunkTranslatorTest.cpp](internal/core/src/segcore/storagev2translator/GroupChunkTranslatorTest.cpp)
- [internal/core/src/segcore/storagev2translator/ManifestGroupTranslator.cpp](internal/core/src/segcore/storagev2translator/ManifestGroupTranslator.cpp)
- [internal/core/src/segcore/storagev2translator/ManifestGroupTranslator.h](internal/core/src/segcore/storagev2translator/ManifestGroupTranslator.h)
- [internal/core/src/segcore/storagev2translator/ManifestGroupTranslatorTest.cpp](internal/core/src/segcore/storagev2translator/ManifestGroupTranslatorTest.cpp)
- [internal/core/unittest/test_utils/ManifestTestUtil.h](internal/core/unittest/test_utils/ManifestTestUtil.h)

</details>



## Purpose and Scope

This document describes the chunked storage architecture used in Milvus sealed segments (`ChunkedSegmentSealedImpl`), which enables efficient memory management through data chunking and memory-mapped file support (`MmapChunkManager`, `ChunkMmapGuard`). Chunked storage divides field data into fixed-size chunks that can be loaded on-demand, reducing memory footprint and supporting large-scale data operations.

For information about segment lifecycle and types, see [Segment Types and Lifecycle](#2.6.1). For details on how segments are loaded and managed by QueryNode, see [Segment Loader and Manager](#2.5.1).

Sources: [internal/core/src/mmap/ChunkedColumn.h:119-142](), [internal/core/src/common/Chunk.h:75-197]()

## Architecture Overview and Code Entities

The chunked storage system consists of three main layers: the column interface abstraction (`ChunkedColumnInterface`), storage translators (`ChunkTranslator`, `GroupChunkTranslator`, `ManifestGroupTranslator`) that convert between storage formats and in-memory chunks, and the caching layer (`CacheSlot`, `cachinglayer::Manager`) that manages chunk lifecycle.

Title: "Chunked Storage Architecture and Code Entities"
```mermaid
graph TB
    subgraph "SealedSegment"
        CSS[ChunkedSegmentSealedImpl]
        Fields["fields_<br/>map&lt;FieldId, ChunkedColumnInterface&gt;"]
    end
    
    subgraph "ColumnLayer"
        CCI[ChunkedColumnInterface]
        CC[ChunkedColumn]
        CCG[ChunkedColumnGroup]
    end
    
    subgraph "TranslationLayer"
        CT[ChunkTranslator]
        GCT[GroupChunkTranslator]
        MGT[ManifestGroupTranslator]
    end
    
    subgraph "CacheLayer"
        CS["CacheSlot&lt;Chunk&gt; / CacheSlot&lt;GroupChunk&gt;"]
        Manager[cachinglayer::Manager]
    end
    
    subgraph "StorageLayer"
        Binlog[BinlogFiles]
        Parquet[ParquetFiles]
    end
    
    CSS --> Fields
    Fields --> CCI
    CCI --> CC
    CCI --> CCG
    
    CC --> CS
    CCG --> CS
    
    CS --> CT
    CS --> GCT
    CS --> MGT
    
    CT --> Binlog
    GCT --> Parquet
    MGT --> Parquet
    
    CS --> Manager
```
Sources: [internal/core/src/mmap/ChunkedColumn.h:119-128](), [internal/core/src/mmap/ChunkedColumnGroup.h:48-117](), [internal/core/src/segcore/storagev2translator/GroupChunkTranslator.h:35-52](), [internal/core/src/segcore/storagev2translator/ManifestGroupTranslator.h:67-115]()

## Chunked Column Types and Interfaces

### ChunkedColumnInterface

The `ChunkedColumnInterface` [internal/core/src/mmap/ChunkedColumnInterface.h:32-42]() defines the abstract interface for all chunked columns. Key operations include:

| Method | Purpose | Source Citation |
|--------|---------|-----------------|
| `Span(op_ctx, chunk_id)` | Get raw data span for a chunk | [internal/core/src/mmap/ChunkedColumnInterface.h:92-93]() |
| `StringViews(op_ctx, chunk_id)` | Get string views for variable-length data | [internal/core/src/mmap/ChunkedColumnInterface.h:102-106]() |
| `ArrayViews(op_ctx, chunk_id)` | Get array views for array fields | [internal/core/src/mmap/ChunkedColumnInterface.h:108-111]() |
| `IsValid(op_ctx, offset)` | Check if value is valid (nullable support) | [internal/core/src/mmap/ChunkedColumnInterface.h:59-60]() |
| `DataOfChunk(op_ctx, chunk_id)` | Get raw pointer to chunk data | [internal/core/src/mmap/ChunkedColumnInterface.h:55-56]() |
| `NumRows()` | Total number of rows across all chunks | [internal/core/src/mmap/ChunkedColumnInterface.h:76-78]() |
| `num_chunks()` | Total number of chunks | [internal/core/src/mmap/ChunkedColumnInterface.h:80-82]() |

Sources: [internal/core/src/mmap/ChunkedColumnInterface.h:29-188]()

### ChunkedColumn

`ChunkedColumn` implements chunked storage for individual fields using storage version 1 (binlog format). It maintains chunks through a `CacheSlot<Chunk>` that coordinates with translators.

Title: "ChunkedColumn Component Structure"
```mermaid
graph LR
    subgraph "ChunkedColumnNamespace"
        CC[ChunkedColumn]
        Slot["slot_<br/>CacheSlot&lt;Chunk&gt;"]
        Trans[ChunkTranslator]
        NumRows["num_rows_until_chunk_<br/>vector&lt;int64_t&gt;"]
    end
    
    subgraph "AccessMethods"
        GC[GetChunk]
        GAC[GetAllChunks]
        PW["PinWrapper&lt;Chunk*&gt;"]
    end
    
    CC --> Slot
    CC --> NumRows
    Slot --> Trans
    
    GC --> Slot
    GAC --> Slot
    Slot --> PW
```
Sources: [internal/core/src/mmap/ChunkedColumn.h:119-128](), [internal/core/src/mmap/ChunkedColumn.h:47-58]()

### ChunkedColumnGroup

Storage version 2 groups multiple fields into a single column group stored in Parquet format. `ChunkedColumnGroup` manages these groups, coordinating cache slots containing `GroupChunk` instances [internal/core/src/mmap/ChunkedColumnGroup.h:50-58]().

Sources: [internal/core/src/mmap/ChunkedColumnGroup.h:48-55](), [internal/core/src/mmap/ChunkedColumnGroup.h:201-209]()

## Storage Versions and Translation

### Storage Version 1: Binlog Format
Storage v1 uses individual binlog files per field. The `storagev1translator::ChunkTranslator` reads these files and converts them to typed `Chunk` objects.
- `FixedWidthChunk`: for fixed-size types (INT64, FLOAT, VECTOR_FLOAT) [internal/core/src/common/Chunk.h:200-214]()
- `VariableChunk`: for variable-length types (VARCHAR, JSON, GEOMETRY) [internal/core/src/common/Chunk.h:237-253]()
- `ArrayChunk`: for ARRAY fields [internal/core/src/common/Chunk.h:311-329]()

Sources: [internal/core/src/common/Chunk.h:75-394](), [internal/core/src/common/ChunkWriter.cpp:41-76]()

### Storage Version 2: Parquet Column Groups
Storage v2 groups fields into Parquet files. Translator types handle different loading scenarios:
- `GroupChunkTranslator`: Standard column group loading from binlog metadata [internal/core/src/segcore/storagev2translator/GroupChunkTranslator.cpp:68-142]()
- `ManifestGroupTranslator`: Loading from Milvus Storage manifest [internal/core/src/segcore/storagev2translator/ManifestGroupTranslator.cpp:79-115]()

To prevent file overwrite collisions during concurrent updates or reloads (e.g., via `ApplyLoadDiff`), `GroupChunkTranslator` and `ManifestGroupTranslator` employ an atomic monotonic counter `g_mmap_path_generation` to guarantee unique mmap file paths across translator instances [internal/core/src/segcore/storagev2translator/GroupChunkTranslator.cpp:61-66](), [internal/core/src/segcore/storagev2translator/ManifestGroupTranslator.cpp:65-67]().

Sources: [internal/core/src/segcore/storagev2translator/GroupChunkTranslator.cpp:67-161](), [internal/core/src/segcore/storagev2translator/ManifestGroupTranslator.cpp:65-164]()

## Memory Mapping and Caching

Memory mapping allows Milvus to access disk files as if they were in memory, reducing RAM usage.

### ChunkMmapGuard
The `ChunkMmapGuard` manages the lifecycle of memory-mapped regions, performing `munmap` and file unlinking upon destruction [internal/core/src/common/Chunk.h:44-73]().

```cpp
// From internal/core/src/common/Chunk.h:50-57
    ~ChunkMmapGuard() {
        if (mmap_ptr_ != nullptr) {
            munmap(mmap_ptr_, mmap_size_);
        }
        if (!file_path_.empty()) {
            unlink(file_path_.c_str());
        }
    }
```

Sources: [internal/core/src/common/Chunk.h:44-73](), [internal/core/src/segcore/storagev2translator/GroupChunkTranslator.cpp:65]()

## Memory Planner and Resource Control

The `memory_planner` module manages resource budgets during loading via `TransientMemoryBudget` and controls read parallelism [internal/core/src/segcore/memory_planner.cpp:119-135]().

| Parameter / Function | Purpose | Source Citation |
|----------------------|---------|-----------------|
| `FieldDataLoadBatchTargetBytes` | Target size for a batch of fields to load | [internal/core/src/segcore/memory_planner.cpp:64-68]() |
| `FieldDataReadWindowBytes` | Memory window for reading from storage | [internal/core/src/segcore/memory_planner.cpp:82-86]() |
| `ParallelDegreeSplitStrategy` | Splits row group processing by parallel degree | [internal/core/src/segcore/memory_planner.cpp:139-146]() |

Sources: [internal/core/src/segcore/memory_planner.cpp:48-192](), [internal/core/src/segcore/memory_planner.h]()

## Chunk Writing and Serialization

`ChunkWriterBase` and its concrete subclasses (`StringChunkWriter`, `JSONChunkWriter`, `ChunkWriter`) handle the serialization of Arrow arrays into Milvus chunk byte formats [internal/core/src/common/ChunkWriter.h:40-147]().

- **Null Bitmaps**: Merged across Arrow array vectors using bitset copy policies [internal/core/src/common/ChunkWriter.h:55-91]().
- **Offsets and Payloads**: Variable-length payload segments and absolute offsets are computed in a single pass over Arrow arrays [internal/core/src/common/ChunkWriter.cpp:43-107]().

Sources: [internal/core/src/common/ChunkWriter.cpp:41-183](), [internal/core/src/common/ChunkWriter.h:39-144]()

---

