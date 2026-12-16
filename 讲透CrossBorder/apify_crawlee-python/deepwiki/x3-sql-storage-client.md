<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · extra page SQL Storage Client · fetched 2026-11-17 -->

# SQL Storage Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/storage_clients.mdx](docs/guides/storage_clients.mdx)
- [src/crawlee/storage_clients/_sql/_client_mixin.py](src/crawlee/storage_clients/_sql/_client_mixin.py)
- [src/crawlee/storage_clients/_sql/_dataset_client.py](src/crawlee/storage_clients/_sql/_dataset_client.py)
- [src/crawlee/storage_clients/_sql/_db_models.py](src/crawlee/storage_clients/_sql/_db_models.py)
- [src/crawlee/storage_clients/_sql/_key_value_store_client.py](src/crawlee/storage_clients/_sql/_key_value_store_client.py)
- [src/crawlee/storage_clients/_sql/_request_queue_client.py](src/crawlee/storage_clients/_sql/_request_queue_client.py)
- [src/crawlee/storage_clients/_sql/_storage_client.py](src/crawlee/storage_clients/_sql/_storage_client.py)
- [tests/unit/crawlers/_stagehand/test_stagehand_crawler.py](tests/unit/crawlers/_stagehand/test_stagehand_crawler.py)
- [tests/unit/otel/test_crawler_instrumentor.py](tests/unit/otel/test_crawler_instrumentor.py)
- [tests/unit/storage_clients/_redis/test_redis_storage_client.py](tests/unit/storage_clients/_redis/test_redis_storage_client.py)
- [tests/unit/storage_clients/_sql/test_sql_dataset_client.py](tests/unit/storage_clients/_sql/test_sql_dataset_client.py)
- [tests/unit/storage_clients/_sql/test_sql_rq_client.py](tests/unit/storage_clients/_sql/test_sql_rq_client.py)
- [tests/unit/storage_clients/_sql/test_sql_storage_client.py](tests/unit/storage_clients/_sql/test_sql_storage_client.py)

</details>



## Purpose and Scope

This page details the SQLAlchemy-based storage client (`SqlStorageClient`) in Crawlee Python [src/crawlee/storage_clients/_sql/_storage_client.py:35-50](). It provides persistent, transactional, and concurrent-safe storage for datasets [src/crawlee/storage_clients/_sql/_dataset_client.py:43-56](), request queues [src/crawlee/storage_clients/_sql/_request_queue_client.py:54-75](), and key-value stores [src/crawlee/storage_clients/_sql/_key_value_store_client.py:37-58]() using relational databases. Supported backends include SQLite, PostgreSQL, MySQL, and MariaDB [docs/guides/storage_clients.mdx:31-31].

---

## 1. Storage Client Architecture and Initialization

The `SqlStorageClient` class acts as the central entry point for managing database engines and sessions for all SQL-backed storage instances [src/crawlee/storage_clients/_sql/_storage_client.py:35-50](). It accepts either a raw connection string or an existing `AsyncEngine`, defaulting to a local SQLite database (`crawlee.db`) if neither is provided [src/crawlee/storage_clients/_sql/_storage_client.py:41-44]().

```mermaid
classDiagram
    direction TB
    class StorageClient {
        <<abstract>>
    }
    class SqlStorageClient {
        -_connection_string: str
        -_engine: AsyncEngine
        +initialize(configuration: Configuration)
        +create_session() AsyncSession
        +close()
    }
    class SqlClientMixin {
        <<mixin>>
        +_safely_open()
        +_open()
    }
    class SqlDatasetClient {
        +open()
        +push_data()
        +get_data()
    }
    class SqlRequestQueueClient {
        +open()
        +add_batch_of_requests()
        +get_metadata()
    }
    class SqlKeyValueStoreClient {
        +open()
        +set_value()
        +get_value()
    }

    StorageClient <|-- SqlStorageClient : "inherits"
    SqlStorageClient --> SqlDatasetClient : "creates"
    SqlStorageClient --> SqlRequestQueueClient : "creates"
    SqlStorageClient --> SqlKeyValueStoreClient : "creates"
    SqlDatasetClient --|> SqlClientMixin : "mixes in"
    SqlRequestQueueClient --|> SqlClientMixin : "mixes in"
    SqlKeyValueStoreClient --|> SqlClientMixin : "mixes in"
```

*Diagram 1: Code Entity Space for SQL Storage Client Architecture*

Sources: `src/crawlee/storage_clients/_sql/_storage_client.py`, `src/crawlee/storage_clients/_sql/_client_mixin.py`, `src/crawlee/storage_clients/_sql/_dataset_client.py`, `src/crawlee/storage_clients/_sql/_request_queue_client.py`, `src/crawlee/storage_clients/_sql/_key_value_store_client.py`

### Dialect Support and Initialization Flow

When `SqlStorageClient.initialize()` is called, it verifies that the database dialect is one of the supported options (`sqlite`, `postgresql`, `mysql`, `mariadb`) [src/crawlee/storage_clients/_sql/_storage_client.py:55-55, 112-128](). It automatically creates all table schemas via `Base.metadata.create_all` and tracks schema versions using the `VersionDb` model [src/crawlee/storage_clients/_sql/_storage_client.py:134-150](). SQLite connections are automatically configured with Write-Ahead Logging (WAL) mode for enhanced concurrency [src/crawlee/storage_clients/_sql/_storage_client.py:45-46]().

Sources: `src/crawlee/storage_clients/_sql/_storage_client.py:35-173()`

---

## 2. Database Models and Schema Design

The SQL storage client maps storage entities to relational tables using SQLAlchemy 2.0 Declarative Base models [src/crawlee/storage_clients/_sql/_db_models.py:48-50]().

### Custom Types and Base Metadata

- **`AwareDateTime`**: A type decorator ensuring all datetime values returned from databases are timezone-aware (UTC) [src/crawlee/storage_clients/_sql/_db_models.py:17-32]().
- **`JsonField`**: Automatically resolves to `JSONB` on PostgreSQL and standard `JSON` on SQLite, MySQL, and MariaDB [src/crawlee/storage_clients/_sql/_db_models.py:35-46]().
- **`StorageMetadataDb`**: A mixin defining common metadata columns: `internal_name`, `name`, `accessed_at`, `created_at`, `modified_at`, and `buffer_locked_until` [src/crawlee/storage_clients/_sql/_db_models.py:52-72]().

### Entity Tables

| Table Name | Associated Model | Key Columns / Features |
| :--- | :--- | :--- |
| `datasets` | `DatasetMetadataDb` | `dataset_id` (PK), `item_count`, relationship to `dataset_records` with `CASCADE` [src/crawlee/storage_clients/_sql/_db_models.py:74-91]() |
| `dataset_records` | `DatasetItemDb` | `item_id` (PK, auto-increment), `dataset_id` (FK), `data` (JSON/JSONB) [src/crawlee/storage_clients/_sql/_db_models.py:177-195]() |
| `request_queues` | `RequestQueueMetadataDb` | `request_queue_id` (PK), request counts, `had_multiple_clients` flag [src/crawlee/storage_clients/_sql/_db_models.py:94-125]() |
| `request_queue_records` | `RequestDb` | `id` (PK), `request_queue_id` (FK), `unique_key`, `sequence_number`, `json` payload [src/crawlee/storage_clients/_sql/_db_models.py:197-230]() |
| `key_value_stores` | `KeyValueStoreMetadataDb` | `key_value_store_id` (PK), relationship to `key_value_store_records` [src/crawlee/storage_clients/_sql/_db_models.py:127-142]() |
| `key_value_store_records` | `KeyValueStoreRecordDb` | Composite PK (`key_value_store_id`, `key`), `value` (`LargeBinary`), `content_type`, `size` [src/crawlee/storage_clients/_sql/_db_models.py:144-175]() |

Sources: `src/crawlee/storage_clients/_sql/_db_models.py:1-352()`

---

## 3. Client Mixin and Transaction Management

`SqlClientMixin` provides shared lifecycle operations across all three storage clients (`SqlDatasetClient`, `SqlRequestQueueClient`, `SqlKeyValueStoreClient`) [src/crawlee/storage_clients/_sql/_client_mixin.py:52-56]().

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Mixin as "SqlClientMixin._safely_open"
    participant DB as "AsyncSession"
    participant Table as "DatasetMetadataDb"

    User->>Mixin: open(id, name, alias)
    Mixin->>DB: create_session()
    activate DB
    Mixin->>Table: Query by ID or internal_name
    Table-->>Mixin: Return orm_metadata (or None)
    alt Storage exists
        Mixin->>Mixin: Initialize client instance & process buffers
    else Storage not found
        Mixin->>Table: Insert new metadata record
        Mixin->>Mixin: Initialize new client instance
    end
    DB->>DB: commit() / rollback()
    deactivate DB
    Mixin-->>User: Return Storage Client Instance
```

*Diagram 2: Safe Storage Opening and Transaction Flow*

Sources: `src/crawlee/storage_clients/_sql/_client_mixin.py:83-179()`

### Key Methods in `SqlClientMixin`
- **`_safely_open`**: Validates input parameters (ensuring only one of `id`, `name`, or `alias` is specified) and wraps metadata lookup/creation in an isolated database transaction [src/crawlee/storage_clients/_sql/_client_mixin.py:138-179]().
- **Metadata Buffer Management**: Buffers frequent metadata updates (like `item_count` increments or access timestamps) in dedicated buffer tables (`dataset_metadata_buffer`, etc.) to mitigate write contention [src/crawlee/storage_clients/_sql/_client_mixin.py:64-76]().

Sources: `src/crawlee/storage_clients/_sql/_client_mixin.py:1-529()`

---

## 4. Dataset Client (`SqlDatasetClient`)

`SqlDatasetClient` implements dataset storage using the `datasets` and `dataset_records` tables [src/crawlee/storage_clients/_sql/_dataset_client.py:42-56]().

- **`push_data`**: Accepts a single mapping or a sequence of mappings, serializes them into JSON/JSONB payloads, and performs a bulk insert into `dataset_records` while updating the item count buffer [src/crawlee/storage_clients/_sql/_dataset_client.py:150-160]().
- **`get_data`**: Retrieves paginated items with support for filtering, sorting (`desc`), field projection (`fields`, `omit`), and transformation options [src/crawlee/storage_clients/_sql/_dataset_client.py:163-193]().
- **`purge`**: Deletes all records from `dataset_records` and resets `item_count` to `0` [src/crawlee/storage_clients/_sql/_dataset_client.py:134-146]().

Sources: `src/crawlee/storage_clients/_sql/_dataset_client.py:42-346()`

---

## 5. Request Queue Client (`SqlRequestQueueClient`)

`SqlRequestQueueClient` manages request lifecycles, deduplication, and prioritization [src/crawlee/storage_clients/_sql/_request_queue_client.py:54-75]().

- **Sequence Ordering**: Uses negative sequence numbers for forefront (high-priority) requests and positive sequence numbers for regular requests, maintaining strict queue ordering in a single query space [src/crawlee/storage_clients/_sql/_request_queue_client.py:58-63]().
- **Batch Operations**: Supports efficient batch insertion and fetching through `_MAX_BATCH_FETCH_SIZE` limits [src/crawlee/storage_clients/_sql/_request_queue_client.py:80-85]().
- **Concurrency Tracking**: Automatically tracks multi-client access via `had_multiple_clients` stored in queue metadata [src/crawlee/storage_clients/_sql/_request_queue_client.py:121-123]().

Sources: `src/crawlee/storage_clients/_sql/_request_queue_client.py:54-856()`

---

## 6. Key-Value Store Client (`SqlKeyValueStoreClient`)

`SqlKeyValueStoreClient` stores arbitrary key-value pairs in `key_value_store_records` [src/crawlee/storage_clients/_sql/_key_value_store_client.py:37-58]().

- **Serialization Logic**:
  - `None` values receive a special content type (`application/x-none`) and empty binary payloads [src/crawlee/storage_clients/_sql/_key_value_store_client.py:160-163]().
  - JSON objects are serialized to UTF-8 encoded JSON strings [src/crawlee/storage_clients/_sql/_key_value_store_client.py:167-169]().
  - Strings and binary data are encoded or stored directly into the `LargeBinary` column [src/crawlee/storage_clients/_sql/_key_value_store_client.py:170-172]().
- **Content Type Inference**: Automatically infers MIME types using `infer_mime_type` if no explicit `content_type` is provided [src/crawlee/storage_clients/_sql/_key_value_store_client.py:165]().

Sources: `src/crawlee/storage_clients/_sql/_key_value_store_client.py:37-172()`

---

