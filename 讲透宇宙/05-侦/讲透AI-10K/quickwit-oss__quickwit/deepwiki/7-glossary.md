<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/quickwit · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-3rdparty.csv](LICENSE-3rdparty.csv)
- [quickwit/Cargo.lock](quickwit/Cargo.lock)
- [quickwit/Cargo.toml](quickwit/Cargo.toml)
- [quickwit/quickwit-cli/Cargo.toml](quickwit/quickwit-cli/Cargo.toml)
- [quickwit/quickwit-cli/src/logger.rs](quickwit/quickwit-cli/src/logger.rs)
- [quickwit/quickwit-control-plane/src/control_plane.rs](quickwit/quickwit-control-plane/src/control_plane.rs)
- [quickwit/quickwit-control-plane/src/indexing_plan.rs](quickwit/quickwit-control-plane/src/indexing_plan.rs)
- [quickwit/quickwit-control-plane/src/indexing_scheduler/mod.rs](quickwit/quickwit-control-plane/src/indexing_scheduler/mod.rs)
- [quickwit/quickwit-control-plane/src/indexing_scheduler/scheduling/mod.rs](quickwit/quickwit-control-plane/src/indexing_scheduler/scheduling/mod.rs)
- [quickwit/quickwit-control-plane/src/indexing_scheduler/scheduling/scheduling_logic.rs](quickwit/quickwit-control-plane/src/indexing_scheduler/scheduling/scheduling_logic.rs)
- [quickwit/quickwit-control-plane/src/indexing_scheduler/scheduling/scheduling_logic_model.rs](quickwit/quickwit-control-plane/src/indexing_scheduler/scheduling/scheduling_logic_model.rs)
- [quickwit/quickwit-control-plane/src/ingest/ingest_controller.rs](quickwit/quickwit-control-plane/src/ingest/ingest_controller.rs)
- [quickwit/quickwit-control-plane/src/metrics.rs](quickwit/quickwit-control-plane/src/metrics.rs)
- [quickwit/quickwit-control-plane/src/model/mod.rs](quickwit/quickwit-control-plane/src/model/mod.rs)
- [quickwit/quickwit-control-plane/src/model/shard_table.rs](quickwit/quickwit-control-plane/src/model/shard_table.rs)
- [quickwit/quickwit-indexing/failpoints/mod.rs](quickwit/quickwit-indexing/failpoints/mod.rs)
- [quickwit/quickwit-indexing/src/actors/indexer.rs](quickwit/quickwit-indexing/src/actors/indexer.rs)
- [quickwit/quickwit-indexing/src/actors/indexing_pipeline.rs](quickwit/quickwit-indexing/src/actors/indexing_pipeline.rs)
- [quickwit/quickwit-indexing/src/actors/indexing_service.rs](quickwit/quickwit-indexing/src/actors/indexing_service.rs)
- [quickwit/quickwit-indexing/src/actors/merge_executor.rs](quickwit/quickwit-indexing/src/actors/merge_executor.rs)
- [quickwit/quickwit-indexing/src/actors/merge_pipeline.rs](quickwit/quickwit-indexing/src/actors/merge_pipeline.rs)
- [quickwit/quickwit-indexing/src/actors/merge_scheduler_service.rs](quickwit/quickwit-indexing/src/actors/merge_scheduler_service.rs)
- [quickwit/quickwit-indexing/src/actors/mod.rs](quickwit/quickwit-indexing/src/actors/mod.rs)
- [quickwit/quickwit-indexing/src/actors/packager.rs](quickwit/quickwit-indexing/src/actors/packager.rs)
- [quickwit/quickwit-indexing/src/actors/publisher.rs](quickwit/quickwit-indexing/src/actors/publisher.rs)
- [quickwit/quickwit-indexing/src/actors/uploader.rs](quickwit/quickwit-indexing/src/actors/uploader.rs)
- [quickwit/quickwit-indexing/src/lib.rs](quickwit/quickwit-indexing/src/lib.rs)
- [quickwit/quickwit-indexing/src/models/indexed_split.rs](quickwit/quickwit-indexing/src/models/indexed_split.rs)
- [quickwit/quickwit-indexing/src/models/mod.rs](quickwit/quickwit-indexing/src/models/mod.rs)
- [quickwit/quickwit-indexing/src/test_utils.rs](quickwit/quickwit-indexing/src/test_utils.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/fetch.rs](quickwit/quickwit-ingest/src/ingest_v2/fetch.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/ingester.rs](quickwit/quickwit-ingest/src/ingest_v2/ingester.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/mod.rs](quickwit/quickwit-ingest/src/ingest_v2/mod.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/models.rs](quickwit/quickwit-ingest/src/ingest_v2/models.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/replication.rs](quickwit/quickwit-ingest/src/ingest_v2/replication.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/router.rs](quickwit/quickwit-ingest/src/ingest_v2/router.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/routing_table.rs](quickwit/quickwit-ingest/src/ingest_v2/routing_table.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/state.rs](quickwit/quickwit-ingest/src/ingest_v2/state.rs)
- [quickwit/quickwit-ingest/src/ingest_v2/workbench.rs](quickwit/quickwit-ingest/src/ingest_v2/workbench.rs)
- [quickwit/quickwit-janitor/src/actors/delete_task_pipeline.rs](quickwit/quickwit-janitor/src/actors/delete_task_pipeline.rs)
- [quickwit/quickwit-parquet-engine/Cargo.toml](quickwit/quickwit-parquet-engine/Cargo.toml)
- [quickwit/quickwit-parquet-engine/src/index/accumulator.rs](quickwit/quickwit-parquet-engine/src/index/accumulator.rs)
- [quickwit/quickwit-parquet-engine/src/ingest/processor.rs](quickwit/quickwit-parquet-engine/src/ingest/processor.rs)
- [quickwit/quickwit-parquet-engine/src/lib.rs](quickwit/quickwit-parquet-engine/src/lib.rs)
- [quickwit/quickwit-parquet-engine/src/sorted_series/mod.rs](quickwit/quickwit-parquet-engine/src/sorted_series/mod.rs)
- [quickwit/quickwit-parquet-engine/src/sorted_series/tests.rs](quickwit/quickwit-parquet-engine/src/sorted_series/tests.rs)
- [quickwit/quickwit-parquet-engine/src/storage/config.rs](quickwit/quickwit-parquet-engine/src/storage/config.rs)
- [quickwit/quickwit-parquet-engine/src/storage/mod.rs](quickwit/quickwit-parquet-engine/src/storage/mod.rs)
- [quickwit/quickwit-parquet-engine/src/storage/split_writer.rs](quickwit/quickwit-parquet-engine/src/storage/split_writer.rs)
- [quickwit/quickwit-parquet-engine/src/storage/writer.rs](quickwit/quickwit-parquet-engine/src/storage/writer.rs)
- [quickwit/quickwit-parquet-engine/src/test_helpers.rs](quickwit/quickwit-parquet-engine/src/test_helpers.rs)
- [quickwit/quickwit-proto/protos/quickwit/ingester.proto](quickwit/quickwit-proto/protos/quickwit/ingester.proto)
- [quickwit/quickwit-proto/protos/quickwit/search.proto](quickwit/quickwit-proto/protos/quickwit/search.proto)
- [quickwit/quickwit-proto/src/codegen/quickwit/quickwit.ingest.ingester.rs](quickwit/quickwit-proto/src/codegen/quickwit/quickwit.ingest.ingester.rs)
- [quickwit/quickwit-proto/src/codegen/quickwit/quickwit.search.rs](quickwit/quickwit-proto/src/codegen/quickwit/quickwit.search.rs)
- [quickwit/quickwit-proto/src/ingest/mod.rs](quickwit/quickwit-proto/src/ingest/mod.rs)
- [quickwit/quickwit-search/src/collector.rs](quickwit/quickwit-search/src/collector.rs)
- [quickwit/quickwit-search/src/leaf.rs](quickwit/quickwit-search/src/leaf.rs)
- [quickwit/quickwit-search/src/lib.rs](quickwit/quickwit-search/src/lib.rs)
- [quickwit/quickwit-search/src/root.rs](quickwit/quickwit-search/src/root.rs)
- [quickwit/quickwit-search/src/service.rs](quickwit/quickwit-search/src/service.rs)
- [quickwit/quickwit-search/src/tests.rs](quickwit/quickwit-search/src/tests.rs)
- [quickwit/quickwit-serve/Cargo.toml](quickwit/quickwit-serve/Cargo.toml)
- [quickwit/quickwit-serve/src/grpc.rs](quickwit/quickwit-serve/src/grpc.rs)
- [quickwit/quickwit-serve/src/lib.rs](quickwit/quickwit-serve/src/lib.rs)
- [quickwit/quickwit-serve/src/openapi.rs](quickwit/quickwit-serve/src/openapi.rs)
- [quickwit/quickwit-serve/src/rest.rs](quickwit/quickwit-serve/src/rest.rs)
- [quickwit/quickwit-serve/src/search_api/rest_handler.rs](quickwit/quickwit-serve/src/search_api/rest_handler.rs)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the Quickwit project. It is intended to help onboarding engineers navigate the terminology used in code entities and architectural discussions.

## Core Data Concepts

| Term | Definition | Key Code Entities |
|:---|:---|:---|
| **Split** | The fundamental unit of storage in Quickwit. A split is an immutable set of documents, typically stored as a bundle containing a Tantivy index or Parquet files. | `SplitMetadata`, `SplitId` |
| **Shard** | In the context of IngestV2, a shard is a logical partition of an ingestion stream. It acts as a temporary buffer for incoming data before it is indexed into splits. | `Shard`, `ShardId`, `IngesterShard` |
| **Index** | A collection of splits sharing the same configuration and schema. | `IndexMetadata`, `IndexConfig`, `IndexUid` |
| **Metastore** | The source of truth for the cluster state, storing metadata about indexes, splits, and shards. | `MetastoreServiceClient`, `MetastoreService` |

### Split Structure and Lifecycle
Splits move through several states: `Open` (ingesting), `Staged` (uploaded but not published), and `Published` (searchable).
- **Footer**: The end of a split file containing the offset table for internal files (e.g., term dictionary, store). [quickwit-search/src/leaf.rs:118-122]()
- **Hotcache**: A specific part of the split footer containing frequently accessed metadata to speed up opening a split. [quickwit-search/src/leaf.rs:130-135]()

Sources: [quickwit-proto/src/types/mod.rs](), [quickwit-search/src/leaf.rs:118-151]()

---

## Ingestion Terminology (IngestV2)

### WAL (Write-Ahead Log)
The Ingester uses a Write-Ahead Log to ensure data durability. Incoming document batches are first appended to the WAL before being acknowledged to the client.
- **mrecordlog**: The underlying library used for the WAL implementation. [quickwit-ingest/src/ingest_v2/ingester.rs:56-58]()
- **Replication Factor**: The number of ingester nodes that store a copy of a shard's WAL. [quickwit-ingest/src/ingest_v2/ingester.rs:104-104]()

### Shard Roles
- **Leader**: The Ingester node responsible for receiving `Persist` requests and replicating them to followers. [quickwit-ingest/src/ingest_v2/ingester.rs:178-185]()
- **Follower**: A node that maintains a replica of the leader's WAL for high availability. [quickwit-ingest/src/ingest_v2/replication.rs:60-62]()

### Ingest Entities Mapping
The following diagram bridges the natural language of ingestion to the specific Rust structs and services.

**Ingestion Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language"
        A["Ingest Request"]
        B["Durability Layer"]
        C["Traffic Routing"]
    end

    subgraph "Code Entity Space"
        A --> D["IngestRequest (proto)"]
        D --> E["Ingester::persist(...)"]
        B --> F["MultiRecordLogAsync"]
        F --> G["mrecordlog"]
        C --> H["IngestRouter"]
        H --> I["RoutingTable"]
    end
    
    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
Sources: [quickwit-ingest/src/ingest_v2/ingester.rs:96-156](), [quickwit-proto/src/codegen/quickwit/quickwit.ingest.ingester.rs]()

---

## Search Terminology

### Distributed Search Pattern
Quickwit uses a **Root-Leaf** architecture for distributed search:
- **Root**: The entry point for a search query. It performs query planning, split discovery via the metastore, and merges results from leaves. [quickwit-search/src/root.rs:182-200]()
- **Leaf**: A node that executes the search on a specific subset of splits. [quickwit-search/src/leaf.rs:33-36]()

### Search Components
- **Collector**: Logic that aggregates results (Top-K, Sum, Avg) during split execution. [quickwit-search/src/collector.rs:31-35]()
- **Search Job Placer**: The component on the Root node that decides which Leaf node should handle which split. [quickwit-search/src/root.rs:79-87]()
- **Partial Hit**: A search result from a single split that has not yet been merged into the final global result. [quickwit-search/src/root.rs:131-135]()

**Search Request Flow**
```mermaid
sequenceDiagram
    participant C as Client
    participant R as Root (SearchService)
    participant M as Metastore
    participant L as Leaf (SearchService)

    C->>R: HTTP/gRPC SearchRequest
    R->>M: list_splits(index_id, query_range)
    M-->>R: SplitMetadata[]
    R->>R: SearchJobPlacer::place_jobs()
    R->>L: LeafSearchRequest(splits)
    L->>L: collector::collect()
    L-->>R: LeafSearchResponse(PartialHits)
    R->>R: collector::merge_results()
    R-->>C: SearchResponse
```
Sources: [quickwit-search/src/root.rs:1-130](), [quickwit-search/src/leaf.rs:1-60]()

---

## Indexing Pipeline

The indexing process is implemented as a series of **Actors** forming a pipeline.

| Actor | Responsibility |
|:---|:---|
| **SourceActor** | Fetches data from external sources (Kafka, S3, Ingest API). [quickwit-indexing/src/actors/indexing_pipeline.rs:49-51]() |
| **DocProcessor** | Transforms raw JSON into Quickwit documents (VRL, mapping). [quickwit-indexing/src/actors/indexing_pipeline.rs:58-58]() |
| **Indexer** | Consumes documents and builds the Tantivy/Parquet index. [quickwit-indexing/src/actors/indexing_pipeline.rs:59-59]() |
| **Packager** | Bundles the index files into a single split file. [quickwit-indexing/src/actors/indexing_pipeline.rs:61-61]() |
| **Uploader** | Pushes the split file to the storage backend (S3, GCS). [quickwit-indexing/src/actors/indexing_pipeline.rs:62-62]() |
| **Publisher** | Commits the split metadata to the Metastore. [quickwit-indexing/src/actors/indexing_pipeline.rs:64-64]() |

Sources: [quickwit-indexing/src/actors/indexing_pipeline.rs:55-77](), [quickwit-indexing/src/actors/indexing_service.rs:102-122]()

---

## Cluster & Infrastructure

### Chitchat
Quickwit uses the **Chitchat** gossip protocol for cluster membership and node discovery. It allows nodes to share their state (e.g., "I am an indexer", "I am healthy") without a central coordinator. [quickwit-serve/src/lib.rs:63-65]()

### Control Plane
The "brain" of the cluster. It consists of:
- **Indexing Scheduler**: Assigns indexing tasks to available indexer nodes. [quickwit-control-plane/src/control_plane.rs:95-95]()
- **Ingest Controller**: Manages shard allocation and rebalancing across ingesters. [quickwit-control-plane/src/control_plane.rs:96-96]()

### DataFusion Stack
The new analytics engine used primarily for metrics. It leverages **Apache DataFusion** to execute SQL-like queries over splits stored in **Parquet** format. [quickwit-serve/src/lib.rs:19-20]()

**Cluster Orchestration Mapping**
```mermaid
graph LR
    subgraph "Cluster State"
        G["Chitchat Gossip"]
    end
    
    subgraph "ControlPlane (Actor)"
        IS["IndexingScheduler"]
        IC["IngestController"]
    end

    subgraph "Service Nodes"
        IDX["IndexingService"]
        ING["Ingester"]
    end

    G -->|Node Discovery| IS
    IS -->|ApplyIndexingPlan| IDX
    IC -->|Shard Assignment| ING
```
Sources: [quickwit-control-plane/src/control_plane.rs:85-104](), [quickwit-serve/src/lib.rs:79-91]()