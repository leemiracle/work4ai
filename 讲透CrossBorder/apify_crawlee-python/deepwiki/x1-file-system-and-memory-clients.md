<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · extra page File System and Memory Clients · fetched 2026-11-17 -->

# File System and Memory Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/storage_clients/_base/_dataset_client.py](src/crawlee/storage_clients/_base/_dataset_client.py)
- [src/crawlee/storage_clients/_file_system/_dataset_client.py](src/crawlee/storage_clients/_file_system/_dataset_client.py)
- [src/crawlee/storage_clients/_file_system/_key_value_store_client.py](src/crawlee/storage_clients/_file_system/_key_value_store_client.py)
- [src/crawlee/storage_clients/_memory/_dataset_client.py](src/crawlee/storage_clients/_memory/_dataset_client.py)
- [src/crawlee/storages/_utils.py](src/crawlee/storages/_utils.py)
- [tests/unit/storage_clients/_file_system/test_fs_dataset_client.py](tests/unit/storage_clients/_file_system/test_fs_dataset_client.py)
- [tests/unit/storage_clients/_file_system/test_fs_kvs_client.py](tests/unit/storage_clients/_file_system/test_fs_kvs_client.py)
- [tests/unit/storage_clients/_file_system/test_fs_rq_client.py](tests/unit/storage_clients/_file_system/test_fs_rq_client.py)
- [tests/unit/storage_clients/test_batch_records_by_size.py](tests/unit/storage_clients/test_batch_records_by_size.py)

</details>



## Purpose and Scope

This document details the architecture, on-disk layout, implementation specifics, batching logic, and test suites for the File System and In-Memory storage backends within Crawlee Python. These clients implement the `StorageClient` abstraction, providing persistence to local storage or fast, ephemeral volatile storage for testing and short-lived crawlers.

---

## 1. File System Storage Client Architecture

The file system storage subsystem is orchestrated by `FileSystemStorageClient`, which creates concrete subclients for datasets, key-value stores, and request queues. Data is persisted to disk under a configurable root directory (`storage_dir`).

### On-Disk Layout
The storage subsystem structures files in distinct subdirectories under `{storage_dir}`:

```
{STORAGE_DIR}/
├── datasets/
│   └── {DATASET_ID}/
│       ├── __metadata.json
│       ├── 000000001.json
│       └── 000000002.json
├── key_value_stores/
│   └── {STORE_ID}/
│       ├── __metadata.json
│       ├── INPUT.json
│       └── INPUT.json.__metadata.json
└── request_queues/
    └── {QUEUE_ID}/
        ├── __metadata.json
        └── {REQUEST_ID}.json
```

- **Datasets**: Each dataset resides in `datasets/{DATASET_ID}/` containing a `__metadata.json` file and numbered item files formatted with 9 digits (e.g., `000000001.json`) [src/crawlee/storage_clients/_file_system/_dataset_client.py:31-57]().
- **Key-Value Stores**: Each store resides in `key_value_stores/{STORE_ID}/` where keys map directly to filenames, accompanied by optional `.__metadata.json` files for record metadata [src/crawlee/storage_clients/_file_system/_key_value_store_client.py:32-54]().
- **Request Queues**: Each queue resides in `request_queues/{QUEUE_ID}/` where individual requests are serialized as JSON files alongside `__metadata.json` [tests/unit/storage_clients/_file_system/test_fs_rq_client.py:38-53]().

### Security and Path Validation
To prevent path traversal attacks when opening storages by name or alias, low-level file system clients validate subdirectory paths using `validate_subdirectory` and storage name/alias validators [src/crawlee/storage_clients/_file_system/_dataset_client.py:162](), [src/crawlee/storage_clients/_file_system/_key_value_store_client.py:160](), [src/crawlee/storages/_utils.py:14-28](). Any attempt to supply parent-directory references (`..`) or absolute paths outside `storage_dir` raises a `ValueError` [tests/unit/storage_clients/_file_system/test_fs_rq_client.py:55-80]().

```mermaid
graph TD
    A["FileSystemStorageClient"] --> B["FileSystemDatasetClient"]
    A --> C["FileSystemKeyValueStoreClient"]
    A --> D["FileSystemRequestQueryClient"]
    B --> E["DatasetMetadata"]
    C --> F["KeyValueStoreMetadata"]
    D --> G["RequestQueueMetadata"]
    B --> H["atomic_write"]
    C --> H
    D --> H
    H --> I["DiskStorageFiles"]
```
*Diagram 1: Mapping of File System Storage Client components to their underlying classes and file persistence utilities.*

Sources: 
- `src/crawlee/storage_clients/_file_system/_dataset_client.py` [src/crawlee/storage_clients/_file_system/_dataset_client.py:31-177]()
- `src/crawlee/storage_clients/_file_system/_key_value_store_client.py` [src/crawlee/storage_clients/_file_system/_key_value_store_client.py:32-176]()
- `tests/unit/storage_clients/_file_system/test_fs_rq_client.py` [tests/unit/storage_clients/_file_system/test_fs_rq_client.py:1-80]()
- `src/crawlee/storages/_utils.py` [src/crawlee/storages/_utils.py:14-28]()

---

## 2. In-Memory Storage Client Architecture

The in-memory storage subsystem (`MemoryStorageClient`) maintains all state in volatile memory using Python lists, dictionaries, and asynchronous concurrency primitives (`asyncio.Lock`). No files are written to disk, making it ideal for unit testing and ephemeral operations [src/crawlee/storage_clients/_memory/_dataset_client.py:23-34]().

### Component Structure
- `MemoryStorageClient`: Serves as the factory and manager for memory-backed subclients.
- `MemoryDatasetClient`: Stores records in an internal `_records` list of dictionaries, managing counts and metadata entirely in RAM [src/crawlee/storage_clients/_memory/_dataset_client.py:36-48]().
- `MemoryKeyValueStoreClient`: Maps string keys to byte/JSON/text payloads in an in-memory dictionary.
- `MemoryRequestQueueClient`: Maintains request queues in memory without persistence across process restarts.

```mermaid
graph TD
    J["MemoryStorageClient"] --> K["MemoryDatasetClient"]
    J --> L["MemoryKeyValueStoreClient"]
    J --> M["MemoryRequestQueueClient"]
    K --> N["_records_list"]
    L --> O["_store_dictionary"]
    M --> P["_queue_state"]
    N --> Q["VolatileRAMStorage"]
    O --> Q
    P --> Q
```
*Diagram 2: Mapping of In-Memory Storage Client components to their volatile RAM structures.*

Sources:
- `src/crawlee/storage_clients/_memory/_dataset_client.py` [src/crawlee/storage_clients/_memory/_dataset_client.py:23-99]()

---

## 3. Record Batching by Size

When interacting with storage clients or exporting data in batches, records must be partitioned efficiently. Crawlee provides the `batch_records_by_size` utility function to group records while respecting strict bounds on record counts and total byte sizes [tests/unit/storage_clients/test_batch_records_by_size.py:3-53]().

### Batching Logic and Parameters
The function `batch_records_by_size` takes an iterable of records and constraints (`max_records`, `max_bytes`) and yields batches based on the following rules:
1. **Record Count Bound**: A new batch is started immediately once the current batch reaches `max_records` [tests/unit/storage_clients/test_batch_records_by_size.py:15-22]().
2. **Byte Size Bound**: Adding the next record's size cannot cause the cumulative batch size to exceed `max_bytes` [tests/unit/storage_clients/test_batch_records_by_size.py:24-31]().
3. **Oversized Records**: If an individual record's size exceeds `max_bytes` on its own, it is isolated in its own single-item batch [tests/unit/storage_clients/test_batch_records_by_size.py:33-40]().
4. **Unknown Sizes**: Records with `None` size do not contribute toward the `max_bytes` calculation [tests/unit/storage_clients/test_batch_records_by_size.py:42-49]().

| Test Case | Inputs (`max_records`, `max_bytes`) | Behavior | Source Citation |
| :--- | :--- | :--- | :--- |
| `test_batches_are_bounded_by_record_count` | `max_records=2`, `max_bytes=1000` | Splits records into chunks of 2. | [tests/unit/storage_clients/test_batch_records_by_size.py:15-22]() |
| `test_batches_are_bounded_by_total_size` | `max_records=100`, `max_bytes=10` | Cuts batch when cumulative byte size hits limit. | [tests/unit/storage_clients/test_batch_records_by_size.py:24-31]() |
| `test_oversized_record_is_alone_in_its_batch` | `max_records=100`, `max_bytes=10` | Puts records > `max_bytes` into dedicated batch. | [tests/unit/storage_clients/test_batch_records_by_size.py:33-40]() |
| `test_unknown_size_counts_as_empty` | `max_records=100`, `max_bytes=10` | Treats `None` size as 0 bytes. | [tests/unit/storage_clients/test_batch_records_by_size.py:42-49]() |

Sources:
- `tests/unit/storage_clients/test_batch_records_by_size.py` [tests/unit/storage_clients/test_batch_records_by_size.py:1-53]()

---

## 4. Test Suites and Validation

Both storage backends are accompanied by comprehensive unit test suites verifying CRUD operations, metadata updating, concurrency safety, and error handling.

### File System Client Tests
- **`test_fs_rq_client.py`**: Validates directory creation, request file persistence, metadata timestamp updates (`created_at`, `accessed_at`, `modified_at`), re-opening existing queues by ID, and directory removal via `drop()` [tests/unit/storage_clients/_file_system/test_fs_rq_client.py:38-190]().
- **`test_fs_kvs_client.py`**: Ensures binary, text, and JSON serialization to disk, proper metadata file generation (`.{METADATA_FILENAME}`), and unlinking files upon deletion [tests/unit/storage_clients/_file_system/test_fs_kvs_client.py:79-158]().
- **`test_fs_dataset_client.py`**: Verifies dataset item persistence, pagination retrieval (`get_data`), and reopening behavior [tests/unit/storage_clients/_file_system/test_fs_dataset_client.py:81-180]().

Sources:
- `tests/unit/storage_clients/_file_system/test_fs_rq_client.py` [tests/unit/storage_clients/_file_system/test_fs_rq_client.py:1-191]()
- `tests/unit/storage_clients/_file_system/test_fs_kvs_client.py` [tests/unit/storage_clients/_file_system/test_fs_kvs_client.py:1-188]()
- `tests/unit/storage_clients/_file_system/test_fs_dataset_client.py` [tests/unit/storage_clients/_file_system/test_fs_dataset_client.py:1-180]()

---

