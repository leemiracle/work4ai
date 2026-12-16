<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/milvus.yaml](configs/milvus.yaml)
- [internal/core/src/common/Common.cpp](internal/core/src/common/Common.cpp)
- [internal/core/src/common/Common.h](internal/core/src/common/Common.h)
- [internal/core/src/common/Consts.h](internal/core/src/common/Consts.h)
- [internal/core/src/common/init_c.cpp](internal/core/src/common/init_c.cpp)
- [internal/core/src/common/init_c.h](internal/core/src/common/init_c.h)
- [internal/core/src/common/type_c.h](internal/core/src/common/type_c.h)
- [internal/core/src/segcore/SegcoreConfig.h](internal/core/src/segcore/SegcoreConfig.h)
- [internal/core/src/segcore/segcore_init_c.cpp](internal/core/src/segcore/segcore_init_c.cpp)
- [internal/core/src/segcore/segcore_init_c.h](internal/core/src/segcore/segcore_init_c.h)
- [internal/core/src/storage/Types.h](internal/core/src/storage/Types.h)
- [internal/core/src/storage/TypesTest.cpp](internal/core/src/storage/TypesTest.cpp)
- [internal/core/src/storage/storage_c.cpp](internal/core/src/storage/storage_c.cpp)
- [internal/core/src/storage/storage_c.h](internal/core/src/storage/storage_c.h)
- [internal/datacoord/handler.go](internal/datacoord/handler.go)
- [internal/datacoord/handler_test.go](internal/datacoord/handler_test.go)
- [internal/datacoord/meta.go](internal/datacoord/meta.go)
- [internal/datacoord/meta_test.go](internal/datacoord/meta_test.go)
- [internal/datacoord/server.go](internal/datacoord/server.go)
- [internal/datacoord/server_test.go](internal/datacoord/server_test.go)
- [internal/datacoord/services.go](internal/datacoord/services.go)
- [internal/datacoord/services_test.go](internal/datacoord/services_test.go)
- [internal/datanode/index/init_segcore.go](internal/datanode/index/init_segcore.go)
- [internal/metastore/kv/datacoord/kv_catalog.go](internal/metastore/kv/datacoord/kv_catalog.go)
- [internal/metastore/kv/datacoord/kv_catalog_test.go](internal/metastore/kv/datacoord/kv_catalog_test.go)
- [internal/metastore/kv/datacoord/util.go](internal/metastore/kv/datacoord/util.go)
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
- [internal/querynodev2/server.go](internal/querynodev2/server.go)
- [internal/querynodev2/services.go](internal/querynodev2/services.go)
- [internal/querynodev2/services_test.go](internal/querynodev2/services_test.go)
- [internal/rootcoord/create_collection_task.go](internal/rootcoord/create_collection_task.go)
- [internal/rootcoord/create_collection_task_test.go](internal/rootcoord/create_collection_task_test.go)
- [internal/util/initcore/init_core.go](internal/util/initcore/init_core.go)
- [internal/util/initcore/init_core_test.go](internal/util/initcore/init_core_test.go)
- [internal/util/initcore/query_node.go](internal/util/initcore/query_node.go)
- [internal/util/initcore/util.go](internal/util/initcore/util.go)
- [pkg/common/common.go](pkg/common/common.go)
- [pkg/common/common_test.go](pkg/common/common_test.go)
- [pkg/streaming/walimpls/impls/wp/builder.go](pkg/streaming/walimpls/impls/wp/builder.go)
- [pkg/streaming/walimpls/impls/wp/builder_test.go](pkg/streaming/walimpls/impls/wp/builder_test.go)
- [pkg/streaming/walimpls/impls/wp/message_id.go](pkg/streaming/walimpls/impls/wp/message_id.go)
- [pkg/streaming/walimpls/impls/wp/opener.go](pkg/streaming/walimpls/impls/wp/opener.go)
- [pkg/streaming/walimpls/impls/wp/wal.go](pkg/streaming/walimpls/impls/wp/wal.go)
- [pkg/streaming/walimpls/impls/wp/wp_test.go](pkg/streaming/walimpls/impls/wp/wp_test.go)
- [pkg/util/paramtable/component_param.go](pkg/util/paramtable/component_param.go)
- [pkg/util/paramtable/component_param_test.go](pkg/util/paramtable/component_param_test.go)
- [pkg/util/paramtable/service_param.go](pkg/util/paramtable/service_param.go)
- [pkg/util/paramtable/service_param_test.go](pkg/util/paramtable/service_param_test.go)

</details>



This glossary defines the technical terms, abbreviations, and domain-specific concepts used within the Milvus codebase. It is intended to help onboarding engineers navigate the architectural layers from the Go distributed system to the C++ core engine.

## Core Architectural Concepts

### Collection & Partition
A **Collection** is the primary logical unit of data storage, similar to a table in a relational database. It consists of one or more **Partitions**, which allow for logical grouping and filtering within a collection.
*   **Collection Info**: Metadata including schema, database ID, and virtual channel names is managed via the `collectionInfo` struct [internal/datacoord/meta.go:172-177]().
*   **Schema Transformation**: The Proxy transforms struct field names to ensure global uniqueness using `transformStructFieldNames` [internal/rootcoord/create_collection_task_test.go:100-111]().

### Segment
A **Segment** is the smallest unit of data distribution and storage. Segments transition through different states during their lifecycle:
*   **Growing Segment**: A segment currently receiving data in memory. It is managed in the QueryNode via `SegmentTypeGrowing` [internal/querynodev2/delegator/delegator_data.go:177]().
*   **Sealed Segment**: A segment that has reached a size threshold and is no longer receiving new inserts. It is eligible for indexing and flushing to object storage [internal/datacoord/services.go:138-144]().
*   **L0 Segment**: A special level of segment used for storing delete records (delta logs) that haven't been compacted into historical segments yet [internal/datacoord/services.go:153]().

### Channel (PChannel & VChannel)
Milvus uses a log-structured data flow.
*   **PChannel (Physical Channel)**: A physical topic in the underlying message queue (e.g., Pulsar/Kafka).
*   **VChannel (Virtual Channel)**: A logical shard within a collection. Each VChannel is mapped to one PChannel.
*   **Checkpoints**: DataCoord tracks the progress of data consumption on channels using `channelCPs` [internal/datacoord/meta.go:144-149]().

Sources:
[internal/datacoord/meta.go:144-149]()
[internal/datacoord/meta.go:172-177]()
[internal/datacoord/services.go:138-144]()
[internal/datacoord/services.go:153]()
[internal/querynodev2/delegator/delegator_data.go:177]()
[internal/rootcoord/create_collection_task_test.go:100-111]()

---

## Code Entity Mapping: Data Ingestion

The following diagram bridges the "Natural Language" concepts of data ingestion to the specific "Code Entities" that handle them.

**Data Ingestion Logic Flow**
```mermaid
graph TD
    subgraph "Proxy Layer"
        A["client.insert()"] --> B["InsertTask"]
        B --> C["globalMetaCache.GetCollectionID()"]
    end

    subgraph "Streaming Layer"
        C --> D["msgstream.InsertMsg"]
    end

    subgraph "QueryNode / Delegator"
        D --> E["shardDelegator.ProcessInsert()"]
        E --> F["segments.NewSegment(SegmentTypeGrowing)"]
        F --> G["growing.Insert()"]
    end

    subgraph "Segcore (C++)"
        G --> H["SegmentGrowingImpl::Insert()"]
    end
```
Sources: [internal/querynodev2/delegator/delegator_data.go:161-199]()

---

## Component-Specific Jargon

### RootCoord: MetaTable & Catalog
The `MetaTable` is the central repository for collection and database metadata.
*   **IMetaTable**: The interface defining operations for managing metadata [internal/rootcoord/create_collection_task.go:30-32]().
*   **Catalog**: RootCoord uses a `kvmetastore` to abstract the underlying storage (etcd/TiKV) [internal/metastore/kv/datacoord/kv_catalog.go:30-32]().

### DataCoord: Compaction & GC
DataCoord manages the background maintenance of segments.
*   **Compaction**: The process of merging small segments or cleaning up deleted records. Tasks are managed via `CompactionMeta` [internal/datacoord/meta.go:66-88]().
*   **Garbage Collector (GC)**: Responsible for cleaning up physical files (binlogs) from object storage after segments are dropped or compacted [internal/datacoord/server.go:118-119]().

### QueryNode: ShardDelegator
The `shardDelegator` is a key component in QueryNode that manages the data distribution and consistency for a specific shard (VChannel).
*   **Distribution Manager**: Tracks which segments (Growing or Sealed) are currently loaded on the node [internal/querynodev2/delegator/delegator.go:159-160]().
*   **TSafe**: A timestamp mechanism used to ensure that all data before a certain point has been received and processed, providing consistency guarantees for searches. `UpdateTSafe` [internal/querynodev2/delegator/delegator.go:110]() and `GetTSafe` [internal/querynodev2/delegator/delegator.go:111]() are key functions.

Sources:
[internal/datacoord/meta.go:66-88]()
[internal/datacoord/server.go:118-119]()
[internal/metastore/kv/datacoord/kv_catalog.go:30-32]()
[internal/querynodev2/delegator/delegator.go:110]()
[internal/querynodev2/delegator/delegator.go:111]()
[internal/querynodev2/delegator/delegator.go:159-160]()
[internal/rootcoord/create_collection_task.go:30-32]()

---

## Core Engine (Segcore) Terms

### Chunked Storage
Segcore uses a chunked memory layout for efficient SIMD processing and memory mapping.
*   **ChunkedSegmentSealedImpl**: The C++ implementation for handling sealed segments using chunked columns.
*   **MmapManager**: Manages memory-mapped files to allow searching on data that exceeds physical RAM capacity.

### Vector Indexing (Knowhere)
Milvus integrates with the Knowhere library for vector similarity search.
*   **IndexFactory**: Creates different types of vector indexes (HNSW, IVF, etc.).

Sources:
[internal/core/src/segcore/SegcoreConfig.h]()
[internal/core/src/storage/Types.h]()

---

## Code Entity Mapping: Search Execution

The following diagram maps the search request lifecycle from the Proxy to the C++ execution engine.

**Search Request Code Path**
```mermaid
graph TD
    subgraph "Proxy"
        A["searchTask.PreExecute()"] --> B["globalMetaCache.GetCollectionSchema()"]
        B --> C["searchTask.Execute()"]
    end

    subgraph "QueryNode"
        C --> D["QueryNode.Search()"]
        D --> E["shardDelegator.Search()"]
        E --> F["tasks.SearchTask"]
    end

    subgraph "Segcore (C++)"
        F --> G["query::SearchOnSealed()"]
        G --> H["ChunkedSegmentSealedImpl::search()"]
    end
```
Sources:
[internal/querynodev2/delegator/delegator.go:86]()
[internal/querynodev2/services.go:179-180]()

---

## Table of Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **DDL** | Data Definition Language | Operations like `CreateCollection` or `DropPartition`. | [internal/rootcoord/create_collection_task.go:30]() |
| **DML** | Data Manipulation Language | Operations like `Insert`, `Delete`, and `Upsert`. | [internal/querynodev2/delegator/delegator.go:94]() |
| **DQ** | Data Query | Refers to `Search` and `Query` operations. | [internal/querynodev2/delegator/delegator.go:86]() |
| **TSO** | Timestamp Oracle | A service that provides monotonically increasing timestamps. | [internal/datacoord/services.go:94-95]() |
| **GC** | Garbage Collection | Background cleanup of metadata and physical storage. | [internal/datacoord/server.go:118]() |
| **CGO** | C-Go | The bridge allowing Go code to call C++ Segcore functions. | [internal/querynodev2/server.go:20-30]() |

Sources:
[internal/datacoord/services.go:94-95]()
[internal/datacoord/server.go:118]()
[internal/querynodev2/delegator/delegator.go:86]()
[internal/querynodev2/delegator/delegator.go:94]()
[internal/querynodev2/server.go:20-30]()
[internal/rootcoord/create_collection_task.go:30]()