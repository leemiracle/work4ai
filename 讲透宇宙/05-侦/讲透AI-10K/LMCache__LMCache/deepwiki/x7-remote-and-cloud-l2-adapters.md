<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · extra page Remote and Cloud L2 Adapters · fetched 2026-11-19 -->

# Remote and Cloud L2 Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/distributed/l2_adapters/valkey.md](docs/design/v1/distributed/l2_adapters/valkey.md)
- [docs/design/v1/distributed/l2_adapters/valkey_rdma.md](docs/design/v1/distributed/l2_adapters/valkey_rdma.md)
- [docs/source/mp/l2_storage/valkey.rst](docs/source/mp/l2_storage/valkey.rst)
- [lmcache/v1/distributed/l2_adapters/valkey/blob_tcp_worker_pool.py](lmcache/v1/distributed/l2_adapters/valkey/blob_tcp_worker_pool.py)
- [lmcache/v1/distributed/l2_adapters/valkey/rdma_worker_pool.py](lmcache/v1/distributed/l2_adapters/valkey/rdma_worker_pool.py)
- [lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py](lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py)
- [tests/v1/distributed/test_bigtable_l2_adapter.py](tests/v1/distributed/test_bigtable_l2_adapter.py)
- [tests/v1/distributed/test_hfbucket_l2_adapter.py](tests/v1/distributed/test_hfbucket_l2_adapter.py)
- [tests/v1/distributed/test_s3_l2_adapter.py](tests/v1/distributed/test_s3_l2_adapter.py)
- [tests/v1/distributed/test_valkey_l2_adapter_blob_tcp.py](tests/v1/distributed/test_valkey_l2_adapter_blob_tcp.py)
- [tests/v1/distributed/test_valkey_l2_adapter_blob_tcp_integration.py](tests/v1/distributed/test_valkey_l2_adapter_blob_tcp_integration.py)
- [tests/v1/distributed/test_valkey_l2_adapter_rdma.py](tests/v1/distributed/test_valkey_l2_adapter_rdma.py)
- [tests/v1/distributed/test_valkey_l2_adapter_rdma_integration.py](tests/v1/distributed/test_valkey_l2_adapter_rdma_integration.py)
- [tests/v1/distributed/utils.py](tests/v1/distributed/utils.py)

</details>



## Purpose and Scope

This page details the implementation, data flow, and configuration of remote and cloud-based L2 storage adapters in LMCache. These adapters bridge the distributed L2 adapter interface (`L2AdapterInterface`) with external persistence engines and cloud object stores—including Valkey/RESP (supporting TCP, blob-TCP, and RDMA worker pools), NIXL store agents, S3, Bigtable, Aerospike, Mooncake, HFBucket, and SageMaker HyperPod.

Sources: [lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py:1-25](), [lmcache/v1/distributed/l2_adapters/valkey/blob_tcp_worker_pool.py:1-25]()

---

## 1. Architecture Overview of Remote and Cloud L2 Adapters

Remote and cloud L2 adapters operate under the tiered storage orchestrator (`DistributedStorageManager`) in LMCache. They accept asynchronous or batched store/load requests from the memory management tier and translate `ObjectKey` representations into network-compatible storage keys using shared codecs.

```mermaid
graph TD
    subgraph "Code Entity Space"
        L2Adapter["L2AdapterInterface\n(lmcache/v1/distributed/l2_adapters/base.py)"]
        NativeBridge["NativeConnectorL2Adapter\n(lmcache/v1/distributed/l2_adapters/native_connector_l2_adapter.py)"]
        RespConfig["RESPL2AdapterConfig\n(lmcache/v1/distributed/l2_adapters/resp_l2_adapter.py)"]
        ValkeyAdapter["ValkeyL2Adapter\n(lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py)"]
        ValkeyPool["ValkeyWorkerPool / ValkeyRdmaWorkerPool / ValkeyBlobTcpWorkerPool\n(lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py)"]
        NixlAgent["DynamicNixlStorageAgent\n(lmcache/v1/distributed/l2_adapters/nixl_store_agents/dynamic_nixl_store_agent.py)"]
    end

    L2Adapter --> NativeBridge
    L2Adapter --> ValkeyAdapter
    RespConfig --> NativeBridge
    ValkeyAdapter --> ValkeyPool
    L2Adapter --> NixlAgent
```
Sources: [lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py:1-25](), [lmcache/v1/distributed/l2_adapters/valkey/blob_tcp_worker_pool.py:1-25]()

---

## 2. Valkey and RESP Adapters

The Valkey and RESP L2 adapters provide high-throughput communication with Redis, Valkey, and Valkey-Cluster instances.

### RESP Adapter
The RESP adapter uses a native C++ Redis/RESP connector wrapped by `NativeConnectorL2Adapter`. Configuration is managed via `RESPL2AdapterConfig`, which supports fallback to environment variables (`LMCACHE_RESP_HOST`, `LMCACHE_RESP_PORT`, `LMCACHE_RESP_USERNAME`, `LMCACHE_RESP_PASSWORD`).

### Valkey Adapter and Worker Pools
The `valkey` adapter is built on the official `valkey-glide` sync client (`valkey-glide-sync`) [docs/source/mp/l2_storage/valkey.rst:1-12](). It supports standalone (`GlideClient`) and cluster (`GlideClusterClient`) topologies [docs/source/mp/l2_storage/valkey.rst:4-8](), with three transport modes selected via `transport`: `"tcp"`, `"rdma"`, and `"blob-tcp"` [lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py:86-90]().

- **`ValkeyWorkerPool`**: Manages a thread pool of `num_workers` threads, each utilizing a `threading.local()` cache for its glide client [lmcache/v1/distributed/l2_adapters/valkey/worker_pool.py:135-144](). Sync glide clients are used to avoid intermediate buffer allocations present in async bindings, supporting copy-reduced `SET` and buffer `GET` [docs/design/v1/distributed/l2_adapters/valkey.md:17-30]().
- **`ValkeyRdmaWorkerPool`**: Extends `ValkeyWorkerPool` to execute zero-copy `BLOB.RDMA_GET` and `BLOB.RDMA_SET` operations against servers running the `valkey-large-object` module [docs/design/v1/distributed/l2_adapters/valkey_rdma.md:1-10](). The entire L1 memory arena is registered with libfabric once per worker thread [docs/design/v1/distributed/l2_adapters/valkey_rdma.md:100-116]().
- **`ValkeyBlobTcpWorkerPool`**: Sends the `valkey-large-object` module's custom commands (`BLOB.TCP_SET` and `BLOB.TCP_GET`) over ordinary RESP streams using glide's `custom_command` API, requiring no fabric or RDMA hardware [lmcache/v1/distributed/l2_adapters/valkey/blob_tcp_worker_pool.py:1-25]().

```mermaid
graph TD
    subgraph "Valkey Storage Flow and Transports"
        Task["Submit Batch Task\n(ValkeyL2Adapter)"] --> PoolSelect["Select Worker Pool\n(tcp / rdma / blob-tcp)"]
        PoolSelect --> StdPool["ValkeyWorkerPool\n(GlideClient / GlideClusterClient)"]
        PoolSelect --> RdmaPool["ValkeyRdmaWorkerPool\n(BLOB.RDMA_SET / BLOB.RDMA_GET)"]
        PoolSelect --> BlobPool["ValkeyBlobTcpWorkerPool\n(BLOB.TCP_SET / BLOB.TCP_GET)"]
        StdPool --> Server["Redis / Valkey Server"]
        RdmaPool --> Module["valkey-large-object Module\n(RDMA Windows)"]
        BlobPool --> ModuleTcp["valkey-large-object Module\n(RESP Stream)"]
    end
```
Sources: [lmcache/v1/distributed/l2_adapters/valkey_l2_adapter.py:1-24](), [lmcache/v1/distributed/l2_adapters/valkey/blob_tcp_worker_pool.py:1-25](), [docs/design/v1/distributed/l2_adapters/valkey_rdma.md:1-80](), [docs/source/mp/l2_storage/valkey.rst:1-110]()

---

## 3. NIXL Store Adapters and Dynamic Agents

The NIXL storage integration provides backend-neutral data transfer capabilities leveraging the `nixl` framework.

### `DynamicNixlStorageAgent`
`DynamicNixlStorageAgent` manages NIXL agent lifecycle, L1 memory registration, and non-blocking transfer posting.

- **Memory Registration**: Registers L1 buffers (`DRAM` or `VRAM`) with the NIXL backend during initialization.
- **Object Key Mappings**: Derives deterministic object filenames and sharded relative paths using `_object_key_to_filename` and `_object_key_to_relpath`.
- **Non-blocking Polling**: Implements hybrid spin/sleep loops inside `_post_non_blocking` to optimize completion latency for `io_uring`-backed or direct storage agents.

Sources: [lmcache/v1/distributed/l2_adapters/nixl_store_agents/dynamic_nixl_store_agent.py:1-212]()

---

## 4. Cloud and Distributed Adapters: S3, HFBucket, Bigtable, Aerospike, SageMaker HyperPod, and Mooncake

LMCache supports various cloud object stores and distributed key-value engines via standardized L2 adapter abstractions:

- **S3 & HFBucket Adapters**: Utilize object store APIs (such as `awscrt.s3` or custom HF bucket clients) to persist chunk data into buckets [tests/v1/distributed/test_s3_l2_adapter.py:1-40](), [tests/v1/distributed/test_hfbucket_l2_adapter.py:1-55](). They use deterministic serialization rules to map `ObjectKey` structures into path keys [tests/v1/distributed/test_hfbucket_l2_adapter.py:213-227]().
- **Bigtable Adapter**: Employs Google Bigtable asynchronous clients (`BigtableDataClientAsync`) and row mutations (`mutate_row`, `bulk_mutate_rows`) to store cache chunks across distributed key ranges [tests/v1/distributed/test_bigtable_l2_adapter.py:49-120]().
- **Aerospike Adapter**: Connects to Aerospike distributed KV clusters using batch commands for high-performance retrieval.
- **SageMaker HyperPod & Mooncake Adapters**: Interface with specialized orchestrators and distributed stores using shared memory leases or remote direct memory access channels.

Sources: [tests/v1/distributed/test_bigtable_l2_adapter.py:49-120](), [tests/v1/distributed/test_hfbucket_l2_adapter.py:213-227](), [tests/v1/distributed/test_s3_l2_adapter.py:1-40]()

---

