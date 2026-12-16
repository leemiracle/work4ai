<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · extra page Redis Storage Client · fetched 2026-11-17 -->

# Redis Storage Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/sessions/_cookies.py](src/crawlee/sessions/_cookies.py)
- [src/crawlee/storage_clients/_base/_key_value_store_client.py](src/crawlee/storage_clients/_base/_key_value_store_client.py)
- [src/crawlee/storage_clients/_memory/_key_value_store_client.py](src/crawlee/storage_clients/_memory/_key_value_store_client.py)
- [src/crawlee/storage_clients/_redis/_dataset_client.py](src/crawlee/storage_clients/_redis/_dataset_client.py)
- [src/crawlee/storage_clients/_redis/_key_value_store_client.py](src/crawlee/storage_clients/_redis/_key_value_store_client.py)
- [src/crawlee/storage_clients/_redis/_request_queue_client.py](src/crawlee/storage_clients/_redis/_request_queue_client.py)
- [src/crawlee/storage_clients/_redis/_storage_client.py](src/crawlee/storage_clients/_redis/_storage_client.py)
- [src/crawlee/storage_clients/_redis/_utils.py](src/crawlee/storage_clients/_redis/_utils.py)
- [src/crawlee/storage_clients/_utils.py](src/crawlee/storage_clients/_utils.py)
- [tests/unit/_utils/test_timedelta_ms.py](tests/unit/_utils/test_timedelta_ms.py)
- [tests/unit/sessions/test_cookies.py](tests/unit/sessions/test_cookies.py)
- [tests/unit/storage_clients/_redis/test_redis_dataset_client.py](tests/unit/storage_clients/_redis/test_redis_dataset_client.py)
- [tests/unit/storage_clients/_redis/test_redis_kvs_client.py](tests/unit/storage_clients/_redis/test_redis_kvs_client.py)
- [tests/unit/storage_clients/_redis/test_redis_rq_client.py](tests/unit/storage_clients/_redis/test_redis_rq_client.py)
- [tests/unit/storage_clients/_sql/test_sql_kvs_client.py](tests/unit/storage_clients/_sql/test_sql_kvs_client.py)
- [tests/unit/storages/conftest.py](tests/unit/storages/conftest.py)

</details>



This page details the implementation of the Redis storage client within the Crawlee Python framework. The Redis storage client provides distributed, high-performance persistence using Redis data structures for `RequestQueue`, `Dataset`, and `KeyValueStore` components.

---

## 1. Overview and Architecture

The Redis storage backend is anchored by `RedisStorageClient` [src/crawlee/storage_clients/_redis/_storage_client.py](), which acts as the factory and manager for domain-specific clients. It interfaces with an asynchronous Redis connection via `redis-py` (`redis.asyncio.Redis`) [src/crawlee/storage_clients/_redis/_request_queue_client.py](). 

The Redis storage subsystem breaks down into three core client classes, all sharing a common mixin for metadata handling and pipeline transactions:

```mermaid
classDiagram
    class StorageClient {
        <<abstract>>
    }
    class RedisStorageClient {
        +Redis redis
        +create_rq_client()
        +create_dataset_client()
        +create_kvs_client()
    }
    class RedisClientMixin {
        +_get_metadata()
        +_update_metadata()
        +_drop()
        +_purge()
    }
    class RedisRequestQueueClient {
        +add_batch_of_requests()
        +fetch_next_requests()
        +drop()
    }
    class RedisDatasetClient {
        +push_data()
        +get_data()
        +drop()
    }
    class RedisKeyValueStoreClient {
        +set_value()
        +get_value()
        +drop()
    }

    StorageClient <|-- RedisStorageClient : "implements"
    RedisClientMixin <|-- RedisRequestQueueClient : "mixes in"
    RedisClientMixin <|-- RedisDatasetClient : "mixes in"
    RedisClientMixin <|-- RedisKeyValueStoreClient : "mixes in"
    RedisStorageClient --> RedisRequestQueueClient : "creates"
    RedisStorageClient --> RedisDatasetClient : "creates"
    RedisStorageClient --> RedisKeyValueStoreClient : "creates"
```
*Sources: [src/crawlee/storage_clients/_redis/_storage_client.py](), [src/crawlee/storage_clients/_redis/_client_mixin.py](), [src/crawlee/storage_clients/_redis/_request_queue_client.py](), [src/crawlee/storage_clients/_redis/_dataset_client.py](), [src/crawlee/storage_clients/_redis/_key_value_store_client.py]()*

---

## 2. Key Schemas and Conventions

Redis storage entities use standardized naming conventions to map between storage names, IDs, and domain-specific data structures.

### Global Index Maps
- `request_queues:id_to_name` / `request_queues:name_to_id` [tests/unit/storage_clients/_redis/test_redis_rq_client.py:48-53]()
- `datasets:id_to_name` / `datasets:name_to_id`
- `key_value_stores:id_to_name` / `key_value_stores:name_to_id` [tests/unit/storage_clients/_redis/test_redis_kvs_client.py:37-42]()

### Domain Key Patterns
- **Request Queue**:
  - `request_queues:{name}:queue` (Redis list for FIFO order) [src/crawlee/storage_clients/_redis/_request_queue_client.py:56]()
  - `request_queues:{name}:data` (Redis hash storing serialized `Request` JSON objects keyed by `unique_key`) [src/crawlee/storage_clients/_redis/_request_queue_client.py:57]()
  - `request_queues:{name}:in_progress` (Hash tracking active processing leases) [src/crawlee/storage_clients/_redis/_request_queue_client.py:58]()
  - Deduplication structures: `added_bloom_filter`, `handled_bloom_filter`, `pending_set`, `handled_set` [src/crawlee/storage_clients/_redis/_request_queue_client.py:59-63]()
  - `request_queues:{name}:metadata` (Redis JSON object) [src/crawlee/storage_clients/_redis/_request_queue_client.py:64]()

- **Dataset**:
  - `datasets:{name}:items` (Redis JSON array containing all items) [src/crawlee/storage_clients/_redis/_dataset_client.py:43]()
  - `datasets:{name}:metadata` (Redis JSON object) [src/crawlee/storage_clients/_redis/_dataset_client.py:44]()

- **Key-Value Store**:
  - `key_value_stores:{name}:items` (Redis hash storing raw byte values) [src/crawlee/storage_clients/_redis/_key_value_store_client.py:34]()
  - `key_value_stores:{name}:metadata_items` (Redis hash storing JSON metadata per record) [src/crawlee/storage_clients/_redis/_key_value_store_client.py:35]()
  - `key_value_stores:{name}:metadata` (Redis JSON object) [src/crawlee/storage_clients/_redis/_key_value_store_client.py:36]()

*Sources: [src/crawlee/storage_clients/_redis/_request_queue_client.py:55-64](), [src/crawlee/storage_clients/_redis/_dataset_client.py:42-45](), [src/crawlee/storage_clients/_redis/_key_value_store_client.py:33-36]()*

---

## 3. Client Mixin and Utilities

The `RedisClientMixin` provides shared functionality for managing storage metadata, opening resources, and executing cleanup tasks (`drop` and `purge`).

### Utility Functions
- `await_redis_response(response)`: Handles ambiguous typing where responses can be either direct values or awaitable coroutines from `redis-py` [src/crawlee/storage_clients/_redis/_utils.py:14-18]().
- `expect_bytes(value)`: Validates that the Redis client is configured *without* `decode_responses=True`, ensuring raw bytes are preserved for binary KVS records [src/crawlee/storage_clients/_redis/_utils.py:21-36]().
- `read_lua_script(script_name)`: Loads Lua scripts from the `lua_scripts` directory for atomic operations [src/crawlee/storage_clients/_redis/_utils.py:39-43]().

*Sources: [src/crawlee/storage_clients/_redis/_client_mixin.py](), [src/crawlee/storage_clients/_redis/_utils.py]() *

---

## 4. Storage Backend Clients

### 4.1. Request Queue Client (`RedisRequestQueueClient`)
The request queue client handles FIFO request scheduling, deduplication, and concurrent lease management.
- **Deduplication Strategies**: Supports `'default'` (using Redis Sets) and `'bloom'` (using Redis Bloom filters for memory efficiency) [src/crawlee/storage_clients/_redis/_request_queue_client.py:94]().
- **Atomic Scripts**: Utilizes Lua scripts for batch insertions (`_add_requests_script`), fetching (`_fetch_script`), and stale lease reclamation (`_reclaim_stale_script`) [src/crawlee/storage_clients/_redis/_request_queue_client.py:116-118]().

*Sources: [src/crawlee/storage_clients/_redis/_request_queue_client.py]()*

### 4.2. Dataset Client (`RedisDatasetClient`)
The dataset client persists scraped items in Redis JSON arrays.
- **Batch Insertion**: Appends items to the JSON array via `json().arrappend()` in an atomic pipeline with metadata updates [src/crawlee/storage_clients/_redis/_dataset_client.py:136-145]().
- **Pagination & Retrieval**: Supports slicing and filtering over stored array elements [src/crawlee/storage_clients/_redis/_dataset_client.py:149-189]().

*Sources: [src/crawlee/storage_clients/_redis/_dataset_client.py]()*

### 4.3. Key-Value Store Client (`RedisKeyValueStoreClient`)
The KVS client stores arbitrary scalar, JSON, or binary data inside Redis hashes.
- **Serialization**: Encodes JSON objects to UTF-8 strings, strings to text, and leaves binary payloads (`bytes`, `bytearray`) untouched [src/crawlee/storage_clients/_redis/_key_value_store_client.py:138-156]().
- **Strict Byte Checking**: Enforces raw byte handling to prevent corrupting binary assets [src/crawlee/storage_clients/_redis/_key_value_store_client.py:45-46]().

*Sources: [src/crawlee/storage_clients/_redis/_key_value_store_client.py]()*

---

## 5. Testing Infrastructure

Redis client implementations are thoroughly tested using `fakeredis` (`FakeAsyncRedis`) [tests/unit/storage_clients/_redis/test_redis_rq_client.py:21]().

### Lua Script Dependency (`lupa`)
Because the `RedisRequestQueueClient` executes Lua scripts for atomic queue operations, test suites check for the presence of the `lupa` package. Tests are automatically skipped if `lupa` is unavailable:
```python
pytestmark = pytest.mark.skipif(find_spec('lupa') is None, reason='`lupa` is not installed')
```
*Sources: [tests/unit/storage_clients/_redis/test_redis_rq_client.py:26-27](), [tests/unit/storages/conftest.py:23-31]()*

### Test Coverage
- `tests/unit/storage_clients/_redis/test_redis_rq_client.py`: Validates base key creation, request record persistence, deduplication strategies (`default` and `bloom`), and `drop` operations [tests/unit/storage_clients/_redis/test_redis_rq_client.py:44-165]().
- `tests/unit/storage_clients/_redis/test_redis_kvs_client.py`: Verifies value creation, JSON serialization, binary data persistence, deletion, and cleanup [tests/unit/storage_clients/_redis/test_redis_kvs_client.py:34-162]().
- `tests/unit/storage_clients/_redis/test_redis_dataset_client.py`: Tests item pushing, retrieval limits, metadata updates, and purging.

*Sources: [tests/unit/storage_clients/_redis/test_redis_rq_client.py](), [tests/unit/storage_clients/_redis/test_redis_kvs_client.py](), [tests/unit/storages/conftest.py]() *

---

