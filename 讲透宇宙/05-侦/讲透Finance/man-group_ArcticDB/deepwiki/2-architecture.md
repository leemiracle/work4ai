<!-- source: DeepWiki mcp.deepwiki.com · repo man-group/ArcticDB · page 2 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cpp/arcticdb/pipeline/frame_slice.hpp](cpp/arcticdb/pipeline/frame_slice.hpp)
- [cpp/arcticdb/stream/aggregator.hpp](cpp/arcticdb/stream/aggregator.hpp)
- [cpp/arcticdb/stream/index.cpp](cpp/arcticdb/stream/index.cpp)
- [cpp/arcticdb/stream/merge.hpp](cpp/arcticdb/stream/merge.hpp)
- [cpp/arcticdb/stream/row_builder.hpp](cpp/arcticdb/stream/row_builder.hpp)
- [cpp/arcticdb/version/version_core.cpp](cpp/arcticdb/version/version_core.cpp)
- [cpp/arcticdb/version/version_core.hpp](cpp/arcticdb/version/version_core.hpp)
- [docs/mkdocs/docs/lib_config.md](docs/mkdocs/docs/lib_config.md)
- [docs/mkdocs/docs/licensing.md](docs/mkdocs/docs/licensing.md)
- [docs/mkdocs/docs/technical/architecture.md](docs/mkdocs/docs/technical/architecture.md)
- [docs/mkdocs/docs/technical/on_disk_storage.md](docs/mkdocs/docs/technical/on_disk_storage.md)
- [docs/mkdocs/docs/technical/release_checks.py](docs/mkdocs/docs/technical/release_checks.py)
- [python/tests/unit/arcticdb/version_store/test_parallel.py](python/tests/unit/arcticdb/version_store/test_parallel.py)
- [python/tests/unit/arcticdb/version_store/test_sort_merge.py](python/tests/unit/arcticdb/version_store/test_sort_merge.py)

</details>



This document provides a high-level architectural overview of ArcticDB, covering the layered design, storage model, and data flow patterns that enable high-performance DataFrame operations. For detailed information about the storage format, see [Storage Model](#2.1). For end-to-end data processing details, see [Data Flow](#2.2).

## Overview

ArcticDB implements a layered architecture designed around a serverless, high-performance DataFrame database. The system transforms Python objects (DataFrames, Series, numpy arrays) into a custom columnar format optimized for time-series data storage and retrieval.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Python Interface Layer"
        Arctic["Arctic Class<br/>Library Management<br/>URI Routing"]
        Library["Library Class<br/>Read/Write Operations<br/>Version Management"]
        QueryBuilder["QueryBuilder<br/>Query Processing<br/>Clause Pipeline"]
    end
    
    subgraph "Core Engine Layer"
        VersionStore["NativeVersionStore<br/>LocalVersionedEngine<br/>C++/Python Bridge"]
        VersionCore["version_core.cpp<br/>write_dataframe_impl<br/>append_impl<br/>update_impl"]
        Normalizer["CompositeNormalizer<br/>DataFrame Serialization<br/>Type Conversion"]
    end
    
    subgraph "Storage Abstraction Layer" 
        VersionMap["VersionMapImpl<br/>Version Tracking<br/>Load Strategies"]
        AsyncStore["AsyncStore<br/>Task Management<br/>Parallel Operations"]
        StorageAdapters["Storage Adapters<br/>S3Storage<br/>LmdbStorage<br/>AzureStorage"]
    end
    
    subgraph "Data Processing Layer"
        ColumnStore["ChunkedBuffer<br/>SegmentInMemory<br/>Sparse Data Handling"]
        Aggregator["Aggregator<br/>RowBuilder<br/>Segmentation Policies"]
        Compression["LZ4/Zstd<br/>Column Encoding<br/>Index Compression"]
    end
    
    Arctic --> Library
    Library --> VersionStore
    VersionStore --> VersionCore
    Library --> QueryBuilder
    VersionStore --> Normalizer
    VersionStore --> VersionMap
    VersionStore --> AsyncStore
    AsyncStore --> StorageAdapters
    Normalizer --> ColumnStore
    ColumnStore --> Aggregator
    ColumnStore --> Compression
```

Sources: [README.md:23-42](), [cpp/arcticdb/version/version_core.hpp:70-131](), [docs/mkdocs/docs/technical/architecture.md:1-19]()

### Four-Layer Storage Architecture

ArcticDB implements a four-layer storage model that provides immutability, versioning, and efficient indexing:

```mermaid
graph TB
    subgraph "Reference Layer"
        RefKeys["Reference Keys<br/>Mutable Pointers<br/>vref/*sUt*SYMBOL"]
    end
    
    subgraph "Version Layer" 
        VersionKeys["Version Keys<br/>ver/ Linked List<br/>Immutable AtomKeys"]
        VersionLinkedList["Version 0 → Version 1 → Version 2<br/>Time Travel Support<br/>Previous Version Pointers"]
    end
    
    subgraph "Index Layer"
        IndexKeys["Table Index Keys<br/>tindex/ B-Tree Structure<br/>IndexSegmentReader"]
        IndexPointers["Data Segment Pointers<br/>Efficient Range Queries<br/>Column Metadata"]
    end
    
    subgraph "Data Layer"
        DataKeys["Table Data Keys<br/>tdata/ Compressed Segments<br/>Columnar Storage"]
        SliceAndKey["SliceAndKey<br/>FrameSlice<br/>SegmentInMemory"]
    end
    
    RefKeys --> VersionKeys
    VersionKeys --> VersionLinkedList
    VersionLinkedList --> IndexKeys
    IndexKeys --> IndexPointers
    IndexPointers --> DataKeys
    DataKeys --> SliceAndKey
```

Sources: [docs/mkdocs/docs/technical/on_disk_storage.md:25-53](), [cpp/arcticdb/pipeline/frame_slice.hpp:243-326]()

## Core Processing Pipeline

The data processing pipeline transforms user data through multiple stages before storage and reconstructs it during reads:

```mermaid
graph LR
    subgraph "Write Path"
        DataFrame["DataFrame Input<br/>pandas/numpy"]
        InputTensorFrame["InputTensorFrame<br/>Normalization<br/>Schema Validation"]
        FrameSlice["FrameSlice<br/>Row/Column Slicing<br/>Segmentation"]
        SegmentInMemory["SegmentInMemory<br/>Columnar Layout<br/>Compression"]
        AtomKey["AtomKey<br/>Storage Write<br/>Version Tracking"]
    end
    
    subgraph "Read Path"
        VersionedItem["VersionedItem<br/>Version Resolution"]
        ReadQuery["ReadQuery<br/>Filtering/Projection<br/>Query Optimization"]
        SegmentAndSlice["SegmentAndSlice<br/>Data Reconstruction"]
        FrameAndDescriptor["FrameAndDescriptor<br/>Type Restoration<br/>DataFrame Creation"]
        OutputFrame["Output DataFrame<br/>User Result"]
    end
    
    DataFrame --> InputTensorFrame
    InputTensorFrame --> FrameSlice
    FrameSlice --> SegmentInMemory
    SegmentInMemory --> AtomKey
    
    VersionedItem --> ReadQuery
    ReadQuery --> SegmentAndSlice
    SegmentAndSlice --> FrameAndDescriptor
    FrameAndDescriptor --> OutputFrame
```

Sources: [cpp/arcticdb/version/version_core.cpp:82-122](), [cpp/arcticdb/pipeline/frame_slice.hpp:226-241](), [cpp/arcticdb/version/version_core.hpp:41-51]()

## Stream Processing Components

ArcticDB uses a stream processing model for efficient data aggregation and segmentation:

```mermaid
graph TB
    subgraph "Stream Aggregation"
        RowBuilder["RowBuilder<br/>Row Construction<br/>Type Validation"]
        Aggregator["Aggregator<br/>SegmentingPolicy<br/>DensityPolicy"]
        SegmentPolicy["RowCountSegmentPolicy<br/>TimeBasedSegmentPolicy<br/>NeverSegmentPolicy"]
    end
    
    subgraph "Index Management"
        TimeseriesIndex["TimeseriesIndex<br/>Timestamp Indexing<br/>Sorted Validation"]
        RowCountIndex["RowCountIndex<br/>Positional Indexing"]
        TableIndex["TableIndex<br/>String Key Indexing"]
    end
    
    subgraph "Schema Handling"
        FixedSchema["FixedSchema<br/>Static Type System"]
        DynamicSchema["DynamicSchema<br/>Runtime Schema Evolution<br/>Column Addition"]
    end
    
    RowBuilder --> Aggregator
    Aggregator --> SegmentPolicy
    TimeseriesIndex --> Aggregator
    RowCountIndex --> Aggregator
    TableIndex --> Aggregator
    FixedSchema --> Aggregator
    DynamicSchema --> Aggregator
```

Sources: [cpp/arcticdb/stream/row_builder.hpp:35-244](), [cpp/arcticdb/stream/aggregator.hpp:144-320](), [cpp/arcticdb/stream/index.cpp:209-249]()

## Concurrency and Async Operations

The system provides parallel processing capabilities through an async task management system:

```mermaid
graph TB
    subgraph "Task Scheduling"
        TaskScheduler["async::TaskScheduler<br/>CPU/IO Thread Pools<br/>Work Distribution"]
        ComponentManager["ComponentManager<br/>Entity Management<br/>Resource Tracking"]
        ProcessingTask["MemSegmentProcessingTask<br/>Parallel Execution<br/>Clause Processing"]
    end
    
    subgraph "Async Storage Operations"
        AsyncStore["AsyncStore<br/>Parallel Reads/Writes<br/>Future Handling"]
        FutureCollect["folly::collect<br/>Future Coordination<br/>Exception Handling"]
        Semaphore["folly::NativeSemaphore<br/>Resource Limiting<br/>Backpressure"]
    end
    
    subgraph "Parallel Query Processing"
        ClauseProcessing["Clause Processing<br/>FilterClause<br/>ProjectClause<br/>AggregationClause"]
        EntityProcessing["Entity ID Management<br/>Work Unit Distribution<br/>Result Coordination"]
    end
    
    TaskScheduler --> ComponentManager
    ComponentManager --> ProcessingTask
    ProcessingTask --> ClauseProcessing
    AsyncStore --> FutureCollect
    FutureCollect --> Semaphore
    ClauseProcessing --> EntityProcessing
```

Sources: [cpp/arcticdb/version/version_core.cpp:626-738](), [cpp/arcticdb/version/version_core.hpp:158-166]()

## Version Management and Updates

ArcticDB implements sophisticated version management supporting append, update, and delete operations:

```mermaid
graph TB
    subgraph "Update Operations"
        AppendImpl["async_append_impl<br/>Incremental Data Addition<br/>Index Validation"]
        UpdateImpl["async_update_impl<br/>Range-based Updates<br/>Segment Intersection"]
        DeleteImpl["delete_range_impl<br/>Range Deletion<br/>Index Reconstruction"]
    end
    
    subgraph "Version Coordination"
        UpdateInfo["UpdateInfo<br/>previous_index_key_<br/>next_version_id_"]
        IndexSegmentReader["IndexSegmentReader<br/>Metadata Reading<br/>Bucketization Info"]
        CompactionOps["CompactIncomplete<br/>SortMerge<br/>Defragmentation"]
    end
    
    subgraph "Conflict Resolution"
        VersionValidation["Schema Validation<br/>Index Compatibility<br/>Sorting Checks"]
        IntersectingSegments["Segment Intersection<br/>Partial Rewrites<br/>Range Handling"]
        VersionKeys["Version Key Generation<br/>AtomKey Creation<br/>Immutable References"]
    end
    
    AppendImpl --> UpdateInfo
    UpdateImpl --> UpdateInfo
    DeleteImpl --> UpdateInfo
    UpdateInfo --> IndexSegmentReader
    IndexSegmentReader --> CompactionOps
    AppendImpl --> VersionValidation
    UpdateImpl --> IntersectingSegments
    IntersectingSegments --> VersionKeys
    VersionValidation --> VersionKeys
```

Sources: [cpp/arcticdb/version/version_core.cpp:148-519](), [cpp/arcticdb/version/version_core.hpp:90-131]()

---

