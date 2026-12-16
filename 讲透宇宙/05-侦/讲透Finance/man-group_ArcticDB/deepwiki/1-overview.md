<!-- source: DeepWiki mcp.deepwiki.com · repo man-group/ArcticDB · page 1 Overview · fetched 2026-11-12 -->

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

