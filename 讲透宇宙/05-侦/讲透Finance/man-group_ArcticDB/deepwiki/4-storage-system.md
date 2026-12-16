<!-- source: DeepWiki mcp.deepwiki.com · repo man-group/ArcticDB · page 4 Storage System · fetched 2026-11-12 -->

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

