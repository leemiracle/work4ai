<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/datacoord/handler.go](internal/datacoord/handler.go)
- [internal/datacoord/handler_test.go](internal/datacoord/handler_test.go)
- [internal/datacoord/meta.go](internal/datacoord/meta.go)
- [internal/datacoord/meta_test.go](internal/datacoord/meta_test.go)
- [internal/datacoord/server.go](internal/datacoord/server.go)
- [internal/datacoord/server_test.go](internal/datacoord/server_test.go)
- [internal/datacoord/services.go](internal/datacoord/services.go)
- [internal/datacoord/services_test.go](internal/datacoord/services_test.go)
- [internal/metastore/kv/datacoord/kv_catalog.go](internal/metastore/kv/datacoord/kv_catalog.go)
- [internal/metastore/kv/datacoord/kv_catalog_test.go](internal/metastore/kv/datacoord/kv_catalog_test.go)
- [internal/metastore/kv/datacoord/util.go](internal/metastore/kv/datacoord/util.go)
- [internal/proxy/impl.go](internal/proxy/impl.go)
- [internal/proxy/impl_test.go](internal/proxy/impl_test.go)
- [internal/proxy/meta_cache.go](internal/proxy/meta_cache.go)
- [internal/proxy/meta_cache_test.go](internal/proxy/meta_cache_test.go)
- [internal/proxy/mock_cache.go](internal/proxy/mock_cache.go)
- [internal/proxy/proxy_test.go](internal/proxy/proxy_test.go)
- [internal/proxy/search_pipeline.go](internal/proxy/search_pipeline.go)
- [internal/proxy/search_pipeline_test.go](internal/proxy/search_pipeline_test.go)
- [internal/proxy/search_util.go](internal/proxy/search_util.go)
- [internal/proxy/task.go](internal/proxy/task.go)
- [internal/proxy/task_delete.go](internal/proxy/task_delete.go)
- [internal/proxy/task_delete_test.go](internal/proxy/task_delete_test.go)
- [internal/proxy/task_index.go](internal/proxy/task_index.go)
- [internal/proxy/task_index_test.go](internal/proxy/task_index_test.go)
- [internal/proxy/task_insert.go](internal/proxy/task_insert.go)
- [internal/proxy/task_insert_test.go](internal/proxy/task_insert_test.go)
- [internal/proxy/task_query.go](internal/proxy/task_query.go)
- [internal/proxy/task_query_namespace_test.go](internal/proxy/task_query_namespace_test.go)
- [internal/proxy/task_query_test.go](internal/proxy/task_query_test.go)
- [internal/proxy/task_search.go](internal/proxy/task_search.go)
- [internal/proxy/task_search_namespace_test.go](internal/proxy/task_search_namespace_test.go)
- [internal/proxy/task_search_test.go](internal/proxy/task_search_test.go)
- [internal/proxy/task_statistic.go](internal/proxy/task_statistic.go)
- [internal/proxy/task_statistic_test.go](internal/proxy/task_statistic_test.go)
- [internal/proxy/task_test.go](internal/proxy/task_test.go)
- [internal/proxy/task_upsert.go](internal/proxy/task_upsert.go)
- [internal/proxy/task_upsert_test.go](internal/proxy/task_upsert_test.go)
- [internal/proxy/util.go](internal/proxy/util.go)
- [internal/proxy/util_test.go](internal/proxy/util_test.go)
- [internal/querynodev2/delegator/delegator.go](internal/querynodev2/delegator/delegator.go)
- [internal/querynodev2/delegator/delegator_data.go](internal/querynodev2/delegator/delegator_data.go)
- [internal/querynodev2/delegator/delegator_data_test.go](internal/querynodev2/delegator/delegator_data_test.go)
- [internal/querynodev2/delegator/delegator_test.go](internal/querynodev2/delegator/delegator_test.go)
- [internal/querynodev2/delegator/distribution.go](internal/querynodev2/delegator/distribution.go)
- [internal/querynodev2/delegator/distribution_test.go](internal/querynodev2/delegator/distribution_test.go)
- [internal/querynodev2/delegator/mock_delegator.go](internal/querynodev2/delegator/mock_delegator.go)
- [internal/querynodev2/handlers.go](internal/querynodev2/handlers.go)
- [internal/querynodev2/segments/reducer.go](internal/querynodev2/segments/reducer.go)
- [internal/querynodev2/segments/result.go](internal/querynodev2/segments/result.go)
- [internal/querynodev2/segments/result_test.go](internal/querynodev2/segments/result_test.go)
- [internal/querynodev2/services.go](internal/querynodev2/services.go)
- [internal/querynodev2/services_test.go](internal/querynodev2/services_test.go)
- [pkg/util/paramtable/autoindex_param.go](pkg/util/paramtable/autoindex_param.go)
- [pkg/util/typeutil/schema.go](pkg/util/typeutil/schema.go)
- [pkg/util/typeutil/schema_test.go](pkg/util/typeutil/schema_test.go)

</details>



This page provides an architectural overview of the major services and components that make up the Milvus distributed vector database system. Each subsystem is introduced at a high level with its core responsibilities, followed by links to detailed child pages.

For deep-dive technical documentation, refer to the individual child pages:
- [Proxy Service](#2.1) — API gateway and request routing
- [Root Coordinator](#2.2) — Metadata and DDL management
- [Data Coordinator](#2.3) — Segment and channel coordination
- [Query Coordinator](#2.4) — Load balancing and distribution
- [Query Node](#2.5) — Search and query execution
- [Core Engine (Segcore)](#2.6) — C++ high-performance segment operations
- [Vector Indexing (Knowhere)](#2.7) — Vector index library integration
- [Data Node](#2.8) — Data persistence and flush execution
- [Streaming System](#2.9) — WAL-based log stream and recovery

---

## 2.1. Proxy Service

The Proxy component acts as the API gateway for all client requests, exposing both gRPC and HTTP interfaces. It handles connection management, request validation, schema processing, and distributed request routing across worker nodes.

The Proxy relies on a `MetaCache` system to cache collection and partition metadata, avoiding redundant remote calls to coordinators [internal/proxy/impl.go:92-99](), [internal/proxy/meta_cache.go:33-46](). Tasks are scheduled via a task-based execution model supporting queues for Data Definition (DD), Data Manipulation (DM), and Data Query (DQ) operations [internal/proxy/task.go:91-137]().

```mermaid
graph TB
    subgraph "Proxy Layer"
        Client["Client SDK / HTTP"] --> ProxyServer["Proxy Server<br/>internal/proxy/impl.go"]
        ProxyServer --> TaskScheduler["Task Scheduler<br/>internal/proxy/scheduler"]
        TaskScheduler --> MetaCache["Meta Cache<br/>internal/proxy/meta_cache.go"]
        ProxyServer --> ShardClient["Shard Client Manager<br/>internal/proxy/shardclient"]
    end
    
    ShardClient --> QueryNode["QueryNode / DataNode"]
```
**Diagram: Proxy Component and Task Flow**

Sources: [internal/proxy/impl.go:88-116](), [internal/proxy/meta_cache.go:33-46](), [internal/proxy/task.go:91-137]()

For detailed information, see [Proxy Service](#2.1).

---

## 2.2. Root Coordinator

RootCoord manages database and collection metadata, Data Definition Language (DDL) operations, DML channel allocation, and time tick synchronization across the cluster. It also enforces Role-Based Access Control (RBAC) and authentication [internal/rootcoord/core.go]().

RootCoord maintains a catalog abstraction backed by a key-value store to support point-in-time time-travel queries for collection, partition, and index metadata [internal/datacoord/meta.go:92-119]().

```mermaid
graph LR
    subgraph "Root Coordinator"
        RC["RootCoord Core"] --> MetaTable["Metadata Catalog<br/>KV-backed"]
        RC --> TSO["TSO Allocation Service"]
        RC --> DDL["DDL Task Scheduler"]
        RC --> RBAC["RBAC & Privilege System"]
    end
```
**Diagram: RootCoord Architecture**

Sources: [internal/datacoord/meta.go:92-119]()

For detailed information, see [Root Coordinator](#2.2).

---

## 2.3. Data Coordinator

DataCoord manages data segments, DML channels, compaction tasks, indexing jobs, and collection snapshots. It tracks segment states (growing, sealed, flushed, dropped) and coordinates with DataNodes for persistence [internal/datacoord/server.go:95-170](), [internal/datacoord/meta.go:92-119]().

DataCoord also implements compaction triggers and planning policies (such as single, clustering, force-merge, and L0 compaction) to optimize storage layout and cleanup deleted data [internal/datacoord/meta.go:66-88]().

```mermaid
graph TB
    subgraph "Data Coordinator"
        DC["DataCoord Server<br/>internal/datacoord/server.go"] --> Meta["Meta & Catalog<br/>internal/datacoord/meta.go"]
        DC --> Compaction["Compaction Trigger & Planner"]
        DC --> SegmentManager["Segment Manager"]
        DC --> ChannelCPs["Channel Checkpoints"]
    end
    
    Meta --> KV["Metadata KV Store"]
```
**Diagram: DataCoord Subsystems**

Sources: [internal/datacoord/server.go:95-170](), [internal/datacoord/meta.go:92-119]()

For detailed information, see [Data Coordinator](#2.3).

---

## 2.4. Query Coordinator

QueryCoord manages load balancing, segment distribution, replica sets, and resource groups across QueryNodes. It monitors cluster capacity and assigns shards or segments to specific worker instances using score-based and rowcount-based balancing algorithms.

QueryCoord tracks cluster topology and target manager states to ensure high availability and efficient query execution paths.

```mermaid
graph TB
    subgraph "Query Coordinator"
    QC["QueryCoord Server<br/>internal/querycoordv2/server.go"] --> ReplicaMgr["Replica Manager"]
    QC --> ResourceGroup["Resource Groups"]
    QC --> TargetMgr["Target Manager"]
    QC --> DistHandler["Distribution Handler"]
    end
```
**Diagram: QueryCoord Responsibilities**

Sources: [internal/querynodev2/services.go:78-98]()

For detailed information, see [Query Coordinator](#2.4).

---

## 2.5. Query Node

QueryNode executes vector searches and scalar queries against loaded segments. It maintains a local segment manager, handles real-time data mutations through the `ShardDelegator` pattern, and processes delete buffers and bloom filters [internal/querynodev2/services.go:78-180](), [internal/querynodev2/delegator/delegator.go:79-123]().

QueryNodes coordinate with the C++ core engine (`segcore`) to perform low-level vector similarity computations and expression evaluations.

```mermaid
graph TB
    subgraph "Query Node"
        QN["QueryNode Server<br/>internal/querynodev2/services.go"] --> Delegator["ShardDelegator<br/>internal/querynodev2/delegator"]
        Delegator --> SegmentMgr["Segment Manager"]
        Delegator --> DeleteBuffer["Delete Buffer"]
        SegmentMgr --> Segcore["Segcore C++ Engine"]
    end
```
**Diagram: QueryNode Execution Stack**

Sources: [internal/querynodev2/services.go:78-180](), [internal/querynodev2/delegator/delegator.go:79-123]()

For detailed information, see [Query Node](#2.5).

---

## 2.6. Core Engine (Segcore)

Segcore is the high-performance C++ execution engine responsible for segment-level memory management, index querying, and expression filtering. It defines internal segment types (Growing, Sealed, L0) and manages chunked column architectures and memory-mapped I/O [internal/querynodev2/delegator/delegator_data.go:130-158]().

Communication between Go components and Segcore is bridged via CGO bindings and C APIs, supporting asynchronous task execution and vector filtering operations [internal/proxy/impl.go:57-57]().

```mermaid
graph TB
    subgraph "C++ Core Engine (Segcore)"
        CAPI["C API Layer<br/>segment_c.h"] --> SegmentTypes["Segment Types<br/>Growing / Sealed / L0"]
        SegmentTypes --> ChunkedCol["Chunked Column Storage"]
        SegmentTypes --> FilterEngine["Expression Filter & Evaluator"]
        ChunkedCol --> Knowhere["Knowhere Index Library"]
    end
```
**Diagram: Segcore Architecture and Code Boundaries**

Sources: [internal/proxy/impl.go:57-57](), [internal/querynodev2/delegator/delegator_data.go:130-158]()

For detailed information, see [Core Engine (Segcore)](#2.6).

---

## 2.7. Vector Indexing (Knowhere)

Knowhere is the pluggable vector index library integrated by Milvus to handle high-dimensional vector indexing and similarity search. It wraps state-of-the-art algorithms such as HNSW, IVF, and DiskANN, providing SIMD-optimized build and query pipelines.

Knowhere interacts directly with Segcore to execute nearest-neighbor searches over sealed vector segments.

```mermaid
graph LR
    subgraph "Knowhere Integration"
        Segcore["Segcore Engine"] --> KnowhereAPI["Knowhere C API"]
        KnowhereAPI --> IndexTypes["Index Algorithms<br/>HNSW / IVF / DiskANN"]
        IndexTypes --> Hardware["SIMD / Hardware Acceleration"]
    end
```
**Diagram: Knowhere Library Integration**

Sources: [internal/proxy/impl.go:54-54]()

For detailed information, see [Vector Indexing (Knowhere)](#2.7).

---

## 2.8. Data Node

DataNode handles data persistence, write buffer management, and compaction execution. It consumes streaming DML messages from the WAL, buffers inserts and deletes, and writes flushed binlogs to object storage [internal/datacoord/services.go:78-115]().

DataNodes also participate in background tasks like index building on flushed segments and compaction execution.

```mermaid
graph TB
    subgraph "Data Node"
        DN["DataNode Server<br/>internal/datanode/server.go"] --> FlushPipeline["Flush Pipeline & Write Buffer"]
        DN --> CompactionExec["Compaction Execution Worker"]
        FlushPipeline --> ObjectStorage["Object Storage (MinIO/S3)"]
    end
```
**Diagram: DataNode Persistence Workflow**

Sources: [internal/datacoord/services.go:78-115]()

For detailed information, see [Data Node](#2.8).

---

## 2.9. Streaming System

The streaming system is a WAL-based event streaming framework managed by `StreamingCoord` and `StreamingNode`. It provides decoupled, reliable log stream distribution, cross-PChannel atomic broadcasting for DDL/DCL operations, and cluster health monitoring [internal/distributed/streaming:47-71]().

Client SDKs interact with the streaming subsystem to achieve low-latency insert ingestion and reliable state recovery.

```mermaid
graph TB
    subgraph "Streaming System"
        Client["Client SDK"] --> StreamingClient["Streaming Client"]
        StreamingClient --> StreamingCoord["StreamingCoordinator"]
        StreamingCoord --> StreamingNode["StreamingNode WAL Backend<br/>(Pulsar / Kafka / RocksMQ)"]
    end
```
**Diagram: Streaming System Architecture**

Sources: [internal/proxy/impl.go:47-47](), [internal/distributed/streaming:47-71]()

For detailed information, see [Streaming System](#2.9).

---

