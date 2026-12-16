# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/mkdocs/docs/api/index.md](docs/mkdocs/docs/api/index.md)
- [docs/mkdocs/docs/api/processing.md](docs/mkdocs/docs/api/processing.md)
- [docs/mkdocs/docs/faq.md](docs/mkdocs/docs/faq.md)
- [docs/mkdocs/docs/index.md](docs/mkdocs/docs/index.md)
- [docs/mkdocs/docs/lib_config.md](docs/mkdocs/docs/lib_config.md)
- [docs/mkdocs/docs/licensing.md](docs/mkdocs/docs/licensing.md)
- [docs/mkdocs/docs/technical/architecture.md](docs/mkdocs/docs/technical/architecture.md)
- [docs/mkdocs/docs/technical/on_disk_storage.md](docs/mkdocs/docs/technical/on_disk_storage.md)
- [docs/mkdocs/docs/technical/release_checks.py](docs/mkdocs/docs/technical/release_checks.py)
- [docs/mkdocs/mkdocs.yml](docs/mkdocs/mkdocs.yml)

</details>



## Purpose and Scope

This document provides a comprehensive overview of ArcticDB, introducing its purpose as a high-performance DataFrame database, key architectural principles, and core features. For detailed information about specific components, see [Architecture](#2), [Core Components](#3), and [Storage System](#4).

## What is ArcticDB?

ArcticDB is a high-performance, serverless DataFrame database engine designed for the Python Data Science ecosystem. It is an embedded database that requires no additional server infrastructure beyond a running Python environment and access to object storage.

**Core System Architecture**

```mermaid
graph TB
    subgraph "Python Interface Layer"
        Arctic["Arctic<br/>(Main Entry Point)"]
        Library["Library<br/>(Symbol Management)"]
        QueryBuilder["QueryBuilder<br/>(Query Processing)"]
    end
    
    subgraph "Core Engine (C++)"
        NativeVersionStore["NativeVersionStore<br/>(Core Storage Engine)"]
        LocalVersionedEngine["LocalVersionedEngine<br/>(Version Management)"]
        CompositeNormalizer["CompositeNormalizer<br/>(Data Transformation)"]
    end
    
    subgraph "Storage Abstraction"
        StorageFactory["StorageFactory<br/>(Backend Selection)"]
        LibraryManager["LibraryManager<br/>(Library Operations)"]
        AsyncStore["AsyncStore<br/>(Parallel I/O)"]
    end
    
    subgraph "Storage Backends"
        S3Storage["S3Storage<br/>(Object Storage)"]
        LmdbStorage["LmdbStorage<br/>(Local Storage)"]
        AzureStorage["AzureStorage<br/>(Azure Blob)"]
        MemoryStorage["MemoryStorage<br/>(In-Memory)"]
    end
    
    Arctic --> NativeVersionStore
    Library --> LocalVersionedEngine
    QueryBuilder --> CompositeNormalizer
    
    NativeVersionStore --> StorageFactory
    LocalVersionedEngine --> LibraryManager
    CompositeNormalizer --> AsyncStore
    
    StorageFactory --> S3Storage
    StorageFactory --> LmdbStorage
    StorageFactory --> AzureStorage
    StorageFactory --> MemoryStorage
```

Sources: [README.md:23-42](), [docs/mkdocs/docs/index.md:4-28](), [docs/mkdocs/docs/technical/architecture.md:3-19]()

## Key Features

ArcticDB provides several distinctive capabilities that differentiate it from traditional databases and storage formats:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Pandas Integration** | Direct read/write of Pandas DataFrames without schema definition | `Library.write()`, `Library.read()` methods |
| **Time-Series Optimization** | Efficient indexing and querying across billions of rows | B-Tree indexing in `IndexLayer` |
| **Versioning (Time Travel)** | Bitemporal database with full version history | Four-layer storage architecture |
| **Schemaless Storage** | Dynamic schemas with optional static schema enforcement | `LibraryOptions.dynamic_schema` |
| **Streaming Data Support** | Built-in support for sparse data and efficient appends | `Library.append()`, `Library.update()` |
| **Processing Engine** | Pandas-like analytics with C++ performance | `LazyDataFrame`, `QueryBuilder` classes |
| **Horizontal Scaling** | Symbol-based partitioning with no shared data | Per-symbol storage isolation |

Sources: [README.md:30-42](), [docs/mkdocs/docs/index.md:12-27](), [docs/mkdocs/docs/faq.md:26-42]()

## Data Flow Architecture

The following diagram illustrates how data flows through the system from Python objects to storage:

**Data Processing Pipeline**

```mermaid
graph TB
    subgraph "Python Data Types"
        DataFrame["pandas.DataFrame"]
        Series["pandas.Series"] 
        Array["numpy.ndarray"]
    end
    
    subgraph "Normalization Layer"
        DataValidation["Data Validation<br/>(Schema Checking)"]
        CompositeNormalizer2["CompositeNormalizer<br/>(Type Conversion)"]
        MetadataGeneration["Metadata Generation<br/>(Index Processing)"]
    end
    
    subgraph "Storage Processing"
        SegmentInMemory["SegmentInMemory<br/>(Column Store)"]
        ChunkedBuffer["ChunkedBuffer<br/>(Data Segmentation)"]
        Compression["Compression<br/>(LZ4/Zstd Encoding)"]
    end
    
    subgraph "Version Management"
        VersionMapImpl["VersionMapImpl<br/>(Version Tracking)"]
        FourLayerStorage["Four-Layer Storage<br/>(Reference→Version→Index→Data)"]
    end
    
    subgraph "Physical Storage"
        KeyValueStore["Key-Value Store<br/>(S3/LMDB/Azure)"]
    end
    
    DataFrame --> DataValidation
    Series --> DataValidation
    Array --> DataValidation
    
    DataValidation --> CompositeNormalizer2
    CompositeNormalizer2 --> MetadataGeneration
    
    MetadataGeneration --> SegmentInMemory
    SegmentInMemory --> ChunkedBuffer
    ChunkedBuffer --> Compression
    
    Compression --> VersionMapImpl
    VersionMapImpl --> FourLayerStorage
    FourLayerStorage --> KeyValueStore
```

Sources: [docs/mkdocs/docs/technical/architecture.md:13-18](), [docs/mkdocs/docs/technical/on_disk_storage.md:14-54]()

## Storage Model Overview

ArcticDB implements a four-layer storage architecture that enables efficient versioning and data retrieval:

1. **Reference Layer**: Maintains mutable pointers to the latest version of each symbol
2. **Version Layer**: Immutable linked list tracking all versions with time-travel capability  
3. **Index Layer**: B-Tree index structure for efficient data location and range queries
4. **Data Layer**: Compressed, column-oriented data segments with deduplication

**Four-Layer Storage Architecture**

```mermaid
graph TB
    subgraph "Reference Layer (Mutable)"
        VersionReference["Version Reference Key<br/>(Points to Latest Version)"]
    end
    
    subgraph "Version Layer (Immutable Linked List)"
        Version1["Version Key v1<br/>(Points to Index)"]
        Version2["Version Key v2<br/>(Points to Index)"]
        Version3["Version Key v3<br/>(Points to Index)"]
    end
    
    subgraph "Index Layer (B-Tree)"
        TableIndex1["Table Index Key<br/>(Data Segment Pointers)"]
        TableIndex2["Table Index Key<br/>(Data Segment Pointers)"]
    end
    
    subgraph "Data Layer (Compressed Segments)"
        TableData1["Table Data Key<br/>(Compressed Column Data)"]
        TableData2["Table Data Key<br/>(Compressed Column Data)"]
        TableData3["Table Data Key<br/>(Compressed Column Data)"]
    end
    
    VersionReference --> Version3
    Version3 --> Version2
    Version2 --> Version1
    
    Version1 --> TableIndex1
    Version2 --> TableIndex1
    Version3 --> TableIndex2
    
    TableIndex1 --> TableData1
    TableIndex1 --> TableData2
    TableIndex2 --> TableData2
    TableIndex2 --> TableData3
```

Sources: [docs/mkdocs/docs/technical/on_disk_storage.md:25-54](), [docs/mkdocs/docs/technical/on_disk_storage.md:65-87]()

## Deployment and Usage Model

ArcticDB operates as an embedded database with the following characteristics:

- **Serverless Architecture**: No server infrastructure required, runs directly in Python processes
- **Storage Backend Flexibility**: Supports S3-compatible storage, Azure Blob Storage, LMDB, and in-memory backends
- **Concurrent Access**: Multiple readers supported, concurrent writers across different symbols
- **Library Organization**: Data organized into libraries containing multiple symbols (DataFrames)

**Library and Symbol Organization**

```mermaid
graph TB
    subgraph "Arctic Instance"
        Arctic2["Arctic<br/>(Storage Backend Connection)"]
    end
    
    subgraph "Libraries"
        Library1["Library: 'trading_data'<br/>(Collection of Symbols)"]
        Library2["Library: 'market_data'<br/>(Collection of Symbols)"]
        Library3["Library: 'research'<br/>(Collection of Symbols)"]
    end
    
    subgraph "Symbols (DataFrames)"
        Symbol1["Symbol: 'AAPL_prices'<br/>(Time-series DataFrame)"]
        Symbol2["Symbol: 'portfolio_positions'<br/>(DataFrame with versions)"]
        Symbol3["Symbol: 'risk_metrics'<br/>(Streaming DataFrame)"]
        Symbol4["Symbol: 'economic_indicators'<br/>(Historical DataFrame)"]
    end
    
    Arctic2 --> Library1
    Arctic2 --> Library2
    Arctic2 --> Library3
    
    Library1 --> Symbol1
    Library1 --> Symbol2
    Library2 --> Symbol3
    Library3 --> Symbol4
```

Sources: [docs/mkdocs/docs/index.md:65-91](), [README.md:106-128](), [docs/mkdocs/docs/faq.md:149-155]()

ArcticDB is designed for analytical workloads requiring high throughput data access, time-series processing, and the ability to maintain historical versions of evolving datasets. Its embedded architecture makes it suitable for research environments, data pipelines, and applications requiring fast DataFrame operations without database administration overhead.

---

# Page: Architecture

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

# Page: Storage Model

# Storage Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cpp/arcticdb/version/test/test_stream_version_data.cpp](cpp/arcticdb/version/test/test_stream_version_data.cpp)
- [cpp/arcticdb/version/test/test_version_map.cpp](cpp/arcticdb/version/test/test_version_map.cpp)
- [cpp/arcticdb/version/test/test_version_map_batch.cpp](cpp/arcticdb/version/test/test_version_map_batch.cpp)
- [cpp/arcticdb/version/test/version_backwards_compat.hpp](cpp/arcticdb/version/test/version_backwards_compat.hpp)
- [cpp/arcticdb/version/version_functions.hpp](cpp/arcticdb/version/version_functions.hpp)
- [cpp/arcticdb/version/version_map.hpp](cpp/arcticdb/version/version_map.hpp)
- [cpp/arcticdb/version/version_map_batch_methods.cpp](cpp/arcticdb/version/version_map_batch_methods.cpp)
- [cpp/arcticdb/version/version_map_batch_methods.hpp](cpp/arcticdb/version/version_map_batch_methods.hpp)
- [cpp/arcticdb/version/version_map_entry.hpp](cpp/arcticdb/version/version_map_entry.hpp)
- [cpp/arcticdb/version/version_utils.hpp](cpp/arcticdb/version/version_utils.hpp)
- [docs/mkdocs/docs/lib_config.md](docs/mkdocs/docs/lib_config.md)
- [docs/mkdocs/docs/licensing.md](docs/mkdocs/docs/licensing.md)
- [docs/mkdocs/docs/technical/architecture.md](docs/mkdocs/docs/technical/architecture.md)
- [docs/mkdocs/docs/technical/on_disk_storage.md](docs/mkdocs/docs/technical/on_disk_storage.md)
- [docs/mkdocs/docs/technical/release_checks.py](docs/mkdocs/docs/technical/release_checks.py)

</details>



This document explains ArcticDB's four-layer storage architecture and its on-disk data format. It covers how data is organized from the reference layer down to the physical storage layer, the different key types used, and the version management system that enables time travel capabilities.

For information about data flow through the processing pipeline, see [Data Flow](#2.2). For details about specific storage backends and their implementations, see [Storage Backends](#4.1).

## Four-Layer Architecture Overview

ArcticDB's storage model is built on a four-layer hierarchy that provides immutable versioning, efficient indexing, and optimized data storage. Each layer serves a specific purpose in the overall storage strategy.

```mermaid
graph TD
    RefLayer["Reference Layer"]
    VersionLayer["Version Layer"] 
    IndexLayer["Index Layer"]
    DataLayer["Data Layer"]
    
    RefLayer --> VersionLayer
    VersionLayer --> IndexLayer
    IndexLayer --> DataLayer
    
    RefLayer -.-> RefKey["VERSION_REF keys<br/>Mutable pointers"]
    VersionLayer -.-> VersionKey["VERSION keys<br/>Immutable linked list"]
    IndexLayer -.-> IndexKey["TABLE_INDEX keys<br/>B-Tree structure"]
    DataLayer -.-> DataKey["TABLE_DATA keys<br/>Compressed segments"]
```

**Reference Layer Architecture**
Sources: [docs/mkdocs/docs/technical/on_disk_storage.md:27-31]()

### Reference Layer

The reference layer maintains active pointers to the head of each symbol's version chain. This is the only mutable component in ArcticDB's storage format, allowing fast retrieval of the latest version without traversing the entire version history.

- **Key Type**: `VERSION_REF` (Reference keys)
- **Mutability**: Mutable - values can be overwritten
- **Purpose**: Fast access to latest version of each symbol
- **Storage**: Contains pointers to the head of version layer linked lists

Sources: [docs/mkdocs/docs/technical/on_disk_storage.md:27-31](), [cpp/arcticdb/version/version_utils.hpp:144-164]()

### Version Layer

The version layer implements an immutable linked list structure where each node contains:
- A pointer to the next (older) version in the chain
- A pointer to the corresponding index key
- Metadata about version status (live/deleted)

```mermaid
graph LR
    Head["Head Version<br/>v2"] --> V1["Version v1<br/>→ index_v1<br/>→ v0"]
    V1 --> V0["Version v0<br/>→ index_v0<br/>→ null"]
    
    Head -.-> I2["index_v2"]
    V1 -.-> I1["index_v1"] 
    V0 -.-> I0["index_v0"]
    
    I2 --> D2["Data Segments"]
    I1 --> D1["Data Segments"]
    I0 --> D0["Data Segments"]
```

**Version Chain Structure**
Sources: [cpp/arcticdb/version/version_map.hpp:59-86]()

- **Key Type**: `VERSION` (Atom keys)
- **Mutability**: Immutable once written
- **Structure**: Linked list traversed backward through time
- **Compaction**: Long chains can be compacted to improve performance

Sources: [docs/mkdocs/docs/technical/on_disk_storage.md:33-39](), [cpp/arcticdb/version/version_map.hpp:59-86]()

### Index Layer

The index layer provides B-Tree indexing over the data layer, enabling efficient range queries and column selection. Each index key contains pointers to multiple data segments.

- **Key Type**: `TABLE_INDEX` (Atom keys)
- **Mutability**: Immutable
- **Structure**: B-Tree index with pointers to data segments
- **Optimization**: Enables efficient date-range and column filtering

Sources: [docs/mkdocs/docs/technical/on_disk_storage.md:41-47]()

### Data Layer

The data layer stores the actual compressed DataFrame data, segmented by both rows and columns for optimal query performance.

- **Key Type**: `TABLE_DATA` (Atom keys)
- **Mutability**: Immutable
- **Segmentation**: Configurable via `rows_per_segment` and `columns_per_segment`
- **Compression**: Uses LZ4/Zstd compression algorithms
- **Reuse**: Data segments are reused across versions when unchanged

Sources: [docs/mkdocs/docs/technical/on_disk_storage.md:49-53](), [docs/mkdocs/docs/technical/on_disk_storage.md:92-98]()

## Key Types and Storage Classification

ArcticDB uses different key types to organize data across the storage layers. Keys are classified as either Atom keys (immutable) or Reference keys (mutable).

| Key Type | Classification | Storage Layer | Purpose |
|----------|---------------|---------------|---------|
| `VERSION_REF` | Reference | Reference | Latest version pointer |
| `VERSION` | Atom | Version | Version chain links |
| `TABLE_INDEX` | Atom | Index | Data segment index |
| `TABLE_DATA` | Atom | Data | Compressed data |
| `TOMBSTONE` | Atom | Version | Deletion markers |
| `TOMBSTONE_ALL` | Atom | Version | Bulk deletion markers |
| `SYMBOL_LIST` | Atom | Management | Symbol lifecycle cache |

Sources: [docs/mkdocs/docs/technical/on_disk_storage.md:65-72]()

## Version Management System

The version management system is implemented through the `VersionMapImpl` class, which maintains an in-memory map of `StreamId` to `VersionMapEntry` for efficient version operations.

```mermaid
graph TD
    VersionMap["VersionMapImpl<br/>Map&lt;StreamId, VersionMapEntry&gt;"]
    
    Entry["VersionMapEntry"]
    Entry --> Head["head_: AtomKey<br/>Latest version pointer"]
    Entry --> Keys["keys_: deque&lt;AtomKey&gt;<br/>Version chain keys"]
    Entry --> Tombstones["tombstones_: map&lt;VersionId, AtomKey&gt;<br/>Individual deletions"]
    Entry --> TombstoneAll["tombstone_all_: AtomKey<br/>Bulk deletion marker"]
    Entry --> Progress["load_progress_: LoadProgress<br/>Loading state tracking"]
    
    VersionMap --> Entry
```

**VersionMapEntry Structure**
Sources: [cpp/arcticdb/version/version_map_entry.hpp:209-439]()

### Core Components

**VersionMapImpl**
- **Purpose**: Central coordinator for all version operations
- **Storage**: In-memory cache with configurable reload intervals
- **Operations**: `write_version`, `get_latest_version`, `delete_versions`
- **Location**: [cpp/arcticdb/version/version_map.hpp:45-102]()

**VersionMapEntry**
- **Purpose**: Per-symbol version state management
- **Key Fields**:
  - `head_`: Pointer to latest version key
  - `keys_`: Ordered collection of version chain keys
  - `tombstones_`: Map of deleted version markers
  - `load_progress_`: State tracking for partial loads

Sources: [cpp/arcticdb/version/version_map.hpp:109](), [cpp/arcticdb/version/version_map_entry.hpp:209-245]()

### Load Strategies

The version system supports different loading strategies to optimize performance based on query patterns:

```mermaid
graph LR
    LoadType["LoadType"]
    LoadType --> Latest["LATEST<br/>Get newest version"]
    LoadType --> All["ALL<br/>Load entire chain"]
    LoadType --> DownTo["DOWNTO<br/>Load to specific version"]
    LoadType --> FromTime["FROM_TIME<br/>Load from timestamp"]
    
    LoadObjective["LoadObjective"]
    LoadObjective --> IncludeDeleted["INCLUDE_DELETED<br/>Include tombstoned versions"]
    LoadObjective --> UndeletedOnly["UNDELETED_ONLY<br/>Skip tombstoned versions"]
```

**Load Strategy Types**
Sources: [cpp/arcticdb/version/version_map_entry.hpp:23-98]()

### Version Chain Operations

**Writing Versions**
The `write_version` method creates new version entries and updates the reference layer:

1. Create new `VERSION` key with data pointer
2. Link to previous version in chain
3. Update `VERSION_REF` to point to new head
4. Maintain in-memory `VersionMapEntry`

Sources: [cpp/arcticdb/version/version_map.hpp:237-247]()

**Tombstone Management** 
Deleted versions are marked with tombstone keys rather than physical deletion:

- `TOMBSTONE`: Marks individual version as deleted
- `TOMBSTONE_ALL`: Marks all versions up to a point as deleted
- Physical data remains for snapshot/time-travel queries

Sources: [cpp/arcticdb/version/version_map_entry.hpp:159-199](), [cpp/arcticdb/version/version_map.hpp:254-279]()

## On-Disk Storage Structure

The on-disk structure varies by storage backend but maintains consistent logical organization. Here's the S3-specific layout:

```mermaid
graph TD
    Bucket["S3 Bucket"]
    Bucket --> LibPrefix["Library Prefix"]
    LibPrefix --> StorageId["Storage ID"]
    
    StorageId --> VRef["vref/<br/>VERSION_REF keys"]
    StorageId --> Ver["ver/<br/>VERSION keys"]  
    StorageId --> TIndex["tindex/<br/>TABLE_INDEX keys"]
    StorageId --> TData["tdata/<br/>TABLE_DATA keys"]
    StorageId --> SL["sl/<br/>SYMBOL_LIST keys"]
    
    VRef -.-> VRefKey["vref/*sUt*SYMBOL_NAME"]
    Ver -.-> VerKey["ver/SYMBOL*version*timestamp*hash"]
    TIndex -.-> TIndexKey["tindex/SYMBOL*version*start*end*hash"]
    TData -.-> TDataKey["tdata/SYMBOL*version*start*end*hash"]
```

**S3 Storage Layout**
Sources: [docs/mkdocs/docs/technical/on_disk_storage.md:80-87]()

### Path Structure Examples

For S3 storage, keys follow specific path patterns to optimize for `ListObjects` operations:

- **Version Reference**: `{bucket}/{prefix}/{storage_id}/vref/*sUt*{symbol}`
- **Version Key**: `{bucket}/{prefix}/{storage_id}/ver/{symbol}*{version}*{timestamp}*{hash}`
- **Index Key**: `{bucket}/{prefix}/{storage_id}/tindex/{symbol}*{version}*{start}*{end}*{hash}`
- **Data Key**: `{bucket}/{prefix}/{storage_id}/tdata/{symbol}*{version}*{start}*{end}*{hash}`

Sources: [docs/mkdocs/docs/technical/on_disk_storage.md:83-86]()

### Storage Backend Abstraction

While path formats differ between backends (S3, LMDB, Azure), the logical four-layer hierarchy remains consistent:

- **S3**: Object keys with prefix-based organization
- **LMDB**: Memory-mapped keys with B-tree structure  
- **Azure**: Blob storage with similar prefix patterns

The storage abstraction layer in [Storage Backends](#4.1) handles these differences transparently.

Sources: [docs/mkdocs/docs/technical/on_disk_storage.md:5-13](), [docs/mkdocs/docs/technical/on_disk_storage.md:21-24]()

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/arrow/array_from_block.hpp](cpp/arcticdb/arrow/array_from_block.hpp)
- [cpp/arcticdb/arrow/arrow_utils.cpp](cpp/arcticdb/arrow/arrow_utils.cpp)
- [cpp/arcticdb/arrow/test/test_arrow.cpp](cpp/arcticdb/arrow/test/test_arrow.cpp)
- [cpp/arcticdb/column_store/chunked_buffer.hpp](cpp/arcticdb/column_store/chunked_buffer.hpp)
- [cpp/arcticdb/column_store/column.cpp](cpp/arcticdb/column_store/column.cpp)
- [cpp/arcticdb/column_store/column.hpp](cpp/arcticdb/column_store/column.hpp)
- [cpp/arcticdb/column_store/memory_segment_impl.cpp](cpp/arcticdb/column_store/memory_segment_impl.cpp)
- [cpp/arcticdb/pipeline/read_frame.cpp](cpp/arcticdb/pipeline/read_frame.cpp)
- [cpp/arcticdb/util/bitset.hpp](cpp/arcticdb/util/bitset.hpp)
- [cpp/proto/arcticc/pb2/descriptors.proto](cpp/proto/arcticc/pb2/descriptors.proto)
- [python/arcticdb/util/test.py](python/arcticdb/util/test.py)
- [python/arcticdb/version_store/_normalization.py](python/arcticdb/version_store/_normalization.py)
- [python/tests/compat/arcticdb/test_compatibility.py](python/tests/compat/arcticdb/test_compatibility.py)
- [python/tests/unit/arcticdb/version_store/test_arrow.py](python/tests/unit/arcticdb/version_store/test_arrow.py)
- [python/tests/unit/arcticdb/version_store/test_normalization.py](python/tests/unit/arcticdb/version_store/test_normalization.py)
- [python/tests/util/mark.py](python/tests/util/mark.py)

</details>



This page explains the end-to-end data flow from Python objects through normalization, segmentation, compression, and storage in ArcticDB. It covers how data transforms as it moves through the system during read, write, update, and query operations.

## System Architecture Overview

ArcticDB processes data through multiple layers, with each layer responsible for specific transformations and operations.

### High-Level Data Flow Architecture

```mermaid
flowchart TB
    subgraph "Python API Layer"
        PythonClient["Python Client"]
        LibraryClass["Library"]
        NativeVersionStore["NativeVersionStore"]
    end
    
    subgraph "Normalization Layer"
        CompositeNormalizer["CompositeNormalizer"]
        DataFrameNormalizer["DataFrameNormalizer"]
        SeriesNormalizer["SeriesNormalizer"]
        MsgPackNormalizer["MsgPackNormalizer"]
    end
    
    subgraph "C++ Core Engine"
        LocalVersionedEngine["LocalVersionedEngine"]
        VersionMapImpl["VersionMapImpl"]
        AsyncStore["AsyncStore"]
    end
    
    subgraph "Storage System"
        SegmentInMemory["SegmentInMemory"]
        Column["Column"]
        ChunkedBuffer["ChunkedBuffer"]
        StorageAdapters["Storage Adapters"]
    end
    
    PythonClient --> LibraryClass
    LibraryClass --> NativeVersionStore
    NativeVersionStore --> CompositeNormalizer
    CompositeNormalizer --> DataFrameNormalizer
    CompositeNormalizer --> SeriesNormalizer
    CompositeNormalizer --> MsgPackNormalizer
    NativeVersionStore --> LocalVersionedEngine
    LocalVersionedEngine --> VersionMapImpl
    LocalVersionedEngine --> AsyncStore
    LocalVersionedEngine --> SegmentInMemory
    SegmentInMemory --> Column
    Column --> ChunkedBuffer
    AsyncStore --> StorageAdapters
```

Sources:
- [python/arcticdb/version_store/_normalization.py:569-581]()
- [python/arcticdb/version_store/_store.py:1-100]()
- [cpp/arcticdb/column_store/memory_segment_impl.cpp:20-35]()
- [cpp/arcticdb/column_store/column.hpp:150-319]()
- [cpp/arcticdb/column_store/chunked_buffer.hpp:38-170]()

## Data Normalization Process

The normalization process is the first major transformation that incoming data undergoes. It converts Python objects into standardized internal representations.

### Normalization Flow

```mermaid
flowchart TD
    subgraph "Input Python Objects"
        DataFrame["pandas.DataFrame"]
        Series["pandas.Series"] 
        NDArray["numpy.ndarray"]
        Other["Other Objects"]
    end
    
    subgraph "CompositeNormalizer Processing"
        CompositeNorm["CompositeNormalizer.normalize()"]
        TryNormalize["_try_normalize()"]
        CheckType["Check Object Type"]
    end
    
    subgraph "Type-Specific Normalizers"
        DFNormalizer["DataFrameNormalizer"]
        SeriesNorm["SeriesNormalizer"] 
        ArrayNorm["NdArrayNormalizer"]
        MsgPackNorm["MsgPackNormalizer"]
    end
    
    subgraph "Internal Representations"
        NPDDataFrame["NPDDataFrame"]
        NormMeta["NormalizationMetadata"]
        FrameData["FrameData"]
    end
    
    DataFrame --> CompositeNorm
    Series --> CompositeNorm
    NDArray --> CompositeNorm
    Other --> CompositeNorm
    
    CompositeNorm --> TryNormalize
    TryNormalize --> CheckType
    
    CheckType --> DFNormalizer
    CheckType --> SeriesNorm
    CheckType --> ArrayNorm
    CheckType --> MsgPackNorm
    
    DFNormalizer --> NPDDataFrame
    SeriesNorm --> NPDDataFrame
    ArrayNorm --> NPDDataFrame
    MsgPackNorm --> NPDDataFrame
    
    NPDDataFrame --> NormMeta
    NPDDataFrame --> FrameData
```

### NPDDataFrame Structure

The `NPDDataFrame` is the core normalized representation:

| Field | Type | Description |
|-------|------|-------------|
| `index_names` | `List[str]` | Names of index columns |
| `column_names` | `List[str]` | Names of data columns |
| `index_values` | `List[np.ndarray]` | Index data arrays |
| `columns_values` | `List[np.ndarray]` | Column data arrays |
| `sorted` | `_SortedValue` | Sort status information |

### Primitive Type Conversion

The `_to_primitive()` function handles conversion of Python objects to storage-efficient primitive types:

```mermaid
flowchart LR
    subgraph "Python Types"
        PyString["Python str/bytes"]
        PyTimestamp["pd.Timestamp"]  
        PyCategory["Categorical"]
        PyFloat["float/np.floating"]
        PyInt["int/np.integer"]
        PyBool["bool"]
    end
    
    subgraph "Storage Types"
        FixedString["Fixed-width strings"]
        DynamicString["Dynamic strings"]
        DateTime64["datetime64[ns]"]
        Categories["Category codes + metadata"]
        NativeFloat["Native float types"]
        NativeInt["Native int types"]
        NativeBool["Native bool"]
    end
    
    PyString --> FixedString
    PyString --> DynamicString
    PyTimestamp --> DateTime64
    PyCategory --> Categories
    PyFloat --> NativeFloat
    PyInt --> NativeInt
    PyBool --> NativeBool
```

Sources:
- [python/arcticdb/version_store/_normalization.py:569-584]()
- [python/arcticdb/version_store/_normalization.py:71-84]()
- [python/arcticdb/version_store/_normalization.py:196-314]()
- [python/arcticdb/version_store/_normalization.py:109-122]()

## Write Path Implementation

The write path transforms normalized data into stored segments through multiple stages.

### Write Flow with Code Entities

```mermaid
flowchart TD
    subgraph "Python Layer"
        LibWrite["Library.write()"]
        NVSWrite["NativeVersionStore.write()"]
        TryNorm["_try_normalize()"]
    end
    
    subgraph "Normalization Output" 
        NormInput["NormalizedInput"]
        NPDFrame["NPDDataFrame"]
        NormMeta["NormalizationMetadata"]
    end
    
    subgraph "C++ Engine"
        WriteVersioned["write_versioned_dataframe_internal()"]
        WriteImpl["write_dataframe_impl()"]
        CreateSegments["Create SegmentInMemory"]
        FillColumns["Fill Column data"]
    end
    
    subgraph "Storage Layer"
        ChunkedBuf["ChunkedBuffer allocation"]
        ColumnData["Column.set_scalar()/.push_back()"]
        AsyncWrite["AsyncStore operations"]
        StorageWrite["Storage backend write"]
    end
    
    LibWrite --> NVSWrite
    NVSWrite --> TryNorm
    TryNorm --> NPDFrame
    TryNorm --> NormMeta
    NPDFrame --> NormInput
    NormMeta --> NormInput
    NormInput --> WriteVersioned
    WriteVersioned --> WriteImpl
    WriteImpl --> CreateSegments
    CreateSegments --> FillColumns
    FillColumns --> ChunkedBuf
    FillColumns --> ColumnData
    WriteImpl --> AsyncWrite
    AsyncWrite --> StorageWrite
```

### Column Storage Process

Data flows into `Column` objects which manage storage in `ChunkedBuffer` instances:

```mermaid
flowchart LR
    subgraph "Column Operations"
        SetScalar["Column.set_scalar()"]
        PushBack["Column.push_back()"]
        SetExternal["Column.set_external_block()"]
        SetArray["Column.set_array()"]
    end
    
    subgraph "ChunkedBuffer Management"
        Ensure["ChunkedBuffer.ensure()"]
        AddBlock["add_block()"]
        Commit["commit()"]
    end
    
    subgraph "Memory Layout"
        MemBlock["MemBlock allocation"]
        BlockData["Block data storage"]
        Offsets["Block offset tracking"]
    end
    
    SetScalar --> Ensure
    PushBack --> Ensure
    SetExternal --> AddBlock
    SetArray --> Ensure
    
    Ensure --> AddBlock
    AddBlock --> MemBlock
    Ensure --> Commit
    Commit --> BlockData
    AddBlock --> Offsets
```

Sources:
- [python/arcticdb/version_store/_normalization.py:854-877]()
- [cpp/arcticdb/column_store/column.hpp:372-409]()
- [cpp/arcticdb/column_store/column.cpp:117-188]()
- [cpp/arcticdb/column_store/chunked_buffer.hpp:198-245]()

## Read Path Implementation

The read path reverses the write process, reconstructing Python objects from stored segments through decoding and denormalization.

### Read Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Read Request Processing"
        LibRead["Library.read()"]
        NVSRead["NativeVersionStore.read()"] 
        ReadInternal["read_dataframe_version_internal()"]
    end
    
    subgraph "Pipeline Context Setup"
        PipelineCtx["PipelineContext"]
        SliceAndKeys["slice_and_keys_"]
        FilterCols["filter_columns_"]
        MarkIndexSlices["mark_index_slices()"]
    end
    
    subgraph "Frame Allocation"
        AllocFrame["allocate_frame()"]
        GetDescriptor["get_filtered_descriptor()"]
        ContiguousFrame["allocate_contiguous_frame()"]
        ChunkedFrame["allocate_chunked_frame()"]
    end
    
    subgraph "Data Decoding"
        DecodeFields["decode_index_field()"]
        DecodeColumns["decode data columns"]
        HandleTruncation["handle_truncation()"]
        DecodeStringPool["decode_string_pool()"]
    end
    
    subgraph "Denormalization"
        FrameData["FrameData.from_npd_df()"]
        Denormalize["normalizer.denormalize()"]
        RestoreTypes["Type restoration"]
    end
    
    LibRead --> NVSRead
    NVSRead --> ReadInternal
    ReadInternal --> PipelineCtx
    PipelineCtx --> SliceAndKeys
    PipelineCtx --> FilterCols
    PipelineCtx --> MarkIndexSlices
    
    PipelineCtx --> AllocFrame
    AllocFrame --> GetDescriptor
    GetDescriptor --> ContiguousFrame
    GetDescriptor --> ChunkedFrame
    
    AllocFrame --> DecodeFields
    DecodeFields --> DecodeColumns
    DecodeColumns --> HandleTruncation
    DecodeColumns --> DecodeStringPool
    
    DecodeColumns --> FrameData
    FrameData --> Denormalize
    Denormalize --> RestoreTypes
```

### Memory Segment Reconstruction

During reads, `SegmentInMemory` objects are reconstructed from storage:

```mermaid
flowchart LR
    subgraph "Storage Data"
        EncodedSegment["Encoded segment data"]
        SegmentHeader["SegmentHeader"]
        CompressedData["Compressed column data"]
        StringPool["String pool data"]
    end
    
    subgraph "Decoding Process"
        SkipHeaders["skip_heading_fields()"]
        DecodeIndex["decode_index_field()"] 
        DecodeBody["decode body fields"]
        DecodeStrings["decode_string_pool()"]
    end
    
    subgraph "Reconstructed Objects"
        SegMemory["SegmentInMemory"]
        ColumnObjs["Column objects"]
        ChunkedBufs["ChunkedBuffer data"]
        StringPoolObj["StringPool"]
    end
    
    EncodedSegment --> SkipHeaders
    SegmentHeader --> SkipHeaders
    SkipHeaders --> DecodeIndex
    CompressedData --> DecodeBody
    StringPool --> DecodeStrings
    
    DecodeIndex --> ColumnObjs
    DecodeBody --> ColumnObjs
    DecodeStrings --> StringPoolObj
    ColumnObjs --> SegMemory
    ChunkedBufs --> ColumnObjs
```

### Denormalization Back to Python Types

The denormalization process converts internal representations back to Python objects:

| Internal Type | Denormalization Process | Output Type |
|---------------|-------------------------|-------------|
| `NPDDataFrame` | `DataFrameNormalizer.denormalize()` | `pandas.DataFrame` |
| `NPDSeries` | `SeriesNormalizer.denormalize()` | `pandas.Series` |
| Fixed strings | String inflation | Native Python strings |
| Dynamic strings | String pool lookup | Native Python strings |
| Categorical data | Category reconstruction | `pandas.Categorical` |
| Pickled objects | `MsgPackNormalizer.denormalize()` | Original Python objects |

Sources:
- [cpp/arcticdb/pipeline/read_frame.cpp:94-129]()
- [cpp/arcticdb/pipeline/read_frame.cpp:135-170]()
- [cpp/arcticdb/pipeline/read_frame.cpp:182-203]()
- [python/arcticdb/version_store/_normalization.py:879-885]()
- [python/arcticdb/version_store/_normalization.py:420-446]()

## Update and Append Operations

ArcticDB provides specialized operations for updating or appending to existing data. These operations have different data flow patterns compared to simple writes.

```mermaid
flowchart TD
    subgraph "Client Operations"
        Update["update()"]
        Append["append()"]
    end
    
    subgraph "Version Management"
        GetInfo["get_latest_undeleted_version_and_next_version_id()"]
        CheckExisting["Check Existing Data"]
    end
    
    subgraph "Operation Processing"
        UpdateImpl["update_impl()"]
        AppendImpl["append_impl()"]
        SchemaCheck["Check Schema Compatibility"]
        SortCheck["Check Data Sorting"]
    end
    
    subgraph "Data Processing"
        MergeData["Merge with Existing Data"]
        RewriteSegments["Rewrite Affected Segments"]
        UpdateIndex["Update Index"]
    end
    
    subgraph "Versioning"
        WriteVersion["Write New Version"]
        PrunePrev["Prune Previous Versions (Optional)"]
    end
    
    Update --> GetInfo
    Append --> GetInfo
    GetInfo --> CheckExisting
    
    CheckExisting --> UpdateImpl
    CheckExisting --> AppendImpl
    
    UpdateImpl --> SchemaCheck
    AppendImpl --> SchemaCheck
    SchemaCheck --> SortCheck
    
    SortCheck --> MergeData
    MergeData --> RewriteSegments
    RewriteSegments --> UpdateIndex
    
    UpdateIndex --> WriteVersion
    WriteVersion --> PrunePrev
    
    classDef blue fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class "Client Operations" blue;
    class "Version Management" blue;
    class "Operation Processing" blue;
    class "Data Processing" blue;
    class "Versioning" blue;
```

Key differences in update and append flows:

1. **Update Operation**:
   - Requires timestamp index
   - Overwrites data in specified range
   - Checks data is sorted for both input and existing data
   - Merges with existing data outside the update range

2. **Append Operation**:
   - Adds new data to the end of existing data
   - Schema must be compatible
   - Existing data must be timestamp-indexed and sorted (for validate_index=True)

Sources:
- [python/arcticdb/version_store/library.py:334-365]()
- [cpp/arcticdb/version/local_versioned_engine.cpp:84-203]()
- [cpp/arcticdb/version/version_core.cpp:133-203]()
- [cpp/arcticdb/version/version_core.cpp:302-365]()

## Data Segmentation and Storage

Data is broken into segments for efficient storage and retrieval. The segmentation process affects how data flows through the system.

### Segment Creation Process

```mermaid
flowchart TD
    subgraph "Input Processing"
        InputData["Normalized data arrays"]
        RowCount["Calculate total rows"]
        ColumnCount["Count columns"]
    end
    
    subgraph "Segmentation Logic"
        SegmentConfig["Segment configuration"]
        RowsPerSegment["~100,000 rows per segment"]
        ColsPerSegment["~127 columns per segment"]
        CreateSegments["Create SegmentInMemory objects"]
    end
    
    subgraph "Column Storage"
        AllocColumns["Allocate Column objects"]
        ChunkedAlloc["ChunkedBuffer allocation"]
        FillData["Fill column data"]
        SetRowData["Column.set_row_data()"]
    end
    
    subgraph "Compression and Encoding"
        CompressData["Apply compression"]
        EncodeSegment["Encode segment"]
        GenerateKeys["Generate storage keys"]
    end
    
    InputData --> RowCount
    InputData --> ColumnCount
    RowCount --> SegmentConfig
    ColumnCount --> SegmentConfig
    SegmentConfig --> RowsPerSegment
    SegmentConfig --> ColsPerSegment
    SegmentConfig --> CreateSegments
    
    CreateSegments --> AllocColumns
    AllocColumns --> ChunkedAlloc
    ChunkedAlloc --> FillData
    FillData --> SetRowData
    
    CreateSegments --> CompressData
    CompressData --> EncodeSegment
    EncodeSegment --> GenerateKeys
```

### ChunkedBuffer Memory Layout

The `ChunkedBuffer` class manages memory in blocks for efficient allocation:

```mermaid
flowchart LR
    subgraph "ChunkedBuffer Structure"
        ChunkedBuf["ChunkedBuffer"]
        BlockList["blocks_: vector<MemBlock*>"]
        Offsets["block_offsets_: vector<size_t>"]
        RegularSized["regular_sized_until_"]
    end
    
    subgraph "Memory Blocks"
        Block0["MemBlock[0]<br/>DefaultBlockSize"]
        Block1["MemBlock[1]<br/>DefaultBlockSize"]  
        BlockN["MemBlock[N]<br/>Variable size"]
    end
    
    subgraph "Data Access"
        Ensure["ensure(size)"]
        PtrCast["ptr_cast<T>()"]
        BlockAndOffset["block_and_offset()"]
    end
    
    ChunkedBuf --> BlockList
    ChunkedBuf --> Offsets
    ChunkedBuf --> RegularSized
    
    BlockList --> Block0
    BlockList --> Block1
    BlockList --> BlockN
    
    ChunkedBuf --> Ensure
    ChunkedBuf --> PtrCast
    ChunkedBuf --> BlockAndOffset
```

### String Data Handling

String data requires special processing through string pools:

```mermaid
flowchart TD
    subgraph "String Input"
        StringData["Python string data"]
        FixedStrings["Fixed-width strings"]
        DynamicStrings["Dynamic strings"]
    end
    
    subgraph "String Pool Management"
        StringPool["StringPool creation"]
        GetOffset["StringPool.get()"]
        Deduplication["String deduplication"]
        OffsetStorage["Store string offsets"]
    end
    
    subgraph "Column Storage"
        StringOffsets["Column stores offsets"]
        StringPoolSeparate["String pool stored separately"]
        InflateOnRead["inflate_string_arrays() on read"]
    end
    
    StringData --> FixedStrings
    StringData --> DynamicStrings
    
    DynamicStrings --> StringPool
    StringPool --> GetOffset
    GetOffset --> Deduplication
    Deduplication --> OffsetStorage
    
    OffsetStorage --> StringOffsets
    StringPool --> StringPoolSeparate
    StringPoolSeparate --> InflateOnRead
    StringOffsets --> InflateOnRead
```

Sources:
- [cpp/arcticdb/column_store/memory_segment_impl.cpp:90-114]()
- [cpp/arcticdb/column_store/chunked_buffer.hpp:198-245]()
- [cpp/arcticdb/column_store/column.cpp:499-573]()
- [cpp/arcticdb/column_store/string_pool.hpp:1-100]()

## Staged Data and Batch Operations

ArcticDB supports staged data writes for concurrent operations and batch operations for efficiency.

```mermaid
flowchart TD
    subgraph "Staged Data Flow"
        Write["write(staged=True)"]
        Stage["stage()"]
        AppendRef["Create Append Reference"]
        StoreData["Store Incomplete Data"]
        Finalize["finalize_staged_data()"]
        Sort["sort_and_finalize_staged_data()"]
    end
    
    subgraph "Batch Operations"
        BatchWrite["write_batch()"]
        BatchRead["read_batch()"]
        BatchAppend["append_batch()"]
        BatchUpdate["update_batch()"]
    end
    
    subgraph "Parallel Processing"
        Prepare["Prepare Operations"]
        Execute["Execute in Parallel"]
        Collect["Collect Results"]
        HandleErrors["Handle Errors"]
    end
    
    Write --> Stage
    Stage --> AppendRef
    AppendRef --> StoreData
    
    StoreData --> Finalize
    StoreData --> Sort
    Finalize --> Collect
    Sort --> Collect
    
    BatchWrite --> Prepare
    BatchRead --> Prepare
    BatchAppend --> Prepare
    BatchUpdate --> Prepare
    
    Prepare --> Execute
    Execute --> Collect
    Collect --> HandleErrors
    
    classDef blue fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class "Staged Data Flow" blue;
    class "Batch Operations" blue;
    class "Parallel Processing" blue;
```

Key aspects of staged data and batch operations:

1. **Staged Data**:
   - Allows concurrent writes to the same symbol
   - Data is written to storage but not visible until finalized
   - Finalization creates a new version with all staged data

2. **Batch Operations**:
   - Process multiple symbols in a single operation
   - Return individual results for each symbol
   - Provide error handling without stopping entire batch

Sources:
- [python/arcticdb/version_store/library.py:626-672]()
- [python/arcticdb/version_store/library.py:846-920]()
- [python/tests/unit/arcticdb/version_store/test_parallel.py:58-190]()
- [python/tests/unit/arcticdb/version_store/test_sort_merge.py:27-55]()

## End-to-End Data Flow Example

The following diagram illustrates a complete write-to-read data flow in ArcticDB:

```mermaid
sequenceDiagram
    participant Client as "Python Client"
    participant Library as "Library"
    participant NVS as "NativeVersionStore"
    participant Norm as "Normalizer"
    participant LVE as "LocalVersionedEngine"
    participant VM as "VersionMap"
    participant AS as "AsyncStore"
    participant Storage as "Storage Backend"
    
    %% Write Flow
    Client->>Library: write("symbol", df, metadata)
    Library->>NVS: write(symbol, df, metadata)
    NVS->>Norm: _try_normalize(df, metadata)
    Norm-->>NVS: normalized data, metadata
    NVS->>LVE: write_versioned_dataframe_internal()
    LVE->>VM: get previous version
    VM-->>LVE: previous key (if exists)
    LVE->>LVE: get_de_dup_map()
    LVE->>LVE: write_dataframe_impl()
    LVE->>AS: write segments
    AS->>Storage: async store data
    Storage-->>AS: confirmation
    LVE->>VM: write_version()
    VM->>Storage: store version info
    LVE-->>NVS: versioned item
    NVS-->>Library: versioned item
    Library-->>Client: versioned item
    
    %% Read Flow
    Client->>Library: read("symbol")
    Library->>NVS: read(symbol)
    NVS->>LVE: read_dataframe_version_internal()
    LVE->>VM: get_version_to_read()
    VM-->>LVE: version information
    LVE->>AS: read data
    AS->>Storage: fetch segments
    Storage-->>AS: segment data
    AS-->>LVE: segment data
    LVE-->>NVS: frame and descriptor
    NVS->>Norm: denormalize data
    Norm-->>NVS: pandas DataFrame/Series
    NVS-->>Library: versioned item with data
    Library-->>Client: versioned item with data
```

This sequence diagram shows:

1. A complete write operation followed by a read operation
2. How data and metadata flow through the system layers
3. The key interactions between components
4. The asynchronous nature of storage operations
5. How version information is maintained and used

Sources:
- [python/arcticdb/version_store/library.py:662-772]()
- [python/arcticdb/version_store/_store.py:511-625]()
- [cpp/arcticdb/version/local_versioned_engine.cpp:179-548]()
- [cpp/arcticdb/version/local_versioned_engine.cpp:425-435]()

## Arrow Output Format Support

ArcticDB supports Arrow output format as an alternative to pandas, requiring specific data flow adaptations.

### Arrow Format Data Flow

```mermaid
flowchart TD
    subgraph "Arrow-Specific Processing"
        ArrowRequest["read(_output_format=OutputFormat.ARROW)"]
        AllocChunked["allocate_chunked_frame()"]
        ArrowDescriptor["Arrow-compatible descriptors"]
    end
    
    subgraph "Arrow Column Creation"
        ArrowArrays["arrow_arrays_from_column()"]
        CreatePrimitive["create_primitive_array()"]
        CreateDict["create_dict_array()"]
        CreateTimestamp["create_timestamp_array()"]
    end
    
    subgraph "Arrow Type Handlers"
        ArrowStringHandler["ArrowStringHandler"]
        TypeHandlerRegistry["TypeHandlerRegistry"]
        ConvertType["convert_type()"]
    end
    
    subgraph "Arrow Output"
        RecordBatch["sparrow::record_batch"]
        ArrowTable["Arrow table structure"]
        ValidityBitmaps["Validity bitmaps"]
    end
    
    ArrowRequest --> AllocChunked
    AllocChunked --> ArrowDescriptor
    ArrowDescriptor --> ArrowArrays
    
    ArrowArrays --> CreatePrimitive
    ArrowArrays --> CreateDict
    ArrowArrays --> CreateTimestamp
    
    ArrowStringHandler --> TypeHandlerRegistry
    TypeHandlerRegistry --> ConvertType
    ConvertType --> CreateDict
    
    CreatePrimitive --> RecordBatch
    CreateDict --> RecordBatch
    CreateTimestamp --> RecordBatch
    RecordBatch --> ArrowTable
    ArrowTable --> ValidityBitmaps
```

### Arrow vs Pandas Data Flow Differences

| Aspect | Pandas Flow | Arrow Flow |
|--------|-------------|------------|
| Frame Allocation | `allocate_contiguous_frame()` | `allocate_chunked_frame()` |
| String Handling | Inflate to Python strings | Dictionary-encoded arrays |
| Missing Values | NaN/None handling | Validity bitmaps |
| Memory Layout | Contiguous arrays | Chunked Arrow buffers |
| Output Format | `pandas.DataFrame` | `sparrow::record_batch` |

Sources:
- [cpp/arcticdb/arrow/arrow_utils.cpp:42-87]()
- [cpp/arcticdb/arrow/array_from_block.hpp:105-150]()
- [cpp/arcticdb/pipeline/read_frame.cpp:124-129]()
- [python/tests/unit/arcticdb/version_store/test_arrow.py:32-86]()

## Complete End-to-End Data Flow

### Write-to-Read Complete Flow

```mermaid
sequenceDiagram
    participant Client as "Python Client"
    participant Lib as "Library"
    participant NVS as "NativeVersionStore"
    participant CompNorm as "CompositeNormalizer"
    participant DFNorm as "DataFrameNormalizer"
    participant LVE as "LocalVersionedEngine"
    participant SegMem as "SegmentInMemory"
    participant Col as "Column"
    participant ChBuf as "ChunkedBuffer"
    participant Store as "Storage"
    
    Note over Client, Store: WRITE PATH
    Client->>Lib: write("symbol", dataframe, metadata)
    Lib->>NVS: write(symbol, item, metadata)
    NVS->>CompNorm: _try_normalize(item, metadata)
    CompNorm->>DFNorm: normalize(dataframe)
    DFNorm-->>CompNorm: NPDDataFrame + NormalizationMetadata
    CompNorm-->>NVS: NormalizedInput
    NVS->>LVE: write_versioned_dataframe_internal()
    LVE->>SegMem: Create segments
    SegMem->>Col: Create columns
    Col->>ChBuf: Allocate storage
    ChBuf-->>Col: Memory blocks
    Col-->>SegMem: Populated columns
    LVE->>Store: write_dataframe_impl()
    Store-->>LVE: Storage confirmation
    LVE-->>NVS: VersionedItem
    NVS-->>Lib: VersionedItem
    Lib-->>Client: VersionedItem
    
    Note over Client, Store: READ PATH  
    Client->>Lib: read("symbol")
    Lib->>NVS: read(symbol)
    NVS->>LVE: read_dataframe_version_internal()
    LVE->>Store: Read segments
    Store-->>LVE: Encoded segment data
    LVE->>SegMem: Decode to SegmentInMemory
    SegMem->>Col: Reconstruct columns
    Col->>ChBuf: Restore data buffers
    LVE-->>NVS: FrameData + descriptor
    NVS->>DFNorm: denormalize(FrameData, metadata)
    DFNorm-->>NVS: pandas.DataFrame
    NVS-->>Lib: VersionedItem with data
    Lib-->>Client: VersionedItem with data
```

Sources:
- [python/arcticdb/version_store/_normalization.py:854-877]()
- [python/arcticdb/version_store/_normalization.py:879-885]()
- [cpp/arcticdb/column_store/memory_segment_impl.cpp:46-81]()
- [cpp/arcticdb/pipeline/read_frame.cpp:87-113]()

## Conclusion

Data in ArcticDB follows well-defined paths through the system during read, write, update, and query operations. Understanding these flows is essential for effectively using and extending the system.

The primary data flows involve:

1. **Write Path**: Data normalization, versioning, and storage
2. **Read Path**: Version resolution, data retrieval, and denormalization
3. **Update/Append Path**: Specialized operations for modifying existing data
4. **Query Path**: Efficient data filtering and processing
5. **Staged Data**: Support for concurrent writes and batch operations

These flows ensure data is processed efficiently, correctly versioned, and properly stored for future retrieval.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/pipeline/frame_slice.hpp](cpp/arcticdb/pipeline/frame_slice.hpp)
- [cpp/arcticdb/stream/aggregator.hpp](cpp/arcticdb/stream/aggregator.hpp)
- [cpp/arcticdb/stream/index.cpp](cpp/arcticdb/stream/index.cpp)
- [cpp/arcticdb/stream/merge.hpp](cpp/arcticdb/stream/merge.hpp)
- [cpp/arcticdb/stream/row_builder.hpp](cpp/arcticdb/stream/row_builder.hpp)
- [cpp/arcticdb/version/local_versioned_engine.cpp](cpp/arcticdb/version/local_versioned_engine.cpp)
- [cpp/arcticdb/version/local_versioned_engine.hpp](cpp/arcticdb/version/local_versioned_engine.hpp)
- [cpp/arcticdb/version/python_bindings.cpp](cpp/arcticdb/version/python_bindings.cpp)
- [cpp/arcticdb/version/test/test_version_store.cpp](cpp/arcticdb/version/test/test_version_store.cpp)
- [cpp/arcticdb/version/version_core.cpp](cpp/arcticdb/version/version_core.cpp)
- [cpp/arcticdb/version/version_core.hpp](cpp/arcticdb/version/version_core.hpp)
- [cpp/arcticdb/version/version_store_api.cpp](cpp/arcticdb/version/version_store_api.cpp)
- [cpp/arcticdb/version/version_store_api.hpp](cpp/arcticdb/version/version_store_api.hpp)
- [cpp/arcticdb/version/versioned_engine.hpp](cpp/arcticdb/version/versioned_engine.hpp)
- [python/arcticdb/version_store/_store.py](python/arcticdb/version_store/_store.py)
- [python/arcticdb/version_store/library.py](python/arcticdb/version_store/library.py)
- [python/tests/integration/arcticdb/test_arctic.py](python/tests/integration/arcticdb/test_arctic.py)
- [python/tests/integration/arcticdb/test_arctic_batch.py](python/tests/integration/arcticdb/test_arctic_batch.py)
- [python/tests/integration/arcticdb/version_store/test_basic_version_store.py](python/tests/integration/arcticdb/version_store/test_basic_version_store.py)
- [python/tests/unit/arcticdb/version_store/test_parallel.py](python/tests/unit/arcticdb/version_store/test_parallel.py)
- [python/tests/unit/arcticdb/version_store/test_sort_merge.py](python/tests/unit/arcticdb/version_store/test_sort_merge.py)

</details>



This page provides an overview of the primary components that make up ArcticDB's core functionality. These components work together to deliver a high-performance DataFrame database with versioning, query processing, and multi-backend storage support.

## System Architecture

### Core Database Engine Architecture

ArcticDB follows a layered architecture with clear separation of concerns. The core engine consists of several key components that handle versioning, query processing, and data normalization.

```mermaid
graph TB
    subgraph "User Interface Layer"
        Library["Library Class<br/>QueryBuilder<br/>Arctic Class"]
        CLI["CLI Tools<br/>arcticdb_update_storage"]
    end
    
    subgraph "Core Database Engine"
        VersionStore["NativeVersionStore<br/>LocalVersionedEngine<br/>PythonVersionStore"]
        QueryEngine["Query Processing<br/>ReadQuery<br/>UpdateQuery<br/>ExpressionContext"]
        Normalizer["Data Normalization<br/>CompositeNormalizer<br/>MsgPackNormalizer"]
    end
    
    subgraph "Storage Abstraction Layer"
        StorageAdapters["Storage Adapters<br/>ArcticLibraryAdapter<br/>LibraryManager"]
        VersionMap["VersionMap<br/>SymbolList<br/>Snapshots"]
        AsyncStore["AsyncStore<br/>Parallel Operations<br/>Task Management"]
    end
    
    subgraph "Physical Storage Backends"
        S3["S3Storage<br/>NFS-backed"]
        LMDB["LMDBStorage<br/>Memory-mapped"]
        Azure["AzureStorage<br/>Blob Storage"]
        Mongo["MongoStorage<br/>Document Store"]
        Memory["InMemoryStorage<br/>Testing & Cache"]
    end
    
    Library --> VersionStore
    CLI --> VersionStore
    VersionStore --> QueryEngine
    VersionStore --> Normalizer
    VersionStore --> StorageAdapters
    
    StorageAdapters --> VersionMap
    StorageAdapters --> AsyncStore
    StorageAdapters --> S3
    StorageAdapters --> LMDB
    StorageAdapters --> Azure
    StorageAdapters --> Mongo
    StorageAdapters --> Memory
    
    QueryEngine --> StorageAdapters
    Normalizer --> StorageAdapters
```

Sources:
- [python/arcticdb/version_store/library.py:751-788]()
- [python/arcticdb/version_store/_store.py:289-330]()
- [cpp/arcticdb/version/local_versioned_engine.hpp:62-74]()
- [cpp/arcticdb/version/version_store_api.hpp:37-44]()

## Core Components

### Library Class

The `Library` class serves as the primary user interface for ArcticDB operations. It provides a comprehensive API for data manipulation, version management, and querying.

**Core Functionality:**
- **Data Operations**: `write()`, `read()`, `append()`, `update()`, `delete()`
- **Version Management**: Version tracking, `as_of` queries, `prune_previous_versions()`
- **Snapshots**: `snapshot()`, `list_snapshots()`, `delete_snapshot()`
- **Batch Operations**: `batch_write()`, `batch_read()`, `batch_append()`
- **Query Processing**: Integration with `QueryBuilder` for lazy operations
- **Metadata Management**: `write_metadata()`, `read_metadata()`

```mermaid
classDiagram
    class Library {
        -arctic_instance_desc: str
        -_nvs: NativeVersionStore
        -_dev_tools: DevTools
        +write(symbol, data, metadata)
        +read(symbol, as_of, date_range)
        +append(symbol, data, upsert)
        +update(symbol, data, upsert)
        +batch_write(payloads)
        +batch_read(requests)
        +snapshot(snap_name)
        +list_symbols()
        +get_description(symbol)
    }
    
    class WritePayload {
        +symbol: str
        +data: Any
        +metadata: Any
    }
    
    class ReadRequest {
        +symbol: str
        +as_of: Optional[AsOf]
        +date_range: Optional[Tuple]
        +columns: Optional[List[str]]
        +query_builder: Optional[QueryBuilder]
    }
    
    class LazyDataFrame {
        -lib: Library
        -read_request: ReadRequest
        +collect() VersionedItem
        +split() List[LazyDataFrame]
    }
    
    Library --> WritePayload
    Library --> ReadRequest
    Library --> LazyDataFrame
```

Sources:
- [python/arcticdb/version_store/library.py:751-788]()
- [python/arcticdb/version_store/library.py:176-252]()
- [python/arcticdb/version_store/library.py:370-445]()

### NativeVersionStore

The `NativeVersionStore` acts as the bridge between Python and C++ layers, handling data normalization and coordinating with the underlying versioned engine.

**Core Responsibilities:**
- **Data Normalization**: Converting between Python objects (DataFrame, Series, ndarray) and internal storage format
- **Version Coordination**: Managing version IDs, metadata, and storage operations  
- **Storage Configuration**: Managing write options, library configuration, and storage backends
- **Error Handling**: Converting C++ exceptions to Python exceptions

```mermaid
classDiagram
    class NativeVersionStore {
        -_library: Library
        -_cfg: LibraryConfig
        -version_store: PythonVersionStore
        -_normalizer: CompositeNormalizer
        -_custom_normalizer: CustomNormalizer
        +write(symbol, data, metadata)
        +read(symbol, version_query)
        +append(symbol, data)
        +update(symbol, query, data)
        +_try_normalize(symbol, data)
        +_write_options() WriteOptions
    }
    
    class CompositeNormalizer {
        +normalize(data) Tuple[item, norm_meta]
        +denormalize(item, norm_meta) data
    }
    
    class PythonVersionStore {
        +write_versioned_dataframe()
        +read_dataframe_version()
        +append_internal()
        +update_internal()
    }
    
    NativeVersionStore --> CompositeNormalizer
    NativeVersionStore --> PythonVersionStore
```

Sources:
- [python/arcticdb/version_store/_store.py:289-330]()
- [python/arcticdb/version_store/_store.py:420-466]()
- [python/arcticdb/version_store/_store.py:544-615]()

### Version Store Engine

The version store engine is implemented across several C++ classes that handle the core database operations.

#### PythonVersionStore

The `PythonVersionStore` provides the C++ API for Python bindings and handles the conversion between Python objects and C++ data structures.

**Key Methods:**
- `write_dataframe_specific_version()`: Write data to a specific version
- `batch_write()`, `batch_append()`: Batch operations for performance
- `read_dataframe_version()`: Read data with version resolution
- `write_parallel()`: Staged/parallel writing for concurrent operations
- `compact_incomplete()`: Merge staged data segments

Sources:
- [cpp/arcticdb/version/version_store_api.hpp:37-62]()
- [cpp/arcticdb/version/version_store_api.cpp:44-70]()
- [cpp/arcticdb/version/version_store_api.cpp:86-97]()

#### LocalVersionedEngine

The `LocalVersionedEngine` implements the core versioning logic and coordinates between storage, version management, and data processing.

**Core Operations:**
- **Data Writing**: `write_versioned_dataframe_internal()`, `append_internal()`, `update_internal()`
- **Data Reading**: `read_dataframe_version_internal()`, `get_version_to_read()`
- **Version Resolution**: `get_specific_version()`, `get_version_at_time()`, `get_version_from_snapshot()`
- **Stream Management**: `list_streams_internal()`, `compact_symbol_list_internal()`

```mermaid
classDiagram
    class LocalVersionedEngine {
        -store_: shared_ptr[AsyncStore]
        -version_map_: shared_ptr[VersionMap]
        -symbol_list_: shared_ptr[SymbolList]
        +write_versioned_dataframe_internal()
        +read_dataframe_version_internal()
        +append_internal()
        +update_internal()
        +get_version_to_read()
        +list_streams_internal()
    }
    
    class VersionedEngine {
        <<interface>>
        +update_internal()
        +append_internal()
        +delete_range_internal()
        +write_parallel_frame()
    }
    
    class PythonVersionStore {
        +write_versioned_dataframe()
        +batch_write()
        +read_dataframe_version()
        +write_parallel()
    }
    
    VersionedEngine <|-- LocalVersionedEngine
    LocalVersionedEngine <|-- PythonVersionStore
```

Sources:
- [cpp/arcticdb/version/local_versioned_engine.hpp:62-180]()
- [cpp/arcticdb/version/local_versioned_engine.cpp:46-64]()
- [cpp/arcticdb/version/local_versioned_engine.cpp:426-435]()

### Version Map

The `VersionMap` manages version metadata and provides the foundation for ArcticDB's versioning system. It implements a four-layer storage model for efficient version tracking and retrieval.

**Key Responsibilities:**
- **Version Tracking**: Maintain version chains for each symbol
- **Reference Management**: Handle version references and tombstoning
- **Snapshot Support**: Link snapshots to specific version states
- **Batch Operations**: Support batch version operations for performance

```mermaid
graph TB
    subgraph "Version Map Structure"
        RefKey["RefKey<br/>(VERSION_REF)"] --> VersionKey["VersionKey<br/>(VERSION)"]
        VersionKey --> IndexKey["IndexKey<br/>(TABLE_INDEX)"]
        IndexKey --> DataKey1["DataKey<br/>(TABLE_DATA)"]
        IndexKey --> DataKey2["DataKey<br/>(TABLE_DATA)"]
        
        VersionKey --> PrevVersion["Previous VersionKey<br/>(VERSION)"]
        PrevVersion --> PrevIndex["Previous IndexKey<br/>(TABLE_INDEX)"]
        
        SnapshotKey["SnapshotKey<br/>(SNAPSHOT)"] -.-> VersionKey
        SnapshotKey -.-> PrevVersion
    end
```

Sources:
- [cpp/arcticdb/version/local_versioned_engine.cpp:277-285]()
- [cpp/arcticdb/version/local_versioned_engine.cpp:354-373]()
- [cpp/arcticdb/version/local_versioned_engine.cpp:376-393]()

### Column Store

The column store components handle the physical data layout and storage format for efficient analytics operations.

**Key Components:**
- **SegmentInMemory**: In-memory representation of columnar data segments
- **ChunkedBuffer**: Manages column data with support for sparse representations
- **InputTensorFrame**: Normalized data structure for writing operations
- **ColumnStats**: Statistical metadata for query optimization

```mermaid
classDiagram
    class SegmentInMemory {
        +row_count() size_t
        +column(pos) Column
        +add_column(field, data)
        +set_scalar(row, col, value)
    }
    
    class ChunkedBuffer {
        +append(data)
        +get_slice(start, end)
        +sparsify()
    }
    
    class InputTensorFrame {
        +desc: StreamDescriptor
        +index: Index
        +num_rows: size_t
        +set_bucketize_dynamic()
    }
    
    SegmentInMemory --> ChunkedBuffer
    InputTensorFrame --> SegmentInMemory
```

Sources:
- [cpp/arcticdb/version/version_core.cpp:82-122]()
- [cpp/arcticdb/stream/aggregator.hpp:26-54]()
- [cpp/arcticdb/stream/row_builder.hpp:36-50]()

## Query Builder

The `QueryBuilder` component provides a fluent API for constructing complex queries with lazy evaluation, enabling efficient data processing and filtering.

**Core Features:**
- **Filtering**: Column-based filtering with comparison and set operations
- **Projection**: Column selection and computed columns
- **Aggregation**: Group-by operations with multiple aggregation functions
- **Lazy Evaluation**: Query operations are deferred until `collect()` is called

```mermaid
classDiagram
    class QueryBuilder {
        -clauses: List[Clause]
        -_python_clauses: List
        -_optimisation: str
        +__getitem__(col) ExpressionNode
        +apply(col, expr) QueryBuilder  
        +groupby(cols) GroupByClause
        +agg(aggregations) QueryBuilder
        +collect()
    }
    
    class LazyDataFrame {
        -lib: Library
        -read_request: ReadRequest
        +collect() VersionedItem
        +_to_read_request() ReadRequest
    }
    
    class ExpressionNode {
        +__add__(other) ExpressionNode
        +__lt__(other) ExpressionNode
        +isin(values) ExpressionNode
    }
    
    QueryBuilder <|-- LazyDataFrame
    QueryBuilder --> ExpressionNode
    
    class FilterClause {
        +expression: ExpressionNode
    }
    
    class ProjectClause {
        +name: str
        +expression: ExpressionNode
    }
    
    class GroupByClause {
        +columns: List[str]
        +aggregations: Dict
    }
    
    QueryBuilder --> FilterClause
    QueryBuilder --> ProjectClause  
    QueryBuilder --> GroupByClause
```

Sources:
- [python/arcticdb/version_store/library.py:370-405]()
- [python/arcticdb/version_store/processing.py:25-50]() 
- [cpp/arcticdb/version/python_bindings.cpp:691-712]()

## Storage System Components

ArcticDB's storage system provides a pluggable backend architecture supporting multiple storage types through a common interface.

### AsyncStore

The `AsyncStore` provides high-performance asynchronous I/O operations with built-in compression and parallel processing capabilities.

**Key Features:**
- **Async Operations**: Non-blocking read/write operations using folly::Future
- **Compression**: Configurable compression (LZ4, Zstd) for space efficiency
- **Batching**: Batch operations for improved throughput
- **Task Scheduling**: Integration with task scheduler for parallelism

```mermaid
graph TB
    subgraph "AsyncStore Operations"
        AsyncStore["AsyncStore"] --> ReadOp["Async Read"]
        AsyncStore --> WriteOp["Async Write"]
        AsyncStore --> DeleteOp["Async Delete"]
        
        ReadOp --> Decompress["Decompress"]
        WriteOp --> Compress["Compress"]
        
        Compress --> StorageWrite["Storage Write"]
        Decompress --> StorageRead["Storage Read"]
        
        StorageWrite --> S3["S3Storage"]
        StorageWrite --> LMDB["LMDBStorage"]
        StorageWrite --> Azure["AzureStorage"]
        
        StorageRead --> S3
        StorageRead --> LMDB  
        StorageRead --> Azure
    end
```

Sources:
- [cpp/arcticdb/version/local_versioned_engine.cpp:32-43]()
- [cpp/arcticdb/async/async_store.hpp]()

## Data Processing Pipeline

### Write Data Flow

The data write operation demonstrates how components collaborate to store versioned data efficiently.

**Write Operation Sequence:**
1. **Normalization**: Convert Python objects to internal tensor format
2. **Version Assignment**: Allocate new version ID and create partial key
3. **Segmentation**: Split data into segments based on write options
4. **Compression**: Apply compression algorithm (LZ4/Zstd)
5. **Storage**: Write compressed segments to backend storage
6. **Indexing**: Create index entries pointing to data segments
7. **Version Mapping**: Update version chain in VersionMap

```mermaid
sequenceDiagram
    participant L as "Library"
    participant NVS as "NativeVersionStore"
    participant LVE as "LocalVersionedEngine"  
    participant WC as "write_dataframe_impl"
    participant AS as "AsyncStore"
    participant VM as "VersionMap"
    participant S as "Storage Backend"
    
    L->>NVS: "write(symbol, data, metadata)"
    NVS->>NVS: "_try_normalize(data)"
    NVS->>LVE: "write_versioned_dataframe_internal()"
    LVE->>WC: "write_dataframe_impl(version_id, frame)"
    WC->>WC: "get_slicing_policy()"
    WC->>AS: "write_frame(partial_key, frame, slicing)"
    AS->>S: "write_sync(compressed_data)"
    S-->>AS: "AtomKey"
    AS-->>WC: "AtomKey"
    WC->>VM: "write_version(index_key)"
    VM->>S: "write_sync(version_key)"
    S-->>VM: "success"
    VM-->>WC: "success"  
    WC-->>LVE: "VersionedItem"
    LVE-->>NVS: "VersionedItem"
    NVS-->>L: "VersionedItem"
```

Sources:
- [python/arcticdb/version_store/library.py:851-961]()
- [python/arcticdb/version_store/_store.py:544-683]()
- [cpp/arcticdb/version/version_core.cpp:82-122]()

### Read Data Flow

The read operation shows how version resolution and data retrieval work together.

**Read Operation Sequence:**
1. **Version Resolution**: Determine which version to read based on query
2. **Index Lookup**: Locate data segments using index keys
3. **Parallel Retrieval**: Read data segments concurrently
4. **Decompression**: Decompress segment data
5. **Assembly**: Combine segments into complete dataset
6. **Denormalization**: Convert internal format back to Python objects

```mermaid
sequenceDiagram
    participant L as "Library"
    participant NVS as "NativeVersionStore"
    participant LVE as "LocalVersionedEngine"
    participant VM as "VersionMap"
    participant AS as "AsyncStore"
    participant S as "Storage Backend"
    
    L->>NVS: "read(symbol, as_of, query)"
    NVS->>LVE: "read_dataframe_version_internal()"
    LVE->>LVE: "get_version_to_read(version_query)"
    LVE->>VM: "resolve_version(stream_id, query)"
    VM-->>LVE: "VersionedItem(index_key)"
    LVE->>AS: "read_frame_for_version(index_key)"
    AS->>S: "read_sync(data_keys[])"
    S-->>AS: "compressed_segments[]"
    AS->>AS: "decompress_parallel(segments)"
    AS-->>LVE: "FrameAndDescriptor"
    LVE->>NVS: "denormalize_data(frame)"
    NVS-->>L: "VersionedItem(data, metadata)"
```

Sources:
- [cpp/arcticdb/version/local_versioned_engine.cpp:426-435]()
- [cpp/arcticdb/version/local_versioned_engine.cpp:376-393]()
- [python/arcticdb/version_store/_store.py:720-829]()

### Staged Data Processing

ArcticDB supports staged/parallel writes for high-throughput scenarios where multiple processes write data concurrently.

**Staged Write Flow:**
1. **Stage**: Write data segments with `staged=True` or `write_parallel()`
2. **Accumulation**: Staged segments are stored as `APPEND_DATA` keys
3. **Finalization**: `finalize_staged_data()` merges segments into final version
4. **Sort Merge**: Optional sorting during finalization for time-series data

```mermaid
graph TB
    subgraph "Staged Write Process"
        Stage1["write(sym, df1, staged=True)"] --> AppendData1["APPEND_DATA Key 1"]
        Stage2["write(sym, df2, staged=True)"] --> AppendData2["APPEND_DATA Key 2"]  
        Stage3["write(sym, df3, staged=True)"] --> AppendData3["APPEND_DATA Key 3"]
        
        AppendData1 --> Finalize["finalize_staged_data(sym)"]
        AppendData2 --> Finalize
        AppendData3 --> Finalize
        
        Finalize --> SortMerge["sort_and_merge_segments()"]
        SortMerge --> IndexKey["TABLE_INDEX Key"]
        SortMerge --> DataKeys["TABLE_DATA Keys"]
        
        IndexKey --> VersionKey["VERSION Key"]
        VersionKey --> RefKey["VERSION_REF Key"]
    end
```

Sources:
- [python/arcticdb/version_store/library.py:814-849]()
- [cpp/arcticdb/version/local_versioned_engine.cpp:156-171]()
- [python/tests/unit/arcticdb/version_store/test_parallel.py:58-71]()

## Component Interactions

### Library Creation and Initialization

When a user creates a library through the `Arctic` class:

1. `Arctic.create_library()` is called with a library name and options
2. The appropriate `ArcticLibraryAdapter` creates the library configuration
3. The library configuration is stored in the config library
4. A `Library` instance is created and returned to the user

### Symbol Write Operation

When a user writes data to a symbol:

1. `Library.write()` is called with a symbol name, data, and optional metadata
2. The data is normalized by `NativeVersionStore`
3. `LocalVersionedEngine` handles the versioning and storage
4. The data is written to the appropriate storage backend
5. Version information is updated in the `VersionMap`
6. A `VersionedItem` is returned to the user

### Symbol Read Operation

When a user reads data from a symbol:

1. `Library.read()` is called with a symbol name and optional version information
2. `NativeVersionStore` delegates to `LocalVersionedEngine`
3. The appropriate version is resolved
4. Data is read from storage and denormalized
5. A `VersionedItem` with the data and metadata is returned to the user

### Snapshot Creation

When a user creates a snapshot:

1. `Library.snapshot()` is called with a snapshot name and optional metadata
2. For each symbol in the library, the latest version is retrieved
3. A snapshot record is created linking the snapshot name to these versions
4. The snapshot record is stored in the storage backend

This component architecture allows ArcticDB to provide a high-performance, versioned DataFrame storage system with support for multiple storage backends and a user-friendly Python API.

Sources:
- [python/arcticdb/arctic.py:168-200]()
- [python/arcticdb/version_store/library.py:662-771]()
- [python/arcticdb/version_store/_store.py:511-584]()
- [cpp/arcticdb/version/local_versioned_engine.cpp:424-483]()

---

# Page: Library Class

# Library Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/version/local_versioned_engine.cpp](cpp/arcticdb/version/local_versioned_engine.cpp)
- [cpp/arcticdb/version/local_versioned_engine.hpp](cpp/arcticdb/version/local_versioned_engine.hpp)
- [cpp/arcticdb/version/python_bindings.cpp](cpp/arcticdb/version/python_bindings.cpp)
- [cpp/arcticdb/version/test/test_version_store.cpp](cpp/arcticdb/version/test/test_version_store.cpp)
- [cpp/arcticdb/version/version_store_api.cpp](cpp/arcticdb/version/version_store_api.cpp)
- [cpp/arcticdb/version/version_store_api.hpp](cpp/arcticdb/version/version_store_api.hpp)
- [cpp/arcticdb/version/versioned_engine.hpp](cpp/arcticdb/version/versioned_engine.hpp)
- [python/arcticdb/version_store/_store.py](python/arcticdb/version_store/_store.py)
- [python/arcticdb/version_store/library.py](python/arcticdb/version_store/library.py)
- [python/tests/integration/arcticdb/test_arctic.py](python/tests/integration/arcticdb/test_arctic.py)
- [python/tests/integration/arcticdb/test_arctic_batch.py](python/tests/integration/arcticdb/test_arctic_batch.py)
- [python/tests/integration/arcticdb/version_store/test_basic_version_store.py](python/tests/integration/arcticdb/version_store/test_basic_version_store.py)

</details>



The `Library` class serves as the primary Python API entry point for ArcticDB, providing a high-level interface for all data operations including reading, writing, versioning, and batch processing. This document covers the complete API surface, operational patterns, and integration with the underlying version store engine.

For information about the underlying C++ version store engine, see [Version Store Engine](#3.2). For details about storage backend implementations, see [Storage Backends](#4.1).

## Architecture Overview

The `Library` class acts as a facade that translates Python API calls into operations on the underlying `NativeVersionStore`, which bridges to the C++ version store engine.

```mermaid
graph TD
    subgraph "Python API Layer"
        Library["Library"]
        LazyDataFrame["LazyDataFrame"]
        LazyDataFrameCollection["LazyDataFrameCollection"]
        WritePayload["WritePayload"]
        ReadRequest["ReadRequest"]
    end
    
    subgraph "Bridge Layer"
        NativeVersionStore["NativeVersionStore"]
        PythonVersionStore["PythonVersionStore (C++)"]
    end
    
    subgraph "Core Engine"
        LocalVersionedEngine["LocalVersionedEngine"]
        VersionMap["VersionMap"]
        AsyncStore["AsyncStore"]
    end
    
    subgraph "Storage Layer"
        S3Storage["S3Storage"]
        LMDBStorage["LMDBStorage"]
        AzureStorage["AzureStorage"]
    end
    
    Library --> NativeVersionStore
    LazyDataFrame --> Library
    LazyDataFrameCollection --> Library
    WritePayload --> Library
    ReadRequest --> Library
    
    NativeVersionStore --> PythonVersionStore
    PythonVersionStore --> LocalVersionedEngine
    LocalVersionedEngine --> VersionMap
    LocalVersionedEngine --> AsyncStore
    
    AsyncStore --> S3Storage
    AsyncStore --> LMDBStorage
    AsyncStore --> AzureStorage
```

Sources: [python/arcticdb/version_store/library.py:751-788](), [python/arcticdb/version_store/_store.py:289-330](), [cpp/arcticdb/version/local_versioned_engine.hpp:62-75]()

## Core Library Class Structure

The `Library` class maintains a reference to the underlying version store and provides a comprehensive API for data operations.

```mermaid
graph LR
    subgraph "Library Class Components"
        Library["Library"]
        arctic_instance_desc["arctic_instance_desc: str"]
        _nvs["_nvs: NativeVersionStore"]
        _dev_tools["_dev_tools: DevTools"]
    end
    
    subgraph "Key Methods"
        write["write()"]
        read["read()"]
        append["append()"]
        update["update()"]
        delete["delete()"]
        snapshot["snapshot()"]
        list_symbols["list_symbols()"]
    end
    
    subgraph "Batch Methods"
        batch_write["batch_write()"]
        batch_read["batch_read()"]
        batch_append["batch_append()"]
        batch_update["batch_update()"]
    end
    
    Library --> arctic_instance_desc
    Library --> _nvs
    Library --> _dev_tools
    Library --> write
    Library --> read
    Library --> append
    Library --> update
    Library --> delete
    Library --> snapshot
    Library --> list_symbols
    Library --> batch_write
    Library --> batch_read
    Library --> batch_append
    Library --> batch_update
```

Sources: [python/arcticdb/version_store/library.py:767-788](), [python/arcticdb/version_store/library.py:851-961]()

## Primary Data Operations

### Write Operations

The library supports multiple write patterns with comprehensive parameter control:

```mermaid
graph TD
    subgraph "Write Operation Flow"
        write_call["write(symbol, data, metadata, ...)"]
        write_pickle_call["write_pickle(symbol, data, ...)"]
        
        validation["Data Type Validation"]
        normalization["Data Normalization"]
        versioning["Version Management"]
        storage_write["Storage Write"]
        
        write_call --> validation
        write_pickle_call --> validation
        validation --> normalization
        normalization --> versioning
        versioning --> storage_write
    end
    
    subgraph "Write Parameters"
        prune_previous["prune_previous_versions: bool"]
        staged["staged: bool"]
        validate_index["validate_index: bool"]
        metadata_param["metadata: Any"]
    end
    
    write_call --> prune_previous
    write_call --> staged
    write_call --> validate_index
    write_call --> metadata_param
```

The `write` method performs strict type checking and only accepts `NormalizableType` data (pandas DataFrame, Series, or numpy arrays). For arbitrary Python objects, `write_pickle` provides serialization via msgpack or pickle.

Sources: [python/arcticdb/version_store/library.py:851-961](), [python/arcticdb/version_store/library.py:963-991]()

### Read Operations

Read operations support both immediate execution and lazy evaluation patterns:

```mermaid
graph TD
    subgraph "Read Operation Types"
        read_immediate["read(symbol, lazy=False)"]
        read_lazy["read(symbol, lazy=True)"]
        head_tail["head() / tail()"]
        
        VersionedItem["VersionedItem"]
        LazyDataFrame_return["LazyDataFrame"]
    end
    
    subgraph "Read Parameters"
        as_of["as_of: AsOf"]
        date_range["date_range: Tuple[Timestamp, Timestamp]"]
        row_range["row_range: Tuple[int, int]"]
        columns["columns: List[str]"]
        query_builder["query_builder: QueryBuilder"]
    end
    
    read_immediate --> VersionedItem
    read_lazy --> LazyDataFrame_return
    head_tail --> VersionedItem
    
    read_immediate --> as_of
    read_immediate --> date_range
    read_immediate --> row_range
    read_immediate --> columns
    read_immediate --> query_builder
```

Sources: [python/arcticdb/version_store/library.py:1108-1180](), [python/arcticdb/version_store/library.py:1356-1428]()

## Batch Operations

The library provides comprehensive batch processing capabilities through specialized payload classes:

```mermaid
graph TD
    subgraph "Batch Write System"
        WritePayload["WritePayload(symbol, data, metadata)"]
        WriteMetadataPayload["WriteMetadataPayload(symbol, metadata)"]
        batch_write["batch_write(payloads)"]
        batch_write_metadata["batch_write_metadata(payloads)"]
    end
    
    subgraph "Batch Read System"
        ReadRequest["ReadRequest(symbol, as_of, date_range, ...)"]
        ReadInfoRequest["ReadInfoRequest(symbol, as_of)"]
        batch_read["batch_read(requests)"]
        batch_read_metadata["batch_read_metadata(requests)"]
    end
    
    subgraph "Batch Results"
        VersionedItemList["List[Union[VersionedItem, DataError]]"]
        LazyDataFrameCollection_batch["LazyDataFrameCollection"]
    end
    
    WritePayload --> batch_write
    WriteMetadataPayload --> batch_write_metadata
    ReadRequest --> batch_read
    ReadInfoRequest --> batch_read_metadata
    
    batch_write --> VersionedItemList
    batch_read --> VersionedItemList
    batch_read --> LazyDataFrameCollection_batch
```

Sources: [python/arcticdb/version_store/library.py:176-252](), [python/arcticdb/version_store/library.py:254-320](), [python/arcticdb/version_store/library.py:2090-2180]()

## Lazy Execution Framework

The library implements a sophisticated lazy execution system that defers actual data operations until explicitly requested:

```mermaid
graph TD
    subgraph "Lazy Execution Classes"
        LazyDataFrame["LazyDataFrame"]
        LazyDataFrameCollection["LazyDataFrameCollection"]
        LazyDataFrameAfterJoin["LazyDataFrameAfterJoin"]
        QueryBuilder_base["QueryBuilder (base class)"]
    end
    
    subgraph "Lazy Operations"
        filter_op["filter operations"]
        project_op["projection operations"]
        aggregate_op["aggregation operations"]
        join_op["join operations"]
        collect_op["collect()"]
    end
    
    subgraph "Execution Triggers"
        collect_single["LazyDataFrame.collect()"]
        collect_batch["LazyDataFrameCollection.collect()"]
        collect_join["LazyDataFrameAfterJoin.collect()"]
    end
    
    LazyDataFrame --> QueryBuilder_base
    LazyDataFrameCollection --> QueryBuilder_base
    LazyDataFrameAfterJoin --> QueryBuilder_base
    
    LazyDataFrame --> filter_op
    LazyDataFrame --> project_op
    LazyDataFrame --> aggregate_op
    LazyDataFrameCollection --> join_op
    
    collect_single --> collect_op
    collect_batch --> collect_op
    collect_join --> collect_op
```

Sources: [python/arcticdb/version_store/library.py:370-445](), [python/arcticdb/version_store/library.py:447-544](), [python/arcticdb/version_store/library.py:547-601]()

## Versioning and Snapshot Management

The library provides comprehensive version control with snapshot support:

```mermaid
graph TD
    subgraph "Version Operations"
        list_versions["list_versions()"]
        get_description["get_description()"]
        delete_version["delete_version()"]
        prune_previous["prune_previous_versions()"]
    end
    
    subgraph "Snapshot Operations"
        snapshot_create["snapshot(name)"]
        list_snapshots["list_snapshots()"]
        delete_snapshot["delete_snapshot()"]
        add_to_snapshot["add_to_snapshot()"]
        remove_from_snapshot["remove_from_snapshot()"]
    end
    
    subgraph "Version Information"
        VersionInfo["VersionInfo(date, deleted, snapshots)"]
        SymbolDescription["SymbolDescription(columns, index, ...)"]
        SymbolVersion["SymbolVersion(symbol, version)"]
    end
    
    list_versions --> VersionInfo
    get_description --> SymbolDescription
    snapshot_create --> SymbolVersion
    list_snapshots --> SymbolVersion
```

Sources: [python/arcticdb/version_store/library.py:86-111](), [python/arcticdb/version_store/library.py:120-173](), [python/arcticdb/version_store/library.py:1680-1720]()

## Staging Operations for Concurrent Writes

The library supports staged writes for concurrent processing scenarios:

```mermaid
graph TD
    subgraph "Staging Workflow"
        stage["stage(symbol, data)"]
        write_staged["write(symbol, data, staged=True)"]
        finalize["finalize_staged_data(symbol, mode)"]
        sort_and_finalize["sort_and_finalize_staged_data()"]
    end
    
    subgraph "Finalize Modes"
        WRITE["StagedDataFinalizeMethod.WRITE"]
        APPEND["StagedDataFinalizeMethod.APPEND"]
    end
    
    subgraph "Staging States"
        incomplete_segments["Incomplete Segments"]
        list_incomplete["list_symbols_with_incomplete_data()"]
        remove_incomplete["remove_incomplete()"]
    end
    
    stage --> incomplete_segments
    write_staged --> incomplete_segments
    finalize --> WRITE
    finalize --> APPEND
    incomplete_segments --> list_incomplete
    incomplete_segments --> remove_incomplete
```

Sources: [python/arcticdb/version_store/library.py:814-849](), [python/arcticdb/version_store/library.py:715-718](), [python/arcticdb/version_store/library.py:1842-1920]()

## Error Handling and Data Validation

The library implements comprehensive error handling with specific exception types:

```mermaid
graph TD
    subgraph "Exception Hierarchy"
        ArcticInvalidApiUsageException["ArcticInvalidApiUsageException"]
        ArcticDuplicateSymbolsInBatchException["ArcticDuplicateSymbolsInBatchException"]
        ArcticUnsupportedDataTypeException["ArcticUnsupportedDataTypeException"]
        DataError["DataError"]
    end
    
    subgraph "Validation Contexts"
        symbol_validation["Symbol Name Validation"]
        data_type_validation["Data Type Validation"]
        batch_duplicate_check["Batch Duplicate Check"]
        index_validation["Index Validation"]
    end
    
    symbol_validation --> ArcticInvalidApiUsageException
    data_type_validation --> ArcticUnsupportedDataTypeException
    batch_duplicate_check --> ArcticDuplicateSymbolsInBatchException
    index_validation --> DataError
```

Sources: [python/arcticdb/version_store/library.py:56-66](), [python/arcticdb/version_store/library.py:945-949](), [cpp/arcticdb/entity/data_error.hpp]()

## Library Configuration and Options

The library exposes configuration through structured options classes:

```mermaid
graph TD
    subgraph "Configuration Access"
        options["options() -> LibraryOptions"]
        enterprise_options["enterprise_options() -> EnterpriseLibraryOptions"]
    end
    
    subgraph "LibraryOptions Properties"
        dynamic_schema["dynamic_schema: bool"]
        dedup["dedup: bool"]
        rows_per_segment["rows_per_segment: int"]
        columns_per_segment["columns_per_segment: int"]
        encoding_version["encoding_version: EncodingVersion"]
    end
    
    subgraph "EnterpriseLibraryOptions Properties"
        replication["replication: bool"]
        background_deletion["background_deletion: bool"]
    end
    
    options --> dynamic_schema
    options --> dedup
    options --> rows_per_segment
    options --> columns_per_segment
    options --> encoding_version
    
    enterprise_options --> replication
    enterprise_options --> background_deletion
```

Sources: [python/arcticdb/version_store/library.py:796-812](), [python/arcticdb/options.py]()

---

# Page: Version Store Engine

# Version Store Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/pipeline/frame_slice.hpp](cpp/arcticdb/pipeline/frame_slice.hpp)
- [cpp/arcticdb/stream/aggregator.hpp](cpp/arcticdb/stream/aggregator.hpp)
- [cpp/arcticdb/stream/index.cpp](cpp/arcticdb/stream/index.cpp)
- [cpp/arcticdb/stream/merge.hpp](cpp/arcticdb/stream/merge.hpp)
- [cpp/arcticdb/stream/row_builder.hpp](cpp/arcticdb/stream/row_builder.hpp)
- [cpp/arcticdb/version/local_versioned_engine.cpp](cpp/arcticdb/version/local_versioned_engine.cpp)
- [cpp/arcticdb/version/local_versioned_engine.hpp](cpp/arcticdb/version/local_versioned_engine.hpp)
- [cpp/arcticdb/version/python_bindings.cpp](cpp/arcticdb/version/python_bindings.cpp)
- [cpp/arcticdb/version/test/test_version_store.cpp](cpp/arcticdb/version/test/test_version_store.cpp)
- [cpp/arcticdb/version/version_core.cpp](cpp/arcticdb/version/version_core.cpp)
- [cpp/arcticdb/version/version_core.hpp](cpp/arcticdb/version/version_core.hpp)
- [cpp/arcticdb/version/version_store_api.cpp](cpp/arcticdb/version/version_store_api.cpp)
- [cpp/arcticdb/version/version_store_api.hpp](cpp/arcticdb/version/version_store_api.hpp)
- [cpp/arcticdb/version/versioned_engine.hpp](cpp/arcticdb/version/versioned_engine.hpp)
- [python/arcticdb/version_store/_store.py](python/arcticdb/version_store/_store.py)
- [python/arcticdb/version_store/library.py](python/arcticdb/version_store/library.py)
- [python/tests/integration/arcticdb/test_arctic.py](python/tests/integration/arcticdb/test_arctic.py)
- [python/tests/integration/arcticdb/test_arctic_batch.py](python/tests/integration/arcticdb/test_arctic_batch.py)
- [python/tests/integration/arcticdb/version_store/test_basic_version_store.py](python/tests/integration/arcticdb/version_store/test_basic_version_store.py)
- [python/tests/unit/arcticdb/version_store/test_parallel.py](python/tests/unit/arcticdb/version_store/test_parallel.py)
- [python/tests/unit/arcticdb/version_store/test_sort_merge.py](python/tests/unit/arcticdb/version_store/test_sort_merge.py)

</details>



## Purpose and Scope

The Version Store Engine is the core C++ component responsible for managing versioned data operations in ArcticDB. It orchestrates reading, writing, updating, and appending data while maintaining version history, managing snapshots, and coordinating with storage backends. This engine provides the foundation for all data manipulation operations in ArcticDB.

For information about the Python API that users interact with, see [Library Class](#3.1). For details about storage abstraction, see [Storage System](#4). For version tracking mechanisms, see [Version Map](#3.3).

## Architecture Overview

The Version Store Engine follows a layered architecture where Python interfaces delegate to C++ implementations that manage the core versioning logic.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Python Layer"
        Library["Library Class<br/>user-facing API"]
        NVS["NativeVersionStore<br/>_store.py"]
    end
    
    subgraph "C++ Engine Layer"
        PVS["PythonVersionStore<br/>Python bindings"]
        LVE["LocalVersionedEngine<br/>Core engine"]
        VE["VersionedEngine<br/>Interface"]
    end
    
    subgraph "Core Operations"
        VC["version_core.cpp<br/>write_dataframe_impl<br/>append_impl<br/>update_impl"]
        VM["VersionMap<br/>Version tracking"]
        Store["AsyncStore<br/>Storage operations"]
    end
    
    Library --> NVS
    NVS --> PVS
    PVS --> LVE
    LVE --> VE
    LVE --> VC
    LVE --> VM
    LVE --> Store
    
    style NVS fill:#f9f
    style PVS fill:#bbf  
    style LVE fill:#bfb
    style VC fill:#ffb
```

Sources: [python/arcticdb/version_store/_store.py:289-400](), [cpp/arcticdb/version/local_versioned_engine.hpp:62-74](), [cpp/arcticdb/version/version_store_api.hpp:37-44](), [cpp/arcticdb/version/version_core.hpp:70-88]()

### Key Engine Components

| Component | File Location | Role |
|-----------|--------------|------|
| `LocalVersionedEngine` | [cpp/arcticdb/version/local_versioned_engine.cpp]() | Core versioning engine implementation |
| `PythonVersionStore` | [cpp/arcticdb/version/version_store_api.cpp]() | Python-specific extensions and bindings |
| `NativeVersionStore` | [python/arcticdb/version_store/_store.py:289]() | Python interface and normalization |
| `VersionCore` | [cpp/arcticdb/version/version_core.cpp]() | Fundamental operation implementations |

Sources: [cpp/arcticdb/version/local_versioned_engine.hpp:1-6](), [cpp/arcticdb/version/version_store_api.hpp:1-6](), [python/arcticdb/version_store/_store.py:1-7]()

## Core Engine Operations

The Version Store Engine implements the fundamental data operations that power ArcticDB's versioning capabilities.

### Primary Operations Flow

```mermaid
graph TB
    subgraph "Write Operations"
        WDF["write_dataframe_impl<br/>version_core.cpp:82"]
        AWD["async_write_dataframe_impl<br/>version_core.cpp:97"]
        WF["write_frame<br/>Pipeline operation"]
    end
    
    subgraph "Append Operations"  
        AI["append_impl<br/>version_core.cpp:174"]
        AAI["async_append_impl<br/>version_core.cpp:148"]
        AF["append_frame<br/>Pipeline operation"]
    end
    
    subgraph "Update Operations"
        UI["update_impl<br/>LocalVersionedEngine"]
        DR["delete_range_impl<br/>version_core.cpp:266"]
        Intersect["async_intersecting_segments<br/>version_core.cpp:218"]
    end
    
    subgraph "Read Operations"
        RVI["read_dataframe_version_internal<br/>local_versioned_engine.cpp:426"]
        GVR["get_version_to_read<br/>local_versioned_engine.cpp:376"]
        RF["read_frame_for_version"]
    end
    
    WDF --> AWD
    AWD --> WF
    
    AI --> AAI  
    AAI --> AF
    
    UI --> DR
    DR --> Intersect
    
    RVI --> GVR
    GVR --> RF
    
    style WDF fill:#ffb
    style AI fill:#bff
    style UI fill:#fbf
    style RVI fill:#bfb
```

Sources: [cpp/arcticdb/version/version_core.cpp:82-95](), [cpp/arcticdb/version/version_core.cpp:148-172](), [cpp/arcticdb/version/version_core.cpp:266-316](), [cpp/arcticdb/version/local_versioned_engine.cpp:426-436]()

### Engine State Management

```mermaid
graph LR
    subgraph "Version Management"
        VM["VersionMap<br/>version_map_"]
        SL["SymbolList<br/>symbol_list_"]
        Store["AsyncStore<br/>store_"]
    end
    
    subgraph "Configuration"
        Cfg["LibraryConfig<br/>cfg_"]
        WOpts["WriteOptions<br/>write_options()"]
        ROpts["ReadOptions<br/>read_options"]
    end
    
    subgraph "Caches & State"
        DDM["DeDupMap<br/>Deduplication"]
        Custom["CustomNormalizer<br/>_custom_normalizer"]
        Arrow["ArrowNormalizer<br/>_arrow_normalizer"]
    end
    
    VM --> Store
    SL --> VM
    Cfg --> WOpts
    Cfg --> ROpts
    DDM --> Store
    Custom --> Store
    Arrow --> Store
    
    style VM fill:#ffb
    style Store fill:#bfb
    style Cfg fill:#fbf
```

Sources: [cpp/arcticdb/version/local_versioned_engine.hpp:29-61](), [python/arcticdb/version_store/_store.py:319-330](), [python/arcticdb/version_store/_store.py:778-782]()

## Data Flow Through the Engine

### Write Operation Data Flow

The engine processes write operations through several stages of transformation and validation.

```mermaid
sequenceDiagram
    participant Lib as "Library"
    participant NVS as "NativeVersionStore" 
    participant PVS as "PythonVersionStore"
    participant LVE as "LocalVersionedEngine"
    participant Core as "version_core"
    participant Store as "AsyncStore"
    
    Lib->>NVS: write(symbol, data, metadata)
    NVS->>NVS: _try_normalize(data)
    NVS->>PVS: write_versioned_dataframe(item, norm_meta)
    PVS->>PVS: convert::py_ndf_to_frame()
    PVS->>LVE: write_versioned_dataframe_internal()
    LVE->>Core: write_dataframe_impl()
    Core->>Core: async_write_dataframe_impl()
    Core->>Store: write_frame()
    Store-->>Core: AtomKey
    Core-->>LVE: VersionedItem
    LVE->>LVE: version_map()->write_version()
    LVE-->>PVS: VersionedItem
    PVS-->>NVS: VersionedItem
    NVS-->>Lib: VersionedItem
```

Sources: [python/arcticdb/version_store/_store.py:544-684](), [cpp/arcticdb/version/version_store_api.cpp:44-70](), [cpp/arcticdb/version/local_versioned_engine.cpp:181-187](), [cpp/arcticdb/version/version_core.cpp:82-122]()

### Read Operation Data Flow

```mermaid
sequenceDiagram
    participant Lib as "Library"
    participant NVS as "NativeVersionStore"
    participant PVS as "PythonVersionStore" 
    participant LVE as "LocalVersionedEngine"
    participant VM as "VersionMap"
    participant Store as "AsyncStore"
    
    Lib->>NVS: read(symbol, version_query)
    NVS->>PVS: read_dataframe_version()
    PVS->>LVE: read_dataframe_version_internal()
    LVE->>LVE: get_version_to_read()
    LVE->>VM: get_latest_version() / get_specific_version()
    VM-->>LVE: Optional<VersionedItem>
    LVE->>Store: read_frame_for_version()
    Store-->>LVE: ReadVersionOutput
    LVE-->>PVS: ReadVersionOutput  
    PVS-->>NVS: ReadResult
    NVS->>NVS: denormalize_dataframe()
    NVS-->>Lib: VersionedItem
```

Sources: [cpp/arcticdb/version/local_versioned_engine.cpp:426-436](), [cpp/arcticdb/version/local_versioned_engine.cpp:376-394](), [cpp/arcticdb/version/local_versioned_engine.cpp:277-285]()

## Engine Integration Points

### Storage Backend Integration

The Version Store Engine abstracts storage operations through the `AsyncStore` interface, enabling support for multiple storage backends.

```mermaid
graph TB
    subgraph "Engine Layer"
        LVE["LocalVersionedEngine<br/>Core operations"]
        Store["AsyncStore<br/>store_"]
        VM["VersionMap<br/>version_map_"]
    end
    
    subgraph "Storage Operations"
        Read["read()<br/>Key-based reads"]
        Write["write()<br/>Segment writes"] 
        Batch["batch_write()<br/>Multi-key writes"]
        Delete["remove()<br/>Key deletion"]
    end
    
    subgraph "Storage Backends"
        S3["S3Storage"]
        LMDB["LMDBStorage"]
        Azure["AzureStorage"]
        Mongo["MongoStorage"]
    end
    
    LVE --> Store
    LVE --> VM
    Store --> Read
    Store --> Write  
    Store --> Batch
    Store --> Delete
    
    Read --> S3
    Read --> LMDB
    Read --> Azure
    Read --> Mongo
    
    Write --> S3
    Write --> LMDB
    Write --> Azure  
    Write --> Mongo
    
    style LVE fill:#bfb
    style Store fill:#bbf
    style VM fill:#ffb
```

Sources: [cpp/arcticdb/version/local_versioned_engine.cpp:33-36](), [cpp/arcticdb/async/async_store.hpp](), [cpp/arcticdb/version/local_versioned_engine.cpp:46-64]()

### Normalization and Type Handling

The engine coordinates with normalization components to handle data type conversion and validation.

```mermaid
graph LR
    subgraph "Python Data Input"
        PDF["pd.DataFrame"]
        PS["pd.Series"] 
        NPA["np.ndarray"]
        Meta["User Metadata"]
    end
    
    subgraph "Normalization Layer"
        CN["CompositeNormalizer<br/>_normalizer"]
        Custom["CustomNormalizer<br/>_custom_normalizer"] 
        Arrow["ArrowNormalizer<br/>_arrow_normalizer"]
    end
    
    subgraph "Engine Processing"
        ITF["InputTensorFrame<br/>Normalized data"]
        Core["version_core<br/>Operations"]
        Seg["SegmentInMemory<br/>Storage format"]
    end
    
    PDF --> CN
    PS --> CN
    NPA --> CN
    Meta --> CN
    
    CN --> Custom
    CN --> Arrow
    Custom --> ITF
    Arrow --> ITF
    CN --> ITF
    
    ITF --> Core
    Core --> Seg
    
    style CN fill:#ffb
    style ITF fill:#bfb
    style Core fill:#fbf
```

Sources: [python/arcticdb/version_store/_store.py:421-466](), [python/arcticdb/version_store/_store.py:305-328](), [cpp/arcticdb/pipeline/input_tensor_frame.hpp]()

## Staged Data and Parallel Operations

The engine supports staged data operations for concurrent writes and append operations.

### Staged Data Architecture

```mermaid
graph TB
    subgraph "Staging Operations"
        Stage["stage()<br/>Write staged data"]
        WriteP["write(staged=True)<br/>Parallel writes"]  
        AppendI["append_incomplete()<br/>Staged appends"]
    end
    
    subgraph "Incomplete Data Management"
        AS["append_incomplete_segment<br/>local_versioned_engine.cpp:96"]
        AIF["append_incomplete_frame<br/>local_versioned_engine.cpp:105"]
        RI["remove_incomplete<br/>local_versioned_engine.cpp:110"]
    end
    
    subgraph "Finalization"
        Compact["compact_incomplete<br/>Merge staged data"]
        Sort["sort_merge<br/>Sort and finalize"]
        Final["finalize_staged_data<br/>Complete operation"]
    end
    
    subgraph "Storage Keys"
        AppendData["APPEND_DATA<br/>KeyType"]
        AppendRef["APPEND_REF<br/>KeyType"] 
        TableData["TABLE_DATA<br/>Final keys"]
    end
    
    Stage --> AS
    WriteP --> AIF
    AppendI --> AIF
    
    AS --> AppendData
    AIF --> AppendData
    AppendData --> AppendRef
    
    Compact --> Final
    Sort --> Final
    Final --> TableData
    
    style AS fill:#ffb
    style Compact fill:#bfb
    style AppendData fill:#fbf
```

Sources: [cpp/arcticdb/version/local_versioned_engine.cpp:96-116](), [python/arcticdb/version_store/_store.py:512-542](), [python/tests/unit/arcticdb/version_store/test_parallel.py:58-71]()

## Error Handling and Validation

The engine implements comprehensive error handling and data validation throughout the operation pipeline.

### Validation Pipeline

| Validation Type | Location | Purpose |
|----------------|----------|---------|
| Index Sorting | [cpp/arcticdb/version/version_core.cpp:118-120]() | Ensures time series data is sorted |
| Schema Compatibility | [cpp/arcticdb/version/version_core.cpp:164]() | Validates append/update schema matches |
| Symbol Name | [cpp/arcticdb/version/version_core.cpp:108-112]() | Checks symbol name validity |
| Data Normalization | [python/arcticdb/version_store/_store.py:454-466]() | Ensures data can be stored |

Sources: [cpp/arcticdb/version/version_core.cpp:108-122](), [cpp/arcticdb/version/version_core.cpp:138-146](), [python/arcticdb/version_store/_store.py:421-466]()

The Version Store Engine serves as the central orchestrator for all versioned data operations in ArcticDB, providing a robust foundation for data management while maintaining performance and reliability across diverse storage backends and usage patterns.

---

# Page: Version Map

# Version Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/version/test/test_stream_version_data.cpp](cpp/arcticdb/version/test/test_stream_version_data.cpp)
- [cpp/arcticdb/version/test/test_version_map.cpp](cpp/arcticdb/version/test/test_version_map.cpp)
- [cpp/arcticdb/version/test/test_version_map_batch.cpp](cpp/arcticdb/version/test/test_version_map_batch.cpp)
- [cpp/arcticdb/version/test/version_backwards_compat.hpp](cpp/arcticdb/version/test/version_backwards_compat.hpp)
- [cpp/arcticdb/version/version_functions.hpp](cpp/arcticdb/version/version_functions.hpp)
- [cpp/arcticdb/version/version_map.hpp](cpp/arcticdb/version/version_map.hpp)
- [cpp/arcticdb/version/version_map_batch_methods.cpp](cpp/arcticdb/version/version_map_batch_methods.cpp)
- [cpp/arcticdb/version/version_map_batch_methods.hpp](cpp/arcticdb/version/version_map_batch_methods.hpp)
- [cpp/arcticdb/version/version_map_entry.hpp](cpp/arcticdb/version/version_map_entry.hpp)
- [cpp/arcticdb/version/version_utils.hpp](cpp/arcticdb/version/version_utils.hpp)

</details>



The Version Map system manages version tracking and retrieval for data streams in ArcticDB. It provides an in-memory cache of version metadata and orchestrates loading version information from storage using various strategies. The system handles version lifecycle operations including writes, reads, deletions (tombstoning), and compaction.

For information about the underlying storage model, see [Storage Model](#2.1). For details about version store engine operations, see [Version Store Engine](#3.2).

## Purpose and Architecture

The Version Map maintains a mapping of `StreamId` to `VersionMapEntry`, where each entry contains the version history for a specific data stream. It abstracts version management details from higher-level components and provides efficient batch operations for handling multiple streams simultaneously.

**Core Components:**
- `VersionMapImpl<Clock>`: Main version map implementation
- `VersionMapEntry`: Per-stream version metadata and history
- `LoadStrategy`: Configurable loading behavior
- Batch processing methods for scalable operations

Sources: [cpp/arcticdb/version/version_map.hpp:44-102](), [cpp/arcticdb/version/version_map_entry.hpp:209-221]()

## Version Map Structure

```mermaid
graph TB
    subgraph "VersionMapImpl"
        Map["map_<br/>std::map&lt;StreamId, VersionMapEntry&gt;"]
        Mutex["map_mutex_<br/>Thread Safety"]
        Config["Configuration<br/>reload_interval_, validate_"]
    end
    
    subgraph "VersionMapEntry per StreamId"
        Head["head_<br/>Latest Version Key"]
        Keys["keys_<br/>std::deque&lt;AtomKey&gt;"]
        Tombstones["tombstones_<br/>Individual Deletions"]
        TombstoneAll["tombstone_all_<br/>Bulk Deletion"]
        LoadProgress["load_progress_<br/>Loading State"]
    end
    
    subgraph "Storage Layer"
        VersionRef["Version Ref Key<br/>Points to Latest"]
        VersionKeys["Version Keys<br/>Linked List Chain"]
        IndexKeys["Index Keys<br/>Actual Data"]
    end
    
    Map --> Head
    Map --> Keys
    Head --> VersionKeys
    Keys --> IndexKeys
    Keys --> Tombstones
    VersionRef --> VersionKeys
```

*Version Map Internal Structure*

The version map maintains both in-memory state and coordinates with the storage layer's linked-list structure.

Sources: [cpp/arcticdb/version/version_map.hpp:109-119](), [cpp/arcticdb/version/version_map_entry.hpp:433-439]()

## Load Strategies

The system supports multiple loading strategies that determine how much version history to retrieve from storage:

| Load Type | Purpose | Usage |
|-----------|---------|-------|
| `NOT_LOADED` | Empty state | Initial state |
| `LATEST` | Most recent version only | Quick access to current data |
| `DOWNTO` | Load to specific version | Point-in-time queries |
| `FROM_TIME` | Load from timestamp | Time-based queries |
| `ALL` | Complete version history | Full history operations |

**Load Objectives:**
- `INCLUDE_DELETED`: Include tombstoned versions
- `UNDELETED_ONLY`: Skip tombstoned versions

```mermaid
graph LR
    Query["Version Query"] --> Strategy["LoadStrategy"]
    Strategy --> LoadType["LoadType<br/>(LATEST/ALL/DOWNTO/FROM_TIME)"]
    Strategy --> LoadObjective["LoadObjective<br/>(INCLUDE_DELETED/UNDELETED_ONLY)"]
    Strategy --> Params["Optional Parameters<br/>(version_id/timestamp)"]
    
    LoadType --> Execution["Storage Load Execution"]
    LoadObjective --> Execution
    Params --> Execution
```

*Load Strategy Decision Flow*

Sources: [cpp/arcticdb/version/version_map_entry.hpp:23-98](), [cpp/arcticdb/version/version_map_entry.hpp:132-150]()

## Version Chain Navigation

The version map follows a linked-list structure on disk where each version key points to the next older version:

```mermaid
graph LR
    RefKey["Version Ref Key<br/>'sym' | [v2|i2]"] --> V2["Version Key v2<br/>'sym',v2 | [i2|v1]"]
    V2 --> V1["Version Key v1<br/>'sym',v1 | [i1|v0]"]
    V1 --> V0["Version Key v0<br/>'sym',v0 | [i0]"]
    
    V2 -.-> I2["Index Key i2<br/>Actual Data"]
    V1 -.-> I1["Index Key i1<br/>Actual Data"]
    V0 -.-> I0["Index Key i0<br/>Actual Data"]
```

*Version Chain Linked List Structure*

**Chain Following Process:**
1. Read version ref key to get latest version
2. Follow version chain backward through `next_key` pointers
3. Stop based on `LoadStrategy` criteria
4. Cache results in `VersionMapEntry`

Sources: [cpp/arcticdb/version/version_map.hpp:59-86](), [cpp/arcticdb/version/version_map.hpp:145-180]()

## Caching and Reload Behavior

The version map implements intelligent caching to reduce storage reads:

**Caching Logic:**
- Grace period (`DEFAULT_RELOAD_INTERVAL` = 2 seconds) for cached entries
- Reload triggered when cache expires or load strategy requires more data
- Thread-safe access with `map_mutex_`

```mermaid
graph TD
    Request["check_reload()"] --> HasCached{"Cached Entry?"}
    HasCached -->|No| StorageReload["storage_reload()"]
    HasCached -->|Yes| CheckTime{"Within Grace Period?"}
    
    CheckTime -->|No| StorageReload
    CheckTime -->|Yes| CheckStrategy{"Strategy Satisfied?"}
    
    CheckStrategy -->|No| StorageReload
    CheckStrategy -->|Yes| UseCached["Return Cached Entry"]
    
    StorageReload --> LoadViaRef["load_via_ref_key()"]
    LoadViaRef --> FollowChain["follow_version_chain()"]
    FollowChain --> UseCached
```

*Version Map Cache Decision Flow*

Sources: [cpp/arcticdb/version/version_map.hpp:514-526](), [cpp/arcticdb/version/version_map.hpp:661-716]()

## Batch Operations

The version map provides efficient batch processing for multiple streams:

**Key Batch Methods:**
- `batch_get_latest_version()`: Retrieve latest versions for multiple streams
- `batch_get_specific_version()`: Get specific versions across streams  
- `batch_get_versions_async()`: Async version queries with mixed strategies

```mermaid
graph TD
    BatchInput["Batch Input<br/>Symbols + Version Queries"] --> Analyze["StreamVersionData<br/>Analyze Query Patterns"]
    
    Analyze --> GroupQueries["Group by StreamId<br/>Union Load Strategies"]
    GroupQueries --> ParallelTasks["submit_tasks_for_range()<br/>Parallel IO Tasks"]
    
    ParallelTasks --> CheckReload["CheckReloadTask<br/>Per Stream"]
    CheckReload --> Results["Collect Results<br/>Thread-Safe Aggregation"]
    
    Results --> Output["Batch Results<br/>Per Original Query"]
```

*Batch Processing Flow*

**Optimization Features:**
- Query deduplication per stream
- Load strategy union to minimize storage reads
- Windowed parallel execution
- Future-based async operations

Sources: [cpp/arcticdb/version/version_map_batch_methods.hpp:50-65](), [cpp/arcticdb/version/version_map_batch_methods.hpp:280-296]()

## Write and Tombstone Operations

**Write Process:**
1. `write_version()`: Add new version to chain
2. `do_write()`: Create version key with previous references
3. `write_symbol_ref()`: Update reference key to new head

**Tombstone Process:**
1. Individual tombstones: Mark specific versions deleted
2. `TOMBSTONE_ALL`: Mark all versions up to a point deleted
3. Maintain tombstone keys alongside index keys

```mermaid
graph TD
    WriteOp["write_version()"] --> CheckReload["check_reload()<br/>Get Current State"]
    CheckReload --> DoWrite["do_write()<br/>Create Version Key"]
    DoWrite --> WriteRef["write_symbol_ref()<br/>Update Reference"]
    
    TombstoneOp["tombstone_versions()"] --> GetEntry["Load Entry<br/>UNDELETED_ONLY"]
    GetEntry --> CreateTombstones["Create Tombstone Keys<br/>Same Version IDs"]
    CreateTombstones --> WriteTombstones["write_tombstones()<br/>Add to Chain"]
    WriteTombstones --> UpdateRef["Update Reference Key"]
```

*Write and Tombstone Operations*

Sources: [cpp/arcticdb/version/version_map.hpp:237-247](), [cpp/arcticdb/version/version_map.hpp:572-592]()

## Compaction

To prevent version chains from growing too long, the version map supports compaction:

**Compaction Process:**
1. Check if chain exceeds `MaxVersionBlocks` threshold
2. Merge multiple version keys into fewer keys
3. Preserve all index key references
4. Remove old version keys from storage

**Compaction Trigger:**
- Configurable via `VersionMap.MaxVersionBlocks` (default: 5)
- Can be run standalone via `compact_if_necessary_stand_alone()`

Sources: [cpp/arcticdb/version/version_map.hpp:329-341](), [cpp/arcticdb/version/version_map.hpp:465-485]()

## Error Handling and Recovery

**Validation Features:**
- `validate()`: Comprehensive entry consistency checks
- Version ID ordering validation
- Stream ID consistency verification
- Key uniqueness enforcement

**Recovery Methods:**
- `load_via_iteration()`: Fallback when ref key structure is corrupted
- `fix_ref_key()`: Repair broken reference keys
- `recover_deleted()`: Restore accidentally deleted version keys

Sources: [cpp/arcticdb/version/version_map.hpp:221-235](), [cpp/arcticdb/version/version_map_entry.hpp:415-423]()

## Configuration Options

| Setting | Default | Purpose |
|---------|---------|---------|
| `VersionMap.ReloadInterval` | 2000ms | Cache grace period |
| `VersionMap.MaxVersionBlocks` | 5 | Compaction threshold |
| `VersionMap.MaxReadRefTrials` | 2 | Retry attempts for ref reads |
| `VersionMap.LogIndividualTombstones` | 1 | Tombstone logging detail |

Sources: [cpp/arcticdb/version/version_map.hpp:112](), [cpp/arcticdb/version/version_map.hpp:188]()

---

# Page: Column Store

# Column Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/arrow/array_from_block.hpp](cpp/arcticdb/arrow/array_from_block.hpp)
- [cpp/arcticdb/arrow/arrow_utils.cpp](cpp/arcticdb/arrow/arrow_utils.cpp)
- [cpp/arcticdb/arrow/test/test_arrow.cpp](cpp/arcticdb/arrow/test/test_arrow.cpp)
- [cpp/arcticdb/column_store/chunked_buffer.hpp](cpp/arcticdb/column_store/chunked_buffer.hpp)
- [cpp/arcticdb/column_store/column.cpp](cpp/arcticdb/column_store/column.cpp)
- [cpp/arcticdb/column_store/column.hpp](cpp/arcticdb/column_store/column.hpp)
- [cpp/arcticdb/column_store/memory_segment_impl.cpp](cpp/arcticdb/column_store/memory_segment_impl.cpp)
- [cpp/arcticdb/pipeline/read_frame.cpp](cpp/arcticdb/pipeline/read_frame.cpp)
- [cpp/arcticdb/util/bitset.hpp](cpp/arcticdb/util/bitset.hpp)
- [python/tests/unit/arcticdb/version_store/test_arrow.py](python/tests/unit/arcticdb/version_store/test_arrow.py)

</details>



The Column Store is ArcticDB's column-oriented storage system that provides efficient in-memory data representation and manipulation. It handles the low-level storage of typed columnar data using chunked buffers, supports sparse data representations, and integrates with ArcticDB's type system to enable high-performance data operations.

For information about the higher-level versioning and persistence layer, see [Version Store Engine](#3.2). For details about data normalization and serialization, see [Normalization](#6.1).

## Architecture Overview

The Column Store implements a hierarchical storage model where data flows from individual columns through segments to the broader storage system:

```mermaid
graph TB
    subgraph "SegmentInMemory"
        SM["SegmentInMemory"] --> CD["ColumnDescriptor[]"]
        SM --> COL["Column[]"]
        SM --> SP["StringPool"]
    end
    
    subgraph "Column"
        COL --> TD["TypeDescriptor"]
        COL --> CB["ChunkedBuffer (data_)"]
        COL --> SB["Buffer (shapes_)"]
        COL --> BM["BitMagic (sparse_map_)"]
        COL --> EBC["ExtraBufferContainer"]
    end
    
    subgraph "ChunkedBuffer"
        CB --> MB1["MemBlock[]"]
        CB --> OFF["block_offsets_[]"]
        MB1 --> DATA["Raw Data Bytes"]
    end
    
    subgraph "Sparse Support"
        BM --> BMI["BitIndex"]
        BM --> RS["RankSelect"]
    end
    
    subgraph "Arrow Integration"
        EBC --> OB["OFFSET Buffer"]
        EBC --> STB["STRING Buffer"] 
        EBC --> ARB["ARRAY Buffer"]
        EBC --> BB["BITMAP Buffer"]
    end
```

Sources: [cpp/arcticdb/column_store/column.hpp:150-319](), [cpp/arcticdb/column_store/chunked_buffer.hpp:38-106](), [cpp/arcticdb/column_store/memory_segment_impl.cpp:175-197]()

## Core Components

### Column Class

The `Column` class is the fundamental unit of columnar storage, representing a single typed column of data with support for both dense and sparse representations:

```mermaid
graph TB
    subgraph "Column Data Model"
        C["Column"] --> DT["data_: CursoredBuffer&lt;ChunkedBuffer&gt;"]
        C --> ST["shapes_: CursoredBuffer&lt;Buffer&gt;"]
        C --> TD["type_: TypeDescriptor"]
        C --> LLR["last_logical_row_: ssize_t"]
        C --> LPR["last_physical_row_: ssize_t"]
        C --> SM["sparse_map_: optional&lt;BitMagic&gt;"]
        C --> EBC["extra_buffers_: ExtraBufferContainer"]
    end
    
    subgraph "Column Operations"
        C --> SS["set_scalar()"]
        C --> SA["set_array()"]
        C --> AP["append()"]
        C --> TR["truncate()"]
        C --> SP["sparsify()"]
        C --> US["unsparsify()"]
    end
```

The Column class supports various data access patterns through templated iterators and type-safe operations:

| Method | Purpose | Usage |
|--------|---------|-------|
| `set_scalar<T>()` | Set individual scalar values | Writing numeric data row by row |
| `set_array()` | Set multi-dimensional array data | Storing numpy arrays |
| `scalar_at<T>()` | Random access to scalar values | Reading specific rows |
| `tensor_at<T>()` | Access to array data | Reading multi-dimensional data |
| `search_sorted<T>()` | Binary search in sorted columns | Index lookups |

Sources: [cpp/arcticdb/column_store/column.hpp:272-319](), [cpp/arcticdb/column_store/column.hpp:370-414](), [cpp/arcticdb/column_store/column.cpp:116-153]()

### ChunkedBuffer Storage

`ChunkedBuffer` provides the underlying memory management system that allows columns to grow dynamically while maintaining efficient access patterns:

```mermaid
graph TB
    subgraph "ChunkedBuffer Architecture"
        CB["ChunkedBufferImpl&lt;DefaultBlockSize&gt;"] --> BL["blocks_: vector&lt;MemBlock*&gt;"]
        CB --> BO["block_offsets_: vector&lt;size_t&gt;"]
        CB --> BS["bytes_: size_t"]
        CB --> RSU["regular_sized_until_: size_t"]
        CB --> AT["allocation_type_: AllocationType"]
    end
    
    subgraph "Block Management"
        BL --> MB1["MemBlock (Regular)"]
        BL --> MB2["MemBlock (Regular)"]
        BL --> MB3["MemBlock (Irregular)"]
        MB1 --> D1["Data Block 1"]
        MB2 --> D2["Data Block 2"] 
        MB3 --> D3["Data Block N"]
    end
    
    subgraph "Access Patterns"
        CB --> BA["block_and_offset()"]
        CB --> IT["Iterator"]
        BA --> LOG["O(1) Regular Access"]
        BA --> LOGN["O(log n) Irregular Access"]
    end
```

ChunkedBuffer optimizes for three main storage patterns:
- **Single Block**: Most efficient for small datasets
- **Regular Blocks**: All blocks same size, enables O(1) random access
- **Mixed Regular/Irregular**: Regular blocks followed by irregular ones

Sources: [cpp/arcticdb/column_store/chunked_buffer.hpp:38-106](), [cpp/arcticdb/column_store/chunked_buffer.hpp:282-311]()

### SegmentInMemory Container

`SegmentInMemory` acts as a container for multiple columns, representing a logical segment of data with a consistent schema:

```mermaid
graph TB
    subgraph "SegmentInMemory Structure"
        SIM["SegmentInMemoryImpl"] --> DESC["descriptor_: StreamDescriptor"]
        SIM --> COLS["columns_: vector&lt;shared_ptr&lt;Column&gt;&gt;"]
        SIM --> SP["string_pool_: shared_ptr&lt;StringPool&gt;"]
        SIM --> CM["column_map_: ColumnMap"]
        SIM --> META["metadata_: google::protobuf::Any"]
    end
    
    subgraph "Schema Management"
        DESC --> IDX["Index Definition"]
        DESC --> FIELDS["Field Descriptors"]
        CM --> LOOKUP["column_index(name)"]
        CM --> MAPPING["Field Name → Column Index"]
    end
    
    subgraph "Operations"
        SIM --> APP["append()"]
        SIM --> FILT["filter()"]
        SIM --> CLONE["clone()"]
        SIM --> DROP["drop_column()"]
    end
```

Sources: [cpp/arcticdb/column_store/memory_segment_impl.cpp:20-32](), [cpp/arcticdb/column_store/memory_segment_impl.cpp:158-173]()

## Data Storage Model

The Column Store uses a multi-layered approach to data storage that balances memory efficiency with access performance:

```mermaid
graph TB
    subgraph "Storage Hierarchy"
        APP["Application Data"] --> NOR["Normalization"]
        NOR --> COL["Column Storage"]
        COL --> BUF["ChunkedBuffer"]
        BUF --> BLOCKS["Memory Blocks"]
    end
    
    subgraph "Type Handling"
        COL --> SCALAR["Scalar Types"]
        COL --> ARRAY["Array Types"] 
        COL --> STRING["String Types"]
        SCALAR --> DENSE["Dense Storage"]
        ARRAY --> SHAPES["Shapes Buffer"]
        STRING --> POOL["String Pool"]
    end
    
    subgraph "Memory Layout"
        BLOCKS --> REG["Regular Blocks"]
        BLOCKS --> IRREG["Irregular Blocks"]
        BLOCKS --> EXT["External Blocks"]
        REG --> SLAB["Slab Allocation"]
        EXT --> DETACH["Detachable Memory"]
    end
```

### Allocation Strategies

The system supports multiple allocation strategies optimized for different use cases:

| Strategy | Use Case | Memory Layout |
|----------|----------|---------------|
| `DYNAMIC` | Growing datasets | Regular blocks, then irregular |
| `PRESIZED` | Known size datasets | Single appropriately-sized block |
| `DETACHABLE` | Arrow integration | External memory management |

Sources: [cpp/arcticdb/column_store/chunked_buffer.hpp:95-106](), [cpp/arcticdb/column_store/memory_segment_impl.cpp:90-114]()

## Sparse Data Handling

ArcticDB's Column Store provides sophisticated sparse data support using BitMagic bitmaps to efficiently represent datasets with missing values:

```mermaid
graph TB
    subgraph "Sparse Column Representation"
        SC["Sparse Column"] --> PD["Physical Data"]
        SC --> SM["sparse_map_: BitMagic"]
        SC --> LLR["last_logical_row_"]
        SC --> LPR["last_physical_row_"]
    end
    
    subgraph "BitMagic Operations"
        SM --> RS["RankSelect Index"]
        SM --> EN["Enumerator"]
        SM --> COUNT["count()"]
        SM --> RANK["rank()"]
        RS --> FAST["O(1) Rank Queries"]
    end
    
    subgraph "Data Access"
        SC --> GO["get_physical_offset()"]
        SC --> GPR["get_physical_row()"]
        GO --> BITMAP_SCAN["Bitmap Scanning"]
        GPR --> VALUE_LOOKUP["Value Retrieval"]
    end
```

### Sparse Operations

The sparse system provides efficient operations for both reading and writing sparse data:

```cpp
// Example sparse operations from the codebase:
bool has_value_at(position_t row) const;
std::optional<position_t> get_physical_row(position_t row) const;
size_t get_physical_offset(size_t row) const;
void set_sparse_map(util::BitSet&& bitset);
```

Sources: [cpp/arcticdb/column_store/column.cpp:420-451](), [cpp/arcticdb/column_store/column.hpp:344-356](), [cpp/arcticdb/util/bitset.hpp:15-30]()

## Type System Integration

The Column Store integrates tightly with ArcticDB's type system to provide type-safe operations and efficient data transformations:

```mermaid
graph TB
    subgraph "Type System"
        TD["TypeDescriptor"] --> DT["data_type_: DataType"]
        TD --> DIM["dimension_: Dimension"]
        DT --> SCALAR["Scalar Types"]
        DT --> STRING["String Types"]
        DT --> TIME["Time Types"]
        DIM --> DIM0["Dim0 (Scalar)"]
        DIM --> DIM1["Dim1 (Array)"]
        DIM --> DIMN["DimN (Tensor)"]
    end
    
    subgraph "Type Visitors"
        TD --> VT["visit_tag()"]
        VT --> TDT["TypeDescriptorTag&lt;T&gt;"]
        TDT --> RT["RawType"]
        TDT --> OPS["Type-specific Operations"]
    end
    
    subgraph "Column Operations"
        OPS --> TRANSFORM["Column::transform()"]
        OPS --> FOREACH["Column::for_each()"]
        OPS --> CONVERT["Type Conversions"]
    end
```

### Template-Based Operations

The Column class provides template-based operations that dispatch to type-specific implementations:

```cpp
template<typename input_tdt, typename output_tdt, typename functor>
static void transform(const Column& input_column, Column& output_column, functor&& f);

template<typename input_tdt, typename functor>
static void for_each(const Column& input_column, functor&& f);
```

Sources: [cpp/arcticdb/column_store/column.hpp:802-834](), [cpp/arcticdb/column_store/column.hpp:822-900]()

## Operations and Transformations

The Column Store supports a rich set of operations for data manipulation and transformation:

```mermaid
graph TB
    subgraph "Column Operations"
        COL["Column"] --> APPEND["append()"]
        COL --> SORT["sort_external()"]
        COL --> TRUNC["truncate_*_block()"]
        COL --> SPLIT["split()"]
        COL --> CLONE["clone()"]
    end
    
    subgraph "Data Transformations"
        APPEND --> SPARSE_MERGE["Sparse Map Merging"]
        SORT --> JIVE["JiveTable Sorting"]
        TRUNC --> SLICE["Data Slicing"]
        SPLIT --> MULTI_COL["Multi-Column Output"]
    end
    
    subgraph "Arrow Integration"
        COL --> ARROW["Arrow Format"]
        ARROW --> DICT["Dictionary Arrays"]
        ARROW --> BITMAP["Validity Bitmaps"]
        ARROW --> BUFFERS["Extra Buffers"]
    end
```

### Key Operations

| Operation | Purpose | Implementation |
|-----------|---------|----------------|
| `append()` | Combine columns | Merges data and sparse maps |
| `sort_external()` | Sort by external order | Uses JiveTable for permutation |
| `truncate_*_block()` | Slice data | Removes rows from blocks |
| `sparsify()` | Convert to sparse | Scans for missing values |
| `unsparsify()` | Convert to dense | Expands using bitmap |

### Arrow Format Support

The Column Store provides seamless integration with Apache Arrow through extra buffer management:

```cpp
// Extra buffer types for Arrow integration
enum class ExtraBufferType : uint8_t {
    OFFSET,   // String offset arrays
    STRING,   // String data
    ARRAY,    // Array data  
    BITMAP    // Validity bitmaps
};
```

Sources: [cpp/arcticdb/column_store/column.hpp:72-77](), [cpp/arcticdb/column_store/column.cpp:242-293](), [cpp/arcticdb/arrow/arrow_utils.cpp:42-87]()

---

# Page: Storage System

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/async/async_store.hpp](cpp/arcticdb/async/async_store.hpp)
- [cpp/arcticdb/async/tasks.hpp](cpp/arcticdb/async/tasks.hpp)
- [cpp/arcticdb/storage/library.hpp](cpp/arcticdb/storage/library.hpp)
- [cpp/arcticdb/storage/python_bindings.cpp](cpp/arcticdb/storage/python_bindings.cpp)
- [cpp/arcticdb/storage/storage_override.hpp](cpp/arcticdb/storage/storage_override.hpp)
- [cpp/arcticdb/storage/storages.hpp](cpp/arcticdb/storage/storages.hpp)
- [cpp/arcticdb/storage/test/in_memory_store.hpp](cpp/arcticdb/storage/test/in_memory_store.hpp)
- [cpp/arcticdb/stream/stream_sink.hpp](cpp/arcticdb/stream/stream_sink.hpp)
- [cpp/arcticdb/stream/stream_source.hpp](cpp/arcticdb/stream/stream_source.hpp)
- [python/arcticdb/adapters/arctic_library_adapter.py](python/arcticdb/adapters/arctic_library_adapter.py)
- [python/arcticdb/adapters/azure_library_adapter.py](python/arcticdb/adapters/azure_library_adapter.py)
- [python/arcticdb/adapters/in_memory_library_adapter.py](python/arcticdb/adapters/in_memory_library_adapter.py)
- [python/arcticdb/adapters/lmdb_library_adapter.py](python/arcticdb/adapters/lmdb_library_adapter.py)
- [python/arcticdb/adapters/mongo_library_adapter.py](python/arcticdb/adapters/mongo_library_adapter.py)
- [python/arcticdb/adapters/s3_library_adapter.py](python/arcticdb/adapters/s3_library_adapter.py)
- [python/arcticdb/arctic.py](python/arcticdb/arctic.py)
- [python/tests/scripts/test_update_storage.py](python/tests/scripts/test_update_storage.py)
- [python/tests/stress/arcticdb/version_store/test_stress_multicolumn.py](python/tests/stress/arcticdb/version_store/test_stress_multicolumn.py)

</details>



The ArcticDB Storage System provides a multi-layered abstraction for data persistence across diverse backend technologies including S3, LMDB, Azure Blob Storage, MongoDB, and in-memory storage. The system consists of Python library adapters that handle URI parsing and configuration, C++ storage implementations that manage the actual data operations, and an asynchronous task-based execution layer for high-performance operations. This abstraction enables consistent data access patterns regardless of the underlying storage technology. For information about the version storage model that builds on top of this system, see [Storage Model](#2.1).

## Storage Abstraction Architecture

The Storage System implements a multi-layered architecture that abstracts storage operations from Python through to the physical storage backends.

### Multi-Layer Architecture

```mermaid
flowchart TB
    subgraph "Python Layer"
        Arctic["Arctic Class<br/>URI Routing & Library Management"]
        S3Adapter["S3LibraryAdapter"]
        LMDBAdapter["LMDBLibraryAdapter"] 
        AzureAdapter["AzureLibraryAdapter"]
        MongoAdapter["MongoLibraryAdapter"]
        InMemAdapter["InMemoryLibraryAdapter"]
    end
    
    subgraph "C++ Abstraction Layer" 
        LibraryManager["LibraryManager<br/>Configuration & Library Lifecycle"]
        Library["Library<br/>Access Control & Storage Coordination"]
        AsyncStore["AsyncStore<br/>Task-based Async Operations"]
    end
    
    subgraph "Storage Implementation Layer"
        Storages["Storages<br/>Multi-backend Coordination"]
        S3Storage["S3Storage"]
        LMDBStorage["LMDBStorage"]
        AzureStorage["AzureStorage"]
        MongoStorage["MongoStorage"]
        MemoryStorage["InMemoryStore"]
    end
    
    Arctic --> S3Adapter
    Arctic --> LMDBAdapter  
    Arctic --> AzureAdapter
    Arctic --> MongoAdapter
    Arctic --> InMemAdapter
    
    S3Adapter --> LibraryManager
    LMDBAdapter --> LibraryManager
    AzureAdapter --> LibraryManager
    MongoAdapter --> LibraryManager
    InMemAdapter --> LibraryManager
    
    LibraryManager --> Library
    Library --> AsyncStore
    AsyncStore --> Storages
    
    Storages --> S3Storage
    Storages --> LMDBStorage
    Storages --> AzureStorage
    Storages --> MongoStorage
    Storages --> MemoryStorage
```

Sources: [python/arcticdb/arctic.py:30-326](), [python/arcticdb/adapters/s3_library_adapter.py:68-310](), [cpp/arcticdb/storage/python_bindings.cpp:322-398](), [cpp/arcticdb/async/async_store.hpp:51-464](), [cpp/arcticdb/storage/library.hpp:36-215]()

### Core Components

The storage abstraction consists of three primary layers:

1. **Python Adapter Layer**: Handles URI parsing, configuration management, and provides storage-specific logic for connecting to backends
2. **C++ Abstraction Layer**: Manages library lifecycle, access control, and provides asynchronous task execution
3. **Storage Implementation Layer**: Contains the actual storage backend implementations and multi-storage coordination

## Python Adapter Layer

The Python layer provides URI-based routing to appropriate storage backends and handles storage-specific configuration.

### Arctic Class - Storage Router

The `Arctic` class serves as the main entry point and routes storage requests based on URI schemes:

```mermaid
flowchart TD
    Client["Client Code"] --> Arctic["Arctic.__init__(uri)"]
    Arctic --> URIParser["URI Scheme Detection"]
    URIParser --> S3Check{"uri.startswith('s3://')?"}
    URIParser --> LMDBCheck{"uri.startswith('lmdb://')?"}
    URIParser --> AzureCheck{"uri.startswith('azure://')?"}
    URIParser --> MongoCheck{"uri.startswith('mongodb://')?"}
    URIParser --> MemCheck{"uri.startswith('mem://')?"}
    
    S3Check -->|"Yes"| S3Adapter["S3LibraryAdapter"]
    LMDBCheck -->|"Yes"| LMDBAdapter["LMDBLibraryAdapter"] 
    AzureCheck -->|"Yes"| AzureAdapter["AzureLibraryAdapter"]
    MongoCheck -->|"Yes"| MongoAdapter["MongoLibraryAdapter"]
    MemCheck -->|"Yes"| MemAdapter["InMemoryLibraryAdapter"]
    
    S3Adapter --> ConfigLibrary["Create Config Library"]
    LMDBAdapter --> ConfigLibrary
    AzureAdapter --> ConfigLibrary
    MongoAdapter --> ConfigLibrary
    MemAdapter --> ConfigLibrary
```

Sources: [python/arcticdb/arctic.py:78-91](), [python/arcticdb/adapters/s3_library_adapter.py:72-73](), [python/arcticdb/adapters/lmdb_library_adapter.py:111-112]()

### Library Adapter Interface

All storage adapters implement the `ArcticLibraryAdapter` abstract base class:

| Method | Purpose |
|--------|---------|
| `supports_uri(uri)` | Static method to check if adapter handles a URI scheme |
| `config_library` | Property returning the configuration library for this storage |
| `add_library_to_env()` | Adds library configuration to environment |
| `get_storage_override()` | Returns runtime storage configuration overrides |
| `get_masking_override()` | Returns configuration for masking sensitive data |

Sources: [python/arcticdb/adapters/arctic_library_adapter.py:49-105]()

## C++ Abstraction Layer

The C++ layer provides the core storage abstraction and manages library lifecycle, access control, and asynchronous operations.

### LibraryManager - Configuration Management

The `LibraryManager` handles library configuration persistence and lifecycle:

```mermaid
flowchart TD
    LibraryManager["LibraryManager"] --> WriteConfig["write_library_config()"]
    LibraryManager --> GetConfig["get_library_config()"]
    LibraryManager --> GetLibrary["get_library()"]
    LibraryManager --> HasLibrary["has_library()"]
    LibraryManager --> ListLibraries["list_libraries()"]
    LibraryManager --> RemoveConfig["remove_library_config()"]
    LibraryManager --> CleanupLib["cleanup_library_if_open()"]
    
    WriteConfig --> StorageOverride["Apply StorageOverride"]
    GetConfig --> StorageOverride
    GetLibrary --> CreateLibrary["Create Library Instance"]
    CreateLibrary --> Storages["Initialize Storages"]
```

Sources: [cpp/arcticdb/storage/python_bindings.cpp:322-375]()

### Library - Access Control and Storage Coordination

The `Library` class provides the primary interface for storage operations with access control:

| Operation | Method | Permission Required |
|-----------|--------|-------------------|
| Data Storage | `write(KeySegmentPair)` | `OpenMode::WRITE` |
| Data Retrieval | `read(VariantKey)` | `OpenMode::READ` |
| Data Updates | `update(KeySegmentPair, UpdateOpts)` | `OpenMode::WRITE` |
| Data Deletion | `remove(VariantKey, RemoveOpts)` | `OpenMode::DELETE` |
| Key Iteration | `iterate_type(KeyType, visitor)` | `OpenMode::READ` |

Sources: [cpp/arcticdb/storage/library.hpp:92-152]()

## Storage Configuration and Overrides

The storage system uses a configuration and override mechanism to separate persistent configuration from runtime parameters.

### Storage Override System

The `StorageOverride` system allows runtime modification of storage parameters without persisting sensitive information:

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        URI["URI Parameters"] 
        EnvVars["Environment Variables"]
        Defaults["Default Settings"]
    end
    
    subgraph "Override Types"
        S3Override["S3Override<br/>credentials, endpoint, bucket"]
        AzureOverride["AzureOverride<br/>container, endpoint, certs"]
        LmdbOverride["LmdbOverride<br/>path, map_size"]
        GCPOverride["GCPXMLOverride"]
    end
    
    subgraph "Application"
        StorageOverride["StorageOverride<br/>variant container"]
        LibraryManager["LibraryManager"]
        Library["Library Instance"]
    end
    
    URI --> S3Override
    URI --> AzureOverride  
    URI --> LmdbOverride
    
    S3Override --> StorageOverride
    AzureOverride --> StorageOverride
    LmdbOverride --> StorageOverride
    GCPOverride --> StorageOverride
    
    StorageOverride --> LibraryManager
    LibraryManager --> Library
```

Sources: [cpp/arcticdb/storage/storage_override.hpp:10-256](), [python/arcticdb/adapters/s3_library_adapter.py:248-252](), [python/arcticdb/adapters/lmdb_library_adapter.py:159-167]()

### Configuration Persistence

The system separates what gets persisted versus what is provided at runtime:

- **Persisted**: Library structure, encoding settings, storage type
- **Runtime Override**: Credentials, endpoints, paths, certificates
- **Masked**: Sensitive data is cleared from persistent configuration

This design enables secure credential management and environment-specific deployments.

## AsyncStore

The `AsyncStore` class wraps a `Storage` implementation and provides asynchronous access to storage operations:

```mermaid
classDiagram
    class AsyncStore {
        -Library library_
        -VariantCodec codec_
        -EncodingVersion encoding_version_
        +write(KeyType, VersionId, StreamId, IndexValue, IndexValue, SegmentInMemory)
        +write(KeyType, StreamId, SegmentInMemory)
        +read(VariantKey, ReadKeyOpts)
        +read_compressed(VariantKey, ReadKeyOpts)
        +update(VariantKey, SegmentInMemory, UpdateOpts)
        +remove_key(VariantKey, RemoveOpts)
        +batch_write_compressed(vector<KeySegmentPair>)
        +batch_read_compressed(vector<pair<VariantKey, ReadContinuation>>)
        +batch_read_uncompressed(vector<RangesAndKey>, columns_to_decode)
        +key_exists(VariantKey)
        +batch_key_exists(vector<VariantKey>)
    }
```

Sources: [cpp/arcticdb/async/async_store.hpp:51-464]()

Key features:

1. **Asynchronous Operations**: Returns `folly::Future` objects for non-blocking execution
2. **Task-Based Architecture**: Operations are broken down into tasks that are executed asynchronously
3. **Batch Operations**: Support for efficient batch reads and writes
4. **Compression Handling**: Automatic encoding/decoding of data segments

## Storage Backends

ArcticDB supports multiple storage backends:

### S3Storage

The `S3Storage` class provides access to Amazon S3 and S3-compatible storage services:

```mermaid
classDiagram
    class S3Storage {
        -S3ClientInterface s3_client_
        -string root_folder_
        -string bucket_name_
        -string region_
        +do_write()
        +do_read()
        +do_update()
        +do_remove()
        +do_iterate_type_until_match()
        +do_key_exists()
        +supports_object_size_calculation()
    }
```

Sources: [cpp/arcticdb/storage/s3/s3_storage.hpp:36-195](), [cpp/arcticdb/storage/s3/s3_storage.cpp:37-206]()

Key features:
- AWS authentication support
- Proxy configuration
- SSL verification options
- Batched operations
- Object size calculation

### NFS-Backed S3Storage

The `NfsBackedStorage` class combines S3 with a directory-based sharding approach:

```mermaid
classDiagram
    class NfsBackedStorage {
        -S3ClientInterface s3_client_
        -string root_folder_
        -string bucket_name_
        -string region_
        +do_write()
        +do_read()
        +do_update()
        +do_remove()
        +do_iterate_type_until_match()
        +do_key_exists()
        +supports_object_size_calculation()
    }
    
    class NfsBucketizer {
        +bucketize(string, VariantKey)
        +bucketize_length(KeyType)
    }
    
    NfsBackedStorage --> NfsBucketizer : uses
```

Sources: [cpp/arcticdb/storage/s3/nfs_backed_storage.hpp:27-116](), [cpp/arcticdb/storage/s3/nfs_backed_storage.cpp:17-247]()

This backend uses a bucketing strategy to distribute objects across directories for improved performance.

### In-Memory Storage

The `InMemoryStore` provides an in-memory implementation primarily used for testing:

```mermaid
classDiagram
    class InMemoryStore {
        -map<AtomKey, SegmentInMemory> seg_by_atom_key_
        -map<RefKey, SegmentInMemory> seg_by_ref_key_
        +write()
        +read()
        +update()
        +remove_key()
        +key_exists_sync()
        +iterate_type()
    }
```

Sources: [cpp/arcticdb/storage/test/in_memory_store.hpp:29-539]()

## Tasks and Asynchronous Execution

ArcticDB uses a task-based architecture for efficient asynchronous execution:

```mermaid
flowchart TD
    subgraph "Task Types"
        EncodeTask["EncodeAtomTask: Encodes segment for storage"]
        WriteTask["WriteSegmentTask: Writes to storage"]
        ReadTask["ReadCompressedTask: Reads from storage"]
        DecodeTask["DecodeSegmentTask: Decodes segment after reading"]
        BatchWriteTask["WriteCompressedBatchTask: Batch writing"]
        BatchReadTask["Batch reading operations"]
    end
    
    subgraph "Execution"
        CPUTasks["CPU-Bound Tasks: Encoding, Decoding"]
        IOTasks["IO-Bound Tasks: Reading, Writing"]
        CPUExecutor["CPU Executor"]
        IOExecutor["IO Executor"]
    end
    
    CPUTasks --> CPUExecutor
    IOTasks --> IOExecutor
    
    EncodeTask --> CPUTasks
    DecodeTask --> CPUTasks
    WriteTask --> IOTasks
    ReadTask --> IOTasks
    BatchWriteTask --> IOTasks
    BatchReadTask --> IOTasks
```

Sources: [cpp/arcticdb/async/tasks.hpp:41-864]()

## Object Size Calculation

The storage system supports calculating object sizes to help understand storage usage:

```mermaid
flowchart TD
    Client["Client code"] --> GetSizes["get_object_sizes(KeyType)"]
    GetSizes --> VisitSizes["visit_object_sizes(KeyType, prefix, visitor)"]
    VisitSizes --> StorageImpl["Storage implementation"]
    StorageImpl --> ListObjects["List objects by key type"]
    ListObjects --> Visitor["For each object: call visitor(VariantKey, size)"]
    Visitor --> Accumulate["Accumulate counts and sizes"]
    Accumulate --> Return["Return ObjectSizes"]
```

Sources: [cpp/arcticdb/storage/storage.hpp:22-52](), [cpp/arcticdb/async/async_store.hpp:254-266]()

The `ObjectSizes` struct contains:
- `key_type_`: The type of keys being measured
- `count_`: The number of objects
- `compressed_size_`: The total size in bytes

## Multi-Storage Support

The `Storages` class manages multiple physical storage backends:

```mermaid
flowchart TD
    subgraph "Storages"
        Primary["Primary Storage"]
        Secondary["Secondary Storage"]
        Tertiary["Tertiary Storage"]
    end
    
    Client["Client"] --> WriteOp["Write operation"]
    WriteOp --> Primary
    
    Client --> ReadOp["Read operation"]
    ReadOp --> TryPrimary["Try read from Primary"]
    TryPrimary --> CheckFallthrough{"Storage fallthrough?"}
    CheckFallthrough -->|"Yes"| TrySecondary["Try read from Secondary"]
    CheckFallthrough -->|"No"| ReturnOrError["Return data or error"]
    TrySecondary --> TryTertiary["Try read from Tertiary"]
    TryTertiary --> Return["Return data"]
```

Sources: [cpp/arcticdb/storage/storages.hpp:32-319]()

Key features:
- Write operations go to the primary storage
- Read operations can fall through to secondary storages
- Supports tiered storage with data movement between tiers

## Conclusion

The Storage System is a foundational component of ArcticDB that provides a flexible and efficient mechanism for persisting and retrieving data. By abstracting away the details of different storage backends, it enables ArcticDB to work with various storage technologies while maintaining a consistent interface. The asynchronous design allows for high-performance operations, while the modular architecture supports extensibility for new storage technologies.

Sources: [cpp/arcticdb/async/async_store.hpp:45-50](), [cpp/arcticdb/storage/storage.hpp:20-21]()

---

# Page: Storage Backends

# Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/storage/lmdb/lmdb_storage.cpp](cpp/arcticdb/storage/lmdb/lmdb_storage.cpp)
- [cpp/arcticdb/storage/lmdb/lmdb_storage.hpp](cpp/arcticdb/storage/lmdb/lmdb_storage.hpp)
- [cpp/arcticdb/storage/python_bindings.cpp](cpp/arcticdb/storage/python_bindings.cpp)
- [cpp/arcticdb/storage/s3/detail-inl.hpp](cpp/arcticdb/storage/s3/detail-inl.hpp)
- [cpp/arcticdb/storage/s3/nfs_backed_storage.cpp](cpp/arcticdb/storage/s3/nfs_backed_storage.cpp)
- [cpp/arcticdb/storage/s3/nfs_backed_storage.hpp](cpp/arcticdb/storage/s3/nfs_backed_storage.hpp)
- [cpp/arcticdb/storage/s3/s3_storage.cpp](cpp/arcticdb/storage/s3/s3_storage.cpp)
- [cpp/arcticdb/storage/s3/s3_storage.hpp](cpp/arcticdb/storage/s3/s3_storage.hpp)
- [cpp/arcticdb/storage/storage.hpp](cpp/arcticdb/storage/storage.hpp)
- [cpp/arcticdb/storage/storage_override.hpp](cpp/arcticdb/storage/storage_override.hpp)
- [cpp/arcticdb/storage/test/test_s3_storage.cpp](cpp/arcticdb/storage/test/test_s3_storage.cpp)
- [cpp/arcticdb/storage/test/test_storage_exceptions.cpp](cpp/arcticdb/storage/test/test_storage_exceptions.cpp)
- [python/arcticdb/adapters/arctic_library_adapter.py](python/arcticdb/adapters/arctic_library_adapter.py)
- [python/arcticdb/adapters/azure_library_adapter.py](python/arcticdb/adapters/azure_library_adapter.py)
- [python/arcticdb/adapters/in_memory_library_adapter.py](python/arcticdb/adapters/in_memory_library_adapter.py)
- [python/arcticdb/adapters/lmdb_library_adapter.py](python/arcticdb/adapters/lmdb_library_adapter.py)
- [python/arcticdb/adapters/mongo_library_adapter.py](python/arcticdb/adapters/mongo_library_adapter.py)
- [python/arcticdb/adapters/s3_library_adapter.py](python/arcticdb/adapters/s3_library_adapter.py)
- [python/arcticdb/arctic.py](python/arcticdb/arctic.py)
- [python/tests/integration/arcticdb/test_lmdb.py](python/tests/integration/arcticdb/test_lmdb.py)
- [python/tests/scripts/test_update_storage.py](python/tests/scripts/test_update_storage.py)
- [python/tests/stress/arcticdb/version_store/test_stress_multicolumn.py](python/tests/stress/arcticdb/version_store/test_stress_multicolumn.py)

</details>



## Purpose and Scope

This document covers ArcticDB's pluggable storage backend system, which allows data to be stored across different storage technologies including cloud object stores, local databases, and in-memory storage. The storage backends are accessed through a uniform adapter interface that handles URI-based routing, configuration, and library management.

For information about the core storage model and data organization, see [Storage Model](#2.1). For details about async storage operations, see [Async Storage](#4.2).

## Architecture Overview

ArcticDB uses a layered architecture where Python library adapters provide URI-based routing to C++ storage implementations. The system follows an adapter pattern where each storage technology has both a Python adapter for configuration and a C++ storage implementation for data operations.

```mermaid
graph TB
    subgraph "Python Layer"
        Arctic["Arctic Class"]
        Adapters["Library Adapters"]
        S3Adapter["S3LibraryAdapter"]
        LMDBAdapter["LMDBLibraryAdapter"]
        AzureAdapter["AzureLibraryAdapter"]
        MongoAdapter["MongoLibraryAdapter"]
        MemoryAdapter["InMemoryLibraryAdapter"]
    end
    
    subgraph "C++ Storage Layer"
        StorageBase["Storage (Base Class)"]
        S3Storage["S3Storage"]
        LMDBStorage["LmdbStorage"]
        AzureStorage["AzureStorage"]
        MongoStorage["MongoStorage"]
        MemoryStorage["MemoryStorage"]
        NFSStorage["NfsBackedStorage"]
    end
    
    subgraph "Storage Backends"
        S3Backend["Amazon S3 / MinIO"]
        LMDBBackend["LMDB Database"]
        AzureBackend["Azure Blob Storage"]
        MongoBackend["MongoDB"]
        MemoryBackend["In-Memory"]
    end
    
    Arctic --> Adapters
    Adapters --> S3Adapter
    Adapters --> LMDBAdapter
    Adapters --> AzureAdapter
    Adapters --> MongoAdapter
    Adapters --> MemoryAdapter
    
    S3Adapter --> S3Storage
    LMDBAdapter --> LMDBStorage
    AzureAdapter --> AzureStorage
    MongoAdapter --> MongoStorage
    MemoryAdapter --> MemoryStorage
    
    S3Storage --> S3Backend
    S3Storage --> NFSStorage
    LMDBStorage --> LMDBBackend
    AzureStorage --> AzureBackend
    MongoStorage --> MongoBackend
    MemoryStorage --> MemoryBackend
```

Sources: [python/arcticdb/arctic.py:36-43](), [cpp/arcticdb/storage/storage.hpp:64-187]()

## URI-Based Routing

The `Arctic` class automatically selects the appropriate storage backend based on the URI scheme provided during initialization. Each adapter declares support for specific URI patterns through the `supports_uri` static method.

```mermaid
graph LR
    subgraph "URI Schemes"
        S3URI["s3://endpoint:bucket"]
        S3SURI["s3s://endpoint:bucket"]
        LMDBURI["lmdb:///path/to/db"]
        AzureURI["azure://config_string"]
        MongoURI["mongodb://host/db"]
        MemURI["mem://"]
    end
    
    subgraph "Adapter Selection"
        URIParser["URI Pattern Matching"]
        AdapterList["_LIBRARY_ADAPTERS"]
    end
    
    subgraph "Selected Adapters"
        S3Sel["S3LibraryAdapter"]
        LMDBSel["LMDBLibraryAdapter"] 
        AzureSel["AzureLibraryAdapter"]
        MongoSel["MongoLibraryAdapter"]
        MemSel["InMemoryLibraryAdapter"]
    end
    
    S3URI --> URIParser
    S3SURI --> URIParser
    LMDBURI --> URIParser
    AzureURI --> URIParser
    MongoURI --> URIParser
    MemURI --> URIParser
    
    URIParser --> AdapterList
    AdapterList --> S3Sel
    AdapterList --> LMDBSel
    AdapterList --> AzureSel
    AdapterList --> MongoSel
    AdapterList --> MemSel
```

The routing logic iterates through the `_LIBRARY_ADAPTERS` list until it finds an adapter that supports the given URI:

| URI Scheme | Adapter Class | Storage Backend |
|------------|---------------|-----------------|
| `s3://`, `s3s://` | `S3LibraryAdapter` | Amazon S3, MinIO, compatible object stores |
| `lmdb://` | `LMDBLibraryAdapter` | LMDB embedded database |
| `azure://` | `AzureLibraryAdapter` | Azure Blob Storage |
| `mongodb://`, `mongodb+srv://` | `MongoLibraryAdapter` | MongoDB |
| `mem://` | `InMemoryLibraryAdapter` | In-memory storage |

Sources: [python/arcticdb/arctic.py:78-86](), [python/arcticdb/adapters/s3_library_adapter.py:71-73](), [python/arcticdb/adapters/lmdb_library_adapter.py:110-112]()

## Available Storage Backends

### S3 Storage

The S3 storage backend provides compatibility with Amazon S3 and S3-compatible object stores like MinIO. It supports both standard S3 and NFS-backed layouts for improved performance with certain storage systems.

**Key Components:**
- `S3LibraryAdapter` - Python adapter handling URI parsing and configuration
- `S3Storage` - C++ storage implementation  
- `S3ClientInterface` - Abstraction for AWS SDK operations
- `NfsBackedStorage` - Alternative layout with directory sharding

**Configuration Options:**
- Authentication: AWS credentials, STS tokens, or credential provider chains
- Network: HTTPS/HTTP, proxy configuration, SSL certificates
- Performance: Connection pooling, timeouts, virtual addressing
- Layout: Standard S3 vs NFS-backed with directory sharding

```mermaid
graph TB
    subgraph "S3 Storage Components"
        S3Adapter["S3LibraryAdapter"]
        S3Storage["S3Storage"] 
        S3Client["S3ClientInterface"]
        S3Real["S3ClientImpl"]
        S3Mock["MockS3Client"]
        S3Wrapper["S3ClientTestWrapper"]
    end
    
    subgraph "NFS Variant"
        NFSStorage["NfsBackedStorage"]
        NFSBucketizer["NfsBucketizer"]
    end
    
    subgraph "AWS SDK"
        AWSSDK["AWS C++ SDK"]
        S3Service["S3 Service"]
    end
    
    S3Adapter --> S3Storage
    S3Storage --> S3Client
    S3Client --> S3Real
    S3Client --> S3Mock
    S3Client --> S3Wrapper
    S3Real --> AWSSDK
    AWSSDK --> S3Service
    
    S3Adapter --> NFSStorage
    NFSStorage --> NFSBucketizer
```

Sources: [python/arcticdb/adapters/s3_library_adapter.py:68-126](), [cpp/arcticdb/storage/s3/s3_storage.hpp:36-108](), [cpp/arcticdb/storage/s3/nfs_backed_storage.hpp:27-84]()

### LMDB Storage

LMDB (Lightning Memory-Mapped Database) provides high-performance local storage using memory-mapped files. It offers ACID transactions and is particularly suitable for development and single-machine deployments.

**Key Features:**
- Memory-mapped file access for high performance
- ACID transactions with automatic rollback on failure
- Configurable database size limits
- Cross-platform support with OS-specific optimizations

**Configuration:**
- `map_size` - Maximum database size (critical on Windows)
- Path validation for filesystem compatibility
- Multi-process access warnings

Sources: [python/arcticdb/adapters/lmdb_library_adapter.py:101-174](), [cpp/arcticdb/storage/lmdb/lmdb_storage.hpp:27-98](), [cpp/arcticdb/storage/lmdb/lmdb_storage.cpp:388-455]()

### Azure Storage

Azure Blob Storage integration provides cloud storage on Microsoft Azure. The adapter handles Azure-specific authentication and configuration through connection strings.

**Configuration Elements:**
- Connection strings with account keys or SAS tokens
- Container and blob endpoint specification
- SSL certificate configuration (Linux only)
- Path prefix support for namespace isolation

Sources: [python/arcticdb/adapters/azure_library_adapter.py:37-151](), [cpp/arcticdb/storage/python_bindings.cpp:137-141]()

### MongoDB Storage

MongoDB storage uses collections to store ArcticDB segments as documents. This backend is suitable for distributed deployments where MongoDB infrastructure is already available.

**URI Format:**
- Standard MongoDB connection strings
- Support for replica sets and authentication
- Automatic endpoint parsing from connection string

Sources: [python/arcticdb/adapters/mongo_library_adapter.py:27-68]()

### In-Memory Storage

In-memory storage keeps all data in RAM, providing the fastest access but with no persistence. This backend is primarily used for testing and temporary data processing.

**Characteristics:**
- No configuration required beyond `mem://` URI
- Data lost when process terminates
- Fastest performance for temporary workloads

Sources: [python/arcticdb/adapters/in_memory_library_adapter.py:18-52]()

### NFS-Backed Storage

NFS-backed storage is a specialized variant of S3 storage that uses directory-based sharding to improve performance on network filesystems. It encodes object IDs and uses hash-based bucketing to distribute load.

**Key Features:**
- Directory sharding based on content hashes
- Object ID encoding for filesystem compatibility  
- Compatible with S3 API while optimizing for NFS performance

Sources: [cpp/arcticdb/storage/s3/nfs_backed_storage.cpp:120-151](), [cpp/arcticdb/storage/s3/nfs_backed_storage.hpp:110-113]()

## Storage Abstraction Layer

The C++ storage abstraction defines a common interface that all storage backends implement. This enables uniform data operations regardless of the underlying storage technology.

```mermaid
graph TB
    subgraph "Storage Interface"
        StorageBase["Storage (Abstract Base)"]
        AsyncStorageBase["AsyncStorage (Abstract Base)"]
    end
    
    subgraph "Core Operations"
        WriteOps["write(), update(), write_if_none()"]
        ReadOps["read(), do_read()"]
        RemoveOps["remove(), do_remove()"]
        IterateOps["iterate_type(), key_exists()"]
    end
    
    subgraph "Storage Features"
        AtomicWrites["supports_atomic_writes()"]
        PrefixMatch["supports_prefix_matching()"]
        FastDelete["fast_delete()"]
        ObjectSizes["supports_object_size_calculation()"]
    end
    
    subgraph "Implementations"
        Implementations["S3Storage, LmdbStorage,<br/>AzureStorage, MongoStorage,<br/>MemoryStorage, NfsBackedStorage"]
    end
    
    StorageBase --> WriteOps
    StorageBase --> ReadOps
    StorageBase --> RemoveOps
    StorageBase --> IterateOps
    
    StorageBase --> AtomicWrites
    StorageBase --> PrefixMatch
    StorageBase --> FastDelete
    StorageBase --> ObjectSizes
    
    StorageBase --> Implementations
    AsyncStorageBase --> Implementations
```

**Key Capabilities by Backend:**

| Feature | S3 | LMDB | Azure | MongoDB | Memory | NFS-Backed |
|---------|----|----- |-------|---------|--------|------------|
| Atomic Writes | Yes* | No | Yes* | Yes* | No | Yes* |
| Prefix Matching | Yes | No | Yes | Yes | Yes | Yes |
| Fast Delete | No | Yes | No | No | Yes | No |
| Object Sizes | Yes | No | Yes | Yes | No | Yes |
| Async API | Yes | No | Yes | Yes | No | No |

*Requires runtime testing to verify support

Sources: [cpp/arcticdb/storage/storage.hpp:54-267](), [cpp/arcticdb/storage/s3/s3_storage.hpp:80-90](), [cpp/arcticdb/storage/lmdb/lmdb_storage.hpp:55-71]()

## Configuration and Initialization

Storage backends are configured through a two-stage process: Python adapters handle URI parsing and configuration generation, while C++ storage objects are created with the resulting configuration.

```mermaid
sequenceDiagram
    participant User
    participant Arctic
    participant Adapter
    participant LibraryManager
    participant Storage
    
    User->>Arctic: Arctic(uri)
    Arctic->>Arctic: Select adapter by URI
    Arctic->>Adapter: Create adapter
    Arctic->>LibraryManager: Create LibraryManager
    
    User->>Arctic: get_library(name)
    Arctic->>LibraryManager: get_library()
    LibraryManager->>Adapter: get_storage_override()
    LibraryManager->>Storage: Create C++ storage
    Storage-->>Arctic: Library instance
```

**Configuration Flow:**
1. URI parsing extracts connection parameters and options
2. Adapter creates environment configuration for library
3. `LibraryManager` coordinates between Python and C++ layers
4. Storage override provides runtime configuration
5. C++ storage objects are instantiated with final configuration

Sources: [python/arcticdb/arctic.py:93-107](), [python/arcticdb/adapters/arctic_library_adapter.py:71-85](), [cpp/arcticdb/storage/python_bindings.cpp:322-375]()

---

# Page: Async Storage

# Async Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/async/async_store.hpp](cpp/arcticdb/async/async_store.hpp)
- [cpp/arcticdb/async/tasks.hpp](cpp/arcticdb/async/tasks.hpp)
- [cpp/arcticdb/storage/library.hpp](cpp/arcticdb/storage/library.hpp)
- [cpp/arcticdb/storage/storages.hpp](cpp/arcticdb/storage/storages.hpp)
- [cpp/arcticdb/storage/test/in_memory_store.hpp](cpp/arcticdb/storage/test/in_memory_store.hpp)
- [cpp/arcticdb/stream/stream_sink.hpp](cpp/arcticdb/stream/stream_sink.hpp)
- [cpp/arcticdb/stream/stream_source.hpp](cpp/arcticdb/stream/stream_source.hpp)

</details>



This document covers ArcticDB's asynchronous storage system, which provides non-blocking I/O operations and parallel task execution for data storage operations. The async storage layer sits between the core database engine and physical storage backends, enabling high-throughput concurrent operations through task-based processing and future-based result handling.

For information about the underlying storage backends (S3, LMDB, Azure, etc.), see [Storage Backends](#4.1). For details about the synchronous storage interfaces, see [Storage System](#4).

## Architecture Overview

The async storage system is built around the `AsyncStore` class, which wraps synchronous storage operations in asynchronous tasks. It uses Facebook's Folly library for futures and provides a task-based execution model for parallel processing.

### High-Level Async Storage Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        VersionStore["Version Store Engine"]
        LibraryAPI["Library API"]
    end
    
    subgraph "Async Storage Layer"
        AsyncStore["AsyncStore&lt;ClockType&gt;"]
        TaskScheduler["Task Scheduler"]
        CPUExecutor["CPU Executor"]
        IOExecutor["IO Executor"]
    end
    
    subgraph "Task Types"
        EncodeTasks["Encode Tasks<br/>EncodeAtomTask<br/>EncodeSegmentTask<br/>EncodeRefTask"]
        IOTasks["I/O Tasks<br/>WriteSegmentTask<br/>ReadCompressedTask<br/>RemoveTask"]
        ProcessingTasks["Processing Tasks<br/>DecodeSegmentTask<br/>UpdateSegmentTask<br/>CopyCompressedTask"]
    end
    
    subgraph "Storage Backend"
        Library["storage::Library"]
        Storages["Physical Storages"]
    end
    
    subgraph "Future Chain Processing"
        FutureChains["Folly Future Chains"]
        Continuations["Task Continuations"]
        BatchOps["Batch Operations"]
    end
    
    VersionStore --> AsyncStore
    LibraryAPI --> AsyncStore
    AsyncStore --> TaskScheduler
    TaskScheduler --> CPUExecutor
    TaskScheduler --> IOExecutor
    
    CPUExecutor --> EncodeTasks
    IOExecutor --> IOTasks
    CPUExecutor --> ProcessingTasks
    
    EncodeTasks --> FutureChains
    IOTasks --> FutureChains
    ProcessingTasks --> FutureChains
    
    FutureChains --> Continuations
    FutureChains --> BatchOps
    
    AsyncStore --> Library
    Library --> Storages
```

Sources: [cpp/arcticdb/async/async_store.hpp:45-464](), [cpp/arcticdb/async/task_scheduler.hpp:10](), [cpp/arcticdb/async/tasks.hpp:32-693]()

## Core Components

### AsyncStore Class

The `AsyncStore` class is the primary interface for asynchronous storage operations. It inherits from `Store` and provides async versions of all storage methods.

```mermaid
graph TB
    subgraph "AsyncStore&lt;ClockType&gt;"
        WriteOps["Write Operations<br/>write()<br/>write_sync()<br/>write_compressed()"]
        ReadOps["Read Operations<br/>read()<br/>read_sync()<br/>read_compressed()"]
        BatchOps["Batch Operations<br/>batch_write_compressed()<br/>batch_read_compressed()<br/>batch_key_exists()"]
        UpdateOps["Update Operations<br/>update()<br/>remove_key()<br/>copy()"]
    end
    
    subgraph "Core Dependencies"
        Library["storage::Library"]
        Codec["VariantCodec"]
        Clock["ClockType"]
    end
    
    subgraph "Execution Model"
        CPUTasks["CPU Tasks<br/>Encoding/Decoding"]
        IOTasks["I/O Tasks<br/>Network/Disk Operations"]
        Futures["folly::Future&lt;T&gt;<br/>Result Handling"]
    end
    
    WriteOps --> CPUTasks
    ReadOps --> IOTasks
    BatchOps --> IOTasks
    UpdateOps --> CPUTasks
    
    CPUTasks --> Futures
    IOTasks --> Futures
    
    AsyncStore --> Library
    AsyncStore --> Codec
    AsyncStore --> Clock
```

Sources: [cpp/arcticdb/async/async_store.hpp:52-464]()

### Task System

The async storage system uses a comprehensive set of task types for different operations:

#### Encoding Tasks
- `EncodeAtomTask`: Encodes `SegmentInMemory` into compressed atom keys
- `EncodeSegmentTask`: Encodes segments for existing variant keys  
- `EncodeRefTask`: Encodes reference key segments

#### I/O Tasks
- `WriteSegmentTask`: Writes encoded segments to storage
- `WriteCompressedTask`: Writes pre-compressed key-segment pairs
- `ReadCompressedTask`: Reads compressed data with continuation functions
- `RemoveTask`: Removes keys from storage

#### Processing Tasks
- `DecodeSegmentTask`: Decodes compressed segments to `SegmentInMemory`
- `DecodeSliceTask`: Decodes specific slices of segments
- `UpdateSegmentTask`: Updates existing segments
- `CopyCompressedTask`: Copies segments between storage locations

Sources: [cpp/arcticdb/async/tasks.hpp:38-693]()

## Task Execution Flow

The async storage system follows a pipeline model where operations are broken into discrete tasks that can be executed in parallel.

### Async Write Operation Flow

```mermaid
graph TB
    UserData["User Segment Data<br/>SegmentInMemory"]
    
    subgraph "CPU Executor Tasks"
        EncodeTask["EncodeAtomTask<br/>Compression & Key Generation"]
        EncodedData["storage::KeySegmentPair<br/>Compressed Data + Key"]
    end
    
    subgraph "I/O Executor Tasks" 
        WriteTask["WriteSegmentTask<br/>Storage Write Operation"]
        Result["folly::Future&lt;VariantKey&gt;<br/>Operation Result"]
    end
    
    subgraph "Storage Layer"
        Library["storage::Library<br/>Physical Storage Interface"]
    end
    
    UserData --> EncodeTask
    EncodeTask --> EncodedData
    EncodedData --> WriteTask
    WriteTask --> Library
    WriteTask --> Result
    
    style UserData fill:#e3f2fd
    style Result fill:#e8f5e8
```

Sources: [cpp/arcticdb/async/async_store.hpp:74-98](), [cpp/arcticdb/async/tasks.hpp:38-105](), [cpp/arcticdb/async/tasks.hpp:172-187]()

### Async Read Operation Flow

```mermaid
graph TB
    ReadRequest["Read Request<br/>VariantKey + ReadKeyOpts"]
    
    subgraph "I/O Tasks"
        ReadCompressed["ReadCompressedTask<br/>Fetch from Storage"]
        Continuation["ReadContinuation<br/>Processing Function"]
    end
    
    subgraph "Processing Tasks"
        DecodeTask["DecodeSegmentTask<br/>Decompression"]
        ProcessedData["SegmentInMemory<br/>Decoded Data"]
    end
    
    subgraph "Result Chain"
        FutureResult["folly::Future&lt;VariantKey, SegmentInMemory&gt;"]
    end
    
    ReadRequest --> ReadCompressed
    ReadCompressed --> Continuation
    Continuation --> DecodeTask
    DecodeTask --> ProcessedData
    ProcessedData --> FutureResult
```

Sources: [cpp/arcticdb/async/async_store.hpp:34-42](), [cpp/arcticdb/async/async_store.hpp:273-277](), [cpp/arcticdb/async/tasks.hpp:244-268]()

## Integration with Storage Backends

The `AsyncStore` delegates actual storage operations to a `storage::Library` instance, which provides access to the configured storage backends.

### Storage Integration Architecture

```mermaid
graph TB
    subgraph "Async Layer"
        AsyncStore["AsyncStore"]
        Tasks["Async Tasks"]
    end
    
    subgraph "Storage Abstraction"
        Library["storage::Library"]
        Storages["storage::Storages"]
    end
    
    subgraph "Backend Implementations"  
        S3["S3Storage"]
        LMDB["LMDBStorage"] 
        Azure["AzureStorage"]
        Memory["InMemoryStore"]
    end
    
    subgraph "Configuration"
        Codec["VariantCodec<br/>Encoding Settings"]
        Config["LibraryConfig<br/>Storage Settings"]
    end
    
    AsyncStore --> Tasks
    Tasks --> Library
    Library --> Storages
    Storages --> S3
    Storages --> LMDB
    Storages --> Azure
    Storages --> Memory
    
    AsyncStore --> Codec
    Library --> Config
```

Sources: [cpp/arcticdb/async/async_store.hpp:54-62](), [cpp/arcticdb/storage/library.hpp:36-214](), [cpp/arcticdb/storage/storages.hpp:32-276]()

## Batch Operations

The async storage system provides efficient batch processing capabilities for handling multiple operations concurrently.

### Batch Processing Features

| Operation | Method | Description |
|-----------|--------|-------------|
| Batch Write | `batch_write_compressed()` | Writes multiple compressed segments |
| Batch Read | `batch_read_compressed()` | Reads multiple keys with continuations |
| Batch Read Uncompressed | `batch_read_uncompressed()` | Reads and decodes multiple segments |
| Batch Key Exists | `batch_key_exists()` | Checks existence of multiple keys |
| Batch Remove | `remove_keys()` / `remove_keys_sync()` | Removes multiple keys |

### Batch Read with Continuations

```mermaid
graph TB
    KeyList["std::vector&lt;VariantKey&gt;<br/>Keys to Read"]
    ContinuationList["std::vector&lt;ReadContinuation&gt;<br/>Processing Functions"]
    
    subgraph "Batch Processing"
        WindowOp["folly::window()<br/>Controlled Concurrency"]
        ParallelReads["Parallel Read Operations"]
    end
    
    subgraph "Result Processing"
        FutureVector["std::vector&lt;folly::Future&lt;VariantKey&gt;&gt;<br/>Async Results"]
        Completion["Batch Completion"]
    end
    
    KeyList --> WindowOp
    ContinuationList --> WindowOp
    WindowOp --> ParallelReads
    ParallelReads --> FutureVector
    FutureVector --> Completion
```

Sources: [cpp/arcticdb/async/async_store.hpp:385-393](), [cpp/arcticdb/async/async_store.hpp:395-409]()

## Deduplication Support

The async storage system includes built-in deduplication capabilities through the `DeDupMap` functionality.

### Async Write with Deduplication

```mermaid
graph TB
    InputFuture["folly::Future&lt;PartialKey, SegmentInMemory, FrameSlice&gt;"]
    
    subgraph "Encoding Stage"
        EncodeTask["EncodeAtomTask<br/>Create KeySegmentPair"]
        EncodedData["storage::KeySegmentPair"]
    end
    
    subgraph "Deduplication Stage"
        DedupLookup["lookup_match_in_dedup_map()<br/>Check for Existing Data"]
        DedupResult["DeDupLookupResult<br/>ExistingObject | NewObject"]
    end
    
    subgraph "Write Decision"
        NewWrite["Write New Object<br/>lib-&gt;write()"]
        ExistingRef["Use Existing Reference<br/>Return Existing Key"]
    end
    
    subgraph "Result"
        SliceAndKey["SliceAndKey<br/>Final Result"]
    end
    
    InputFuture --> EncodeTask
    EncodeTask --> EncodedData
    EncodedData --> DedupLookup
    DedupLookup --> DedupResult
    
    DedupResult --> NewWrite
    DedupResult --> ExistingRef
    
    NewWrite --> SliceAndKey
    ExistingRef --> SliceAndKey
```

Sources: [cpp/arcticdb/async/async_store.hpp:421-449](), [cpp/arcticdb/async/async_store.hpp:30-32]()

## Error Handling and Reliability

The async storage system provides comprehensive error handling through futures and includes failure simulation capabilities for testing.

### Error Handling Mechanisms

- **Future-based Error Propagation**: Errors are captured in `folly::Try<T>` objects and propagated through future chains
- **Storage Failure Simulation**: Configurable failure injection for testing reliability
- **Retry Logic**: Some operations support automatic retry on failure
- **Graceful Degradation**: Key-not-found errors are handled gracefully in batch operations

### Semaphore-based Flow Control

```mermaid
graph TB
    WriteRequest["Write Request<br/>PartialKey + SegmentInMemory"]
    Semaphore["folly::NativeSemaphore<br/>Concurrency Control"]
    
    subgraph "Flow Control"
        Wait["semaphore-&gt;wait()<br/>Acquire Permit"]
        Process["Execute Write Operation"]
        Release["semaphore-&gt;post()<br/>Release Permit"]
    end
    
    subgraph "Error Handling"
        TryResult["folly::Try&lt;VariantKey&gt;<br/>Result or Exception"]
        ErrorCheck["keyTry.throwUnlessValue()<br/>Error Propagation"]
    end
    
    WriteRequest --> Semaphore
    Semaphore --> Wait
    Wait --> Process
    Process --> TryResult
    TryResult --> ErrorCheck
    ErrorCheck --> Release
```

Sources: [cpp/arcticdb/async/async_store.hpp:116-126](), [cpp/arcticdb/async/async_store.hpp:451-453]()

---

# Page: Python Interface

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/python/python_module.cpp](cpp/arcticdb/python/python_module.cpp)
- [cpp/arcticdb/storage/failure_simulation.cpp](cpp/arcticdb/storage/failure_simulation.cpp)
- [cpp/arcticdb/storage/failure_simulation.hpp](cpp/arcticdb/storage/failure_simulation.hpp)
- [cpp/arcticdb/storage/python_bindings.cpp](cpp/arcticdb/storage/python_bindings.cpp)
- [cpp/arcticdb/storage/storage_override.hpp](cpp/arcticdb/storage/storage_override.hpp)
- [cpp/arcticdb/util/configs_map.cpp](cpp/arcticdb/util/configs_map.cpp)
- [cpp/arcticdb/util/configs_map.hpp](cpp/arcticdb/util/configs_map.hpp)
- [cpp/arcticdb/util/storage_lock.hpp](cpp/arcticdb/util/storage_lock.hpp)
- [cpp/arcticdb/util/test/test_storage_lock.cpp](cpp/arcticdb/util/test/test_storage_lock.cpp)
- [cpp/proto/arcticc/pb2/storage.proto](cpp/proto/arcticc/pb2/storage.proto)
- [python/arcticdb/adapters/arctic_library_adapter.py](python/arcticdb/adapters/arctic_library_adapter.py)
- [python/arcticdb/adapters/azure_library_adapter.py](python/arcticdb/adapters/azure_library_adapter.py)
- [python/arcticdb/adapters/in_memory_library_adapter.py](python/arcticdb/adapters/in_memory_library_adapter.py)
- [python/arcticdb/adapters/lmdb_library_adapter.py](python/arcticdb/adapters/lmdb_library_adapter.py)
- [python/arcticdb/adapters/mongo_library_adapter.py](python/arcticdb/adapters/mongo_library_adapter.py)
- [python/arcticdb/adapters/s3_library_adapter.py](python/arcticdb/adapters/s3_library_adapter.py)
- [python/arcticdb/arctic.py](python/arcticdb/arctic.py)
- [python/tests/scripts/test_update_storage.py](python/tests/scripts/test_update_storage.py)
- [python/tests/stress/arcticdb/version_store/test_stress_multicolumn.py](python/tests/stress/arcticdb/version_store/test_stress_multicolumn.py)

</details>



The Python Interface is the primary way users interact with ArcticDB's core functionality. It provides a Pythonic API that allows users to connect to storage backends, manage libraries, and perform data operations like reading, writing, and querying DataFrames. This document describes the architecture, components, and interactions within the Python layer of ArcticDB.

For information about specific Library operations, see [Library Class](#3.2). For details about the storage system that the Python interface communicates with, see [Storage System](#4).

## Architecture Overview

The Python Interface serves as a bridge between users and ArcticDB's C++ core functionality. It provides classes for storage connections, library management, and data operations while abstracting away the underlying complexity.

```mermaid
graph TD
    User["User Code"] --> Arctic["Arctic Class"]
    Arctic --> LibAdapter["Library Adapters"]
    Arctic --> LibMgr["Library Manager"]
    LibAdapter --> Storage["Storage Backends"]
    LibMgr --> Library["Library Class"]
    Library --> NVS["NativeVersionStore"]
    NVS --> CppCore["C++ Core"]
    CppCore --> Storage
    
    classDef userCode fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef pythonLayer fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef cppLayer fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef storageLayer fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class User userCode;
    class Arctic,LibAdapter,LibMgr,Library pythonLayer;
    class NVS,CppCore cppLayer;
    class Storage storageLayer;
```

Sources: [python/arcticdb/arctic.py:30-326](), [cpp/arcticdb/storage/python_bindings.cpp:109-398]()

## Core Components

### Arctic Class

The `Arctic` class serves as the main entry point to ArcticDB. It manages library creation, retrieval, and deletion, and establishes the connection to the specified storage backend.

```mermaid
classDiagram
    class Arctic {
        +__init__(uri, encoding_version)
        +get_library(name, create_if_missing, library_options)
        +create_library(name, library_options, enterprise_library_options)
        +delete_library(name)
        +has_library(name)
        +list_libraries()
        +get_uri()
        +modify_library_option(library, option, option_value)
        -_library_adapter
        -_library_manager
        -_uri
        -_encoding_version
    }
    
    class LibraryManager {
        +get_library()
        +write_library_config()
        +list_libraries()
        +has_library()
        +remove_library_config()
    }
    
    class ArcticLibraryAdapter {
        <<abstract>>
        +supports_uri()
        +add_library_to_env()
        +get_library_config()
        +get_storage_override()
    }
    
    Arctic *-- LibraryManager : has
    Arctic *-- ArcticLibraryAdapter : has
    
    ArcticLibraryAdapter <|-- S3LibraryAdapter
    ArcticLibraryAdapter <|-- AzureLibraryAdapter
    ArcticLibraryAdapter <|-- LMDBLibraryAdapter
    ArcticLibraryAdapter <|-- MongoLibraryAdapter
    ArcticLibraryAdapter <|-- InMemoryLibraryAdapter
    ArcticLibraryAdapter <|-- GCPXMLLibraryAdapter
```

The `Arctic` class is initialized with a URI that specifies the storage backend and connection parameters. It selects the appropriate adapter based on the URI scheme.

```python
# Example initialization
arctic = Arctic('s3://endpoint:bucket?region=us-east-1')
```

Key methods include:

- `get_library()`: Retrieves a library by name, optionally creating it if missing
- `create_library()`: Creates a new library
- `delete_library()`: Removes a library and its data
- `list_libraries()`: Returns all available libraries
- `modify_library_option()`: Changes configuration options for a library

Sources: [python/arcticdb/arctic.py:30-326]()

### Library Adapters

Library adapters translate between the generic ArcticDB interface and specific storage backend implementations. The adapters follow a common interface defined by the `ArcticLibraryAdapter` abstract base class.

| Adapter | URI Scheme | Purpose |
|---------|------------|---------|
| S3LibraryAdapter | s3:// or s3s:// | AWS S3 and compatible stores |
| AzureLibraryAdapter | azure:// | Azure Blob Storage |
| LMDBLibraryAdapter | lmdb:// | Local disk storage |
| MongoLibraryAdapter | mongodb:// | MongoDB storage |
| InMemoryLibraryAdapter | mem:// | In-memory storage (for testing) |
| GCPXMLLibraryAdapter | Not explicitly shown | Google Cloud Storage |

Each adapter is responsible for:

1. Parsing connection URIs
2. Configuring storage settings
3. Managing library configs in storage
4. Providing storage overrides for operations

Sources: [python/arcticdb/adapters/arctic_library_adapter.py:49-105](), [python/arcticdb/adapters/s3_library_adapter.py:68-310](), [python/arcticdb/adapters/lmdb_library_adapter.py:101-173](), [python/arcticdb/adapters/azure_library_adapter.py:37-161](), [python/arcticdb/adapters/mongo_library_adapter.py:27-67](), [python/arcticdb/adapters/in_memory_library_adapter.py:18-52]()

### Python Extensions

The Python Extensions component provides the bridge between Python and ArcticDB's C++ core through pybind11 bindings. The main module `arcticdb_ext` is defined in the C++ codebase and exposes various submodules and functionality.

#### Module Structure

The `arcticdb_ext` module is organized into several submodules:

| Submodule | Purpose | Key Classes |
|-----------|---------|-------------|
| storage | Storage system bindings | LibraryManager, StorageOverride, Library |
| version_store | Version store operations | NativeVersionStore bindings |
| exceptions | Exception hierarchy | ArcticException, StorageException, UserInputException |
| log | Logging configuration | LogLevel, LoggerId configuration |
| async | Asynchronous operations | Task scheduler bindings |
| codec | Data encoding/decoding | Compression and encoding utilities |

#### Exception Handling

The Python extensions provide a comprehensive exception hierarchy that maps C++ exceptions to Python:

```mermaid
classDiagram
    class ArcticException {
        <<base>>
    }
    class InternalException {
    }
    class StorageException {
    }
    class UserInputException {
    }
    class LMDBMapFullException {
    }
    class SchemaException {
    }
    class NormalizationException {
    }
    
    ArcticException <|-- InternalException
    ArcticException <|-- StorageException
    ArcticException <|-- UserInputException
    StorageException <|-- LMDBMapFullException
    ArcticException <|-- SchemaException
    ArcticException <|-- NormalizationException
```

#### Type Handler System

The extensions register type handlers for converting between Python and C++ types, supporting various output formats and data types including pandas DataFrames, numpy arrays, and Arrow data.

Sources: [cpp/arcticdb/python/python_module.cpp:321-384](), [cpp/arcticdb/python/python_module.cpp:195-262](), [cpp/arcticdb/python/python_module.cpp:307-319]()

### Library Manager

The `LibraryManager` class is the C++ component responsible for handling library configurations and instances. It's exposed to Python through bindings and is used by the `Arctic` class to manage libraries.

Key responsibilities:

1. Storing and retrieving library configurations
2. Creating library instances
3. Tracking open libraries
4. Managing library options

Sources: [cpp/arcticdb/storage/library_manager.cpp:83-271](), [cpp/arcticdb/storage/library_manager.hpp:35-75](), [cpp/arcticdb/storage/python_bindings.cpp:322-375]()

## Data Flow

Data flows through the ArcticDB Python Interface in distinct patterns for read and write operations.

### Write Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant LC as "Library"
    participant NVS as "NativeVersionStore"
    participant Norm as "Normalizer"
    participant LVE as "LocalVersionedEngine"
    participant VM as "VersionMap"
    participant AS as "AsyncStore"
    participant Store as "Storage Backend"
    
    User->>LC: write(symbol, data)
    LC->>NVS: write(symbol, data)
    NVS->>Norm: normalize(data)
    Norm-->>NVS: normalized_data
    NVS->>LVE: write(symbol, normalized_data)
    LVE->>VM: write_version()
    VM->>AS: write(keys, segments)
    AS->>Store: write_batch(data)
    Store-->>AS: confirm
    AS-->>VM: confirm
    VM-->>LVE: confirm
    LVE-->>NVS: confirm
    NVS-->>LC: version_info
    LC-->>User: version_info
```

Sources: [python/arcticdb/arctic.py:168-217](), [cpp/arcticdb/storage/python_bindings.cpp:322-375]()

### Read Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant LC as "Library"
    participant NVS as "NativeVersionStore"
    participant VM as "VersionMap"
    participant AS as "AsyncStore"
    participant Store as "Storage Backend"
    participant Norm as "Normalizer"
    
    User->>LC: read(symbol, as_of)
    LC->>NVS: read(symbol, as_of)
    NVS->>VM: get_version(symbol, as_of)
    VM-->>NVS: version_info
    NVS->>AS: read(keys)
    AS->>Store: read_batch(keys)
    Store-->>AS: segments
    AS-->>NVS: segments
    NVS->>Norm: denormalize(segments)
    Norm-->>NVS: dataframe
    NVS-->>LC: dataframe
    LC-->>User: dataframe
```

Sources: [python/arcticdb/arctic.py:115-167](), [cpp/arcticdb/storage/python_bindings.cpp:322-375]()

## Python-C++ Bridge

The Python Interface interacts with the C++ core through several bridging components.

```mermaid
graph TD
    subgraph "Python Layer"
        Arctic["Arctic Class"]
        Lib["Library Class"]
        NVS["NativeVersionStore"]
    end
    
    subgraph "Bridge Components"
        Bindings["Python Bindings"]
        LibMgr["LibraryManager"]
        PBUtil["Protobuf Utilities"]
    end
    
    subgraph "C++ Core"
        Library["Library (C++)"]
        AsyncStore["AsyncStore"]
        VersionMap["VersionMap"]
        Storage["Storage Implementations"]
    end
    
    Arctic --> NVS
    Lib --> NVS
    NVS --> Bindings
    Bindings --> LibMgr
    Bindings --> Library
    LibMgr --> Library
    Library --> AsyncStore
    Library --> VersionMap
    AsyncStore --> Storage
```

The key bridging components include:

1. **arcticdb_ext Module**: The main Python extension module created via pybind11
2. **NativeVersionStore**: The Python class that directly interfaces with C++ version store operations
3. **LibraryManager**: C++ class exposed to Python for managing library configurations and instances
4. **Storage Bindings**: Classes like `StorageOverride`, `S3Override`, `AzureOverride` for storage configuration
5. **Exception Translation**: Automatic translation between C++ and Python exceptions
6. **Type Handlers**: Registration system for converting between Python and C++ data types

Sources: [cpp/arcticdb/python/python_module.cpp:321-384](), [cpp/arcticdb/storage/python_bindings.cpp:109-398]()

## Storage Backend Configuration

The Python Interface supports multiple storage backends through a URI-based configuration. The URI format varies by backend:

| Storage Type | URI Format | Example |
|--------------|------------|---------|
| S3 | s3[s]://endpoint:bucket?options | s3://s3.amazonaws.com:mybucket?region=us-east-1&aws_auth=true |
| Azure | azure://connection_string | azure://BlobEndpoint=https://example.blob.core.windows.net;Container=container;SharedAccessSignature=sig |
| LMDB | lmdb://path?options | lmdb:///tmp/arcticdb?map_size=2GB |
| MongoDB | mongodb://connection_string | mongodb://localhost:27017/database |
| In-memory | mem:// | mem:// |

The URI is parsed by the appropriate adapter based on its scheme. Each adapter extracts relevant configuration parameters and uses them to configure the underlying storage.

Sources: [python/arcticdb/adapters/s3_library_adapter.py:68-310](), [python/arcticdb/adapters/azure_library_adapter.py:37-161](), [python/arcticdb/adapters/lmdb_library_adapter.py:101-174](), [python/arcticdb/adapters/mongo_library_adapter.py:27-68](), [python/arcticdb/adapters/in_memory_library_adapter.py:18-52]()

## Common Usage Patterns

Using the ArcticDB Python Interface typically follows these steps:

1. **Initialize an Arctic instance**:
   ```python
   import arcticdb as adb
   ac = adb.Arctic('s3://endpoint:bucket')
   ```

2. **Create or get a library**:
   ```python
   # Create a new library
   ac.create_library('mylib')
   # Or get existing (or create if missing)
   lib = ac.get_library('mylib', create_if_missing=True)
   ```

3. **Write data**:
   ```python
   import pandas as pd
   df = pd.DataFrame(...)
   lib.write('mysymbol', df)
   ```

4. **Read data**:
   ```python
   # Read latest version
   result = lib.read('mysymbol')
   # Read with filtering
   result = lib.read('mysymbol', date_range=(start_date, end_date), columns=['col1', 'col2'])
   ```

5. **Update or append data**:
   ```python
   # Update specific timespan
   lib.update('mysymbol', new_df)
   # Append to timeseries
   lib.append('mysymbol', append_df)
   ```

Sources: [python/arcticdb/arctic.py:49-326]()

## Summary

The Python Interface provides a user-friendly API for interacting with ArcticDB. It consists of several key components:

1. The `Arctic` class for managing storage connections and libraries
2. Library adapters for different storage backends
3. The `Library` class for data operations
4. Integration with the C++ core through NativeVersionStore and Python bindings

These components work together to provide a seamless experience for storing, retrieving, and manipulating large DataFrames backed by various storage technologies.

---

# Page: Arctic Class

# Arctic Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/storage/python_bindings.cpp](cpp/arcticdb/storage/python_bindings.cpp)
- [cpp/arcticdb/storage/storage_override.hpp](cpp/arcticdb/storage/storage_override.hpp)
- [python/arcticdb/adapters/arctic_library_adapter.py](python/arcticdb/adapters/arctic_library_adapter.py)
- [python/arcticdb/adapters/azure_library_adapter.py](python/arcticdb/adapters/azure_library_adapter.py)
- [python/arcticdb/adapters/in_memory_library_adapter.py](python/arcticdb/adapters/in_memory_library_adapter.py)
- [python/arcticdb/adapters/lmdb_library_adapter.py](python/arcticdb/adapters/lmdb_library_adapter.py)
- [python/arcticdb/adapters/mongo_library_adapter.py](python/arcticdb/adapters/mongo_library_adapter.py)
- [python/arcticdb/adapters/s3_library_adapter.py](python/arcticdb/adapters/s3_library_adapter.py)
- [python/arcticdb/arctic.py](python/arcticdb/arctic.py)
- [python/tests/scripts/test_update_storage.py](python/tests/scripts/test_update_storage.py)
- [python/tests/stress/arcticdb/version_store/test_stress_multicolumn.py](python/tests/stress/arcticdb/version_store/test_stress_multicolumn.py)

</details>



## Purpose and Scope

The Arctic class serves as the primary entry point and orchestrator for ArcticDB library management operations. It provides a unified interface for creating, accessing, and managing libraries across different storage backends through URI-based routing and adapter pattern implementation.

This document covers the Arctic class's role in URI parsing, storage adapter selection, library lifecycle management, and integration with the LibraryManager. For details on individual storage backend implementations, see [Library Adapters](#5.2). For information about the underlying C++ storage engine, see [Version Store Engine](#3.2).

## Architecture Overview

The Arctic class implements a factory pattern that routes storage operations to appropriate backend adapters based on URI scheme detection. It maintains a registry of supported storage adapters and delegates actual storage operations to the selected adapter and LibraryManager.

### Arctic Class System Architecture

```mermaid
graph TB
    subgraph "Arctic Class Layer"
        Arctic["Arctic Class"]
        URI_Parser["URI Parser"]
        Adapter_Registry["_LIBRARY_ADAPTERS Registry"]
    end
    
    subgraph "Storage Adapters"
        S3Adapter["S3LibraryAdapter"]
        LMDBAdapter["LMDBLibraryAdapter"] 
        AzureAdapter["AzureLibraryAdapter"]
        MongoAdapter["MongoLibraryAdapter"]
        InMemoryAdapter["InMemoryLibraryAdapter"]
        GCPXMLAdapter["GCPXMLLibraryAdapter"]
    end
    
    subgraph "Core Management"
        LibraryManager["LibraryManager"]
        NativeVersionStore["NativeVersionStore"]
        Library["Library (Python)"]
    end
    
    Arctic --> URI_Parser
    URI_Parser --> Adapter_Registry
    Adapter_Registry --> S3Adapter
    Adapter_Registry --> LMDBAdapter
    Adapter_Registry --> AzureAdapter
    Adapter_Registry --> MongoAdapter
    Adapter_Registry --> InMemoryAdapter
    Adapter_Registry --> GCPXMLAdapter
    
    Arctic --> LibraryManager
    LibraryManager --> NativeVersionStore
    Arctic --> Library
    
    S3Adapter --> LibraryManager
    LMDBAdapter --> LibraryManager
    AzureAdapter --> LibraryManager
```

Sources: [python/arcticdb/arctic.py:30-92](), [python/arcticdb/arctic.py:36-43]()

### Arctic Class Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Arctic
    participant URI_Parser as "URI Parser"
    participant Adapter as "Selected Adapter"
    participant LibraryManager
    
    User->>Arctic: "__init__(uri, encoding_version)"
    Arctic->>URI_Parser: "Check adapter compatibility"
    
    loop "For each adapter in _LIBRARY_ADAPTERS"
        URI_Parser->>Adapter: "supports_uri(uri)"
        Adapter-->>URI_Parser: "bool"
    end
    
    Arctic->>Adapter: "Initialize selected adapter"
    Adapter-->>Arctic: "ArcticLibraryAdapter instance"
    Arctic->>LibraryManager: "LibraryManager(config_library)"
    LibraryManager-->>Arctic: "LibraryManager instance"
```

Sources: [python/arcticdb/arctic.py:49-91](), [python/arcticdb/arctic.py:78-86]()

## URI Routing and Adapter Selection

The Arctic class implements URI-based routing to automatically select the appropriate storage backend. Each adapter registers support for specific URI schemes through the `supports_uri` static method.

### Supported URI Schemes and Adapters

| URI Scheme | Adapter Class | Example URI |
|------------|---------------|-------------|
| `s3://` or `s3s://` | `S3LibraryAdapter` | `s3://endpoint:bucket?region=us-east-1` |
| `lmdb://` | `LMDBLibraryAdapter` | `lmdb:///path/to/db?map_size=1GB` |
| `azure://` | `AzureLibraryAdapter` | `azure://Container=mycontainer;...` |
| `mongodb://` or `mongodb+srv://` | `MongoLibraryAdapter` | `mongodb://localhost:27017/mydb` |
| `mem://` | `InMemoryLibraryAdapter` | `mem://` |

### URI Processing Flow

```mermaid
graph TB
    URI_Input["URI Input"]
    
    subgraph "Adapter Selection Logic"
        URI_Check{"Check URI scheme"}
        S3_Check["supports_uri('s3://')"]
        LMDB_Check["supports_uri('lmdb://')"]
        Azure_Check["supports_uri('azure://')"]
        Mongo_Check["supports_uri('mongodb://')"]
        Memory_Check["supports_uri('mem://')"]
        GCPXML_Check["supports_uri('s3://')"]
    end
    
    subgraph "Adapter Instantiation"
        Selected_Adapter["Selected Adapter Class"]
        Config_Library["config_library property"]
        Storage_Override["get_storage_override()"]
    end
    
    URI_Input --> URI_Check
    URI_Check --> S3_Check
    URI_Check --> LMDB_Check  
    URI_Check --> Azure_Check
    URI_Check --> Mongo_Check
    URI_Check --> Memory_Check
    URI_Check --> GCPXML_Check
    
    S3_Check --> Selected_Adapter
    LMDB_Check --> Selected_Adapter
    Azure_Check --> Selected_Adapter
    Mongo_Check --> Selected_Adapter
    Memory_Check --> Selected_Adapter
    GCPXML_Check --> Selected_Adapter
    
    Selected_Adapter --> Config_Library
    Selected_Adapter --> Storage_Override
```

Sources: [python/arcticdb/arctic.py:78-86](), [python/arcticdb/adapters/s3_library_adapter.py:72-73](), [python/arcticdb/adapters/lmdb_library_adapter.py:111-112](), [python/arcticdb/adapters/azure_library_adapter.py:41-42]()

## Library Management Operations

The Arctic class provides high-level library management operations that delegate to the underlying LibraryManager and selected storage adapter. These operations include library creation, retrieval, deletion, and listing.

### Library Lifecycle Operations

```mermaid
graph TB
    subgraph "Arctic API Methods"
        GetLibrary["get_library(name)"]
        CreateLibrary["create_library(name, options)"]
        DeleteLibrary["delete_library(name)"]
        HasLibrary["has_library(name)"]
        ListLibraries["list_libraries()"]
    end
    
    subgraph "Internal Components"
        LibraryManager["LibraryManager"]
        Adapter["ArcticLibraryAdapter"]
        NativeVersionStore["NativeVersionStore"]
    end
    
    subgraph "Storage Layer"
        ConfigLibrary["config_library"]
        StorageBackend["Storage Backend"]
    end
    
    GetLibrary --> LibraryManager
    CreateLibrary --> Adapter
    DeleteLibrary --> LibraryManager
    HasLibrary --> LibraryManager
    ListLibraries --> LibraryManager
    
    LibraryManager --> NativeVersionStore
    Adapter --> ConfigLibrary
    ConfigLibrary --> StorageBackend
    
    CreateLibrary --> LibraryManager
```

Sources: [python/arcticdb/arctic.py:115-167](), [python/arcticdb/arctic.py:168-217](), [python/arcticdb/arctic.py:219-238]()

### Library Access Pattern

```mermaid
sequenceDiagram
    participant User
    participant Arctic
    participant LibraryManager
    participant Adapter
    participant NativeVersionStore as "NativeVersionStore"
    participant Library as "Library (Python)"
    
    User->>Arctic: "arctic['library_name']"
    Arctic->>Adapter: "get_name_for_library_manager(name)"
    Adapter-->>Arctic: "library_manager_name"
    Arctic->>LibraryManager: "has_library(lib_mgr_name)"
    LibraryManager-->>Arctic: "exists: bool"
    
    alt Library exists
        Arctic->>Adapter: "get_storage_override()"
        Adapter-->>Arctic: "StorageOverride"
        Arctic->>LibraryManager: "get_library(name, override)"
        LibraryManager-->>Arctic: "C++ Library"
        Arctic->>NativeVersionStore: "NativeVersionStore(library)"
        NativeVersionStore-->>Arctic: "NativeVersionStore instance"
        Arctic->>Library: "Library(repr, nvs)"
        Library-->>User: "Library instance"
    else Library not found
        Arctic-->>User: "LibraryNotFound exception"
    end
```

Sources: [python/arcticdb/arctic.py:93-107](), [python/arcticdb/arctic.py:154-166]()

## Storage Configuration and Overrides

The Arctic class manages storage configuration through adapter-specific overrides and the LibraryManager. Each adapter provides storage-specific configuration and credential handling through the StorageOverride mechanism.

### Storage Override System

```mermaid
graph TB
    subgraph "Arctic Class"
        Arctic["Arctic"]
        LibraryManager["LibraryManager"]
    end
    
    subgraph "Adapter Layer"
        ArcticLibraryAdapter["ArcticLibraryAdapter"]
        StorageOverride["get_storage_override()"]
        MaskingOverride["get_masking_override()"]
    end
    
    subgraph "Storage Override Types"
        S3Override["S3Override"]
        AzureOverride["AzureOverride"]
        LmdbOverride["LmdbOverride"]
        StorageOverrideClass["StorageOverride"]
    end
    
    subgraph "Configuration Operations"
        WriteConfig["write_library_config()"]
        GetConfig["get_library_config()"]
        ModifyOption["modify_library_option()"]
    end
    
    Arctic --> LibraryManager
    Arctic --> ArcticLibraryAdapter
    ArcticLibraryAdapter --> StorageOverride
    ArcticLibraryAdapter --> MaskingOverride
    
    StorageOverride --> S3Override
    StorageOverride --> AzureOverride  
    StorageOverride --> LmdbOverride
    StorageOverride --> StorageOverrideClass
    
    LibraryManager --> WriteConfig
    LibraryManager --> GetConfig
    LibraryManager --> ModifyOption
```

Sources: [python/arcticdb/arctic.py:98-103](), [python/arcticdb/adapters/arctic_library_adapter.py:91-96](), [cpp/arcticdb/storage/storage_override.hpp:230-254]()

## Integration with LibraryManager

The Arctic class serves as a high-level facade over the LibraryManager, providing Python-friendly APIs while delegating core library management operations to the C++ LibraryManager implementation.

### Arctic-LibraryManager Integration

```mermaid
graph TB
    subgraph "Arctic Class Methods"
        CreateLib["create_library()"]
        GetLib["get_library()"] 
        DeleteLib["delete_library()"]
        ListLibs["list_libraries()"]
        ModifyOption["modify_library_option()"]
    end
    
    subgraph "LibraryManager C++ API"
        WriteLibConfig["write_library_config()"]
        GetLibConfig["get_library_config()"]
        GetLibrary["get_library()"]
        HasLibrary["has_library()"]
        ListLibrariesCpp["list_libraries()"]
        ModifyLibOption["modify_library_option()"]
        RemoveLibConfig["remove_library_config()"]
        CleanupLib["cleanup_library_if_open()"]
    end
    
    subgraph "Configuration Management"
        LibraryOptions["LibraryOptions"]
        EnterpriseLibraryOptions["EnterpriseLibraryOptions"]
        LibraryConfig["LibraryConfig (C++)"]
    end
    
    CreateLib --> WriteLibConfig
    GetLib --> GetLibrary
    GetLib --> HasLibrary
    DeleteLib --> RemoveLibConfig
    DeleteLib --> CleanupLib
    ListLibs --> ListLibrariesCpp
    ModifyOption --> ModifyLibOption
    
    CreateLib --> LibraryOptions
    CreateLib --> EnterpriseLibraryOptions
    WriteLibConfig --> LibraryConfig
    GetLibConfig --> LibraryConfig
```

Sources: [python/arcticdb/arctic.py:168-217](), [python/arcticdb/arctic.py:288-325](), [cpp/arcticdb/storage/python_bindings.cpp:322-375]()

The Arctic class abstracts the complexity of multi-backend storage management while providing a consistent Python API for library operations. It handles URI parsing, adapter selection, configuration management, and coordinates with the underlying C++ LibraryManager to provide efficient storage operations across different backend types.

---

# Page: Library Adapters

# Library Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/storage/python_bindings.cpp](cpp/arcticdb/storage/python_bindings.cpp)
- [cpp/arcticdb/storage/storage_override.hpp](cpp/arcticdb/storage/storage_override.hpp)
- [python/arcticdb/adapters/arctic_library_adapter.py](python/arcticdb/adapters/arctic_library_adapter.py)
- [python/arcticdb/adapters/azure_library_adapter.py](python/arcticdb/adapters/azure_library_adapter.py)
- [python/arcticdb/adapters/in_memory_library_adapter.py](python/arcticdb/adapters/in_memory_library_adapter.py)
- [python/arcticdb/adapters/lmdb_library_adapter.py](python/arcticdb/adapters/lmdb_library_adapter.py)
- [python/arcticdb/adapters/mongo_library_adapter.py](python/arcticdb/adapters/mongo_library_adapter.py)
- [python/arcticdb/adapters/s3_library_adapter.py](python/arcticdb/adapters/s3_library_adapter.py)
- [python/arcticdb/arctic.py](python/arcticdb/arctic.py)
- [python/tests/scripts/test_update_storage.py](python/tests/scripts/test_update_storage.py)
- [python/tests/stress/arcticdb/version_store/test_stress_multicolumn.py](python/tests/stress/arcticdb/version_store/test_stress_multicolumn.py)

</details>



Library Adapters in ArcticDB serve as the bridge between the high-level `Arctic` class and the various storage backends (S3, Azure, LMDB, MongoDB, etc.). They provide a uniform interface that abstracts away the specifics of each storage backend, enabling a consistent API regardless of where data is stored.

For information about the Arctic class itself, see [Arctic Class](#5.1). For details about storage backends, see [Storage Backends](#4.1).

## Purpose and Role

Library adapters fulfill several key functions in ArcticDB's architecture:

1. Parse connection URIs to extract backend-specific parameters
2. Create and configure storage-specific library implementations
3. Manage storage connection details and handle authentication
4. Provide appropriate overrides and configurations for storage operations
5. Abstract away backend-specific details from the rest of the system

## Adapter Architecture

```mermaid
classDiagram
    class Arctic {
        +_LIBRARY_ADAPTERS: List
        +__init__(uri: str, encoding_version)
        +create_library(name: str)
        +get_library(name: str)
        +delete_library(name: str)
        +list_libraries() : List[str]
    }
    
    class ArcticLibraryAdapter {
        <<abstract>>
        +__init__(uri, encoding_version)
        +supports_uri(uri) : bool
        +config_library : Library
        +native_config()
        +get_library_config(name, library_options)
        +add_library_to_env(env_cfg, name)
        +get_storage_override() : StorageOverride
    }
    
    class S3LibraryAdapter {
        +REGEX: str
        +supports_uri(uri) : bool
        +__init__(uri, encoding_version)
        +config_library
        +get_storage_override() : StorageOverride
    }
    
    class LMDBLibraryAdapter {
        +REGEX: str
        +supports_uri(uri) : bool
        +__init__(uri, encoding_version)
        +config_library
        +get_storage_override() : StorageOverride
    }
    
    class AzureLibraryAdapter {
        +REGEX: str
        +supports_uri(uri) : bool
        +__init__(uri, encoding_version)
        +config_library
        +get_storage_override() : StorageOverride
    }
    
    class MongoLibraryAdapter {
        +supports_uri(uri) : bool
        +__init__(uri, encoding_version)
        +config_library
    }
    
    class InMemoryLibraryAdapter {
        +REGEX: str
        +supports_uri(uri) : bool
        +__init__(uri, encoding_version)
        +config_library
    }
    
    class LibraryManager {
        +write_library_config()
        +get_library()
        +has_library(path)
        +list_libraries()
    }
    
    Arctic o-- ArcticLibraryAdapter
    Arctic o-- LibraryManager
    ArcticLibraryAdapter <|-- S3LibraryAdapter
    ArcticLibraryAdapter <|-- LMDBLibraryAdapter
    ArcticLibraryAdapter <|-- AzureLibraryAdapter
    ArcticLibraryAdapter <|-- MongoLibraryAdapter
    ArcticLibraryAdapter <|-- InMemoryLibraryAdapter
```

Sources: [python/arcticdb/arctic.py:30-326](), [python/arcticdb/adapters/arctic_library_adapter.py:30-105](), [cpp/arcticdb/storage/library_manager.hpp:16-117]()

The `ArcticLibraryAdapter` abstract base class defines the interface that all concrete adapter implementations must follow. The `Arctic` class maintains a list of supported adapter classes and selects the appropriate one based on the URI provided during initialization.

## Adapter Registration and Selection

The `Arctic` class registers available library adapters and selects the appropriate one based on the URI:

```mermaid
flowchart TD
    A["Arctic.__init__(uri, encoding_version)"] --> B["Loop through _LIBRARY_ADAPTERS"]
    B --> C{"Adapter.supports_uri(uri)?"}
    C -->|Yes| D["Create adapter instance"]
    C -->|No| E["Try next adapter"]
    E --> C
    D --> F["Initialize LibraryManager with adapter.config_library"]
```

The adapter classes are registered in the `_LIBRARY_ADAPTERS` list in the `Arctic` class:

```python
_LIBRARY_ADAPTERS = [
    S3LibraryAdapter,
    GCPXMLLibraryAdapter,
    LMDBLibraryAdapter,
    AzureLibraryAdapter,
    MongoLibraryAdapter,
    InMemoryLibraryAdapter,
]
```

Sources: [python/arcticdb/arctic.py:36-43]()

## Available Adapter Implementations

ArcticDB provides several adapter implementations to support different storage backends:

### S3 Adapter

The S3 Adapter (`S3LibraryAdapter`) allows ArcticDB to use Amazon S3 or compatible services as a storage backend.

**URI format**: `s3://endpoint:bucket?param1=value1&param2=value2`

**Example**: `s3://s3.amazonaws.com:my-bucket?region=us-east-1&aws_auth=default`

**Key parameters**:
- `region`: AWS region
- `access`: Access key ID
- `secret`: Secret access key
- `aws_auth`: Authentication method (`default`, `sts`, or disabled)
- `path_prefix`: Prefix to use for all library paths
- `use_virtual_addressing`: Whether to use virtual addressing style

Sources: [python/arcticdb/adapters/s3_library_adapter.py:68-310]()

### LMDB Adapter

The LMDB Adapter (`LMDBLibraryAdapter`) uses the Lightning Memory-Mapped Database as a local storage backend.

**URI format**: `lmdb:///path/to/lmdb/directory?param1=value1`

**Example**: `lmdb:///tmp/arcticdb_data?map_size=10GB`

**Key parameters**:
- `map_size`: Maximum size of the database (e.g., "10GB", "500MB")

Sources: [python/arcticdb/adapters/lmdb_library_adapter.py:101-174]()

### Azure Adapter

The Azure Adapter (`AzureLibraryAdapter`) enables ArcticDB to use Azure Blob Storage as a backend.

**URI format**: `azure://param1=value1;param2=value2`

**Example**: `azure://BlobEndpoint=https://mystorageaccount.blob.core.windows.net;Container=mycontainer;SharedAccessSignature=sp=sig`

**Key parameters**:
- `Container`: Azure Blob container name
- `Path_prefix`: Prefix to use for all library paths
- `CA_cert_path`: Path to CA certificate file (Linux only)

Sources: [python/arcticdb/adapters/azure_library_adapter.py:37-161]()

### MongoDB Adapter

The MongoDB Adapter (`MongoLibraryAdapter`) allows using MongoDB as a storage backend.

**URI format**: `mongodb://host:port/database` or `mongodb+srv://host/database`

**Example**: `mongodb://localhost:27017/arcticdb`

Sources: [python/arcticdb/adapters/mongo_library_adapter.py:27-68]()

### In-Memory Adapter

The In-Memory Adapter (`InMemoryLibraryAdapter`) provides a non-persistent storage option, useful for testing or temporary data.

**URI format**: `mem://`

Sources: [python/arcticdb/adapters/in_memory_library_adapter.py:18-52]()

## Storage Overrides

Storage Overrides allow modifying storage configuration settings at runtime without changing the underlying configuration stored in the backend. Each adapter type provides its own override mechanism to handle backend-specific parameters.

```mermaid
classDiagram
    class StorageOverride {
        +set_s3_override(S3Override)
        +set_azure_override(AzureOverride)
        +set_lmdb_override(LmdbOverride)
        +set_gcpxml_override(GCPXMLOverride)
    }
    
    class S3Override {
        +credential_name : string
        +credential_key : string
        +endpoint : string
        +bucket_name : string
        +region : string
        +use_virtual_addressing : bool
        +ca_cert_path : string
        +ca_cert_dir : string
        +https : bool
        +ssl : bool
        +modify_storage_config()
    }
    
    class AzureOverride {
        +container_name : string
        +endpoint : string
        +ca_cert_path : string
        +ca_cert_dir : string
        +modify_storage_config()
    }
    
    class LmdbOverride {
        +path : string
        +map_size : uint64_t
        +modify_storage_config()
    }
    
    class GCPXMLOverride {
        +modify_storage_config()
    }
    
    StorageOverride *-- S3Override
    StorageOverride *-- AzureOverride
    StorageOverride *-- LmdbOverride
    StorageOverride *-- GCPXMLOverride
```

Sources: [cpp/arcticdb/storage/storage_override.hpp:1-256](), [cpp/arcticdb/storage/python_bindings.cpp:286-320]()

Library adapters use storage overrides in two main ways:

1. `get_storage_override()`: Returns a `StorageOverride` with the current connection parameters
2. `get_masking_override()`: Returns a `StorageOverride` that removes sensitive information (like credentials) when saving configurations

## Integration with LibraryManager

The `LibraryManager` is responsible for managing library instances and configurations. Library adapters interact with the `LibraryManager` to provide storage-specific behavior:

```mermaid
sequenceDiagram
    participant User
    participant Arctic
    participant Adapter as LibraryAdapter
    participant LibraryManager
    participant Storage as Storage Backend
    
    User->>Arctic: Arctic(uri)
    Arctic->>Arctic: Select appropriate adapter
    Arctic->>Adapter: Initialize with URI
    Arctic->>LibraryManager: Create with adapter.config_library
    
    User->>Arctic: create_library("my_lib")
    Arctic->>Adapter: get_library_config("my_lib", options)
    Adapter->>Adapter: Configure library with options
    Arctic->>LibraryManager: write_library_config(config)
    LibraryManager->>Storage: Store library config
    
    User->>Arctic: get_library("my_lib")
    Arctic->>LibraryManager: get_library("my_lib", adapter.get_storage_override())
    LibraryManager->>Storage: Retrieve library with override
    Storage-->>LibraryManager: Return library
    LibraryManager-->>Arctic: Return library
    Arctic-->>User: Return wrapped library
```

Sources: [python/arcticdb/arctic.py:92-107](), [cpp/arcticdb/storage/library_manager.cpp:83-271]()

## Native Storage Configuration

Some adapters provide additional native storage configurations through the `native_config()` method:

```python
def native_config(self):
    if self._test_only_is_nfs_layout:
        return None
    else:
        return NativeVariantStorage(
            NativeS3Settings(self._query_params.aws_auth, self._query_params.aws_profile, False)
        )
```

This allows for advanced configuration options that aren't exposed through the URI parameters. The `NativeVariantStorage` class is exposed to Python via bindings and can contain S3Settings or GCPXMLSettings.

Sources: [python/arcticdb/adapters/s3_library_adapter.py:117-123](), [cpp/arcticdb/storage/python_bindings.cpp:218-250]()

## Library Namespace Translation

Library adapters can optionally translate between user-facing library names and internal storage paths:

- `get_name_for_library_manager(user_facing_name)`: Translates user-provided library names to storage-specific formats
- `library_manager_names_to_user_facing(names)`: Converts storage-level library names back to user-friendly names

This allows adapters to implement specialized naming conventions or add prefixes/suffixes to library names without requiring users to know these details.

Sources: [python/arcticdb/adapters/arctic_library_adapter.py:98-104]()

## URI Parsing

Each adapter implements its own URI parsing logic to extract backend-specific parameters. For example, the S3 adapter parses the URI to extract the endpoint, bucket, and query parameters:

```mermaid
flowchart TD
    A["URI: s3://endpoint:bucket?params"] --> B["Match against REGEX"]
    B --> C["Extract endpoint"]
    B --> D["Extract bucket"]
    B --> E["Extract query string"]
    E --> F["Parse query parameters"]
    F --> G["Configure S3 connection"]
```

Sources: [python/arcticdb/adapters/s3_library_adapter.py:75-114](), [python/arcticdb/adapters/lmdb_library_adapter.py:111-125](), [python/arcticdb/adapters/azure_library_adapter.py:46-73]()

## Extending with New Adapters

To add support for a new storage backend, you would need to:

1. Create a new adapter class that inherits from `ArcticLibraryAdapter`
2. Implement the required methods, especially `supports_uri`, `config_library`, and `add_library_to_env`
3. Add the adapter class to the `_LIBRARY_ADAPTERS` list in the `Arctic` class
4. Implement any necessary storage override classes and native configuration

## Summary

Library Adapters form a critical part of ArcticDB's architecture, enabling it to work with a variety of storage backends while maintaining a consistent API. They handle the complexities of different storage systems and provide a uniform interface for the rest of the system.

The adapter pattern used in ArcticDB allows for easy extension to support new storage backends and provides flexibility in how libraries are configured and accessed. The combination of URI-based configuration, storage overrides, and native configurations gives users powerful control over their data storage while abstracting away the underlying details.

---

# Page: Python Extensions

# Python Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/codec/lz4.hpp](cpp/arcticdb/codec/lz4.hpp)
- [cpp/arcticdb/codec/segment.cpp](cpp/arcticdb/codec/segment.cpp)
- [cpp/arcticdb/codec/segment.hpp](cpp/arcticdb/codec/segment.hpp)
- [cpp/arcticdb/log/log.hpp](cpp/arcticdb/log/log.hpp)
- [cpp/arcticdb/python/python_module.cpp](cpp/arcticdb/python/python_module.cpp)
- [cpp/arcticdb/python/python_utils.hpp](cpp/arcticdb/python/python_utils.hpp)
- [cpp/arcticdb/storage/failure_simulation.cpp](cpp/arcticdb/storage/failure_simulation.cpp)
- [cpp/arcticdb/storage/failure_simulation.hpp](cpp/arcticdb/storage/failure_simulation.hpp)
- [cpp/arcticdb/util/configs_map.cpp](cpp/arcticdb/util/configs_map.cpp)
- [cpp/arcticdb/util/configs_map.hpp](cpp/arcticdb/util/configs_map.hpp)
- [cpp/arcticdb/util/dump_bytes.hpp](cpp/arcticdb/util/dump_bytes.hpp)
- [cpp/arcticdb/util/storage_lock.hpp](cpp/arcticdb/util/storage_lock.hpp)
- [cpp/arcticdb/util/test/test_storage_lock.cpp](cpp/arcticdb/util/test/test_storage_lock.cpp)
- [cpp/proto/arcticc/pb2/storage.proto](cpp/proto/arcticc/pb2/storage.proto)
- [pyproject.toml](pyproject.toml)
- [python/arcticc/pb2/__init__.py](python/arcticc/pb2/__init__.py)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document covers ArcticDB's Python extension module (`arcticdb_ext`) and the underlying C++/Python integration infrastructure. This includes the pybind11 bindings, build system, protocol buffer compilation, and the bridge between ArcticDB's C++ core and its Python API.

For information about the high-level Python API entry point, see [Arctic Class](#5.1). For details about storage-specific Python adapters, see [Library Adapters](#5.2).

## Extension Module Architecture

ArcticDB's Python extensions are implemented as a native C++ module called `arcticdb_ext` that exposes the core ArcticDB functionality to Python through pybind11 bindings. This module serves as the bridge between Python and the high-performance C++ implementation.

```mermaid
graph TB
    subgraph "Python Layer"
        PythonAPI["Python API<br/>arcticdb.Library<br/>arcticdb.Arctic"]
        PythonUtil["Python Utilities<br/>Normalization<br/>Type Conversion"]
    end
    
    subgraph "arcticdb_ext Module"
        MainModule["arcticdb_ext<br/>PYBIND11_MODULE"]
        Exceptions["exceptions<br/>Error Handling"]
        
        subgraph "Core Submodules"
            Async["async<br/>TaskScheduler Bindings"]
            Codec["codec<br/>Compression Bindings"]
            ColumnStore["column_store<br/>Buffer Bindings"]
            Storage["storage<br/>Storage Bindings"]
            Stream["stream<br/>Stream Bindings"]
            VersionStore["version_store<br/>Version Engine Bindings"]
        end
        
        subgraph "Support Modules"
            Toolbox["toolbox<br/>LibraryTool Bindings"]
            Utils["util<br/>Utility Bindings"]
            Log["log<br/>Logging Integration"]
            Instrumentation["instrumentation<br/>Remotery Integration"]
            Metrics["metrics<br/>Prometheus Integration"]
        end
    end
    
    subgraph "C++ Core"
        AsyncCore["async::TaskScheduler"]
        CodecCore["codec::*"]
        StorageCore["storage::*"]
        VersionCore["version_store::*"]
        UtilCore["util::*"]
    end
    
    PythonAPI --> MainModule
    PythonUtil --> MainModule
    
    MainModule --> Exceptions
    MainModule --> Async
    MainModule --> Codec
    MainModule --> ColumnStore
    MainModule --> Storage
    MainModule --> Stream
    MainModule --> VersionStore
    MainModule --> Toolbox
    MainModule --> Utils
    MainModule --> Log
    MainModule --> Instrumentation
    MainModule --> Metrics
    
    Async --> AsyncCore
    Codec --> CodecCore
    Storage --> StorageCore
    VersionStore --> VersionCore
    Utils --> UtilCore
```

Sources: [cpp/arcticdb/python/python_module.cpp:321-384]()

## Main Module Definition

The core `arcticdb_ext` module is defined using pybind11's `PYBIND11_MODULE` macro. This module initializes the entire Python extension and registers all submodules and bindings.

```mermaid
graph TB
    subgraph "Module Initialization"
        Entry["PYBIND11_MODULE(arcticdb_ext, m)"]
        GoogleLog["google::InitGoogleLogging"]
        PthreadFork["pthread_atfork handlers"]
        TermHandler["register_termination_handler"]
    end
    
    subgraph "Exception System"
        BaseException["ArcticException<br/>base_exception"]
        ErrorSystem["register_error_code_ecosystem"]
        SpecificExceptions["Storage/User/Internal<br/>Exceptions"]
    end
    
    subgraph "Submodule Registration"
        AsyncReg["async::register_bindings"]
        CodecReg["codec::register_bindings"]
        StorageReg["storage::register_bindings"]
        VersionReg["version_store::register_bindings"]
        ToolboxReg["toolbox::register_bindings"]
        UtilReg["util::register_bindings"]
    end
    
    subgraph "Support Systems"
        ConfigAPI["register_configs_map_api"]
        LogModule["register_log"]
        InstrModule["register_instrumentation"]
        MetricsModule["register_metrics"]
        TypeHandlers["register_type_handlers"]
    end
    
    subgraph "Cleanup"
        CleanupCallback["cleanup callback<br/>shutdown_globals"]
    end
    
    Entry --> GoogleLog
    Entry --> PthreadFork
    Entry --> TermHandler
    Entry --> BaseException
    
    BaseException --> ErrorSystem
    ErrorSystem --> SpecificExceptions
    
    Entry --> AsyncReg
    Entry --> CodecReg
    Entry --> StorageReg
    Entry --> VersionReg
    Entry --> ToolboxReg
    Entry --> UtilReg
    
    Entry --> ConfigAPI
    Entry --> LogModule
    Entry --> InstrModule
    Entry --> MetricsModule
    Entry --> TypeHandlers
    
    Entry --> CleanupCallback
```

Sources: [cpp/arcticdb/python/python_module.cpp:321-384](), [cpp/arcticdb/python/python_module.cpp:342-367]()

## Build System Integration

ArcticDB uses a sophisticated build system that combines CMake for C++ compilation with Python's setuptools for package creation. The build process handles cross-platform compilation, dependency management, and protocol buffer generation.

```mermaid
graph TB
    subgraph "Python Build System"
        SetupPy["setup.py<br/>Main Build Script"]
        SetupCfg["setup.cfg<br/>Package Metadata"]
        PyProject["pyproject.toml<br/>Build Configuration"]
    end
    
    subgraph "CMake Integration"
        CMakeExt["CMakeExtension<br/>C++ Extension Definition"]
        CMakeBuild["CMakeBuild<br/>build_ext Implementation"]
        CMakePresets["CMake Presets<br/>Platform Configuration"]
    end
    
    subgraph "Protocol Buffers"
        CompileProto["CompileProto<br/>protoc Command"]
        ProtoVersions["Multiple Protobuf Versions<br/>3, 4, 5, 6"]
        ProtoPy["Generated _pb2.py Files"]
    end
    
    subgraph "C++ Compilation"
        VcpkgDeps["vcpkg Dependencies<br/>C++ Libraries"]
        CMakeConfig["CMake Configuration<br/>Presets & Flags"]
        NativeBuild["Native Compilation<br/>arcticdb_ext.so/.pyd"]
    end
    
    subgraph "Package Assembly"
        WheelBuild["bdist_wheel<br/>Wheel Creation"]
        InstallDeps["Runtime Dependencies<br/>pandas, numpy, etc."]
        FinalPackage["Final Python Package"]
    end
    
    SetupPy --> CMakeExt
    SetupPy --> CompileProto
    SetupCfg --> SetupPy
    PyProject --> SetupPy
    
    CMakeExt --> CMakeBuild
    CMakeBuild --> CMakePresets
    CMakePresets --> VcpkgDeps
    VcpkgDeps --> CMakeConfig
    CMakeConfig --> NativeBuild
    
    CompileProto --> ProtoVersions
    ProtoVersions --> ProtoPy
    
    NativeBuild --> WheelBuild
    ProtoPy --> WheelBuild
    InstallDeps --> WheelBuild
    WheelBuild --> FinalPackage
```

Sources: [setup.py:123-192](), [setup.py:34-107](), [setup.cfg:1-137](), [pyproject.toml:1-61]()

## Exception Handling System

The Python extensions implement a comprehensive exception mapping system that translates C++ exceptions into appropriate Python exceptions. This system provides detailed error information and maintains the exception hierarchy.

```mermaid
graph TB
    subgraph "C++ Exception Hierarchy"
        CppStdException["std::exception"]
        ArcticException["ArcticException"]
        InternalException["InternalException"]
        StorageException["StorageException"]
        UserInputException["UserInputException"]
        SpecificExceptions["LMDBMapFullException<br/>DuplicateKeyException<br/>PermissionException<br/>SchemaException<br/>etc."]
    end
    
    subgraph "Python Exception Mapping"
        PyArcticException["ArcticException<br/>(Python)"]
        PyLegacyException["_ArcticLegacyCompatibilityException"]
        PyInternalException["InternalException<br/>(Python)"]
        PyStorageException["StorageException<br/>(Python)"]
        PyUserException["UserInputException<br/>(Python)"]
        PySpecificExceptions["LmdbMapFullError<br/>DuplicateKeyException<br/>etc. (Python)"]
    end
    
    subgraph "Error Code System"
        ErrorCategory["ErrorCategory Enum"]
        ErrorCode["ErrorCode Enum"]
        ErrorData["Error Code Metadata"]
    end
    
    subgraph "Exception Translation"
        Translator["py::register_exception_translator"]
        ErrorFormatting["Error Message Formatting"]
    end
    
    CppStdException --> ArcticException
    ArcticException --> InternalException
    ArcticException --> StorageException
    ArcticException --> UserInputException
    StorageException --> SpecificExceptions
    
    Translator --> PyArcticException
    PyArcticException --> PyLegacyException
    PyLegacyException --> PyInternalException
    PyLegacyException --> PyStorageException
    PyLegacyException --> PyUserException
    PyStorageException --> PySpecificExceptions
    
    ErrorCategory --> ErrorCode
    ErrorCode --> ErrorData
    ErrorData --> ErrorFormatting
    ErrorFormatting --> Translator
```

Sources: [cpp/arcticdb/python/python_module.cpp:195-262](), [cpp/arcticdb/python/python_module.cpp:224-249]()

## Configuration and Lifecycle Management

The extension module provides configuration management and lifecycle hooks for proper initialization and cleanup of C++ resources in the Python environment.

```mermaid
graph TB
    subgraph "Initialization"
        ModuleInit["Module Initialization"]
        GoogleLogging["Google Logging Setup"]
        ForkHandlers["pthread_atfork Handlers"]
        TypeHandlerReg["Type Handler Registration"]
    end
    
    subgraph "Configuration System"
        ConfigsMap["ConfigsMap Singleton"]
        ConfigAPI["Python Configuration API"]
        ConfigTypes["int/string/double Configs"]
        ScopedConfig["Scoped Configuration"]
    end
    
    subgraph "Logging Integration"
        LoggerConfig["Logger Configuration"]
        LogLevels["DEBUG/INFO/WARN/ERROR"]
        LoggerIds["ROOT/STORAGE/VERSION/etc."]
        LogAPI["Python Logging API"]
    end
    
    subgraph "Cleanup & Lifecycle"
        CleanupCallback["Cleanup Callback"]
        GlobalShutdown["shutdown_globals()"]
        ResourceCleanup["Resource Cleanup"]
    end
    
    subgraph "Post-Fork Handling"
        SchedulerReinit["reinit_scheduler()"]
        LMDBReset["reinit_lmdb_warning()"]
        MutexReset["SingleThreadMutexHolder::reset_mutex()"]
        HandlerReinit["register_python_handler_data_factory()"]
    end
    
    ModuleInit --> GoogleLogging
    ModuleInit --> ForkHandlers
    ModuleInit --> TypeHandlerReg
    
    ConfigsMap --> ConfigAPI
    ConfigAPI --> ConfigTypes
    ConfigTypes --> ScopedConfig
    
    LoggerConfig --> LogLevels
    LogLevels --> LoggerIds
    LoggerIds --> LogAPI
    
    ModuleInit --> CleanupCallback
    CleanupCallback --> GlobalShutdown
    GlobalShutdown --> ResourceCleanup
    
    ForkHandlers --> SchedulerReinit
    ForkHandlers --> LMDBReset
    ForkHandlers --> MutexReset
    ForkHandlers --> HandlerReinit
```

Sources: [cpp/arcticdb/python/python_module.cpp:145-166](), [cpp/arcticdb/python/python_module.cpp:55-143](), [cpp/arcticdb/python/python_module.cpp:264-272](), [cpp/arcticdb/python/python_module.cpp:330-336](), [cpp/arcticdb/util/configs_map.hpp:22-83]()

## Protocol Buffer Integration

ArcticDB uses protocol buffers for serialization and supports multiple protobuf versions to maintain compatibility across different Python environments. The build system generates version-specific Python bindings.

| Protobuf Version | GRPC Version | Python Support | Notes |
|------------------|--------------|----------------|--------|
| 3.x | <1.31 | ≤3.10 | Legacy support, deprecated |
| 4.x | ≥1.49 | ≥3.7 | Stable |
| 5.x | ≥1.68.1 | ≥3.8 | Current |
| 6.x | ≥1.73.0 | ≥3.9 | Latest |

The protocol buffer compilation process creates version-specific directories under `arcticdb/proto/{version}/arcticc/pb2/` with generated `_pb2.py` files. A runtime loader in `python/arcticc/pb2/__init__.py` selects the appropriate version based on the installed protobuf library.

Sources: [setup.py:34-107](), [python/arcticc/pb2/__init__.py:1-42]()

## Type Handler Registration

The extension module registers type handlers for converting between C++ and Python types, including special handling for pandas-specific types, NumPy arrays, and Arrow data structures.

```mermaid
graph TB
    subgraph "Type Handler System"
        TypeRegistry["TypeHandlerRegistry"]
        OutputFormats["OutputFormat::PANDAS<br/>OutputFormat::ARROW"]
    end
    
    subgraph "Python Type Handlers"
        PythonEmpty["PythonEmptyHandler<br/>EMPTYVAL"]
        PythonBool["PythonBoolHandler<br/>BOOL_OBJECT8"]
        PythonArrays["Python Array Types"]
        PythonStrings["Python String Types"]
        PythonFactory["Python Handler Data Factory"]
    end
    
    subgraph "Arrow Integration"
        ArrowStrings["Arrow String Types"]
        ArrowFactory["Arrow Handler Data Factory"]
    end
    
    subgraph "Data Type Mapping"
        ScalarTypes["Scalar Type Mapping"]
        DataTypeEnum["DataType Enum"]
        TypeConversion["Type Conversion Logic"]
    end
    
    TypeRegistry --> OutputFormats
    OutputFormats --> PythonEmpty
    OutputFormats --> PythonBool
    
    PythonEmpty --> PythonArrays
    PythonBool --> PythonStrings
    PythonArrays --> PythonFactory
    
    ArrowStrings --> ArrowFactory
    
    PythonFactory --> ScalarTypes
    ArrowFactory --> DataTypeEnum
    ScalarTypes --> TypeConversion
```

Sources: [cpp/arcticdb/python/python_module.cpp:307-319](), [cpp/arcticdb/python/python_utils.hpp:28-306]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/column_store/column_data.hpp](cpp/arcticdb/column_store/column_data.hpp)
- [cpp/arcticdb/entity/stream_descriptor.hpp](cpp/arcticdb/entity/stream_descriptor.hpp)
- [cpp/arcticdb/processing/aggregation_interface.hpp](cpp/arcticdb/processing/aggregation_interface.hpp)
- [cpp/arcticdb/processing/clause.cpp](cpp/arcticdb/processing/clause.cpp)
- [cpp/arcticdb/processing/clause.hpp](cpp/arcticdb/processing/clause.hpp)
- [cpp/arcticdb/processing/test/test_clause.cpp](cpp/arcticdb/processing/test/test_clause.cpp)
- [cpp/arcticdb/processing/test/test_output_schema_aggregator_types.cpp](cpp/arcticdb/processing/test/test_output_schema_aggregator_types.cpp)
- [cpp/arcticdb/processing/test/test_output_schema_basic.cpp](cpp/arcticdb/processing/test/test_output_schema_basic.cpp)
- [cpp/arcticdb/util/test/generators.hpp](cpp/arcticdb/util/test/generators.hpp)
- [cpp/proto/arcticc/pb2/descriptors.proto](cpp/proto/arcticc/pb2/descriptors.proto)
- [python/arcticdb/util/test.py](python/arcticdb/util/test.py)
- [python/arcticdb/version_store/_normalization.py](python/arcticdb/version_store/_normalization.py)
- [python/arcticdb/version_store/processing.py](python/arcticdb/version_store/processing.py)
- [python/tests/compat/arcticdb/test_compatibility.py](python/tests/compat/arcticdb/test_compatibility.py)
- [python/tests/unit/arcticdb/version_store/test_aggregation.py](python/tests/unit/arcticdb/version_store/test_aggregation.py)
- [python/tests/unit/arcticdb/version_store/test_api.py](python/tests/unit/arcticdb/version_store/test_api.py)
- [python/tests/unit/arcticdb/version_store/test_normalization.py](python/tests/unit/arcticdb/version_store/test_normalization.py)
- [python/tests/unit/arcticdb/version_store/test_query_builder.py](python/tests/unit/arcticdb/version_store/test_query_builder.py)
- [python/tests/util/mark.py](python/tests/util/mark.py)

</details>



This document covers ArcticDB's data processing systems, which are responsible for transforming Python data structures into internal representations, executing queries, and applying data operations. The data processing layer sits between the Python interface and the storage system, handling normalization, query execution, and data transformations.

For information about the Python API that invokes these processing systems, see [Python Interface](#5). For details about the underlying storage mechanisms, see [Storage System](#4).

## Architecture Overview

ArcticDB's data processing system follows a multi-layered architecture that transforms user data through several stages:

```mermaid
graph TB
    subgraph "Python Data Layer"
        PythonData["pandas.DataFrame<br/>pandas.Series<br/>numpy.ndarray"]
        QueryBuilder["QueryBuilder<br/>ExpressionNode<br/>Processing Clauses"]
    end
    
    subgraph "Normalization Layer"
        CompositeNormalizer["CompositeNormalizer"]
        DataFrameNormalizer["DataFrameNormalizer"]
        SeriesNormalizer["SeriesNormalizer"]
        MsgPackNormalizer["MsgPackNormalizer"]
    end
    
    subgraph "Query Processing Engine"
        ExpressionContext["ExpressionContext<br/>Expression Evaluation"]
        ClausePipeline["FilterClause<br/>ProjectClause<br/>AggregationClause"]
        ProcessingUnit["ProcessingUnit<br/>SegmentInMemory"]
    end
    
    subgraph "Internal Data Representation"
        NPDDataFrame["NPDDataFrame<br/>Normalized Structure"]
        FrameData["FrameData<br/>Column Arrays"]
        SegmentInMemory["SegmentInMemory<br/>Columnar Storage"]
    end
    
    PythonData --> CompositeNormalizer
    QueryBuilder --> ExpressionContext
    CompositeNormalizer --> DataFrameNormalizer
    CompositeNormalizer --> SeriesNormalizer
    CompositeNormalizer --> MsgPackNormalizer
    DataFrameNormalizer --> NPDDataFrame
    NPDDataFrame --> FrameData
    ExpressionContext --> ClausePipeline
    ClausePipeline --> ProcessingUnit
    ProcessingUnit --> SegmentInMemory
```

**Data Processing Architecture**

The system processes data through three main phases: normalization converts Python objects to internal representations, query processing applies transformations and filters, and the final output is structured as columnar segments ready for storage.

Sources: [python/arcticdb/version_store/_normalization.py:1-50](), [python/arcticdb/version_store/processing.py:1-50](), [cpp/arcticdb/processing/clause.hpp:1-50]()

## Data Normalization System

The normalization system converts Python data structures into ArcticDB's internal columnar format. The `CompositeNormalizer` class serves as the main entry point, delegating to specialized normalizers based on data type.

```mermaid
graph TB
    subgraph "Input Data Types"
        DataFrame["pandas.DataFrame"]
        Series["pandas.Series"] 
        NDArray["numpy.ndarray"]
        PythonObjs["Python Objects<br/>(dicts, lists, etc.)"]
    end
    
    subgraph "Normalizer Selection"
        CompositeNormalizer["CompositeNormalizer.normalize()"]
        TypeDetection["Type Detection<br/>isinstance() checks"]
    end
    
    subgraph "Specialized Normalizers"
        DataFrameNormalizer["DataFrameNormalizer<br/>_normalize_columns()<br/>_index_to_records()"]
        SeriesNormalizer["SeriesNormalizer<br/>Wraps DataFrameNormalizer"]
        NdArrayNormalizer["NdArrayNormalizer<br/>Multi-dimensional arrays"]
        MsgPackNormalizer["MsgPackNormalizer<br/>_msgpack_packb()"]
    end
    
    subgraph "Primitive Conversion"
        ToPrimitive["_to_primitive()<br/>Type coercion<br/>String handling<br/>Timezone processing"]
        NormalizationMetadata["NormalizationMetadata<br/>Schema information<br/>Index metadata"]
    end
    
    subgraph "Output Format"
        NPDDataFrame["NPDDataFrame<br/>index_names, column_names<br/>index_values, columns_values"]
    end
    
    DataFrame --> CompositeNormalizer
    Series --> CompositeNormalizer
    NDArray --> CompositeNormalizer
    PythonObjs --> CompositeNormalizer
    
    CompositeNormalizer --> TypeDetection
    TypeDetection --> DataFrameNormalizer
    TypeDetection --> SeriesNormalizer
    TypeDetection --> NdArrayNormalizer
    TypeDetection --> MsgPackNormalizer
    
    DataFrameNormalizer --> ToPrimitive
    SeriesNormalizer --> DataFrameNormalizer
    ToPrimitive --> NormalizationMetadata
    ToPrimitive --> NPDDataFrame
```

**Normalization System Architecture**

The `CompositeNormalizer` routes different Python data types to appropriate specialized normalizers, which convert them to the standardized `NPDDataFrame` format along with metadata needed for reconstruction.

Sources: [python/arcticdb/version_store/_normalization.py:569-581](), [python/arcticdb/version_store/_normalization.py:854-878](), [python/arcticdb/version_store/_normalization.py:196-314]()

### Key Normalization Components

**CompositeNormalizer** ([python/arcticdb/version_store/_normalization.py:569-581]()) serves as the main dispatcher, detecting input types and routing to appropriate normalizers. It handles fallback to `MsgPackNormalizer` when specialized normalization fails.

**DataFrameNormalizer** processes pandas DataFrames by:
- Converting indexes using `_index_to_records()` ([python/arcticdb/version_store/_normalization.py:796-831]())
- Normalizing column names with `_normalize_columns_names()` ([python/arcticdb/version_store/_normalization.py:488-524]())
- Converting column data through `_to_primitive()` ([python/arcticdb/version_store/_normalization.py:196-314]())

**Primitive Type Conversion** ([python/arcticdb/version_store/_normalization.py:196-314]()) handles:
- String columns with dynamic vs fixed-length encoding
- Timezone-aware datetime processing
- Categorical data conversion
- Type coercion and validation

Sources: [python/arcticdb/version_store/_normalization.py:569-878](), [python/arcticdb/version_store/_normalization.py:196-314]()

## Query Processing System

The query processing system executes user queries through a clause-based pipeline architecture. The `QueryBuilder` creates expression trees that are evaluated by the C++ processing engine.

```mermaid
graph TB
    subgraph "Query Construction (Python)"
        QueryBuilder["QueryBuilder<br/>filter(), apply(), groupby()"]
        ExpressionNode["ExpressionNode<br/>Operator overloading<br/>__add__, __eq__, etc."]
        PythonClauses["PythonFilterClause<br/>PythonProjectionClause<br/>PythonAggregationClause"]
    end
    
    subgraph "Expression Processing"
        ExpressionContext["ExpressionContext<br/>expression_nodes_<br/>values_<br/>root_node_name_"]
        ExpressionEvaluation["Expression Evaluation<br/>Type inference<br/>Column references"]
    end
    
    subgraph "C++ Clause Pipeline"
        FilterClause["FilterClause<br/>process()<br/>modify_schema()"]
        ProjectClause["ProjectClause<br/>add_column()"]
        AggregationClause["AggregationClause<br/>SumAggregator<br/>MinMaxAggregator"]
    end
    
    subgraph "Processing Execution"
        ProcessingUnit["ProcessingUnit<br/>segments_<br/>row_ranges_<br/>col_ranges_"]
        ComponentManager["ComponentManager<br/>Entity management"]
        SegmentProcessing["gather_entities()<br/>push_entities()"]
    end
    
    QueryBuilder --> ExpressionNode
    ExpressionNode --> PythonClauses
    PythonClauses --> ExpressionContext
    ExpressionContext --> ExpressionEvaluation
    ExpressionEvaluation --> FilterClause
    ExpressionEvaluation --> ProjectClause
    ExpressionEvaluation --> AggregationClause
    FilterClause --> ProcessingUnit
    ProjectClause --> ProcessingUnit
    AggregationClause --> ProcessingUnit
    ProcessingUnit --> ComponentManager
    ComponentManager --> SegmentProcessing
```

**Query Processing Pipeline**

Queries flow from Python `QueryBuilder` through expression evaluation to C++ clause execution, with `ProcessingUnit` managing the actual data transformation operations.

Sources: [python/arcticdb/version_store/processing.py:425-500](), [cpp/arcticdb/processing/clause.hpp:128-185](), [cpp/arcticdb/processing/clause.cpp:134-163]()

### Query Builder and Expression System

The `QueryBuilder` class ([python/arcticdb/version_store/processing.py:425-500]()) provides a pandas-like interface for constructing queries:

- **Column References**: `q["column_name"]` creates `ExpressionNode` objects
- **Operators**: Overloaded operators (`==`, `<`, `&`, `|`) build expression trees
- **Methods**: `isin()`, `isna()`, `regex_match()` for specialized operations

**Expression Nodes** ([python/arcticdb/version_store/processing.py:67-269]()) represent query operations as an Abstract Syntax Tree, with operator overloading enabling natural syntax like `q["col1"] > 5 & q["col2"].isin([1, 2, 3])`.

Sources: [python/arcticdb/version_store/processing.py:67-269](), [python/arcticdb/version_store/processing.py:425-500]()

### Clause Processing Pipeline

The C++ processing engine implements a modular clause system:

**FilterClause** ([cpp/arcticdb/processing/clause.cpp:134-163]()) processes WHERE conditions by:
- Evaluating expressions to produce bitsets
- Applying filters to reduce data segments
- Supporting both speed and memory optimization modes

**ProjectClause** ([cpp/arcticdb/processing/clause.cpp:177-232]()) creates new columns by:
- Evaluating expressions to produce column data
- Adding computed columns to processing units
- Supporting both column expressions and constant values

**AggregationClause** ([cpp/arcticdb/processing/clause.cpp:291-324]()) performs grouping operations using:
- Hash-based bucketing for parallel processing
- Multiple aggregation types (sum, min, max, mean, count)
- Streaming aggregation for memory efficiency

Sources: [cpp/arcticdb/processing/clause.cpp:134-324](), [cpp/arcticdb/processing/clause.hpp:128-227]()

## Processing Unit Architecture

The `ProcessingUnit` serves as the core data container during query execution, managing collections of memory segments along with their associated row and column ranges.

```mermaid
graph TB
    subgraph "Processing Unit Components"
        ProcessingUnit["ProcessingUnit"]
        Segments["segments_<br/>vector&lt;shared_ptr&lt;SegmentInMemory&gt;&gt;"]
        RowRanges["row_ranges_<br/>vector&lt;shared_ptr&lt;RowRange&gt;&gt;"]
        ColRanges["col_ranges_<br/>vector&lt;shared_ptr&lt;ColRange&gt;&gt;"]
    end
    
    subgraph "Segment Structure"
        SegmentInMemory["SegmentInMemory<br/>descriptor_<br/>columns_<br/>string_pool_"]
        StreamDescriptor["StreamDescriptor<br/>Field definitions<br/>Index information"]
        ChunkedBuffer["ChunkedBuffer<br/>Column data storage"]
        StringPool["StringPool<br/>Deduplicated strings"]
    end
    
    subgraph "Data Access Patterns"
        RowIterator["SegmentInMemory::iterator<br/>Row-wise access"]
        ColumnAccess["Column::scalar_at()<br/>Column-wise access"]
        TypedAccess["TypedBlockData<br/>Type-safe operations"]
    end
    
    ProcessingUnit --> Segments
    ProcessingUnit --> RowRanges
    ProcessingUnit --> ColRanges
    Segments --> SegmentInMemory
    SegmentInMemory --> StreamDescriptor
    SegmentInMemory --> ChunkedBuffer
    SegmentInMemory --> StringPool
    SegmentInMemory --> RowIterator
    ChunkedBuffer --> ColumnAccess
    ColumnAccess --> TypedAccess
```

**Processing Unit Data Flow**

`ProcessingUnit` coordinates multiple memory segments with their ranges, providing both row-wise and column-wise data access patterns for different processing operations.

The system uses `ComponentManager` ([cpp/arcticdb/processing/clause.cpp:139-162]()) for entity lifecycle management, with `gather_entities()` and `push_entities()` functions managing the flow of data between processing stages.

Sources: [cpp/arcticdb/processing/processing_unit.hpp:1-50](), [cpp/arcticdb/column_store/memory_segment.hpp:1-50](), [cpp/arcticdb/processing/clause.cpp:139-162]()

## Data Type System and Conversion

ArcticDB's processing system handles complex type conversions and maintains type safety throughout the pipeline:

```mermaid
graph LR
    subgraph "Python Types"
        PandasDtype["pandas dtypes<br/>int64, float64<br/>object, category"]
        NumpyDtype["numpy dtypes<br/>datetime64[ns]<br/>timedelta64"]
        PythonNative["Python native<br/>str, int, float<br/>datetime, timedelta"]
    end
    
    subgraph "ArcticDB Internal Types"
        DataType["DataType enum<br/>INT64, FLOAT64<br/>NANOSECONDS_UTC64<br/>UTF_DYNAMIC64"]
        TypeDescriptor["TypeDescriptor<br/>value_type<br/>size_bits<br/>dimension"]
        ScalarTypes["Scalar Types<br/>TypedBlockData<br/>Type-safe access"]
    end
    
    subgraph "Conversion Functions"
        ToPrimitive["_to_primitive()<br/>Type coercion<br/>Validation"]
        DataTypeInference["Type inference<br/>get_sample_from_non_empty_arr()"]
        SpecialHandling["Special cases<br/>Timezone handling<br/>String encoding<br/>Categorical conversion"]
    end
    
    PandasDtype --> ToPrimitive
    NumpyDtype --> ToPrimitive
    PythonNative --> ToPrimitive
    ToPrimitive --> DataTypeInference
    DataTypeInference --> SpecialHandling
    SpecialHandling --> DataType
    DataType --> TypeDescriptor
    TypeDescriptor --> ScalarTypes
```

**Type System Architecture**

The conversion system handles the complexity of mapping Python's dynamic typing to ArcticDB's strongly-typed internal representation, with special handling for time zones, categorical data, and string encodings.

Key type conversion features include:
- **Timezone Processing**: Converting timezone-aware timestamps to UTC with metadata preservation
- **String Handling**: Dynamic vs fixed-length string encoding based on configuration
- **Categorical Support**: Converting pandas categories to integer codes with metadata
- **Type Coercion**: Safe conversion between numeric types with validation

Sources: [python/arcticdb/version_store/_normalization.py:196-314](), [python/arcticdb/version_store/_normalization.py:124-184](), [cpp/proto/arcticc/pb2/descriptors.proto:14-55]()

## Integration with Storage and Retrieval

The data processing system integrates tightly with ArcticDB's storage layer and version management:

- **Write Path**: Normalization → Segmentation → Compression → Storage
- **Read Path**: Storage → Decompression → Denormalization → Python Objects  
- **Query Path**: Storage → Processing Pipeline → Filtered Results

The processing system's output (`SegmentInMemory` objects) serves as the interface to the storage layer, while the normalization metadata enables faithful reconstruction of original Python objects during reads.

Sources: [python/arcticdb/version_store/_normalization.py:420-485](), [cpp/arcticdb/processing/clause.cpp:134-324]()

---

# Page: Normalization

# Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/stream/python_bindings.cpp](cpp/arcticdb/stream/python_bindings.cpp)
- [cpp/arcticdb/stream/python_bindings.hpp](cpp/arcticdb/stream/python_bindings.hpp)
- [cpp/arcticdb/util/error_code.cpp](cpp/arcticdb/util/error_code.cpp)
- [cpp/proto/arcticc/pb2/descriptors.proto](cpp/proto/arcticc/pb2/descriptors.proto)
- [python/arcticdb/exceptions.py](python/arcticdb/exceptions.py)
- [python/arcticdb/flattener.py](python/arcticdb/flattener.py)
- [python/arcticdb/util/test.py](python/arcticdb/util/test.py)
- [python/arcticdb/version_store/_normalization.py](python/arcticdb/version_store/_normalization.py)
- [python/tests/compat/arcticdb/test_compatibility.py](python/tests/compat/arcticdb/test_compatibility.py)
- [python/tests/integration/arcticdb/blns.txt](python/tests/integration/arcticdb/blns.txt)
- [python/tests/integration/arcticdb/test_unicode_strings.py](python/tests/integration/arcticdb/test_unicode_strings.py)
- [python/tests/unit/arcticdb/test_flattener.py](python/tests/unit/arcticdb/test_flattener.py)
- [python/tests/unit/arcticdb/version_store/test_normalization.py](python/tests/unit/arcticdb/version_store/test_normalization.py)
- [python/tests/unit/arcticdb/version_store/test_recursive_normalizers.py](python/tests/unit/arcticdb/version_store/test_recursive_normalizers.py)
- [python/tests/util/mark.py](python/tests/util/mark.py)

</details>



The normalization system handles the conversion of Python data structures (pandas DataFrames, Series, NumPy arrays, and arbitrary Python objects) into ArcticDB's internal columnar format for storage, along with generating the metadata necessary to reconstruct the original objects. This system is the bridge between Python's object model and ArcticDB's columnar storage engine.

For information about query processing and data operations after normalization, see [Query Builder](#6.2) and [Data Operations](#6.3).

## Architecture Overview

The normalization system follows a composite pattern with specialized normalizers for different data types, coordinated by a central `CompositeNormalizer`.

### Normalizer Components

```mermaid
graph TB
    subgraph "Normalization Layer"
        CompositeNormalizer["CompositeNormalizer<br/>Main coordinator"]
        DataFrameNormalizer["DataFrameNormalizer<br/>pandas DataFrame"]
        SeriesNormalizer["SeriesNormalizer<br/>pandas Series"] 
        NdArrayNormalizer["NdArrayNormalizer<br/>NumPy arrays"]
        MsgPackNormalizer["MsgPackNormalizer<br/>General Python objects"]
        ArrowTableNormalizer["ArrowTableNormalizer<br/>PyArrow tables"]
        CustomNormalizers["CustomNormalizers<br/>User-defined types"]
    end
    
    subgraph "Input Types"
        DataFrame["pandas.DataFrame"]
        Series["pandas.Series"]
        NDArray["numpy.ndarray"] 
        PythonObjs["Python objects<br/>(dict, list, etc.)"]
        ArrowTable["pyarrow.Table"]
        CustomTypes["Custom classes"]
    end
    
    subgraph "Internal Format"
        NPDDataFrame["NPDDataFrame<br/>Normalized representation"]
        NormMeta["NormalizationMetadata<br/>Reconstruction metadata"]
        FrameData["FrameData<br/>Column data + metadata"]
    end
    
    DataFrame --> DataFrameNormalizer
    Series --> SeriesNormalizer
    NDArray --> NdArrayNormalizer
    PythonObjs --> MsgPackNormalizer
    ArrowTable --> ArrowTableNormalizer
    CustomTypes --> CustomNormalizers
    
    CompositeNormalizer --> DataFrameNormalizer
    CompositeNormalizer --> SeriesNormalizer
    CompositeNormalizer --> NdArrayNormalizer
    CompositeNormalizer --> MsgPackNormalizer
    CompositeNormalizer --> ArrowTableNormalizer
    CompositeNormalizer --> CustomNormalizers
    
    DataFrameNormalizer --> NPDDataFrame
    SeriesNormalizer --> NPDDataFrame
    NdArrayNormalizer --> NPDDataFrame
    MsgPackNormalizer --> NPDDataFrame
    ArrowTableNormalizer --> NPDDataFrame
    CustomNormalizers --> NPDDataFrame
    
    NPDDataFrame --> FrameData
    NPDDataFrame --> NormMeta
```

**Sources:** [python/arcticdb/version_store/_normalization.py:569-581](), [python/arcticdb/version_store/_normalization.py:795-843](), [python/arcticdb/version_store/_normalization.py:854-887]()

### Core Data Structures

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `NPDDataFrame` | Normalized representation of data | `index_names`, `column_names`, `index_values`, `columns_values`, `sorted` |
| `NormalizationMetadata` | Metadata for reconstruction | `df/series/ts` metadata, custom normalizer info |
| `FrameData` | C++ bridge format | `data`, `names`, `index_columns`, `row_count`, `offset` |
| `NormalizedInput` | Complete normalized package | `item` (NPDDataFrame), `metadata` (NormalizationMetadata) |

**Sources:** [python/arcticdb/version_store/_normalization.py:71-81](), [python/arcticdb/version_store/_normalization.py:83](), [python/arcticdb/version_store/_normalization.py:109-121]()

## Normalization Flow

### Primary Normalization Process

```mermaid
flowchart TD
    Input["Input Data<br/>(DataFrame, Series, etc.)"] --> Detect["CompositeNormalizer<br/>detect_type()"]
    
    Detect --> DF["DataFrameNormalizer"] 
    Detect --> Series["SeriesNormalizer"]
    Detect --> Array["NdArrayNormalizer"]
    Detect --> MsgPack["MsgPackNormalizer"]
    
    DF --> NormIndex["_index_to_records()<br/>Normalize index"]
    DF --> NormCols["_normalize_columns()<br/>Normalize columns"]
    
    NormIndex --> Primitive1["_to_primitive()<br/>Convert to native types"]
    NormCols --> Primitive2["_to_primitive()<br/>Convert to native types"]
    
    Primitive1 --> NPD["NPDDataFrame<br/>Normalized structure"]
    Primitive2 --> NPD
    
    NPD --> Meta["NormalizationMetadata<br/>Reconstruction info"]
    NPD --> Result["NormalizedInput<br/>(data + metadata)"]
    Meta --> Result
    
    Result --> Storage["Storage Layer"]
```

**Sources:** [python/arcticdb/version_store/_normalization.py:838-887](), [python/arcticdb/version_store/_normalization.py:796-831](), [python/arcticdb/version_store/_normalization.py:196-314]()

### Type Conversion Process

The `_to_primitive()` function handles converting Python object types to storage-compatible primitives:

| Input Type | Conversion Process | Output Type |
|------------|-------------------|-------------|
| Categorical | Extract codes and store categories in metadata | `int` codes |
| `datetime64[*]` | Convert to `datetime64[ns]` for consistency | `datetime64[ns]` |
| Object arrays with strings | Convert to fixed-length strings or keep dynamic | String arrays or object |
| Mixed types | Raise `ArcticDbNotYetImplemented` | Error |
| Timestamps | Validate timezone consistency, convert to `datetime64[ns]` | `datetime64[ns]` |

**Sources:** [python/arcticdb/version_store/_normalization.py:196-314]()

## Specialized Normalizers

### DataFrameNormalizer

Handles pandas DataFrame normalization with support for:
- Multi-level indexes and columns
- Categorical data with category preservation
- Timezone-aware datetime indexes
- Column name normalization and deduplication

```mermaid
graph LR
    DataFrame["pandas.DataFrame"] --> IndexNorm["Index Normalization<br/>_index_to_records()"]
    DataFrame --> ColNorm["Column Normalization<br/>_normalize_columns()"]
    
    IndexNorm --> RangeCheck["RangeIndex<br/>detection"]
    IndexNorm --> MultiCheck["MultiIndex<br/>handling"] 
    IndexNorm --> SingleIdx["Single Index<br/>processing"]
    
    ColNorm --> ColNames["Column Name<br/>normalization"]
    ColNorm --> ColData["Column Data<br/>_to_primitive()"]
    
    RangeCheck --> NPDFrame["NPDDataFrame"]
    MultiCheck --> NPDFrame
    SingleIdx --> NPDFrame
    ColNames --> NPDFrame  
    ColData --> NPDFrame
```

**Sources:** [python/arcticdb/version_store/_normalization.py:888-1072](), [python/arcticdb/version_store/_normalization.py:796-831]()

### SeriesNormalizer

Converts pandas Series to DataFrame format internally, preserving Series-specific metadata like the name attribute:

```python
# Delegates to DataFrameNormalizer after converting to DataFrame
df, norm = self._df_norm.normalize(item.to_frame(), ...)
norm.series.CopyFrom(norm.df)
if item.name is not None:
    norm.series.common.name = _column_name_to_strings(item.name)
    norm.series.common.has_name = True
```

**Sources:** [python/arcticdb/version_store/_normalization.py:854-887]()

### Custom and Recursive Normalizers

For complex nested structures (dictionaries containing DataFrames, lists of arrays, etc.), the system uses:

- **Flattener**: Recursively breaks down nested structures into flat key-value pairs
- **Custom Normalizers**: User-defined normalizers for custom classes
- **Recursive Normalization**: Handles arbitrarily nested Python data structures

**Sources:** [python/arcticdb/flattener.py:27-228](), [python/arcticdb/version_store/_custom_normalizers.py]()

## Metadata Management

### NormalizationMetadata Structure

The metadata system preserves information needed for exact reconstruction:

```mermaid
graph TD
    NormMeta["NormalizationMetadata"] --> InputType["input_type oneof"]
    
    InputType --> DF["df: PandasDataFrame"]
    InputType --> Series["series: PandasDataFrame"] 
    InputType --> TS["ts: NormalisedTimeSeries"]
    InputType --> MsgPack["msg_pack_frame: MsgPackFrame"]
    InputType --> Array["np: NdArray"]
    
    DF --> Common["common: Pandas"]
    Series --> Common
    TS --> Common
    
    Common --> IndexMeta["index_type oneof"]
    IndexMeta --> SingleIndex["index: PandasIndex"]
    IndexMeta --> MultiIndex["multi_index: PandasMultiIndex"]
    
    Common --> Categories["categories: map<string, Categories>"]
    Common --> ColNames["col_names: map<string, ColumnName>"]
```

**Sources:** [cpp/proto/arcticc/pb2/descriptors.proto:112-236](), [python/arcticdb/version_store/_normalization.py:186-194]()

### Index and Column Name Handling

The system handles various edge cases in pandas naming:

| Case | Normalization Strategy | Metadata Stored |
|------|----------------------|-----------------|
| `None` column names | Convert to `"__none__N"` | `is_none = True` |
| Empty string names | Convert to `"__empty__N"` | `is_empty = True` |  
| Integer names | Convert to string | `is_int = True` |
| Duplicate names | Add suffix `"__col_NAME__N"` | `original_name` |
| Index collisions | Rename to avoid conflicts | Column rename mapping |

**Sources:** [python/arcticdb/version_store/_normalization.py:488-524](), [python/arcticdb/version_store/_normalization.py:447-485]()

## Denormalization Process

### Reconstruction Flow

```mermaid
flowchart TD
    FrameData["FrameData<br/>(from storage)"] --> NormMeta["NormalizationMetadata<br/>(reconstruction info)"]
    
    NormMeta --> TypeCheck["Check input_type"]
    TypeCheck --> DFDenorm["DataFrame denormalization"]
    TypeCheck --> SeriesDenorm["Series denormalization"] 
    TypeCheck --> ArrayDenorm["Array denormalization"]
    
    DFDenorm --> IndexRecon["Index reconstruction<br/>_denormalize_single_index()"]
    DFDenorm --> ColRecon["Column reconstruction<br/>_denormalize_columns()"]
    
    IndexRecon --> RangeRecon["RangeIndex recreation"]
    IndexRecon --> MultiRecon["MultiIndex recreation"]
    IndexRecon --> SingleRecon["Single Index recreation"]
    
    ColRecon --> ColNameRecon["Column name restoration<br/>_denormalize_columns_names()"]
    ColRecon --> ColDataRecon["Column data restoration"]
    
    RangeRecon --> FinalDF["Final DataFrame"]
    MultiRecon --> FinalDF
    SingleRecon --> FinalDF
    ColNameRecon --> FinalDF
    ColDataRecon --> FinalDF
```

**Sources:** [python/arcticdb/version_store/_normalization.py:1074-1151](), [python/arcticdb/version_store/_normalization.py:420-445](), [python/arcticdb/version_store/_normalization.py:468-485]()

### Arrow Integration

The `ArrowTableNormalizer` provides zero-copy integration with PyArrow, handling:
- Column renames and type conversions
- Timezone information for timestamp columns  
- Pandas metadata construction for Arrow tables
- Dictionary-encoded string column handling

**Sources:** [python/arcticdb/version_store/_normalization.py:611-793]()

The normalization system ensures that any Python data structure that can be written to ArcticDB can be exactly reconstructed upon reading, maintaining type fidelity and preserving metadata like column names, index information, and categorical mappings.

---

# Page: Query Builder

# Query Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/column_store/column_data.hpp](cpp/arcticdb/column_store/column_data.hpp)
- [cpp/arcticdb/entity/stream_descriptor.hpp](cpp/arcticdb/entity/stream_descriptor.hpp)
- [cpp/arcticdb/processing/aggregation_interface.hpp](cpp/arcticdb/processing/aggregation_interface.hpp)
- [cpp/arcticdb/processing/clause.cpp](cpp/arcticdb/processing/clause.cpp)
- [cpp/arcticdb/processing/clause.hpp](cpp/arcticdb/processing/clause.hpp)
- [cpp/arcticdb/processing/expression_context.hpp](cpp/arcticdb/processing/expression_context.hpp)
- [cpp/arcticdb/processing/test/test_clause.cpp](cpp/arcticdb/processing/test/test_clause.cpp)
- [cpp/arcticdb/processing/test/test_output_schema_aggregator_types.cpp](cpp/arcticdb/processing/test/test_output_schema_aggregator_types.cpp)
- [cpp/arcticdb/processing/test/test_output_schema_ast_validity.cpp](cpp/arcticdb/processing/test/test_output_schema_ast_validity.cpp)
- [cpp/arcticdb/processing/test/test_output_schema_basic.cpp](cpp/arcticdb/processing/test/test_output_schema_basic.cpp)
- [cpp/arcticdb/util/test/generators.hpp](cpp/arcticdb/util/test/generators.hpp)
- [python/arcticdb/version_store/processing.py](python/arcticdb/version_store/processing.py)
- [python/tests/unit/arcticdb/version_store/test_aggregation.py](python/tests/unit/arcticdb/version_store/test_aggregation.py)
- [python/tests/unit/arcticdb/version_store/test_api.py](python/tests/unit/arcticdb/version_store/test_api.py)
- [python/tests/unit/arcticdb/version_store/test_filtering.py](python/tests/unit/arcticdb/version_store/test_filtering.py)
- [python/tests/unit/arcticdb/version_store/test_lazy_dataframe.py](python/tests/unit/arcticdb/version_store/test_lazy_dataframe.py)
- [python/tests/unit/arcticdb/version_store/test_projection.py](python/tests/unit/arcticdb/version_store/test_projection.py)
- [python/tests/unit/arcticdb/version_store/test_query_builder.py](python/tests/unit/arcticdb/version_store/test_query_builder.py)

</details>



The Query Builder system provides a pandas-like interface for constructing and executing complex data queries on ArcticDB symbols. It translates Python expressions into an optimized C++ clause-based execution pipeline that supports filtering, projection, aggregation, and time-series operations.

For information about data normalization before query execution, see [Normalization](#6.1). For details about core data operations like append and update, see [Data Operations](#6.3).

## Architecture Overview

The Query Builder bridges Python user code and the C++ processing engine through a multi-layered architecture that converts Python expressions into executable clauses.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        QueryBuilder["QueryBuilder<br/>Main API Class"]
        ExpressionNode["ExpressionNode<br/>Python AST Nodes"]
        ProcessingAPI["processing.py<br/>Expression Handling"]
    end
    
    subgraph "C++ Extension Bridge"
        PyBindings["arcticdb_ext.version_store<br/>Python Bindings"]
        ExpressionContext["ExpressionContext<br/>AST Container"]
    end
    
    subgraph "C++ Processing Engine"
        Clauses["Clause Types<br/>FilterClause, ProjectClause<br/>AggregationClause, etc."]
        ProcessingUnit["ProcessingUnit<br/>Data Container"]
        ComponentManager["ComponentManager<br/>Entity Management"]
    end
    
    subgraph "Storage Layer"
        SegmentInMemory["SegmentInMemory<br/>In-Memory Data"]
        ColumnStore["Column Store<br/>Columnar Data"]
    end
    
    QueryBuilder --> ExpressionNode
    ExpressionNode --> ProcessingAPI
    ProcessingAPI --> PyBindings
    PyBindings --> ExpressionContext
    ExpressionContext --> Clauses
    Clauses --> ProcessingUnit
    ProcessingUnit --> ComponentManager
    ComponentManager --> SegmentInMemory
    SegmentInMemory --> ColumnStore
```

Sources: [python/arcticdb/version_store/processing.py:425-499](), [cpp/arcticdb/processing/clause.hpp:36-88](), [cpp/arcticdb/processing/expression_context.hpp:29-68]()

### Expression Processing Pipeline

```mermaid
graph LR
    subgraph "Python Expression Construction"
        UserCode["User Code<br/>q[q['col'] > 5]"]
        ExprNode["ExpressionNode<br/>Operator Tree"]
        VisitExpression["visit_expression()<br/>AST Walker"]
    end
    
    subgraph "C++ Expression Context"
        ExprContext["ExpressionContext<br/>expression_nodes_<br/>values_<br/>value_sets_"]
        AST["Expression AST<br/>OperationType nodes"]
    end
    
    subgraph "Clause Execution"
        ClausePipeline["Clause Pipeline<br/>FilterClause<br/>ProjectClause<br/>AggregationClause"]
        ProcessingUnits["ProcessingUnit<br/>segments_<br/>row_ranges_<br/>col_ranges_"]
    end
    
    UserCode --> ExprNode
    ExprNode --> VisitExpression
    VisitExpression --> ExprContext
    ExprContext --> AST
    AST --> ClausePipeline
    ClausePipeline --> ProcessingUnits
```

Sources: [python/arcticdb/version_store/processing.py:67-269](), [cpp/arcticdb/processing/expression_context.hpp:46-67](), [cpp/arcticdb/processing/clause.cpp:134-163]()

## Core Components

### QueryBuilder Class

The `QueryBuilder` class is the main entry point for building queries. It maintains a list of clauses that represent the query operations to be executed.

| Method | Purpose | Returns |
|--------|---------|---------|
| `__getitem__()` | Filtering operations | Modified QueryBuilder |
| `apply()` | Column projection/creation | Modified QueryBuilder |
| `groupby()` | Group-by operations | Modified QueryBuilder |
| `agg()` | Aggregation operations | Modified QueryBuilder |
| `resample()` | Time-series resampling | Modified QueryBuilder |

Key attributes:
- `clauses`: List of C++ clause objects for execution
- `_python_clauses`: Python representation for serialization
- `_optimisation`: Performance optimization strategy

Sources: [python/arcticdb/version_store/processing.py:425-512]()

### Expression System

The expression system converts Python operations into an Abstract Syntax Tree (AST) that can be executed by the C++ engine.

#### ExpressionNode

The `ExpressionNode` class represents nodes in the expression tree, supporting arithmetic, comparison, and logical operations.

```mermaid
graph TB
    ExpressionNode["ExpressionNode"]
    
    subgraph "Binary Operations"
        ArithOps["Arithmetic<br/>+, -, *, /"]
        CompOps["Comparison<br/><, <=, >, >=, ==, !="]
        LogicOps["Logical<br/>&, |, ^"]
    end
    
    subgraph "Unary Operations"
        UnaryOps["abs(), -, ~<br/>isnull(), notnull()"]
    end
    
    subgraph "Set Operations"
        SetOps["isin(), isnotin()"]
    end
    
    ExpressionNode --> ArithOps
    ExpressionNode --> CompOps
    ExpressionNode --> LogicOps
    ExpressionNode --> UnaryOps
    ExpressionNode --> SetOps
```

Sources: [python/arcticdb/version_store/processing.py:67-269]()

#### ExpressionContext

The `ExpressionContext` contains the complete AST representation and manages constant values, value sets, and regex patterns.

```mermaid
graph TB
    subgraph "ExpressionContext Structure"
        ExprNodes["expression_nodes_<br/>Map<string, ExpressionNode>"]
        Values["values_<br/>Map<string, Value>"]
        ValueSets["value_sets_<br/>Map<string, ValueSet>"]
        RegexMatches["regex_matches_<br/>Map<string, RegexGeneric>"]
        RootNode["root_node_name_<br/>VariantNode"]
    end
    
    ExprNodes --> RootNode
    Values --> RootNode
    ValueSets --> RootNode
    RegexMatches --> RootNode
```

Sources: [cpp/arcticdb/processing/expression_context.hpp:29-68]()

## Clause Types

The C++ processing engine uses different clause types to handle various query operations. Each clause implements the `IClause` interface.

### Core Clause Interface

```mermaid
graph TB
    subgraph "IClause Interface"
        IClause["IClause<br/>Polymorphic Interface"]
        Methods["structure_for_processing()<br/>process()<br/>modify_schema()<br/>clause_info()"]
    end
    
    subgraph "Clause Implementations"
        FilterClause["FilterClause<br/>WHERE conditions"]
        ProjectClause["ProjectClause<br/>Column creation"]
        AggregationClause["AggregationClause<br/>GROUP BY aggregations"]
        ResampleClause["ResampleClause<br/>Time-series resampling"]
        PassthroughClause["PassthroughClause<br/>No-op operations"]
    end
    
    IClause --> Methods
    IClause --> FilterClause
    IClause --> ProjectClause  
    IClause --> AggregationClause
    IClause --> ResampleClause
    IClause --> PassthroughClause
```

Sources: [cpp/arcticdb/processing/clause.hpp:36-88]()

### FilterClause

Handles filtering operations by evaluating expressions against data segments and producing bitsets for row selection.

Key components:
- `expression_context_`: Contains the filter expression AST
- `root_node_name_`: Name of the root expression node
- `optimisation_`: Performance optimization strategy (`SPEED` or `MEMORY`)

The `process()` method evaluates the expression tree and applies filtering using bitsets.

Sources: [cpp/arcticdb/processing/clause.hpp:128-185](), [cpp/arcticdb/processing/clause.cpp:134-163]()

### ProjectClause

Creates new columns by evaluating expressions against existing data. Supports both column expressions and constant values.

Key components:
- `output_column_`: Name of the new column to create
- `expression_context_`: Contains the projection expression AST

The `add_column()` method constructs new segments with the projected column data.

Sources: [cpp/arcticdb/processing/clause.hpp:187-241](), [cpp/arcticdb/processing/clause.cpp:177-232]()

### AggregationClause

Performs group-by aggregations using hash-based grouping and various aggregation operators.

```mermaid
graph TB
    subgraph "AggregationClause Components"
        GroupingColumn["grouping_column_<br/>Column to group by"]
        Aggregators["aggregators_<br/>Vector of GroupingAggregator"]
        ComponentManager["component_manager_<br/>Entity management"]
    end
    
    subgraph "Aggregation Process"
        Structure["structure_for_processing()<br/>Hash-based bucketing"]
        Process["process()<br/>Group and aggregate"]
        ModifySchema["modify_schema()<br/>Update output schema"]
    end
    
    subgraph "Supported Aggregators"
        SumAgg["SumAggregatorUnsorted"]
        MeanAgg["MeanAggregatorUnsorted"]
        MinMaxAgg["Min/MaxAggregatorUnsorted"]
        CountAgg["CountAggregatorUnsorted"]
    end
    
    GroupingColumn --> Structure
    Aggregators --> Process
    ComponentManager --> ModifySchema
    
    Process --> SumAgg
    Process --> MeanAgg
    Process --> MinMaxAgg
    Process --> CountAgg
```

Sources: [cpp/arcticdb/processing/clause.hpp:325-367](), [cpp/arcticdb/processing/clause.cpp:291-575]()

## Query Execution Flow

The query execution process involves several stages from Python expression construction to final result generation.

### Execution Pipeline

```mermaid
graph TB
    subgraph "Query Construction"
        PythonQuery["Python QueryBuilder<br/>Method calls"]
        ClauseGeneration["Clause Generation<br/>visit_expression()"]
        ClauseList["Clause List<br/>clauses attribute"]
    end
    
    subgraph "Data Preparation"
        EntityGathering["gather_entities()<br/>Collect data segments"]
        ProcessingUnit["ProcessingUnit<br/>segments_, row_ranges_, col_ranges_"]
    end
    
    subgraph "Clause Execution"
        ClauseProcess["clause.process()<br/>Execute each clause"]
        SegmentModification["Segment Modification<br/>Filter, project, aggregate"]
        EntityPush["push_entities()<br/>Store results"]
    end
    
    subgraph "Result Generation"
        SchemaModification["modify_schema()<br/>Update output schema"]
        ResultAssembly["Result Assembly<br/>Combine segments"]
    end
    
    PythonQuery --> ClauseGeneration
    ClauseGeneration --> ClauseList
    ClauseList --> EntityGathering
    EntityGathering --> ProcessingUnit
    ProcessingUnit --> ClauseProcess
    ClauseProcess --> SegmentModification
    SegmentModification --> EntityPush
    EntityPush --> SchemaModification
    SchemaModification --> ResultAssembly
```

Sources: [cpp/arcticdb/processing/clause.cpp:134-163](), [cpp/arcticdb/processing/clause.cpp:177-232](), [cpp/arcticdb/processing/clause.cpp:356-541]()

### Processing Units

The `ProcessingUnit` class contains the data segments and associated metadata required for clause execution.

Key components:
- `segments_`: Vector of `SegmentInMemory` objects containing column data  
- `row_ranges_`: Vector of `RowRange` objects defining row boundaries
- `col_ranges_`: Vector of `ColRange` objects defining column boundaries

Processing units are structured based on the requirements of each clause type using functions like `structure_by_row_slice()`.

Sources: [cpp/arcticdb/processing/processing_unit.hpp:18-89](), [cpp/arcticdb/processing/clause.cpp:326-354]()

## Supported Operations

### Filtering Operations

The Query Builder supports comprehensive filtering capabilities through the `FilterClause`.

| Operation Type | Syntax Example | Description |
|---------------|----------------|-------------|
| Comparison | `q[q["col"] > 5]` | Numeric comparisons |
| Equality | `q[q["col"] == "value"]` | Exact matches |
| Set membership | `q[q["col"].isin([1, 2, 3])]` | List/set inclusion |
| Null checking | `q[q["col"].isnull()]` | Missing value detection |
| Boolean logic | `q[(q["a"] > 1) & (q["b"] < 10)]` | Compound conditions |
| Regex matching | `q[q["col"].regex_match("pattern")]` | Pattern matching |

Sources: [python/arcticdb/version_store/processing.py:425-499](), [python/tests/unit/arcticdb/version_store/test_filtering.py:40-900]()

### Projection Operations  

Column creation and transformation through the `ProjectClause`.

```python
# Create new column from expression
q = q.apply("new_col", q["col1"] * q["col2"] + 7)

# Use ternary operator for conditional logic  
q = q.apply("result", where(q["condition"], q["true_val"], q["false_val"]))
```

Sources: [python/arcticdb/version_store/processing.py:513-561](), [python/tests/unit/arcticdb/version_store/test_projection.py:21-178]()

### Aggregation Operations

Group-by and aggregation functionality through `AggregationClause`.

```python
# Basic aggregation
q = q.groupby("group_col").agg({"value_col": "sum"})

# Multiple aggregations
q = q.groupby("group_col").agg({
    "col1": "mean",
    "col2": "max", 
    "new_name": ("col3", "min")
})
```

Supported aggregators:
- `sum`: Sum of values
- `mean`: Average of values  
- `min`/`max`: Minimum/maximum values
- `count`: Count of non-null values

Sources: [python/arcticdb/version_store/processing.py:563-688](), [python/tests/unit/arcticdb/version_store/test_aggregation.py:26-700]()

### Time-Series Operations

Resampling operations for time-indexed data through `ResampleClause`.

```python
# Resample to hourly frequency with aggregation
q = q.resample("H").agg({"value": "mean"})

# Custom resampling with boundary control
q = q.resample("5T", closed="right", label="left").agg({"price": "last"})
```

Sources: [python/arcticdb/version_store/processing.py:690-780](), [cpp/arcticdb/processing/clause.hpp:369-436]()

## Performance Optimization

### Pipeline Optimization

The Query Builder supports two optimization strategies:

- `PipelineOptimisation.SPEED`: Prioritizes execution speed
- `PipelineOptimisation.MEMORY`: Prioritizes memory efficiency

```python
q = QueryBuilder()
q.optimise_for_memory()  # or q.optimise_for_speed()
```

Sources: [python/arcticdb/version_store/processing.py:855-868]()

### Expression Optimization

The C++ processing engine optimizes expression evaluation through:
- Lazy evaluation of expressions
- Bitset-based filtering for efficient row selection
- Column-oriented processing for cache efficiency
- Memory-mapped access patterns

Sources: [cpp/arcticdb/processing/clause.cpp:134-163](), [cpp/arcticdb/processing/clause.cpp:445-501]()

---

# Page: Data Operations

# Data Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/entity/types.hpp](cpp/arcticdb/entity/types.hpp)
- [cpp/arcticdb/pipeline/frame_utils.cpp](cpp/arcticdb/pipeline/frame_utils.cpp)
- [cpp/arcticdb/pipeline/frame_utils.hpp](cpp/arcticdb/pipeline/frame_utils.hpp)
- [cpp/arcticdb/pipeline/index_utils.cpp](cpp/arcticdb/pipeline/index_utils.cpp)
- [cpp/arcticdb/pipeline/index_utils.hpp](cpp/arcticdb/pipeline/index_utils.hpp)
- [cpp/arcticdb/pipeline/input_tensor_frame.hpp](cpp/arcticdb/pipeline/input_tensor_frame.hpp)
- [cpp/arcticdb/pipeline/write_frame.cpp](cpp/arcticdb/pipeline/write_frame.cpp)
- [cpp/arcticdb/python/python_to_tensor_frame.cpp](cpp/arcticdb/python/python_to_tensor_frame.cpp)
- [cpp/arcticdb/python/python_to_tensor_frame.hpp](cpp/arcticdb/python/python_to_tensor_frame.hpp)
- [cpp/arcticdb/version/version_utils.cpp](cpp/arcticdb/version/version_utils.cpp)
- [python/arcticdb/util/tasks.py](python/arcticdb/util/tasks.py)
- [python/tests/hypothesis/arcticdb/test_append.py](python/tests/hypothesis/arcticdb/test_append.py)
- [python/tests/hypothesis/arcticdb/test_sort_merge.py](python/tests/hypothesis/arcticdb/test_sort_merge.py)
- [python/tests/integration/arcticdb/version_store/test_num_storage_operations.py](python/tests/integration/arcticdb/version_store/test_num_storage_operations.py)
- [python/tests/integration/arcticdb/version_store/test_update_with_date_range.py](python/tests/integration/arcticdb/version_store/test_update_with_date_range.py)
- [python/tests/nonreg/arcticdb/version_store/test_nonreg_specific.py](python/tests/nonreg/arcticdb/version_store/test_nonreg_specific.py)
- [python/tests/unit/arcticdb/version_store/test_append.py](python/tests/unit/arcticdb/version_store/test_append.py)
- [python/tests/unit/arcticdb/version_store/test_deletion.py](python/tests/unit/arcticdb/version_store/test_deletion.py)
- [python/tests/unit/arcticdb/version_store/test_update.py](python/tests/unit/arcticdb/version_store/test_update.py)
- [python/tests/unit/arcticdb/version_store/test_write.py](python/tests/unit/arcticdb/version_store/test_write.py)

</details>



This document covers ArcticDB's core data manipulation operations: append, update, and delete. These operations enable modification of stored data while maintaining version history and ensuring data consistency within the column store architecture.

For information about initial data ingestion, see [Data Processing](#6). For query operations and reading data, see [Query Builder](#6.2).

## Overview

Data operations in ArcticDB are implemented through the `Library` class interface and processed by the underlying version store engine. All operations maintain ArcticDB's versioned storage model and support both synchronous and asynchronous execution patterns.

### Core Operations Architecture

```mermaid
graph TB
    subgraph "Python API Layer"
        LibraryClass["Library Class"]
        AppendMethod["append()"]
        UpdateMethod["update()"] 
        DeleteMethod["delete()"]
    end
    
    subgraph "Version Store Engine"
        NativeVersionStore["NativeVersionStore"]
        VersionStoreOps["Version Store Operations"]
        IndexValidation["Index Validation"]
        SortingValidation["Sorting Validation"]
    end
    
    subgraph "Pipeline Processing"
        FrameUtils["frame_utils.hpp"]
        WriteFrame["write_frame.cpp"]
        AppendFrame["append_frame()"]
        UpdateFrame["update processing"]
        IndexUtils["index_utils.hpp"]
    end
    
    subgraph "Storage Layer"
        SliceAndWrite["slice_and_write()"]
        WriteSlices["write_slices()"]
        AsyncRewrite["async_rewrite_partial_segment()"]
        StreamSink["StreamSink"]
    end
    
    LibraryClass --> AppendMethod
    LibraryClass --> UpdateMethod
    LibraryClass --> DeleteMethod
    
    AppendMethod --> NativeVersionStore
    UpdateMethod --> NativeVersionStore
    DeleteMethod --> NativeVersionStore
    
    NativeVersionStore --> VersionStoreOps
    VersionStoreOps --> IndexValidation
    VersionStoreOps --> SortingValidation
    
    VersionStoreOps --> WriteFrame
    WriteFrame --> AppendFrame
    WriteFrame --> FrameUtils
    WriteFrame --> IndexUtils
    
    WriteFrame --> SliceAndWrite
    SliceAndWrite --> WriteSlices
    WriteFrame --> AsyncRewrite
    WriteSlices --> StreamSink
    AsyncRewrite --> StreamSink
```

Sources: [python/arcticdb/version_store/library.py](), [cpp/arcticdb/pipeline/write_frame.cpp](), [cpp/arcticdb/pipeline/frame_utils.hpp]()

## Append Operations

Append operations add new data to existing symbols, extending the time series or dataset. The append process validates index continuity and handles schema evolution when dynamic schemas are enabled.

### Append Data Flow

```mermaid
graph TB
    subgraph "Input Processing"
        PythonData["Python DataFrame/Series"]
        InputTensorFrame["InputTensorFrame"]
        FrameNormalization["Frame Normalization"]
    end
    
    subgraph "Validation Layer"
        IndexContinuity["Index Continuity Check"]
        SchemaValidation["Schema Validation"]
        SortOrderCheck["Sort Order Validation"]
    end
    
    subgraph "Append Processing"
        AppendFrameFunc["append_frame()"]
        IndexSegmentReader["IndexSegmentReader"]
        ExistingSlices["existing_slices"]
        SliceAndWriteOp["slice_and_write()"]
    end
    
    subgraph "Storage Operations"
        WriteIndexOp["write_index()"]
        IndexWriter["IndexWriter"]
        StreamSink["StreamSink"]
    end
    
    PythonData --> InputTensorFrame
    InputTensorFrame --> FrameNormalization
    FrameNormalization --> IndexContinuity
    
    IndexContinuity --> SchemaValidation
    SchemaValidation --> SortOrderCheck
    SortOrderCheck --> AppendFrameFunc
    
    AppendFrameFunc --> IndexSegmentReader
    IndexSegmentReader --> ExistingSlices
    AppendFrameFunc --> SliceAndWriteOp
    
    ExistingSlices --> WriteIndexOp
    SliceAndWriteOp --> WriteIndexOp
    WriteIndexOp --> IndexWriter
    IndexWriter --> StreamSink
```

The `append_frame` function performs critical validation checks:

- **Index Continuity**: For timestamp indexes, validates that the first index value in the new data follows the last index value in existing data
- **Sort Order**: Ensures appended data maintains the same sort order as existing data unless `ignore_sort_order` is enabled
- **Schema Compatibility**: When `dynamic_schema` is true, allows schema evolution during append

Sources: [cpp/arcticdb/pipeline/write_frame.cpp:203-242](), [python/tests/unit/arcticdb/version_store/test_append.py:21-33]()

### Append Implementation Details

Key functions and classes involved in append operations:

- **`Library.append()`**: Python API entry point with parameters for `write_if_missing`, `prune_previous_version`, `validate_index`
- **`append_frame()`**: Core C++ implementation in [cpp/arcticdb/pipeline/write_frame.cpp:203-242]()
- **`IndexSegmentReader`**: Reads existing index information for validation
- **`unfiltered_index()`**: Retrieves existing slice and key information

The append operation creates new data segments and merges them with existing index entries, maintaining temporal ordering and version history.

Sources: [cpp/arcticdb/pipeline/write_frame.cpp](), [cpp/arcticdb/pipeline/index_utils.hpp:30-35]()

## Update Operations

Update operations modify existing data within specified index ranges while preserving data outside the update range. Updates can be performed with or without date range restrictions and support both in-place modifications and partial segment rewrites.

### Update Processing Flow

```mermaid
graph TB
    subgraph "Update Input"
        UpdateData["Update DataFrame"]
        DateRangeParam["date_range parameter"]
        UpdateValidation["Update Validation"]
    end
    
    subgraph "Segment Analysis"
        AffectedSegments["Identify Affected Segments"]
        SegmentPart["AffectedSegmentPart"]
        PartialRewrite["partial_rewrite_row_range()"]
    end
    
    subgraph "Rewrite Operations"
        AsyncRewritePartial["async_rewrite_partial_segment()"]
        SegmentTruncate["segment.truncate()"]
        NewSliceCreation["New Slice Creation"]
    end
    
    subgraph "Index Management"
        IndexRangeUpdate["IndexRange Update"]
        SliceAndKeyUpdate["SliceAndKey Update"]
        VersionUpdate["Version Update"]
    end
    
    UpdateData --> UpdateValidation
    DateRangeParam --> UpdateValidation
    UpdateValidation --> AffectedSegments
    
    AffectedSegments --> SegmentPart
    SegmentPart --> PartialRewrite
    PartialRewrite --> AsyncRewritePartial
    
    AsyncRewritePartial --> SegmentTruncate
    SegmentTruncate --> NewSliceCreation
    NewSliceCreation --> IndexRangeUpdate
    
    IndexRangeUpdate --> SliceAndKeyUpdate
    SliceAndKeyUpdate --> VersionUpdate
```

The update process involves several key steps:

1. **Affected Segment Identification**: Determines which stored segments overlap with the update range
2. **Partial Segment Rewriting**: For segments partially affected by the update, creates new segments containing only the unaffected portions
3. **New Data Integration**: Writes new segments containing the updated data
4. **Index Reconstruction**: Updates the index to reference the new segment layout

Sources: [cpp/arcticdb/pipeline/write_frame.cpp:244-308](), [python/tests/unit/arcticdb/version_store/test_update.py:53-71]()

### Update Sorting and Validation

Update operations enforce strict sorting requirements:

- **Existing Data Sorting**: The existing symbol must have `ASCENDING` sort order
- **Update Data Sorting**: The update data must also have `ASCENDING` sort order
- **Sort Order Preservation**: Updates that would break sort order are rejected with `SortingException`

The `test_update_sortedness_checks` test validates these constraints across different combinations of existing and update data sort orders.

Sources: [python/tests/unit/arcticdb/version_store/test_update.py:546-595](), [arcticdb_ext.exceptions.SortingException]()

## Delete Operations

Delete operations remove data from symbols, supporting both complete symbol deletion and date range-specific deletion. The deletion system integrates with ArcticDB's tombstone mechanism and version management.

### Deletion Types and Implementation

```mermaid
graph TB
    subgraph "Delete Operations"
        DeleteSymbol["delete(symbol)"]
        DeleteDateRange["delete(symbol, date_range)"]
        DeleteVersion["delete_version(symbol, version)"]
        DeleteSnapshot["delete_snapshot(name)"]
    end
    
    subgraph "Tombstone System"
        TombstoneCreation["Tombstone Creation"]
        DelayedDeletes["Delayed Deletes"]
        PrunePrevious["prune_previous_version"]
    end
    
    subgraph "Storage Cleanup"
        KeyDeletion["Key Deletion"]
        DataSegmentRemoval["Data Segment Removal"]
        IndexCleanup["Index Cleanup"]
    end
    
    subgraph "Version Management"
        VersionPruning["Version Pruning"]
        SnapshotHandling["Snapshot Handling"]
        VersionMap["Version Map Update"]
    end
    
    DeleteSymbol --> TombstoneCreation
    DeleteDateRange --> TombstoneCreation
    DeleteVersion --> TombstoneCreation
    DeleteSnapshot --> KeyDeletion
    
    TombstoneCreation --> DelayedDeletes
    TombstoneCreation --> PrunePrevious
    
    DelayedDeletes --> KeyDeletion
    PrunePrevious --> KeyDeletion
    KeyDeletion --> DataSegmentRemoval
    DataSegmentRemoval --> IndexCleanup
    
    DeleteVersion --> VersionPruning
    VersionPruning --> SnapshotHandling
    SnapshotHandling --> VersionMap
```

### Delete Configuration Options

The deletion behavior is controlled by several configuration parameters:

- **`use_tombstones`**: Enables tombstone-based deletion tracking
- **`delayed_deletes`**: Controls whether deletions are processed immediately or deferred
- **`prune_previous_version`**: Automatically removes previous versions during operations

These settings affect how data is removed from storage and whether previous versions remain accessible.

Sources: [python/tests/unit/arcticdb/version_store/test_deletion.py:169-184](), [cpp/arcticdb/storage]()

### Snapshot and Version Deletion

Special deletion operations handle version management:

- **`delete_version(symbol, version_id)`**: Removes specific versions while preserving others
- **`delete_snapshot(snapshot_name)`**: Removes named snapshots and associated version references
- **`_prune_previous_versions()`**: Removes versions older than specified time thresholds

The version deletion system ensures that removing versions doesn't break snapshot consistency or leave orphaned data segments.

Sources: [python/tests/unit/arcticdb/version_store/test_deletion.py:67-99](), [python/tests/unit/arcticdb/version_store/test_deletion.py:137-167]()

## Error Handling and Validation

All data operations include comprehensive validation and error handling:

### Common Validation Checks

| Operation | Validation | Exception Type |
|-----------|------------|----------------|
| Append | Index continuity | `SortingException` |
| Append | Schema compatibility | `NormalizationException` |
| Update | Sort order consistency | `SortingException` |
| Update | Range index compatibility | `InternalException` |
| All | Pickled data operations | `InternalException` |

### Index Validation Patterns

The codebase implements consistent index validation across operations:

- **Range Index Handling**: Special logic for pandas `RangeIndex` with step size validation
- **Multi-Index Support**: Complex validation for hierarchical indexes
- **Timestamp Index Continuity**: Ensures temporal consistency in time series data

Sources: [python/tests/unit/arcticdb/version_store/test_append.py:35-58](), [python/tests/unit/arcticdb/version_store/test_update.py:597-625]()

## Performance and Optimization

Data operations leverage several optimization strategies:

### Parallel Processing

- **`write_slices()`**: Utilizes `folly::window()` for batch processing of segments
- **Async Operations**: `async_rewrite_partial_segment()` enables non-blocking segment rewrites  
- **Thread Pool Management**: Configurable through `VersionStore.BatchWriteWindow` setting

### Memory Management

- **Segment Reuse**: Partial updates reuse existing segment data where possible
- **Sparse Data Handling**: Optimized processing for columns with missing values
- **Buffer Management**: `ChunkedBuffer` provides efficient memory allocation for large datasets

Sources: [cpp/arcticdb/pipeline/write_frame.cpp:137-167](), [cpp/arcticdb/pipeline/frame_utils.hpp:81-95]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [build_tooling/prep_cpp_build.sh](build_tooling/prep_cpp_build.sh)
- [cpp/CMake/PythonUtils.cmake](cpp/CMake/PythonUtils.cmake)
- [cpp/CMakeLists.txt](cpp/CMakeLists.txt)
- [cpp/CMakePresets.json](cpp/CMakePresets.json)
- [cpp/arcticdb/CMakeLists.txt](cpp/arcticdb/CMakeLists.txt)
- [cpp/arcticdb/column_store/test/benchmark_memory_segment.cpp](cpp/arcticdb/column_store/test/benchmark_memory_segment.cpp)
- [cpp/arcticdb/storage/s3/s3_client_interface.hpp](cpp/arcticdb/storage/s3/s3_client_interface.hpp)
- [cpp/third_party/CMakeLists.txt](cpp/third_party/CMakeLists.txt)
- [python/tests/unit/arcticdb/version_store/test_fork.py](python/tests/unit/arcticdb/version_store/test_fork.py)

</details>



This document covers ArcticDB's build configuration, dependency management, and compilation setup. The build system is responsible for compiling the C++ core library, creating Python bindings, managing dependencies, and supporting cross-platform development.

For information about CI/CD workflows and automated testing, see [CI/CD Pipeline](#7.2). For Python package configuration and distribution, see [Package Setup](#7.3).

## Build Architecture Overview

ArcticDB uses a multi-layered build system centered around CMake, with different dependency management strategies depending on the target environment. The build produces both static C++ libraries and Python extension modules.

### Build System Components

```mermaid
graph TB
    subgraph "Build Configuration"
        RootCMake["CMakeLists.txt<br/>Root Configuration"]
        ArcticCMake["arcticdb/CMakeLists.txt<br/>Core Library"]
        ThirdPartyCMake["third_party/CMakeLists.txt<br/>Vendored Dependencies"]
        ProtoCMake["proto/CMakeLists.txt<br/>Protocol Buffers"]
    end
    
    subgraph "Dependency Management"
        Vcpkg["vcpkg<br/>Package Manager"]
        Conda["conda-forge<br/>Environment"]
        GitSubmodules[".gitmodules<br/>Git Submodules"]
    end
    
    subgraph "Build Targets"
        CoreObject["arcticdb_core_object<br/>Object Library"]
        CoreStatic["arcticdb_core_static<br/>Static Library"]
        CoreShared["arcticdb_core<br/>Shared Library"]
        PythonLib["arcticdb_python<br/>Python Bindings"]
        ExtModule["arcticdb_ext<br/>Python Extension"]
        Tests["test_unit_arcticdb<br/>Unit Tests"]
    end
    
    subgraph "Platform Support"
        WindowsPreset["windows-cl-debug<br/>MSVC Build"]
        LinuxPreset["linux-debug<br/>GCC/Clang Build"]
        MacosPreset["macos-debug<br/>Apple Clang Build"]
        CondaPreset["*-conda-*<br/>Conda Builds"]
    end
    
    RootCMake --> ArcticCMake
    RootCMake --> ThirdPartyCMake
    RootCMake --> ProtoCMake
    
    Vcpkg --> CoreObject
    Conda --> CoreObject
    GitSubmodules --> ThirdPartyCMake
    
    CoreObject --> CoreStatic
    CoreObject --> CoreShared
    CoreStatic --> PythonLib
    PythonLib --> ExtModule
    CoreStatic --> Tests
    
    WindowsPreset --> ExtModule
    LinuxPreset --> ExtModule
    MacosPreset --> ExtModule
    CondaPreset --> ExtModule
```

**Sources:** [cpp/CMakeLists.txt:1-152](), [cpp/arcticdb/CMakeLists.txt:120-137](), [cpp/CMakePresets.json:1-184]()

### Build Target Dependencies

```mermaid
graph TB
    subgraph "Third Party Libraries"
        Pybind11["pybind11<br/>Python Bindings"]
        AWSSDK["AWSSDK<br/>S3 Support"]
        Boost["Boost<br/>Utilities"]
        Folly["Folly<br/>Facebook Libraries"]
        ProtoBuf["protobuf<br/>Serialization"]
        LZ4["LZ4<br/>Compression"]
        Zstd["zstd<br/>Compression"]
        MongoDB["mongocxx<br/>MongoDB Client"]
        Azure["azure-storage-blobs-cpp<br/>Azure Support"]
    end
    
    subgraph "Core Build Targets"
        ProtoTarget["arcticdb_proto<br/>Generated Protobuf"]
        CoreObjectTarget["arcticdb_core_object<br/>Compiled Objects"]
        CoreStaticTarget["arcticdb_core_static<br/>Static Library"]
        PythonTarget["arcticdb_python<br/>Python Integration"]
        ExtTarget["arcticdb_ext<br/>Python Module"]
    end
    
    subgraph "Test Targets"
        UnitTests["test_unit_arcticdb<br/>C++ Unit Tests"]
        Benchmarks["benchmark targets<br/>Performance Tests"]
    end
    
    Pybind11 --> CoreObjectTarget
    AWSSDK --> CoreObjectTarget
    Boost --> CoreObjectTarget
    Folly --> CoreObjectTarget
    ProtoBuf --> ProtoTarget
    ProtoTarget --> CoreObjectTarget
    LZ4 --> CoreObjectTarget
    Zstd --> CoreObjectTarget
    MongoDB --> CoreObjectTarget
    Azure --> CoreObjectTarget
    
    CoreObjectTarget --> CoreStaticTarget
    CoreStaticTarget --> PythonTarget
    PythonTarget --> ExtTarget
    CoreStaticTarget --> UnitTests
    CoreStaticTarget --> Benchmarks
```

**Sources:** [cpp/arcticdb/CMakeLists.txt:6-47](), [cpp/arcticdb/CMakeLists.txt:693-773]()

## CMake Configuration Structure

The build system is organized into a hierarchical CMake structure with the root configuration managing global settings and subdirectories handling specific components.

### Root CMake Configuration

The root `CMakeLists.txt` establishes fundamental build parameters and project-wide settings:

```mermaid
graph TB
    subgraph "Root Configuration"
        ProjectSetup["project(arcticdb VERSION 0.0.1)<br/>C++20 Standard"]
        GlobalOptions["Global Build Options<br/>PIC, Extensions, Modules"]
        SanitizerConfig["Sanitizer Configuration<br/>Address/Thread/UB"]
        PlatformConfig["Platform-Specific Setup<br/>Windows/Linux/macOS"]
    end
    
    subgraph "Compiler Configuration"
        MSVCSettings["MSVC Settings<br/>/W4, /WX, /bigobj"]
        GCCSettings["GCC/Clang Settings<br/>-Wall, -Wextra, -Werror"]
        DebugSettings["Debug Configuration<br/>-ggdb, --coverage"]
        ReleaseSettings["Release Configuration<br/>-O3, -DNDEBUG"]
    end
    
    subgraph "Python Integration"
        PythonUtils["PythonUtils.cmake<br/>Python Detection"]
        Pybind11Setup["pybind11 Configuration<br/>Module vs Development"]
        StaticLinking["Static Library Handling<br/>Python_USE_STATIC_LIBS"]
    end
    
    ProjectSetup --> GlobalOptions
    GlobalOptions --> SanitizerConfig
    SanitizerConfig --> PlatformConfig
    
    PlatformConfig --> MSVCSettings
    PlatformConfig --> GCCSettings
    MSVCSettings --> DebugSettings
    GCCSettings --> DebugSettings
    DebugSettings --> ReleaseSettings
    
    PythonUtils --> Pybind11Setup
    Pybind11Setup --> StaticLinking
```

**Sources:** [cpp/CMakeLists.txt:1-24](), [cpp/CMakeLists.txt:77-111](), [cpp/CMakeLists.txt:124-152]()

### Core Library Configuration

The main library configuration defines the primary build targets and their interdependencies:

| Target | Type | Purpose | Key Dependencies |
|--------|------|---------|------------------|
| `arcticdb_core_object` | Object Library | Compiled source files | All third-party libraries |
| `arcticdb_core_static` | Static Library | Linkable static library | `arcticdb_core_object` |
| `arcticdb_core` | Shared Library | Dynamic library | `arcticdb_core_object` + AWS SDK |
| `arcticdb_python` | Static Library | Python integration layer | `arcticdb_core_static` |
| `arcticdb_ext` | Python Module | Final Python extension | `arcticdb_python` |

**Sources:** [cpp/arcticdb/CMakeLists.txt:555-923]()

## Dependency Management

ArcticDB supports two primary dependency management strategies: vcpkg for standalone builds and conda for integrated environments.

### vcpkg vs Conda Configuration

```mermaid
graph TB
    subgraph "vcpkg Strategy"
        VcpkgToolchain["vcpkg.cmake<br/>Toolchain File"]
        VcpkgPackages["Package Registry<br/>find_package() calls"]
        VcpkgTriplet["x64-windows-static-msvc<br/>x64-linux<br/>x64-osx"]
        VcpkgOverlays["custom-triplets<br/>Overlay Configuration"]
    end
    
    subgraph "Conda Strategy"
        CondaFlag["ARCTICDB_USING_CONDA<br/>Build Flag"]
        CondaPackages["conda-forge<br/>Pre-built Packages"]
        CondaHeaders["System Headers<br/>GLOG_USE_GLOG_EXPORT"]
        VendoredSources["Vendored Sources<br/>third_party/"]
    end
    
    subgraph "Conditional Logic"
        CondaCheck["if(ARCTICDB_USING_CONDA)"]
        LibrarySelection["Library Target Selection<br/>Static vs Shared"]
        CompileDefinitions["Compile Definitions<br/>Feature Flags"]
    end
    
    VcpkgToolchain --> VcpkgPackages
    VcpkgPackages --> VcpkgTriplet
    VcpkgTriplet --> VcpkgOverlays
    
    CondaFlag --> CondaPackages
    CondaPackages --> CondaHeaders
    CondaHeaders --> VendoredSources
    
    CondaCheck --> LibrarySelection
    LibrarySelection --> CompileDefinitions
```

**Sources:** [cpp/arcticdb/CMakeLists.txt:56-88](), [cpp/CMakePresets.json:15-57]()

### Key Dependencies

The following table summarizes the major dependencies and their selection logic:

| Library | vcpkg Target | Conda Target | Usage |
|---------|--------------|--------------|-------|
| MongoDB | `mongo::mongocxx_static` | `mongo::mongocxx_shared` | Document storage backend |
| zstd | `zstd::libzstd_static` | `zstd::libzstd_shared` | Data compression |
| pybind11 | `pybind11::module` | System package | Python bindings |
| LMDB | Vendored in `third_party/` | System package | Local storage backend |
| AWS SDK | `AWSSDK::s3` | System package | S3 storage backend |
| Folly | `Folly::folly` | System package | Facebook utilities |

**Sources:** [cpp/arcticdb/CMakeLists.txt:56-88](), [cpp/third_party/CMakeLists.txt:1-10]()

## Platform-Specific Configuration

ArcticDB supports cross-platform compilation with platform-specific optimizations and configurations managed through CMake presets.

### CMake Presets Structure

```mermaid
graph TB
    subgraph "Base Presets"
        Common["common<br/>OS-agnostic base"]
        CommonVcpkg["common_vcpkg<br/>vcpkg toolchain"]
        CommonConda["common_conda<br/>conda environment"]
    end
    
    subgraph "Platform Presets"
        Windows["windows<br/>Ninja generator"]
        Linux["linux<br/>Unix Makefiles"]
        Darwin["darwin<br/>macOS base"]
        Macos["macos<br/>ARM64 specific"]
    end
    
    subgraph "Configuration Matrix"
        WindowsDebug["windows-cl-debug<br/>MSVC Debug"]
        WindowsRelease["windows-cl-release<br/>MSVC Release"]
        LinuxDebug["linux-debug<br/>GCC Debug"]
        LinuxRelease["linux-release<br/>GCC Release"]
        MacosDebug["macos-debug<br/>Clang Debug"]
        MacosRelease["macos-release<br/>Clang Release"]
    end
    
    Common --> CommonVcpkg
    Common --> CommonConda
    CommonVcpkg --> Windows
    CommonVcpkg --> Linux
    CommonVcpkg --> Darwin
    CommonConda --> Windows
    CommonConda --> Linux
    CommonConda --> Darwin
    Darwin --> Macos
    
    Windows --> WindowsDebug
    Windows --> WindowsRelease
    Linux --> LinuxDebug
    Linux --> LinuxRelease
    Macos --> MacosDebug
    Macos --> MacosRelease
```

**Sources:** [cpp/CMakePresets.json:3-166]()

### Platform-Specific Compiler Settings

| Platform | Compiler | Key Flags | Specific Settings |
|----------|----------|-----------|-------------------|
| Windows MSVC | `cl` | `/W4 /WX /bigobj /Z7` | Static runtime, PDB generation |
| Linux GCC | `gcc` | `-Wall -Wextra -Werror -ggdb` | Position independent code |
| macOS Clang | `clang` | ARM64 architecture | `CMAKE_OSX_DEPLOYMENT_TARGET: 15.0` |
| Sanitizers | `clang` | `-fsanitize=address,thread,undefined` | LLD linker required |

**Sources:** [cpp/CMakeLists.txt:77-111](), [cpp/CMakeLists.txt:25-75]()

## Python Integration

The build system includes sophisticated Python detection and binding compilation to ensure compatibility across different Python environments.

### Python Detection Strategy

```mermaid
graph TB
    subgraph "Python Detection Logic"
        DevModeCheck["ARCTICDB_FIND_PYTHON_DEV_MODE<br/>Environment Variable"]
        CMakeVersion["CMAKE_VERSION >= 3.15<br/>Version Check"]
        PlatformCheck["WIN32 Platform Check<br/>Static vs Dynamic"]
        StaticLibs["Python_USE_STATIC_LIBS<br/>Static Linking Flag"]
    end
    
    subgraph "FindPython Strategy"
        DevelopmentModule["Development.Module<br/>Granular Component"]
        Development["Development<br/>Full Component"]
        Pybind11Fallback["pybind11 Detection<br/>Legacy Fallback"]
    end
    
    subgraph "Python Targets"
        PythonModule["Python::Module<br/>CMake Target"]
        PythonPython["Python::Python<br/>Full Target"]
        Pybind11Module["pybind11::module<br/>Wrapper Target"]
    end
    
    DevModeCheck --> CMakeVersion
    CMakeVersion --> PlatformCheck
    PlatformCheck --> StaticLibs
    
    StaticLibs --> DevelopmentModule
    PlatformCheck --> Development
    CMakeVersion --> Pybind11Fallback
    
    DevelopmentModule --> PythonModule
    Development --> PythonPython
    Pybind11Fallback --> Pybind11Module
```

**Sources:** [cpp/CMake/PythonUtils.cmake:103-162]()

### Python Extension Compilation

The `arcticdb_ext` target represents the final Python extension module with specific compilation and linking requirements:

```mermaid
graph TB
    subgraph "Extension Module Setup"
        Pybind11Module["pybind11_add_module(arcticdb_ext)<br/>Python Module Configuration"]
        ModuleFiles["python/python_module.cpp<br/>python/arctic_version.cpp"]
        LinkageFlags["Symbol Visibility<br/>--exclude-libs,ALL"]
        DebugSymbols["Windows Debug Symbols<br/>/DEBUG /OPT:REF"]
    end
    
    subgraph "Installation Targets"
        InstallTarget["install(TARGETS arcticdb_ext)<br/>Python_Lib Component"]
        CustomInstall["install_arcticdb_ext<br/>Custom Target"]
        SymbolStripping["Strip Unneeded Symbols<br/>Release Optimization"]
    end
    
    subgraph "Platform Handling"
        WindowsHandling["Windows DLL Copying<br/>TARGET_RUNTIME_DLLS"]
        LinuxHandling["Linux Symbol Hiding<br/>-fvisibility=hidden"]
        MacosHandling["macOS Compatibility<br/>_LIBCPP_DISABLE_AVAILABILITY"]
    end
    
    Pybind11Module --> ModuleFiles
    ModuleFiles --> LinkageFlags
    LinkageFlags --> DebugSymbols
    
    DebugSymbols --> InstallTarget
    InstallTarget --> CustomInstall
    CustomInstall --> SymbolStripping
    
    LinkageFlags --> WindowsHandling
    LinkageFlags --> LinuxHandling
    LinkageFlags --> MacosHandling
```

**Sources:** [cpp/arcticdb/CMakeLists.txt:870-923]()

## Build Process and Tooling

The build system includes helper scripts and automation tools to streamline the development workflow across different environments.

### Build Preparation Script

The `prep_cpp_build.sh` script handles platform-specific build preparation:

```mermaid
graph TB
    subgraph "Platform Detection"
        UnameCheck["uname -a detection<br/>Microsoft/MINGW/Other"]
        WindowsPath["Windows Path Handling<br/>MSYS symlinks"]
        UnixPath["Unix Path Handling<br/>Direct symlinks"]
    end
    
    subgraph "Windows Setup"
        VcpkgFetch["vcpkg fetch<br/>VCPKG_INSTALLATION_ROOT"]
        BuildDirSetup["Build Directory<br/>ARCTICDB_BUILD_DIR"]
        CompactExe["compact.exe<br/>Disk Compression"]
        PackagesDir["Packages Directory<br/>ARCTICDB_VCPKG_PACKAGES_DIR"]
    end
    
    subgraph "Unix Setup"
        DirectoryCheck["Build Directory Check<br/>-d test"]
        SymlinkCreation["Symlink Creation<br/>ln -s"]
        CibuildwheelPath["cibuildwheel Path<br/>/host prefix"]
    end
    
    UnameCheck --> WindowsPath
    UnameCheck --> UnixPath
    
    WindowsPath --> VcpkgFetch
    VcpkgFetch --> BuildDirSetup
    BuildDirSetup --> CompactExe
    CompactExe --> PackagesDir
    
    UnixPath --> DirectoryCheck
    DirectoryCheck --> SymlinkCreation
    SymlinkCreation --> CibuildwheelPath
```

**Sources:** [build_tooling/prep_cpp_build.sh:1-48]()

### Git Submodules Configuration

ArcticDB manages several key dependencies as Git submodules for version control and reproducible builds:

| Submodule | Repository | Purpose |
|-----------|------------|---------|
| `pybind11` | `https://github.com/pybind/pybind11.git` | Python binding framework |
| `lmdb` | `https://github.com/LMDB/lmdb.git` | Lightning Memory-Mapped Database |
| `lmdbxx` | `https://github.com/bendiken/lmdbxx.git` | C++ LMDB wrapper |
| `recycle` | `https://github.com/steinwurf/recycle.git` | Memory pool allocator |
| `rapidcheck` | `https://github.com/emil-e/rapidcheck.git` | Property-based testing |
| `vcpkg` | `https://github.com/microsoft/vcpkg.git` | Package manager |
| `entt` | `https://github.com/skypjack/entt.git` | Entity-Component-System |

**Sources:** [.gitmodules:1-22]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/run_local_pytest/action.yml](.github/actions/run_local_pytest/action.yml)
- [.github/workflows/cibw_docker_image.yml](.github/workflows/cibw_docker_image.yml)
- [.gitmodules](.gitmodules)
- [asv.conf.json](asv.conf.json)
- [build_tooling/build_many_linux_image.sh](build_tooling/build_many_linux_image.sh)
- [cpp/arcticdb/CMakeLists.txt](cpp/arcticdb/CMakeLists.txt)
- [cpp/arcticdb/arrow/arrow_output_frame.cpp](cpp/arcticdb/arrow/arrow_output_frame.cpp)
- [cpp/arcticdb/arrow/arrow_output_frame.hpp](cpp/arcticdb/arrow/arrow_output_frame.hpp)
- [cpp/arcticdb/arrow/arrow_utils.hpp](cpp/arcticdb/arrow/arrow_utils.hpp)
- [cpp/arcticdb/column_store/test/benchmark_memory_segment.cpp](cpp/arcticdb/column_store/test/benchmark_memory_segment.cpp)
- [cpp/arcticdb/column_store/test/test_column.cpp](cpp/arcticdb/column_store/test/test_column.cpp)
- [cpp/third_party/CMakeLists.txt](cpp/third_party/CMakeLists.txt)
- [cpp/vcpkg.json](cpp/vcpkg.json)
- [docs/mkdocs/docs/technical/contributing.md](docs/mkdocs/docs/technical/contributing.md)
- [environment-dev.yml](environment-dev.yml)
- [python/tests/integration/arcticdb/test_storage_lock.py](python/tests/integration/arcticdb/test_storage_lock.py)

</details>



This page documents how ArcticDB uses CMake as its build system. It covers the build configuration options, dependency management, target libraries, and platform-specific settings. For information about the CI/CD pipeline that uses this build system, see [CI/CD Pipeline](#7.2).

## Build System Architecture

ArcticDB uses CMake as its primary build system to compile the C++ core library and create Python bindings. The build system is organized into a hierarchy of CMake files, with the main configuration in the `cpp` directory.

```mermaid
graph TD
    subgraph "Build System Files"
        A["cpp/CMakeLists.txt"] -->|includes| B["cpp/arcticdb/CMakeLists.txt"]
        A -->|includes| C["cpp/third_party/CMakeLists.txt"]
        A -->|includes| D["cpp/proto/CMakeLists.txt"]
        A -->|imports| E["cpp/CMake/PythonUtils.cmake"]
    end

    subgraph "Configuration Files"
        F["cpp/CMakePresets.json"] -->|configures| A
        G["environment-dev.yml"] -->|conda deps| A
        H["cpp/vcpkg.json"] -->|vcpkg deps| A
    end

    subgraph "Build Outputs"
        A -->|produces| I["arcticdb_core"]
        A -->|produces| J["arcticdb_ext.so/.pyd"]
        A -->|produces| K["test_unit_arcticdb"]
    end
```

Sources: [cpp/CMakeLists.txt:1-152](), [cpp/arcticdb/CMakeLists.txt:1-1009](), [cpp/third_party/CMakeLists.txt:1-9](), [cpp/CMakePresets.json:1-158]()

## Build Configuration Methods

ArcticDB supports two main methods for dependency management and build configuration:

1. **vcpkg-based builds**: Uses Microsoft's vcpkg package manager for dependencies (default)
2. **conda-based builds**: Uses conda-forge packages for dependencies

This dual approach allows ArcticDB to be built both as a standard C++ project and as a conda package.

```mermaid
flowchart LR
    subgraph "Build Configuration Methods"
        A["CMake Configuration"] -->|ARCTICDB_USING_CONDA=0| B["vcpkg-based build"]
        A -->|ARCTICDB_USING_CONDA=1| C["conda-based build"]
    end

    B -->|Uses| D["cpp/vcpkg/..."]
    C -->|Uses| E["environment-dev.yml"]

    B -->|Outputs| F["Standard Binary"]
    C -->|Outputs| G["Conda-compatible Binary"]
```

Sources: [cpp/arcticdb/CMakeLists.txt:50-90](), [.github/workflows/build_with_conda.yml:52-59](), [docs/mkdocs/docs/technical/contributing.md:86-164]()

## CMake Presets

ArcticDB defines several CMake presets in `CMakePresets.json` to simplify configuration for different platforms and build types. These presets define common settings for building on different operating systems and with different dependency systems.

| Preset Name | Platform | Build Type | Dependency System | Description |
|-------------|----------|------------|-------------------|-------------|
| linux-debug | Linux | Debug | vcpkg | Debug build on Linux with vcpkg |
| linux-release | Linux | Release | vcpkg | Release build on Linux with vcpkg |
| linux-conda-debug | Linux | Debug | conda | Debug build on Linux with conda |
| linux-conda-release | Linux | Release | conda | Release build on Linux with conda |
| windows-cl-debug | Windows | Debug | vcpkg | Debug build on Windows with MSVC |
| windows-cl-release | Windows | Release | vcpkg | Release build on Windows with MSVC |
| darwin-conda-debug | macOS | Debug | conda | Debug build on macOS with conda |
| darwin-conda-release | macOS | Release | conda | Release build on macOS with conda |

Sources: [cpp/CMakePresets.json:1-158](), [docs/mkdocs/docs/technical/contributing.md:109-137]()

## Core Build Options

ArcticDB offers several build options to customize the build process:

```mermaid
flowchart TD
    subgraph "Core Build Options"
        A["TEST"] -->|"ON/OFF"| A1["Build unit tests"]
        B["BUILD_WITH_REMOTERY"] -->|"ON/OFF"| B1["Include Remotery for performance analysis"]
        C["SSL_LINK"] -->|"ON/OFF"| C1["Link against SSL libraries"]
        D["HIDE_LINKED_SYMBOLS"] -->|"ON/OFF"| D1["Hide symbols from linked libraries"]
        E["CMAKE_BUILD_TYPE"] -->|"Debug/Release/RelWithDebInfo"| E1["Build type configuration"]
        F["ARCTICDB_USE_PCH"] -->|"ON/OFF"| F1["Use precompiled headers"]
        G["ARCTICDB_USING_CONDA"] -->|"ON/OFF"| G1["Use conda for dependencies"]
        H["ARCTICDB_SANITIZER_FLAGS"] -->|"Various"| H1["Sanitizer flags for debugging"]
    end
```

Sources: [cpp/arcticdb/CMakeLists.txt:1-4](), [cpp/CMakeLists.txt:17-53](), [cpp/arcticdb/CMakeLists.txt:133-148]()

### Compiler Flags and Sanitizers

ArcticDB provides several additional debugging and performance analysis tools through compile options:

```
Option                         | Description
-------------------------------|----------------------------------------------
ARCTICDB_USING_ADDRESS_SANITIZER | Enable AddressSanitizer for memory error detection
ARCTICDB_USING_THREAD_SANITIZER  | Enable ThreadSanitizer for concurrency issue detection
ARCTICDB_USING_UB_SANITIZER      | Enable Undefined Behavior Sanitizer
ARCTICDB_LOG_PERFORMANCE         | Enable performance logging
ARCTICDB_COUNT_ALLOCATIONS       | Track memory allocations (for debugging)
```

Sources: [cpp/CMakeLists.txt:25-75]()

## Dependency Management

### vcpkg-based Dependencies

When building with vcpkg (`ARCTICDB_USING_CONDA=OFF`), ArcticDB uses the following key dependencies:

```
- AWS SDK
- Boost
- fmt
- spdlog
- Folly
- MongoDB C++ driver
- Protocol Buffers
- Azure SDK
- LZ4 and zstd (compression)
- xxHash
- pybind11
```

### conda-based Dependencies

When building with conda (`ARCTICDB_USING_CONDA=ON`), dependencies are resolved through conda-forge packages listed in `environment-dev.yml`:

```
- Python build dependencies (cxx-compiler, c-compiler, cmake)
- Library dependencies (boost, aws-sdk-cpp, msgpack-c, lmdb, etc.)
- Python dependencies (numpy, pandas, pytest, etc.)
```

Sources: [cpp/arcticdb/CMakeLists.txt:12-48](), [cpp/arcticdb/CMakeLists.txt:673-752](), [environment-dev.yml:1-93](), [cpp/third_party/CMakeLists.txt:1-9]()

## Target Libraries Structure

ArcticDB's build system produces several libraries and executables:

```mermaid
graph TD
    subgraph "Target Libraries"
        A["arcticdb_core_object"] -->|static objects| B["arcticdb_core_static"]
        A -->|shared objects| C["arcticdb_core"]
        B -->|links to| D["arcticdb_python"]
        D -->|creates Python module| E["arcticdb_ext"]
        
        F["TEST=ON"] -->|enables| G["test_unit_arcticdb"]
        B -->|links to| G
    end
    
    subgraph "Library Dependencies"
        H["Core Libraries<br>(Boost, AWS SDK, etc.)"] -->|used by| A
        I["pybind11"] -->|used by| D
        J["Google Test"] -->|used by| G
    end
```

Sources: [cpp/arcticdb/CMakeLists.txt:112-129](), [cpp/arcticdb/CMakeLists.txt:538-541](), [cpp/arcticdb/CMakeLists.txt:776-787](), [cpp/arcticdb/CMakeLists.txt:795-833](), [cpp/arcticdb/CMakeLists.txt:847-868](), [cpp/arcticdb/CMakeLists.txt:912-1062]()

### Key Target Details

| Target | Type | Description |
|--------|------|-------------|
| arcticdb_core_object | OBJECT library | Contains all core C++ object files |
| arcticdb_core_static | STATIC library | Static library version of arcticdb_core |
| arcticdb_core | SHARED library | Shared library version of arcticdb_core |
| arcticdb_python | STATIC library | Python-specific binding code |
| arcticdb_ext | MODULE library | Python extension module (.so/.pyd) |
| test_unit_arcticdb | Executable | C++ unit tests (built when TEST=ON) |

Sources: [cpp/arcticdb/CMakeLists.txt:538-541](), [cpp/arcticdb/CMakeLists.txt:776-787](), [cpp/arcticdb/CMakeLists.txt:795-833](), [cpp/arcticdb/CMakeLists.txt:847-868](), [cpp/arcticdb/CMakeLists.txt:912-1062]()

## Python Integration

ArcticDB relies on Python integration for its primary interface. The build system finds and integrates with Python in several ways:

```mermaid
flowchart TD
    subgraph "Python Integration"
        A["FindPython"] -->|"Configuration options"| B["Python_EXECUTABLE<br>Python_ROOT_DIR"]
        A -->|"Finds"| C["Python Libraries<br>and Headers"]
        
        D["PythonUtils.cmake"] -->|"Enhanced<br>Python detection"| A
        
        C -->|"Used by"| E["pybind11"]
        E -->|"Provides binding<br>capabilities for"| F["arcticdb_python<br>arcticdb_ext"]
    end
```

Sources: [cpp/CMake/PythonUtils.cmake:1-164](), [cpp/arcticdb/CMakeLists.txt:847-868](), [docs/mkdocs/docs/technical/contributing.md:351-379]()

### Python-related Configuration Options

| Option | Description |
|--------|-------------|
| Python_EXECUTABLE | Path to the Python executable to use for building |
| Python_ROOT_DIR | The root directory of the Python installation |
| Python_USE_STATIC_LIBS | Whether to link against static Python libraries |
| ARCTICDB_PYTHON_EXPLICIT_LINK | Force explicit linking against Python (needed for MSVC builds) |

Sources: [cpp/CMake/PythonUtils.cmake:129-151](), [cpp/arcticdb/CMakeLists.txt:698-704](), [docs/mkdocs/docs/technical/contributing.md:351-379]()

## Platform-Specific Configuration

### Windows-specific Configuration

```
- Uses MSVC compiler flags (/W4, /wd4250, etc.)
- Defines Windows-specific macros (NOGDI, WIN32_LEAN_AND_MEAN, etc.)
- Uses /MT and /MTd runtime libraries
- Special handling for dynamic libraries
```

### Linux/macOS-specific Configuration

```
- Uses GCC/Clang compiler flags (-Wall, -Wextra, etc.)
- Configures visibility of symbols (-fvisibility=hidden)
- Platform-specific library linking (stdc++fs, dl, etc.)
```

Sources: [cpp/CMakeLists.txt:77-111](), [cpp/arcticdb/CMakeLists.txt:152-168](), [cpp/arcticdb/CMakeLists.txt:660-668](), [cpp/arcticdb/CMakeLists.txt:736-752]()

## Using the Build System

### Basic Build Commands

To build ArcticDB with default options:

```bash
# Configure (creates build files)
cmake -DTEST=OFF --preset linux-debug cpp

# Build
cmake --build --preset linux-debug
```

For a more complex build with custom options:

```bash
# Configure with options
cmake -DPython_EXECUTABLE=/path/to/python -DTEST=ON -DBUILD_WITH_REMOTERY=ON --preset linux-debug cpp

# Build specific target
cmake --build --preset linux-debug --target arcticdb_ext
```

Sources: [docs/mkdocs/docs/technical/contributing.md:52-64](), [docs/mkdocs/docs/technical/contributing.md:116-137]()

### Conda-based Build

For building with conda dependencies:

```bash
# Set environment variable
export ARCTICDB_USING_CONDA=1

# Configure with conda preset
cmake --preset linux-conda-debug cpp

# Build
cmake --build --preset linux-conda-debug
```

Sources: [docs/mkdocs/docs/technical/contributing.md:86-164](), [.github/workflows/build_with_conda.yml:52-66]()

## Continuous Integration Integration

ArcticDB's CI/CD pipeline uses these CMake configurations to build and test the project in various environments:

```mermaid
flowchart LR
    subgraph "CI/CD Build Process"
        A["GitHub Actions"] -->|"Triggers"| B["Build with conda job"]
        B -->|"Sets"| C["ARCTICDB_USING_CONDA=1"]
        C -->|"Runs"| D["pip install --no-build-isolation"]
        D -->|"Builds C++ binaries"| E["make arcticdb_rapidcheck_tests<br>make test_unit_arcticdb"]
        E -->|"Runs tests"| F["make test<br>pytest"]
    end
```

Sources: [.github/workflows/build_with_conda.yml:1-177]()

## Building Tests

To build and run C++ tests:

```bash
# Configure with TEST=ON
cmake -DPython_EXECUTABLE=/path/to/python -DTEST=ON --preset linux-debug cpp

# Build tests
cd cpp/out/linux-debug-build
make -j4 test_unit_arcticdb

# Run tests
make test  # or CTEST_OUTPUT_ON_FAILURE=1 make test for verbose output
```

Sources: [cpp/arcticdb/CMakeLists.txt:902-1062](), [docs/mkdocs/docs/technical/contributing.md:248-278]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/analysis_workflow.yml](.github/workflows/analysis_workflow.yml)
- [.github/workflows/automated_release.calculate_next_version.yml](.github/workflows/automated_release.calculate_next_version.yml)
- [.github/workflows/automated_release.check_pr_labels.yml](.github/workflows/automated_release.check_pr_labels.yml)
- [.github/workflows/automated_release.create_developmental_release.yml](.github/workflows/automated_release.create_developmental_release.yml)
- [.github/workflows/automated_release.create_release_branch.yml](.github/workflows/automated_release.create_release_branch.yml)
- [.github/workflows/automated_release.full_version_cron.yml](.github/workflows/automated_release.full_version_cron.yml)
- [.github/workflows/automated_release.rc_version.yml](.github/workflows/automated_release.rc_version.yml)
- [.github/workflows/benchmark_commits.yml](.github/workflows/benchmark_commits.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/build_docs_on_release.yml](.github/workflows/build_docs_on_release.yml)
- [.github/workflows/build_steps.yml](.github/workflows/build_steps.yml)
- [.github/workflows/build_with_conda.yml](.github/workflows/build_with_conda.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tag.yml](.github/workflows/tag.yml)
- [build_tooling/change_log.json](build_tooling/change_log.json)
- [build_tooling/parallel_test.sh](build_tooling/parallel_test.sh)
- [python/benchmarks/bi_benchmarks.py](python/benchmarks/bi_benchmarks.py)
- [python/benchmarks/comparison_benchmarks.py](python/benchmarks/comparison_benchmarks.py)
- [python/benchmarks/finalize_staged_data.py](python/benchmarks/finalize_staged_data.py)
- [python/tests/integration/arcticdb/test_persistent_storage.py](python/tests/integration/arcticdb/test_persistent_storage.py)
- [python/tests/util/storage_test.py](python/tests/util/storage_test.py)

</details>



This document describes ArcticDB's Continuous Integration and Continuous Deployment (CI/CD) system built on GitHub Actions. The pipeline handles multi-platform builds, comprehensive testing across different storage backends, performance benchmarking, and automated publishing to PyPI.

For information about the CMake build configuration, see [CMake Configuration](#7.1). For details about Python package setup, see [Package Setup](#7.3).

## Overview

The CI/CD pipeline is designed around a matrix-based approach that builds and tests ArcticDB across multiple platforms (Linux, Windows, macOS) and Python versions. The system supports both local storage testing (LMDB) and persistent storage testing (AWS S3, GCP), with comprehensive benchmarking and automated release management.

## Main Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to master/tags"]
        PR["Pull Requests"]
        Schedule["Scheduled Jobs"]
        Dispatch["Manual Dispatch"]
    end
    
    subgraph "Primary Workflows"
        MainBuild["build.yml<br/>Main Build & Test"]
        CondaBuild["build_with_conda.yml<br/>Conda-based Build"]
        Analysis["analysis_workflow.yml<br/>Benchmarking"]
        Publish["publish.yml<br/>PyPI Publishing"]
    end
    
    subgraph "Reusable Workflows"
        BuildSteps["build_steps.yml<br/>Compilation & Testing"]
        BenchmarkCommits["benchmark_commits.yml<br/>Performance Testing"]
        PersistentStorage["persistent_storage.yml<br/>Storage Testing"]
        EC2Jobs["ec2_runner_jobs.yml<br/>EC2 Management"]
    end
    
    Push --> MainBuild
    PR --> MainBuild
    Schedule --> Analysis
    Dispatch --> MainBuild
    Dispatch --> Analysis
    
    MainBuild --> BuildSteps
    MainBuild --> PersistentStorage
    Analysis --> BenchmarkCommits
    BenchmarkCommits --> EC2Jobs
    MainBuild --> Publish
```

**Main Build and Test Pipeline**

The primary workflow orchestrates the entire build and test process through a series of coordinated jobs:

```mermaid
graph TD
    subgraph "Configuration Phase"
        StorageType["storage_type<br/>Determine Storage Backend"]
        CommonConfig["common_config<br/>Platform Matrix Setup"]
        CibwImage["cibw_docker_image<br/>Docker Image Preparation"]
    end
    
    subgraph "Build Phase"
        CppLinux["cpp-test-linux<br/>C++ Tests"]
        CppWindows["cpp-test-windows<br/>C++ Tests"] 
        CppMacOS["cpp-test-macos<br/>C++ Tests"]
        WheelsLinux["build-python-wheels-linux<br/>Python Build & Test"]
        WheelsWindows["build-python-wheels-windows<br/>Python Build & Test"]
        WheelsMacOS["build-python-wheels-macos<br/>Python Build & Test"]
    end
    
    subgraph "Storage Testing"
        SeedLinux["persistent_storage_seed_linux<br/>Seed Test Data"]
        SeedWindows["persistent_storage_seed_windows<br/>Seed Test Data"]
        VerifyLinux["persistent_storage_verify_linux<br/>Verify Compatibility"]
        VerifyWindows["persistent_storage_verify_windows<br/>Verify Compatibility"]
        Cleanup["post_verify_cleanup<br/>Clean Storage"]
    end
    
    subgraph "Final Phase"
        CanMerge["can_merge<br/>Gate Check"]
        PublishJob["publish<br/>PyPI Publishing"]
    end
    
    StorageType --> CommonConfig
    CommonConfig --> CibwImage
    CommonConfig --> CppLinux
    CommonConfig --> CppWindows
    CommonConfig --> CppMacOS
    CommonConfig --> WheelsLinux
    CommonConfig --> WheelsWindows
    CommonConfig --> WheelsMacOS
    
    StorageType --> SeedLinux
    StorageType --> SeedWindows
    SeedLinux --> VerifyLinux
    SeedWindows --> VerifyWindows
    WheelsLinux --> VerifyLinux
    WheelsWindows --> VerifyWindows
    VerifyLinux --> Cleanup
    VerifyWindows --> Cleanup
    
    CppLinux --> CanMerge
    CppWindows --> CanMerge
    WheelsLinux --> CanMerge
    WheelsWindows --> CanMerge
    VerifyLinux --> CanMerge
    VerifyWindows --> CanMerge
    
    CanMerge --> PublishJob
```

Sources: [.github/workflows/build.yml:1-460](), [.github/workflows/build_steps.yml:1-467]()

## Build and Test Execution

The `build_steps.yml` workflow handles the core compilation and testing logic across all platforms:

### Compilation Process

The build process uses a consistent approach across platforms with platform-specific optimizations:

| Platform | Container/Runner | Compiler Setup | Cache Strategy |
|----------|------------------|----------------|----------------|
| Linux | `manylinux` container | GCC/Clang with sccache | S3 + GitHub Actions cache |
| Windows | `windows-latest` | MSVC 14.41 pinned | S3 + GitHub Actions cache |
| macOS | `macos-15` | Apple Clang | Local sccache |

The compilation phase includes:
- CMake preset configuration via `ARCTIC_CMAKE_PRESET` environment variable
- vcpkg dependency management with binary caching
- Parallel compilation using `CMAKE_BUILD_PARALLEL_LEVEL`
- Symbol file generation for debugging

### Testing Strategy

**C++ Testing**
```mermaid
graph LR
    CppCompile["CMake Compile<br/>C++ Libraries"]
    RapidCheck["arcticdb_rapidcheck_tests<br/>Property-based Tests"]
    UnitTests["test_unit_arcticdb<br/>Unit Tests"]
    Benchmarks["C++ Benchmarks<br/>Performance Check"]
    
    CppCompile --> RapidCheck
    CppCompile --> UnitTests
    CppCompile --> Benchmarks
```

**Python Testing**
```mermaid
graph LR
    WheelBuild["Build Wheel<br/>cibuildwheel"]
    TestMatrix["Test Matrix<br/>Multiple Test Suites"]
    ParallelTest["parallel_test.sh<br/>pytest with xdist"]
    
    WheelBuild --> TestMatrix
    TestMatrix --> ParallelTest
```

The Python testing uses a comprehensive matrix approach:
- Multiple Python versions (3.8-3.13)
- Test directory isolation via `test_dirs` discovery
- Version cache testing with different timeout configurations
- Persistent storage integration testing

Sources: [.github/workflows/build_steps.yml:168-224](), [.github/workflows/build_steps.yml:294-467](), [build_tooling/parallel_test.sh:1-42]()

## Multi-Platform Support

### Platform Configuration Matrix

The CI system uses a hierarchical matrix configuration defined in `common_config`:

```mermaid
graph TB
    subgraph "Linux Matrix"
        LinuxDocker["Container:<br/>arcticdb-dev-clang"]
        LinuxBuild["Build Dir:<br/>/tmp/cpp_build"]
        LinuxSymbols["Symbols: *.gz"]
        LinuxServices["Services:<br/>MongoDB"]
    end
    
    subgraph "Windows Matrix"
        WindowsRunner["Runner:<br/>windows-latest"]
        WindowsBuild["Build Dir:<br/>C:/cpp_build"]
        WindowsSymbols["Symbols: *.pdb"]
        WindowsVcpkg["vcpkg:<br/>C:/vcpkg_packages"]
    end
    
    subgraph "macOS Matrix"
        MacOSRunner["Runner:<br/>macos-15"]
        MacOSBuild["Build Dir:<br/>/tmp/cpp_build"]
        MacOSSymbols["Symbols: *.dSYM"]
        MacOSArch["Architecture:<br/>arm64 only"]
    end
```

### Platform-Specific Adaptations

**Linux**: Uses containerized builds with `manylinux` for wheel compatibility
- Container image: `ghcr.io/man-group/arcticdb-dev-clang:latest`
- MongoDB service container for testing
- Efficient space usage with artifact exclusions

**Windows**: Native builds with pinned MSVC toolchain
- Visual Studio Build Tools 117.11.4 with toolset 14.41
- Pagefile configuration for memory-intensive builds
- Timezone data download for pyarrow compatibility

**macOS**: Native builds targeting Apple Silicon
- Deployment target: macOS 15.0
- Homebrew dependencies (sccache, mono, bison, openssl@3)
- ARM64 architecture focus

Sources: [.github/workflows/build.yml:127-192](), [.github/workflows/build_steps.yml:93-159]()

## Storage Testing Framework

The pipeline includes comprehensive testing against multiple storage backends:

### Storage Type Selection

```mermaid
graph TD
    EventType{"Event Type"}
    ScheduleDay{"Day of Week"}
    ManualInput["Manual Input"]
    
    EventType -->|schedule| ScheduleDay
    EventType -->|workflow_dispatch| ManualInput
    EventType -->|push/PR| LocalOnly["Local Tests Only"]
    
    ScheduleDay -->|Sun,Tue,Thu| AWSS3["AWS S3 Testing"]
    ScheduleDay -->|Mon,Wed| GCP["GCP XML Testing"]
    ScheduleDay -->|Other| LocalOnly
    
    ManualInput --> AWSS3
    ManualInput --> GCP
    ManualInput --> LocalOnly
```

### Persistent Storage Workflow

The persistent storage testing follows a seed-test-verify pattern:

1. **Pre-seed Cleanup**: Remove any existing test data
2. **Seed Phase**: Create test data with multiple ArcticDB versions
3. **Build Phase**: Build current version wheels
4. **Verify Phase**: Test compatibility with seeded data
5. **Post-verify Cleanup**: Clean up test resources

The testing matrix includes:
- Multiple Python versions (3.8-3.11 for compatibility testing)
- Both "oldest" and "latest" ArcticDB package versions
- Cross-platform compatibility verification

Sources: [.github/workflows/build.yml:58-96](), [.github/workflows/build.yml:194-409](), [python/tests/util/storage_test.py:136-386]()

## Benchmarking and Analysis

### Performance Testing Architecture

```mermaid
graph TB
    subgraph "Benchmark Execution"
        GetCommits["get_commits_to_benchmark<br/>Commit Selection"]
        StartEC2["start_ec2_runner<br/>EC2 Instance Launch"]
        BenchmarkCommit["benchmark_commit<br/>ASV Execution"]
        StopEC2["stop-ec2-runner<br/>Cleanup"]
    end
    
    subgraph "ASV Framework"
        ASVMachine["asv machine<br/>Hardware Profile"]
        ASVRun["asv run<br/>Performance Tests"]
        ASVContinuous["asv continuous<br/>Comparison Tests"]
        ASVResults["Results Storage<br/>ArcticDB Database"]
    end
    
    subgraph "Result Publishing"
        ExtractResults["Extract Results<br/>S3 to Local"]
        PublishASV["asv publish<br/>HTML Generation"]
        GitHubPages["asv gh-pages<br/>Pages Deployment"]
    end
    
    GetCommits --> StartEC2
    StartEC2 --> BenchmarkCommit
    BenchmarkCommit --> ASVMachine
    ASVMachine --> ASVRun
    ASVMachine --> ASVContinuous
    ASVRun --> ASVResults
    ASVContinuous --> ASVResults
    BenchmarkCommit --> StopEC2
    
    ASVResults --> ExtractResults
    ExtractResults --> PublishASV
    PublishASV --> GitHubPages
```

### Benchmark Test Types

The system supports different benchmark suites:
- **LMDB Tests**: Local storage performance tests (default)
- **Real Storage Tests**: AWS S3/GCP performance tests  
- **Custom Tests**: User-defined test patterns via regex

**EC2 Runner Management**: Dedicated EC2 instances provide consistent performance testing environments with the `ArcticDB-Medium-Runner` profile.

Sources: [.github/workflows/analysis_workflow.yml:27-194](), [.github/workflows/benchmark_commits.yml:1-142]()

## Publishing Pipeline

### Release Artifact Flow

```mermaid
graph TB
    subgraph "Artifact Collection"
        WheelArtifacts["wheel-cp*<br/>Python Wheels"]
        BuildMetadata["build-metadata-*<br/>Debug Symbols"]
        Compression["Metadata Compression<br/>tar.zst format"]
    end
    
    subgraph "Publishing Targets"
        PyPITest["TestPypi Environment<br/>Test Releases"]
        PyPIProd["ProdPypi Environment<br/>Production Releases"]
        GitHubRelease["GitHub Release<br/>Draft with Changelog"]
    end
    
    subgraph "Release Conditions"
        TaggedBuild["Tagged Build<br/>v*.* pattern"]
        ProtectedBranch["Protected Branch<br/>master branch"]
        ManualTrigger["Manual Trigger<br/>workflow_dispatch"]
    end
    
    WheelArtifacts --> Compression
    BuildMetadata --> Compression
    
    TaggedBuild --> PyPIProd
    TaggedBuild --> GitHubRelease
    ProtectedBranch --> PyPITest
    ManualTrigger --> PyPITest
    ManualTrigger --> PyPIProd
```

### Publication Logic

The publishing workflow handles:
- **Wheel Collection**: Downloads artifacts from build runs
- **Platform Filtering**: Currently excludes macOS wheels 
- **Environment Selection**: Automatic environment selection based on trigger
- **Release Notes**: Automated changelog generation using commit history
- **Draft Releases**: GitHub releases are created as drafts for review

The publication respects release candidate suffixes defined in `RC_SUFFIX` variables to prevent accidental production releases.

Sources: [.github/workflows/publish.yml:1-103](), [build_tooling/change_log.json:1-28]()

## Automated Release Management

### Release Workflow Hierarchy

The system includes several automated release workflows:

```mermaid
graph TD
    subgraph "Release Branch Management"
        CreateBranch["create_release_branch.yml<br/>New Release Branch"]
        RCRelease["automated_release.rc_version.yml<br/>Release Candidate"]
        FullRelease["automated_release.full_version_cron.yml<br/>Full Version"]
    end
    
    subgraph "Development Releases"  
        DevRelease["create_developmental_release.yml<br/>Development Tags"]
        MasterCommits["Master Branch Commits"]
    end
    
    subgraph "Version Calculation"
        CalcVersion["calculate_next_version.yml<br/>Semantic Versioning"]
        PRLabels["Pull Request Labels<br/>major/minor/patch"]
    end
    
    subgraph "Tagging Process"
        TagWorkflow["tag.yml<br/>Version Tagging"]
        SetupCfg["setup.cfg Update"]
        InitPy["__init__.py Version"]
    end
    
    MasterCommits --> CreateBranch
    CreateBranch --> CalcVersion
    CalcVersion --> PRLabels
    
    PRLabels --> RCRelease
    RCRelease --> TagWorkflow
    RCRelease --> FullRelease
    
    MasterCommits --> DevRelease
    DevRelease --> TagWorkflow
    
    TagWorkflow --> SetupCfg
    TagWorkflow --> InitPy
```

### Version Calculation Strategy

The automated versioning uses pull request labels to determine semantic version increments:
- **major**: Breaking API changes
- **minor**: New features, backwards compatible
- **patch**: Bug fixes, no API changes

The system enforces exactly one version label per pull request through the `check_pr_labels.yml` workflow.

### Release Branch Strategy

1. **Release Branches**: Named with semantic version (e.g., `1.2.3`)
2. **RC Versions**: Tagged as `v1.2.3.rc0`, `v1.2.3.rc1`, etc.
3. **Full Releases**: Tagged as `v1.2.3` from release branch
4. **Development Tags**: Tagged as `v1.2.3.dev0` from master

Sources: [.github/workflows/automated_release.create_release_branch.yml:1-49](), [.github/workflows/automated_release.calculate_next_version.yml:1-75](), [.github/workflows/tag.yml:1-58](), [.github/workflows/automated_release.check_pr_labels.yml:1-21]()

---

# Page: Package Setup

# Package Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/codec/lz4.hpp](cpp/arcticdb/codec/lz4.hpp)
- [cpp/arcticdb/codec/segment.cpp](cpp/arcticdb/codec/segment.cpp)
- [cpp/arcticdb/codec/segment.hpp](cpp/arcticdb/codec/segment.hpp)
- [cpp/arcticdb/log/log.hpp](cpp/arcticdb/log/log.hpp)
- [cpp/arcticdb/python/python_utils.hpp](cpp/arcticdb/python/python_utils.hpp)
- [cpp/arcticdb/util/dump_bytes.hpp](cpp/arcticdb/util/dump_bytes.hpp)
- [pyproject.toml](pyproject.toml)
- [python/arcticc/pb2/__init__.py](python/arcticc/pb2/__init__.py)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document covers ArcticDB's Python package configuration, build system integration, and distribution management. The package setup system handles standard Python packaging, C++ extension compilation via CMake, protobuf generation for multiple versions, and cross-platform wheel building.

For information about the CMake build system that this package setup integrates with, see [CMake Configuration](#7.1). For details about the CI/CD pipeline that uses this setup, see [CI/CD Pipeline](#7.2).

## Package Configuration

ArcticDB's package metadata and dependencies are defined in `setup.cfg`, which follows the modern setuptools configuration format.

### Core Package Metadata

The package is configured with standard Python packaging metadata including name, version, description, and classifiers:

```mermaid
graph TB
    subgraph "Package Metadata"
        PKG_NAME["arcticdb"]
        PKG_VERSION["0.0.0.dev0"]
        PKG_AUTHOR["Man Alpha Technology"]
        PKG_LICENSE["Business Source License 1.1"]
        PKG_URL["https://github.com/man-group/arcticdb"]
    end
    
    subgraph "Platform Support"
        LINUX["Linux"]
        WINDOWS["Windows"] 
        MACOS["MacOS"]
        PYTHON3["Python 3"]
    end
    
    subgraph "Categories"
        DATABASE["Database"]
        DB_ENGINE["Database Engines/Servers"]
    end
    
    PKG_NAME --> LINUX
    PKG_NAME --> WINDOWS
    PKG_NAME --> MACOS
    PKG_NAME --> PYTHON3
    PKG_NAME --> DATABASE
    PKG_NAME --> DB_ENGINE
```

*Sources: [setup.cfg:1-16]()*

### Runtime Dependencies

The package maintains synchronized dependency lists between PyPI and conda-forge distributions:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `pandas` | No constraint | DataFrame operations |
| `numpy` | No constraint | Numerical computations |
| `attrs` | No constraint | Data class utilities |
| `protobuf` | `>=3.5.0.post1, < 7` | Serialization |
| `msgpack` | `>=0.5.0` | Binary serialization |
| `pyyaml` | No constraint | Configuration files |
| `packaging` | No constraint | Version utilities |

*Sources: [setup.cfg:23-44]()*

### Testing Dependencies

The testing configuration includes comprehensive dependencies for various testing scenarios:

```mermaid
graph TB
    subgraph "Core Testing"
        PYTEST["pytest"]
        PYTEST_CPP["pytest-cpp"]
        PYTEST_TIMEOUT["pytest-timeout"]
        PYTEST_XDIST["pytest-xdist"]
    end
    
    subgraph "Storage Testing"
        BOTO3["boto3"]
        MOTO["moto"]
        AZURE_STORAGE["azure-storage-blob"]
        AZURE_IDENTITY["azure-identity"]
        PYMONGO["pymongo"]
    end
    
    subgraph "Performance Testing"
        ASV["asv"]
        MEMRAY["memray"]
        PYTEST_MEMRAY["pytest-memray"]
        PSUTIL["psutil"]
    end
    
    subgraph "Data Testing"
        PYARROW["pyarrow"]
        HYPOTHESIS["hypothesis"]
    end
    
    PYTEST --> PYTEST_CPP
    PYTEST --> PYTEST_TIMEOUT
    PYTEST --> PYTEST_XDIST
    
    BOTO3 --> MOTO
    AZURE_STORAGE --> AZURE_IDENTITY
```

*Sources: [setup.cfg:108-132]()*

## Build System Integration

The setup system integrates Python packaging with C++ compilation through custom setuptools commands.

### Custom Build Commands

The build system defines several custom command classes to handle different aspects of the build process:

```mermaid
graph TB
    subgraph "Standard Commands"
        BUILD_EXT["build_ext"]
        BUILD_PY["build_py"]
        DEVELOP["develop"]
        BDIST_WHEEL["bdist_wheel"]
    end
    
    subgraph "Custom Commands"
        CMAKE_BUILD["CMakeBuild"]
        COMPILE_PROTO["CompileProto"]
        COMPILE_PROTO_AND_BUILD["CompileProtoAndBuild"]
        DEVELOP_AND_COMPILE["DevelopAndCompileProto"]
    end
    
    subgraph "Extensions"
        CMAKE_EXT["CMakeExtension"]
        ARCTICDB_EXT["arcticdb_ext"]
    end
    
    BUILD_EXT --> CMAKE_BUILD
    BUILD_PY --> COMPILE_PROTO_AND_BUILD
    DEVELOP --> DEVELOP_AND_COMPILE
    
    COMPILE_PROTO_AND_BUILD --> COMPILE_PROTO
    DEVELOP_AND_COMPILE --> COMPILE_PROTO
    
    CMAKE_BUILD --> CMAKE_EXT
    CMAKE_EXT --> ARCTICDB_EXT
```

*Sources: [setup.py:208-214]()*

### CMake Extension Building

The `CMakeBuild` class handles C++ extension compilation by invoking CMake with appropriate presets:

```mermaid
graph TB
    subgraph "Environment Detection"
        CONDA_FLAG["ARCTICDB_USING_CONDA"]
        DEBUG_FLAG["debug"]
        PLATFORM["platform.system()"]
    end
    
    subgraph "CMake Preset Selection"
        WINDOWS_CL["windows-cl-release"]
        LINUX_REL["linux-release"] 
        DARWIN_REL["darwin-release"]
        CONDA_SUFFIX["-conda suffix"]
    end
    
    subgraph "Build Configuration"
        PRESET_VAR["ARCTIC_CMAKE_PRESET"]
        VCPKG_DIR["ARCTICDB_VCPKG_INSTALLED_DIR"]
        PARALLEL["CMAKE_BUILD_PARALLEL_LEVEL"]
    end
    
    CONDA_FLAG --> CONDA_SUFFIX
    DEBUG_FLAG --> PRESET_VAR
    PLATFORM --> WINDOWS_CL
    PLATFORM --> LINUX_REL
    PLATFORM --> DARWIN_REL
    
    CONDA_SUFFIX --> PRESET_VAR
    PRESET_VAR --> BUILD_CONFIGURATION
    VCPKG_DIR --> BUILD_CONFIGURATION
    PARALLEL --> BUILD_CONFIGURATION
```

*Sources: [setup.py:129-192]()*

## Protobuf Multi-Version Support

ArcticDB supports multiple protobuf major versions (3, 4, 5, 6) through dynamic compilation and runtime detection.

### Protobuf Version Compilation

The `CompileProto` command generates Python bindings for multiple protobuf versions:

```mermaid
graph TB
    subgraph "Version Matrix"
        PROTO3["protobuf 3.x"]
        PROTO4["protobuf 4.x"] 
        PROTO5["protobuf 5.x"]
        PROTO6["protobuf 6.x"]
    end
    
    subgraph "GRPC Compatibility"
        GRPC_LT131["grpcio <1.31"]
        GRPC_GTE149["grpcio >=1.49"]
        GRPC_GTE168["grpcio >=1.68.1"]
        GRPC_GTE173["grpcio >=1.73.0"]
    end
    
    subgraph "Python Compatibility"
        PY38["Python 3.8"]
        PY311["Python 3.11"]
        PY313["Python 3.13"]
    end
    
    PROTO3 --> GRPC_LT131
    PROTO4 --> GRPC_GTE149
    PROTO5 --> GRPC_GTE168
    PROTO6 --> GRPC_GTE173
    
    PROTO3 --> PY311
    PROTO5 --> PY313
    PROTO6 --> PY38
```

*Sources: [setup.py:34-77]()*

### Runtime Version Detection

The protobuf bindings use dynamic path resolution to load the correct version at runtime:

```mermaid
graph TB
    subgraph "Version Detection"
        PROTOBUF_VER["google.protobuf.__version__"]
        MAJOR_VER["Split major version"]
        PYTHON_VER["sys.version_info"]
    end
    
    subgraph "Path Resolution"
        BASE_PATH["arcticdb/proto/{version}/arcticc/pb2"]
        NAMESPACE["__path__.append()"]
    end
    
    subgraph "Compatibility Checks"
        PY311_PROTO3["Python>=3.11 + protobuf==3"]
        PY36_PROTO4["Python<=3.6 + protobuf>=4"]
        PY37_PROTO5["Python<=3.7 + protobuf>=5"]
        PY38_PROTO6["Python<=3.8 + protobuf>=6"]
    end
    
    PROTOBUF_VER --> MAJOR_VER
    PYTHON_VER --> COMPATIBILITY_CHECKS
    
    MAJOR_VER --> BASE_PATH
    BASE_PATH --> NAMESPACE
    
    COMPATIBILITY_CHECKS --> RUNTIME_ERROR
```

*Sources: [python/arcticc/pb2/__init__.py:1-42]()*

## Cross-Platform Wheel Building

The package uses `cibuildwheel` for automated wheel building across multiple platforms and Python versions.

### Build Matrix Configuration

```mermaid
graph TB
    subgraph "Linux Builds"
        LINUX_IMAGE["ghcr.io/man-group/cibuildwheel_manylinux:latest"]
        LINUX_ARCH["cp*-manylinux_x86_64"]
        LINUX_DEPS["yum install dependencies"]
    end
    
    subgraph "Windows Builds"
        WINDOWS_ARCH["cp*-win_amd64"]
        WINDOWS_PREP["bash prep_cpp_build.sh"]
    end
    
    subgraph "macOS Builds"
        MACOS_ARCH["cp*-macosx_15_0_arm64"]
    end
    
    subgraph "Environment Variables"
        CMAKE_PRESET["ARCTIC_CMAKE_PRESET"]
        CMAKE_PARALLEL["CMAKE_BUILD_PARALLEL_LEVEL"]
        VCPKG_SOURCES["VCPKG_BINARY_SOURCES"]
    end
    
    CMAKE_PRESET --> LINUX_BUILDS
    CMAKE_PRESET --> WINDOWS_BUILDS
    CMAKE_PRESET --> MACOS_BUILDS
    
    VCPKG_SOURCES --> CMAKE_PRESET
    CMAKE_PARALLEL --> CMAKE_PRESET
```

*Sources: [pyproject.toml:5-30]()*

### Build Process Flow

```mermaid
graph TB
    subgraph "Pre-build Steps"
        PREP_CPP["prep_cpp_build.sh"]
        VCPKG_CACHE["vcpkg_caching.sh"]
        INSTALL_DEPS["System dependencies"]
    end
    
    subgraph "Build Steps"
        BUILD_FRONTEND["build frontend"]
        CMAKE_CONFIGURE["CMake configure"]
        CMAKE_BUILD["CMake build"]
        PYTHON_BUILD["Python build"]
    end
    
    subgraph "Test Steps"
        TEST_EXTRAS["Testing extras"]
        RUN_TESTS["Run tests"]
    end
    
    PREP_CPP --> CMAKE_CONFIGURE
    VCPKG_CACHE --> CMAKE_CONFIGURE
    INSTALL_DEPS --> CMAKE_CONFIGURE
    
    CMAKE_CONFIGURE --> CMAKE_BUILD
    CMAKE_BUILD --> PYTHON_BUILD
    PYTHON_BUILD --> RUN_TESTS
```

*Sources: [pyproject.toml:11-26]()*

## Development Tools Configuration

The package setup includes configuration for various development and code quality tools.

### Code Formatting and Linting

| Tool | Configuration | Purpose |
|------|---------------|---------|
| `black` | Line length 120, Python 3.8-3.13 | Code formatting |
| `ruff` | Line length 120 | Fast linting |
| `flake8` | Line length 120, extensive ignore list | Legacy linting |

*Sources: [pyproject.toml:31-51](), [setup.cfg:46-106]()*

### Test Configuration

The pytest configuration defines custom markers for different test categories:

- `storage`: Tests against real storage backends
- `authentication`: Authentication-specific tests  
- `pipeline`: Pipeline processing tests
- `skip_fixture_params`: Fixture parameter exclusion
- `only_fixture_params`: Fixture parameter inclusion
- `bug_ids`: Bug tracking integration

*Sources: [pyproject.toml:53-61]()*

## Console Scripts

The package setup defines console script entry points for command-line tools:

```mermaid
graph TB
    subgraph "Entry Points"
        CONSOLE_SCRIPTS["console_scripts"]
    end
    
    subgraph "Commands"
        UPDATE_STORAGE["arcticdb_update_storage"]
    end
    
    subgraph "Implementation"
        UPDATE_MODULE["arcticdb.scripts.update_storage"]
        MAIN_FUNC["main"]
    end
    
    CONSOLE_SCRIPTS --> UPDATE_STORAGE
    UPDATE_STORAGE --> UPDATE_MODULE
    UPDATE_MODULE --> MAIN_FUNC
```

*Sources: [setup.cfg:134-136]()*

---

# Page: Testing & Benchmarking

# Testing & Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/.asv/results/benchmarks.json](python/.asv/results/benchmarks.json)
- [python/arcticdb/storage_fixtures/s3.py](python/arcticdb/storage_fixtures/s3.py)
- [python/arcticdb/version_store/helper.py](python/arcticdb/version_store/helper.py)
- [python/benchmarks/basic_functions.py](python/benchmarks/basic_functions.py)
- [python/benchmarks/common.py](python/benchmarks/common.py)
- [python/benchmarks/real_modification_functions.py](python/benchmarks/real_modification_functions.py)
- [python/benchmarks/version_chain.py](python/benchmarks/version_chain.py)
- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/integration/arcticdb/test_s3.py](python/tests/integration/arcticdb/test_s3.py)
- [python/tests/integration/toolbox/test_query_stats.py](python/tests/integration/toolbox/test_query_stats.py)

</details>



This document provides an overview of the testing and benchmarking systems used in ArcticDB to ensure quality and performance. It covers the testing framework including storage fixtures and test organization, as well as the benchmarking system used to track performance metrics over time.

## Testing Framework Overview

ArcticDB employs a comprehensive testing framework that enables testing across various storage backends and configurations. The framework is centered around `conftest.py` which defines fixtures and test infrastructure, and supports testing against multiple storage technologies to ensure consistent behavior.

```mermaid
flowchart TB
    subgraph "Test Infrastructure"
        ConftestPy["conftest.py"]
        StorageFixtures["Storage Fixtures"]
        TestMarkers["pytest Markers"]
    end
    
    subgraph "Storage Backend Fixtures"
        LmdbStorageFixture["LmdbStorageFixture"]
        S3Bucket["S3Bucket"]
        AzureContainer["AzureContainer"] 
        MongoStorage["MongoDB Storage"]
        InMemoryStorageFixture["InMemoryStorageFixture"]
        GcpS3Bucket["GcpS3Bucket"]
    end
    
    subgraph "Test Categories"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        StorageTests["Storage Tests"]
        QueryStatsTests["Query Stats Tests"]
    end
    
    ConftestPy --> StorageFixtures
    ConftestPy --> TestMarkers
    
    StorageFixtures --> LmdbStorageFixture
    StorageFixtures --> S3Bucket
    StorageFixtures --> AzureContainer
    StorageFixtures --> MongoStorage
    StorageFixtures --> InMemoryStorageFixture
    StorageFixtures --> GcpS3Bucket
    
    TestMarkers --> UnitTests
    TestMarkers --> IntegrationTests
    TestMarkers --> StorageTests
    TestMarkers --> QueryStatsTests
```

Sources: 
- [python/tests/conftest.py:1-1070]()
- [python/arcticdb/storage_fixtures/s3.py:60-360]()
- [python/tests/integration/toolbox/test_query_stats.py:1-50]()

### Storage Fixtures

ArcticDB tests utilize storage fixtures to create isolated test environments for different storage backends. The `conftest.py` file defines comprehensive fixture infrastructure that supports multiple storage technologies through a consistent interface.

```mermaid
classDiagram
    class StorageFixture {
        +create_arctic()
        +create_version_store_factory()
        +slow_cleanup()
        +libs_from_factory
    }
    
    class S3Bucket {
        +factory: BaseS3StorageFixtureFactory
        +bucket: str
        +arctic_uri: str
        +key: Key
        +create_test_cfg()
        +set_permission()
        +get_boto_bucket()
        +iter_underlying_object_names()
        +copy_underlying_objects_to()
    }
    
    class LmdbStorageFixture {
        +tmp_path: Path
        +arctic_uri: str
        +create_test_cfg()
    }
    
    class InMemoryStorageFixture {
        +arctic_uri: str
        +create_test_cfg()
    }
    
    class AzureContainer {
        +factory: AzuriteStorageFixtureFactory
        +container: str
        +arctic_uri: str
        +create_test_cfg()
    }
    
    class GcpS3Bucket {
        +factory: BaseGCPStorageFixtureFactory
        +bucket: str
        +arctic_uri: str
        +create_test_cfg()
    }
    
    StorageFixture <|-- S3Bucket
    StorageFixture <|-- LmdbStorageFixture
    StorageFixture <|-- InMemoryStorageFixture
    StorageFixture <|-- AzureContainer
    StorageFixture <|-- GcpS3Bucket
    
    class MotoS3StorageFixtureFactory {
        +endpoint: str
        +region: str
        +default_key: Key
        +create_fixture()
        +cleanup_bucket()
        +_boto()
    }
    
    class BaseS3StorageFixtureFactory {
        +endpoint: str
        +region: str
        +default_bucket: str
        +ssl: bool
        +aws_auth: AWSAuthMethod
    }
    
    MotoS3StorageFixtureFactory --|> BaseS3StorageFixtureFactory
    MotoS3StorageFixtureFactory --> S3Bucket : creates
```

Key storage fixture implementations:

| Storage Type | Fixture Class | Key Features |
|-------------|---------------|--------------|
| LMDB | `LmdbStorageFixture` | Local file-based storage, configurable map size |
| S3 (Simulated) | `MotoS3StorageFixtureFactory` | Moto-based S3 simulation with SSL support |
| S3 (Real) | `BaseS3StorageFixtureFactory` | Real AWS S3 with authentication and permissions |
| Azure | `AzuriteStorageFixtureFactory` | Azurite-based Azure Blob simulation |
| GCP | `BaseGCPStorageFixtureFactory` | Google Cloud Storage XML API |
| MongoDB | Auto-detected MongoDB server | Document-based storage |
| In-Memory | `InMemoryStorageFixture` | Fast memory-only storage |

Each fixture provides:
- `create_arctic()` - Creates Arctic client instances
- `create_version_store_factory()` - Creates NativeVersionStore factories  
- `create_test_cfg()` - Generates storage configuration
- `slow_cleanup()` - Handles test data cleanup

Sources:
- [python/tests/conftest.py:155-505]()
- [python/arcticdb/storage_fixtures/s3.py:60-360]()

### Test Organization and Parameterization

Tests in ArcticDB are organized using pytest markers and parameterized fixtures to enable comprehensive testing across different storage backends. The `conftest.py` file defines markers that control which storage backends are tested.

| Test Marker | Description | Implementation |
|-------------|-------------|----------------|
| `LMDB_TESTS_MARK` | Local LMDB storage tests | Memory-mapped file storage |
| `MEM_TESTS_MARK` | In-memory storage tests | Fast temporary storage |
| `SIM_S3_TESTS_MARK` | Simulated S3 storage tests | Moto-based S3 simulation |
| `SIM_NFS_TESTS_MARK` | NFS-backed S3 tests | S3 with NFS-style path layout |
| `REAL_S3_TESTS_MARK` | Real AWS S3 tests | Actual S3 service integration |
| `REAL_GCP_TESTS_MARK` | Real Google Cloud tests | GCP XML API integration |
| `AZURE_TESTS_MARK` | Azure Blob Storage tests | Azurite simulation |
| `MONGO_TESTS_MARK` | MongoDB storage tests | Document database storage |

The core `arctic_client` fixture demonstrates the parameterization approach:

```python
@pytest.fixture(
    scope="function", 
    params=[
        pytest.param("mem", marks=MEM_TESTS_MARK),
        pytest.param("lmdb", marks=LMDB_TESTS_MARK), 
        pytest.param("s3", marks=SIM_S3_TESTS_MARK),
        pytest.param("nfs_backed_s3", marks=SIM_NFS_TESTS_MARK),
        pytest.param("gcp", marks=SIM_GCP_TESTS_MARK),
        pytest.param("azurite", marks=AZURE_TESTS_MARK),
        pytest.param("mongo", marks=MONGO_TESTS_MARK),
        pytest.param("real_s3", marks=REAL_S3_TESTS_MARK),
        pytest.param("real_gcp", marks=REAL_GCP_TESTS_MARK),
    ],
)
def arctic_client(request, encoding_version) -> Arctic:
    filter_out_unwanted_mark(request, request.param)
    storage_fixture: StorageFixture = request.getfixturevalue(request.param + "_storage")
    ac = storage_fixture.create_arctic(encoding_version=encoding_version)
    return ac
```

The `filter_out_unwanted_mark()` function enables selective test execution:
- `@pytest.mark.only_fixture_params([...])` - Include only specified backends
- `@pytest.mark.skip_fixture_params([...])` - Exclude specified backends

Sources:
- [python/tests/conftest.py:536-576]()
- [python/tests/conftest.py:511-534]()
- [python/tests/conftest.py:56-73]()

### Error Simulation and Fault Injection

ArcticDB implements comprehensive error simulation to test resilience and error handling. The system includes multiple mechanisms for injecting faults and testing error recovery scenarios.

```mermaid
flowchart TB
    subgraph "Error Simulation Systems"
        MockS3Storage["mock_s3_with_error_simulation"]
        S3ClientWrapper["S3ClientTestWrapper"]
        RateLimitSimulation["Rate Limit Simulation"] 
    end
    
    subgraph "Error Types"
        NetworkErrors["Network Errors (S3Error#99)"]
        StorageExceptions["Storage Exceptions (S3Error#17)"]
        RateLimiting["HTTP 503 Slow Down"]
        PermissionErrors["Permission Errors"]
    end
    
    subgraph "Test Integration"
        TestS3StorageFailures["test_s3_storage_failures"]
        TestWrappedS3Storage["test_wrapped_s3_storage"]
        TestRacingConditions["test_racing_list_and_delete_nfs"]
    end
    
    MockS3Storage --> NetworkErrors
    MockS3Storage --> StorageExceptions
    S3ClientWrapper --> NetworkErrors
    RateLimitSimulation --> RateLimiting
    
    NetworkErrors --> TestS3StorageFailures
    StorageExceptions --> TestS3StorageFailures
    NetworkErrors --> TestWrappedS3Storage
    RateLimiting --> TestRacingConditions
```

#### Mock S3 Error Simulation

The `mock_s3_with_error_simulation` fixture provides symbol-name-based error injection:

```python
def test_s3_storage_failures(mock_s3_store_with_error_simulation):
    lib = mock_s3_store_with_error_simulation
    symbol_success = "symbol"
    symbol_fail_write = "symbol#Failure_Write_99_0"  # Triggers S3Error#99
    symbol_fail_read = "symbol#Failure_Read_17_0"    # Triggers S3Error#17
```

#### S3 Client Wrapper Testing  

The `S3ClientTestWrapper` enables runtime fault injection through configuration:

```python
with config_context("S3ClientTestWrapper.EnableFailures", 1):
    with config_context_string("S3ClientTestWrapper.FailureBucket", test_bucket_name):
        # This will trigger simulated failures for the specified bucket
        lib.write("symbol", data)
```

#### Rate Limiting Simulation

The test infrastructure includes HTTP 503 "Slow Down" response simulation for testing rate limit handling:

```python
# Enable rate limiting - next N requests will receive HTTP 503
requests.post(endpoint + "/rate_limit", b"0", verify=False)
# Disable rate limiting  
requests.post(endpoint + "/rate_limit", b"-1", verify=False)
```

Sources:
- [python/tests/integration/arcticdb/test_s3.py:34-50]()
- [python/tests/integration/arcticdb/test_s3.py:167-196]()
- [python/tests/conftest.py:668-678]()
- [python/arcticdb/storage_fixtures/s3.py:614-625]()

## Benchmarking System

ArcticDB uses Airspeed Velocity (ASV) to track performance metrics over time. The benchmarking system measures execution time and memory usage across different operation types and data sizes, providing comprehensive performance analysis.

```mermaid
flowchart TB
    subgraph "Benchmark Framework"
        ASV["Airspeed Velocity (ASV)"]
        BenchmarkClasses["Benchmark Classes"]
        EC2Runners["EC2 Benchmark Runners"]
    end
    
    subgraph "Core Benchmark Classes"
        BasicFunctions["BasicFunctions"]
        BatchBasicFunctions["BatchBasicFunctions"] 
        ModificationFunctions["ModificationFunctions"]
        IterateVersionChain["IterateVersionChain"]
        AWSLargeAppendTests["AWSLargeAppendTests"]
    end
    
    subgraph "Metrics Collected"
        TimeMetrics["time_* methods"]
        MemoryMetrics["peakmem_* methods"]
        QueryStatsMetrics["Query Statistics"]
    end
    
    subgraph "Storage Backends"
        LMDB["LMDB (20GB map_size)"]
        RealS3["Real S3 Storage"]
        AzureStorage["Azure Storage"]
    end
    
    ASV --> BenchmarkClasses
    BenchmarkClasses --> BasicFunctions
    BenchmarkClasses --> BatchBasicFunctions
    BenchmarkClasses --> ModificationFunctions
    BenchmarkClasses --> IterateVersionChain
    BenchmarkClasses --> AWSLargeAppendTests
    
    BasicFunctions --> TimeMetrics
    BasicFunctions --> MemoryMetrics
    ModificationFunctions --> QueryStatsMetrics
    
    BasicFunctions --> LMDB
    AWSLargeAppendTests --> RealS3
    ModificationFunctions --> AzureStorage
```

Sources:
- [python/benchmarks/basic_functions.py:32-156]()
- [python/benchmarks/real_modification_functions.py:45-325]()
- [python/benchmarks/version_chain.py:22-114]()
- [python/.asv/results/benchmarks.json:1-500]()

### Benchmark Framework Configuration

ArcticDB uses Airspeed Velocity (ASV) with specific configurations optimized for database performance testing. The framework provides consistent measurement across different hardware environments.

#### ASV Configuration Parameters

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `number` | Iterations per measurement | 5 (basic ops), 1 (modifications) |
| `repeat` | Number of measurement rounds | 0-3 |
| `rounds` | Statistical repetitions | 1-2 |
| `timeout` | Maximum test duration | 6000 seconds |
| `warmup_time` | Pre-measurement warmup | 0 (disabled for write tests) |
| `min_run_count` | Minimum measurements | 2 |

#### Storage Backend Configuration

Benchmarks use specific connection strings and configurations:

```python
class BasicFunctions:
    CONNECTION_STRING = "lmdb://basic_functions?map_size=20GB"
    
class ModificationFunctions: 
    CONNECTION_STRING = f"lmdb://{ARCTIC_DIR}?map_size=20GB"
    
class AWSLargeAppendTests:
    library_manager = TestLibraryManager(storage=Storage.AMAZON, name_benchmark="APPEND_LARGE")
```

#### Benchmark Discovery

ASV automatically discovers benchmark methods based on naming conventions:
- `time_*` methods measure execution time
- `peakmem_*` methods measure peak memory usage
- `setup()` and `teardown()` provide test isolation
- `setup_cache()` provides expensive initialization

Sources:
- [python/benchmarks/basic_functions.py:33-43]()
- [python/benchmarks/real_modification_functions.py:45-60]()
- [python/benchmarks/version_chain.py:22-32]()

### Basic Operations Benchmarks

The `BasicFunctions` and `BatchBasicFunctions` classes provide comprehensive benchmarking of core database operations. These benchmarks measure both single-symbol and batch operations across different data sizes.

#### BasicFunctions Class

```mermaid
classDiagram
    class BasicFunctions {
        +CONNECTION_STRING: str
        +params: [1_000_000, 1_500_000]
        +setup_cache()
        +setup(rows)
        +teardown(rows)
        +get_fresh_lib()
    }
    
    class TimeOperations {
        +time_read(rows)
        +time_write(rows) 
        +time_read_with_columns(rows)
        +time_read_with_date_ranges(rows)
        +time_read_with_date_ranges_query_builder(rows)
        +time_write_staged(rows)
    }
    
    class MemoryOperations {
        +peakmem_read(rows)
        +peakmem_write(rows)
        +peakmem_read_with_columns(rows)
        +peakmem_read_with_date_ranges(rows)
        +peakmem_write_staged(rows)
    }
    
    BasicFunctions --> TimeOperations
    BasicFunctions --> MemoryOperations
```

| Benchmark Method | Data Pattern | Purpose |
|------------------|--------------|---------|
| `time_read` / `peakmem_read` | Standard dataframes | Measure basic read performance |
| `time_write` / `peakmem_write` | Standard dataframes | Measure basic write performance |  
| `time_read_short_wide` | 5K rows × 30K columns | Test wide dataframe handling |
| `time_read_ultra_short_wide` | 1 row × 30K columns | Test extreme column counts |
| `time_read_with_columns` | Column projection | Test columnar read optimization |
| `time_read_with_date_ranges` | Time-based filtering | Test index-based filtering |
| `time_write_staged` | Staged writes | Test incomplete/staged write performance |

#### BatchBasicFunctions Class

Batch operations test multi-symbol performance:

```python
class BatchBasicFunctions:
    params = ([25_000, 50_000], [500, 1000])  # rows, num_symbols
    
    def time_write_batch(self, rows, num_symbols):
        payloads = [WritePayload(f"{sym}_sym", self.df) for sym in range(num_symbols)]
        self.fresh_lib.write_batch(payloads)
        
    def time_read_batch(self, rows, num_symbols):
        read_reqs = [ReadRequest(f"{sym}_sym") for sym in range(num_symbols)]
        self.lib.read_batch(read_reqs)
```

Sources:
- [python/benchmarks/basic_functions.py:32-156]()
- [python/benchmarks/basic_functions.py:158-248]()

### Query Statistics and Performance Monitoring

ArcticDB includes comprehensive query statistics tracking for performance analysis and optimization. The `query_stats` module provides detailed metrics about storage operations and their performance characteristics.

#### Query Statistics Collection

```mermaid
flowchart TB
    subgraph "Query Stats System"
        QueryStatsEnable["qs.enable()"]
        QueryStatsContext["qs.query_stats() context"]
        QueryStatsReset["qs.reset_stats()"]
        QueryStatsGet["qs.get_query_stats()"]
    end
    
    subgraph "Storage Operations Tracked"
        S3Operations["S3 Operations"]
        KeyTypes["Key Types"]
        Metrics["Performance Metrics"]
    end
    
    subgraph "S3 Operation Types"
        S3GetObject["S3_GetObject"]
        S3PutObject["S3_PutObject"] 
        S3ListObjectsV2["S3_ListObjectsV2"]
        S3DeleteObjects["S3_DeleteObjects"]
        S3HeadObject["S3_HeadObject"]
    end
    
    subgraph "Key Type Categories"  
        TABLEDATA["TABLE_DATA"]
        TABLEINDEX["TABLE_INDEX"]
        VERSION["VERSION"]
        VERSIONREF["VERSION_REF"]
        SYMBOLLIST["SYMBOL_LIST"]
        SNAPSHOTREF["SNAPSHOT_REF"]
    end
    
    QueryStatsEnable --> S3Operations
    S3Operations --> S3GetObject
    S3Operations --> S3PutObject
    S3Operations --> S3ListObjectsV2
    S3Operations --> S3DeleteObjects
    S3Operations --> S3HeadObject
    
    S3GetObject --> TABLEDATA
    S3GetObject --> TABLEINDEX
    S3PutObject --> VERSION
    S3PutObject --> VERSIONREF
    S3ListObjectsV2 --> SYMBOLLIST
    S3HeadObject --> SNAPSHOTREF
```

#### Statistics Output Format

Query statistics provide detailed breakdowns by operation type and key category:

```python
{
    "storage_operations": {
        "S3_GetObject": {
            "TABLE_DATA": {
                "count": 2,
                "size_bytes": 158,
                "total_time_ms": 31
            },
            "TABLE_INDEX": {
                "count": 2, 
                "size_bytes": 1990,
                "total_time_ms": 32
            }
        },
        "S3_PutObject": {
            "VERSION_REF": {
                "count": 2,
                "size_bytes": 1241,
                "total_time_ms": 31
            }
        }
    }
}
```

#### Performance Testing Integration

Query stats are extensively used in performance testing:

```python
def test_query_stats_read_write(s3_version_store_v1, clear_query_stats):
    qs.enable()
    s3_version_store_v1.write("a", 1)
    s3_version_store_v1.read("a") 
    stats = qs.get_query_stats()
    
    # Verify expected operation counts and performance
    assert stats["storage_operations"]["S3_GetObject"]["TABLE_DATA"]["count"] == 1
    assert stats["storage_operations"]["S3_PutObject"]["VERSION"]["size_bytes"] > 0
```

Sources:
- [python/tests/integration/toolbox/test_query_stats.py:7-85]()
- [python/tests/integration/toolbox/test_query_stats.py:234-320]()
- [python/tests/integration/toolbox/test_query_stats.py:415-506]()

### Modification Operations Benchmarks

ArcticDB includes specialized benchmarks for data modification operations that require careful setup and teardown to ensure valid measurements. These benchmarks test update, append, and delete operations under realistic conditions.

#### ModificationFunctions Class

```mermaid
flowchart TB
    subgraph "ModificationFunctions Setup"
        CopyOriginal["copytree(ARCTIC_DIR, ARCTIC_DIR_ORIGINAL)"]
        GenerateDataframes["LargeAppendDataModify cache generation"]
        SetupSymbols["Write initial dataframes"]
    end
    
    subgraph "Test Execution" 
        TimeUpdateSingle["time_update_single"]
        TimeUpdateHalf["time_update_half"]
        TimeUpdateUpsert["time_update_upsert"]
        TimeAppendLarge["time_append_large"] 
        TimeAppendSingle["time_append_single"]
        TimeDelete["time_delete"]
    end
    
    subgraph "Teardown Process"
        RestoreOriginal["rmtree(ARCTIC_DIR)"]
        CopyBack["copytree(ARCTIC_DIR_ORIGINAL, ARCTIC_DIR)"]
    end
    
    CopyOriginal --> GenerateDataframes
    GenerateDataframes --> SetupSymbols
    SetupSymbols --> TimeUpdateSingle
    SetupSymbols --> TimeUpdateHalf
    SetupSymbols --> TimeUpdateUpsert
    SetupSymbols --> TimeAppendLarge
    SetupSymbols --> TimeAppendSingle
    SetupSymbols --> TimeDelete
    
    TimeDelete --> RestoreOriginal
    RestoreOriginal --> CopyBack
```

Key characteristics of modification benchmarks:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `rounds` | 1 | Single measurement round |
| `number` | 1 | Single execution per setup/teardown |
| `repeat` | 3 | Three separate measurement cycles |
| `warmup_time` | 0 | No warmup (would invalidate write tests) |

#### Real Storage Modification Tests

The `AWSLargeAppendTests` class provides benchmarks against real AWS S3 storage:

```python
class AWSLargeAppendTests(AsvBase):
    params = [500_000, 1_000_000]  # num_rows
    library_manager = TestLibraryManager(storage=Storage.AMAZON, name_benchmark="APPEND_LARGE")
    
    def time_update_single(self, cache, num_rows):
        self.lib.update(self.symbol, self.cache.update_single_dict[num_rows])
        
    def time_append_large(self, cache, num_rows):
        large: pd.DataFrame = self.appends_list.pop(0)
        self.lib.append(self.symbol, large)
```

#### Data Generation Strategy

The `LargeAppendDataModify` class generates sequential, non-overlapping dataframes:

```python
def get_time_at_fraction_of_df(fraction, rows):
    end_time = pd.Timestamp("1/1/2023")
    time_delta = pd.tseries.offsets.DateOffset(seconds=round(rows * (fraction - 1)))
    return end_time + time_delta
```

This ensures that:
- Update operations target existing time ranges
- Append operations extend beyond existing data
- Upsert operations can create new time ranges
- No temporal overlap causes data conflicts

Sources:
- [python/benchmarks/basic_functions.py:259-411]()
- [python/benchmarks/real_modification_functions.py:45-189]()
- [python/benchmarks/basic_functions.py:250-254]()

### Version Chain Performance Benchmarks

The `IterateVersionChain` class specifically tests performance with long version histories, measuring how operations scale with version chain length and different caching strategies.

#### IterateVersionChain Configuration

```mermaid
classDiagram
    class IterateVersionChain {
        +CONNECTION_STRING: "lmdb://version_chain?map_size=20GB"
        +params: [25_000], ["forever", "default", "never"], [0.0, 0.99]
        +param_names: ["num_versions", "caching", "deleted"]
        +setup_cache()
        +setup(num_versions, caching, deleted)
    }
    
    class CachingStrategies {
        +forever: sys.maxsize reload interval
        +default: standard reload interval  
        +never: 0 reload interval
    }
    
    class VersionOperations {
        +time_load_all_versions()
        +time_list_undeleted_versions()
        +time_read_v0()
        +time_read_from_epoch()
        +time_read_alternating()
    }
    
    IterateVersionChain --> CachingStrategies
    IterateVersionChain --> VersionOperations
```

#### Version Chain Setup Strategy

The benchmark creates version chains with controlled deletion patterns:

```python
def setup_cache(self):
    for num_versions in num_versions_list:
        for deleted in deleted_list:  # [0.0, 0.99] - fraction deleted
            symbol = self.symbol(num_versions, deleted)
            for i in range(num_versions):
                lib.write(symbol, small_df)
                if (i == math.floor(deleted * num_versions)):
                    lib.delete(symbol)  # Delete at specified fraction
```

#### Caching Strategy Impact

The benchmark tests three different `VersionMap.ReloadInterval` configurations:

| Caching Mode | Configuration | Impact |
|-------------|---------------|---------|
| `"never"` | `ReloadInterval = 0` | Always reload from storage |
| `"default"` | Default interval | Standard caching behavior |
| `"forever"` | `ReloadInterval = sys.maxsize` | Cache indefinitely |

#### Version Access Patterns

Different access patterns test various performance characteristics:

```python
def time_read_v0(self, num_versions, caching, deleted):
    # Test reading first version (may be deleted)
    try:
        self.lib.read(symbol, as_of=0)
    except(NoSuchVersionException):
        pass

def time_read_from_epoch(self, num_versions, caching, deleted):
    # Test timestamp-based access
    self.lib.read(symbol, as_of=datetime.datetime.utcfromtimestamp(0))

def time_read_alternating(self, num_versions, caching, deleted):
    # Test mixed access patterns
    self.read_from_epoch(symbol)
    self.read_v0(symbol)
```

Sources:
- [python/benchmarks/version_chain.py:22-114]()
- [python/benchmarks/version_chain.py:35-53]()
- [python/benchmarks/version_chain.py:74-96]()

## 3. Continuous Integration Testing

ArcticDB integrates testing and benchmarking into its CI/CD pipeline using GitHub Actions. This ensures that new code changes maintain quality and performance standards.

```mermaid
flowchart TB
    PR["Pull Request"] --> CI["GitHub Actions CI"]
    
    subgraph "CI Process"
        BuildTests["Build Code"]
        RunUnitTests["Run Unit Tests"]
        RunIntegrationTests["Run Integration Tests"]
        RunBenchmarks["Run Selected Benchmarks"]
    end
    
    CI --> BuildTests
    BuildTests --> RunUnitTests
    RunUnitTests --> RunIntegrationTests
    RunIntegrationTests --> RunBenchmarks
    
    subgraph "Test Matrix"
        PythonVersions["Python Versions"]
        OperatingSystems["Operating Systems"]
        StorageBackends["Storage Backends"]
    end
    
    RunUnitTests --> PythonVersions
    RunUnitTests --> OperatingSystems
    RunIntegrationTests --> StorageBackends
```

The CI/CD pipeline includes:
- Building the C++ core with CMake
- Running tests across multiple Python versions
- Running tests across multiple operating systems
- Testing different storage backends
- Running selected benchmarks to detect performance regressions

Sources:
- [python/tests/conftest.py:7-69]()

This comprehensive testing and benchmarking system ensures that ArcticDB maintains high quality and performance standards as the codebase evolves.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/set_persistent_storage_env_vars/action.yml](.github/actions/set_persistent_storage_env_vars/action.yml)
- [.github/workflows/installation_tests.yml](.github/workflows/installation_tests.yml)
- [cpp/arcticdb/storage/s3/s3_settings.hpp](cpp/arcticdb/storage/s3/s3_settings.hpp)
- [python/arcticdb/storage_fixtures/s3.py](python/arcticdb/storage_fixtures/s3.py)
- [python/arcticdb/version_store/helper.py](python/arcticdb/version_store/helper.py)
- [python/installation_tests/test_installation.py](python/installation_tests/test_installation.py)
- [python/tests/compat/requirements-5.9.3.txt](python/tests/compat/requirements-5.9.3.txt)
- [python/tests/compat/requirements-5.9.3.yml](python/tests/compat/requirements-5.9.3.yml)
- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/integration/arcticdb/test_s3.py](python/tests/integration/arcticdb/test_s3.py)
- [python/tests/integration/arcticdb/version_store/test_symbol_list.py](python/tests/integration/arcticdb/version_store/test_symbol_list.py)

</details>



This document covers ArcticDB's comprehensive testing infrastructure, including test configuration, fixtures, storage backend testing, and CI/CD integration. The testing framework supports multiple storage backends, cross-platform validation, and both unit and integration testing scenarios.

For information about performance measurement and benchmarking, see [Benchmarking System](#8.2).

## Testing Architecture Overview

ArcticDB's testing framework is built around pytest with extensive fixture-based architecture supporting multiple storage backends and test scenarios. The framework provides both simulated and real storage testing capabilities across different platforms.

### Core Testing Components

```mermaid
graph TB
    subgraph "Test Configuration"
        conftest["conftest.py<br/>Central Configuration"]
        marks["Test Marks<br/>Storage/Feature Categories"]
        hypothesis["Hypothesis<br/>Property Testing"]
    end
    
    subgraph "Storage Fixtures"
        storage_factory["StorageFixtureFactory<br/>Abstract Base"]
        s3_factory["MotoS3StorageFixtureFactory"]
        lmdb_factory["LmdbStorageFixture"]
        azure_factory["AzuriteStorageFixtureFactory"]
        mongo_factory["MongoStorageFixture"]
        mem_factory["InMemoryStorageFixture"]
    end
    
    subgraph "Test Categories"
        unit_tests["Unit Tests<br/>Component Testing"]
        integration_tests["Integration Tests<br/>End-to-End Testing"]
        storage_tests["Storage Tests<br/>Backend Validation"]
        install_tests["Installation Tests<br/>Compatibility Validation"]
    end
    
    subgraph "CI/CD Pipeline"
        gh_actions["GitHub Actions<br/>Multi-platform Testing"]
        matrix_testing["Matrix Testing<br/>Python/OS Combinations"]
        persistent_storage["Persistent Storage<br/>Real Backend Testing"]
    end
    
    conftest --> storage_factory
    storage_factory --> s3_factory
    storage_factory --> lmdb_factory
    storage_factory --> azure_factory
    storage_factory --> mongo_factory
    storage_factory --> mem_factory
    
    storage_factory --> unit_tests
    storage_factory --> integration_tests
    storage_factory --> storage_tests
    
    marks --> storage_tests
    hypothesis --> unit_tests
    
    gh_actions --> matrix_testing
    gh_actions --> persistent_storage
    
    install_tests --> gh_actions
```

Sources: [python/tests/conftest.py:1-78](), [python/arcticdb/storage_fixtures/api.py](), [.github/workflows/installation_tests.yml:1-64]()

## Test Fixtures and Configuration

The testing framework is centered around `conftest.py`, which provides comprehensive fixture definitions for all supported storage backends and test scenarios.

### Central Configuration Structure

```mermaid
graph TB
    subgraph "conftest.py Core"
        pytest_config["pytest_configure<br/>Custom Markers"]
        hypothesis_config["Hypothesis Configuration<br/>Max Examples"]
        encoding_versions["EncodingVersion<br/>V1/V2 Support"]
    end
    
    subgraph "Session Fixtures"
        shared_storage["Shared Storage<br/>Session Scope"]
        storage_factories["Storage Factory<br/>Parameterized"]
        real_storage["Real Storage<br/>Environment Based"]
    end
    
    subgraph "Function Fixtures"
        arctic_client["arctic_client<br/>Parameterized Backends"]
        arctic_library["arctic_library<br/>Library Instance"]
        version_store["NativeVersionStore<br/>Low-level Access"]
    end
    
    subgraph "Utility Fixtures"
        lib_name["lib_name<br/>Unique Names"]
        sym_fixture["sym<br/>Symbol Names"]
        get_stderr["get_stderr<br/>Log Capture"]
    end
    
    pytest_config --> arctic_client
    hypothesis_config --> pytest_config
    encoding_versions --> arctic_client
    
    shared_storage --> storage_factories
    storage_factories --> arctic_client
    real_storage --> storage_factories
    
    arctic_client --> arctic_library
    arctic_library --> version_store
    
    lib_name --> arctic_library
    sym_fixture --> arctic_library
    get_stderr --> arctic_library
```

Sources: [python/tests/conftest.py:92-150](), [python/tests/conftest.py:536-592]()

### Test Parametrization and Filtering

The framework provides sophisticated test filtering and parametrization capabilities:

```mermaid
graph LR
    subgraph "Test Selection"
        filter_function["filter_out_unwanted_mark<br/>Runtime Filtering"]
        only_params["only_fixture_params<br/>Include Specific"]
        skip_params["skip_fixture_params<br/>Exclude Specific"]
    end
    
    subgraph "Parametrization"
        arctic_client_params["arctic_client<br/>9 Storage Backends"]
        encoding_params["encoding_version<br/>V1/V2 Variants"]
        backend_matrix["Storage Backend<br/>Matrix Testing"]
    end
    
    filter_function --> arctic_client_params
    only_params --> filter_function
    skip_params --> filter_function
    encoding_params --> arctic_client_params
    backend_matrix --> arctic_client_params
```

Sources: [python/tests/conftest.py:511-555](), [python/tests/conftest.py:146-149]()

## Storage Testing Framework

The storage testing framework provides both simulated and real storage backend testing through a hierarchical fixture system.

### Storage Fixture Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        storage_fixture["StorageFixture<br/>Abstract Base"]
        storage_factory["StorageFixtureFactory<br/>Factory Pattern"]
    end
    
    subgraph "Mock Storage"
        moto_s3["MotoS3StorageFixtureFactory<br/>S3 Simulation"]
        moto_nfs["MotoNfsBackedS3StorageFixtureFactory<br/>NFS Layout"]
        moto_gcp["MotoGcpS3StorageFixtureFactory<br/>GCP Simulation"]
        azurite["AzuriteStorageFixtureFactory<br/>Azure Simulation"]
        mock_s3_error["MockS3WithErrorSimulation<br/>Failure Testing"]
    end
    
    subgraph "Local Storage"
        lmdb_fixture["LmdbStorageFixture<br/>Local Database"]
        memory_fixture["InMemoryStorageFixture<br/>RAM Storage"]
    end
    
    subgraph "Real Storage"
        real_s3["Real S3<br/>AWS Integration"]
        real_gcp["Real GCP<br/>Google Cloud"]
        real_azure["Real Azure<br/>Microsoft Cloud"]
        mongo_storage["MongoDB<br/>Document Store"]
    end
    
    storage_fixture --> moto_s3
    storage_fixture --> lmdb_fixture
    storage_fixture --> memory_fixture
    storage_fixture --> real_s3
    
    storage_factory --> moto_s3
    storage_factory --> azurite
    storage_factory --> real_s3
    
    moto_s3 --> moto_nfs
    moto_s3 --> moto_gcp
    moto_s3 --> mock_s3_error
    
    real_s3 --> real_gcp
    real_s3 --> real_azure
```

Sources: [python/arcticdb/storage_fixtures/s3.py:60-316](), [python/tests/conftest.py:155-504]()

### Storage Backend Configuration

Each storage backend supports comprehensive configuration through environment variables and fixtures:

| Storage Backend | Mock Fixture | Real Fixture | Key Features |
|-----------------|--------------|--------------|--------------|
| **S3** | `MotoS3StorageFixtureFactory` | `real_s3_from_environment_variables` | SSL, authentication, versioning |
| **LMDB** | `LmdbStorageFixture` | N/A | Memory mapping, transactions |
| **Azure** | `AzuriteStorageFixtureFactory` | Environment-based | Container management, SSL |
| **GCP** | `MotoGcpS3StorageFixtureFactory` | `real_gcp_from_environment_variables` | XML API compatibility |
| **MongoDB** | `auto_detect_server` | Environment-based | Document storage |
| **Memory** | `InMemoryStorageFixture` | N/A | Testing and caching |

Sources: [python/tests/conftest.py:196-504](), [python/arcticdb/storage_fixtures/s3.py:362-401]()

## Test Categories and Marks

The testing framework uses pytest marks to categorize and filter tests based on functionality and storage requirements.

### Test Mark Categories

```mermaid
graph TB
    subgraph "Storage Marks"
        sim_s3["SIM_S3_TESTS_MARK<br/>Simulated S3"]
        real_s3["REAL_S3_TESTS_MARK<br/>Real S3"]
        lmdb_mark["LMDB_TESTS_MARK<br/>Local LMDB"]
        azure_mark["AZURE_TESTS_MARK<br/>Azure Storage"]
        gcp_mark["SIM_GCP_TESTS_MARK<br/>GCP Storage"]
        mongo_mark["MONGO_TESTS_MARK<br/>MongoDB"]
        mem_mark["MEM_TESTS_MARK<br/>Memory Storage"]
    end
    
    subgraph "Feature Marks"
        storage_mark["storage<br/>Storage Functionality"]
        auth_mark["authentication<br/>Auth Testing"]
        pipeline_mark["pipeline<br/>Pipeline Testing"]
    end
    
    subgraph "Platform Marks"
        windows_mark["WINDOWS<br/>Platform Specific"]
        macos_mark["MACOS<br/>Platform Specific"]
        ssl_mark["SSL_TEST_SUPPORTED<br/>SSL Capability"]
    end
    
    subgraph "Version Marks"
        pandas_compat["PANDAS_2_COMPAT_TESTS_MARK<br/>Pandas 2.x"]
        venv_compat["VENV_COMPAT_TESTS_MARK<br/>Virtual Env"]
    end
```

Sources: [python/tests/util/mark.py](), [python/tests/conftest.py:92-96]()

### Test Execution Flow

```mermaid
graph TB
    subgraph "Test Discovery"
        pytest_collect["pytest Collection<br/>Test Discovery"]
        mark_filter["Mark Filtering<br/>Backend Selection"]
        param_filter["Parameter Filtering<br/>Runtime Selection"]
    end
    
    subgraph "Fixture Setup"
        storage_setup["Storage Setup<br/>Backend Initialization"]
        library_creation["Library Creation<br/>Test Environment"]
        cleanup_prep["Cleanup Preparation<br/>Resource Tracking"]
    end
    
    subgraph "Test Execution"
        test_run["Test Execution<br/>Actual Test Code"]
        assertion_check["Assertion Checking<br/>Result Validation"]
        error_handling["Error Handling<br/>Exception Management"]
    end
    
    subgraph "Cleanup"
        storage_cleanup["Storage Cleanup<br/>Resource Deallocation"]
        library_deletion["Library Deletion<br/>Environment Cleanup"]
        fixture_teardown["Fixture Teardown<br/>Memory Cleanup"]
    end
    
    pytest_collect --> mark_filter
    mark_filter --> param_filter
    param_filter --> storage_setup
    
    storage_setup --> library_creation
    library_creation --> cleanup_prep
    cleanup_prep --> test_run
    
    test_run --> assertion_check
    assertion_check --> error_handling
    error_handling --> storage_cleanup
    
    storage_cleanup --> library_deletion
    library_deletion --> fixture_teardown
```

Sources: [python/tests/conftest.py:650-731](), [python/tests/integration/arcticdb/test_s3.py:34-50]()

## CI/CD Integration

The testing framework integrates with GitHub Actions to provide comprehensive continuous integration across multiple platforms and configurations.

### GitHub Actions Test Matrix

```mermaid
graph TB
    subgraph "Trigger Events"
        schedule_trigger["Scheduled Runs<br/>Hourly Cron Jobs"]
        dispatch_trigger["Manual Dispatch<br/>Workflow Dispatch"]
        pr_trigger["Pull Request<br/>Automated Testing"]
    end
    
    subgraph "Test Matrix"
        os_matrix["OS Matrix<br/>Windows/macOS/Linux"]
        python_matrix["Python Matrix<br/>3.8-3.13"]
        backend_matrix["Backend Matrix<br/>Storage Combinations"]
        install_matrix["Installation Matrix<br/>pip/conda"]
    end
    
    subgraph "Storage Testing"
        lmdb_tests["LMDB Tests<br/>Local Storage"]
        s3_tests["S3 Tests<br/>Real AWS"]
        azure_tests["Azure Tests<br/>Real Azure"]
        simulated_tests["Simulated Tests<br/>Mock Backends"]
    end
    
    subgraph "Environment Setup"
        env_vars["Environment Variables<br/>Storage Configuration"]
        credentials["Credentials<br/>Secret Management"]
        deps_install["Dependencies<br/>Package Installation"]
    end
    
    schedule_trigger --> os_matrix
    dispatch_trigger --> python_matrix
    pr_trigger --> backend_matrix
    
    os_matrix --> lmdb_tests
    python_matrix --> s3_tests
    backend_matrix --> azure_tests
    install_matrix --> simulated_tests
    
    env_vars --> lmdb_tests
    credentials --> s3_tests
    deps_install --> azure_tests
```

Sources: [.github/workflows/installation_tests.yml:65-102](), [.github/actions/set_persistent_storage_env_vars/action.yml:18-103]()

### Installation Testing Workflow

The installation testing validates ArcticDB across different versions and installation methods:

```mermaid
graph LR
    subgraph "Version Testing"
        version_schedule["Version Schedule<br/>1.6.2 to 5.9.3"]
        version_matrix["Version Matrix<br/>12 Different Versions"]
        compatibility_check["Compatibility Check<br/>Python Version Support"]
    end
    
    subgraph "Installation Methods"
        pip_install["PyPI Installation<br/>pip requirements"]
        conda_install["Conda Installation<br/>conda-forge"]
        wheel_install["Wheel Installation<br/>Platform Specific"]
    end
    
    subgraph "Test Execution"
        basic_tests["Basic Tests<br/>Core Functionality"]
        storage_tests["Storage Tests<br/>Backend Validation"]
        compat_tests["Compatibility Tests<br/>Version Specific"]
    end
    
    version_schedule --> pip_install
    version_matrix --> conda_install
    compatibility_check --> wheel_install
    
    pip_install --> basic_tests
    conda_install --> storage_tests
    wheel_install --> compat_tests
```

Sources: [.github/workflows/installation_tests.yml:105-248](), [python/installation_tests/test_installation.py:1-482]()

## Storage Testing Implementation

The storage testing framework provides comprehensive validation of all supported storage backends through both unit and integration testing.

### Mock Storage Testing

Mock storage implementations enable fast, reliable testing without external dependencies:

```mermaid
graph TB
    subgraph "S3 Mock Testing"
        moto_server["Moto Server<br/>S3 API Simulation"]
        ssl_testing["SSL Testing<br/>Certificate Validation"]
        error_simulation["Error Simulation<br/>Failure Scenarios"]
        rate_limiting["Rate Limiting<br/>Throttling Simulation"]
    end
    
    subgraph "Error Injection"
        storage_failures["Storage Failures<br/>Network Errors"]
        timeout_simulation["Timeout Simulation<br/>Request Timeouts"]
        auth_failures["Auth Failures<br/>Credential Issues"]
    end
    
    subgraph "Behavioral Testing"
        bucket_versioning["Bucket Versioning<br/>Object Versioning"]
        nfs_layout["NFS Layout<br/>Directory Structure"]
        batch_operations["Batch Operations<br/>Multiple Objects"]
    end
    
    moto_server --> ssl_testing
    ssl_testing --> error_simulation
    error_simulation --> rate_limiting
    
    storage_failures --> timeout_simulation
    timeout_simulation --> auth_failures
    
    bucket_versioning --> nfs_layout
    nfs_layout --> batch_operations
```

Sources: [python/arcticdb/storage_fixtures/s3.py:614-729](), [python/tests/integration/arcticdb/test_s3.py:34-196]()

### Real Storage Integration

Real storage testing validates against actual cloud storage services:

| Environment Variable | Purpose | Default Value |
|---------------------|---------|---------------|
| `ARCTICDB_REAL_S3_ENDPOINT` | S3 endpoint URL | AWS S3 |
| `ARCTICDB_REAL_S3_BUCKET` | S3 bucket name | Test bucket |
| `ARCTICDB_REAL_S3_ACCESS_KEY` | AWS access key | From secrets |
| `ARCTICDB_REAL_S3_SECRET_KEY` | AWS secret key | From secrets |
| `ARCTICDB_REAL_S3_CLEAR` | Cleanup flag | `true` |
| `ARCTICDB_REAL_GCP_BUCKET` | GCP bucket name | Test bucket |
| `ARCTICDB_REAL_AZURE_CONTAINER` | Azure container | Test container |

Sources: [python/arcticdb/storage_fixtures/s3.py:362-378](), [.github/actions/set_persistent_storage_env_vars/action.yml:38-64]()

The testing framework provides comprehensive coverage of ArcticDB's functionality across all supported storage backends, platforms, and Python versions, ensuring reliable operation in diverse deployment scenarios.

---

# Page: Benchmarking System

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/.asv/results/benchmarks.json](python/.asv/results/benchmarks.json)
- [python/benchmarks/basic_functions.py](python/benchmarks/basic_functions.py)
- [python/benchmarks/common.py](python/benchmarks/common.py)
- [python/benchmarks/real_modification_functions.py](python/benchmarks/real_modification_functions.py)
- [python/benchmarks/version_chain.py](python/benchmarks/version_chain.py)
- [python/hashes_to_benchmark.txt](python/hashes_to_benchmark.txt)
- [python/tests/integration/toolbox/test_query_stats.py](python/tests/integration/toolbox/test_query_stats.py)

</details>



## Purpose and Scope

This document describes ArcticDB's performance benchmarking system, which is used to measure and track the performance of various operations over time. The benchmarking system helps identify performance regressions, validate optimizations, and ensure consistent performance across different storage backends and data shapes.

The benchmarking system focuses on measuring execution time and memory usage for core operations like read, write, append, update, and delete across different data sizes and configurations. For information about the testing framework used for functional testing, see [Testing Framework](#8.1).

## Overview

ArcticDB uses the Airspeed Velocity (ASV) framework to run benchmarks, track performance over time, and visualize results. The benchmarking system is designed to test various aspects of ArcticDB's performance with different:

- Data shapes (tall/narrow vs. short/wide dataframes)
- Operation types (read, write, update, append, delete)
- Storage backends (LMDB, S3, Azure)
- Data sizes (from thousands to millions of rows)
- Memory usage patterns

```mermaid
flowchart TB
    subgraph "Benchmarking System"
        ASV["ASV Framework"]
        BenchmarkClasses["Benchmark Classes<br/>BasicFunctions<br/>BatchBasicFunctions<br/>ModificationFunctions"]
        DataGenerators["Data Generators<br/>generate_pseudo_random_dataframe<br/>generate_random_floats_dataframe"]
        PerformanceTracking["Performance Tracking<br/>Time & Memory Measurements<br/>Historical Comparisons"]
    end

    subgraph "Execution Environment"
        EC2["EC2 Runners"]
        LocalDev["Local Development"]
        CI["CI Pipeline"]
    end

    subgraph "Storage Backends"
        LMDB["LMDB Storage"]
        S3["S3 Storage"]
        Azure["Azure Storage"]
    end

    ASV --> BenchmarkClasses
    BenchmarkClasses --> DataGenerators
    BenchmarkClasses --> LMDB
    BenchmarkClasses --> S3
    BenchmarkClasses --> Azure
    ASV --> PerformanceTracking
    
    EC2 --> ASV
    LocalDev --> ASV
    CI --> ASV
```

Sources:
- [python/benchmarks/basic_functions.py:21-156]()
- [python/benchmarks/common.py:27-53]()

## Benchmark Classes

ArcticDB's benchmarking system is organized around several key benchmark classes that test different aspects of the system:

### Basic Functions

The `BasicFunctions` class tests fundamental operations like read and write with various data shapes and sizes. It measures both execution time and peak memory usage.

Key operations tested:
- Simple reads and writes
- Reading with column filtering
- Reading with date ranges
- Reading with query builder
- Staged writes

```mermaid
classDiagram
    class BasicFunctions {
        +CONNECTION_STRING: String
        +WIDE_DF_ROWS: Integer
        +WIDE_DF_COLS: Integer
        +DATE_RANGE: Tuple
        +setup_cache()
        +setup(rows)
        +teardown(rows)
        +time_read(rows)
        +time_write(rows)
        +time_read_with_columns(rows)
        +time_read_with_date_ranges(rows)
        +peakmem_read(rows)
        +peakmem_write(rows)
    }
```

Sources:
- [python/benchmarks/basic_functions.py:32-155]()
- [python/.asv/results/benchmarks.json:2-162]()

### Batch Operations

The `BatchBasicFunctions` class tests batch operations (reading and writing multiple symbols at once), which are important for high-throughput scenarios.

Key operations tested:
- Batch reads
- Batch writes
- Batch updates
- Batch reads with filtering

```mermaid
classDiagram
    class BatchBasicFunctions {
        +CONNECTION_STRING: String
        +DATE_RANGE: Tuple
        +setup_cache()
        +setup(rows, num_symbols)
        +teardown(rows, num_symbols)
        +time_write_batch(rows, num_symbols)
        +time_read_batch(rows, num_symbols)
        +time_update_batch(rows, num_symbols)
        +time_read_batch_with_columns(rows, num_symbols)
        +peakmem_write_batch(rows, num_symbols)
        +peakmem_read_batch(rows, num_symbols)
    }
```

Sources:
- [python/benchmarks/basic_functions.py:158-247]()

### Modification Functions

The `ModificationFunctions` class tests operations that modify existing data, such as updates, appends, and deletes. These operations have different performance characteristics than simple reads and writes.

Key operations tested:
- Single and bulk updates
- Appending data
- Deleting symbols
- Upsert operations

```mermaid
classDiagram
    class ModificationFunctions {
        +ARCTIC_DIR: String
        +CONNECTION_STRING: String
        +setup_cache()
        +setup(lad, rows)
        +teardown(lad, rows)
        +time_update_single(lad, rows)
        +time_update_half(lad, rows)
        +time_update_upsert(lad, rows)
        +time_append_large(lad, rows)
        +time_append_single(lad, rows)
        +time_delete(lad, rows)
    }
```

Sources:
- [python/benchmarks/basic_functions.py:259-412]()
- [python/benchmarks/real_modification_functions.py:44-189]()

### Version Chain Performance

The `IterateVersionChain` class tests the performance of operations related to version chains, which are important for time-series data with many versions.

Key operations tested:
- Loading all versions
- Listing undeleted versions
- Reading specific versions
- Reading with different caching strategies

```mermaid
classDiagram
    class IterateVersionChain {
        +CONNECTION_STRING: String
        +LIB_NAME: String
        +setup_cache()
        +setup(num_versions, caching, deleted)
        +teardown(num_versions, caching, deleted)
        +time_load_all_versions(num_versions, caching, deleted)
        +time_list_undeleted_versions(num_versions, caching, deleted)
        +time_read_v0(num_versions, caching, deleted)
    }
```

Sources:
- [python/benchmarks/version_chain.py:22-114]()

## Benchmark Parameters

The benchmarking system uses various parameters to test different scenarios:

### Data Size Parameters

Benchmarks are run with different data sizes to understand how performance scales:

```
PARAMS = [1_000_000, 1_500_000]  # Number of rows for standard benchmarks
BATCH_PARAMS = ([25_000, 50_000], [500, 1000])  # (rows, num_symbols) for batch benchmarks
```

### Data Shape Parameters

Different data shapes are tested to understand performance characteristics:

```
WIDE_DF_ROWS = 5_000  # Number of rows for wide dataframes
WIDE_DF_COLS = 30_000  # Number of columns for wide dataframes
ULTRA_SHORT_WIDE_DF_ROWS = 1  # Extreme case with 1 row and many columns
```

### Time Range Parameters

Date range filtering is tested with specific time ranges:

```
DATE_RANGE = (pd.Timestamp("2022-12-31"), pd.Timestamp("2023-01-01"))
```

Sources:
- [python/benchmarks/basic_functions.py:22-29]()
- [python/benchmarks/real_modification_functions.py:22-23]()

## Benchmark Data Generation

The benchmarking system uses several data generation functions to create test data with specific characteristics:

### Standard Dataframe Generation

```python
def generate_pseudo_random_dataframe(n, freq="s", end_timestamp="1/1/2023"):
    """
    Generates a Data Frame with 2 columns (timestamp and value) and N rows
    - timestamp contains timestamps with a given frequency that end at end_timestamp
    - value contains random floats that sum up to approximately N, for easier testing/verifying
    """
    # Generate random values such that their sum is equal to N
    values = np.random.uniform(0, 2, size=n)
    # Generate timestamps
    timestamps = pd.date_range(end=end_timestamp, periods=n, freq=freq)
    # Create dataframe
    df = pd.DataFrame({"value": values})
    df.index = timestamps
    return df
```

### Wide Dataframe Generation

```python
def generate_random_floats_dataframe(num_rows, num_cols):
    """
    Generates a dataframe of random 64 bit floats with num_rows rows and num_cols columns.
    Columns are named "col_n" for n in range(num_cols).
    Row range indexed.
    """
    columns = [f"col_{n}" for n in range(num_cols)]
    rng = np.random.default_rng()
    data = rng.random((num_rows, num_cols), dtype=np.float64)
    return pd.DataFrame(data, columns=columns)
```

Sources:
- [python/benchmarks/common.py:27-53]()

## Benchmark Execution Flow

The benchmarking system follows a specific execution flow for each benchmark:

```mermaid
sequenceDiagram
    participant ASV as "ASV Framework"
    participant BC as "Benchmark Class"
    participant DF as "Data Generators"
    participant ADB as "ArcticDB"
    participant Storage as "Storage Backend"
    
    ASV->>BC: setup_cache()
    BC->>DF: Generate test data
    BC->>ADB: Create libraries
    BC->>ADB: Pre-populate data
    
    loop For each parameter combination
        ASV->>BC: setup(params)
        BC->>ADB: Initialize connection
        BC->>ADB: Prepare test environment
        
        ASV->>BC: Run benchmark method
        BC->>ADB: Execute operation
        ADB->>Storage: Perform I/O
        Storage-->>ADB: Return results
        ADB-->>BC: Return results
        
        ASV->>BC: teardown(params)
        BC->>ADB: Clean up resources
    end
    
    ASV->>ASV: Record measurements
    ASV->>ASV: Compare with historical data
```

Sources:
- [python/benchmarks/basic_functions.py:44-91]()
- [python/benchmarks/basic_functions.py:167-199]()

## Measurement Types

The benchmarking system measures two primary aspects of performance:

### Execution Time

Time-based benchmarks measure how long operations take to execute. These are defined with the `time_` prefix in benchmark methods:

```python
def time_read(self, rows):
    self.lib.read(f"sym").data

def time_write(self, rows):
    self.fresh_lib.write(f"sym", self.df)
```

### Memory Usage

Memory-based benchmarks measure the peak memory usage during operations. These are defined with the `peakmem_` prefix:

```python
def peakmem_read(self, rows):
    self.lib.read(f"sym").data

def peakmem_write(self, rows):
    self.fresh_lib.write(f"sym", self.df)
```

Sources:
- [python/benchmarks/basic_functions.py:93-109]()
- [python/.asv/results/benchmarks.json:2-162]()

## Storage Backend Testing

The benchmarking system tests performance across different storage backends:

### LMDB (Local Storage)

Most benchmarks use LMDB as the default storage backend for consistent local testing:

```python
CONNECTION_STRING = "lmdb://basic_functions?map_size=20GB"
```

### Cloud Storage (S3, Azure)

Some benchmarks specifically test cloud storage performance:

```python
library_manager = TestLibraryManager(storage=Storage.AMAZON, name_benchmark="APPEND_LARGE")
```

Sources:
- [python/benchmarks/basic_functions.py:36]()
- [python/benchmarks/real_modification_functions.py:57]()

## Performance Tracking

The benchmarking system tracks performance over time using ASV's built-in tracking capabilities. This allows for:

1. Detecting performance regressions
2. Validating performance improvements
3. Understanding performance characteristics across different configurations

The system stores benchmark results in JSON format:

```json
{
    "basic_functions.BasicFunctions.time_read": {
        "code": "class BasicFunctions:\n    def time_read(self, rows):\n        self.lib.read(f\"sym\").data",
        "min_run_count": 2,
        "name": "basic_functions.BasicFunctions.time_read",
        "number": 5,
        "param_names": ["rows"],
        "params": [["1000000", "1500000"]],
        "repeat": 0,
        "rounds": 2,
        "sample_time": 0.01,
        "setup_cache_key": "basic_functions:44",
        "timeout": 6000,
        "type": "time",
        "unit": "seconds",
        "version": "a70c622c0ad6fd9d008c2b36342666f99b8c14f75d14c859d619cf2cc37e34ad",
        "warmup_time": 0
    }
}
```

Sources:
- [python/.asv/results/benchmarks.json:164-187]()
- [python/hashes_to_benchmark.txt:1-39]()

## Query Statistics

ArcticDB includes a query statistics system that can be used in benchmarks to gather detailed information about storage operations:

```python
def test_query_stats(s3_version_store_v1, clear_query_stats):
    s3_version_store_v1.write("a", 1)
    qs.enable()
    qs.reset_stats()

    s3_version_store_v1.list_symbols()
    verify_list_symbol_stats(1)
    s3_version_store_v1.list_symbols()
    verify_list_symbol_stats(2)
```

The query statistics system provides detailed information about:
- Number of storage operations
- Size of data transferred
- Time spent on each operation
- Operation types (read, write, delete)
- Storage object types (data, index, version)

Sources:
- [python/tests/integration/toolbox/test_query_stats.py:7-86]()
- [python/tests/integration/toolbox/test_query_stats.py:234-541]()

## Running Benchmarks

Benchmarks can be run in different environments:

### Local Development

Developers can run benchmarks locally to test performance changes:

```bash
# Run all benchmarks
asv run

# Run specific benchmarks
asv run --bench BasicFunctions

# Run with specific parameters
asv run --bench 'BasicFunctions.time_read'
```

### CI Pipeline

Benchmarks are run in the CI pipeline to detect performance regressions:

```bash
# Run a subset of benchmarks in CI
asv run --bench 'BasicFunctions.time_read' --quick
```

### EC2 Runners

For more consistent results, benchmarks can be run on dedicated EC2 instances:

```bash
# Run benchmarks on EC2
asv run --machine ec2-runner
```

## Conclusion

ArcticDB's benchmarking system provides a comprehensive framework for measuring and tracking performance across different operations, data shapes, and storage backends. By using ASV, the system can detect performance regressions, validate optimizations, and ensure consistent performance over time.

The benchmarking system is an essential tool for maintaining ArcticDB's high-performance characteristics and ensuring that new features and optimizations do not negatively impact performance.

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/codec/python_bindings.cpp](cpp/arcticdb/codec/python_bindings.cpp)
- [cpp/arcticdb/log/log.cpp](cpp/arcticdb/log/log.cpp)
- [cpp/arcticdb/processing/unsorted_aggregation.cpp](cpp/arcticdb/processing/unsorted_aggregation.cpp)
- [cpp/arcticdb/toolbox/library_tool.cpp](cpp/arcticdb/toolbox/library_tool.cpp)
- [cpp/arcticdb/toolbox/library_tool.hpp](cpp/arcticdb/toolbox/library_tool.hpp)
- [cpp/arcticdb/toolbox/python_bindings.cpp](cpp/arcticdb/toolbox/python_bindings.cpp)
- [cpp/arcticdb/util/error_code.hpp](cpp/arcticdb/util/error_code.hpp)
- [cpp/arcticdb/util/name_validation.cpp](cpp/arcticdb/util/name_validation.cpp)
- [cpp/arcticdb/util/name_validation.hpp](cpp/arcticdb/util/name_validation.hpp)
- [docs/mkdocs/docs/error_messages.md](docs/mkdocs/docs/error_messages.md)
- [python/arcticdb/toolbox/library_tool.py](python/arcticdb/toolbox/library_tool.py)
- [python/tests/integration/toolbox/test_library_tool.py](python/tests/integration/toolbox/test_library_tool.py)
- [python/tests/unit/arcticdb/version_store/test_unicode.py](python/tests/unit/arcticdb/version_store/test_unicode.py)

</details>



This document covers ArcticDB's development and debugging utilities, including low-level data access tools, error handling systems, and diagnostic utilities. These tools are primarily intended for debugging, testing, and advanced library management operations.

For information about the main Python API, see [Python Interface](#5). For testing infrastructure, see [Testing Framework](#8.1).

## LibraryTool - Low-Level Data Access

The `LibraryTool` provides direct access to ArcticDB's internal data structures and storage keys, enabling debugging and advanced data manipulation operations.

### Core Functionality

```mermaid
graph TB
    subgraph "LibraryTool Interface"
        PythonTool["LibraryTool<br/>(Python)"]
        CppTool["LibraryTool<br/>(C++)"]
    end
    
    subgraph "Key Operations"
        FindKeys["find_keys()"]
        ReadSegment["read_to_segment()"]
        ReadDataframe["read_to_dataframe()"]
        WriteSegment["write()"]
        RemoveKey["remove()"]
    end
    
    subgraph "Storage Access"
        Store["Store"]
        AsyncStore["AsyncStore"]
        VersionEngine["LocalVersionedEngine"]
    end
    
    subgraph "Data Inspection"
        ReadDescriptor["read_descriptor()"]
        ReadTimeseries["read_timeseries_descriptor()"]
        KeyExists["key_exists()"]
        CountKeys["count_keys()"]
    end
    
    PythonTool --> CppTool
    CppTool --> FindKeys
    CppTool --> ReadSegment
    CppTool --> WriteSegment
    CppTool --> RemoveKey
    CppTool --> ReadDescriptor
    CppTool --> ReadTimeseries
    CppTool --> KeyExists
    CppTool --> CountKeys
    
    FindKeys --> Store
    ReadSegment --> Store
    WriteSegment --> Store
    RemoveKey --> Store
    ReadDescriptor --> AsyncStore
    
    Store --> VersionEngine
    AsyncStore --> VersionEngine
```

**LibraryTool Key Operations and Storage Access**

The `LibraryTool` class provides both C++ and Python interfaces for low-level operations. The C++ implementation resides in [cpp/arcticdb/toolbox/library_tool.hpp:33-80]() and [cpp/arcticdb/toolbox/library_tool.cpp:28-169](), while the Python wrapper extends functionality in [python/arcticdb/toolbox/library_tool.py:34-204]().

**Key Management Operations:**

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `find_keys(KeyType)` | Find all keys of a specific type | `std::vector<VariantKey>` |
| `find_keys_for_id(KeyType, StreamId)` | Find keys for a specific symbol | `std::vector<VariantKey>` |
| `count_keys(KeyType)` | Count keys of a specific type | `int` |
| `key_exists(VariantKey)` | Check if a key exists | `bool` |
| `batch_key_exists(std::vector<VariantKey>)` | Batch key existence check | `std::vector<bool>` |

**Data Access Operations:**

| Method | Purpose | Description |
|--------|---------|-------------|
| `read_to_segment(VariantKey)` | Read raw segment data | Returns `Segment` for low-level access |
| `read_to_dataframe(VariantKey)` | Read as DataFrame | Converts segment to pandas DataFrame |
| `read_descriptor(VariantKey)` | Read stream descriptor | Returns field metadata |
| `read_timeseries_descriptor(VariantKey)` | Read timeseries descriptor | Returns DataFrame column information |

Sources: [cpp/arcticdb/toolbox/library_tool.hpp:33-80](), [cpp/arcticdb/toolbox/library_tool.cpp:28-169](), [python/arcticdb/toolbox/library_tool.py:34-204]()

### Advanced Data Manipulation

The LibraryTool provides specialized methods for handling incomplete data and debugging storage issues:

```mermaid
graph LR
    subgraph "Incomplete Data Management"
        AppendData["append_incomplete()"]
        OverwriteAppend["overwrite_append_data()"]
        UpdateColumnType["update_append_data_column_type()"]
    end
    
    subgraph "Segment Operations"
        ReadSegmentMem["read_to_segment_in_memory()"]
        SegmentToDF["segment_in_memory_to_dataframe()"]
        OverwriteSegment["overwrite_segment_in_memory()"]
    end
    
    subgraph "Storage Keys"
        AppendRef["APPEND_REF"]
        AppendData2["APPEND_DATA"]
        TableData["TABLE_DATA"]
        TableIndex["TABLE_INDEX"]
    end
    
    AppendData --> AppendRef
    OverwriteAppend --> AppendData2
    UpdateColumnType --> AppendData2
    ReadSegmentMem --> TableData
    ReadSegmentMem --> TableIndex
    SegmentToDF --> ReadSegmentMem
    OverwriteSegment --> ReadSegmentMem
```

**Advanced LibraryTool Operations**

**Incomplete Data Operations:**
- `append_incomplete(symbol, df)` - Adds data to the incomplete segment chain
- `update_append_data_column_type(key, column, type)` - Changes column types in append data
- `overwrite_append_data_with_dataframe(key, df)` - Replaces append data with new DataFrame

**Segment-Level Operations:**
- `read_to_segment_in_memory(key)` - Returns `SegmentInMemory` for direct manipulation
- `segment_in_memory_to_dataframe(segment)` - Converts segments to DataFrames
- `overwrite_segment_in_memory(key, segment)` - Replaces segment data

Sources: [python/arcticdb/toolbox/library_tool.py:177-204](), [python/tests/integration/toolbox/test_library_tool.py:252-365]()

## Error Handling System

ArcticDB implements a comprehensive categorized error system for precise error classification and handling:

```mermaid
graph TD
    subgraph "Error Categories"
        Internal["INTERNAL<br/>1xxx"]
        Normalization["NORMALIZATION<br/>2xxx"]
        MissingData["MISSING_DATA<br/>3xxx"]
        Schema["SCHEMA<br/>4xxx"]
        Storage["STORAGE<br/>5xxx"]
        Sorting["SORTING<br/>6xxx"]
        UserInput["USER_INPUT<br/>7xxx"]
        Compatibility["COMPATIBILITY<br/>8xxx"]
        Codec["CODEC<br/>9xxx"]
    end
    
    subgraph "Exception Hierarchy"
        ArcticException["ArcticException"]
        CategoryExceptions["ArcticCategorizedException<T>"]
        SpecificExceptions["ArcticSpecificException<T>"]
    end
    
    subgraph "Error Infrastructure"
        ErrorCode["ErrorCode enum"]
        ErrorCodeData["ErrorCodeData"]
        ThrowError["throw_error<T>()"]
    end
    
    Internal --> CategoryExceptions
    Normalization --> CategoryExceptions
    MissingData --> CategoryExceptions
    Schema --> CategoryExceptions
    Storage --> CategoryExceptions
    Sorting --> CategoryExceptions
    UserInput --> CategoryExceptions
    Compatibility --> CategoryExceptions
    Codec --> CategoryExceptions
    
    CategoryExceptions --> SpecificExceptions
    ArcticException --> CategoryExceptions
    
    ErrorCode --> ErrorCodeData
    ErrorCodeData --> ThrowError
    ThrowError --> SpecificExceptions
```

**ArcticDB Error Classification System**

### Error Categories and Codes

The error system categorizes failures into logical groups with specific numeric ranges:

| Category | Range | Purpose | Example Errors |
|----------|-------|---------|----------------|
| `INTERNAL` | 1000-1999 | Internal system failures | `E_ASSERTION_FAILURE`, `E_RUNTIME_ERROR` |
| `NORMALIZATION` | 2000-2999 | Data conversion issues | `E_INCOMPATIBLE_OBJECTS`, `E_WRONG_SHAPE` |
| `MISSING_DATA` | 3000-3999 | Data not found | `E_NO_SUCH_VERSION`, `E_NO_SYMBOL_DATA` |
| `SCHEMA` | 4000-4999 | Schema violations | `E_DESCRIPTOR_MISMATCH`, `E_COLUMN_DOESNT_EXIST` |
| `STORAGE` | 5000-5999 | Storage backend errors | `E_KEY_NOT_FOUND`, `E_LMDB_MAP_FULL` |
| `SORTING` | 6000-6999 | Data ordering issues | `E_UNSORTED_DATA` |
| `USER_INPUT` | 7000-7999 | Invalid user input | `E_INVALID_CHAR_IN_NAME`, `E_NAME_TOO_LONG` |
| `COMPATIBILITY` | 8000-8999 | Version compatibility | `E_UNRECOGNISED_COLUMN_STATS_VERSION` |
| `CODEC` | 9000-9999 | Encoding/decoding failures | `E_DECODE_ERROR`, `E_LZ4_ENCODING` |

### Exception Hierarchy

```cpp
// Template-based exception system
template<ErrorCategory error_category>
struct ArcticCategorizedException : public ArcticException;

template<ErrorCode specific_code>
struct ArcticSpecificException : public ArcticCategorizedException<get_error_category(specific_code)>;

// Convenience aliases
using StorageException = ArcticCategorizedException<ErrorCategory::STORAGE>;
using NoSuchVersionException = ArcticSpecificException<ErrorCode::E_NO_SUCH_VERSION>;
```

Sources: [cpp/arcticdb/util/error_code.hpp:18-278](), [docs/mkdocs/docs/error_messages.md:8-185]()

## Name Validation System

ArcticDB enforces naming constraints for symbols and libraries to ensure compatibility across different storage backends:

```mermaid
graph TD
    subgraph "Validation Functions"
        VerifySymbol["verify_symbol_key()"]
        VerifySnapshot["verify_snapshot_id()"]
        VerifyLibrary["verify_library_path()"]
        VerifyLibraryWrite["verify_library_path_on_write()"]
    end
    
    subgraph "Validation Rules"
        CharacterRange["ASCII 32-126"]
        UnsupportedChars["No *, <, >"]
        LengthLimit["Max 255 characters"]
        EmptyCheck["Non-empty strings"]
        PrefixSuffix["No invalid prefixes/suffixes"]
    end
    
    subgraph "Storage Compatibility"
        S3Rules["S3: No *, <, >"]
        LMDBRules["LMDB: No leading /"]
        MongoRules["Mongo: No leading /"]
        GeneralRules["General: ASCII printable"]
    end
    
    VerifySymbol --> CharacterRange
    VerifySymbol --> UnsupportedChars
    VerifySymbol --> LengthLimit
    VerifySymbol --> EmptyCheck
    
    VerifyLibrary --> PrefixSuffix
    VerifyLibraryWrite --> S3Rules
    
    S3Rules --> UnsupportedChars
    LMDBRules --> PrefixSuffix
    MongoRules --> PrefixSuffix
    GeneralRules --> CharacterRange
```

**Name Validation Rules and Storage Backend Compatibility**

### Validation Rules

| Constraint | Rule | Error Code |
|------------|------|------------|
| Character Set | ASCII 32-126 only | `E_INVALID_CHAR_IN_NAME` |
| Length | Maximum 255 characters | `E_NAME_TOO_LONG` |
| Empty Names | Must be non-empty | `E_EMPTY_NAME` |
| S3 Characters | No `*`, `<`, `>` characters | `E_INVALID_CHAR_IN_NAME` |
| Path Separators | No leading `/` for LMDB/Mongo | `E_INVALID_CHAR_IN_NAME` |

### Bypass Mechanism

The validation can be bypassed for backward compatibility:

```cpp
// Environment variable to disable strict checking
if (ConfigsMap::instance()->get_int("VersionStore.NoStrictSymbolCheck")) {
    // Skip validation for legacy symbol names
}
```

Sources: [cpp/arcticdb/util/name_validation.cpp:16-168](), [cpp/arcticdb/util/name_validation.hpp:17-41]()

## Storage and Migration Tools

### StorageMover

The `StorageMover` class provides utilities for migrating data between different storage backends:

```mermaid
graph LR
    subgraph "Storage Migration"
        SourceLib["Source Library"]
        TargetLib["Target Library"]
        StorageMover["StorageMover"]
    end
    
    subgraph "Migration Operations"
        GetKeys["get_all_source_keys()"]
        IncrementalCopy["incremental_copy()"]
        WriteKeys["write_keys_from_source_to_target()"]
        CloneSymbol["clone_all_keys_for_symbol()"]
    end
    
    subgraph "S3 Tools"
        S3Tool["S3StorageTool"]
        ListBucket["list_bucket()"]
        DeleteBucket["delete_bucket()"]
        GetObject["get_object()"]
        SetObject["write_object()"]
    end
    
    SourceLib --> StorageMover
    TargetLib --> StorageMover
    StorageMover --> GetKeys
    StorageMover --> IncrementalCopy
    StorageMover --> WriteKeys
    StorageMover --> CloneSymbol
    
    S3Tool --> ListBucket
    S3Tool --> DeleteBucket
    S3Tool --> GetObject
    S3Tool --> SetObject
```

**Storage Migration and S3 Management Tools**

### Key Migration Methods

| Method | Purpose |
|--------|---------|
| `get_all_source_keys()` | Retrieve all keys from source storage |
| `get_keys_in_source_only()` | Find keys missing in target |
| `incremental_copy()` | Copy only new/changed keys |
| `write_keys_from_source_to_target()` | Bulk key transfer |
| `clone_all_keys_for_symbol()` | Copy all data for a specific symbol |

### S3StorageTool

Provides direct S3 operations for bucket management and debugging:

```cpp
// S3 tool configuration
S3StorageTool tool(bucket_name, credential_name, credential_key, endpoint);
tool.list_bucket();     // List all objects
tool.delete_bucket();   // Clear bucket contents
tool.get_object(key);   // Retrieve specific object
tool.set_object(key, data); // Write object data
```

Sources: [cpp/arcticdb/toolbox/python_bindings.cpp:92-141]()

## Query Statistics and Monitoring

ArcticDB includes a query statistics system for performance monitoring and debugging:

```mermaid
graph TD
    subgraph "Query Stats API"
        Enable["query_stats.enable()"]
        Disable["query_stats.disable()"]
        Reset["query_stats.reset_stats()"]
        GetStats["query_stats.get_stats()"]
        IsEnabled["query_stats.is_enabled()"]
    end
    
    subgraph "Statistics Collection"
        QueryStats["QueryStats singleton"]
        StatsData["Performance metrics"]
        ThreadSafe["Thread-safe collection"]
    end
    
    subgraph "Usage Pattern"
        EnableStats["1. Enable collection"]
        RunQueries["2. Execute operations"]
        CollectStats["3. Retrieve statistics"]
        ResetStats["4. Reset for next test"]
    end
    
    Enable --> QueryStats
    Disable --> QueryStats
    Reset --> QueryStats
    GetStats --> StatsData
    IsEnabled --> QueryStats
    
    QueryStats --> ThreadSafe
    ThreadSafe --> StatsData
    
    EnableStats --> RunQueries
    RunQueries --> CollectStats
    CollectStats --> ResetStats
```

**Query Statistics Collection System**

### Statistics API

The query statistics system provides a singleton interface for collecting performance data:

```python
# Enable statistics collection
arcticdb_ext.tools.query_stats.enable()

# Check if enabled
if arcticdb_ext.tools.query_stats.is_enabled():
    # Perform operations
    lib.read("symbol")
    
    # Retrieve collected statistics
    stats = arcticdb_ext.tools.query_stats.get_stats()
    
    # Reset for next measurement
    arcticdb_ext.tools.query_stats.reset_stats()
```

Sources: [cpp/arcticdb/toolbox/python_bindings.cpp:153-170]()

## Python Integration

The development tools are exposed through comprehensive Python bindings that provide access to both high-level convenience functions and low-level C++ functionality:

```mermaid
graph TD
    subgraph "Python Module Structure"
        ToolsModule["arcticdb_ext.tools"]
        LibraryToolPy["LibraryTool (Python)"]
        LibraryToolCpp["LibraryTool (C++)"]
        QueryStatsModule["query_stats submodule"]
    end
    
    subgraph "Binding Layer"
        PyBind11["pybind11 bindings"]
        DataConversion["Python ↔ C++ conversion"]
        MemoryManagement["Memory management"]
    end
    
    subgraph "Utility Functions"
        MemUsage["print_mem_usage()"]
        EnvInspect["inspect_env_variable()"]
        LibConfig["read_unaltered_lib_cfg()"]
    end
    
    ToolsModule --> LibraryToolPy
    LibraryToolPy --> LibraryToolCpp
    ToolsModule --> QueryStatsModule
    
    LibraryToolCpp --> PyBind11
    QueryStatsModule --> PyBind11
    PyBind11 --> DataConversion
    PyBind11 --> MemoryManagement
    
    ToolsModule --> MemUsage
    ToolsModule --> EnvInspect
    ToolsModule --> LibConfig
```

**Python Bindings Architecture for Development Tools**

### Python Enhancement Layer

The Python wrapper extends the C++ `LibraryTool` with convenience methods:

```python
class LibraryTool(LibraryToolImpl):
    def read_to_dataframe(self, key: VariantKey) -> pd.DataFrame:
        """Convert segment to DataFrame with string handling."""
        return self.segment_in_memory_to_dataframe(
            self.read_to_segment_in_memory(key)
        )
    
    def dataframe_to_keys(self, df: pd.DataFrame, id: Union[str, int], 
                         filter_key_type: Optional[KeyType] = None) -> List[AtomKey]:
        """Convert DataFrame rows to AtomKey objects."""
        # Implementation converts each row to an AtomKey
```

### Integration with Version Store

The LibraryTool integrates closely with the version store for normalization operations:

```python
def normalize_dataframe_with_nvs_defaults(self, df: pd.DataFrame):
    """Normalize DataFrame using version store defaults."""
    write_options = self._nvs._lib_cfg.lib_desc.version.write_options
    dynamic_schema = resolve_defaults("dynamic_schema", write_options, False)
    dynamic_strings = self._nvs._resolve_dynamic_strings({})
    return normalize_dataframe(df, dynamic_schema=dynamic_schema, 
                             dynamic_strings=dynamic_strings)
```

Sources: [python/arcticdb/toolbox/library_tool.py:164-176](), [cpp/arcticdb/toolbox/python_bindings.cpp:24-171]()

---

# Page: Library Tools

# Library Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/codec/python_bindings.cpp](cpp/arcticdb/codec/python_bindings.cpp)
- [cpp/arcticdb/log/log.cpp](cpp/arcticdb/log/log.cpp)
- [cpp/arcticdb/processing/unsorted_aggregation.cpp](cpp/arcticdb/processing/unsorted_aggregation.cpp)
- [cpp/arcticdb/toolbox/library_tool.cpp](cpp/arcticdb/toolbox/library_tool.cpp)
- [cpp/arcticdb/toolbox/library_tool.hpp](cpp/arcticdb/toolbox/library_tool.hpp)
- [cpp/arcticdb/toolbox/python_bindings.cpp](cpp/arcticdb/toolbox/python_bindings.cpp)
- [python/arcticdb/toolbox/library_tool.py](python/arcticdb/toolbox/library_tool.py)
- [python/tests/integration/toolbox/test_library_tool.py](python/tests/integration/toolbox/test_library_tool.py)

</details>



Library Tools provides low-level debugging and data management utilities for ArcticDB development and troubleshooting. The primary component is the `LibraryTool` class, which offers direct access to storage operations, key manipulation, and segment-level data management that bypasses the normal high-level API.

For information about the main user-facing library interface, see [Library Class](#3.1). For storage backend implementations, see [Storage Backends](#4.1).

## LibraryTool Overview

The `LibraryTool` class serves as the main entry point for low-level library operations. It operates directly on the storage layer and provides access to ArcticDB's internal data structures and metadata.

```mermaid
graph TB
    subgraph "Python Layer"
        PyLibTool["LibraryTool (Python)"]
        PyAPI["Python API Extensions"]
    end
    
    subgraph "C++ Core"
        CppLibTool["LibraryTool (C++)"]
        VersionEngine["LocalVersionedEngine"]
        AsyncStore["AsyncStore"]
    end
    
    subgraph "Storage Layer"
        StorageLib["Library"]
        KeyTypes["KeyType Management"]
        SegmentOps["Segment Operations"]
    end
    
    PyLibTool --> CppLibTool
    PyAPI --> PyLibTool
    CppLibTool --> VersionEngine
    CppLibTool --> AsyncStore
    VersionEngine --> StorageLib
    AsyncStore --> StorageLib
    StorageLib --> KeyTypes
    StorageLib --> SegmentOps
```

The `LibraryTool` is instantiated with a reference to the underlying storage library and provides both C++ and Python interfaces for direct storage manipulation.

Sources: [cpp/arcticdb/toolbox/library_tool.hpp:33-81](), [python/arcticdb/toolbox/library_tool.py:34-38]()

## Key Operations

### Key Discovery and Management

The `LibraryTool` provides comprehensive key discovery capabilities across all storage key types:

| Operation | Method | Description |
|-----------|---------|-------------|
| Find by type | `find_keys(KeyType)` | Retrieve all keys of a specific type |
| Find by symbol | `find_keys_for_id(KeyType, StreamId)` | Find keys for a specific symbol/stream |
| Count keys | `count_keys(KeyType)` | Count keys of a given type |
| Key existence | `key_exists(VariantKey)` | Check if a key exists |
| Batch existence | `batch_key_exists(vector<VariantKey>)` | Check multiple keys efficiently |

```mermaid
graph LR
    LibTool["LibraryTool"]
    KeyTypes["Key Types"]
    
    subgraph "Storage Keys"
        VERSION_REF["VERSION_REF"]
        VERSION["VERSION"]
        TABLE_INDEX["TABLE_INDEX"] 
        TABLE_DATA["TABLE_DATA"]
        APPEND_REF["APPEND_REF"]
        APPEND_DATA["APPEND_DATA"]
        SNAPSHOT_REF["SNAPSHOT_REF"]
        Others["..."]
    end
    
    LibTool --> KeyTypes
    KeyTypes --> VERSION_REF
    KeyTypes --> VERSION
    KeyTypes --> TABLE_INDEX
    KeyTypes --> TABLE_DATA
    KeyTypes --> APPEND_REF
    KeyTypes --> APPEND_DATA
    KeyTypes --> SNAPSHOT_REF
    KeyTypes --> Others
```

Sources: [cpp/arcticdb/toolbox/library_tool.cpp:113-153](), [python/arcticdb/toolbox/library_tool.py:40-66]()

### Segment Operations

The tool provides direct access to segment-level operations for reading and writing data:

```mermaid
graph TB
    subgraph "Read Operations"
        ReadSeg["read_to_segment()"]
        ReadMem["read_to_segment_in_memory()"]
        ReadDF["read_to_dataframe()"]
        ReadDesc["read_descriptor()"]
        ReadMeta["read_metadata()"]
    end
    
    subgraph "Write Operations"
        Write["write()"]
        Overwrite["overwrite_segment_in_memory()"]
        Remove["remove()"]
    end
    
    subgraph "Storage Layer"
        CompSeg["Compressed Segment"]
        SegMem["SegmentInMemory"]
        DataFrame["pandas.DataFrame"]
    end
    
    ReadSeg --> CompSeg
    ReadMem --> SegMem
    ReadDF --> DataFrame
    Write --> CompSeg
    Overwrite --> SegMem
```

The `read_to_segment()` method returns compressed segments directly from storage, while `read_to_segment_in_memory()` decodes them into manipulable in-memory representations.

Sources: [cpp/arcticdb/toolbox/library_tool.cpp:48-76](), [python/arcticdb/toolbox/library_tool.py:68-97]()

## Data Manipulation Capabilities

### Append Data Management

The `LibraryTool` provides specialized functionality for managing append data, particularly useful for fixing data type mismatches in incomplete segments:

```mermaid
graph TB
    AppendRef["APPEND_REF Key"]
    AppendData1["APPEND_DATA Key 1"]
    AppendData2["APPEND_DATA Key 2"] 
    AppendData3["APPEND_DATA Key 3"]
    
    subgraph "Operations"
        UpdateType["update_append_data_column_type()"]
        OverwriteData["overwrite_append_data_with_dataframe()"]
        ReadChain["read_append_data_keys_from_ref()"]
    end
    
    AppendRef --> AppendData1
    AppendData1 --> AppendData2
    AppendData2 --> AppendData3
    
    UpdateType --> AppendData1
    UpdateType --> AppendData2
    OverwriteData --> AppendData3
```

The append data functionality is particularly valuable for resolving schema conflicts in streaming data scenarios where different data types may have been written to the same column.

Sources: [python/arcticdb/toolbox/library_tool.py:190-204](), [python/tests/integration/toolbox/test_library_tool.py:252-365]()

### DataFrame Conversion

The Python wrapper provides seamless conversion between ArcticDB's internal representations and pandas DataFrames:

| Method | Input | Output | Purpose |
|--------|-------|---------|---------|
| `read_to_dataframe()` | `VariantKey` | `pd.DataFrame` | Convert storage segment to DataFrame |
| `segment_in_memory_to_dataframe()` | `SegmentInMemory` | `pd.DataFrame` | Convert memory segment to DataFrame |
| `read_to_keys()` | `VariantKey` | `List[AtomKey]` | Extract key references from segments |
| `dataframe_to_keys()` | `pd.DataFrame` | `List[AtomKey]` | Convert DataFrame rows to keys |

Sources: [python/arcticdb/toolbox/library_tool.py:71-147]()

## Development and Debugging Utilities

### Environment and Configuration

The `LibraryTool` provides utilities for inspecting runtime configuration and environment variables:

```mermaid
graph LR
    LibTool["LibraryTool"]
    
    subgraph "Inspection"
        EnvVar["inspect_env_variable()"]
        LibCfg["read_unaltered_lib_cfg()"]
        KeyPath["get_key_path()"]
    end
    
    subgraph "Maintenance"
        ClearRefs["clear_ref_keys()"]
        BatchExists["batch_key_exists()"]
    end
    
    LibTool --> EnvVar
    LibTool --> LibCfg
    LibTool --> KeyPath
    LibTool --> ClearRefs
    LibTool --> BatchExists
```

The `inspect_env_variable()` method allows runtime inspection of environment variables, while `get_key_path()` provides the physical storage path for keys in the underlying storage system.

Sources: [cpp/arcticdb/toolbox/library_tool.cpp:159-167](), [cpp/arcticdb/toolbox/python_bindings.cpp:64-66]()

### Testing and Validation

The library tool provides comprehensive testing utilities demonstrated in the test suite:

```mermaid
graph TB
    subgraph "Test Scenarios"
        KeyTypes["Key Type Validation"]
        ReadWrite["Read/Write Operations"]
        AppendData["Append Data Manipulation"]
        VersionChain["Version Chain Iteration"]
        EmptyLibrary["Empty Library Detection"]
    end
    
    subgraph "Test Operations"
        PopulateDB["populate_db()"]
        AssertEqual["assert_frame_equal()"]
        SampleDF["sample_dataframe()"]
    end
    
    KeyTypes --> PopulateDB
    ReadWrite --> AssertEqual
    AppendData --> SampleDF
    VersionChain --> PopulateDB
```

The test suite demonstrates complex scenarios including version chain iteration, data type conflicts, and storage backend validation across different storage types.

Sources: [python/tests/integration/toolbox/test_library_tool.py:18-385]()

## Toolbox Ecosystem

The `LibraryTool` is part of a broader toolbox ecosystem that includes specialized utilities:

| Tool | Purpose | Key Methods |
|------|---------|-------------|
| `LibraryTool` | Low-level data management | `read_to_segment()`, `find_keys()` |
| `StorageMover` | Cross-storage migration | `incremental_copy()`, `clone_all_keys_for_symbol()` |
| `S3StorageTool` | S3-specific operations | `list_bucket()`, `delete_object()` |
| `ReliableStorageLock` | Distributed locking | `take_lock_guard()`, `free_lock_guard()` |

```mermaid
graph TB
    Toolbox["arcticdb.tools"]
    
    subgraph "Core Tools"
        LibTool["LibraryTool"]
        StorageMover["StorageMover"] 
        S3Tool["S3StorageTool"]
    end
    
    subgraph "Locking"
        ReliableLock["ReliableStorageLock"]
        LockManager["ReliableStorageLockManager"]
    end
    
    subgraph "Utilities"
        MemUsage["print_mem_usage()"]
        QueryStats["query_stats module"]
    end
    
    Toolbox --> LibTool
    Toolbox --> StorageMover
    Toolbox --> S3Tool
    Toolbox --> ReliableLock
    Toolbox --> LockManager
    Toolbox --> MemUsage
    Toolbox --> QueryStats
```

All toolbox utilities are exposed through Python bindings and provide both programmatic access and integration testing capabilities.

Sources: [cpp/arcticdb/toolbox/python_bindings.cpp:24-171]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/arcticdb/util/error_code.hpp](cpp/arcticdb/util/error_code.hpp)
- [cpp/arcticdb/util/name_validation.cpp](cpp/arcticdb/util/name_validation.cpp)
- [cpp/arcticdb/util/name_validation.hpp](cpp/arcticdb/util/name_validation.hpp)
- [docs/mkdocs/docs/error_messages.md](docs/mkdocs/docs/error_messages.md)
- [python/tests/unit/arcticdb/version_store/test_unicode.py](python/tests/unit/arcticdb/version_store/test_unicode.py)

</details>



This document covers ArcticDB's comprehensive error handling system, including error categorization, exception hierarchies, validation mechanisms, and error reporting patterns. This page focuses on the technical implementation details for developers working on ArcticDB's codebase.

For user-facing error messages and their resolutions, see the error messages documentation. For development tools and debugging utilities, see [Library Tools](#9.1).

## Error Architecture Overview

ArcticDB implements a structured error handling system with hierarchical error categories, specific error codes, and type-safe exception classes. The system provides both C++ exceptions and Python bindings for comprehensive error reporting.

```mermaid
graph TB
    subgraph "Error Code System"
        ErrorCategory["ErrorCategory enum<br/>INTERNAL, NORMALIZATION<br/>MISSING_DATA, SCHEMA<br/>STORAGE, SORTING<br/>USER_INPUT, COMPATIBILITY, CODEC"]
        ErrorCode["ErrorCode enum<br/>E_INVALID_RANGE, E_NO_SUCH_VERSION<br/>E_KEY_NOT_FOUND, etc."]
        ErrorCategory --> ErrorCode
    end
    
    subgraph "Exception Hierarchy"
        ArcticException["ArcticException<br/>Base exception class"]
        CategorizedEx["ArcticCategorizedException<br/>Template class by category"]
        SpecificEx["ArcticSpecificException<br/>Template class by error code"]
        ArcticException --> CategorizedEx
        CategorizedEx --> SpecificEx
    end
    
    subgraph "Error Utilities"
        Error["Error class<br/>Treat exceptions as data"]
        CheckOutcome["CheckOutcome variant<br/>Error or success"]
        ThrowError["throw_error<T> functions<br/>Template error throwing"]
    end
    
    subgraph "Validation Systems"
        NameValidation["Name validation<br/>verify_symbol_key<br/>verify_library_path"]
        ConfigValidation["Configuration validation<br/>Stored config checks"]
    end
    
    ErrorCode --> SpecificEx
    Error --> CheckOutcome
    ThrowError --> SpecificEx
    NameValidation --> ThrowError
    ConfigValidation --> ThrowError
    
    subgraph "Python Integration"
        PythonModule["python_module.cpp<br/>Error ecosystem registration"]
        ExceptionTranslation["Exception translation<br/>C++ to Python mapping"]
    end
    
    SpecificEx --> ExceptionTranslation
    ExceptionTranslation --> PythonModule
```

**Error Categories and Code Structure:**

```mermaid
graph TB
    subgraph "Error Category Scale"
        Scale["error_category_scale = 1000<br/>Categories use 1000s multiplier"]
    end
    
    subgraph "Categories (1000s)"
        Cat1["INTERNAL (1000s)<br/>E_INVALID_RANGE (1000)<br/>E_ASSERTION_FAILURE (1002)"]
        Cat2["NORMALIZATION (2000s)<br/>E_INCOMPATIBLE_OBJECTS (2000)<br/>E_WRONG_SHAPE (2004)"]
        Cat3["MISSING_DATA (3000s)<br/>E_NO_SUCH_VERSION (3000)<br/>E_NO_SYMBOL_DATA (3001)"]
        Cat4["SCHEMA (4000s)<br/>E_DESCRIPTOR_MISMATCH (4000)<br/>E_COLUMN_DOESNT_EXIST (4001)"]
        Cat5["STORAGE (5000s)<br/>E_KEY_NOT_FOUND (5000)<br/>E_LMDB_MAP_FULL (5010)"]
    end
    
    subgraph "Exception Types"
        Generic["ArcticCategorizedException<br/>Generic category exceptions"]
        Specific["ArcticSpecificException<br/>Specific error code exceptions"]
    end
    
    Scale --> Cat1
    Scale --> Cat2
    Scale --> Cat3
    Scale --> Cat4
    Scale --> Cat5
    
    Cat1 --> Generic
    Cat2 --> Generic
    Cat3 --> Specific
    Cat4 --> Generic
    Cat5 --> Specific
```

Sources: [cpp/arcticdb/util/error_code.hpp:25-37](), [cpp/arcticdb/util/error_code.hpp:56-110](), [cpp/arcticdb/util/error_code.hpp:142-144]()

## Error Categories and Codes

The error system organizes errors into logical categories with specific numeric codes. Each category handles a distinct class of errors within ArcticDB.

| Category | Code Range | Purpose | Key Error Codes |
|----------|------------|---------|-----------------|
| `INTERNAL` | 1000-1999 | Internal system errors | `E_INVALID_RANGE` (1000), `E_ASSERTION_FAILURE` (1002) |
| `NORMALIZATION` | 2000-2999 | Data serialization errors | `E_INCOMPATIBLE_OBJECTS` (2000), `E_WRONG_SHAPE` (2004) |
| `MISSING_DATA` | 3000-3999 | Data not found errors | `E_NO_SUCH_VERSION` (3000), `E_NO_SYMBOL_DATA` (3001) |
| `SCHEMA` | 4000-4999 | Schema validation errors | `E_DESCRIPTOR_MISMATCH` (4000), `E_COLUMN_DOESNT_EXIST` (4001) |
| `STORAGE` | 5000-5999 | Storage backend errors | `E_KEY_NOT_FOUND` (5000), `E_LMDB_MAP_FULL` (5010) |
| `SORTING` | 6000-6999 | Data sorting errors | `E_UNSORTED_DATA` (6000) |
| `USER_INPUT` | 7000-7999 | Invalid user input | `E_INVALID_USER_ARGUMENT` (7000), `E_NAME_TOO_LONG` (7003) |
| `COMPATIBILITY` | 8000-8999 | Version compatibility | `E_UNRECOGNISED_COLUMN_STATS_VERSION` (8000) |
| `CODEC` | 9000-9999 | Encoding/decoding errors | `E_DECODE_ERROR` (9000), `E_LZ4_ENCODING` (9003) |

The error codes use a structured numbering system where the category determines the thousands digit, allowing automatic categorization through `get_error_category()`.

Sources: [cpp/arcticdb/util/error_code.hpp:25-36](), [cpp/arcticdb/util/error_code.hpp:56-110](), [cpp/arcticdb/util/error_code.hpp:142-144]()

## Exception Hierarchy

ArcticDB implements a template-based exception hierarchy that provides both category-level and specific error code exceptions.

```mermaid
graph TB
    RuntimeError["std::runtime_error<br/>Standard C++ base"]
    
    subgraph "ArcticDB Exception Hierarchy"
        ArcticException["ArcticException<br/>Base ArcticDB exception<br/>Contains formatted message"]
        
        subgraph "Category-based Exceptions"
            InternalEx["InternalException<br/>ArcticCategorizedException<INTERNAL>"]
            NormalizationEx["NormalizationException<br/>ArcticCategorizedException<NORMALIZATION>"]
            SchemaEx["SchemaException<br/>ArcticCategorizedException<SCHEMA>"]
            StorageEx["StorageException<br/>ArcticCategorizedException<STORAGE>"]
            SortingEx["SortingException<br/>ArcticCategorizedException<SORTING>"]
            UserInputEx["UserInputException<br/>ArcticCategorizedException<USER_INPUT>"]
        end
        
        subgraph "Specific Code Exceptions"
            NoSuchVersionEx["NoSuchVersionException<br/>ArcticSpecificException<E_NO_SUCH_VERSION>"]
            PermissionEx["PermissionException<br/>ArcticSpecificException<E_PERMISSION>"]
            LMDBMapFullEx["LMDBMapFullException<br/>ArcticSpecificException<E_LMDB_MAP_FULL>"]
            S3RetryableEx["S3RetryableException<br/>ArcticSpecificException<E_S3_RETRYABLE>"]
            UnsortedDataEx["UnsortedDataException<br/>ArcticSpecificException<E_UNSORTED_DATA>"]
        end
    end
    
    RuntimeError --> ArcticException
    ArcticException --> InternalEx
    ArcticException --> NormalizationEx
    ArcticException --> SchemaEx
    ArcticException --> StorageEx
    ArcticException --> SortingEx
    ArcticException --> UserInputEx
    
    StorageEx --> PermissionEx
    StorageEx --> LMDBMapFullEx
    StorageEx --> S3RetryableEx
    SortingEx --> UnsortedDataEx
    ArcticException --> NoSuchVersionEx
```

**Template-based Exception Design:**

The exception system uses two main template classes:

- `ArcticCategorizedException<ErrorCategory>`: For category-level exceptions
- `ArcticSpecificException<ErrorCode>`: For specific error code exceptions with automatic category derivation

Sources: [cpp/arcticdb/util/error_code.hpp:146-165](), [cpp/arcticdb/util/error_code.hpp:179-201]()

## Error Raising Mechanisms

ArcticDB provides multiple mechanisms for raising and handling errors, supporting both immediate throwing and deferred error handling patterns.

### Template-based Error Throwing

The `throw_error<ErrorCode>()` template function provides type-safe error throwing with automatic exception type selection:

```cpp
// Generic template - throws categorized exception
template<ErrorCode error_code>
[[noreturn]] void throw_error(const std::string& msg);

// Specialized templates for specific exceptions
template<>
[[noreturn]] inline void throw_error<ErrorCode::E_PERMISSION>(const std::string& msg);
```

### Error-as-Data Pattern

The `Error` class and `CheckOutcome` variant enable treating exceptions as data for deferred error handling:

```mermaid
graph LR
    subgraph "Error as Data"
        Error["Error class<br/>raiser_: Function<void(string)><br/>msg_: string"]
        CheckOutcome["CheckOutcome variant<br/>std::variant<Error, std::monostate>"]
        ThrowMethod["throw_error() method<br/>Deferred exception throwing"]
    end
    
    subgraph "Usage Pattern"
        Validation["Validation function<br/>Returns CheckOutcome"]
        ErrorCheck["Check for Error variant<br/>Handle or propagate"]
        ThrowDeferred["Call throw_error()<br/>When ready to throw"]
    end
    
    Error --> CheckOutcome
    Error --> ThrowMethod
    Validation --> CheckOutcome
    CheckOutcome --> ErrorCheck
    ErrorCheck --> ThrowDeferred
    ThrowDeferred --> ThrowMethod
```

Sources: [cpp/arcticdb/util/error_code.hpp:168-177](), [cpp/arcticdb/util/error_code.hpp:203-276]()

## Validation Systems

ArcticDB implements comprehensive validation systems for names, paths, and other user inputs with consistent error reporting.

### Name Validation Architecture

```mermaid
graph TB
    subgraph "Validation Functions"
        VerifySymbol["verify_symbol_key()<br/>Validates symbol names<br/>Returns CheckOutcome"]
        VerifySnapshot["verify_snapshot_id()<br/>Validates snapshot names<br/>Returns CheckOutcome"]
        VerifyLibrary["verify_library_path()<br/>Validates library paths<br/>Throws immediately"]
        VerifyLibraryWrite["verify_library_path_on_write()<br/>Strict validation for writes<br/>Throws immediately"]
    end
    
    subgraph "Validation Rules"
        ASCIIRange["ASCII Range Check<br/>Characters 32-126 only"]
        UnsupportedChars["Unsupported Characters<br/>*, <, > for S3 compatibility"]
        LengthCheck["Length Validation<br/>MAX_SYMBOL_LENGTH = 254"]
        EmptyCheck["Empty String Check<br/>E_EMPTY_NAME error"]
        PrefixSuffix["Prefix/Suffix Rules<br/>Storage-specific constraints"]
    end
    
    subgraph "Configuration"
        NoStrictCheck["NoStrictSymbolCheck config<br/>Bypass validation<br/>Backwards compatibility"]
        StorageSpecific["Storage-specific rules<br/>LMDB, Mongo constraints"]
    end
    
    VerifySymbol --> ASCIIRange
    VerifySymbol --> UnsupportedChars
    VerifySymbol --> LengthCheck
    VerifySymbol --> EmptyCheck
    
    VerifyLibrary --> PrefixSuffix
    VerifyLibraryWrite --> StorageSpecific
    
    NoStrictCheck --> VerifySymbol
    NoStrictCheck --> VerifySnapshot
```

**Validation Error Codes:**

| Error Code | Purpose | Validation Rule |
|------------|---------|-----------------|
| `E_EMPTY_NAME` (7102) | Empty string names | Name cannot be empty |
| `E_NAME_TOO_LONG` (7003) | Length validation | Max 254 characters |
| `E_INVALID_CHAR_IN_NAME` (7002) | Character validation | ASCII 32-126, no *, <, > |

Sources: [cpp/arcticdb/util/name_validation.cpp:21-90](), [cpp/arcticdb/util/name_validation.hpp:20-24](), [cpp/arcticdb/util/name_validation.cpp:92-128]()

## Error Handling Patterns

ArcticDB uses consistent patterns for error handling across different subsystems, providing both immediate and deferred error handling approaches.

### Immediate vs Deferred Error Handling

```mermaid
graph TB
    subgraph "Immediate Error Pattern"
        ImmediateValidation["Direct Validation<br/>verify_library_path()"]
        ImmediateThrow["Immediate Exception<br/>throw ArcticException"]
        ImmediateResult["Operation Failed<br/>Exception propagated"]
        
        ImmediateValidation --> ImmediateThrow
        ImmediateThrow --> ImmediateResult
    end
    
    subgraph "Deferred Error Pattern"
        DeferredValidation["Validation with Result<br/>verify_symbol_key()"]
        CheckOutcome["CheckOutcome Result<br/>Error or Success"]
        ErrorCheck["Check Error Variant<br/>std::holds_alternative<Error>"]
        DeferredThrow["Conditional Throwing<br/>error.throw_error()"]
        
        DeferredValidation --> CheckOutcome
        CheckOutcome --> ErrorCheck
        ErrorCheck --> DeferredThrow
    end
    
    subgraph "Usage Context"
        WriteOperations["Write Operations<br/>Strict validation<br/>Immediate errors"]
        ReadOperations["Read Operations<br/>Backwards compatibility<br/>Deferred errors"]
    end
    
    WriteOperations --> ImmediateValidation
    ReadOperations --> DeferredValidation
```

### Storage-Specific Error Handling

Different storage backends implement specialized error handling for their specific failure modes:

| Storage Type | Specific Exceptions | Error Codes |
|--------------|-------------------|-------------|
| **LMDB** | `LMDBMapFullException`, `UnexpectedLMDBErrorException` | `E_LMDB_MAP_FULL` (5010), `E_UNEXPECTED_LMDB_ERROR` (5011) |
| **S3** | `UnexpectedS3ErrorException`, `S3RetryableException` | `E_UNEXPECTED_S3_ERROR` (5020), `E_S3_RETRYABLE` (5021) |
| **Azure** | `UnexpectedAzureException` | `E_UNEXPECTED_AZURE_ERROR` (5030) |
| **MongoDB** | `MongoOperationNoReplyException`, `UnexpectedMongoException` | `E_MONGO_BULK_OP_NO_REPLY` (5050), `E_UNEXPECTED_MONGO_ERROR` (5051) |

### Unicode and Character Encoding Handling

ArcticDB handles Unicode strings throughout the system with specific validation and error handling for character encoding issues:

```mermaid
graph LR
    subgraph "Unicode Processing"
        UnicodeInput["Unicode Input<br/>Python strings<br/>Symbol names, data"]
        GILHandling["GIL Management<br/>Special Unicode handling<br/>Python/C++ bridge"]
        Validation["Character Validation<br/>ASCII range checks<br/>Storage compatibility"]
        ErrorHandling["Unicode Errors<br/>E_INVALID_CHAR_IN_NAME<br/>Encoding failures"]
    end
    
    UnicodeInput --> GILHandling
    GILHandling --> Validation
    Validation --> ErrorHandling
```

Sources: [cpp/arcticdb/util/name_validation.cpp:46-56](), [python/tests/unit/arcticdb/version_store/test_unicode.py:22-27](), [cpp/arcticdb/util/error_code.hpp:208-276]()

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs_build.yml](.github/workflows/docs_build.yml)
- [.github/workflows/ec2_runner_jobs.yml](.github/workflows/ec2_runner_jobs.yml)
- [.github/workflows/persistent_storage.yml](.github/workflows/persistent_storage.yml)
- [docs/README.md](docs/README.md)
- [docs/mkdocs/docs/api/index.md](docs/mkdocs/docs/api/index.md)
- [docs/mkdocs/docs/api/processing.md](docs/mkdocs/docs/api/processing.md)
- [docs/mkdocs/docs/faq.md](docs/mkdocs/docs/faq.md)
- [docs/mkdocs/docs/index.md](docs/mkdocs/docs/index.md)
- [docs/mkdocs/mkdocs.yml](docs/mkdocs/mkdocs.yml)
- [docs/mkdocs/overrides/main.html](docs/mkdocs/overrides/main.html)

</details>



## Purpose and Scope

This page documents ArcticDB's documentation system, covering the build pipeline, content generation, and deployment infrastructure that produces the user-facing documentation at docs.arcticdb.io. The system combines static site generation with automated API reference extraction to create comprehensive technical documentation.

For information about the actual technical content and user guides, see the published documentation at docs.arcticdb.io. For details about the build system that compiles the codebase itself, see [Build System](#7).

## Documentation Architecture

The documentation system is built on MkDocs with multiple plugins and automated workflows to handle different content types and deployment scenarios.

### Core Documentation Stack

```mermaid
graph TB
    subgraph "Content Sources"
        MarkdownFiles["Markdown Files<br/>docs/mkdocs/docs/"]
        JupyterNotebooks["Jupyter Notebooks<br/>notebooks/*.ipynb"]
        PythonDocstrings["Python Docstrings<br/>python/arcticdb/"]
        CppExtensions["C++ Extensions<br/>arcticdb_ext module"]
    end
    
    subgraph "Processing Pipeline"
        MkDocs["MkDocs<br/>Static Site Generator"]
        MkDocsStrings["mkdocstrings<br/>Python API Extraction"]
        MkDocsJupyter["mkdocs-jupyter<br/>Notebook Integration"]
        Pybind11Stubgen["pybind11-stubgen<br/>C++ Stub Generation"]
    end
    
    subgraph "Build System"
        GitHubActions["GitHub Actions<br/>docs_build.yml"]
        Mike["mike<br/>Version Management"]
        Black["black<br/>Code Formatting"]
    end
    
    subgraph "Output"
        StaticSite["Static HTML Site<br/>docs/mkdocs/site/"]
        VersionedDocs["Versioned Docs<br/>docs-pages branch"]
        LiveSite["docs.arcticdb.io<br/>Netlify Hosting"]
    end
    
    MarkdownFiles --> MkDocs
    JupyterNotebooks --> MkDocsJupyter
    PythonDocstrings --> MkDocsStrings
    CppExtensions --> Pybind11Stubgen
    
    MkDocs --> GitHubActions
    MkDocsJupyter --> GitHubActions
    MkDocsStrings --> GitHubActions
    Pybind11Stubgen --> GitHubActions
    
    GitHubActions --> Mike
    GitHubActions --> Black
    Mike --> StaticSite
    StaticSite --> VersionedDocs
    VersionedDocs --> LiveSite
```

Sources: [docs/mkdocs/mkdocs.yml:55-90](), [.github/workflows/docs_build.yml:52-56](), [docs/README.md:20-36]()

### MkDocs Configuration Structure

The documentation configuration defines the site structure, plugins, and content processing rules:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| **Site Metadata** | `site_name`, `site_url`, `repo_url` | Basic site information and GitHub integration |
| **Theme** | `material` with custom overrides | UI styling and navigation features |
| **Plugins** | `mkdocstrings`, `mkdocs-jupyter`, `mike` | Content processing and versioning |
| **Navigation** | Structured nav tree | Organized content hierarchy |
| **Extensions** | `admonition`, `pymdownx.superfences` | Enhanced markdown features |

Sources: [docs/mkdocs/mkdocs.yml:1-90]()

## Build System Components

### GitHub Actions Workflow

The documentation build process is automated through a comprehensive GitHub Actions workflow:

```mermaid
graph TB
    subgraph "Trigger Events"
        WorkflowDispatch["Manual Trigger<br/>workflow_dispatch"]
        WorkflowCall["Automated Call<br/>workflow_call"]
    end
    
    subgraph "Input Parameters"
        VersionInput["version: string<br/>Git tag format"]
        LatestInput["latest: boolean<br/>Alias as latest"]
        DeployInput["deploy: boolean<br/>Push to docs-pages"]
    end
    
    subgraph "Build Steps"
        Checkout["Checkout Code<br/>actions/checkout"]
        FetchPages["Fetch docs-pages<br/>git fetch origin"]
        DownloadWheel["Download Wheel<br/>dawidd6/action-download-artifact"]
        InstallDeps["Install Dependencies<br/>pip install mkdocs-material..."]
        StubGeneration["Generate Stubs<br/>pybind11-stubgen arcticdb_ext"]
        MikeDeploy["Version Deploy<br/>mike deploy"]
    end
    
    subgraph "Outputs"
        DocsPages["docs-pages Branch<br/>GitHub Repository"]
        NetlifyDeploy["Netlify Deploy<br/>docs.arcticdb.io"]
    end
    
    WorkflowDispatch --> VersionInput
    WorkflowCall --> VersionInput
    VersionInput --> Checkout
    LatestInput --> MikeDeploy
    DeployInput --> DocsPages
    
    Checkout --> FetchPages
    FetchPages --> DownloadWheel
    DownloadWheel --> InstallDeps
    InstallDeps --> StubGeneration
    StubGeneration --> MikeDeploy
    MikeDeploy --> DocsPages
    DocsPages --> NetlifyDeploy
```

Sources: [.github/workflows/docs_build.yml:1-98]()

### Dependency Management

The build system requires specific Python packages for different aspects of documentation generation:

- **mkdocs-material**: Material Design theme
- **mkdocs-jupyter**: Jupyter notebook integration  
- **mkdocstrings[python]**: Python API documentation extraction
- **black**: Code formatting for signatures
- **pybind11-stubgen**: C++ extension stub generation
- **mike**: Versioned documentation management

Sources: [.github/workflows/docs_build.yml:55](), [docs/README.md:30-36]()

## Content Generation Pipeline

### API Documentation Extraction

The system automatically generates API reference documentation from Python source code and C++ extensions:

```mermaid
graph LR
    subgraph "Python Sources"
        PythonModules["Python Modules<br/>arcticdb.*"]
        Docstrings["NumPy-style<br/>Docstrings"]
    end
    
    subgraph "C++ Extensions"
        Pybind11Module["arcticdb_ext<br/>pybind11 module"]
        StubFiles["Generated Stubs<br/>arcticdb_ext.pyi"]
    end
    
    subgraph "Processing"
        MkDocsStrings["mkdocstrings Handler<br/>python handler"]
        GriffeParser["griffe Parser<br/>Python AST analysis"]
    end
    
    subgraph "Output"
        APIReference["API Reference<br/>api/*.md files"]
    end
    
    PythonModules --> MkDocsStrings
    Docstrings --> MkDocsStrings
    Pybind11Module --> StubFiles
    StubFiles --> MkDocsStrings
    MkDocsStrings --> GriffeParser
    GriffeParser --> APIReference
```

Sources: [docs/mkdocs/mkdocs.yml:63-89](), [.github/workflows/docs_build.yml:68-74]()

### Content Organization

The documentation follows a hierarchical structure defined in the MkDocs navigation configuration:

| Section | Path | Content Type |
|---------|------|--------------|
| **Home** | `index.md`, `history.md`, `faq.md` | Getting started and overview |
| **Guides** | `tutorials/`, `technical/` | User tutorials and technical guides |  
| **Notebooks** | `notebooks/*.ipynb` | Interactive examples |
| **API Reference** | `api/*.md` | Auto-generated API documentation |

Sources: [docs/mkdocs/mkdocs.yml:91-142]()

## Versioned Documentation System

### Mike Version Management

The documentation uses `mike` for managing multiple versions simultaneously:

```mermaid
graph TB
    subgraph "Version Sources"
        MasterBranch["master Branch<br/>Development docs"]
        ReleaseTags["Release Tags<br/>v{version}-docs"]
    end
    
    subgraph "Mike Operations"
        MikeDeploy["mike deploy<br/>Version creation"]
        MikeSetDefault["mike set-default<br/>Latest alias"]
        MikeList["mike list<br/>Version listing"]
    end
    
    subgraph "Git Branches"
        DocsBranch["docs-pages Branch<br/>Compiled HTML"]
        WorkingBranch["Working Branch<br/>Source changes"]
    end
    
    subgraph "Deployment"
        NetlifyCD["Netlify CD<br/>Continuous deployment"]
        LiveSite["docs.arcticdb.io<br/>Version selector"]
    end
    
    MasterBranch --> MikeDeploy
    ReleaseTags --> MikeDeploy
    MikeDeploy --> DocsBranch
    MikeSetDefault --> DocsBranch
    DocsBranch --> NetlifyCD
    NetlifyCD --> LiveSite
    
    WorkingBranch --> MasterBranch
    WorkingBranch --> ReleaseTags
```

Sources: [.github/workflows/docs_build.yml:82-97](), [docs/README.md:76-108]()

### Version Workflow

The versioned documentation follows specific Git conventions:

1. **Development builds**: Built from selected branch HEAD, labeled as 'dev'
2. **Release builds**: Built from `v{version}-docs` tags  
3. **Latest alias**: Applied to the most recent stable release
4. **Branch management**: Release-specific branches like `v4.0.2-docs-branch`

Sources: [docs/README.md:92-108]()

## Development Workflow

### Local Development Setup

Developers can build and serve documentation locally using the standard MkDocs workflow:

```bash
# Install dependencies
pip install mkdocs-material mkdocs-jupyter mkdocstrings[python] black pybind11-stubgen mike

# Generate C++ extension stubs
cd docs/mkdocs  
pybind11-stubgen arcticdb_ext --ignore-all-errors -o .

# Build documentation
mkdocs build

# Serve development server
mkdocs serve -a 0.0.0.0:8000
```

Sources: [docs/README.md:52-67]()

### Template Customization

The documentation includes custom template overrides for enhanced functionality:

- **Version placeholder replacement**: Updates GitHub links to point to correct version
- **Notebook integration**: Adds GitHub and Google Colab links for notebooks  
- **Navigation enhancements**: Custom styling and navigation features

Sources: [docs/mkdocs/overrides/main.html:1-53](), [.github/workflows/docs_build.yml:57-66]()

### Quality Assurance

The build system includes several quality checks:

| Check Type | Implementation | Purpose |
|------------|----------------|---------|
| **Link validation** | `strict: true`, `validation` config | Ensures all internal links work |
| **Stub generation** | `pybind11-stubgen --ignore-all-errors` | Handles C++ extension documentation |
| **Code formatting** | `black` integration | Consistent code example formatting |

Sources: [docs/mkdocs/mkdocs.yml:7-13](), [.github/workflows/docs_build.yml:68-74]()