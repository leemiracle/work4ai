<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · extra page Native C++ Connectors · fetched 2026-11-19 -->

# Native C++ Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/aerospike_integration.yml](.github/workflows/aerospike_integration.yml)
- [.github/workflows/operator_ci.yml](.github/workflows/operator_ci.yml)
- [docs/design/v1/distributed/l2_adapters/l2_per_user_quota.md](docs/design/v1/distributed/l2_adapters/l2_per_user_quota.md)
- [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py](lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py)
- [tests/v1/distributed/test_native_connector_l2_adapter.py](tests/v1/distributed/test_native_connector_l2_adapter.py)

</details>



This page details LMCache's native C++ storage connectors located under `csrc/storage_backends`, the shared connector base and key infrastructure, and the `NativeConnectorL2Adapter` bridge that connects high-performance C++ storage backends to Python-based multiprocess (MP) L2 storage tiers.

---

## Shared Connector Base and Keys

The C++ storage connector framework is built around a common asynchronous base class and unified key serialization logic to support high-throughput, GIL-free I/O operations across different storage backends (3FS, filesystems, Redis, Mooncake, NIXL, and Aerospike).

### `ConnectorBase` Architecture

Located in `csrc/storage_backends/connector_base.h`, `ConnectorBase` implements the core `IStorageConnector` interface [csrc/storage_backends/connector_base.h:47-71](). It manages worker thread pools, per-operation worker lanes (`per_op_workers`), eventfd-based task notifications, and asynchronous batch submission queues for:
- `submit_batch_get()`
- `submit_batch_set()`
- `submit_batch_exists()`
- `submit_batch_delete()`

Derived classes are required to implement connection lifecycle management and single-operation handlers such as `create_connection()`, `do_single_get()`, `do_single_set()`, and `do_single_exists()` [csrc/storage_backends/connector_base.h:33-38]().

### Key Management (`keys.h`)

Storage keys (`ObjectKey`) are serialized into standardized byte representations and filenames using shared header utilities (`csrc/storage_backends/keys.h`). This ensures that Python-side L2 adapters and C++ native connectors interpret chunk hashes, model names, kv ranks, and cache salts identically without parsing discrepancies.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["BatchStoreGetExistsRequest"] --> B["ConnectorBaseQueue"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B --> C["ConnectorBase::submit_batch_set()"]
        C --> D["WorkerThreadPool"]
        D --> E["ConnectorBase::do_single_set()"]
        E --> F["EventfdNotification (event_fd)"]
    end

    A --> C
    F --> G["PythonEventLoopCompletion"]
```

Sources: [csrc/storage_backends/connector_base.h:33-71](), [csrc/storage_backends/keys.h]()

---

## Python-C++ Bridge (`NativeConnectorL2Adapter`)

To bridge high-performance C++ connectors with Python's asynchronous L2 storage framework, `NativeConnectorL2Adapter` wraps pybind11-exposed native connector instances [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-50]().

### Bridge Mechanism

- **EventFD Multiplexing:** Manages separate or shared event file descriptors (`store_efd`, `lookup_efd`, `load_efd`) provided by the native connector [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:35-50]().
- **Demultiplexer Thread (`_demux_thread`):** Runs `_demux_loop()` to poll file descriptors, drain completed task identifiers from the native client via `drain_completions()`, and trigger Python-side futures and callbacks [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:35-50]().
- **Memoryview Management:** Converts Python memory objects (`TensorMemoryObj`, `BytesBufferMemoryObj`) into zero-copy `memoryview` buffers (`_obj_to_memoryview`) passed directly into C++ pointer routines [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-33]().

### Native Connector Space Bridge

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["AsynchronousL2StoreLoadTask"] --> B["NativeConnectorL2Adapter"]
        C["NativeCplusplusConnectorClient (pybind11)"] --> D["EventfdSignal (event_fd)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B --> E["NativeConnectorL2Adapter::_demux_thread"]
        E --> F["NativeConnectorL2Adapter::_demux_loop()"]
        F --> G["native_client->drain_completions()"]
        G --> H["TaskCompletionDispatch"]
    end

    A --> E
    D --> F
```

Sources: [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-50](), [tests/v1/distributed/test_native_connector_l2_adapter.py:52-127]()

---

## Specific Native C++ Connectors

LMCache includes several production-grade native C++ connectors under `csrc/storage_backends/`:

### 1. 3FS Connector (`hf3fs`)

The 3FS (Fire-Flyer File System) native connector (`Hf3fsConnector`) utilizes the 3FS Usrbio API for high-performance distributed KV cache storage [csrc/storage_backends/hf3fs/connector.h:90-116]().
- **Dual I/O Rings (`hf3fs_ior`) & Buffers (`hf3fs_iov`):** Because 3FS I/O rings cannot handle simultaneous reads and writes on the same ring, each worker thread (`WorkerHf3fsConn`) maintains separate read and write `ior` and `iov` structures [csrc/storage_backends/hf3fs/connector.h:36-87]().
- **In-Memory Key Buffer:** Uses a sharded flat hash set (`concurrent_hash::sharded_flat_hash_set`) to cache key existence and avoid redundant remote metadata lookups [csrc/storage_backends/hf3fs/connector.h:174-177]().
- **Directory Sharding (`shard_dirs`):** Spreads files across two-level chunk-hash prefix subdirectories (`<base>/ab/cd/<file>`) to prevent exclusive directory locking bottlenecks on the 3FS meta service [csrc/storage_backends/hf3fs/connector.cpp:179-182]().

Sources: [csrc/storage_backends/hf3fs/connector.cpp:30-115](), [csrc/storage_backends/hf3fs/connector.h:36-116]()

### 2. File System Connector (`fs`)

The native file system connector (`FSConnector`) coordinates direct POSIX/buffered file I/O operations, validating alignment constraints for `O_DIRECT` bypass and managing temporary staging files during atomic renames [csrc/storage_backends/fs/connector.cpp:84-126]().

Sources: [csrc/storage_backends/fs/connector.cpp:84-126]()

### 3. Redis / RESP Connector (`redis`)

The RESP connector (`LMCacheRedisClient`) provides high-performance integration with Redis and Valkey instances. It configures multi-worker connection pooling and robust host/port fallbacks from environment variables [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-50]().

Sources: [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-50]()

### 4. Mooncake, NIXL, and Aerospike Connectors

Other high-performance storage and transfer backends—including **Mooncake**, **NIXL**, and **Aerospike**—implement the same underlying `ConnectorBase` API and bind via pybind11 modules. For instance, the Aerospike native integration utilizes the C client SDK (`libaerospike`) for high-throughput records storage in distributed cache pipelines [.github/workflows/aerospike_integration.yml:33-91](). They integrate into LMCache's multiprocess architecture through adapter bridges analogous to `NativeConnectorL2Adapter` [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:114-165]().

Sources: [.github/workflows/aerospike_integration.yml:33-91](), [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:114-165]()

---

## Summary

LMCache's native C++ connectors provide:
- GIL-free asynchronous batch execution via `ConnectorBase` [csrc/storage_backends/connector_base.h:47-71]().
- Thread-safe Python integration via `NativeConnectorL2Adapter` and eventfd demultiplexing [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-50]().
- Specialized hardware and distributed file system optimizations (3FS Usrbio rings, `O_DIRECT` filesystem alignment, Aerospike client bindings, and sharded key buffers) [csrc/storage_backends/hf3fs/connector.h:36-116](), [.github/workflows/aerospike_integration.yml:33-91]().

Sources: [csrc/storage_backends/connector_base.h:47-71](), [csrc/storage_backends/hf3fs/connector.h:36-116](), [lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py:29-50](), [.github/workflows/aerospike_integration.yml:33-91]()

---

