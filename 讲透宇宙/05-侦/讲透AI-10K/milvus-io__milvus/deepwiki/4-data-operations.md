<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · page 4 Data Operations · fetched 2026-11-19 -->

# Data Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [internal/storage/binlog_test.go](internal/storage/binlog_test.go)
- [internal/storage/binlog_writer.go](internal/storage/binlog_writer.go)
- [internal/storage/data_codec.go](internal/storage/data_codec.go)
- [internal/storage/data_codec_test.go](internal/storage/data_codec_test.go)
- [internal/storage/event_test.go](internal/storage/event_test.go)
- [internal/storage/event_writer.go](internal/storage/event_writer.go)
- [internal/storage/insert_data.go](internal/storage/insert_data.go)
- [internal/storage/insert_data_test.go](internal/storage/insert_data_test.go)
- [internal/storage/payload.go](internal/storage/payload.go)
- [internal/storage/payload_reader.go](internal/storage/payload_reader.go)
- [internal/storage/payload_reader_test.go](internal/storage/payload_reader_test.go)
- [internal/storage/payload_test.go](internal/storage/payload_test.go)
- [internal/storage/payload_writer.go](internal/storage/payload_writer.go)
- [internal/storage/payload_writer_test.go](internal/storage/payload_writer_test.go)
- [internal/storage/print_binlog.go](internal/storage/print_binlog.go)
- [internal/storage/print_binlog_test.go](internal/storage/print_binlog_test.go)
- [internal/storage/utils.go](internal/storage/utils.go)
- [internal/storage/utils_test.go](internal/storage/utils_test.go)
- [pkg/util/paramtable/autoindex_param.go](pkg/util/paramtable/autoindex_param.go)
- [pkg/util/typeutil/schema.go](pkg/util/typeutil/schema.go)
- [pkg/util/typeutil/schema_test.go](pkg/util/typeutil/schema_test.go)

</details>



This wiki page provides an overview of data manipulation operations in Milvus, covering how data flows from client requests through the proxy, message queue, data nodes, and ultimately to persistent storage. For detailed breakdowns of specific sub-topics, follow the links to the child pages.

---

## Overview of Data Flow

Data operations in Milvus utilize an asynchronous write-ahead-log (WAL) architecture. The Proxy handles incoming requests by performing validation, schema checks, and preprocessing (such as function evaluation and routing) before publishing messages into the distributed message queue. DataNodes asynchronously consume these messages, buffer them in memory, and periodically flush them into object storage as binlogs.

### Diagram: High-Level Write Path

```mermaid
graph TB
    Client["ClientSDK"]
    Proxy["proxy.Proxy"]
    TaskInsert["proxy.insertTask"]
    TaskUpsert["proxy.upsertTask"]
    MQ["MessageQueue"]
    DataNode["datanode.DataNode"]
    MinIO["ObjectStorage"]
    
    Client -->|"InsertRequest/UpsertRequest"| Proxy
    Proxy --> TaskInsert
    Proxy --> TaskUpsert
    TaskInsert -->|"Publish InsertMsg"| MQ
    TaskUpsert -->|"Publish InsertMsg/DeleteMsg"| MQ
    MQ -->|"Consume DML"| DataNode
    DataNode -->|"Flush Binlogs"| MinIO
```
*Figure 1: High-level write path showing how requests flow through `proxy.Proxy`, task handlers, and message streams to `datanode.DataNode`.*

**Sources:** [internal/proxy/task_insert.go:24-40](), [internal/proxy/task_upsert.go:48-90](), [internal/datanode/data_node.go:17-20]()

---

## 4.1 Insert and Upsert Operations

Insert and upsert requests are handled via specialized task structures (`proxy.insertTask` and `proxy.upsertTask`). The Proxy validates collection schemas, handles auto-ID allocation, processes metadata via `metacache.Cache`, and publishes mutation messages. Upsert operations additionally perform a read-before-write pattern to locate existing primary keys and generate compensating delete records alongside new inserts.

For comprehensive details on validation, task lifecycles, and message publishing, see [Insert and Upsert Operations](#4.1).

**Sources:** [internal/proxy/impl.go:90-99](), [internal/proxy/task_insert.go:102-170](), [internal/proxy/task_upsert.go:161-223](), [pkg/util/typeutil/schema.go:133-136]()

---

## 4.2 Delete Operations

Delete operations remove entities from collections based on primary keys. The Proxy processes delete requests in `proxy.deleteTask`, hashes primary keys to route messages to appropriate virtual channels, and packs them into delete messages (`msgstream.DeleteMsg`). QueryNodes and DataNodes handle these delete records by updating delta buffers and writing delta logs.

For details on delete propagation, delta logs, and the delete buffer in QueryNode, see [Delete Operations](#4.2).

**Sources:** [internal/proxy/task_delete.go:40-72](), [internal/proxy/task_delete.go:145-229]()

---

## 4.3 Flush and Persistence

Persistence is managed by DataNodes, which consume DML streams from the message queue and maintain growing segments in memory. When segments are sealed or flush triggers fire, the `syncMgr` pipeline serializes insert, delta, stats, and text/BM25 logs into object storage, subsequently reporting their paths back to DataCoord.

For details on flush triggers, binlog writing, and the sync manager pipeline, see [Flush and Persistence](#4.3).

**Sources:** [internal/datanode/data_node.go:77-112]()

---

## 4.4 Function Processing

Milvus supports built-in data transformations via collection functions, such as BM25 text indexing, text embedding generation, and MinHash computation. The Proxy evaluates these functions during request preprocessing (`PreExecute`) to materialize derived fields before publishing payloads to the message queue.

For details on collection functions, embedding providers, rerankers, and function evaluation, see [Function Processing](#4.4).

**Sources:** [internal/proxy/task_insert.go:159-161](), [internal/proxy/task_upsert_test.go:36-37]()

---

## 4.5 Bulk Import and Export

Bulk import enables high-throughput ingestion of large external datasets in formats like Parquet, JSON, CSV, NumPy, and raw binlogs. DataCoord and DataNode coordinate import tasks through a two-phase commit (2PC) protocol, where worker nodes parse files and write directly into Milvus segments.

For details on the bulk import pipeline, task lifecycles, and supported formats, see [Bulk Import and Export](#4.5).

**Sources:** [internal/datanode/data_node.go:84-85]()

---

## 4.6 External Tables

The external collection feature allows Milvus to query external file storage (such as Parquet, Iceberg, or Delta Lake) without copying files into internal Milvus storage. DataCoord coordinates external file mappings, and DataNodes build indexes directly over external segments.

### Diagram: External Table Management Flow

```mermaid
graph TB
    Proxy["proxy.Proxy"]
    RootCoord["rootcoord.RootCoord"]
    DataCoord["datacoord.DataCoord"]
    DataNode["datanode.DataNode"]
    ExternalStorage["ExternalStorage<br/>(Parquet/Iceberg/S3)"]

    Proxy -->|"CreateCollection(external_source)"| RootCoord
    RootCoord -->|"NotifyExternalCollection"| DataCoord
    DataCoord -->|"UpdateExternalCollection"| DataNode
    DataNode -->|"ReadExternalFiles"| ExternalStorage
    DataNode -->|"BuildIndex"| DataNode
```
*Figure 2: Component interaction for external tables, mapping `datacoord.DataCoord` and `datanode.DataNode` to external file storage.*

For details on external table creation, mapping, querying, and refresh mechanisms via DDL broadcast, see [External Tables](#4.6).

**Sources:** [internal/proxy/impl.go:90-99](), [pkg/proto/datapb/data_coord.pb.go:1000-1003]()

---

