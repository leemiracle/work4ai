<!-- source: DeepWiki mcp.deepwiki.com · repo man-group/ArcticDB · page 3 Core Components · fetched 2026-11-12 -->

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

