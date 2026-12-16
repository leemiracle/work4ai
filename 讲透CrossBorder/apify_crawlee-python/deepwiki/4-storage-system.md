<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · page 4 Storage System · fetched 2026-11-17 -->

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/code_examples/storages/opening.py](docs/guides/code_examples/storages/opening.py)
- [docs/guides/request_loaders.mdx](docs/guides/request_loaders.mdx)
- [docs/guides/storages.mdx](docs/guides/storages.mdx)
- [src/crawlee/storages/_dataset.py](src/crawlee/storages/_dataset.py)
- [src/crawlee/storages/_key_value_store.py](src/crawlee/storages/_key_value_store.py)
- [src/crawlee/storages/_request_queue.py](src/crawlee/storages/_request_queue.py)
- [src/crawlee/storages/_storage_instance_manager.py](src/crawlee/storages/_storage_instance_manager.py)
- [tests/unit/storage_clients/_memory/test_memory_kvs_client.py](tests/unit/storage_clients/_memory/test_memory_kvs_client.py)
- [tests/unit/storages/test_dataset.py](tests/unit/storages/test_dataset.py)
- [tests/unit/storages/test_key_value_store.py](tests/unit/storages/test_key_value_store.py)
- [tests/unit/storages/test_request_queue.py](tests/unit/storages/test_request_queue.py)
- [tests/unit/storages/test_storage_instance_manager.py](tests/unit/storages/test_storage_instance_manager.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Crawlee's storage architecture, explaining how data persistence, request management, structured results, and key-value artifacts are organized and managed across different storage types and backend implementations. 

For detailed documentation on the high-level storage APIs (`RequestQueue`, `Dataset`, `KeyValueStore`) and the `StorageInstanceManager`, see [Storage Abstractions](#4.1). For details on backend storage implementations (`SqlStorageClient`, `RedisStorageClient`, `FileSystemStorageClient`, `MemoryStorageClient`), named vs. unnamed storage scoping, and `purge_on_start` behavior, see [Storage Clients and Backends](#4.2).

---

## Storage Architecture Overview

The storage system bridges high-level user-facing data operations with underlying persistence layers through a three-tier architecture: high-level storage classes, the `StorageInstanceManager` caching layer, and the pluggable `StorageClient` abstraction.

Title: Storage System Architecture Overview
```mermaid
graph TB
    subgraph "High-Level Storage APIs"
        RQ["RequestQueue<br/>src/crawlee/storages/_request_queue.py"]
        DS["Dataset<br/>src/crawlee/storages/_dataset.py"]
        KVS["KeyValueStore<br/>src/crawlee/storages/_key_value_store.py"]
    end
    
    subgraph "Storage Instance Management"
        SIM["StorageInstanceManager<br/>src/crawlee/storages/_storage_instance_manager.py"]
        Cache["Storage Instance Cache"]
    end
    
    subgraph "Storage Client Abstraction"
        RQClient["RequestQueueClient<br/>src/crawlee/storage_clients/_base.py"]
        DSClient["DatasetClient<br/>src/crawlee/storage_clients/_base.py"]
        KVSClient["KeyValueStoreClient<br/>src/crawlee/storage_clients/_base.py"]
    end
    
    subgraph "Backend Implementations"
        MemorySC["MemoryStorageClient<br/>src/crawlee/storage_clients/_memory/"]
        FSSC["FileSystemStorageClient<br/>src/crawlee/storage_clients/_file_system/"]
        SqlSC["SqlStorageClient<br/>src/crawlee/storage_clients/_sql/"]
        RedisSC["RedisStorageClient<br/>src/crawlee/storage_clients/_redis/"]
    end
    
    RQ --> SIM
    DS --> SIM
    KVS --> SIM
    
    SIM --> Cache
    SIM --> RQClient
    SIM --> DSClient
    SIM --> KVSClient
    
    RQClient --> MemorySC
    DSClient --> FSSC
    KVSClient --> SqlSC
    RQClient --> RedisSC
```

Sources:
- [src/crawlee/storages/_request_queue.py:34-73]()
- [src/crawlee/storages/_dataset.py:33-67]()
- [src/crawlee/storages/_key_value_store.py:40-68]()
- [src/crawlee/storages/_storage_instance_manager.py:69-74]()

---

## Three Storage Types

Crawlee provides three specialized storage primitives, each targeting a distinct data handling workflow:

| Storage Type | Primary Role | Data Paradigm | Immutability / Mutability |
|-------------|--------------|---------------|--------------------------|
| **RequestQueue** | Managing and deduplicating URLs | Queue of `Request` objects | Stateful queue (pending, in-progress, handled) |
| **Dataset** | Storing tabular or structured results | Sequence of JSON-serializable records | Append-only immutable records |
| **KeyValueStore** | Storing arbitrary artifacts and state | Key-value dictionary with MIME types | Read, write, delete arbitrary keys |

For comprehensive method signatures, code examples, and usage patterns for each storage type, see [Storage Abstractions](#4.1).

Sources:
- [src/crawlee/storages/_request_queue.py:34-73]()
- [src/crawlee/storages/_dataset.py:33-67]()
- [src/crawlee/storages/_key_value_store.py:40-68]()

---

## Storage Clients and Backends

The `StorageClient` interface defines how storage clients create backend-specific clients for request queues, datasets, and key-value stores. Crawlee supports multiple out-of-the-box backend implementations ranging from ephemeral in-memory stores to robust SQL databases and distributed Redis clusters.

For detailed breakdowns of individual backend clients—including SQLAlchemy models, Redis key schemas, file-system disk layouts, and caching mechanisms—see [Storage Clients and Backends](#4.2), which includes:
- [SQL Storage Client](#4.2.1)
- [Redis Storage Client](#4.2.2)
- [File System and Memory Clients](#4.2.3)

Sources:
- [src/crawlee/storage_clients/_base.py:1-50]()
- [tests/unit/storages/test_storage_instance_manager.py:27-50]()

---

## Storage Instance Management and Caching

The `StorageInstanceManager` coordinates opening and caching of storage instances across the framework. When `open()` is invoked on any storage class (`RequestQueue`, `Dataset`, or `KeyValueStore`), the manager verifies whether an instance matching the requested storage type, identifier (`id`, `name`, or `alias`), and configuration cache key already exists in memory.

Title: Storage Instance Opening Flow
```mermaid
sequenceDiagram
    participant User
    participant Storage as "RequestQueue<br/>Dataset<br/>KeyValueStore"
    participant SIM as "StorageInstanceManager"
    participant Cache as "Instance Cache"
    participant Client as "StorageClient"
    
    User->>Storage: open(name='my-queue')
    Storage->>SIM: open_storage_instance()
    SIM->>Cache: Check cache
    
    alt Instance exists in cache
        Cache-->>SIM: Return cached instance
        SIM-->>Storage: Return instance
    else Instance not in cache
        SIM->>Client: create_rq_client()
        Client-->>SIM: Return client
        SIM->>Storage: Create new instance
        SIM->>Cache: Store in cache
        SIM-->>Storage: Return new instance
    end
    
    Storage-->>User: Return instance
```

Sources:
- [src/crawlee/storages/_storage_instance_manager.py:69-132]()
- [tests/unit/storages/test_storage_instance_manager.py:35-41]()

---

## Named vs. Unnamed Storage and Lifecycle

Storage instances can be scoped globally or per-run:
- **Named Storages**: Identified by a persistent `name` (e.g., `name='my-queue'`), persisting across crawler runs and useful for sharing data between executions.
- **Unnamed Storages**: Identified by an `alias` or default scope (`name=None`), which are temporary and scoped to a single run. By default, these are purged on crawler startup (`purge_on_start`).

For complete details on scoping, isolation, and purge behaviors, see [Storage Clients and Backends](#4.2).

Sources:
- [src/crawlee/storages/_storage_instance_manager.py:112-141]()
- [docs/guides/storages.mdx:78-91]()

---

